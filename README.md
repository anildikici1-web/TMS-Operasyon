# TMS Operasyon Merkezi

Planlama, Üretim ve Kalite birimlerinin ortak programı. Canlı adres: kalite.tmsgrup.net
Tek bir HTML dosyası olarak derlenir ve sunucuda (phytonsrv, `tms-test` servisi) çalışır.

## Klasörler ve sahipleri

| Yol | İçerik | Sahibi |
|---|---|---|
| `apps/plan.html` | Planlama, Etiket, Haftalık plan | Planlama |
| `apps/plan.html` içindeki **Punch** bölümü (`müşteri punch'ları (FAT)` ve `PUNCH sayfası` başlıklı kısımlar, ~2250. satırdan itibaren) | Punch: bütün birimlerin ortak ekranı; seri no ve projeleri plandan okuduğu için bu dosyada durur | **Ortak — Anıl Dikici** (birimler Issue ile ister) |
| `src/proses/` → `apps/proses.html` | Proses Kontrol formları (`apps/proses.html` elle düzenlenmez, `src/proses/mk.py` üretir) | Üretim |
| `src/imalat/imalat_kaynak.html` → `apps/imalat.html` | İmalat Hattı (lazer, abkant, kaynak, sac kapak listesi, raporlar). Kaynak dosya Üretim'in programıdır; `src/imalat/mk.py` onu Operasyon Merkezi'ne uyarlar (kullanıcılar, yetkiler, ortak sunucu verisi, görünüm). `apps/imalat.html` elle düzenlenmez | Üretim |
| `apps/test.html` | Test Merkezi, CoolZone | Kalite |
| `apps/kalite.html` | FAT, Kalibrasyon | Kalite |
| `apps/s5.html` | 5S | Kalite |
| `apps/gorev.html` | Görevler, organizasyon | Kalite |
| `apps/foto.html`, `apps/tmm.html`, `apps/n2.html` | Fotoğraf, mobil test, azot hesabı | Kalite |
| `shell_pre.html`, `shell_post.html` | **Çekirdek:** giriş, menü, yetkiler, personel, ana sayfa, ortak veri katmanı | Anıl Dikici |
| `server/` | Sunucu programı (Python) | Anıl Dikici |
| `tools/`, `build.sh` | Derleme | Anıl Dikici |
| `tests/` | Tarayıcı testleri (Playwright) | herkes |

**Kural:** Her birim yalnız kendi dosyasını değiştirir. Punch ortak bölümdür: Planlama kendi dosyasında çalışırken Punch kısmına dokunmaz. Çekirdeğe, sunucuya veya başka birimin dosyasına bir şey gerekiyorsa
GitHub'da *Issue* açılır; değişikliği sahibi yapar.

## Nasıl çalışılır (her değişiklik için)

1. İşe başlamadan önce en güncel hali çek: `git pull`
2. Kendi dalını aç: `git checkout -b planlama/etiket-duzeltme` (ad: `birim/kisa-aciklama`)
3. Kendi dosyanda değişikliği yap, derle: `./build.sh`
4. Test sunucusunda dene (tms-test). Yeni özellik başka birimin ekranını etkiliyor mu bak.
5. Gönder: `git add -A && git commit -m "Etiket: ... düzeltildi" && git push -u origin <dal>`
6. GitHub'da **Pull Request** aç. Ne değişti, nasıl test edildi yaz; ekran görüntüsü ekle.
7. Anıl Dikici inceler, onaylar ve `main` dalına birleştirir. **Canlıya yalnız `main` dalı ve yalnız Anıl Dikici yükler.**

Claude ile çalışan birimler: Claude'a bu depoyu verin ve "README'deki kurallara uy, yalnız <dosya> dosyasını değiştir" deyin.

## Derleme ve kurulum

```
./build.sh                    # dist/TMS_Kalite_Merkezi.html ve dist/TMS_Kalite_Sunucu.zip
```
Sunucuya: zip içindeki `tms_sunucu.py` (değiştiyse) + `TMS_Kalite_Merkezi.html` → `sudo systemctl restart tms-test`.
Gereken: Python 3, `zip`. Testler için Node + Playwright.

## Ortak veriler

Birimler aynı kayıtları okuyup yazar. Kayıtların biçimi `VERI_SOZLESMESI.md` dosyasındadır.
**Ortak bir kayda yeni alan eklemek serbesttir; var olan bir alanı silmek, adını veya anlamını değiştirmek yasaktır**
(önce Issue açılır, çekirdek sahibi onaylar).

## Asla depoya konmayacaklar

Sunucu verisi (veritabanı, yedekler), `smtp.json`, şifreler, API anahtarları, CoolZone/MySQL bağlantı bilgileri,
müşteri dosyaları. `.gitignore` bunların çoğunu dışarıda tutar ama dikkat yine de sizde.

## İletişim ağı ve revizyonlar (Ayarlar › İletişim ağı ve revizyonlar)
Her güncellemede `shell_post.html` içindeki `AG_REV` listesinin başına bir satır eklenir: tarih, başlık, **nasıl**, **neden**, etkilenen sekmeler.
Yeni bir sekmeler arası bağlantı eklendiyse `AG_EDGES`'e `s: '<revizyon id>'` ile, var olan bağlantı değiştiyse `r: '<revizyon id>'` ile yazılır; son revizyonda eklenen/değişen bağlantılar ağda turuncu "YENİ" görünür.
