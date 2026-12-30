# -*- coding: utf-8 -*-
"""TMS Kalite Merkezi – ortak sunucu (sürüm 2)
Yalnız Python 3.8+ standart kütüphanesi gerekir (kurulum yok).
Çalıştırma:  python tms_sunucu.py            (varsayılan port 8080)
             python tms_sunucu.py --port 8090 --data D:\\TMS_Veri
Herkes tarayıcıdan  http://<sunucu-adı-veya-ip>:8080  adresini açar.

Bütün programların verisi (Test Merkezi, FAT, Kalibrasyon, Planlama, Etiket, kullanıcılar) <data>/tms_test.db
(SQLite) dosyasında tutulur; her gün <data>/yedek klasörüne kopyalanır (yalnız son gün).
Değişiklikler /api/changes ile birkaç saniyede bir bütün açık sayfalara dağıtılır (canlı izleme).
Sürüm 1'in (yalnız Test İzleme Merkezi) veri dosyası aynen kullanılır.

Güvenlik (sürüm 3): bütün veri istekleri oturum ister. Giriş sunucuda yapılır (/api/login); oturum çereze yazılır.
Şifre özetleri sunucudan hiçbir yanıtta dışarı verilmez ve PBKDF2 ile saklanır. Misafir (izleyici) yalnız
yerel ağdan doğrudan bağlanınca ve salt okunur açılır. Kullanıcı listesini yalnız yönetici değiştirir.
"""
import argparse, json, os, re, sqlite3, sys, threading, time, datetime, uuid, gzip, hashlib, hmac, secrets, ipaddress, shutil
PDF_LOCK = threading.Lock()   # LibreOffice aynı anda tek dönüştürme
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
ap = argparse.ArgumentParser()
ap.add_argument('--port', type=int, default=8080)
ap.add_argument('--data', default=os.path.join(HERE, 'veri'))
ap.add_argument('--html', default=os.path.join(HERE, 'TMS_Kalite_Merkezi.html'))
ap.add_argument('--s5', default='', help='5S klasörü (programdaki Ayarlar › 5S yolundan önce gelmez, yedek)')
ap.add_argument('--yedek2', default=os.environ.get('TMS_YEDEK2', ''), help='günlük yedeğin ayrıca kopyalanacağı ikinci klasör (başka disk / ağ paylaşımı)')
ap.add_argument('--duz-http', default='kapali', choices=['kapali', 'acik'], help='internetten (vekil olmadan) düz HTTP ile gelen istek: kapali = HTTPS adresine yönlendirilir / reddedilir (önerilen), acik = eski davranış')
ap.add_argument('--vekil', default='', help='güvenilen vekil (nginx / Cloudflare tüneli) IP adresleri, virgülle; yerel ağ ve aynı makine zaten güvenilir')
ap.add_argument('--misafir', default='kapali', choices=['yerel', 'kapali'], help='izleyici (misafir) girişi: yalnız yerel ağdan doğrudan bağlantıda (yerel) ya da hiç (kapali)')
A = ap.parse_args()
VEKIL0 = {x.strip() for x in (A.vekil or "").split(",") if x.strip()}
os.makedirs(A.data, exist_ok=True)
DBF = os.path.join(A.data, 'tms_test.db')
STORE_RE = re.compile(r'^[A-Za-z0-9_.:-]{1,48}$')
NOFEED = {'tests', 'chunks', 'files', 'reports', 's5x', 'ik', 'mkdoc'}   # ik: İnsan Kaynakları (DISC) – gizli; akışa ve yedek JSON'una girmez      # Test Merkezi kendi okur; değişiklik akışına yazılmaz
MAX_BODY = 64 * 1024 * 1024
LOCK = threading.Lock()

def conn():
    c = sqlite3.connect(DBF, timeout=30, check_same_thread=False)
    c.execute('PRAGMA journal_mode=WAL'); c.execute('PRAGMA synchronous=NORMAL')
    return c
DB = conn()
# ---- okuma bağlantıları (sürüm 4): okumalar yazma kilidini (LOCK) beklemez ----
# WAL kipinde okuyucular yazıcıyı, yazıcı okuyucuları engellemez. Eskiden fotoğraf / video okuması, depo okuması,
# değişiklik akışı ve günlük yedek de tek LOCK'u tutuyordu; büyük bir dosya okunurken ya da yedek alınırken bütün istekler bekliyordu.
import queue
RPOOL = queue.Queue()
def _rconn():
    c = sqlite3.connect(DBF, timeout=30, check_same_thread=False); c.execute('PRAGMA query_only=1'); return c
class RDB:
    """with RDB() as c: c.execute(...)  – havuzdan okuma bağlantısı (en çok 8 açık kalır)"""
    def __enter__(self):
        try: self.c = RPOOL.get_nowait()
        except queue.Empty: self.c = _rconn()
        return self.c
    def __exit__(self, *a):
        try: self.c.rollback()
        except Exception: pass
        if RPOOL.qsize() < 8: RPOOL.put(self.c)
        else:
            try: self.c.close()
            except Exception: pass
        return False
DB.execute('CREATE TABLE IF NOT EXISTS kv (store TEXT NOT NULL, k TEXT NOT NULL, v TEXT NOT NULL, t REAL NOT NULL, PRIMARY KEY (store, k))')
DB.execute('CREATE TABLE IF NOT EXISTS log (t REAL, ip TEXT, op TEXT, store TEXT, k TEXT)')
DB.execute('CREATE TABLE IF NOT EXISTS chg (seq INTEGER PRIMARY KEY AUTOINCREMENT, store TEXT NOT NULL, k TEXT NOT NULL, del INTEGER NOT NULL, t REAL NOT NULL)')
DB.execute('CREATE TABLE IF NOT EXISTS blob (id TEXT PRIMARY KEY, type TEXT, data BLOB, t REAL)')
DB.execute('CREATE TABLE IF NOT EXISTS err (sig TEXT PRIMARY KEY, app TEXT, msg TEXT, src TEXT, stack TEXT, n INTEGER, t0 REAL, t1 REAL, users TEXT, ua TEXT)')
DB.execute('CREATE TABLE IF NOT EXISTS sess (tok TEXT PRIMARY KEY, uid TEXT, role TEXT, name TEXT, t0 REAL, t1 REAL, ip TEXT)')
DB.execute('CREATE TABLE IF NOT EXISTS push (id TEXT PRIMARY KEY, uid TEXT, ep TEXT, tags TEXT, t REAL)')        # telefon / bilgisayar bildirim abonelikleri (dışarı verilmez)
DB.execute('CREATE TABLE IF NOT EXISTS pushq (sid TEXT, title TEXT, body TEXT, url TEXT, tag TEXT, t REAL)')      # cihazın servis çalışanının çekeceği bildirim metinleri
DB.commit()

# ---------------- oturum ve şifre ----------------
SESS_DAYS = 30
SALT0 = 'tms-test-merkezi|'                       # tarayıcının eski özet tuzu (s2: / f1:)
def s2(pw): return 's2:' + hashlib.sha256((SALT0 + pw).encode('utf-8')).hexdigest()
def f1(pw):
    h = 2166136261
    for ch in SALT0 + pw: h ^= ord(ch); h = (h * 16777619) & 0xffffffff
    return 'f1:' + format(h, 'x')
def wrap(inner):
    """tarayıcıdan gelen özeti (s2:/f1:) yavaş ve tuzlu PBKDF2 ile sarar → p3$tuz$özet$tür"""
    salt = secrets.token_hex(16); kind = inner[:2]
    d = hashlib.pbkdf2_hmac('sha256', inner.encode(), bytes.fromhex(salt), 200000).hex()
    return 'p3$%s$%s$%s' % (salt, d, kind)
def check_pw(stored, pw):
    if not stored or not pw: return False
    if stored.startswith('p3$'):
        try: _, salt, d, kind = stored.split('$')
        except ValueError: return False
        inner = s2(pw) if kind == 's2' else f1(pw)
        return hmac.compare_digest(hashlib.pbkdf2_hmac('sha256', inner.encode(), bytes.fromhex(salt), 200000).hex(), d)
    return hmac.compare_digest(stored, s2(pw)) or hmac.compare_digest(stored, f1(pw))
PW_MARK = '••••'                                  # yanıtlarda şifre yerine (şifre tanımlı demek)
PUSH_RATE = {}
REM_LOCK = threading.Lock()
def push_to(uids=None, tag=None, title='', body='', url='/', ntag='', skip=None):
    """Bildirimi kuyruğa yazar, ilgili cihazlara içeriksiz push gönderir (arka planda). uids: kişi id'leri; tag: 'ik' gibi abonelik etiketi"""
    try:
        import tms_push
        with LOCK: rows = DB.execute('SELECT id, uid, ep, tags FROM push').fetchall()
        U = set(uids or []); T = []
        for sid, uid, ep, tags in rows:
            if uid == skip: continue
            if (uid in U) or (tag and tag in (tags or '').split(',')): T.append((sid, ep))
        if not T: return 0
        now = time.time()
        with LOCK:
            DB.execute('DELETE FROM pushq WHERE t < ?', (now - 3 * 86400,))
            for sid, ep in T: DB.execute('INSERT INTO pushq VALUES (?,?,?,?,?,?)', (sid, str(title)[:120], str(body)[:300], str(url or '/')[:200], str(ntag or '')[:80], now))
            DB.commit()
        def go():
            d, pub = tms_push.keys(A.data)
            for sid, ep in T:
                c = tms_push.send(ep, d, pub)
                if c in (404, 410):
                    with LOCK: DB.execute('DELETE FROM push WHERE id=?', (sid,)); DB.execute('DELETE FROM pushq WHERE sid=?', (sid,)); DB.commit()
        threading.Thread(target=go, daemon=True).start(); return len(T)
    except Exception as e:
        sys.stderr.write('push: %s\n' % e); return 0

def users_doc():
    r = DB.execute("SELECT v FROM kv WHERE store='hub' AND k='users'").fetchone()
    try: return json.loads(r[0]) if r else None
    except ValueError: return None
_URO = {'t': None, 'v': None}
def users_ro(c):
    """kullanıcı listesi – yalnız okumak için (değiştirmeyin): değişmedikçe yeniden çözülmez (her istekteki oturum kontrolü için)"""
    r = c.execute("SELECT t FROM kv WHERE store='hub' AND k='users'").fetchone()
    if not r: return None
    if _URO['t'] != r[0]:
        v = c.execute("SELECT v FROM kv WHERE store='hub' AND k='users'").fetchone()
        try: _URO['v'] = json.loads(v[0]) if v else None
        except ValueError: _URO['v'] = None
        _URO['t'] = r[0]
    return _URO['v']
def scrub_users(v):
    """şifre özetlerini yanıttan çıkarır"""
    if isinstance(v, dict) and isinstance(v.get('people'), list):
        v = dict(v); v['people'] = [{kk: vv for kk, vv in dict(p, **{'pass': PW_MARK if p.get('pass') else ''}).items() if kk not in ('pwv', 'pwNew', 'pwvAt')} if isinstance(p, dict) else p for p in v['people']]
    return v
def merge_users(new, old):
    """yazılan kullanıcı listesinde: işaret / boş şifre → eskisi korunur; tarayıcı özeti (s2/f1) → PBKDF2'ye sarılır"""
    if not isinstance(new, dict) or not isinstance(new.get('people'), list): return new
    oldp = {p.get('id'): p for p in ((old or {}).get('people') or []) if isinstance(p, dict)}
    for p in new['people']:
        if not isinstance(p, dict): continue
        pw = p.get('pass') or ''; o = oldp.get(p.get('id')) or {}; nw = p.pop('pwNew', None)
        # görünür şifre (pwv): yöneticinin ya da kişinin yeni yazdığı düz şifre; yanıtlarda gönderilmez, yalnız /api/pwview ile yetkiliye
        if isinstance(nw, str) and nw:
            if nw == o.get('pwv') and o.get('pass') and check_pw(o.get('pass'), nw): p['pass'] = o['pass']; p['pwv'] = nw; p['pwvAt'] = o.get('pwvAt'); continue   # aynı şifre tekrar geldi
            p['pass'] = wrap(s2(nw)); p['pwv'] = nw; p['pwvAt'] = time.time(); continue
        p.pop('pwv', None); p.pop('pwvAt', None)
        if pw == PW_MARK or pw == '': p['pass'] = o.get('pass', '') if pw == PW_MARK or (pw == '' and o.get('pass') and p.get('role') in ('admin', 'tester', 'punch')) else ''
        elif pw.startswith('s2:') or pw.startswith('f1:'): p['pass'] = wrap(pw)
        elif not pw.startswith('p3$'): p['pass'] = o.get('pass', '')
        if p.get('pass') and p.get('pass') == o.get('pass') and o.get('pwv'): p['pwv'] = o['pwv']; p['pwvAt'] = o.get('pwvAt')
    return new
def migrate_users():
    u = users_doc()
    if not u: return
    ch = False
    for p in u.get('people') or []:
        pw = (p or {}).get('pass') or ''
        if pw.startswith('s2:') or pw.startswith('f1:'): p['pass'] = wrap(pw); ch = True
    if ch:
        DB.execute("UPDATE kv SET v=?, t=? WHERE store='hub' AND k='users'", (json.dumps(u, ensure_ascii=False), time.time())); DB.commit()
        print('Şifreler güvenli biçime (PBKDF2) çevrildi.')
migrate_users()
def scrub_json(store, k, vjson):
    if store == 'hub' and k == 'users':
        try: return json.dumps(scrub_users(json.loads(vjson)), ensure_ascii=False)
        except ValueError: return vjson
    return vjson
FAILS = {}                                         # (ip, kullanıcı) → [zamanlar]: giriş deneme sınırı
def too_many(key):
    now = time.time(); L = [t for t in FAILS.get(key, []) if now - t < 600]; FAILS[key] = L; return len(L) >= 8
VEKIL = VEKIL0   # --vekil
def private_ip(ip):
    try: return ipaddress.ip_address(ip).is_private or ipaddress.ip_address(ip).is_loopback
    except ValueError: return False

def backup_loop():
    while True:
        try:
            d = os.path.join(A.data, 'yedek'); os.makedirs(d, exist_ok=True)
            f = os.path.join(d, 'tms_test_' + datetime.date.today().isoformat() + '.db')
            if not os.path.exists(f):
                # yalnız son 1 günlük yedek tutulur; disk yetmezse eski yedek önce silinip yeniden denenir
                def _bk():   # ayrı okuma bağlantısından tek adımda (WAL: yazanları engellemez; LOCK tutulmaz)
                    src = sqlite3.connect(DBF, timeout=60); b = sqlite3.connect(f + '.tmp')
                    try: src.backup(b)
                    finally: b.close(); src.close()
                try: _bk()
                except Exception as e:
                    try: os.remove(f + '.tmp')
                    except OSError: pass
                    for x in os.listdir(d):
                        if x.endswith('.db'): os.remove(os.path.join(d, x))
                    _bk()
                os.replace(f + '.tmp', f)
            if os.path.exists(f):   # bugünün yedeği varsa eskileri her turda silinir (eski sürümden kalan 30 günlük yedekler dahil)
                for x in os.listdir(d):
                    if (x.endswith('.db') and x != os.path.basename(f)) or x.endswith('.db.tmp'):
                        try: os.remove(os.path.join(d, x))
                        except OSError: pass
            if A.yedek2:   # ikinci yer (başka disk / ağ paylaşımı): aynı günlük kopya, yalnız son gün
                try:
                    os.makedirs(A.yedek2, exist_ok=True); f2 = os.path.join(A.yedek2, os.path.basename(f))
                    if os.path.exists(f) and not os.path.exists(f2): shutil.copy2(f, f2 + '.tmp'); os.replace(f2 + '.tmp', f2)
                    olds2 = sorted(x for x in os.listdir(A.yedek2) if x.startswith('tms_test_') and x.endswith('.db'))
                    for x in olds2[:-1]: os.remove(os.path.join(A.yedek2, x))
                    open(os.path.join(d, 'yedek2_durum.txt'), 'w', encoding='utf-8').write('son kopya: %s → %s\n' % (datetime.datetime.now().isoformat(timespec='seconds'), f2))
                except Exception as e:
                    open(os.path.join(d, 'yedek2_durum.txt'), 'w', encoding='utf-8').write('HATA %s: %s\n' % (datetime.datetime.now().isoformat(timespec='seconds'), e))
                    print('ikinci yedek hatası:', e)
            with LOCK: DB.execute('DELETE FROM sess WHERE t1 < ?', (time.time() - SESS_DAYS * 86400,)); DB.commit()
            with LOCK:   # değişiklik akışı: 3 günden eskisi silinir (veri kv tablosunda kalır)
                DB.execute('DELETE FROM chg WHERE t < ?', (time.time() - 3 * 86400,)); DB.commit()
        except Exception as e:
            print('yedek hatası:', e)
        time.sleep(3600)
threading.Thread(target=backup_loop, daemon=True).start()
DSTAT = {'t': 0, 'v': None, 'busy': False, 'yedek': 0}
def _dir_size(path):
    n = 0
    for root, _, fs in os.walk(path):
        for x in fs:
            try: n += os.path.getsize(os.path.join(root, x))
            except OSError: pass
    return n
def _disk_stats():
    try:
        DSTAT['yedek'] = _dir_size(os.path.join(A.data, 'yedek'))
        with RDB() as DBR:
            grp = {}; nb = bb = 0
            for typ, n, b in DBR.execute('SELECT type, COUNT(*), COALESCE(SUM(LENGTH(data)),0) FROM blob GROUP BY type'):
                g = 'video' if (typ or '').startswith('video') else 'foto' if (typ or '').startswith('image') else 'dosya'
                a = grp.setdefault(g, [0, 0]); a[0] += n; a[1] += b; nb += n; bb += b
            kvb = DBR.execute('SELECT COALESCE(SUM(LENGTH(CAST(v AS BLOB))),0) FROM kv').fetchone()[0]
        DSTAT['v'] = {'files': nb, 'filesBytes': bb, 'grp': grp, 'kv': kvb}; DSTAT['t'] = time.time()
    except Exception as e: print('disk dökümü hatası:', e)
    finally: DSTAT['busy'] = False
def disk_stats_kick():
    if DSTAT['busy'] or time.time() - DSTAT['t'] < 1800: return
    DSTAT['busy'] = True; threading.Thread(target=_disk_stats, daemon=True).start()
BACKUP_IN = {'mkdoc'}   # akışa girmeyen ama yedeğe giren depolar (Pazarlama › Proje Dokümanları)

def feed(store, k, dele):
    if store not in NOFEED:
        DB.execute('INSERT INTO chg (store,k,del,t) VALUES (?,?,?,?)', (store, k, 1 if dele else 0, time.time()))

sys.path.insert(0, HERE)
import tms_mkdoc
MK = None   # aşağıda (FAILS / too_many tanımlandıktan sonra) kurulur
try:
    import tms_5s
    S5 = tms_5s.Scanner(DB, LOCK, feed, A.s5)
except Exception as e:
    print('5S tarayıcı başlatılamadı:', e); tms_5s = None; S5 = None
MK = tms_mkdoc.MkDoc(DB, LOCK, A.data, too_many, FAILS)

LOGIN_HTML = """<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TMS Operasyon Merkezi · Giriş</title><link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/icon-180.png"><link rel="icon" type="image/png" href="/favicon.png"><meta name="theme-color" content="#0b2d50">
<style>*{box-sizing:border-box}html,body{margin:0;height:100%}body{display:grid;place-items:center;overflow:hidden;font:15px/1.4 Arial,Helvetica,sans-serif;color:#0f1c2a;background:radial-gradient(120% 90% at 50% 0%,#164b7d 0%,#0b2d50 45%,#061a2e 100%)}
#snow{position:fixed;inset:0;width:100%;height:100%;display:block}
form{position:relative;z-index:2;width:min(420px,calc(100vw - 32px));background:#fff;border-radius:16px;padding:30px 30px 24px;box-shadow:0 30px 80px rgba(0,0,0,.45);display:flex;flex-direction:column;gap:4px}
form img{display:block;width:210px;max-width:70%;margin:0 auto 6px}h1{margin:6px 0 14px;text-align:center;font-size:22px;letter-spacing:.02em;color:#0a2540}
label{font-size:12.5px;color:#46525e;font-weight:600}input{height:42px;border:1px solid #c9d3dd;border-radius:9px;padding:0 12px;font:inherit;font-size:15px;margin-bottom:10px}input:focus{outline:2px solid #1f7fc4;outline-offset:1px;border-color:#1f7fc4}
button{font:inherit;font-weight:700;height:44px;border-radius:9px;border:0;background:#0064a8;color:#fff;cursor:pointer}button:hover{background:#00548d}button.g{margin-top:8px;height:38px;background:transparent;border:1px solid #c9d3dd;color:#0a2540;font-weight:600}
#m{color:#b42318;font-size:13px;min-height:20px;text-align:center}.sig{position:fixed;right:14px;bottom:10px;z-index:2;font-size:10px;letter-spacing:.12em;color:#fff;opacity:.09;pointer-events:none}</style></head><body>
<canvas id="snow" aria-hidden="true"></canvas>
<form id="f" autocomplete="on"><img src="data:image/png;base64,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" alt="TMS"><h1>TMS Operasyon Merkezi</h1>
<label for="u">Kullanıcı adı</label><input id="u" name="username" autocomplete="username" autocapitalize="none" required>
<label for="p">Şifre</label><input id="p" name="password" type="password" autocomplete="current-password">
<div id="m" role="alert"></div><button type="submit">Giriş</button>__GUEST__</form><div class="sig">Made by Anıl Dikici</div>
<script>
const f=document.getElementById('f'),m=document.getElementById('m');
const sb=f.querySelector('button[type=submit]');let busy=false;
function st(t,c){m.style.color=c||'#b42318';m.textContent=t;}
async function go(b){if(busy)return;busy=true;sb.disabled=true;sb.style.opacity=.7;sb.textContent='Giriş yapılıyor…';st('');
try{const r=await fetch('/api/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});const j=await r.json().catch(()=>({}));
if(r.ok){sb.textContent='Program yükleniyor…';st('Giriş başarılı. Program açılıyor, birkaç saniye sürebilir; tekrar basmayın.','#1a7f37');location.replace('/app'+location.hash);return;}st(j.err||'Giriş yapılamadı.');}catch(e){st('Sunucuya ulaşılamıyor.');}
busy=false;sb.disabled=false;sb.style.opacity=1;sb.textContent='Giriş';}
f.addEventListener('submit',e=>{e.preventDefault();go({user:document.getElementById('u').value,pass:document.getElementById('p').value});});
const g=document.getElementById('g');if(g)g.onclick=()=>go({guest:true});document.getElementById('u').focus();

const Snow = (() => {
  const cv = document.getElementById('snow'), cx = cv.getContext('2d'); let W = 0, H = 0, flakes = [], raf = 0, on = false, last = 0, dpr = 1;
  function size() { dpr = Math.min(2, window.devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); }
  function mk(top) {
    const crystal = Math.random() < .16, r = crystal ? 7 + Math.random() * 12 : 1.2 + Math.pow(Math.random(), 2) * 6;
    return { x: Math.random() * W, y: top ? -20 - Math.random() * H : Math.random() * H, r, crystal, vy: (crystal ? 18 : 22) + r * (crystal ? 2.4 : 7) + Math.random() * 14,
      sw: .4 + Math.random() * 1.4, ph: Math.random() * 6.28, rot: Math.random() * 6.28, vr: (Math.random() - .5) * .6, a: crystal ? .55 + Math.random() * .35 : .35 + Math.random() * .6 };
  }
  function drawCrystal(f) {
    cx.save(); cx.translate(f.x, f.y); cx.rotate(f.rot); cx.strokeStyle = `rgba(255,255,255,${f.a})`; cx.lineWidth = Math.max(1, f.r / 9); cx.lineCap = 'round';
    for (let i = 0; i < 6; i++) { cx.beginPath(); cx.moveTo(0, 0); cx.lineTo(0, -f.r); cx.moveTo(0, -f.r * .55); cx.lineTo(f.r * .26, -f.r * .78); cx.moveTo(0, -f.r * .55); cx.lineTo(-f.r * .26, -f.r * .78); cx.moveTo(0, -f.r * .28); cx.lineTo(f.r * .16, -f.r * .42); cx.moveTo(0, -f.r * .28); cx.lineTo(-f.r * .16, -f.r * .42); cx.stroke(); cx.rotate(Math.PI / 3); }
    cx.restore();
  }
  function frameF(t) {
    const dt = Math.min(.05, (t - (last || t)) / 1000); last = t; cx.clearRect(0, 0, W, H);
    const wind = Math.sin(t / 4200) * 18;
    for (const f of flakes) {
      f.y += f.vy * dt; f.ph += dt * f.sw; f.x += (Math.sin(f.ph) * 22 + wind) * dt; f.rot += f.vr * dt;
      if (f.y - f.r > H) Object.assign(f, mk(true), { y: -f.r - 4 }); if (f.x < -30) f.x = W + 20; if (f.x > W + 30) f.x = -20;
      if (f.crystal) drawCrystal(f);
      else { const g = cx.createRadialGradient(f.x, f.y, 0, f.x, f.y, f.r); g.addColorStop(0, `rgba(255,255,255,${f.a})`); g.addColorStop(.6, `rgba(235,245,255,${f.a * .7})`); g.addColorStop(1, 'rgba(255,255,255,0)'); cx.fillStyle = g; cx.beginPath(); cx.arc(f.x, f.y, f.r, 0, 6.283); cx.fill(); }
    }
    if (on) raf = requestAnimationFrame(frameF);
  }
  function start() { if (on) return; on = true; size(); const n = Math.round(Math.min(260, Math.max(90, W * H / 6500))); flakes = Array.from({ length: n }, () => mk(false)); last = 0; raf = requestAnimationFrame(frameF); }
  function stop() { on = false; cancelAnimationFrame(raf); }
  window.addEventListener('resize', () => { if (on) size(); });
  return { start, stop };
})();
Snow.start();   // Windows'ta "animasyonları kapat" açıkken de kar yağsın
</script></body></html>"""
HTML_CACHE = {}   # (mtime, size) → (etag, ham, gzip)

def plan_real(path):
    """plan Excel yolu: Q:\\... / \\\\sunucu\\paylaşım\\... gibi Windows yollarını sunucunun bağlı klasörüne çevirir (5S / fotoğraf klasörleriyle aynı kural)"""
    path = (path or '').strip().strip('"').strip("'").strip()
    try:
        import tms_5s
        path = tms_5s.resolve(path)
    except Exception:
        pass
    if path and not os.path.isfile(path):   # ad küçük farklı yazılmışsa (boşluk, tire, büyük/küçük harf) aynı klasörde eşleşeni bul
        d, b = os.path.split(path); key = lambda x: re.sub(r'[\s_-]+', '', x).casefold()
        try:
            for e in os.listdir(d or '.'):
                if key(e) == key(b) and os.path.isfile(os.path.join(d, e)): return os.path.join(d, e)
        except OSError: pass
    return path

class H(BaseHTTPRequestHandler):
    server_version = 'TMS-KM'; sys_version = ''   # sürüm bilgisi dışarı verilmez
    def log_message(self, fmt, *a): pass
    def send(self, code, body=b'', ctype='application/json; charset=utf-8', cache=False, headers=None):
        if isinstance(body, str): body = body.encode('utf-8')
        gz = len(body) > 1400 and not ctype.startswith(('image/', 'video/', 'application/pdf', 'application/zip')) and 'gzip' in (self.headers.get('Accept-Encoding') or '')
        if gz: body = gzip.compress(body, 5)
        self.send_response(code)
        self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body)))
        if gz: self.send_header('Content-Encoding', 'gzip'); self.send_header('Vary', 'Accept-Encoding')
        self.send_header('Cache-Control', 'private, max-age=31536000, immutable' if cache else 'no-store')
        for k, v in (headers or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    # ---- oturum ----
    def ip(self): return self.client_address[0]
    # vekil (nginx / Cloudflare) başlıklarına yalnız istek yerel ağdan / aynı makineden geliyorsa güvenilir; internetten gelen sahte X-Forwarded-* yok sayılır
    def trusted(self): return private_ip(self.ip()) or self.ip() in VEKIL
    def is_https(self): return self.trusted() and (self.headers.get('X-Forwarded-Proto') or '').lower() == 'https'
    def proxied(self): return self.trusted() and bool(self.headers.get('X-Forwarded-For') or self.headers.get('X-Real-IP') or self.headers.get('Forwarded') or self.headers.get('CF-Connecting-IP'))
    def end_headers(self):
        # güvenlik başlıkları her yanıtta (nginx'te unutulsa da)
        self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('X-Frame-Options', 'SAMEORIGIN'); self.send_header('Referrer-Policy', 'same-origin')
        if self.is_https(): self.send_header('Strict-Transport-Security', 'max-age=31536000')
        super().end_headers()
    def insecure(self):
        """internetten doğrudan (vekilsiz, şifresiz) gelen istek: şifre ve oturum çerezi açık metin taşınır → HTTPS adresine yönlendir / reddet"""
        if A.duz_http == 'acik' or self.trusted(): return False
        host = (self.headers.get('Host') or '').split(':')[0]
        if self.command in ('GET', 'HEAD') and host and not re.match(r'^[0-9.]+$', host):
            self.send_response(301); self.send_header('Location', 'https://' + host + self.path); self.send_header('Content-Length', '0'); self.end_headers()
        else: self.send(403, json.dumps({'err': 'Bu adrese yalnız HTTPS ile bağlanılır: https://' + (host or 'kalite.tmsgrup.net')}, ensure_ascii=False))
        return True
    def guest_ok(self): return A.misafir == 'yerel' and not self.proxied() and private_ip(self.ip())
    def token(self):
        for part in (self.headers.get('Cookie') or '').split(';'):
            k, _, v = part.strip().partition('=')
            if k == 'tmss': return v
        return ''
    def who(self):
        """geçerli oturum: {uid, role, name} ya da None. Kullanıcı silinmiş / yetkisi alınmışsa oturum düşer."""
        if hasattr(self, '_who'): return self._who
        self._who = None; tok = self.token()
        if not tok or len(tok) > 100: return None
        with RDB() as DBR:   # sürüm 4: okuma kilitsiz; yalnız oturum silme / yenileme LOCK ile
            r = DBR.execute('SELECT uid,role,name,t1 FROM sess WHERE tok=?', (tok,)).fetchone()
            if not r or time.time() - r[3] > SESS_DAYS * 86400: return None
            uid, role, name = r[0], r[1], r[2]
            ud = users_ro(DBR) if uid != 'guest' else None
        if uid != 'guest' and not (ud is None and uid == 'u-adikici'):   # boş sunucuda ilk kurulum oturumu
            p = next((x for x in ((ud or {}).get('people') or []) if isinstance(x, dict) and x.get('id') == uid), None)
            if not p or p.get('role') not in ('admin', 'tester', 'punch') or not p.get('pass'):
                with LOCK: DB.execute('DELETE FROM sess WHERE tok=?', (tok,)); DB.commit()
                return None
            role, name = p.get('role'), p.get('name') or name
        elif not self.guest_ok(): return None   # misafir (ya da boş sunucudaki ilk kurulum oturumu): eskisi gibi
        if time.time() - r[3] > 600:
            with LOCK: DB.execute('UPDATE sess SET t1=?, role=? WHERE tok=?', (time.time(), role, tok)); DB.commit()
        self._who = {'uid': uid, 'role': role, 'name': name}; return self._who
    def cookie(self, tok, age):
        return 'tmss=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax%s' % (tok, age, '; Secure' if self.is_https() else '')
    def deny(self, code=401):
        return self.send(code, json.dumps({'err': 'oturum gerekli' if code == 401 else 'yetkiniz yok'}, ensure_ascii=False))
    def gate(self, write=False, admin=False):
        """True dönerse istek reddedildi (yanıt gönderildi)"""
        w = self.who()
        if not w: self.deny(401); return True
        if (write and w['role'] not in ('admin', 'tester', 'punch')) or (admin and w['role'] != 'admin'): self.deny(403); return True
        return False
    def redirect(self, loc):
        self.send_response(302); self.send_header('Location', loc); self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Length', '0'); self.end_headers()
    def serve_html(self):
        try: st = os.stat(A.html)
        except OSError: return self.send(500, 'HTML dosyası bulunamadı: ' + A.html, 'text/plain; charset=utf-8')
        key = (st.st_mtime, st.st_size); c = HTML_CACHE.get(key)
        if not c:
            raw = open(A.html, 'rb').read(); c = ('"%s"' % hashlib.sha1(raw).hexdigest()[:20], raw, gzip.compress(raw, 6)); HTML_CACHE.clear(); HTML_CACHE[key] = c
        etag, raw, gz = c
        if etag in (self.headers.get('If-None-Match') or ''):
            self.send_response(304); self.send_header('ETag', etag); self.send_header('Cache-Control', 'private, no-cache'); self.end_headers(); return
        use = 'gzip' in (self.headers.get('Accept-Encoding') or ''); body = gz if use else raw
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(body)))
        if use: self.send_header('Content-Encoding', 'gzip'); self.send_header('Vary', 'Accept-Encoding')
        self.send_header('ETag', etag); self.send_header('Cache-Control', 'private, no-cache'); self.end_headers(); self.wfile.write(body)
    def login(self):
        try: j = json.loads(self.body().decode('utf-8') or '{}')
        except Exception: return self.send(400, '{"err":"istek"}')
        if j.get('guest'):
            if not self.guest_ok(): return self.send(403, json.dumps({'err': 'İzleyici girişi yalnız şirket ağından açıktır.'}, ensure_ascii=False))
            uid, role, name = 'guest', 'guest', 'İzleyici'
        else:
            u = str(j.get('user') or '').strip(); pw = str(j.get('pass') or ''); key = (((self.headers.get('X-Forwarded-For') or '').split(',')[0].strip() or self.headers.get('X-Real-IP') or self.ip()) if self.proxied() else self.ip(), u.lower())
            if too_many(key): return self.send(429, json.dumps({'err': 'Çok fazla hatalı deneme. 10 dakika sonra tekrar deneyin.'}, ensure_ascii=False))
            with LOCK: doc = users_doc()
            people = [x for x in ((doc or {}).get('people') or []) if isinstance(x, dict)]
            if not any(x.get('user') and x.get('pass') and x.get('role') == 'admin' for x in people) and u.lower() == 'adikici' and pw == '1' and not doc:
                p = {'id': 'u-adikici', 'name': 'Anıl Dikici', 'role': 'admin', 'pass': 'x'}   # boş sunucu: ilk kurulum girişi (program kullanıcı listesini ilk açılışta yükler)
            else:
                p = next((x for x in people if (x.get('user') or '').lower() == u.lower() and x.get('role') in ('admin', 'tester', 'punch')), None)
                if not p or not check_pw(p.get('pass'), pw):
                    FAILS.setdefault(key, []).append(time.time()); time.sleep(0.4)
                    return self.send(401, json.dumps({'err': 'Kullanıcı adı veya şifre hatalı.'}, ensure_ascii=False))
                if not str(p.get('pass')).startswith('p3$'):   # eski özet: girişte güvenli biçime çevrilir
                    with LOCK:
                        d2 = users_doc()
                        for x in d2.get('people') or []:
                            if isinstance(x, dict) and x.get('id') == p.get('id'): x['pass'] = wrap(s2(pw))
                        DB.execute("UPDATE kv SET v=?, t=? WHERE store='hub' AND k='users'", (json.dumps(d2, ensure_ascii=False), time.time())); DB.commit()
            FAILS.pop(key, None); uid, role, name = p.get('id'), p.get('role'), p.get('name') or u
        tok = secrets.token_urlsafe(32)
        with LOCK:
            DB.execute('INSERT INTO sess VALUES (?,?,?,?,?,?,?)', (tok, uid, role, name, time.time(), time.time(), self.ip()))
            DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.ip(), 'login', '', uid)); DB.commit()
        return self.send(200, json.dumps({'ok': True, 'id': uid, 'role': role, 'name': name}, ensure_ascii=False), headers={'Set-Cookie': self.cookie(tok, SESS_DAYS * 86400)})
    def route(self):
        u = urlparse(self.path); parts = [unquote(p) for p in u.path.split('/') if p]
        return u, parts, {k: v[0] for k, v in parse_qs(u.query).items()}
    def body(self):
        n = int(self.headers.get('Content-Length') or 0)
        if n > MAX_BODY: raise ValueError('too large')
        return self.rfile.read(n)
    # ---- yedek (ZIP, akış halinde): eski /api/dump her şeyi belleğe alıp tek JSON yapıyordu; fotoğraflar büyüyünce
    #      vekil sunucu 60 sn'de 504 veriyordu ve sunucu bu sürede kilitli kalıyordu. ZIP hemen akmaya başlar, dosyalar tek tek okunur. ----
    def backup_zip(self):
        import zipfile
        class W:
            def __init__(s, f): s.f = f
            def write(s, b): s.f.write(b); return len(b)
            def flush(s): s.f.flush()
        with LOCK:
            kv = {}
            NB = tuple(NOFEED - BACKUP_IN)
            for st, k, v in DB.execute('SELECT store,k,v FROM kv WHERE store NOT IN (%s)' % ','.join('?' * len(NB)), NB):
                kv.setdefault(st, {})[k] = scrub_users(json.loads(v)) if (st, k) == ('hub', 'users') else json.loads(v)
            ids = [r[0] for r in DB.execute('SELECT id FROM blob')]
        docs = []   # Proje Dokümanları: diskteki dosyalar docs/<klasör>/<dosya>
        for dp, dn, fn in os.walk(MK.root):
            for x in fn:
                if not x.endswith('.part'): docs.append(os.path.relpath(os.path.join(dp, x), MK.root).replace(os.sep, '/'))
        self.close_connection = True
        self.send_response(200)
        self.send_header('Content-Type', 'application/zip')
        self.send_header('Content-Disposition', 'attachment; filename="TMS_Kalite_Merkezi_yedek_%s.zip"' % time.strftime('%Y-%m-%d_%H%M'))
        self.send_header('Cache-Control', 'no-store'); self.send_header('X-Accel-Buffering', 'no'); self.send_header('Connection', 'close')
        self.end_headers()
        types = {}
        try:
            with zipfile.ZipFile(W(self.wfile), 'w', zipfile.ZIP_STORED, allowZip64=True) as z:
                z.writestr('meta.json', json.dumps({'app': 'TMS Kalite Merkezi', 'kind': 'yedek-test-haric-zip', 'at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'blobs': len(ids)}, ensure_ascii=False))
                z.writestr(zipfile.ZipInfo('kv.json'), json.dumps(kv, ensure_ascii=False).encode('utf-8'), zipfile.ZIP_DEFLATED)
                kv = None
                for bid in ids:
                    with LOCK: r = DB.execute('SELECT type,data FROM blob WHERE id=?', (bid,)).fetchone()
                    if not r: continue
                    types[bid] = r[0] or ''
                    zi = zipfile.ZipInfo('blobs/' + bid); zi.file_size = len(r[1])
                    with z.open(zi, 'w', force_zip64=True) as f: f.write(bytes(r[1]))
                z.writestr('blobs.json', json.dumps(types))
                for rel in docs:
                    fp = os.path.join(MK.root, *rel.split('/'))
                    try: z.write(fp, 'docs/' + rel)
                    except OSError: pass
        except (BrokenPipeError, ConnectionResetError): pass
        with LOCK: DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.client_address[0], 'backup.zip', '*', str(len(ids)))); DB.commit()
    def restore_zip(self):
        import zipfile, tempfile, shutil
        n = int(self.headers.get('Content-Length') or 0)
        if n <= 0: return self.send(400, '{"err":"boş"}')
        tmp = tempfile.NamedTemporaryFile(prefix='tms_restore_', suffix='.zip', dir=A.data, delete=False)
        try:
            left = n
            while left > 0:
                b = self.rfile.read(min(left, 1 << 20))
                if not b: break
                tmp.write(b); left -= len(b)
            tmp.close()
            if left: return self.send(400, '{"err":"eksik yükleme"}')
            try: z = zipfile.ZipFile(tmp.name)
            except zipfile.BadZipFile: return self.send(400, json.dumps({'err': 'ZIP dosyası okunamadı'}, ensure_ascii=False))
            with z:
                try: meta = json.loads(z.read('meta.json')); kv = json.loads(z.read('kv.json')); types = json.loads(z.read('blobs.json'))
                except Exception: return self.send(400, json.dumps({'err': 'Bu dosya TMS Kalite Merkezi yedeği değil'}, ensure_ascii=False))
                if meta.get('app') != 'TMS Kalite Merkezi': return self.send(400, json.dumps({'err': 'Bu dosya TMS Kalite Merkezi yedeği değil'}, ensure_ascii=False))
                nk = nb = 0
                with LOCK:
                    for st, m in kv.items():
                        if not STORE_RE.match(st) or (st in NOFEED and st not in BACKUP_IN) or st == 'srvcfg': continue
                        for k, v in m.items():
                            if (st, k) == ('hub', 'users'): v = merge_users(v, users_doc())
                            DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', (st, k, json.dumps(v, ensure_ascii=False), time.time())); feed(st, k, False); nk += 1
                    DB.commit()
                for bid, typ in types.items():
                    if not re.match(r'^[A-Za-z0-9_-]{1,80}$', bid): continue
                    with LOCK:
                        if DB.execute('SELECT 1 FROM blob WHERE id=?', (bid,)).fetchone(): continue
                    data = z.read('blobs/' + bid)
                    with LOCK: DB.execute('INSERT OR IGNORE INTO blob VALUES (?,?,?,?)', (bid, typ, sqlite3.Binary(data), time.time())); DB.commit(); nb += 1
                for zi in z.infolist():   # Proje Dokümanları dosyaları
                    m = re.match(r'^docs/([a-f0-9]{8,40})/([a-f0-9]{8,40})$', zi.filename)
                    if not m: continue
                    out = os.path.join(MK.root, m.group(1), m.group(2))
                    if os.path.exists(out): continue
                    os.makedirs(os.path.dirname(out), exist_ok=True)
                    with z.open(zi) as src, open(out + '.part', 'wb') as dst: shutil.copyfileobj(src, dst, 1 << 20)
                    os.replace(out + '.part', out); nb += 1
                with LOCK: DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.client_address[0], 'restore.zip', '*', '%d kayıt, %d dosya' % (nk, nb))); DB.commit()
            return self.send(200, json.dumps({'ok': True, 'kv': nk, 'blobs': nb}))
        finally:
            try: os.unlink(tmp.name)
            except OSError: pass
    def push_api(self, op):
        """Web Push: key (açık anahtar) · sub (abone ol) · unsub · send (kişilere bildirim) · inbox (cihaz, metni çeker; oturum gerekmez, uç adresi gizlidir)"""
        try: j = json.loads(self.body().decode('utf-8') or '{}')
        except Exception: return self.send(400, '{"err":"json"}')
        if op == 'inbox':
            ep = str(j.get('endpoint') or '')[:1000]; sid = hashlib.sha256(ep.encode()).hexdigest()[:32]
            with LOCK:
                rows = DB.execute('SELECT title, body, url, tag FROM pushq WHERE sid=? ORDER BY t', (sid,)).fetchall()
                DB.execute('DELETE FROM pushq WHERE sid=?', (sid,)); DB.commit()
            return self.send(200, json.dumps([dict(zip(('title', 'body', 'url', 'tag'), r)) for r in rows], ensure_ascii=False))
        w = self.who()
        if not w or w['role'] == 'guest': return self.deny(401)
        if op == 'key':
            import tms_push; return self.send(200, json.dumps({'key': tms_push.keys(A.data)[1]}))
        if op in ('sub', 'unsub'):
            ep = str(((j.get('sub') or {}).get('endpoint')) or j.get('endpoint') or '')
            if not ep.startswith('https://') or len(ep) > 1000: return self.send(400, '{"err":"endpoint"}')
            sid = hashlib.sha256(ep.encode()).hexdigest()[:32]
            tags = ','.join(t for t in (j.get('tags') or []) if t in ('ik',))
            if tags and self.ik_ok() is not True: tags = ''
            with LOCK:
                if op == 'sub': DB.execute('INSERT OR REPLACE INTO push VALUES (?,?,?,?,?)', (sid, w['uid'], ep, tags, time.time()))
                else: DB.execute('DELETE FROM push WHERE id=?', (sid,))
                DB.commit()
            return self.send(200, '{"ok":true}')
        if op == 'remind':
            # punch hatırlatması: programı açık olan herhangi bir bilgisayar adayları gönderir; aynı hatırlatma (anahtar) 20 saatte en çok bir kez gider
            with REM_LOCK:
                now = time.time(); sent = 0; out = []
                with LOCK: r = DB.execute("SELECT v FROM kv WHERE store='pkrem' AND k='log'").fetchone()
                log = json.loads(r[0]) if r else {}
                for it in (j.get('items') or [])[:300]:
                    if not isinstance(it, dict): continue
                    key = str(it.get('key') or '')[:200]; to = [str(x) for x in (it.get('to') or [])][:5]
                    if not key or not to or now - float(log.get(key) or 0) < 20 * 3600: continue
                    log[key] = now; out.append(key)
                    u = str(it.get('url') or '/'); u = u if u.startswith('/') and not u.startswith('//') else '/'
                    sent += push_to(to, None, str(it.get('title') or 'Punch')[:120], str(it.get('body') or '')[:300], u[:300], 'pkr-' + key[-60:], skip=None) or 0
                if out:
                    log = {k: v for k, v in log.items() if now - float(v) < 30 * 86400}
                    with LOCK: DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', ('pkrem', 'log', json.dumps(log), now)); DB.commit()
            return self.send(200, json.dumps({'ok': True, 'keys': out, 'n': sent}))
        if op == 'send':
            k = w['uid']; now = time.time(); L = [t for t in PUSH_RATE.get(k, []) if now - t < 60]
            if len(L) >= 30: return self.send(429, json.dumps({'err': 'çok fazla bildirim'}, ensure_ascii=False))
            PUSH_RATE[k] = L + [now]
            to = [str(x) for x in (j.get('to') or [])][:50]
            u = str(j.get('url') or '/'); u = u[:300] if u.startswith('/') and not u.startswith('//') else '/'
            n = push_to(to, None, j.get('title') or 'TMS', j.get('body') or '', u, j.get('tag') or '', skip=None if j.get('self') else k)
            return self.send(200, json.dumps({'ok': True, 'n': n}))
        return self.send(404, '{"err":"yok"}')
    def mk_ok(self, write=False):
        """Pazarlama › Proje Dokümanları: yöneticiler ve kartına 'Proje Dokümanları' yetkisi verilmiş kişiler"""
        w = self.who()
        if not w or w['uid'] == 'guest': return False
        if w['role'] == 'admin': return True
        if write and w['role'] not in ('admin', 'tester'): return False
        with LOCK: d = users_doc() or {}
        pe = next((x for x in (d.get('people') or []) if isinstance(x, dict) and x.get('id') == w['uid']), None)
        if not pe: return False
        po = next((x for x in ((d.get('org') or {}).get('pos') or []) if isinstance(x, dict) and x.get('id') == pe.get('pos')), None)
        return bool(po and (po.get('tabs') or {}).get('mkdoc') in (('e', 'm') if write else ('e', 'v', 'm')))
    def ik_ok(self, write=False):
        """İnsan Kaynakları deposu: yöneticiler ve şemada kartına 'İnsan Kaynakları' yetkisi verilmiş kişiler"""
        w = self.who()
        if not w or w['uid'] == 'guest': return False
        # yöneticiler dahil: İnsan Kaynakları yalnız pozisyonunda İK yetkisi olana açılır (Ayarlar › Organizasyon)
        with LOCK: d = users_doc() or {}
        pe = next((x for x in (d.get('people') or []) if isinstance(x, dict) and x.get('id') == w['uid']), None)
        if not pe: return False
        po = next((x for x in ((d.get('org') or {}).get('pos') or []) if isinstance(x, dict) and x.get('id') == pe.get('pos')), None)
        return bool(po and (po.get('tabs') or {}).get('ik') in (('e', 'm') if write else ('e', 'v', 'm')))
    def aday(self, p, post=False):
        """aday DISC testi (QR): şifresiz; yalnız soruları gösterir ve cevabı kaydeder, sonucu asla göstermez"""
        tok = p[1] if len(p) > 1 else ''
        if not re.match(r'^[A-Za-z0-9_-]{16,64}$', tok): return self.send(404, '{"err":"Geçersiz QR kodu."}' if post or len(p) > 2 else '<!doctype html><meta charset="utf-8"><p style="font-family:Arial;padding:24px">Geçersiz QR kodu.</p>', 'application/json' if post or len(p) > 2 else 'text/html; charset=utf-8')
        with LOCK:
            rows = DB.execute("SELECT k,v FROM kv WHERE store='ik'").fetchall()
        recs = {}
        for k, v in rows:
            try: recs[k] = json.loads(v)
            except ValueError: pass
        cfg = recs.get('cfg') or {}
        gen = bool(cfg.get('gtok')) and hmac.compare_digest(str(cfg.get('gtok')), tok)   # tek sabit QR: her zaman açık
        per = None if gen else next((v for k, v in recs.items() if k.startswith('p:') and isinstance(v, dict) and v.get('tok') and hmac.compare_digest(str(v.get('tok')), tok)), None)
        done = bool(per and (per.get('answers') or per.get('nat')))
        off = False
        nf = 'Bu QR kodu şu an kapalı. Test için İnsan Kaynakları ile görüşün.' if off else 'Bu QR koduna ait kayıt bulunamadı ya da iptal edildi.'
        if not post and len(p) == 2:
            try: page = open(os.path.join(HERE, 'tms_aday.html'), encoding='utf-8').read()
            except OSError: return self.send(500, 'tms_aday.html bulunamadı', 'text/plain; charset=utf-8')
            return self.send(200, page, 'text/html; charset=utf-8')
        if not post and len(p) == 3 and p[2] == 'info':
            if not gen and not per: return self.send(404, json.dumps({'err': nf}, ensure_ascii=False))
            if done: return self.send(200, json.dumps({'done': True}, ensure_ascii=False))
            pos = sorted([{'id': v.get('id') or k[2:], 'dept': v.get('dept') or '', 'name': v.get('name') or '', 'o': v.get('ord') or 999} for k, v in recs.items() if k.startswith('q:') and isinstance(v, dict)], key=lambda x: (x['o'], x['name']))
            return self.send(200, json.dumps({'genel': gen, 'name': (per or {}).get('name', ''), 'pos': [] if per else [{'id': x['id'], 'dept': x['dept'], 'name': x['name']} for x in pos]}, ensure_ascii=False))
        if not post: return self.send(404, 'null')
        if not gen and not per: return self.send(404, json.dumps({'err': nf}, ensure_ascii=False))
        if done: return self.send(409, json.dumps({'err': 'Bu test daha önce tamamlandı.'}, ensure_ascii=False))
        key = ('aday', self.ip())
        if gen and too_many(key): return self.send(429, json.dumps({'err': 'Çok fazla deneme. Lütfen daha sonra tekrar deneyin.'}, ensure_ascii=False))
        try: j = json.loads(self.body().decode('utf-8') or '{}')
        except Exception: return self.send(400, '{"err":"json"}')
        A = j.get('answers')
        if not isinstance(A, list) or len(A) != 28 or not all(isinstance(a, list) and len(a) == 2 and a[0] in 'DISC' and a[1] in 'DISC' and len(a[0]) == 1 and len(a[1]) == 1 and a[0] != a[1] for a in A):
            return self.send(400, json.dumps({'err': 'Cevaplar eksik.'}, ensure_ascii=False))
        kv = j.get('kvkk') or {}; img = str(kv.get('imza') or '')
        if not j.get('consent') or not re.match(r'^data:image/png;base64,[A-Za-z0-9+/=]+$', img) or len(img) > 400000:
            return self.send(400, json.dumps({'err': 'KVKK onayı ve imza gerekli.'}, ensure_ascii=False))
        now = time.localtime(); today = time.strftime('%Y-%m-%d', now)
        if gen:
            nm = re.sub(r'\s+', ' ', str(j.get('name') or '')).strip()[:80]
            nm = ' '.join('-'.join((w[:1].replace('i', 'İ').replace('ı', 'I').upper() + w[1:].replace('I', 'ı').replace('İ', 'i').lower()) if w else w for w in t.split('-')) for t in nm.split(' '))   # Türkçe: her kelime büyük harfle başlar
            if len(nm) < 3: return self.send(400, json.dumps({'err': 'Ad soyad gerekli.'}, ensure_ascii=False))
            FAILS.setdefault(key, []).append(time.time())
            q0 = next((v for k, v in recs.items() if k.startswith('q:') and isinstance(v, dict) and (v.get('id') or k[2:]) == j.get('pos')), None)
            pid = 'p-' + secrets.token_hex(6)
            rec = {'id': pid, 'name': nm, 'ad': ' '.join(nm.split(' ')[:-1]) or nm, 'soyad': nm.split(' ')[-1] if ' ' in nm else '', 'type': 'calisan' if j.get('type') == 'calisan' else 'aday',
                   'pos': (q0 or {}).get('id', '') if q0 else '', 'dept': (q0 or {}).get('dept', '') if q0 else str(j.get('dept') or '')[:80], 'kayit': today, 'src': 'qr'}
        else:
            rec = dict(per); pid = rec.get('id')
        rec.update({'answers': A, 'date': today, 'dur': max(1, min(240, int(j.get('dur') or 1))), 'consent': True, 'done': 1, 'seen': 0, 'at': int(time.time() * 1000),
                    'kvkk': {'ad': str(kv.get('ad') or rec.get('name') or '')[:80], 'tarih': today, 'saat': time.strftime('%H:%M', now), 'imza': img, 'ver': str(kv.get('ver') or '')[:8]}})
        # kişiye özel QR tek kullanımlık: tamamlanınca 'done' ile kapanır
        with LOCK:
            DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', ('ik', 'p:' + pid, json.dumps(rec, ensure_ascii=False), time.time()))
            DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.ip(), 'aday', 'ik', pid)); DB.commit()
        push_to(tag='ik', title='İnsan Kaynakları', body='Yeni kişilik envanteri dolduruldu', url='/', ntag='ik-aday')   # isim yazılmaz: kilit ekranında görünür
        return self.send(200, '{"ok":true}')
    def okstore(self, p): return len(p) >= 3 and p[:2] == ['api', 'kv'] and STORE_RE.match(p[2]) and p[2] not in ('srvcfg', 'mkdoc')   # mkdoc: yalnız /api/mkdoc uçlarından (yetkili)   # srvcfg: yalnız sunucu ayarı, genel depodan okunmaz/yazılmaz

    def do_GET(self):
        if self.insecure(): return
        u, p, q = self.route()
        if len(p) == 2 and p[0] == 'lib' and p[1] in ('heic2any.min.js',):   # iPhone/Android HEIC fotoğrafını JPEG'e çeviren kütüphane (internet gerektirmez)
            try: data = open(os.path.join(HERE, 'lib', p[1]), 'rb').read()
            except OSError: return self.send(404, 'yok', 'text/plain; charset=utf-8')
            self.send_response(200); self.send_header('Content-Type', 'application/javascript; charset=utf-8'); self.send_header('Content-Length', str(len(data))); self.send_header('Cache-Control', 'public, max-age=604800'); self.end_headers(); self.wfile.write(data); return
        if p == ['app']:   # program ayrı adreste: tarayıcı önbelleği giriş sayfasıyla karışmaz, girişte 5 MB yeniden inmez (ETag → 304)
            if not self.who(): return self.redirect('/')
            return self.serve_html()
        if not p or p[0] in ('index.html', 'TMS_Kalite_Merkezi.html', 'TMS_Test_Izleme_Merkezi.html'):
            if self.who(): return self.redirect('/app' + (('?' + u.query) if getattr(u, 'query', '') else ''))
            if not self.who(): return self.send(200, LOGIN_HTML.replace('__GUEST__', '<button type="button" class="g" id="g">İzleyici olarak devam et</button>' if self.guest_ok() else ''), 'text/html; charset=utf-8')
            return self.serve_html()
        if len(p) == 1 and p[0] in ('icon-180.png', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png', 'apple-touch-icon-precomposed.png', 'favicon.png'):   # telefon ana ekran simgesi
            fn = {'apple-touch-icon.png': 'icon-180.png', 'apple-touch-icon-precomposed.png': 'icon-180.png', 'favicon.png': 'icon-192.png'}.get(p[0], p[0])
            try: return self.send(200, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn), 'rb').read(), 'image/png', cache=True)
            except OSError: return self.send(404, 'null')
        if p == ['manifest.webmanifest']:
            return self.send(200, json.dumps({'name': 'TMS Operasyon Merkezi', 'short_name': 'TMS', 'start_url': '/', 'scope': '/', 'display': 'standalone', 'background_color': '#ffffff', 'theme_color': '#0b2440',
                'icons': [{'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'}]}, ensure_ascii=False), 'application/manifest+json; charset=utf-8')
        if p == ['api', 'version']:   # telefonda ana ekrana eklenen uygulama yeni sürümü buradan anlar (Güncelle düğmesi)
            b = ''
            try:
                st = os.stat(A.html); v = '%d-%d' % (int(st.st_mtime), st.st_size)
                with open(A.html, 'rb') as f: m = re.search(rb'name="tms-build" content="([0-9A-Za-z_-]+)"', f.read(8192))
                if m: b = m.group(1).decode()
            except OSError: v = ''
            return self.send(200, json.dumps({'v': v, 'b': b}))
        if p == ['api', 'pwview']:   # görünür şifreler: yönetici herkesinkini, birim yöneticisi şemada altındaki kişilerinkini görür
            w = self.who()
            if not w or w['uid'] == 'guest': return self.deny(401)
            with LOCK: d = users_doc() or {}
            P = [x for x in (d.get('people') or []) if isinstance(x, dict)]; POS = [x for x in ((d.get('org') or {}).get('pos') or []) if isinstance(x, dict)]
            if w['role'] == 'admin': ids = set(x.get('id') for x in P)
            else:
                me = next((x for x in P if x.get('id') == w['uid']), None); ids = set()
                if me and me.get('pos'):
                    kids = {}; [kids.setdefault(x.get('parent'), []).append(x.get('id')) for x in POS]
                    st, sub = [me['pos']], set()
                    while st:
                        c = st.pop()
                        for k2 in kids.get(c, []):
                            if k2 not in sub: sub.add(k2); st.append(k2)
                    ids = set(x.get('id') for x in P if x.get('pos') in sub)
            return self.send(200, json.dumps({x['id']: {'user': x.get('user') or '', 'pwv': x.get('pwv') or '', 'at': x.get('pwvAt') or 0, 'set': bool(x.get('pass'))} for x in P if x.get('id') in ids}, ensure_ascii=False))
        if p == ['api', 'planfile']:   # planlama Excel'i sunucunun kendisinden okunur (tarayıcı izni gerekmez); yol: Ayarlar › Planlama ayarları
            if self.gate(): return
            with LOCK: r = DB.execute("SELECT v FROM kv WHERE store='srvcfg' AND k='planPath'").fetchone()
            raw = json.loads(r[0]) if r else ''
            path = plan_real(raw)
            if not path: return self.send(404, json.dumps({'err': '', 'raw': ''}, ensure_ascii=False))
            if not re.search(r'\.xls[xm]$', path, re.I): return self.send(400, json.dumps({'err': 'yalnız .xlsx / .xlsm'}, ensure_ascii=False))
            try:
                st = os.stat(path)
                if q.get('head'): return self.send(200, json.dumps({'path': path, 'raw': raw, 'mtime': int(st.st_mtime * 1000), 'size': st.st_size}))
                with open(path, 'rb') as f: data = f.read()
            except OSError as e:
                msg = ('ağ klasörü sunucuya bağlı değil: ' + '\\'.join(path.split('\\')[:4])) if os.name != 'nt' and path.startswith('\\') else 'dosya bulunamadı: ' + path
                return self.send(404, json.dumps({'err': msg, 'path': path, 'raw': raw}, ensure_ascii=False))
            return self.send(200, data, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', headers={'X-Mtime': str(int(st.st_mtime * 1000)), 'X-Name': re.sub(r'[^A-Za-z0-9 ._()-]', '_', os.path.basename(path))})
        if p == ['api', 'err']:
            if self.gate(admin=True): return
            with LOCK: rows = DB.execute('SELECT sig, app, msg, src, stack, n, t0, t1, users, ua FROM err ORDER BY n DESC, t1 DESC').fetchall()
            return self.send(200, json.dumps([dict(zip(('sig', 'app', 'msg', 'src', 'stack', 'n', 't0', 't1', 'users', 'ua'), r)) for r in rows], ensure_ascii=False))
        if p == ['sw.js']:   # yalnız bildirim göstermek için (önbellek tutmaz)
            return self.send(200, r"""self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('push',e=>{e.waitUntil((async()=>{let L=[];try{const s=await self.registration.pushManager.getSubscription();const r=await fetch('/api/push/inbox',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({endpoint:s?s.endpoint:''})});L=await r.json();}catch(x){}
if(!L||!L.length)L=[{title:'TMS Operasyon Merkezi',body:'Yeni bildiriminiz var',url:'/'}];
for(const m of L)await self.registration.showNotification(m.title||'TMS',{body:m.body||'',tag:m.tag||undefined,icon:'/icon-192.png',badge:'/icon-192.png',data:{url:m.url||'/'}});})());});
self.addEventListener('notificationclick',e=>{e.notification.close();const u=(e.notification.data&&e.notification.data.url)||'/';e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(async L=>{for(const c of L){try{c.postMessage({tmsgo:u});}catch(x){}if('focus' in c){await c.focus();return;}}return self.clients.openWindow(u);}));});""", 'text/javascript; charset=utf-8')
        if p == ['api', 'ping']: return self.send(200, json.dumps({'app': 'tms-tim', 'ver': 2, 'name': 'TMS Kalite Merkezi', 'build': 6, 'feat': ['mkdoc', 'pkrem', 'bkzip', 'blobpart2', 'dirs', 'topdf', 'auth', 'disk', 'version', 'sw', 'rpool']}))
        if p == ['api', 'me']:
            w = self.who(); return self.send(200, json.dumps(w, ensure_ascii=False)) if w else self.deny(401)
        if p and p[0] == 'q' and len(p) in (2, 3, 4):   # ürün üstündeki QR etiketi: şifresiz, yalnız görüntüleme; anahtar tahmin edilemez, yalnız o cihazın dosyası
            import html as _h
            E = lambda x: _h.escape(str(x if x is not None else ''))
            msg = lambda m: self.send(404, '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TMS</title><body style="font-family:Arial;padding:24px;text-align:center"><h2>TMS Kalite</h2><p>' + m + '</p></body>', 'text/html; charset=utf-8')
            if not re.match(r'^[A-Za-z0-9]{12,40}$', p[1]): return msg('Geçersiz QR kodu.')
            with LOCK: r = DB.execute("SELECT v FROM kv WHERE store='qr' AND k=?", (p[1],)).fetchone()
            try: j = json.loads(r[0]) if r else None
            except Exception: j = None
            if not j or j.get('off'): return msg('Bu QR koduna ait kayıt bulunamadı ya da iptal edildi.')
            forms = j.get('forms') or []
            def pdf(bid, name):
                with LOCK: b = DB.execute('SELECT type,data FROM blob WHERE id=?', (str(bid or ''),)).fetchone()
                if not b: return msg('Bu belge henüz hazır değil.')
                fn = re.sub(r'[^A-Za-z0-9_.-]', '_', name) + '.pdf'
                return self.send(200, bytes(b[1]), 'application/pdf', headers={'Content-Disposition': 'inline; filename="' + fn + '"'})
            with LOCK: DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.ip(), 'qr', 'qr', '/'.join(p[1:]))); DB.commit()
            sn = str(j.get('sn') or '')
            if len(p) == 3 and p[2] == 'dosya': return pdf(j.get('blob'), 'TMS_Kalite_Dosyasi_' + sn)
            if len(p) == 4 and p[2] == 'f' and p[3].isdigit() and int(p[3]) < len(forms): f = forms[int(p[3])]; return pdf(f.get('blob'), (f.get('code') or 'Form') + '_' + sn)
            if len(p) != 2: return msg('Belge bulunamadı.')
            dt = lambda t: time.strftime('%d.%m.%Y %H:%M', time.localtime((t or 0) / 1000)) if t else ''
            col = {'ok': '#1a7f37', 'bad': '#b42318', 'warn': '#946200'}
            rows = ''.join('<div class="it"><div><b>' + E(s.get('code')) + '</b> ' + E(s.get('tr')) + '</div><span style="color:' + col.get(s.get('c'), '#556') + ';font-weight:700">' + E(s.get('t')) + '</span></div>' for s in (j.get('steps') or []))
            fl = ''.join('<div class="it"><div><b>' + E(f.get('code')) + '</b> ' + E(f.get('tr')) + '<div class="m">' + E(f.get('res')) + ' · ' + E(dt(f.get('date'))) + ' · ' + E(f.get('by')) + '</div></div>' + ('<a class="b" href="/q/' + p[1] + ('/f/' + str(i) if f.get('blob') else '/dosya#page=' + str(int(f.get('page') or 1))) + '">Formu görüntüle</a>' if (f.get('blob') or f.get('page')) else '<span class="m">—</span>') + '</div>' for i, f in enumerate(forms))
            page = ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TMS · ' + E(sn) + '</title><style>'
                    'body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#eef2f6;color:#0b2545}header{background:#0b2545;color:#fff;padding:16px}header h1{margin:0;font-size:20px}header div{opacity:.85;font-size:14px;margin-top:4px}'
                    'main{padding:12px;max-width:720px;margin:0 auto}.c{background:#fff;border-radius:12px;padding:12px 14px;margin-bottom:12px;border:1px solid #dbe3ec}h2{font-size:15px;margin:0 0 8px}'
                    '.it{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:9px 0;border-top:1px solid #eef2f6}.it:first-of-type{border-top:0}.m{color:#667;font-size:12px;margin-top:2px}'
                    '.b{background:#0b5c9e;color:#fff;text-decoration:none;padding:9px 12px;border-radius:8px;font-weight:700;font-size:14px;white-space:nowrap}.big{display:block;text-align:center;margin-top:4px}</style></head><body>'
                    '<header><h1>Seri no ' + E(sn) + '</h1><div>' + E(j.get('mo')) + ' · Proje ' + E(j.get('pr')) + '</div><div>' + E(j.get('durum')) + '</div></header><main>'
                    '<div class="c"><h2>Doldurulan formlar (' + str(len(forms)) + ')</h2>' + (fl or '<div class="m">Henüz tamamlanan form yok.</div>') + '</div>'
                    '<div class="c"><h2>Proses rotası</h2>' + rows + '</div>'
                    '<div class="c"><a class="b big" href="/q/' + p[1] + '/dosya">Kalite dosyası (özet + punch\'lar) PDF</a><div class="m" style="margin-top:8px;text-align:center">Güncelleme: ' + E(dt(j.get('at'))) + ' · Yalnız görüntüleme</div></div></main></body></html>')
            return self.send(200, page, 'text/html; charset=utf-8')
        if p and p[0] == 'aday': return self.aday(p)
        if p and p[0] == 'p' and len(p) >= 2: return MK.portal(self, p, 'GET')   # müşteri: proje dokümanları (QR)
        if p and p[0] in ('api', '_blob') and self.gate(admin=(p in (['api', 'dump'], ['api', 'backup.zip']))): return
        if p == ['api', 'backup.zip']: return self.backup_zip()
        if p[:2] == ['api', 'mkdoc']: return MK.api(self, p, q, 'GET', self.mk_ok)
        if p == ['api', 'iknew']:   # İK bildirimi: QR'dan testi tamamlayan, henüz açılmamış adaylar (yalnız ad)
            if not self.ik_ok(): return self.send(200, '[]')
            with LOCK: rows = DB.execute("SELECT v FROM kv WHERE store='ik' AND k LIKE 'p:%'").fetchall()
            out = []
            for (v,) in rows:
                try: x = json.loads(v)
                except ValueError: continue
                if x.get('done') and not x.get('seen'): out.append({'id': x.get('id'), 'name': x.get('name'), 'at': x.get('at')})
            return self.send(200, json.dumps(out, ensure_ascii=False))
        if self.okstore(p) and p[2] == 'ik' and not self.ik_ok(): return self.deny(403)
        if p == ['api', 'disk']:   # disk doluluğu (Ayarlar'da gösterilir; %20'den az boş yer kalınca uyarı)
            # sürüm 4: disk / dosya boyutları anında; fotoğraf-video-kayıt dökümü (bütün tabloyu tarar) arka planda, 30 dakikada bir, kilitsiz
            try:
                t, u, fr = shutil.disk_usage(A.data)
                dbf = [os.path.join(A.data, x) for x in os.listdir(A.data) if x.endswith(('.db', '.db-wal', '.db-shm'))]
                disk_stats_kick()
                st = DSTAT.get('v') or {}
                return self.send(200, json.dumps({'total': t, 'used': u, 'free': fr, 'db': sum(os.path.getsize(x) for x in dbf), 'yedek': DSTAT.get('yedek', 0), 'files': st.get('files', 0), 'filesBytes': st.get('filesBytes', 0), 'grp': st.get('grp', {}), 'kv': st.get('kv', 0), 'statAt': DSTAT.get('t', 0), 'statBusy': DSTAT.get('busy', False), 'path': os.path.abspath(A.data)}))
            except Exception as e: return self.send(500, json.dumps({'err': str(e)}))
        if p == ['api', 'topdf']:
            try: import tms_pdf; ok = tms_pdf.available()
            except Exception: ok = False
            return self.send(200, json.dumps({'ok': ok}))
        if p == ['api', 'dirs'] and tms_5s and S5:   # klasör seçici (yalnız klasör adları)
            path = q.get('path', '')
            r = tms_5s.list_dirs(path) if path else {'path': '', 'ok': True, 'dirs': [], 'parent': ''}
            r['roots'] = tms_5s.roots(S5); r['auto'] = tms_5s.derive_photo(S5); r['sep'] = os.sep
            return self.send(200, json.dumps(r, ensure_ascii=False))
        if p == ['api', 'photo'] and tms_5s and S5:
            root = tms_5s.photo_root(S5)
            cfg = (S5.kv('hub', 'photo', {}) or {}).get('dir') or ''
            return self.send(200, json.dumps({'root': cfg or root, 'path': root, 'ok': os.path.isdir(root), 'os': os.name, 'user': os.environ.get('USERNAME') or os.environ.get('USER') or ''}, ensure_ascii=False))
        if p == ['api', 'mail']:
            c = tms_5s.mail_cfg(A.data) if tms_5s else None
            return self.send(200, json.dumps({'ok': bool(c), 'from': (c or {}).get('from') or (c or {}).get('user') or ''}))
        if p == ['api', 's5file'] and tms_5s:
            fp = tms_5s.source_path(S5, q.get('f', '')) if S5 else None
            if not fp: return self.send(404, '{"err":"yok"}')
            return self.send(200, open(fp, 'rb').read(), 'application/vnd.openxmlformats-officedocument.presentationml.presentation')
        if p == ['api', 'dump']:   # yedek: Test Merkezi kayıtları hariç
            with RDB() as DBR:   # sürüm 4: kilitsiz okuma
                kv = {}
                for st, k, v in DBR.execute('SELECT store,k,v FROM kv WHERE store NOT IN (%s)' % ','.join('?' * len(NOFEED)), tuple(NOFEED)): kv.setdefault(st, {})[k] = scrub_users(json.loads(v)) if (st, k) == ('hub', 'users') else json.loads(v)
                import base64
                bl = {r[0]: [r[1], base64.b64encode(bytes(r[2])).decode()] for r in DBR.execute('SELECT id,type,data FROM blob')}
            return self.send(200, json.dumps({'kv': kv, 'blobs': bl}, ensure_ascii=False))
        if p == ['api', 'changes']:
            since = int(q.get('since', '-1'))
            with RDB() as DBR:
                mx = DBR.execute('SELECT COALESCE(MAX(seq),0) FROM chg').fetchone()[0]
                if since < 0: return self.send(200, json.dumps({'seq': mx, 'items': []}))
                rows = DBR.execute('SELECT c.seq,c.store,c.k,c.del,kv.v FROM chg c LEFT JOIN kv ON kv.store=c.store AND kv.k=c.k WHERE c.seq>? ORDER BY c.seq LIMIT 800', (since,)).fetchall()
            last = rows[-1][0] if rows else max(since, 0)
            if not rows and since > mx: last = mx          # sunucu sıfırlandıysa
            items = ','.join('{"s":%s,"k":%s,"d":%d,"v":%s}' % (json.dumps(r[1]), json.dumps(r[2]), 1 if (r[3] or r[4] is None) else 0, scrub_json(r[1], r[2], r[4]) if (r[4] is not None and not r[3]) else 'null') for r in rows)
            return self.send(200, '{"seq":%d,"more":%s,"items":[%s]}' % (last, 'true' if len(rows) == 800 else 'false', items))
        if len(p) == 2 and p[0] == '_blob':
            with RDB() as DBR: r = DBR.execute('SELECT type,data FROM blob WHERE id=?', (p[1],)).fetchone()
            return self.send(200, bytes(r[1]), r[0] or 'application/octet-stream', cache=True) if r else self.send(404, 'null')
        if self.okstore(p):
            s = p[2]
            with RDB() as DBR:
                if len(p) == 4:
                    r = DBR.execute('SELECT v FROM kv WHERE store=? AND k=?', (s, p[3])).fetchone()
                    return self.send(200, scrub_json(s, p[3], r[0])) if r else self.send(404, 'null')
                if 'keys' in q:
                    return self.send(200, json.dumps([r[0] for r in DBR.execute('SELECT k FROM kv WHERE store=? ORDER BY k', (s,))]))
                if 'map' in q:
                    rows = DBR.execute('SELECT k,v FROM kv WHERE store=? ORDER BY k', (s,)).fetchall()
                    return self.send(200, '{' + ','.join(json.dumps(r[0]) + ':' + scrub_json(s, r[0], r[1]) for r in rows) + '}')
                if 'lo' in q:
                    rows = DBR.execute('SELECT v FROM kv WHERE store=? AND k>=? AND k<=? ORDER BY k', (s, q['lo'], q.get('hi', '\uffff'))).fetchall()
                else:
                    rows = DBR.execute('SELECT k,v FROM kv WHERE store=? ORDER BY k', (s,)).fetchall()
                    return self.send(200, '[' + ','.join(scrub_json(s, r[0], r[1]) for r in rows) + ']')
            return self.send(200, '[' + ','.join(r[0] for r in rows) + ']')
        self.send(404, 'null')

    def do_POST(self):
        if self.insecure(): return
        u, p, q = self.route()
        if p == ['api', 'login']: return self.login()
        if p and p[0] == 'aday' and len(p) == 2: return self.aday(p, post=True)
        if p and p[0] == 'p' and len(p) == 3 and p[2] == 'login': return MK.portal(self, p, 'POST')
        if p[:2] == ['api', 'mkdoc']: return self.gate() or MK.api(self, p, q, 'POST', self.mk_ok)
        if p[:2] == ['api', 'push']: return self.push_api(p[2] if len(p) > 2 else '')
        if p == ['api', 'logout']:
            tok = self.token()
            if tok:
                with LOCK: DB.execute('DELETE FROM sess WHERE tok=?', (tok,)); DB.commit()
            return self.send(200, '{"ok":true}', headers={'Set-Cookie': self.cookie('', 0)})
        if p == ['api', 'account']:   # kişi kendi kullanıcı adını / şifresini değiştirir
            w = self.who()
            if not w or w['uid'] == 'guest': return self.deny(401)
            try: j = json.loads(self.body().decode('utf-8') or '{}')
            except Exception: return self.send(400, '{"err":"istek"}')
            nu = str(j.get('user') or '').strip(); npw = str(j.get('pass') or ''); old = str(j.get('old') or '')
            with LOCK:
                d = users_doc() or {}; P = [x for x in (d.get('people') or []) if isinstance(x, dict)]
                me = next((x for x in P if x.get('id') == w['uid']), None)
                if not me: return self.send(404, json.dumps({'err': 'kullanıcı bulunamadı'}, ensure_ascii=False))
                if not check_pw(me.get('pass'), old): return self.send(403, json.dumps({'err': 'Mevcut şifre yanlış.'}, ensure_ascii=False))
                if nu:
                    if not re.match(r'^[A-Za-z0-9._-]{2,40}$', nu): return self.send(400, json.dumps({'err': 'Kullanıcı adı 2–40 karakter: harf, rakam, nokta, tire.'}, ensure_ascii=False))
                    if any((x.get('user') or '').lower() == nu.lower() and x.get('id') != me.get('id') for x in P): return self.send(409, json.dumps({'err': 'Bu kullanıcı adı başkasında.'}, ensure_ascii=False))
                    me['user'] = nu
                if npw:
                    if len(npw) < 4: return self.send(400, json.dumps({'err': 'Şifre en az 4 karakter olmalı.'}, ensure_ascii=False))
                    me['pass'] = wrap(s2(npw)); me['pwv'] = npw; me['pwvAt'] = time.time()
                DB.execute("UPDATE kv SET v=?, t=? WHERE store='hub' AND k='users'", (json.dumps(d, ensure_ascii=False), time.time())); DB.commit()
            return self.send(200, json.dumps({'ok': True, 'user': me.get('user')}, ensure_ascii=False))
        if p == ['api', 'planpath']:
            if self.gate(admin=True): return
            try: j = json.loads(self.body().decode('utf-8') or '{}')
            except Exception: return self.send(400, '{"err":"json"}')
            path = str(j.get('path') or '').strip().strip('"').strip("'").strip()
            if path and not re.search(r'\.xls[xm]$', path, re.I): return self.send(400, json.dumps({'err': 'yalnız .xlsx / .xlsm dosyası'}, ensure_ascii=False))
            with LOCK: DB.execute("INSERT OR REPLACE INTO kv VALUES ('srvcfg','planPath',?,?)", (json.dumps(path), time.time())); DB.commit()
            real = plan_real(path); ok = bool(real) and os.path.isfile(real)
            return self.send(200, json.dumps({'ok': True, 'found': ok, 'real': real}, ensure_ascii=False))
        if p == ['api', 'err']:   # programdaki JS hataları: kullanıcıların ekranında olan hatalar burada toplanır (Ayarlar > Hata kayıtları)
            w = self.who()
            if not w: return self.deny(401)
            try: j = json.loads(self.body().decode('utf-8') or '{}')
            except Exception: return self.send(400, '{"err":"json"}')
            app, msg, src, stk = (str(j.get(k) or '')[:L] for k, L in (('app', 40), ('msg', 500), ('src', 200), ('stack', 2000)))
            sig = hashlib.sha1((app + '|' + msg + '|' + src).encode('utf-8')).hexdigest()[:20]; now = time.time(); nm = w.get('name') or w.get('uid') or ''
            with LOCK:
                r = DB.execute('SELECT n, users FROM err WHERE sig=?', (sig,)).fetchone()
                if r:
                    us = set(filter(None, (r[1] or '').split('|'))); us.add(nm)
                    DB.execute('UPDATE err SET n=n+1, t1=?, users=?, ua=? WHERE sig=?', (now, '|'.join(sorted(us))[:500], str(self.headers.get('User-Agent') or '')[:200], sig))
                else:
                    if DB.execute('SELECT COUNT(*) FROM err').fetchone()[0] < 2000:
                        DB.execute('INSERT INTO err VALUES (?,?,?,?,?,?,?,?,?,?)', (sig, app, msg, src, stk, 1, now, now, nm, str(self.headers.get('User-Agent') or '')[:200]))
                DB.commit()
            return self.send(200, '{"ok":true}')
        if self.gate(write=True, admin=(p in (['api', 'restore'], ['api', 'restore.zip']))): return
        if p == ['api', 'restore.zip']: return self.restore_zip()
        if p == ['api', 'blobpart']:   # büyük dosya parça parça (araya giren vekil sunucunun boyut sınırına takılmaz); parçalar aynı anda gelebilir
            up = q.get('up', '')
            if not re.match(r'^[0-9a-f]{16,40}$', up): return self.send(400, '{"err":"id"}')
            d = os.path.join(A.data, 'yukleme', up); os.makedirs(d, exist_ok=True)
            if q.get('done') == '1':   # bütün parçalar geldi: sırayla birleştir
                n = int(q.get('n') or 0); parts = [os.path.join(d, '%06d' % i) for i in range(n)]
                if not n or not all(os.path.exists(x) for x in parts): return self.send(409, '{"err":"missing"}')
                data = b''.join(open(x, 'rb').read() for x in parts)
                import shutil; shutil.rmtree(d, ignore_errors=True); bid = uuid.uuid4().hex
                with LOCK:
                    DB.execute('INSERT INTO blob VALUES (?,?,?,?)', (bid, q.get('type') or 'application/octet-stream', sqlite3.Binary(data), time.time())); DB.commit()
                return self.send(200, json.dumps({'id': bid}))
            try: data = self.body()
            except ValueError: return self.send(413, '{"err":"too_large"}')
            i = int(q.get('i') or 0)
            if i > 2000: return self.send(413, '{"err":"too_large"}')
            with open(os.path.join(d, '%06d' % i), 'wb') as f: f.write(data)
            return self.send(200, '{"ok":true}')
        if p == ['api', 'restore']:
            n = int(self.headers.get('Content-Length') or 0)
            if n > 2 * 1024 * 1024 * 1024: return self.send(413, '{"err":"too_large"}')
            try: j = json.loads(self.rfile.read(n).decode('utf-8'))
            except ValueError: return self.send(400, '{"err":"json"}')
            import base64
            with LOCK:
                for st, m in (j.get('kv') or {}).items():
                    if not STORE_RE.match(st) or st in NOFEED or st == 'srvcfg': continue
                    for k, v in m.items():
                        if (st, k) == ('hub', 'users'): v = merge_users(v, users_doc())
                        DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', (st, k, json.dumps(v, ensure_ascii=False), time.time())); feed(st, k, False)
                for bid, (typ, b64) in (j.get('blobs') or {}).items():
                    DB.execute('INSERT OR IGNORE INTO blob VALUES (?,?,?,?)', (bid, typ, sqlite3.Binary(base64.b64decode(b64)), time.time()))
                DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.client_address[0], 'restore', '*', ''))
                DB.commit()
            return self.send(200, '{"ok":true}')
        if p == ['api', 'photo'] and tms_5s and S5:
            try:
                data = self.body()
                rel = tms_5s.save_photo(S5, q.get('pr', ''), q.get('sn', ''), q.get('kind', 'once'), data)
            except Exception as e: return self.send(500, json.dumps({'err': str(e)}, ensure_ascii=False))
            return self.send(200, json.dumps({'ok': True, 'path': rel}, ensure_ascii=False))
        if p == ['api', 's5scan']:
            if S5: S5.ev.set()
            return self.send(200, json.dumps({'ok': bool(S5)}))
        if p == ['api', 'mail']:
            try: req = json.loads(self.body().decode('utf-8')); tms_5s.send_mail(A.data, req)
            except Exception as e: return self.send(500, json.dumps({'err': str(e)}))
            return self.send(200, '{"ok":true}')
        if p == ['api', 'topdf']:   # Word / Excel → PDF (LibreOffice; biçim aynı kalır)
            try:
                import tms_pdf; data = self.body(); ext = q.get('ext', 'docx')
                with PDF_LOCK: pdf = tms_pdf.convert(data, ext)
            except ValueError: return self.send(413, '{"err":"too_large"}')
            except Exception as e: return self.send(500, json.dumps({'err': str(e)}, ensure_ascii=False))
            return self.send(200, pdf, 'application/pdf')
        if p == ['api', 'blob']:
            try: data = self.body()
            except ValueError: return self.send(413, '{"err":"too_large"}')
            bid = uuid.uuid4().hex
            with LOCK:
                DB.execute('INSERT INTO blob VALUES (?,?,?,?)', (bid, self.headers.get('Content-Type') or 'application/octet-stream', sqlite3.Binary(data), time.time())); DB.commit()
            return self.send(200, json.dumps({'id': bid}))
        self.send(404, 'null')

    def do_PUT(self):
        if self.insecure(): return
        u, p, q = self.route()
        if len(p) == 4 and self.okstore(p):
            if self.gate(write=True, admin=(p[2] == 'hub' and p[3] == 'users')): return
            if p[2] == 'ik' and not self.ik_ok(True): return self.deny(403)
            try: body = self.body().decode('utf-8')
            except ValueError: return self.send(413, '{"err":"too_large"}')
            try: jv = json.loads(body)
            except ValueError: return self.send(400, '{"err":"json"}')
            with LOCK:
                if p[2] == 'hub' and p[3] == 'users': body = json.dumps(merge_users(jv, users_doc()), ensure_ascii=False)
                DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', (p[2], p[3], body, time.time()))
                feed(p[2], p[3], False)
                if p[2] in ('tests', 'hub'): DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.client_address[0], 'put ' + (self.who() or {}).get('uid', ''), p[2], p[3]))
                DB.commit()
            return self.send(200, '{}')
        if p and p[0] == 'api' and self.gate(): return
        self.send(404, 'null')

    def do_DELETE(self):
        if self.insecure(): return
        u, p, q = self.route()
        if p == ['api', 'err']:
            if self.gate(admin=True): return
            with LOCK:
                if q.get('sig'): DB.execute('DELETE FROM err WHERE sig=?', (q.get('sig'),))
                else: DB.execute('DELETE FROM err')
                DB.commit()
            return self.send(200, '{"ok":true}')
        if p[:2] == ['api', 'mkdoc']: return self.gate() or MK.api(self, p, q, 'DELETE', self.mk_ok)
        if self.gate(write=True): return
        if p[:2] == ['api', 'blob'] and len(p) == 3:
            with LOCK: DB.execute('DELETE FROM blob WHERE id=?', (p[2],)); DB.commit()
            return self.send(200, '{}')
        if self.okstore(p):
            if p[2] == 'ik' and not self.ik_ok(True): return self.deny(403)
            with LOCK:
                if len(p) == 4:
                    if p[2] == 'hub' and p[3] == 'users': return self.deny(403)
                    DB.execute('DELETE FROM kv WHERE store=? AND k=?', (p[2], p[3])); feed(p[2], p[3], True)
                elif 'lo' in q:
                    if p[2] == 'hub': return self.deny(403)
                    DB.execute('DELETE FROM kv WHERE store=? AND k>=? AND k<=?', (p[2], q['lo'], q.get('hi', '\uffff')))
                else: return self.send(400, '{"err":"range"}')
                DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), self.client_address[0], 'del', p[2], p[3] if len(p) == 4 else q.get('lo')))
                DB.commit()
            return self.send(200, '{}')
        self.send(404, 'null')

if __name__ == '__main__':
    srv = ThreadingHTTPServer(('0.0.0.0', A.port), H)
    import socket
    try: ip = socket.gethostbyname(socket.gethostname())
    except OSError: ip = 'sunucu-ip'
    print('TMS Operasyon Merkezi sunucusu çalışıyor')
    print('  Adres : http://%s:%d   (bu bilgisayarda: http://localhost:%d)' % (ip, A.port, A.port))
    print('  Veri  :', DBF)
    print('  Sayfa :', A.html)
    print('  Yedek (son 1 gün):', os.path.join(A.data, 'yedek') + ('  +  ' + A.yedek2 if A.yedek2 else '   (ikinci yedek yeri yok: --yedek2 ile verin)'))
    print('  Güvenlik: internetten düz HTTP %s · güvenilen vekil: yerel ağ%s' % ('HTTPS adresine yönlendirilir' if A.duz_http == 'kapali' else 'AÇIK (önerilmez)', (' + ' + ', '.join(sorted(VEKIL))) if VEKIL else ''))
    print('  Giriş : sunucuda (oturum çerezi, %d gün) · izleyici girişi: %s' % (SESS_DAYS, 'yalnız yerel ağdan' if A.misafir == 'yerel' else 'kapalı'))
    print('Kapatmak için bu pencereyi kapatın veya Ctrl+C.')
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
