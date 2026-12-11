"""Render the GitHub Pages site into _site using deployment settings."""
import hashlib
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

def icon(name):
    return f'<svg class="icon" aria-hidden="true"><use href="assets/icons.svg#{name}"></use></svg>'


display_phone = f"+{phone[:2]} {phone[2:5]} {phone[5:8]} {phone[8:10]} {phone[10:]}" if phone else ""
call = f'<a class="button phone-number" href="tel:+{phone}">{icon("phone")} {display_phone}</a>' if phone else ""
header_call = call.replace('button phone-number', 'button small phone-number')
source = source.replace("<!-- HEADER_PHONE -->", header_call or '<a class="button small" href="#iletisim">Ücretsiz keşif</a>')
guide = (root / "boya-badana.html").read_text(encoding="utf-8")
guide = guide.replace("<!-- HEADER_PHONE -->", header_call or '<a class="button small" href="./#iletisim">Ücretsiz keşif</a>')
chat = f'<a class="button whatsapp" href="https://wa.me/{whatsapp}">{icon("chat")} WhatsApp</a>' if whatsapp else ""
hero_call = call.replace('button phone-number', 'button phone-inline phone-number')
source = source.replace("<!-- HERO_CONTACT -->", f"{hero_call}{chat}")
links = f'<div class="actions">{call}{chat}</div>' if call or chat else '<p class="actions">Keşif için iletişim bilgisi yakında burada paylaşılacak.</p>'
source = source.replace("<!-- CONTACT_LINKS -->", links)
footer_contact = f'{call}{chat}' if call or chat else ''
source = source.replace("<!-- FOOTER_CONTACT -->", footer_contact)
guide = guide.replace("<!-- FOOTER_CONTACT -->", footer_contact)

if whatsapp:
    form = f"""
<form id="kesif-formu" action="https://wa.me/{whatsapp}">
<label>İlçe<input name="ilce" placeholder="Örn. Kağıthane" maxlength="60" required></label>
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
    mobile_contact = f'<nav class="mobile-contact" aria-label="Hızlı iletişim">{call}{chat}</nav>'
    source = source.replace("</body>", f"{mobile_contact}\n</body>")
    guide = guide.replace("<!-- MOBILE_CONTACT -->", mobile_contact)

schema_pattern = r'(<script type="application/ld\+json">)\s*(.*?)\s*(</script>)'
schema = json.loads(re.search(schema_pattern, source, re.S)[2])
if phone:
    schema["telephone"] = f"+{phone}"
if public_url:
    homepage = f"{public_url}/"
    schema["url"] = homepage
    sitemap_url = f"{public_url}/sitemap.xml"
    safe_url = html.escape(homepage, quote=True)
    def share_metadata(page_url):
        return "\n".join([
            f'<link rel="canonical" href="{page_url}">',
            f'<meta property="og:url" content="{page_url}">',
            '<meta property="og:site_name" content="İstanbul Boya Badana">',
            f'<meta property="og:image" content="{safe_url}assets/paylasim.jpg">',
            '<meta property="og:image:type" content="image/jpeg">',
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            '<meta property="og:image:alt" content="Emrah Aydın, İstanbul boya badana ve ücretsiz yerinde keşif. Örnek salon görseli.">',
            '<meta name="twitter:card" content="summary_large_image">',
        ])

    source = source.replace("<!-- PUBLIC_URL_METADATA -->", share_metadata(safe_url))
    guide = guide.replace("<!-- PUBLIC_URL_METADATA -->", share_metadata(f"{safe_url}boya-badana.html"))
    (site / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{safe_url}</loc></url><url><loc>{safe_url}boya-badana.html</loc></url></urlset>\n',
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
for asset in ("assets/style.css", "assets/site.js"):
    version = hashlib.sha256((site / asset).read_bytes()).hexdigest()[:12]
    source = source.replace(f'"{asset}"', f'"{asset}?v={version}"')
    guide = guide.replace(f'"{asset}"', f'"{asset}?v={version}"')

(site / "boya-badana.html").write_text(guide, encoding="utf-8")
(site / "index.html").write_text(source, encoding="utf-8")
(site / ".nojekyll").touch()
