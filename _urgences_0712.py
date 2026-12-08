# -*- coding: utf-8 -*-
"""Urgences du 07/12/2026 (Moshe) : (1) accueil EN : 3 liens /contact-quick/ -> /plan-your-trip/ ;
(2) demandes de VISITE de Lyon par WhatsApp : numero de la guide 33767711259 au lieu de 33652092301,
    message en anglais pour les boutons de visite des pages /he/ (la guide ne lit pas l'hebreu).

Idempotent. Depuis site-v5/ :  python -X utf8 _urgences_0712.py [--dry] [--table <fichier.md>]
Touche : index.html, index.md (miroirs). Jamais : JSON-LD, tel:, js/court.js, liens 33781823193, espace/, maquette-chalet-lv/.
"""
import io, os, re, sys, json, collections
from urllib.parse import quote, unquote

ROOT = os.environ.get("SITE_ROOT") or os.path.dirname(os.path.abspath(__file__))
OLD, GUIDE = "33652092301", "33767711259"
DRY = "--dry" in sys.argv
TABLE = sys.argv[sys.argv.index("--table") + 1] if "--table" in sys.argv else None
SKIP = {"espace", "maquette-chalet-lv", "apps-script", "img", "fonts", "catalogues", ".git", "__pycache__", "node_modules"}

def lire(p): return io.open(p, encoding="utf-8", newline="").read()
def ecrire(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)

# ------------------------------------------------------------------ 1. accueil EN
def accueil():
    p = os.path.join(ROOT, "index.html")
    h = lire(p)
    n = h.count('href="/contact-quick/"')
    h2 = h.replace('href="/contact-quick/"', 'href="/plan-your-trip/"')
    if h2 != h and not DRY: ecrire(p, h2)
    return n


# ------------------------------------------------------------------ 3. repli WhatsApp du formulaire (echec d'envoi) : parcours visite de Lyon (intention d) -> guide
REPLI_OLD = "a.href='https://wa.me/" + OLD + "?text='+encodeURIComponent(txt)"
REPLI_NEW = "a.href='https://wa.me/'+(branch()==='d'?'" + GUIDE + "':'" + OLD + "')+'?text='+encodeURIComponent(txt)"
def repli():
    n = 0
    cibles = [os.path.join(ROOT, "_build_demande.py")] + [os.path.join(ROOT, *(([l] if l != "en" else []) + ["plan-your-trip", "index.html"])) for l in ("en", "fr", "es", "he")]
    for p in cibles:
        h = lire(p)
        if REPLI_OLD in h:
            n += h.count(REPLI_OLD)
            if not DRY: ecrire(p, h.replace(REPLI_OLD, REPLI_NEW))
    return n

# ------------------------------------------------------------------ 2. classement des messages
# visite de Lyon = le message demande une visite, un tour, un itineraire, Izieu, Escale/Stopover, Memoire
VISIT = {
    "en": re.compile(r"\btour\b|\bvisit\b|izieu|itinerary|stopover", re.I),
    "fr": re.compile(r"\bvisite\b|izieu|itin[ée]raire|escale", re.I),
    "es": re.compile(r"\bvisita\b|izieu|itinerario|escala", re.I),
    "he": re.compile(r"סיור|טיול היום|איזיה|מסלול יהודי|ביקור|עצירת"),
}
ORIGINE = re.compile(r"[«“\"”»].*?[«“\"”»]", re.S)
AMBIGU = [   # message qui demande une visite MAIS mele autre chose : bascule faite, signalee a Moshe
    (re.compile(r"shabbat|chabbat|shabat|שבת", re.I), "visite + Shabbat"),
    (re.compile(r"escort|escorte|escolta|ליווי", re.I), "visite avec escorte de securite"),
    (re.compile(r"alps|alpes|אלפים", re.I), "visite de Lyon en route vers les Alpes"),
]
def reste_apres_origine(t):
    return ORIGINE.sub("", t, count=1)

def est_visite(lang, t):
    return bool(VISIT[lang].search(reste_apres_origine(t)))

def texte(raw):  # 'text=' d'un lien -> texte
    return unquote(raw)

# pas de $ ni de ` dans un lien statique : le "chercheur" JS (modele de message) est traite a part
WA_RE = re.compile(r"(https://wa\.me/)" + OLD + r"(\?text=)([^\"'\s<>)&`$]*)")
EN_TOURS = "['Jewish Lyon','Memory: the CHRD','Memory: Montluc and Neveh Shalom','Stopover','Izieu','Alps: kosher services']"
CHERCHEUR = re.compile(r"(const t=`)([^`]*\$\{f\.tour\.value\}[^`]*)(`;window\.open\('https://wa\.me/)" + OLD + r"(\?text=')")

def pages():
    for d, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if not x.startswith("_") and x not in SKIP]
        for f in fs:
            if f in ("index.html", "index.md"):
                p = os.path.join(d, f)
                rel = os.path.relpath(p, ROOT).replace("\\", "/")
                parts = rel.split("/")[:-1]
                lang = parts[0] if parts and parts[0] in ("fr", "es", "he") else "en"
                slug = "/".join(parts[1:] if lang != "en" else parts)
                yield p, rel, lang, slug, f

def liens_wa(h):
    """liens vers le numero de Moshe hors JSON-LD"""
    zones = [(m.start(), m.end()) for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>.*?</script>', h, re.S)]
    for m in WA_RE.finditer(h):
        if any(a <= m.start() < b for a, b in zones): continue
        yield m

def titre_en(slug):
    """nom de page cite dans les messages de la page EN jumelle"""
    for f in ("index.html", "index.md"):
        p = os.path.join(ROOT, *(slug.split("/") if slug else []), f)
        if os.path.exists(p):
            for m in WA_RE.finditer(lire(p)):
                t = texte(m.group(3))
                mm = re.search(r"I am reading “(.*?)”", t)
                if mm: return mm.group(1)
    return None

def apprendre_he_en():
    """dictionnaire phrase HE -> phrase EN, appris sur les pages jumelles ayant le meme nombre de liens"""
    dico = collections.defaultdict(collections.Counter)
    for p, rel, lang, slug, f in pages():
        if lang != "he" or f != "index.html": continue
        pe = os.path.join(ROOT, *(slug.split("/") if slug else []), "index.html")
        if not os.path.exists(pe): continue
        lh = [texte(m.group(3)) for m in WA_RE.finditer(lire(p))]
        le = [texte(m.group(3)) for m in WA_RE.finditer(lire(pe))]
        if len(lh) != len(le): continue
        for a, b in zip(lh, le):
            ra, rb = reste_apres_origine(a), reste_apres_origine(b)
            if est_visite("he", a) and est_visite("en", b):      # on n'apprend qu'entre deux boutons de visite (evite les decalages d'ordre)
                dico[norm(ra, "he")][norm(rb, "en")] += 1
    return dico

def norm(t, lang):
    """phrase sans salutation ni mention de page"""
    t = t.strip()
    t = re.sub(r"^(Hello Mishpacha Tours|Hello|שלום Mishpacha Tours|שלום)\s*,\s*", "", t)
    t = re.sub(r"^(I am reading|קראתי את העמוד)\s*[.:]?\s*", "", t)
    t = re.sub(r"^[\s.]+", "", t)
    return t

def traiter():
    stats = collections.Counter()
    msgs = collections.defaultdict(lambda: collections.Counter())   # (lang, bascule?, message normalise) -> n
    ambigus = collections.defaultdict(collections.Counter)
    he_sans_dico = collections.Counter()
    dico = apprendre_he_en()
    unique = {k: v.most_common(1)[0][0] for k, v in dico.items()}
    conflits = [k for k, v in dico.items() if len(v) > 1]
    modifies = []
    for p, rel, lang, slug, f in pages():
        h = lire(p)
        titre = titre_en(slug) if lang == "he" else None

        def remp(m):
            t = texte(m.group(3))
            cle = norm(t, lang)
            cle = re.sub(r"«.*?»|“.*?”|\".*?\"", "«P»", cle, count=1)
            if est_visite(lang, t):
                new = t
                if lang == "he":
                    ph = norm(reste_apres_origine(t), "he")
                    en = unique.get(ph)
                    if en is None or titre is None:
                        he_sans_dico[(slug, ph[:70])] += 1
                        stats[(lang, "laisse_non_traduit")] += 1
                        return m.group(0)
                    new = "Hello Mishpacha Tours, I am reading “" + titre + "”. " + en
                    if "אנגלית" in t and re.search(r"Preferred language:\s*$", new): new = new + " English"
                for rx, nom in AMBIGU:
                    if rx.search(reste_apres_origine(new if lang != "he" else new)): ambigus[nom][lang] += 1
                stats[(lang, "bascule")] += 1
                msgs[(lang, "bascule", cle[:160])]["n"] += 1
                return m.group(1) + GUIDE + m.group(2) + quote(new, safe="")
            stats[(lang, "laisse")] += 1
            msgs[(lang, "laisse", cle[:160])]["n"] += 1
            return m.group(0)

        # on protege le JSON-LD
        morceaux = re.split(r"(<script[^>]*application/ld\+json[^>]*>.*?</script>)", h, flags=re.S)
        sortie = []
        for mo in morceaux:
            if mo.startswith("<script") and "ld+json" in mo[:120]:
                sortie.append(mo); continue
            mo2 = WA_RE.sub(remp, mo)
            # chercheur JS (modele `...${f.tour.value}...`) : demande de disponibilite d'une visite
            def chercheur(m):
                tpl = m.group(2)
                new = tpl
                if lang == "he":
                    en = titre
                    if titre is None: stats[(lang, "chercheur_laisse")] += 1; return m.group(0)
                    new = ("Hello Mishpacha Tours, I am reading “" + titre + "”. I would like to check availability for the ${" + EN_TOURS + "[f.tour.selectedIndex]||f.tour.value} tour. "
                           "Dates: ${f.dates.value||'/'} / Number of people: ${f.personnes.value||'/'} / Preferred language: English")
                stats[(lang, "chercheur_bascule")] += 1
                # l'option 6 de la liste (« Alpes : services casher ») reste chez l'operateur : numero choisi a l'envoi
                return m.group(1) + new + m.group(3) + "'+(f.tour.selectedIndex===5?'" + OLD + "':'" + GUIDE + "')+'" + m.group(4)
            mo2 = CHERCHEUR.sub(chercheur, mo2)
            sortie.append(mo2)
        h2 = "".join(sortie)
        if h2 != h:
            modifies.append(rel)
            if not DRY: ecrire(p, h2)
    return stats, msgs, ambigus, he_sans_dico, conflits, modifies

if __name__ == "__main__":
    n = accueil()
    print("accueil EN : %d lien(s) /contact-quick/ -> /plan-your-trip/" % n)
    print("repli formulaire (generateur + 4 pages) : %d remplacement(s)" % repli())
    stats, msgs, ambigus, hsd, conflits, modifies = traiter()
    print("fichiers modifies :", len(modifies))
    for k in sorted(stats): print(k, stats[k])
    print("ambigus (bascules mixtes) :", {k: dict(v) for k, v in ambigus.items()})
    print("HE non traduits (laisses) :", sum(hsd.values()), list(hsd.items())[:10])
    print("conflits dico HE->EN :", len(conflits))
    if TABLE:
        with io.open(TABLE, "w", encoding="utf-8") as o:
            for (lang, etat, m), c in sorted(msgs.items(), key=lambda x: (x[0][0], x[0][1], -x[1]["n"])):
                o.write("%s\t%s\t%d\t%s\n" % (lang, etat, c["n"], m))
