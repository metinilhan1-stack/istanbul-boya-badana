"""Render the GitHub Pages site into _site using deployment settings."""
import html
import json
import os
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

root = Path(__file__).resolve().parent
site = root / "_site"
public_url = os.environ.get("PUBLIC_URL", "").strip().rstrip("/")
phone = re.sub(r"[\s()+-]", "", (os.environ.get("PHONE") or "+90 541 243 59 63"))
whatsapp = re.sub(r"[\s()+-]", "", os.environ.get("WHATSAPP", "")) or phone

for number in (phone, whatsapp):
    if number and not re.fullmatch(r"90[1-9]\d{9}", number):
        raise SystemExit("PHONE ve WHATSAPP numaralarını +90 ile başlayacak şekilde girin.")

if public_url:
    parsed = urlsplit(public_url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.query or parsed.fragment:
        raise SystemExit("PUBLIC_URL geçerli bir HTTPS site adresi olmalı.")

site.mkdir(exist_ok=True)
shutil.copytree(root / "assets", site / "assets", dirs_exist_ok=True)
source = (root / "index.html").read_text(encoding="utf-8")
image = '<img src="assets/interior.webp" width="1200" height="800" alt="Açık renk duvar ve dekoratif çıta uygulaması içeren örnek salon" fetchpriority="high">'
if (site / "assets/interior.webp").exists():
    source = source.replace("<!-- HERO_IMAGE -->", image)

call = f'<a class="button" href="tel:+{phone}">Telefonla ara</a>' if phone else ""
chat = f'<a class="button" href="https://wa.me/{whatsapp}">WhatsApp</a>' if whatsapp else ""
links = f'<div class="actions">{call}{chat}</div>' if call or chat else '<p class="actions">Keşif için iletişim bilgisi yakında burada paylaşılacak.</p>'
source = source.replace("<!-- CONTACT_LINKS -->", links)

if whatsapp:
    form = f"""
<form id="kesif-formu" action="https://wa.me/{whatsapp}">
<label>İlçe<input name="ilce" placeholder="Örn. Kadıköy" maxlength="60" required></label>
<label>Hizmet<select name="hizmet" required>
<option>Boya badana</option><option>Alçı ve yüzey hazırlığı</option><option>Dekorasyon</option><option>Birden fazla hizmet</option>
</select></label>
<label>İşin detayları (isteğe bağlı)<textarea name="not" rows="3" maxlength="600"></textarea></label>
<button class="button" type="submit">Mesajı WhatsApp’ta aç ↗</button>
<noscript><p>Doğrudan mesaj göndermek için yukarıdaki WhatsApp bağlantısını kullanabilirsin.</p></noscript>
</form>
"""
    source = source.replace("<!-- CONTACT_FORM -->", form)

if call or chat:
    source = source.replace("</body>", f'<nav class="mobile-contact" aria-label="Hızlı iletişim">{call}{chat}</nav>\n</body>')

schema_pattern = r'(<script type="application/ld\+json">)\s*(.*?)\s*(</script>)'
schema = json.loads(re.search(schema_pattern, source, re.S)[2])
if phone:
    schema["telephone"] = f"+{phone}"
if public_url:
    homepage = f"{public_url}/"
    schema["url"] = homepage
    sitemap_url = f"{public_url}/sitemap.xml"
    safe_url = html.escape(homepage, quote=True)
    metadata = [
        f'<link rel="canonical" href="{safe_url}">',
        f'<meta property="og:url" content="{safe_url}">',
    ]
    if (site / "assets/interior.webp").exists():
        metadata.append(f'<meta property="og:image" content="{safe_url}assets/interior.webp">')
    source = source.replace("<!-- PUBLIC_URL_METADATA -->", "\n".join(metadata))
    (site / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{safe_url}</loc></url></urlset>\n',
        encoding="utf-8",
    )
    (site / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {sitemap_url}\n", encoding="utf-8")
else:
    for filename in ("sitemap.xml", "robots.txt"):
        (site / filename).unlink(missing_ok=True)

source = re.sub(
    schema_pattern,
    lambda match: f"{match[1]}\n{json.dumps(schema, ensure_ascii=False)}\n{match[3]}",
    source,
    flags=re.S,
)
if not call and not chat:
    source = source.replace("İlçeni ve yaptırmak istediğin işi paylaş. Varsa fotoğrafları WhatsApp üzerinden ekleyebilirsin.", "Keşifte yapılacak işi, kullanılacak malzemeleri ve tahmini süreyi birlikte konuşalım.")
elif not chat:
    source = source.replace(" Varsa fotoğrafları WhatsApp üzerinden ekleyebilirsin.", "")
(site / "index.html").write_text(source, encoding="utf-8")
(site / ".nojekyll").touch()
