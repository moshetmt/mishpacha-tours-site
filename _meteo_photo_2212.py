"""Bannière de la page météo : place des Terreaux (photo sans la fontaine) à la place du parc de la Tête d'Or.
Moshé 22/12 : « Juste terreaux » ; la vidéo de la fontaine montrait une statue seins nus. Idempotent."""
from pathlib import Path
from PIL import Image

R = Path(__file__).parent
src = R / "img/stock/lyon-terreaux.jpg"
im = Image.open(src).convert("RGB")
for w in (640, 960, 1600):
    out = R / f"img/h/hl-lyon-terreaux-{w}.webp"
    if not out.exists():
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(out, "WEBP", quality=82)

ALT = {
    "": "Place des Terreaux, Lyon",
    "fr": "La place des Terreaux, Lyon",
    "es": "La plaza des Terreaux, Lyon",
    "he": "כיכר Terreaux, ליון",
}
n = 0
for lang, alt in ALT.items():
    p = R / lang / "lyon-weather/index.html"
    s = p.read_text(encoding="utf-8")
    i = s.find('<img src="/img/h/hl-lyon-tete-d-or-960.webp"')
    if i < 0:
        continue
    j = s.index("fetchpriority", i)
    neuf = ('<img src="/img/h/hl-lyon-terreaux-960.webp" srcset="/img/h/hl-lyon-terreaux-640.webp 640w, '
            '/img/h/hl-lyon-terreaux-960.webp 960w, /img/h/hl-lyon-terreaux-1600.webp 1600w" sizes="100vw" '
            f'alt="{alt}" width="1600" height="1200" ')
    s = s[:i] + neuf + s[j:]
    p.write_text(s, encoding="utf-8")
    n += 1
print(n, "pages")
