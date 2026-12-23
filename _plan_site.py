# -*- coding: utf-8 -*-
"""Page plan du site /site-map/ en 4 langues, depuis sitemap.xml. python _plan_site.py (depuis site-v5/)
Idempotent. Après une page neuve : _build_sitemap.py, _plan_site.py, puis _build_sitemap.py si /site-map/ est nouvelle.
Gabarit = /legal/ de chaque langue. Lien « plan du site » posé au pied des 4 accueils seulement."""
import datetime, html, json, os, re
from urllib.parse import quote

BASE = "https://mishpachatours.com"
T = {
    "": dict(titre="Site map", desc="Every page of the Mishpacha Tours website on one page: kosher chalets, ski resorts, meals and services, Jewish Lyon, contact.",
             intro="Every page of this site, on one page.", groupes=["Chalets", "Resorts", "Kosher meals, holidays and transfers", "Jewish Lyon", "Mishpacha Tours"]),
    "fr/": dict(titre="Plan du site", desc="Toutes les pages du site Mishpacha Tours sur une seule page : chalets casher, stations de ski, repas et services, Lyon juif, contact.",
                intro="Toutes les pages du site, sur une seule page.", groupes=["Chalets", "Stations", "Repas casher, fêtes et transferts", "Lyon juif", "Mishpacha Tours"]),
    "es/": dict(titre="Mapa del sitio", desc="Todas las páginas del sitio de Mishpacha Tours en una sola página: chalets kosher, estaciones de esquí, comidas y servicios, Lyon judía, contacto.",
                intro="Todas las páginas del sitio, en una sola página.", groupes=["Chalets", "Estaciones", "Comidas kosher, fiestas y traslados", "Lyon judía", "Mishpacha Tours"]),
    "he/": dict(titre="מפת האתר", desc="כל עמודי האתר של Mishpacha Tours בעמוד אחד: צ'אלות כשרות, אתרי סקי, ארוחות ושירותים, ליון היהודית ויצירת קשר.",
                intro="כל עמודי האתר בעמוד אחד.", groupes=["צ'אלות", "אתרי סקי", "ארוחות כשרות, חגים והסעות", "ליון היהודית", "Mishpacha Tours"]),
}
ENTREPRISE = {"", "about", "contact", "credits", "legal", "privacy", "terms", "plan-your-trip"}
SERVICES = {"activities-alps-kosher-families", "kosher-february-ski-holidays-alps", "kosher-meals-delivered-alps", "kosher-pesach-french-alps", "kosher-services-french-alps",
            "kosher-ski-holidays-french-alps", "kosher-vacation-french-alps", "kosher-van-transfers", "kosher-yeshiva-week-ski-alps", "minyan-sefer-torah-alps",
            "private-kosher-chef-alps", "shabbat-holiday-meals-alps", "spa-massage-alps", "summer-in-the-alps-jewish-families"}
LYON = {"kosher-restaurants-lyon", "kosher-shabbat-meals-catering-lyon"}


def groupe(s):
    if s in ENTREPRISE: return 4
    if s in SERVICES: return 2
    if "chalet" in s or "villa" in s: return 0
    if s == "alps" or (s.startswith("kosher-") and s not in LYON): return 1
    return 3


def lire(p): return open(p, encoding="utf-8", newline="").read()
def ecrire(p, h): os.makedirs(os.path.dirname(p) or ".", exist_ok=True); open(p, "w", encoding="utf-8", newline="").write(h)
def remplacer(motif, neuf, h):
    h, n = re.subn(motif, lambda m: neuf, h, flags=re.S)
    assert n, motif
    return h


plan = [u.strip("/") for u in re.findall(r"<loc>" + BASE + r"(/[^<]*)</loc>", lire("sitemap.xml"))]
for lang, t in T.items():
    h = lire(f"{lang}legal/index.html")
    vieux = re.search(r"<title>(.*?) \| Mishpacha Tours</title>", h).group(1)
    accueil, court = re.search(r'<p class="fil"><a href="[^"]*">([^<]*)</a> / ([^<]*)</p>', h).groups()
    # message WhatsApp et sujet : le titre de la page mentions légales devient celui du plan
    for a, b in ((vieux, t["titre"]), ("Legal notice and publisher", T[""]["titre"])):
        h = h.replace(quote(a), quote(b)).replace(quote(a, safe=""), quote(b, safe="")).replace(a, b)
    h = remplacer(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(t["desc"])}">', h)
    h = remplacer(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(t["desc"])}">', h)
    url = f"{BASE}/{lang}site-map/"
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": accueil, "item": f"{BASE}/{lang}"},
              {"@type": "ListItem", "position": 2, "name": t["titre"], "item": url}]},
          {"@context": "https://schema.org", "@type": "WebPage", "@id": url, "url": url, "name": t["titre"], "description": t["desc"], "inLanguage": lang.strip("/") or "en",
           "publisher": {"@id": BASE + "/#organization"}, "isPartOf": {"@type": "WebSite", "url": f"{BASE}/{lang}", "name": "Mishpacha Tours"}}]
    h = remplacer(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", h)

    autres = tuple(l for l in T if l)
    pages = [u for u in plan if (u + "/").startswith(lang)] if lang else [u for u in plan if not (u + "/").startswith(autres)]
    listes = [[], [], [], [], []]
    for u in pages:
        s = (u + "/")[len(lang):].strip("/")
        if s == "site-map": continue
        nom = re.search(r"<title>(.*?)</title>", lire((u + "/index.html").lstrip("/")), re.S).group(1).split(" | ")[0].strip()
        listes[groupe(s)].append(f'<li class="dk-sans-ico"><a href="/{u + "/" if u else ""}">{nom}</a><svg class="dk dk-fleche" aria-hidden="true" focusable="false"><use href="/img/pictos.svg#arrow-right"/></svg></li>')
    corps = "".join(f'<section class="clair{" clair-2" if i % 2 else ""} ss wrap conseils"><h2>{g}</h2><ul class="dk-suite">{"".join(l)}</ul></section>'
                    for i, (g, l) in enumerate(zip(t["groupes"], listes)) if l)
    main = (f'<main>\n<section class="pratique-hero"><div class="wrap"><p class="fil"><a href="/{lang}">{accueil}</a> / {t["titre"]}</p>\n'
            f'  <div class="pratique-tete"><div><h1>{t["titre"]}</h1><p class="intro-fiche">{t["intro"]}</p></div></div>\n</div></section>{corps}\n</main>')
    h = remplacer(r"<main>.*?</main>", main, h)
    # adresses propres à la page (canonique, hreflang, sélecteur de langue), sans toucher au lien « mentions légales » du pied
    tete, pied = h.split('<footer class="pied">')
    avant, corps_page = tete.split("<main>")
    tete = avant.replace("legal/", "site-map/") + "<main>" + corps_page
    ecrire(f"{lang}site-map/index.html", tete + '<footer class="pied">' + pied)
    print(f"/{lang}site-map/", [len(l) for l in listes])

    a = lire(f"{lang}index.html")
    if f'href="/{lang}site-map/"' not in a:
        a, n = re.subn(rf'(<a href="/{lang}legal/">[^<]*</a>)', rf'\1<a href="/{lang}site-map/">{t["titre"]}</a>', a)
        assert n == 1, (lang, n)
        ecrire(f"{lang}index.html", a)
