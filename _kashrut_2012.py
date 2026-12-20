# -*- coding: utf-8 -*-
"""Moshé 20/12 : « 2 avec une page kashrus ». Idempotent, à lancer APRES _marron_1812.py et _accueil_1812.py.
1. Fiches chalet (main.lc, 4 langues) : le sceau rond posé sur la photo et le grand cadre « Kashrut certificate »
   sont masqués ; un bandeau chocolat fin sous la photo les remplace et mène à la page cacherout.
2. Page /kashrut/ en 4 langues, clonée sur la coquille de /minyan-sefer-torah-alps/ (en-tête et pied des pages Alpes).
   Texte : seulement des faits déjà écrits sur le site. « Chalav Yisrael » laissé de côté (reformulation en attente)."""
import io, os, re, glob, json
from urllib.parse import quote
ICI = os.path.dirname(os.path.abspath(__file__))
SLUG = "kashrut"
SRC = "minyan-sefer-torah-alps"
C = "#2E1A10"
Q = "html body.lv" + "".join(":not(#ks%d)" % i for i in range(1, 23))
T = {
 "": dict(fil=("Home", "Kosher services in the Alps", "Kashrut"),
   titre="Kashrut of our kosher stays in the Alps | Mishpacha Tours",
   desc="Kosher lamehadrin, certified by Beth Habad Grenoble-Alpes, Rav Yehia Lahiany. Who certifies, the kitchen of your chalet, the meals and Shabbat.",
   h1="Kashrut<br><i>who certifies, and what it covers</i>",
   ou="Kosher lamehadrin, certified by Beth Habad Grenoble‑Alpes, Rav Yehia Lahiany.",
   b="Kosher lamehadrin · Shomer Shabbat", i="Beth Habad Grenoble‑Alpes, Rav Yehia Lahiany",
   blocs=[("Who certifies", "The kashrut of our stays in the Alps is under the supervision of Beth Habad Grenoble-Alpes, Rav Yehia Lahiany. The certificate covers the meals and the service of Mishpacha Tours."),
          ("The kitchen of your chalet", "Our team kashers the kitchen before you arrive. When a private chef comes, the kitchen is kashered before the chef cooks."),
          ("The meals", "A private chef cooks in your chalet, or the meals are prepared under the same supervision and delivered to your resort, ready to reheat."),
          ("Shabbat and holidays", "The service is shomer Shabbat: no delivery and no transfer on Shabbat or on holidays. A plata or a kumkum can be bought for Shabbat."),
          ("In writing, with your quote", "The supervision details come in writing with your quote. Ask us any question about the kosher on WhatsApp.")],
   btn="Ask on WhatsApp", wa="Hello Mishpacha Tours, I am reading “Kashrut”. I have a question about the kosher supervision."),
 "fr": dict(fil=("Accueil", "Services casher dans les Alpes", "Cacherout"),
   titre="Cacherout de nos séjours casher dans les Alpes | Mishpacha Tours",
   desc="Cacher lamehadrin, certifié par le Beth Habad de Grenoble-Alpes, Rav Yehia Lahiany. Qui certifie, la cuisine de votre chalet, les repas et le Chabbat.",
   h1="Cacherout<br><i>qui certifie, et ce que le certificat couvre</i>",
   ou="Cacher lamehadrin, certifié par le Beth Habad de Grenoble‑Alpes, Rav Yehia Lahiany.",
   b="Cacher lamehadrin · Shomer Chabbat", i="Beth Habad de Grenoble‑Alpes, Rav Yehia Lahiany",
   blocs=[("Qui certifie", "La cacherout de nos séjours dans les Alpes est sous la surveillance du Beth Habad de Grenoble-Alpes, Rav Yehia Lahiany. Le certificat couvre les repas et le service de Mishpacha Tours."),
          ("La cuisine de votre chalet", "Notre équipe cachérise la cuisine avant votre arrivée. Quand un chef privé vient, la cuisine est cachérisée avant qu’il cuisine."),
          ("Les repas", "Un chef privé cuisine dans votre chalet, ou les repas sont préparés sous la même surveillance et livrés dans votre station, prêts à réchauffer."),
          ("Chabbat et fêtes", "Le service est shomer Chabbat : aucune livraison ni aucun transfert pendant Chabbat et les fêtes. Plata ou koumkoum en vente pour le Chabbat."),
          ("Par écrit, avec le devis", "Le détail de la surveillance vous est remis par écrit avec le devis. Posez-nous toute question sur le casher par WhatsApp.")],
   btn="Poser une question sur WhatsApp", wa="Bonjour Mishpacha Tours, je lis la page « Cacherout ». J’ai une question sur la surveillance."),
 "es": dict(fil=("Inicio", "Servicios kosher en los Alpes", "Kashrut"),
   titre="Kashrut de nuestras estancias kosher en los Alpes | Mishpacha Tours",
   desc="Kosher lamehadrín, certificado por el Beth Habad Grenoble-Alpes, Rav Yehia Lahiany. Quién certifica, la cocina de su chalet, las comidas y Shabat.",
   h1="Kashrut<br><i>quién certifica y qué cubre el certificado</i>",
   ou="Kosher lamehadrín, certificado por el Beth Habad Grenoble‑Alpes, Rav Yehia Lahiany.",
   b="Kosher lamehadrín · Shomer Shabat", i="Beth Habad Grenoble‑Alpes, Rav Yehia Lahiany",
   blocs=[("Quién certifica", "El kashrut de nuestras estancias en los Alpes está bajo la supervisión del Beth Habad Grenoble-Alpes, Rav Yehia Lahiany. El certificado cubre las comidas y el servicio de Mishpacha Tours."),
          ("La cocina de su chalet", "Nuestro equipo kasheriza la cocina antes de su llegada. Cuando viene un chef privado, la cocina se kasheriza antes de que el chef cocine."),
          ("Las comidas", "Un chef privado cocina en su chalet, o las comidas se preparan bajo la misma supervisión y se entregan en su estación, listas para calentar."),
          ("Shabat y fiestas", "El servicio es shomer Shabat: ninguna entrega ni traslado en Shabat ni en las fiestas. Plata o kumkum a la venta para Shabat."),
          ("Por escrito, con el presupuesto", "Los detalles de la supervisión se entregan por escrito con el presupuesto. Háganos cualquier pregunta sobre lo kosher por WhatsApp.")],
   btn="Preguntar por WhatsApp", wa="Hola Mishpacha Tours, estoy leyendo «Kashrut». Tengo una pregunta sobre la supervisión."),
 "he": dict(fil=("דף הבית", "שירותים כשרים באלפים", "כשרות"),
   titre="הכשרות של השהיות הכשרות שלנו באלפים | Mishpacha Tours",
   desc="כשר למהדרין בהשגחת בית חב״ד גרנובל-אלפים, הרב יחיא לחיאני. מי משגיח, המטבח של הצ'אלה, הארוחות והשבת.",
   h1="כשרות<br><i>מי משגיח ומה ההשגחה כוללת</i>",
   ou="כשר למהדרין בהשגחת בית חב״ד גרנובל-אלפים, הרב יחיא לחיאני.",
   b="כשר למהדרין · שומר שבת", i="בית חב״ד גרנובל-אלפים, הרב יחיא לחיאני",
   blocs=[("מי משגיח", "הכשרות של השהיות שלנו באלפים היא בהשגחת בית חב״ד גרנובל-אלפים, הרב יחיא לחיאני. ההשגחה כוללת את הארוחות ואת השירות של Mishpacha Tours."),
          ("המטבח של הצ'אלה שלכם", "הצוות שלנו מכשיר את המטבח לפני שתגיעו. כשמגיע שף פרטי, המטבח מוכשר לפני שהשף מבשל."),
          ("הארוחות", "שף פרטי מבשל בצ'אלה שלכם, או שהארוחות מוכנות באותה השגחה ונשלחות לאתר הסקי שלכם, מוכנות לחימום."),
          ("שבת וחגים", "השירות הוא שומר שבת: אין משלוחים ואין הסעות בשבת ובחגים. אפשר לרכוש פלטה או קומקום לשבת."),
          ("בכתב, עם הצעת המחיר", "פרטי ההשגחה נמסרים בכתב יחד עם הצעת המחיר. אפשר לשאול אותנו כל שאלה על הכשרות בוואטסאפ.")],
   btn="לשאול בוואטסאפ", wa="שלום Mishpacha Tours, אני קורא את הדף «כשרות». יש לי שאלה על ההשגחה."),
}
LOGO = '<img src="/img/logo-bh-or-300.webp" alt="" width="300" height="240" loading="lazy">'

def lire(p): return io.open(p, encoding="utf-8", newline="").read()
def ecrire(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p) and lire(p) == s: return 0
    io.open(p, "w", encoding="utf-8", newline="").write(s); return 1
def pfx(l): return "/" + l if l else ""

def bande(l):
    t = T[l]
    return ('<!--KSH-2012--><a class="ksh-bande" href="%s/%s/">%s<span><b>%s</b><i>%s</i></span></a><!--/KSH-2012-->'
            % (pfx(l), SLUG, LOGO, t["b"], t["i"]))

def page(l):
    t = T[l]; a = lire(os.path.join(ICI, l, SRC, "index.html"))
    tete, reste = a.split("</head>", 1)
    tete = tete.replace(SRC, SLUG)
    tete = re.sub(r"<title>.*?</title>", "<title>%s</title>" % t["titre"], tete, flags=re.S)
    tete = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + t["desc"], tete)
    tete = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + t["titre"], tete)
    tete = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + t["desc"], tete)
    base = "https://mishpachatours.com" + pfx(l)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t["fil"][0], "item": base + "/"},
        {"@type": "ListItem", "position": 2, "name": t["fil"][1], "item": base + "/kosher-services-french-alps/"},
        {"@type": "ListItem", "position": 3, "name": t["fil"][2], "item": base + "/%s/" % SLUG}]}
    ldh = '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False)
    n = [0]
    def un(m):
        n[0] += 1; return ldh if n[0] == 1 else ""
    tete = re.sub(r'<script type="application/ld\+json">.*?</script>', un, tete, flags=re.S)
    reste = re.sub(r'<script type="application/ld\+json">.*?</script>', un, reste, flags=re.S)
    if not n[0]: tete += ldh
    reste = re.sub(r"<body[^>]*>", '<body class="l3-luxe valora lv kwp-hiver theme-b wp-nav ksh" data-wa-sujet="%s">' % t["fil"][2], reste, count=1)
    wa = "https://wa.me/33652092301?text=" + quote(t["wa"])
    blocs = "".join("<div><h2>%s</h2><p>%s</p></div>" % b for b in t["blocs"])
    main = ('<main class="ksh-page"><!--KSH-2012--><div class="ksh-tete"><p class="fil"><a href="%s/">%s</a> / <a href="%s/kosher-services-french-alps/">%s</a> / %s</p>'
            '%s<h1>%s</h1><p class="ksh-ou">%s</p></div><div class="ksh-corps">%s<a class="ksh-btn" href="%s" rel="noopener">%s</a></div></main>'
            % (pfx(l), t["fil"][0], pfx(l), t["fil"][1], t["fil"][2], LOGO.replace('loading="lazy"', 'fetchpriority="high"').replace('alt=""', 'alt="Beth Habad Grenoble-Alpes"'),
               t["h1"], t["ou"], blocs, wa, t["btn"]))
    reste = re.sub(r"<main\b.*?</main>", lambda m: main, reste, count=1, flags=re.S)
    k = ecrire(os.path.join(ICI, l, SLUG, "index.html"), tete + "</head>" + reste)
    md = "# %s\n\n%s\n\n%s\n\n[%s](%s)\n" % (re.sub(r"<[^>]+>", " ", t["h1"]).replace("  ", " "), t["ou"],
         "\n\n".join("## %s\n\n%s" % b for b in t["blocs"]), t["btn"], wa)
    k += ecrire(os.path.join(ICI, l, SLUG, "index.md"), md)
    return k

CSS = f"""
/* ===KSH-2012=== Moshé 20/12 : bandeau chocolat de cacherout sous la photo des fiches chalet, et page /kashrut/ */
{Q} .cach-bulle,{Q} .lc-cach,{Q} .cach:not(.ksh-garde){{display:none !important}}
{Q} :is(div,p):has(>.cach:only-child){{display:none !important}}
{Q} a.ksh-bande{{display:flex !important;align-items:center;justify-content:center;gap:12px;background:{C} !important;padding:11px 20px !important;text-decoration:none !important;border:0 !important}}
{Q} a.ksh-bande img{{width:40px !important;height:auto !important;flex:none;filter:brightness(0) invert(1);margin:0 !important;aspect-ratio:auto !important;position:static !important}}
{Q} a.ksh-bande b{{display:block;font:500 11px/1.35 Jost,sans-serif !important;letter-spacing:.16em;text-transform:uppercase;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important}}
{Q} a.ksh-bande i{{display:block;font:400 12.5px/1.35 Jost,sans-serif !important;font-style:normal !important;color:rgba(255,255,255,.85) !important;-webkit-text-fill-color:rgba(255,255,255,.85) !important;margin-top:2px}}
{Q} a.ksh-bande::after{{content:"";flex:none;width:7px;height:7px;border-top:1px solid #FFFFFF;border-right:1px solid #FFFFFF;transform:rotate(45deg);margin-inline-start:6px}}
html[dir=rtl] body.lv a.ksh-bande::after{{transform:rotate(-135deg)}}
{Q} a.ksh-bande:is(:hover,:focus-visible) b{{text-decoration:underline;text-underline-offset:4px}}
{Q}:lang(he) a.ksh-bande b{{letter-spacing:0;font-size:13px !important}}
@media (max-width:899px){{{Q} a.ksh-bande{{justify-content:flex-start;padding:11px 16px !important;gap:10px}}{Q} a.ksh-bande span{{flex:1;min-width:0}}{Q} a.ksh-bande b{{font-size:10.5px !important;letter-spacing:.09em}}{Q} a.ksh-bande i{{font-size:12px !important}}}}
@media (min-width:900px){{
{Q} main.lc .lc-haut>.lc-galerie{{grid-column:1;grid-row:1}}
{Q} main.lc .lc-haut>a.ksh-bande{{grid-column:1;grid-row:2}}
{Q} main.lc .lc-haut>.lc-produit{{grid-column:2;grid-row:1 / span 2}}
}}
{Q}.ksh header.mt-tete{{position:relative !important}}
{Q}.ksh header.mt-tete::before{{content:none !important;display:none !important}}
{Q} main.ksh-page{{background:#FFFFFF;padding:0 0 88px}}
{Q} main.ksh-page .ksh-tete{{max-width:760px;margin:0 auto;padding:28px 24px 0;text-align:center}}
{Q} main.ksh-page .fil{{text-align:start;margin:0 0 44px}}
{Q} main.ksh-page .ksh-tete img{{display:block;width:170px;height:auto;margin:0 auto 28px}}
{Q} main.ksh-page h1{{font:400 30px/1.2 Jost,sans-serif !important;letter-spacing:.06em;text-transform:uppercase;color:{C} !important;-webkit-text-fill-color:{C} !important;margin:0 !important}}
{Q} main.ksh-page h1 i{{display:block;font:400 13px/1.5 Jost,sans-serif !important;font-style:normal !important;letter-spacing:.14em;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important;margin-top:12px}}
{Q} main.ksh-page .ksh-ou{{font:400 16px/1.6 Jost,sans-serif !important;color:{C} !important;margin:28px auto 0 !important;padding:22px 0;border-top:1px solid rgba(168,143,94,.55);border-bottom:1px solid rgba(168,143,94,.55);max-width:520px}}
{Q} main.ksh-page .ksh-corps{{max-width:640px;margin:0 auto;padding:20px 24px 0}}
{Q} main.ksh-page .ksh-corps>div{{padding:30px 0;border-bottom:1px solid rgba(168,143,94,.35)}}
{Q} main.ksh-page .ksh-corps h2{{font:500 13px/1.4 Jost,sans-serif !important;letter-spacing:.16em;text-transform:uppercase;color:{C} !important;-webkit-text-fill-color:{C} !important;margin:0 0 10px !important;text-align:start}}
{Q} main.ksh-page .ksh-corps p{{font:400 16px/1.65 Jost,sans-serif !important;color:#4A3B30 !important;margin:0 !important;max-width:none}}
{Q} main.ksh-page a.ksh-btn{{display:block;margin:40px auto 0;max-width:340px;text-align:center;background:{C} !important;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;font:500 13px/1 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase;text-decoration:none !important;padding:19px 24px;border-radius:4px;border:1px solid {C}}}
{Q} main.ksh-page a.ksh-btn:is(:hover,:focus-visible){{background:#FFFFFF !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
{Q}:lang(he) main.ksh-page :is(h1,h2,h1 i,a.ksh-btn){{letter-spacing:0 !important}}
@media (min-width:900px){{{Q} main.ksh-page h1{{font-size:40px !important}}{Q} main.ksh-page .ksh-tete{{padding-top:40px}}}}
/* ===/KSH-2012=== */
"""

def main():
    k = 0
    for l in T:
        for f in glob.glob(os.path.join(ICI, l, "*", "index.html")) + [os.path.join(ICI, l, "index.html")]:
            a = lire(f)
            if "cach-bulle" not in a: continue
            b = re.sub(r"<!--KSH-2012-->.*?<!--/KSH-2012-->", "", a, flags=re.S)
            if '<main class="lc"' in b:
                b, n = re.subn(r'(\s*<div class="lc-produit">)', lambda m: bande(l) + m.group(1), b, count=1)
            else:
                # autres pages : le bandeau se pose juste sous la bannière qui portait le sceau rond
                i = b.find("cach-bulle"); j = b.find("</section>", i); n = 0
                if i > 0 and j > 0 and "<section" not in b[i:j]:
                    b = b[:j + 10] + bande(l) + b[j + 10:]; n = 1
                else: print("NON POSE", f)
            if n and a != b: k += ecrire(f, b)
        k += page(l)
    f = os.path.join(ICI, "lv.css"); a = lire(f)
    b = re.sub(r"\n/\* ===KSH-2012===.*?===/KSH-2012=== \*/\n", "", a, flags=re.S) + CSS
    c = ecrire(f, b)
    print("pages modifiees", k, "| css", c)

main()
