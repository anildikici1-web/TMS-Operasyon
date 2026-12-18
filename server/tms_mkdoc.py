# -*- coding: utf-8 -*-
"""Pazarlama › Proje Dokümanları
Personel her projeye bir klasör açar ve içine doküman yükler. Her klasörün değişmeyen, tahmin edilemeyen bir QR adresi vardır (/p/<anahtar>).
Müşteri QR'ı okutunca kullanıcı adı (tms) ve şifre (klasörün adı) sorulur; doğruysa yalnız o klasörün dosyalarını görür ve indirir.

Klasör bilgisi kv deposunda ('mkdoc', 'f:<id>'), dosyalar diskte: <veri>/docs/<klasör id>/<dosya id>.
Depo genel akışa (feed) girmez; yalnız bu modülün uçlarından ve yetkiyle okunur. Yedek ZIP'e (kv + docs/) girer.
"""
import os, re, json, time, hmac, hashlib, secrets, threading, html as _h
from urllib.parse import quote

STORE = 'mkdoc'
CHUNK_MAX = 16 * 1024 * 1024          # tek parça (istemci 896 KB gönderir: nginx 1 MB sınırı)
FILE_MAX = 4 * 1024 * 1024 * 1024     # tek dosya en çok 4 GB
UP_LOCK = threading.Lock()

def norm_pw(s):
    """şifre karşılaştırması: baştaki/sondaki boşluk yok, büyük/küçük harf ve Türkçe I/İ farkı yok, çoklu boşluk tek"""
    s = re.sub(r'\s+', ' ', str(s or '')).strip()
    return s.replace('İ', 'i').replace('I', 'i').replace('ı', 'i').lower()   # I/İ/ı/i aynı sayılır (telefon klavyesi farkı)

class MkDoc:
    def __init__(self, DB, LOCK, data_dir, too_many, FAILS):
        self.DB, self.LOCK, self.too_many, self.FAILS = DB, LOCK, too_many, FAILS
        self.root = os.path.join(data_dir, 'docs'); os.makedirs(self.root, exist_ok=True)
        kp = os.path.join(data_dir, 'portal.key')
        if not os.path.exists(kp):
            with open(kp, 'w') as f: f.write(secrets.token_hex(32))
        self.key = open(kp).read().strip().encode()

    # ---------- kayıtlar ----------
    def all(self):
        with self.LOCK: rows = self.DB.execute("SELECT k,v FROM kv WHERE store=?", (STORE,)).fetchall()
        out = []
        for k, v in rows:
            try: j = json.loads(v)
            except ValueError: continue
            if k.startswith('f:') and isinstance(j, dict): out.append(j)
        return out
    def get(self, fid):
        with self.LOCK: r = self.DB.execute("SELECT v FROM kv WHERE store=? AND k=?", (STORE, 'f:' + str(fid))).fetchone()
        try: return json.loads(r[0]) if r else None
        except ValueError: return None
    def by_tok(self, tok):
        for f in self.all():
            if f.get('tok') and hmac.compare_digest(str(f['tok']), tok): return f
        return None
    def put(self, f):
        with self.LOCK:
            self.DB.execute('INSERT OR REPLACE INTO kv (store,k,v,t) VALUES (?,?,?,?)', (STORE, 'f:' + f['id'], json.dumps(f, ensure_ascii=False), time.time())); self.DB.commit()
    def log(self, ip, what, k):
        with self.LOCK: self.DB.execute('INSERT INTO log VALUES (?,?,?,?,?)', (time.time(), ip, what, STORE, k)); self.DB.commit()
    def fpath(self, fid, did):
        if not re.match(r'^[a-f0-9]{8,40}$', str(fid)) or not re.match(r'^[a-f0-9]{8,40}$', str(did)): return None
        return os.path.join(self.root, fid, did)

    # ---------- personel uçları (/api/mkdoc/...) ----------
    def api(self, h, p, q, method, can):
        """h: istek işleyici, can(write) → yetki. Yanıt gönderir."""
        J = lambda code, o: h.send(code, json.dumps(o, ensure_ascii=False))
        sub = p[2] if len(p) > 2 else ''
        w = h.who() or {}
        if method == 'GET' and sub == 'list':
            if not can(False): return h.deny(403)
            L = sorted(self.all(), key=lambda f: -(f.get('at') or 0))
            return J(200, {'folders': L, 'canEdit': can(True)})
        if method == 'GET' and sub == 'file':
            if not can(False): return h.deny(403)
            f = self.get(q.get('f')); d = next((x for x in (f or {}).get('files') or [] if x.get('id') == q.get('id')), None)
            return self.stream(h, f, d, q.get('dl') == '1')
        if not can(True): return h.deny(403)
        if method == 'POST' and sub == 'folder':
            try: j = json.loads(h.body().decode('utf-8') or '{}')
            except Exception: return J(400, {'err': 'istek'})
            name = re.sub(r'\s+', ' ', str(j.get('name') or '')).strip()[:120]
            if len(name) < 3: return J(400, {'err': 'Klasör adı en az 3 karakter olmalı (müşterinin şifresi bu ad olacak).'})
            others = [x for x in self.all() if x.get('id') != j.get('id')]
            if any(norm_pw(x.get('name')) == norm_pw(name) for x in others): return J(409, {'err': 'Bu adla bir klasör zaten var.'})
            if j.get('id'):
                f = self.get(j['id'])
                if not f: return J(404, {'err': 'klasör yok'})
                old = f.get('name'); f['name'] = name; f['ren'] = (f.get('ren') or []) + [{'at': int(time.time() * 1000), 'by': w.get('name'), 'old': old}]
            else:
                fid = secrets.token_hex(8)
                f = {'id': fid, 'name': name, 'tok': secrets.token_urlsafe(18).replace('-', 'x').replace('_', 'y'), 'at': int(time.time() * 1000), 'by': w.get('name'), 'files': []}
                os.makedirs(os.path.join(self.root, fid), exist_ok=True)
            self.put(f); self.log(h.ip(), 'mkdoc ' + ('ad' if j.get('id') else 'yeni') + ' ' + w.get('uid', ''), f['id'])
            return J(200, f)
        if method == 'POST' and sub == 'up':   # parça parça yükleme: ?f=&u=<yükleme id>&i=<sıra>&n=<toplam parça>&name=&type=
            f = self.get(q.get('f'))
            if not f: return J(404, {'err': 'klasör yok'})
            uid = str(q.get('u') or '')
            if not re.match(r'^[a-f0-9]{16,40}$', uid): return J(400, {'err': 'u'})
            try: i, n = int(q.get('i') or 0), int(q.get('n') or 1)
            except ValueError: return J(400, {'err': 'i'})
            ln = int(h.headers.get('Content-Length') or 0)
            if ln > CHUNK_MAX or n < 1 or n > FILE_MAX // (256 << 10) or not (0 <= i < n): return J(413, {'err': 'parça çok büyük'})
            tmp = os.path.join(self.root, f['id'], uid + '.part')
            with UP_LOCK:
                if i == 0 and os.path.exists(tmp): os.remove(tmp)
                if i > 0 and not os.path.exists(tmp): return J(409, {'err': 'yükleme yeniden başlamalı'})
                if os.path.exists(tmp) and os.path.getsize(tmp) + ln > FILE_MAX: return J(413, {'err': 'dosya çok büyük'})
                os.makedirs(os.path.dirname(tmp), exist_ok=True)
                with open(tmp, 'ab') as o:
                    left = ln
                    while left > 0:
                        b = h.rfile.read(min(left, 1 << 20))
                        if not b: break
                        o.write(b); left -= len(b)
                if left: return J(400, {'err': 'eksik parça'})
            if i < n - 1: return J(200, {'ok': True})
            did = uid[:24]
            os.replace(tmp, os.path.join(self.root, f['id'], did))
            name = re.sub(r'[\\/\x00-\x1f]', '_', str(q.get('name') or 'dosya'))[:180]
            d = {'id': did, 'name': name, 'size': os.path.getsize(os.path.join(self.root, f['id'], did)), 'type': str(q.get('type') or '')[:100], 'at': int(time.time() * 1000), 'by': w.get('name')}
            with UP_LOCK:   # aynı anda birden çok dosya biter: kaydı yeniden okuyup ekle
                f = self.get(f['id']) or f; f['files'] = [x for x in (f.get('files') or []) if x.get('id') != did] + [d]; self.put(f)
            self.log(h.ip(), 'mkdoc yükle ' + w.get('uid', ''), f['id'] + '/' + did)
            return J(200, d)
        if method == 'DELETE' and sub == 'file':
            with UP_LOCK:
                f = self.get(q.get('f'))
                if not f: return J(404, {'err': 'klasör yok'})
                fp = self.fpath(f['id'], q.get('id'))
                f['files'] = [x for x in (f.get('files') or []) if x.get('id') != q.get('id')]; self.put(f)
            try:
                if fp: os.remove(fp)
            except OSError: pass
            self.log(h.ip(), 'mkdoc sil ' + w.get('uid', ''), f['id'] + '/' + str(q.get('id')))
            return J(200, {'ok': True})
        if method == 'DELETE' and sub == 'folder':
            f = self.get(q.get('f'))
            if not f: return J(404, {'err': 'klasör yok'})
            if f.get('files'): return J(409, {'err': 'Önce klasördeki dosyaları silin.'})
            with self.LOCK: self.DB.execute("DELETE FROM kv WHERE store=? AND k=?", (STORE, 'f:' + f['id'])); self.DB.commit()
            try: os.rmdir(os.path.join(self.root, f['id']))
            except OSError: pass
            self.log(h.ip(), 'mkdoc klasör sil ' + w.get('uid', ''), f['id'])
            return J(200, {'ok': True})
        return J(404, {'err': 'yok'})

    def stream(self, h, f, d, dl):
        fp = self.fpath((f or {}).get('id'), (d or {}).get('id'))
        if not fp or not os.path.exists(fp): return h.send(404, json.dumps({'err': 'Dosya bulunamadı.'}, ensure_ascii=False))
        size = os.path.getsize(fp); name = d.get('name') or 'dosya'
        ctype = d.get('type') or 'application/octet-stream'
        if not re.match(r'^[\w.+-]+/[\w.+-]+$', ctype) or ctype in ('text/html', 'image/svg+xml', 'application/xhtml+xml', 'text/xml', 'application/xml'): ctype = 'application/octet-stream'   # tarayıcıda betik çalıştırabilecek türler indirilir
        ascii_n = re.sub(r'[^A-Za-z0-9._ ()-]', '_', name)
        h.send_response(200)
        h.send_header('Content-Type', ctype); h.send_header('Content-Length', str(size))
        h.send_header('Content-Disposition', '%s; filename="%s"; filename*=UTF-8\'\'%s' % ('attachment' if dl or ctype == 'application/octet-stream' else 'inline', ascii_n, quote(name)))
        h.send_header('Cache-Control', 'private, no-store'); h.send_header('X-Content-Type-Options', 'nosniff')
        h.end_headers()
        try:
            with open(fp, 'rb') as src:
                while True:
                    b = src.read(1 << 20)
                    if not b: break
                    h.wfile.write(b)
        except (BrokenPipeError, ConnectionResetError): pass

    # ---------- müşteri sayfası (/p/<anahtar>) ----------
    def real_ip(self, h):
        x = (h.headers.get('X-Forwarded-For') or h.headers.get('X-Real-IP') or '').split(',')[0].strip()
        return x or h.ip()
    def sig(self, f):
        return hmac.new(self.key, (f['id'] + '|' + norm_pw(f.get('name'))).encode('utf-8'), hashlib.sha256).hexdigest()[:40]   # klasör adı (şifre) değişince oturum düşer
    def authed(self, h, f):
        for part in (h.headers.get('Cookie') or '').split(';'):
            k, _, v = part.strip().partition('=')
            if k == 'tmsp_' + f['id'] and hmac.compare_digest(v, self.sig(f)): return True
        return False
    def portal(self, h, p, method):
        tok = p[1] if len(p) > 1 else ''
        page = lambda code, body: h.send(code, body, 'text/html; charset=utf-8')
        f = self.by_tok(tok) if re.match(r'^[A-Za-z0-9]{16,40}$', tok) else None
        if not f:
            return page(404, PAGE.replace('@@BODY@@', '<div class="c"><h2>Bu QR koduna ait klasör bulunamadı.</h2><p class="m">Kodu tekrar okutun ya da TMS ile iletişime geçin.</p></div>').replace('@@T@@', 'TMS'))
        base = '/p/' + tok
        if method == 'POST' and len(p) == 3 and p[2] == 'login':
            rk = ('portal', tok, self.real_ip(h))
            if self.too_many(rk): return h.send(429, json.dumps({'err': 'Çok fazla hatalı deneme. 10 dakika sonra tekrar deneyin.'}, ensure_ascii=False))
            try: j = json.loads(h.body().decode('utf-8') or '{}')
            except Exception: return h.send(400, '{"err":"istek"}')
            ok = str(j.get('u') or '').strip().lower() == 'tms' and hmac.compare_digest(norm_pw(j.get('p')).encode('utf-8'), norm_pw(f.get('name')).encode('utf-8'))
            self.log(self.real_ip(h), 'portal giriş ' + ('ok' if ok else 'hata'), f['id'])
            if not ok:
                self.FAILS.setdefault(rk, []).append(time.time())
                return h.send(403, json.dumps({'err': 'Kullanıcı adı veya şifre hatalı.'}, ensure_ascii=False))
            ck = 'tmsp_%s=%s; Path=%s; Max-Age=%d; HttpOnly; SameSite=Lax%s' % (f['id'], self.sig(f), base, 30 * 86400, '; Secure' if h.is_https() else '')
            return h.send(200, '{"ok":true}', headers={'Set-Cookie': ck})
        if method != 'GET': return h.send(404, 'null')
        if len(p) == 2:
            if not self.authed(h, f):
                return page(200, PAGE.replace('@@T@@', 'TMS · Proje Dokümanları').replace('@@BODY@@', LOGIN))
            self.log(self.real_ip(h), 'portal liste', f['id'])
            E = lambda x: _h.escape(str(x if x is not None else ''))
            def sz(n):
                n = float(n or 0)
                for u in ('B', 'KB', 'MB', 'GB'):
                    if n < 1024 or u == 'GB': return ('%d %s' if u == 'B' else '%.1f %s') % (n, u)
                    n /= 1024
            L = sorted(f.get('files') or [], key=lambda d: str(d.get('name') or '').lower())
            rows = ''.join('<div class="it"><div class="nm"><b>' + E(d.get('name')) + '</b><div class="m">' + sz(d.get('size')) + ' · ' + time.strftime('%d.%m.%Y', time.localtime((d.get('at') or 0) / 1000)) + '</div></div>'
                           '<div class="bt"><a class="b o" href="' + base + '/f/' + E(d.get('id')) + '" target="_blank" rel="noopener">Aç</a><a class="b" href="' + base + '/f/' + E(d.get('id')) + '?dl=1">İndir</a></div></div>' for d in L)
            body = ('<div class="c"><h2>' + E(f.get('name')) + '</h2><div class="m">' + str(len(L)) + ' doküman</div></div><div class="c">' + (rows or '<div class="m">Bu klasörde henüz doküman yok.</div>') + '</div>')
            return page(200, PAGE.replace('@@T@@', 'TMS · ' + E(f.get('name'))).replace('@@BODY@@', body))
        if len(p) == 4 and p[2] == 'f':
            if not self.authed(h, f): return h.redirect(base)
            d = next((x for x in f.get('files') or [] if x.get('id') == p[3]), None)
            self.log(self.real_ip(h), 'portal dosya', f['id'] + '/' + p[3])
            from urllib.parse import urlparse, parse_qs
            dl = parse_qs(urlparse(h.path).query).get('dl', [''])[0] == '1'
            return self.stream(h, f, d, dl)
        return h.redirect(base)

PAGE = ('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>@@T@@</title><style>'
        'body{margin:0;font-family:Arial,Helvetica,sans-serif;background:#eef2f6;color:#0b2545}header{background:#0b2545;color:#fff;padding:14px 16px;display:flex;align-items:center;gap:10px}header b{font-size:18px}header span{opacity:.8;font-size:13px}'
        'main{padding:12px;max-width:760px;margin:0 auto}.c{background:#fff;border-radius:12px;padding:14px;margin-bottom:12px;border:1px solid #dbe3ec}h2{font-size:17px;margin:0 0 4px;word-break:break-word}.m{color:#667;font-size:13px}'
        '.it{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:10px 0;border-top:1px solid #eef2f6}.it:first-child{border-top:0}.nm{min-width:0;word-break:break-word}.bt{display:flex;gap:6px;flex:0 0 auto}'
        '.b{background:#0b5c9e;color:#fff;text-decoration:none;padding:9px 12px;border-radius:8px;font-weight:700;font-size:14px;white-space:nowrap;border:0;cursor:pointer}.b.o{background:#fff;color:#0b5c9e;border:1.5px solid #0b5c9e}'
        'label{display:block;font-size:13px;color:#445;margin:10px 0 4px}input{width:100%;box-sizing:border-box;font-size:16px;padding:10px;border:1px solid #b8c4d2;border-radius:8px}.e{color:#b42318;font-size:14px;margin-top:10px;min-height:18px}'
        '</style></head><body><header><b>TMS</b><span>Proje Dokümanları</span></header><main>@@BODY@@</main></body></html>')
LOGIN = ('<form class="c" id="lf" autocomplete="on"><h2>Giriş</h2><div class="m">Dokümanları görmek için kullanıcı adı ve şifreyi girin.</div>'
         '<label for="u">Kullanıcı adı</label><input id="u" name="username" autocapitalize="none" autocorrect="off" autocomplete="username" required>'
         '<label for="pw">Şifre</label><input id="pw" name="password" type="password" autocomplete="current-password" required>'
         '<div class="e" id="er"></div><button class="b" style="width:100%;margin-top:6px;padding:12px" type="submit">Giriş</button></form>'
         '<script>document.getElementById("lf").onsubmit=async function(e){e.preventDefault();var er=document.getElementById("er");er.textContent="";'
         'try{var r=await fetch(location.pathname.replace(/\\/$/,"")+"/login",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({u:document.getElementById("u").value,p:document.getElementById("pw").value})});'
         'if(r.ok){location.reload();return;}var j={};try{j=await r.json()}catch(x){}er.textContent=j.err||"Giriş yapılamadı.";}catch(x){er.textContent="Bağlantı hatası.";}};</script>')
