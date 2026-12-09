# -*- coding: utf-8 -*-
"""TMS Web Push (telefona / bilgisayara bildirim) — yalnız Python standart kütüphanesi.

İçeriksiz (payload'sız) push gönderilir: şifreleme gerekmez. Bildirimi alan cihazın servis çalışanı
(/sw.js) mesajın metnini sunucudan /api/push/inbox ile kendisi çeker. VAPID imzası (ES256, P-256)
burada saf Python ile yapılır. Özel anahtar sunucunun veri klasöründe vapid.json'da durur, hiçbir yere gönderilmez.
"""
import base64, hashlib, json, os, secrets, time, urllib.request, urllib.error
from urllib.parse import urlparse

# --- P-256 (secp256r1) ---
_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_A = _P - 3
_B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
_G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296, 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)

def _add(p, q):
    if p is None: return q
    if q is None: return p
    if p[0] == q[0] and (p[1] + q[1]) % _P == 0: return None
    if p == q: l = (3 * p[0] * p[0] + _A) * pow(2 * p[1], -1, _P) % _P
    else: l = (q[1] - p[1]) * pow(q[0] - p[0], -1, _P) % _P
    x = (l * l - p[0] - q[0]) % _P
    return (x, (l * (p[0] - x) - p[1]) % _P)

def _mul(k, pt):
    r = None
    while k:
        if k & 1: r = _add(r, pt)
        pt = _add(pt, pt); k >>= 1
    return r

def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode('ascii')

def _sign(d, msg):
    z = int.from_bytes(hashlib.sha256(msg).digest(), 'big')
    while True:
        k = secrets.randbelow(_N - 1) + 1
        r = _mul(k, _G)[0] % _N
        if not r: continue
        s = pow(k, -1, _N) * (z + r * d) % _N
        if s: return r.to_bytes(32, 'big') + s.to_bytes(32, 'big')

def keys(data_dir):
    """VAPID anahtarı: yoksa bir kez üretilir. Döner: (özel sayı d, açık anahtar base64url)"""
    f = os.path.join(data_dir, 'vapid.json')
    try:
        j = json.load(open(f, encoding='utf-8')); d = int(j['d'], 16)
    except Exception:
        d = secrets.randbelow(_N - 1) + 1
        with open(f, 'w', encoding='utf-8') as o: json.dump({'d': '%064x' % d}, o)
        try: os.chmod(f, 0o600)
        except Exception: pass
    x, y = _mul(d, _G)
    return d, b64u(b'\x04' + x.to_bytes(32, 'big') + y.to_bytes(32, 'big'))

def send(endpoint, d, pub, sub='https://tmsgrup.net', ttl=86400):
    """İçeriksiz push. Döner: HTTP kodu (201 = gitti, 404/410 = abonelik geçersiz, silinmeli)"""
    u = urlparse(endpoint)
    if u.scheme != 'https': return 400
    hdr = b64u(json.dumps({'typ': 'JWT', 'alg': 'ES256'}, separators=(',', ':')).encode())
    cl = b64u(json.dumps({'aud': u.scheme + '://' + u.netloc, 'exp': int(time.time()) + 12 * 3600, 'sub': sub}, separators=(',', ':')).encode())
    jwt = hdr + '.' + cl + '.' + b64u(_sign(d, (hdr + '.' + cl).encode()))
    rq = urllib.request.Request(endpoint, data=b'', method='POST', headers={'TTL': str(ttl), 'Urgency': 'high', 'Authorization': 'vapid t=%s, k=%s' % (jwt, pub), 'Content-Length': '0'})
    try:
        with urllib.request.urlopen(rq, timeout=15) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception: return 0
