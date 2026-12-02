# -*- coding: utf-8 -*-
"""TMS Kalite Merkezi – 5S klasör tarayıcı ve e-posta gönderici (tms_sunucu.py tarafından yüklenir).

5S: Programda Ayarlar › 5S bölümünde girilen klasör (sunucunun gördüğü yol, ör. \\\\dosya-sunucu\\Q\\KALITE\\...\\18_5S)
10 dakikada bir taranır. Kalite kontrolün alanlarındaki (Kalite Alanı ve Son Kontrol / Sundurma, AR-GE Test Odası …)
yeni veya değişen "5S Öncesi-Sonrası" PowerPoint dosyaları okunur; her slayttaki aksiyon, öncesi ve sonrası fotoğraflarıyla
5S sekmesine düşer. Sonrası fotoğrafı olan aksiyon otomatik kabul edilir (kapandı).

E-posta: <veri>\\smtp.json dosyası varsa /api/mail ile e-posta (PowerPoint ekiyle) gönderilir. Örnek smtp.json:
  {"host": "smtp.office365.com", "port": 587, "starttls": true, "user": "kalite@firma.com", "password": "…", "from": "kalite@firma.com"}
"""
import os, re, io, json, time, uuid, zipfile, threading, smtplib, posixpath
import xml.etree.ElementTree as ET
from email.message import EmailMessage

NA = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
NR = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
NP = '{http://schemas.openxmlformats.org/presentationml/2006/main}'
NREL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
MY_DEFAULT = re.compile(r'kalite|son kontrol|sundurma|ar-?ge', re.I)

def tr_lower(s): return str(s or '').replace('I', 'ı').replace('İ', 'i').lower()
def norm(s): return re.sub(r'[^a-z0-9çğıöşü]+', ' ', tr_lower(s)).strip()
def hash_id(s):
    h = 2166136261
    b = s.encode('utf-16-le')
    for i in range(0, len(b), 2):
        h ^= b[i] | (b[i + 1] << 8); h = (h * 16777619) & 0xffffffff
    d = '0123456789abcdefghijklmnopqrstuvwxyz'; o = ''
    while True:
        h, r = divmod(h, 36); o = d[r] + o
        if not h: break
    return 'x' + o
def tr_date(s):
    m = re.search(r'(\d{1,2})[./-](\d{1,2})[./-](\d{4})', str(s or ''))
    return '%s-%02d-%02d' % (m.group(3), int(m.group(2)), int(m.group(1))) if m else ''
def txt(el):
    return '\n'.join(''.join(t.text or '' for t in p.iter(NA + 't')) for p in el.iter(NA + 'p')).strip()
def rels(z, path):
    if path not in z.namelist(): return {}
    return {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read(path)).iter(NREL + 'Relationship')}

def _xfrm(el):
    x = el.find('.//' + NA + 'xfrm')
    if x is None: x = el.find('.//' + NP + 'xfrm')
    if x is None: return None
    o, e = x.find(NA + 'off'), x.find(NA + 'ext')
    if o is None or e is None: return None
    return [float(o.get('x')), float(o.get('y')), float(e.get('cx')), float(e.get('cy'))]
def abs_box(el, parents):
    b = None
    if el.tag == NP + 'pic': sp = el.find(NP + 'spPr'); b = _xfrm(sp) if sp is not None else None
    elif el.tag == NP + 'graphicFrame':
        x = el.find(NP + 'xfrm')
        if x is not None:
            o, e = x.find(NA + 'off'), x.find(NA + 'ext'); b = [float(o.get('x')), float(o.get('y')), float(e.get('cx')), float(e.get('cy'))]
    if b is None: return None
    p = parents.get(el)
    while p is not None:
        if p.tag == NP + 'grpSp':
            gp = p.find(NP + 'grpSpPr'); g = gp.find(NA + 'xfrm') if gp is not None else None
            if g is not None and g.find(NA + 'chOff') is not None:
                o, e, co, ce = g.find(NA + 'off'), g.find(NA + 'ext'), g.find(NA + 'chOff'), g.find(NA + 'chExt')
                sx = float(e.get('cx')) / (float(ce.get('cx')) or 1); sy = float(e.get('cy')) / (float(ce.get('cy')) or 1)
                b = [float(o.get('x')) + (b[0] - float(co.get('x'))) * sx, float(o.get('y')) + (b[1] - float(co.get('y'))) * sy, b[2] * sx, b[3] * sy]
        p = parents.get(p)
    return b

def parse_pptx(path):
    z = zipfile.ZipFile(path)
    pres = ET.fromstring(z.read('ppt/presentation.xml')); sz = pres.find(NP + 'sldSz'); W = float(sz.get('cx')) if sz is not None else 12192000.0
    pr = rels(z, 'ppt/_rels/presentation.xml.rels')
    order = ['ppt/' + re.sub(r'^/?ppt/', '', pr[s.get(NR + 'id')]) for s in pres.iter(NP + 'sldId')]
    cover, items = {}, []
    for si, sp in enumerate(order):
        if sp not in z.namelist(): continue
        doc = ET.fromstring(z.read(sp)); parents = {c: p for p in doc.iter() for c in p}
        rl = rels(z, re.sub(r'slides/(slide\d+\.xml)$', r'slides/_rels/\1.rels', sp))
        allt = txt(doc)
        if re.search(r'Denetim Tarihi', allt, re.I) and not re.search(r'AKSİYON AÇIKLAMASI', allt, re.I):
            def g(r):
                m = re.search(r, allt, re.I); return m.group(1) if m else ''
            cover['audit'] = tr_date(g(r'Denetim Tarihi\s*:?\s*([0-9./-]+)')); cover['follow'] = tr_date(g(r'Takip denetimi Tarihi\s*:?\s*([0-9./-]+)'))
            cover['area'] = g(r'Denetlenen Alan\s*:\s*([^\n]+)').strip(); cover['auditor'] = g(r'Denetçi\s*:\s*([^\n]+)').strip(); continue
        cells = [t for t in (txt(c) for c in doc.iter(NA + 'tc')) if t] + [t for t in (txt(c) for c in doc.iter(NP + 'sp')) if t]
        def val(rx):
            for c in cells:
                m = re.search(rx, c, re.I)
                v = re.sub(r'^[\s:]+', '', m.group(1)).strip() if m else ''
                if v: return v
            return ''
        desc = re.sub(r'\s+', ' ', val(r'AKSİYON AÇIKLAMASI\s*:([\s\S]*)'))
        pics = list(doc.iter(NP + 'pic'))
        if not desc and not pics: continue
        split = W / 2
        for gf in doc.iter(NP + 'graphicFrame'):
            if not re.search(r'ÖNCES', txt(gf), re.I): continue
            b = abs_box(gf, parents); cols = [float(c.get('w')) for c in gf.iter(NA + 'gridCol')]
            if b and len(cols) >= 2: split = b[0] + b[2] * cols[0] / sum(cols); break
        before, after = [], []
        for p in pics:
            bl = p.find('.//' + NA + 'blip')
            if bl is None: continue
            tg = rl.get(bl.get(NR + 'embed'))
            if not tg: continue
            mp = posixpath.normpath(posixpath.join(posixpath.dirname(sp), tg)) if not tg.startswith('/') else tg.lstrip('/')
            b = abs_box(p, parents)
            (after if b and b[0] + b[2] / 2 > split else before).append(mp)
        items.append({'si': si + 1, 'desc': desc, 'date': tr_date(val(r'^TARİH\s*:(.*)')), 'owner': val(r'ALAN SORUMLUSU\s*:(.*)'), 'area': val(r'ÇALIŞMA ALANI\s*:(.*)'), 'before': before, 'after': after})
    return z, cover, items

def shrink(data):
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data)); im = im.convert('RGB'); im.thumbnail((1400, 1400))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=82); return b.getvalue(), 'image/jpeg'
    except Exception:
        return data, 'image/jpeg' if data[:3] == b'\xff\xd8\xff' else 'image/png'

class Scanner:
    def __init__(self, db, lock, feed, cli_dir=None):
        self.db, self.lock, self.feed, self.cli_dir = db, lock, feed, cli_dir
        self.ev = threading.Event()
        threading.Thread(target=self.loop, daemon=True).start()
    def kv(self, store, k, default=None):
        with self.lock: r = self.db.execute('SELECT v FROM kv WHERE store=? AND k=?', (store, k)).fetchone()
        return json.loads(r[0]) if r else default
    def put(self, store, k, v, feed=True):
        with self.lock:
            self.db.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', (store, k, json.dumps(v, ensure_ascii=False), time.time()))
            if feed: self.feed(store, k, False)
            self.db.commit()
    def blob(self, data, typ):
        bid = uuid.uuid4().hex
        with self.lock: self.db.execute('INSERT INTO blob VALUES (?,?,?,?)', (bid, typ, data, time.time())); self.db.commit()
        return bid
    def loop(self):
        time.sleep(20)
        while True:
            try: self.scan()
            except Exception as e:
                try: self.put('s5', 'scan', {'at': time.time() * 1000, 'err': str(e)})
                except Exception: pass
            self.ev.wait(600); self.ev.clear()
    def scan(self):
        cfg = self.kv('s5', 'cfg', {}) or {}
        d = (cfg.get('dir') or self.cli_dir or '').strip() or r'\\192.168.1.241\tms_company\KALITE\KALİTE - SİSTEM\UYGULAMALAR\18_5S'
        d = resolve(d)
        if not d: return
        if not os.path.isdir(d): self.put('s5', 'scan', {'at': time.time() * 1000, 'dir': d, 'err': 'Sunucu bu klasörü göremiyor'}); return
        my = [norm(x) for x in (cfg.get('my') or [])]; no = [norm(x) for x in (cfg.get('notmy') or [])]
        ismy = lambda a: norm(a) not in no and (norm(a) in my or bool(MY_DEFAULT.search(a)))
        seen = self.kv('s5x', 'files', {}) or {}
        users = (self.kv('hub', 'users', {}) or {}).get('people', [])
        n_files = n_new = 0; errs = []
        for root, dirs, files in os.walk(d):
            for f in files:
                if not f.lower().endswith('.pptx') or f.startswith('~$'): continue
                full = os.path.join(root, f); rel = os.path.relpath(full, d).replace('\\', '/')
                parts = rel.split('/'); yi = next((i for i, x in enumerate(parts) if re.fullmatch(r'20\d\d', x)), -1)
                fa = parts[yi + 1] if yi >= 0 and len(parts) > yi + 2 else (parts[-3] if len(parts) > 2 else '')
                if not fa or not ismy(fa): continue
                try: st = os.stat(full)
                except OSError: continue
                sig = [int(st.st_mtime), st.st_size]
                if seen.get(rel) == sig: continue
                n_files += 1
                try: n_new += self.import_file(full, rel, fa, users)
                except Exception as e: errs.append(f + ': ' + str(e)); continue
                seen[rel] = sig; self.put('s5x', 'files', seen, feed=False)
        self.put('s5', 'scan', {'at': time.time() * 1000, 'dir': d, 'files': n_files, 'new': n_new, 'err': '; '.join(errs[:5])})
    def import_file(self, full, rel, fa, users):
        z, cover, items = parse_pptx(full); area = re.sub(r'\s+', ' ', cover.get('area') or next((x['area'] for x in items if x['area']), '') or fa).strip(); n = 0
        for it in items:
            if not it['desc'] and not it['before'] and not it['after']: continue
            ar = (it['area'] or area).strip(); audit = it['date'] or cover.get('audit', '')
            aid = hash_id(norm(ar) + '|' + audit + '|' + norm(it['desc']) + '|' + str(it['si']))
            if self.kv('s5', 'a:' + aid) is not None: continue
            def imgs(L):
                out = []
                for p in L:
                    if not re.search(r'\.(jpe?g|png|gif|bmp|webp)$', p, re.I) or p not in z.namelist(): continue
                    data, typ = shrink(z.read(p)); out.append(self.blob(data, typ))
                return out
            bef, aft = imgs(it['before']), imgs(it['after'])
            now = time.time() * 1000
            a = {'id': aid, 'src': 'pptx', 'file': rel, 'slide': it['si'], 'area': ar, 'folder': fa, 'desc': it['desc'] or '(açıklama yok)', 'audit': audit, 'due': cover.get('follow', ''),
                 'auditor': cover.get('auditor', ''), 'owner': it['owner'], 'before': bef, 'after': [{'id': b, 'at': 0, 'by': 'slayt'} for b in aft], 'created': now, 'upd': now,
                 'status': 'closed' if aft else 'open', 'log': [{'at': now, 't': 'Sunucu klasörden aldı: ' + rel + ' · slayt ' + str(it['si'])}]}
            if aft: a.update({'closedAt': now, 'closedBy': 'slaytta sonrası fotoğrafı var (otomatik kabul)'})
            else:
                p = next((u for u in users if u.get('active', True) is not False and any(norm(x) == norm(ar) or norm(x) == norm(fa) for x in (u.get('s5') or []))), None) \
                    or next((u for u in users if it['owner'] and norm(u.get('name')) == norm(it['owner'])), None)
                if p: a['assignee'] = p['id']; a['log'].append({'at': now, 't': 'Otomatik atandı: ' + p.get('name', '')})
            self.put('s5', 'a:' + aid, a); n += 1
        return n

def source_path(sc, rel):
    """taranan 5S klasöründeki kaynak PowerPoint (yalnız .pptx, klasörün dışına çıkılamaz)"""
    cfg = sc.kv('s5', 'cfg', {}) or {}; d = resolve((cfg.get('dir') or sc.cli_dir or '').strip())
    if not d or not rel.lower().endswith('.pptx'): return None
    parts = [x for x in rel.replace('\\', '/').split('/') if x and x not in ('.', '..')]
    base = os.path.realpath(d)
    for i in range(len(parts)):
        fp = os.path.realpath(os.path.join(d, *parts[i:]))
        if fp.startswith(base + os.sep) and os.path.isfile(fp): return fp
    return None

def mail_cfg(data_dir):
    p = os.path.join(data_dir, 'smtp.json')
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return None
def send_mail(data_dir, req):
    c = mail_cfg(data_dir)
    if not c: raise RuntimeError('smtp.json yok')
    m = EmailMessage(); m['From'] = c.get('from') or c.get('user'); m['To'] = ', '.join(req.get('to') or [])
    if req.get('cc'): m['Cc'] = ', '.join(req['cc'])
    m['Subject'] = req.get('subject') or 'TMS 5S'
    m.set_content(req.get('text') or '');
    if req.get('html'): m.add_alternative(req['html'], subtype='html')
    import base64
    for a in req.get('att') or []:
        mt = (a.get('type') or 'application/octet-stream').split('/')
        m.add_attachment(base64.b64decode(a['b64']), maintype=mt[0], subtype=mt[1] if len(mt) > 1 else 'octet-stream', filename=a.get('name') or 'ek')
    rcpt = list(req.get('to') or []) + list(req.get('cc') or [])
    if c.get('ssl'): s = smtplib.SMTP_SSL(c['host'], int(c.get('port') or 465), timeout=30)
    else:
        s = smtplib.SMTP(c['host'], int(c.get('port') or 25), timeout=30)
        if c.get('starttls', True): s.starttls()
    try:
        if c.get('user'): s.login(c['user'], c.get('password', ''))
        s.send_message(m, to_addrs=rcpt)
    finally: s.quit()


# ---------------- ürün fotoğrafları: proje klasörüne kayıt ----------------
PHOTO_DEFAULT = r'\\192.168.1.241\tms_company\KALITE\KALİTE - KONTROL'
PHOTO_KIND = {'once': 'PAKETLEME ÖNCESİ FOTOĞRAFLAR', 'pak': 'PAKETLEME FOTOĞRAFLAR'}
SHARE_DRIVES = {'Q': r'\\192.168.1.241\tms_company'}
def resolve(p):
    r"""Q:\... -> \\192.168.1.241\tms_company\... (eşlenmiş sürücüler Windows hizmetinde görünmez);
    Linux'ta \\sunucu\paylaşım\... -> bağlama noktası (TMS_SMB_MOUNT, /mnt/<paylaşım>, /mnt/<sunucu>/<paylaşım>, /media/<paylaşım>)"""
    p = (p or '').strip().strip('"')
    m = re.match(r'^([A-Za-z]):[\\/]?(.*)$', p)
    if m and m.group(1).upper() in SHARE_DRIVES and not os.path.isdir(m.group(1) + ':\\'):
        p = SHARE_DRIVES[m.group(1).upper()] + '\\' + m.group(2)
    if os.name != 'nt' and (p.startswith('\\\\') or p.startswith('//')):
        parts = [x for x in re.split(r'[\\/]+', p) if x]
        if len(parts) >= 2:
            host, share, rest = parts[0], parts[1], parts[2:]
            for c in [os.environ.get('TMS_SMB_MOUNT', ''), '/mnt/' + share, '/mnt/' + host + '/' + share, '/media/' + share, '/mnt/' + share.lower(), '/srv/' + share]:
                if c and os.path.isdir(c): return os.path.join(c, *rest)
    return p
S5_DEFAULT = r'\\192.168.1.241\tms_company\KALITE\KALİTE - SİSTEM\UYGULAMALAR\18_5S'
def s5_dir(sc):
    cfg = sc.kv('s5', 'cfg', {}) or {}
    return resolve((cfg.get('dir') or sc.cli_dir or '').strip() or S5_DEFAULT)
def derive_photo(sc):
    """sunucunun gördüğü 5S klasöründen yukarı çıkıp KALİTE klasörünü bulur, altındaki 'KALİTE - KONTROL'u döndürür"""
    d = s5_dir(sc)
    if not d or not os.path.isdir(d): return ''
    cur = os.path.abspath(d)
    for _ in range(8):
        par = os.path.dirname(cur)
        if not par or par == cur: break
        try:
            for e in os.listdir(par):
                if re.match(r'^KAL[İI]TE\s*-\s*KONTROL$', e, re.I) and os.path.isdir(os.path.join(par, e)): return os.path.join(par, e)
        except OSError: pass
        cur = par
    return ''
def photo_root(sc):
    c = sc.kv('hub', 'photo', {}) or {}
    p = resolve((c.get('dir') or '').strip() or PHOTO_DEFAULT)
    if not os.path.isdir(p):
        q = derive_photo(sc)
        if q: return q
    return p
def roots(sc):
    """klasör seçici için başlangıç yerleri: 5S klasörünün paylaşım kökü ve yolu boyunca üst klasörler, bağlı ağ paylaşımları, sürücüler"""
    out = []
    def add(x):
        if x and os.path.isdir(x) and x not in out: out.append(x)
    d = s5_dir(sc)
    if d and os.path.isdir(d):
        cur = os.path.abspath(d); chain = []
        for _ in range(10):
            chain.append(cur); par = os.path.dirname(cur)
            if not par or par == cur or os.path.ismount(cur): break
            cur = par
        if chain[-1] not in ('/', '') and os.path.ismount(chain[-1]): add(chain[-1])   # paylaşım kökü
    ph = derive_photo(sc)
    if ph: add(os.path.dirname(ph)); add(ph)
    add(d)
    if os.name != 'nt':   # Windows'ta sürücü harfleri taranmaz (bağlı olmayan sürücü uzun süre bekletir)
        for base in ('/mnt', '/media', '/srv'):
            try:
                for e in sorted(os.listdir(base)): add(os.path.join(base, e))
            except OSError: pass
    return out
def list_dirs(path):
    path = resolve(path)
    if not path or not os.path.isdir(path): return {'path': path, 'ok': False, 'dirs': [], 'parent': ''}
    try: ds = sorted([e for e in os.listdir(path) if not e.startswith(('.', '$')) and os.path.isdir(os.path.join(path, e))], key=lambda x: x.lower())[:800]
    except OSError as e: return {'path': path, 'ok': False, 'dirs': [], 'parent': os.path.dirname(path), 'err': str(e)}
    par = os.path.dirname(os.path.abspath(path))
    return {'path': path, 'ok': True, 'dirs': ds, 'parent': '' if par == os.path.abspath(path) else par}
def project_dir(root, pr):
    """KALİTE - KONTROL / 9000-10000 NO ARASI PROJELER / 9908 (yoksa oluşturulur)"""
    n = int(re.match(r'\d+', str(pr)).group(0)); lo = n // 1000 * 1000; hi = lo + 1000
    rng = None
    for e in os.listdir(root):
        m = re.match(r'^\s*(\d+)\s*-\s*(\d+)', e)
        if m and int(m.group(1)) <= n < int(m.group(2)) and os.path.isdir(os.path.join(root, e)): rng = e; break
    if not rng: rng = '%d-%d NO ARASI PROJELER' % (lo, hi); os.makedirs(os.path.join(root, rng), exist_ok=True)
    base = os.path.join(root, rng); pd = None
    for e in os.listdir(base):
        if re.match(r'^%d(\D|$)' % n, e) and os.path.isdir(os.path.join(base, e)): pd = e; break
    if not pd: pd = str(n); os.makedirs(os.path.join(base, pd), exist_ok=True)
    return os.path.join(base, pd), rng + '\\' + pd
def save_photo(sc, pr, sn, kind, data):
    root = photo_root(sc)
    if not os.path.isdir(root): raise RuntimeError('Sunucu fotoğraf klasörünü göremiyor: ' + root)
    if not re.match(r'^\d{3,6}', str(pr)): raise RuntimeError('Proje no geçersiz')
    pdir, rel = project_dir(root, pr)
    sub = PHOTO_KIND.get(kind, 'FOTOĞRAFLAR'); d = os.path.join(pdir, sub); os.makedirs(d, exist_ok=True)
    safe = lambda x: re.sub(r'[^0-9A-Za-z_-]+', '-', str(x)).strip('-')
    stem = '%s_%s_%s' % (safe(pr), safe(sn) or 'seri', 'paketleme-oncesi' if kind == 'once' else 'paketleme')
    i = 1
    while os.path.exists(os.path.join(d, '%s_%02d.jpg' % (stem, i))): i += 1
    fn = '%s_%02d.jpg' % (stem, i)
    with open(os.path.join(d, fn), 'wb') as f: f.write(data)
    return rel + '\\' + sub + '\\' + fn
