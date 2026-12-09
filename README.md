# Emrah Aydın · İstanbul Boya Badana

Türkçe, mobil uyumlu statik tanıtım sitesi. Tarayıcıda HTML, CSS ve JavaScript ile çalışır. Python 3 yalnızca yayın dosyalarını üretmek için kullanılır.

## Yerel önizleme

```sh
python3 build.py
python3 -m http.server 8000 --directory _site
```

Tarayıcıda http://localhost:8000 adresini aç. Telefon ve WhatsApp bağlantıları varsayılan olarak Emrah Aydın’ın numarasını kullanır.

## GitHub Pages

1. Kaynak dosyalarını `main` dalına gönder.
2. **Settings → Pages → Build and deployment → Source** altında **GitHub Actions** seç.
3. Numarayı ileride değiştirmek için **Settings → Secrets and variables → Actions → Variables** altında `PHONE` değerine yeni numarayı `+90` ile başlayacak biçimde gir. WhatsApp numarası farklıysa ayrıca `WHATSAPP` değişkenini gir.
4. **Actions → GitHub Pages → Run workflow** ile yayını başlat. Sonraki `main` güncellemeleri otomatik yayınlanır.

Yayın adresi, canonical bağlantı, sosyal paylaşım meta verileri ve sitemap için Pages yapılandırmasından alınır. WhatsApp formu mesajı hazırlar. Ziyaretçi gönderimi WhatsApp’ta tamamlar. Site form verisini saklamaz. Kapak görseli örnek bir iç mekânı gösterir.
