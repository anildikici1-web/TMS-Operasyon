# Veri sözleşmesi (ortak kayıtlar)

Sunucu verisi "depo" (store) adlarıyla tutulur: `TMSSTORE('<depo>')` / `HUB.store('<depo>')` → `all() / put(k, v) / del(k) / watch()`.
Aşağıdaki depolar **birden çok birim** tarafından kullanılır. Kurallar:

- Yeni alan eklemek serbest (eski kayıtlarda o alan olmayabilir; kod buna dayanıklı olmalı).
- Var olan alanı silmek, adını, türünü veya anlamını değiştirmek **yasak** → Issue + çekirdek onayı.
- Başka birimin deposuna yazmadan önce sahibine sor.

## hub — personel ve kullanıcılar (sahibi: çekirdek)
`users` → `{ people: [ { id, name, user, pass (yalnız sunucuda özet), role: admin|tester|punch|guest, dept, title, active, perm: {sekme: e|r|n}, pk: {punch yetkileri, dir: direkt onay} } ] }`
- `title` (İngilizce unvan) organizasyon şemasındaki pozisyonu belirler (Görevler › Organizasyon ile aynı alan).
- Okuma: `HUB.personnel()`, `HUB.user()`; yazma yalnız çekirdekten.

## punchm — punch kayıtları (sahibi: Üretim; okuyan: Planlama, Proses, Kalite, Fotoğraf)
- `<id>` → `{ id, no: 'P-123', pr: proje, mo: model, text, dept: birim, status, at, by, ph: [önce foto], src: 'ic'|'fat', due: {birim: tarih},`
  `sns: [ { sn, mo, raw, open: bool, cby: kapatan, cat: kapanış zamanı, act: aksiyon, note, phA: [sonra foto], reo } ],`
  `fits: [...] (FAT punch: pid, uid, open, cby, cat) }`
- `ap_ic_<id>` → onaylar: `{ u: { <sn>: { q: {by, at, cat, direct?}, d: {...}, rej: {by, at, note} } } }` (q = kalite, d = tasarım onayı)
- Bir seri no "kapalı" = `sns[].open === false`; "onaylı" = `ap_ic_<id>.u[sn].q` var (çift onaylı projede `d` de).

## proses — proses kontrol formları (sahibi: Üretim; okuyan: Fotoğraf, QR)
- `<id>` → `{ id, k: cihaz anahtarı, form: form kodu, status: 'done'|..., start, end, by, endBy, rev, upd,`
  `ans: {madde: ok|red|na}, vals: {madde: [değerler]}, red: {madde: {d: birim, t: açıklama, pm: {no, id}}}, tools: {madde: {tms, cal}}, notes: [ {t, pm} ], miss: [ {m, q} ] }`

## qr — ürün üstündeki QR etiketleri (sahibi: Üretim/Proses; sunucu `/q/<anahtar>` şifresiz okur)
- `<anahtar>` → `{ v: 2, sn, pr, mo, blob: kalite dosyası PDF, forms: [ {rid, code, tr, res, date, by, page, blob} ], steps: [ {code, tr, t, c} ], durum, at, by, off? }`

## s5 — 5S aksiyonları (sahibi: Kalite; okuyan: Görevler, ana sayfa)
- `a:<id>` → `{ id, src: 'manual' (birim içi) | slayt (denetim), area, z: atanan alan, folder, desc, status: open|wait|closed, audit, due, assignee: kişi id, asgBy, before: [], after: [], log: [ {at, t} ] }`
- `cfg` → `{ amap: {ad: alan}, leaders: [kişi id], lastUp: {at, by, files, nw}, ... }`

## gorev — görev atamaları ve organizasyon (sahibi: Kalite; okuyan: çekirdek ana sayfa)
- `org` → `{ pos: { pozisyon: [kişi id] } }` (unvanı şemada olmayanlar için elle atama)
- `t_<id>` → `{ id, to: kişi id, title, freq: once|daily|weekly|monthly, start, end, days, dom, time, needPh, off, by, byName, at }`
- `d_<tid>_<gün>` → tamamlama: `{ tid, who, day, at, ok, note, ph }`

## imalat — İmalat Hattı (sahibi: Üretim)
- `p:<parça id>` → parça kaydı (proje, stem, st: {lazer|abkant|kaynak: {by, at, t, plate}}, route, qty, profiles, host, rw, ...). Teknik resim görüntüleri (`img`, `imgs`, `dxf`) sunucuya **yazılmaz**, her bilgisayarda yerel kalır.
- `kv:plates`, `kv:xls`, `kv:takim`, `kv:timer`, `kv:ayar`, `kv:xtick` → ortak ayar/kayıtlar (`{k, v}`).
- `kv:imcfg` → `{ v: { roles: {kişi id: lazer|abkant|kaynak|lider|grup}, admins: [kişi id] } }` (istasyon rolleri, Operasyon Merkezi kullanıcılarıyla)

## Tek birimin depoları
Test Merkezi (`tests`, `cz*`, `tm*`), FAT/Kalibrasyon (`fat*`), Planlama planı, Fotoğraf (`foto`, `fotos`, `kilo` — cihaz kilosu: `w|proje|model|dis·ic·u` → {ph[≤2], kg, scale{id,tms,cal,nx}, sn[], nt}), Etiket (`lblbg`):
yalnız sahibi yazar; başka birim okuyacaksa önce sahibine sorar.
