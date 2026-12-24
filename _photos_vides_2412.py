# Page des chalets et accueils (4 langues) : photos de la fiche goKosher, vides réduits, textes de photo traduits.
# Demande de Moshé du 24/12/2026. Idempotent. A relancer après _finition_2412.py.
import re, os, glob
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LG = ('', 'fr/', 'es/', 'he/')
# ancienne vignette -> (photo, textes EN, FR, ES, HE)
PH = {
 'saint-gervais-exterieur': ('saint-gervais-hiver', "Chalet Crystal in Saint-Gervais Mont-Blanc under snow", "Chalet Crystal à Saint-Gervais Mont-Blanc sous la neige", "Chalet Crystal en Saint-Gervais Mont-Blanc bajo la nieve", "צ'אלה קריסטל המושלגת בסן ז'רווה מון בלאן"),
 'courchevel-prestige-salle-a-manger': ('courchevel-prestige-piscine', "Indoor pool, Chalet Impérial, Courchevel 1850", "Piscine intérieure, Chalet Impérial, Courchevel 1850", "Piscina interior, Chalet Impérial, Courchevel 1850", "הבריכה המקורה, צ'אלה אימפריאל, קורשבל 1850"),
 'les-deux-alpes-piscine-salle-a-manger-vue': ('les-deux-alpes-piscine-exterieur', "Chalet Neige Éternelle in Les Deux Alpes at dusk", "Chalet Neige Éternelle aux Deux Alpes à la tombée du jour", "Chalet Neige Éternelle en Les Deux Alpes al anochecer", "צ'אלה נז' אטרנל בלה דז אלפ בשעת בין ערביים"),
 'megeve-n0-apt-sejour': ('megeve-spa-mont-blanc', "Mont Blanc seen from the hot tub, Chalet Loup Blanc near Megève", "Le Mont-Blanc vu du jacuzzi, Chalet Loup Blanc près de Megève", "El Mont Blanc visto desde el jacuzzi, Chalet Loup Blanc cerca de Megève", "הנוף למון בלאן מהג'קוזי, ליד מג'ב"),
 'polaire-salle-a-manger': ('polaire-terrasse-nuit', "Terrace at night, Chalet Étoile Polaire, Tignes", "La terrasse le soir, Chalet Étoile Polaire, Tignes", "La terraza de noche, Chalet Étoile Polaire, Tignes", "המרפסת בלילה, צ'אלה אטואל פולר, טין"),
 'wp-table-fete': ('wp-ext-bleu', "Chalet King David in Les Deux Alpes under a blue sky", "Chalet King David aux Deux Alpes sous un ciel bleu", "Chalet King David en Les Deux Alpes bajo un cielo azul", "צ'אלה קינג דייוויד בלה דז אלפ תחת שמיים כחולים"),
}
TABLE = {'fr/': 'Table dressée', 'es/': 'Mesa puesta', 'he/': 'פינת האוכל'}

def vignette(nom):
    """672 et 1344 px au format des cartes, depuis la vraie photo, sans agrandir au-delà de l'original."""
    im = Image.open(f'img/chalet/{nom}.jpg').convert('RGB'); W, H = im.size; r = 1264 / 848
    w, h = (W, int(W / r)) if W / H < r else (int(H * r), H)
    x, y = (W - w) // 2, (H - h) // 2; im = im.crop((x, y, x + w, y + h))
    for l in (672, 1344):
        d = f'img/chalet/min/{nom}-{l}.webp'
        if not os.path.exists(d): im.resize((l, round(l / r)), Image.LANCZOS).save(d, quality=80, method=6)

def cartes(t, i):
    def une(m):
        a = m.group(0)
        s = re.search(r'<img src="/img/chalet/min/([\w-]+)-672\.webp"([^>]*)>', a)
        if not s: return a
        nom, reste = s.group(1), s.group(2)
        if nom in PH:
            p = PH[nom]; nom = p[0]; reste = re.sub(r'alt="[^"]*"', lambda _: f'alt="{p[1 + i]}"', reste)
        if os.path.exists(f'img/chalet/{nom}.jpg'):
            vignette(nom); reste = re.sub(r' (srcset|sizes)="[^"]*"', '', reste)
            reste = f' srcset="/img/chalet/min/{nom}-672.webp 672w, /img/chalet/min/{nom}-1344.webp 1344w" sizes="(min-width:1000px) 560px, 92vw"' + reste
        return a[:s.start()] + f'<img src="/img/chalet/min/{nom}-672.webp"{reste}>' + a[s.end():]
    return re.sub(r'<article class="kwp-carte.*?</article>', une, t, flags=re.S)

def hero(t):
    im = Image.open('img/chalet/saint-gervais-hiver.jpg').convert('RGB')
    for l in (640, 960, 1600):
        d = f'img/h/chalet-neige-{l}.webp'
        if not os.path.exists(d): im.resize((l, round(im.height * l / im.width)), Image.LANCZOS).save(d, quality=80, method=6)
    t = t.replace('<section class="hero lead-hero3" data-video="chalets">', '<section class="hero lead-hero3">')
    t = t.replace('/img/h/wp-soleil-', '/img/h/chalet-neige-')
    return re.sub(r'(<img src="/img/h/chalet-neige-960\.webp"[^>]*?)width="1600" height="1600"', r'\1width="1600" height="1066"', t)

CSS = '''
/* VIDE-2412 : page des chalets et accueils, un seul vide entre deux sections (80 px ordinateur, 56 px téléphone) */
SEL main>:is(.ss,.ticket-zone){padding-top:40px!important;padding-bottom:40px!important;margin-top:0!important;margin-bottom:0!important}
SEL main>:is(.etapes,.kwp-noir){padding-top:64px!important;padding-bottom:64px!important}
SEL main>.reve{padding-top:40px!important;padding-bottom:24px!important}
SEL main>.cta-etapes{padding-top:24px!important;padding-bottom:40px!important;margin:0 auto!important}
@media (max-width:760px){SEL.wp-nav main>.lead-hero3>img{object-position:72% 50%!important}SEL main>:is(.ss,.ticket-zone){padding-top:28px!important;padding-bottom:28px!important}SEL main>:is(.etapes,.kwp-noir){padding-top:44px!important;padding-bottom:44px!important}}
@media (min-width:1000px){SEL main .l3-hub .kwp-cartes:has(>.kwp-carte:only-child){grid-template-columns:1fr!important}SEL main .l3-hub .kwp-carte:only-child{display:grid!important;grid-template-columns:3fr 2fr;gap:40px;align-items:center}}
SEL.wp-nav main>.lead-hero3::before{background-image:linear-gradient(rgba(0,0,0,.78) 0,rgba(0,0,0,.66) 72px,rgba(0,0,0,0) 200px),linear-gradient(rgba(0,0,0,0) 0%,rgba(0,0,0,0) 32%,rgba(0,0,0,.42) 52%,rgba(0,0,0,.68) 72%,rgba(0,0,0,.74) 100%)!important}
/* /VIDE-2412 */
'''.replace('SEL', 'html body.lv.v2412' + ''.join(f':not(#v{n})' for n in range(1, 18)))

if __name__ == '__main__':
    for i, l in enumerate(LG):
        for page in ('kosher-chalets/index.html', 'index.html'):
            f = l + page; t = o = open(f, encoding='utf-8', newline='').read()
            t = cartes(t, i)
            if page != 'index.html': t = hero(t)
            if 'v2412' not in t: t = t.replace('<body class="', '<body class="v2412 ', 1)
            if l == '' and page != 'index.html':
                t = t.replace('Kosher Chalets in the Alps: Chef, Shabbat, Minyan | Mishpacha Tours', 'Kosher Ski Chalets in the Alps: Private Chef, Shabbat | Mishpacha Tours')
            if t != o: open(f, 'w', encoding='utf-8', newline='').write(t)
            print(f, 'modifié' if t != o else 'inchangé', t.count('1344w'), 'cartes en double taille')
    n = 0
    for l, mot in TABLE.items():
        for f in glob.glob(l + '**/index.html', recursive=True):
            t = open(f, encoding='utf-8', newline='').read(); u = t.replace('alt="Set table', f'alt="{mot}')
            if u != t: open(f, 'w', encoding='utf-8', newline='').write(u); n += 1
    print('textes de photo anglais traduits sur', n, 'pages')
    # plan des photos pour Google Images : une entrée par page de chalet
    from html import escape
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    site = 'https://mishpachatours.com/'; plan = open('sitemap.xml', encoding='utf-8').read(); np = 0
    for u in re.findall(r'<loc>(.*?)</loc>', plan):
        if 'chalet' not in u: continue
        m = re.search(r'<main.*?</main>', open(u.replace(site, '') + 'index.html', encoding='utf-8').read(), re.S).group(0)
        im = list(dict.fromkeys(re.findall(r'<img[^>]*? src="/(img/(?:chalet|h)/[^"]+)"', m)))
        im = [i for i in im if os.path.exists(i)]
        x.append(f'<url><loc>{u}</loc>' + ''.join(f'<image:image><image:loc>{escape(site + i)}</image:loc></image:image>' for i in im) + '</url>'); np += len(im)
    open('sitemap-images.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(x + ['</urlset>', '']))
    r = open('robots.txt', encoding='utf-8', newline='').read()
    if 'sitemap-images' not in r: open('robots.txt', 'w', encoding='utf-8', newline='').write(r.rstrip() + '\nSitemap: ' + site + 'sitemap-images.xml\n')
    print('plan des photos :', len(x) - 2, 'pages,', np, 'photos')
    c = open('lv.css', encoding='utf-8', newline='').read()
    c = re.sub(r'\n/\* VIDE-2412 .*?/\* /VIDE-2412 \*/\n', '', c, flags=re.S) + CSS
    open('lv.css', 'w', encoding='utf-8', newline='').write(c)
