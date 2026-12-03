# 📱 Pyss'i İnternete Yayınlama ve Telefona Uygulama Gibi Ekleme Rehberi

**Pyss** sıfır harici bağımlılıkla çalıştığı ve bulut sunucu ayarları (`render.yaml`, `Procfile`, `PORT` uyumu, cihaz bazlı profil ve PWA) hazır olduğu için birkaç dakikada ücretsiz olarak internete yayınlayabilirsin.

---

## Yöntem 1: Ücretsiz Kalıcı Yayın (GitHub + Render — Önerilen)
Bilgisayarın kapalıyken bile telefonundan mobil veriyle her yerden girebilmek için en kolay yoldur.

### Adım 1: Git Kurmadan Sürükle-Bırak ile GitHub'a Yükle (En Kolay Yol)
Senin için tertemiz hazırlanmış **`pyss-yayin`** klasörü proje dizininde hazır duruyor!
1. [github.com/new](https://github.com/new) sayfasını aç, **Repository name** kısmına `pyss` yaz ve **Create repository** butonuna bas.
2. Açılan sayfada **"uploading an existing file"** yazısına tıkla.
3. Bilgisayarında `pyss-yayin` klasörünü aç, içindeki **tüm dosya ve klasörleri (`data`, `src`, `render.yaml`, `Procfile`, `README.md`, `requirements.txt`, `.gitignore`)** seçip (`Ctrl+A`) tarayıcıdaki yükleme kutusuna **sürükleyip bırak**.
4. Dosyalar yüklendikten sonra alttaki yeşil **Commit changes** butonuna bas.

*(Not: Bilgisayarına Git kurarsan `git init`, `git add .`, `git commit`, `git push` ile de güncelleyebilirsin.)*

### Adım 2: Render'da Ücretsiz Yayınla
1. [render.com](https://render.com) adresine gir ve **GitHub ile giriş yap**.
2. Sağ üstten **New + → Blueprint** (veya **Web Service**) seç.
3. `pyss` deponu seç.
   - **Blueprint** seçersen projedeki `render.yaml` dosyasını otomatik okur!
   - **Web Service** seçersen:
     - **Runtime:** `Python 3`
     - **Build Command:** *(boş bırakabilirsin)*
     - **Start Command:** `python src/app.py`
     - **Instance Type:** `Free`
4. **Deploy** butonuna bas. 1–2 dakika içinde sana `https://pyss-xxxx.onrender.com` gibi kalıcı bir adres verir.

> **Not:** Ücretsiz Render servisi 15 dakika kullanılmayınca uykuya geçer ve ilk açılışta 20–30 sn uyanması sürebilir. **Pyss** ilerlemeni telefonunun tarayıcısında da otomatik yedeklediği için sunucu uyusa bile XP, rozet ve rekorların kaybolmaz!

---

## Yöntem 2: Bilgisayarın Açıkken Anlık Link (Cloudflare Tunnel)
GitHub veya hesap açmadan bilgisayarın açıkken tek komutla telefon linki almak istersen:
1. Bir terminalde Pyss'i başlat:
   ```powershell
   python src/app.py
   ```
2. İkinci terminalde [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/) (`cloudflared`) çalıştır:
   ```powershell
   cloudflared tunnel --url http://127.0.0.1:8000
   ```
3. Ekranda çıkan `https://xxxx.trycloudflare.com` adresini telefonundan aç.

---

## 📲 Telefona Uygulama Gibi (Tam Ekran PWA) Ekleme
Yayınladığın linki telefonunda açtıktan sonra:
- **Android (Chrome):** Sağ üstteki `⋮` menü → **Ana ekrana ekle** / **Uygulamayı yükle**
- **iPhone (Safari):** Alt ortadaki **Paylaş** (`↑`) simgesi → **Ana Ekrana Ekle**

Artık **Pyss** telefonunun ana ekranında kendi ikonuyla gerçek bir mobil uygulama gibi tam ekran açılır!
