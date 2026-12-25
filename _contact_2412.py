# -*- coding: utf-8 -*-
"""24/12/2026 (Moshé) : /plan-your-trip/ = une petite carte et deux boutons, 4 langues.
1) « Nous écrire sur WhatsApp » (message prérempli avec ce que porte le lien) ;
2) « Décrire mon séjour » : ouvre le questionnaire, déplacé sur /plan-your-trip/questions/ (noindex), chargé au clic seulement.
Les liens personnels (lead, wa, prenom, #wa=, #prenom=) vont tout droit au questionnaire, paramètres gardés.
Idempotent, à relancer APRÈS _build_demande.py et _chef_whatsapp_2412.py : prend le formulaire dans plan-your-trip s'il y est, sinon dans questions.
    python _contact_2412.py"""
import json, re
from pathlib import Path

ICI = Path(__file__).resolve().parent
# 25/12 (Moshé : « la façon de parler n'est pas bonne ») : textes réécrits, plus aucune mention de vocal. Mots des titres choisis au Keyword Planner du 25/12 :
# « kosher vacation » 210 recherches par mois aux États-Unis contre 30 pour « kosher trip » ; « vacances casher » 20 en France contre 0 pour « séjour casher ».
# phrase, bouton WhatsApp, bouton questionnaire, message, {mots du message}
TXT = {
 "": ("Chalet, private chef, meals, Shabbat, tours of Lyon. Tell us your dates and what your family would enjoy: we send you a proposal with prices.", "Message us on WhatsApp", "Tell us about your trip",
      "Hello Mishpacha Tours, I would like to plan a kosher vacation.",
      dict(lieu="Resort", cat="Catalogue", d="Private Jewish tour of Lyon", c="Van transfer", e="Pesach in the Alps", dates="Dates", ad="Adults", en="Children")),
 "fr": ("Chalet, chef privé, repas, Shabbat, visites de Lyon. Donnez-nous vos dates et ce qui ferait plaisir à votre famille : nous vous envoyons une proposition avec les prix.", "Nous écrire sur WhatsApp", "Décrire mon séjour",
      "Bonjour Mishpacha Tours, je souhaite organiser des vacances casher.",
      dict(lieu="Station", cat="Catalogue", d="Visite juive privée de Lyon", c="Transfert en van", e="Pessah dans les Alpes", dates="Dates", ad="Adultes", en="Enfants")),
 "es": ("Chalé, chef privado, comidas, Shabat, visitas de Lyon. Díganos sus fechas y lo que le gustaría a su familia: le enviamos una propuesta con precios.", "Escribirnos por WhatsApp", "Describir mi viaje",
      "Hola Mishpacha Tours, me gustaría organizar unas vacaciones kosher.",
      dict(lieu="Estación", cat="Catálogo", d="Visita judía privada de Lyon", c="Traslado en furgoneta", e="Pésaj en los Alpes", dates="Fechas", ad="Adultos", en="Niños")),
 "he": ("צ'אלה, שף פרטי, ארוחות, שבת וסיורים בליון. כתבו לנו את התאריכים ומה יתאים למשפחה שלכם, ונשלח לכם הצעה עם מחירים.", "כתבו לנו בוואטסאפ", "ספרו לנו על החופשה",
      "שלום Mishpacha Tours, אשמח לתכנן חופשה כשרה.",
      dict(lieu="אתר", cat="קטלוג", d="סיור יהודי פרטי בליון", c="הסעה בוואן", e="פסח באלפים", dates="תאריכים", ad="מבוגרים", en="ילדים")),
}
# title (sans la marque), H1, titre du bloc du bas, 4 liens (page, nom, une phrase)
SEO = {
 "": ("Kosher vacations in the Alps and Lyon, tailor-made", "Your kosher vacation, tailor-made", "What we can arrange for you", [
      ("kosher-chalets", "Kosher chalets", "Our chalets in the French Alps, for a family or several."),
      ("kosher-services-french-alps", "Private chef and meals", "A chef in your chalet, or kosher meals delivered."),
      ("alps", "Resorts of the Alps", "Compare the resorts and choose the one that suits you."),
      ("jewish-lyon-tours", "Jewish tours of Lyon", "Private visits, with entry to the Great Synagogue.")]),
 "fr": ("Vacances casher sur mesure dans les Alpes et à Lyon", "Vos vacances casher, sur mesure", "Ce que nous organisons pour vous", [
      ("kosher-chalets", "Chalets casher", "Nos chalets dans les Alpes françaises, pour une famille ou plusieurs."),
      ("kosher-services-french-alps", "Chef privé et repas", "Un chef dans votre chalet, ou des repas casher livrés."),
      ("alps", "Stations des Alpes", "Comparez les stations et choisissez celle qui vous convient."),
      ("jewish-lyon-tours", "Visites juives de Lyon", "Des visites privées, avec l'entrée dans la Grande Synagogue.")]),
 "es": ("Vacaciones kosher a medida en los Alpes y en Lyon", "Sus vacaciones kosher, a medida", "Lo que organizamos para usted", [
      ("kosher-chalets", "Chalés kosher", "Nuestros chalés en los Alpes franceses, para una familia o varias."),
      ("kosher-services-french-alps", "Chef privado y comidas", "Un chef en su chalé, o comidas kosher a domicilio."),
      ("alps", "Estaciones de los Alpes", "Compare las estaciones y elija la que le conviene."),
      ("jewish-lyon-tours", "Visitas judías de Lyon", "Visitas privadas, con entrada a la Gran Sinagoga.")]),
 "he": ("חופשה כשרה באלפים ובליון בהתאמה אישית", "חופשה כשרה בהתאמה אישית", "מה נארגן עבורכם", [
      ("kosher-chalets", "צ'אלות כשרות", "הצ'אלות שלנו באלפים הצרפתיים, למשפחה אחת או לכמה משפחות."),
      ("kosher-services-french-alps", "שף פרטי וארוחות", "שף בצ'אלה שלכם, או ארוחות כשרות במשלוח."),
      ("alps", "אתרי הסקי באלפים", "השוו בין האתרים ובחרו את המתאים לכם."),
      ("jewish-lyon-tours", "סיורים יהודיים בליון", "סיורים פרטיים, כולל כניסה לבית הכנסת הגדול.")]),
}
# lien personnel : tout droit au questionnaire, avant l'affichage de la carte
SAUT = """<script>/*SAUT-2412*/(function(){if(/[?&](?:lead|wa|prenom)=/.test(location.search)||/(?:^#|&)(?:wa|prenom)=/.test(location.hash))location.replace('%s'+location.search+location.hash)})();</script>"""
JS = """<script>/*CONTACT-2412*/(function(){var a=document.getElementById('cx-wa'),b=document.getElementById('cx-q');if(!a||!b)return;b.href=b.getAttribute('href')+location.search+location.hash;var T=%s,q;try{q=new URLSearchParams(location.search)}catch(e){return}
var g=function(k){return (q.get(k)||'').replace(/[\\r\\n]+/g,' ').trim().slice(0,60)},L=[T.m],i=g('i'),l=g('lieu'),c=g('catalogue')||g('chalet'),d=[g('arrivee'),g('depart')].filter(Boolean).join(' > ');
if('dce'.indexOf(i)>-1&&i.length===1)L.push(T[i]);
if(l)L.push(T.lieu+': '+l);
if(c)L.push(T.cat+': '+c.replace(/-/g,' ').replace(/(^| )[a-z]/g,function(x){return x.toUpperCase()}));
if(d)L.push(T.dates+': '+d);if(g('adultes'))L.push(T.ad+': '+g('adultes'));if(g('enfants'))L.push(T.en+': '+g('enfants'));
a.href='https://wa.me/33980492626?text='+encodeURIComponent(L.join('\\n'))})();</script>"""
P = "html body.valora.lv" + "".join(f":not(#lv{i})" for i in range(1, 8))
CSS = f"""
/* CONTACT-2412 : /plan-your-trip/ = une carte, deux boutons (Moshe 24/12) */
{P} main.cx{{position:relative;display:flex;align-items:center;justify-content:center;min-height:calc(100svh - 64px);margin:0;padding:32px 24px 104px;box-sizing:border-box;background:#111111;overflow:hidden}}
{P} main.cx .cx-fond{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;margin:0;border-radius:0}}
{P} main.cx::before{{content:"";position:absolute;inset:0;z-index:1;background:rgba(0,0,0,.38)}}
{P} main.cx .cx-carte{{position:relative;z-index:2;width:100%;max-width:400px;box-sizing:border-box;padding:36px 28px 28px;background:#FFFFFF;border-radius:4px;text-align:center}}
{P} main.cx h1{{margin:0 0 12px;font-size:26px;line-height:1.2;letter-spacing:.04em;text-transform:uppercase;font-weight:400;color:#111111!important;-webkit-text-fill-color:#111111!important;text-align:center;text-wrap:balance}}
{P} main.cx p{{margin:0 0 24px;font-size:16px;line-height:1.5;color:#111111!important;-webkit-text-fill-color:#111111!important;text-align:center;text-wrap:balance}}
{P} main.cx .cx-btn,{P} main.cx .cx-btn:hover,{P} main.cx .cx-btn:focus,{P} main.cx .cx-btn:active,{P} main.cx .cx-btn:visited{{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;min-height:60px;padding:10px 16px;box-sizing:border-box;border:1px solid #111111;border-radius:4px;background:#111111!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;font-size:17px;line-height:1.25;letter-spacing:.02em;text-align:start;text-wrap:balance;text-decoration:none;text-transform:none;opacity:1;transition:transform .15s}}
{P} main.cx .cx-btn svg{{flex:none;width:32px;height:32px;fill:#FFFFFF!important;color:#FFFFFF!important}}
{P} main.cx .cx-btn.cx-q,{P} main.cx .cx-btn.cx-q:hover,{P} main.cx .cx-btn.cx-q:focus,{P} main.cx .cx-btn.cx-q:active,{P} main.cx .cx-btn.cx-q:visited{{margin-top:12px;background:#FFFFFF!important;color:#111111!important;-webkit-text-fill-color:#111111!important;text-align:center}}
{P} main.cx .cx-btn:active{{transform:scale(.98)}}
{P} main.cx .cx-btn:focus-visible{{outline:2px solid #111111;outline-offset:3px}}
{P} .cx-plus{{background:#FFFFFF;padding:56px 24px;margin:0}}
{P} .cx-plus h2{{max-width:960px;margin:0 auto 24px;font-size:22px;line-height:1.25;letter-spacing:.04em;text-transform:uppercase;font-weight:400;color:#111111;text-align:start}}
{P} .cx-plus ul{{list-style:none;max-width:960px;margin:0 auto;padding:0;display:grid;grid-template-columns:1fr;column-gap:48px}}
{P} .cx-plus li{{margin:0;padding:0;border-top:1px solid #D9D9D9}}
{P} .cx-plus li::before{{content:none}}
{P} .cx-plus a{{display:block;padding:18px 0;color:#111111;text-decoration:none}}
{P} .cx-plus strong{{display:block;font-size:18px;line-height:1.3;font-weight:500;color:#111111}}
{P} .cx-plus span{{display:block;margin-top:4px;font-size:16px;line-height:1.5;color:#444444}}
{P} .cx-plus a:hover strong{{text-decoration:underline;text-underline-offset:4px}}
@media (min-width:800px){{{P} .cx-plus ul{{grid-template-columns:1fr 1fr}}}}
@media (prefers-reduced-motion:reduce){{{P} main.cx .cx-btn,{P} main.cx .cx-btn:active{{transition:none;transform:none}}}}
{P}:has(main.cx) .wa-flottant,{P}:has(main.cx) .pyt-flottant,{P}:not(#lv8):not(#lv9):not(#lv10):not(#lv11):not(#lv12):not(#lv13):not(#lv14):has(main.cx) .barre-basse{{display:none!important}}
/* /CONTACT-2412 */
"""

META = {
 "": "Kosher vacations in the Alps and Lyon, planned around your family: chalet, private chef or delivered meals, Shabbat, transfers and private tours. Ask for your proposal with prices.",
 "fr": "Des vacances casher organisées autour de votre famille, dans les Alpes et à Lyon : chalet, chef privé ou repas livrés, Shabbat, transferts, visites. Demandez votre proposition avec les prix.",
 "es": "Vacaciones kosher pensadas para su familia, en los Alpes y en Lyon: chalé, chef privado o comidas a domicilio, Shabat, traslados y visitas. Pida su propuesta con precios.",
 "he": "חופשה כשרה שמתוכננת סביב המשפחה שלכם, באלפים ובליון: צ'אלה, שף פרטי או ארוחות במשלוח, שבת, הסעות וסיורים. בקשו הצעה עם מחירים.",
}

def lire(p): return p.open(encoding="utf-8", newline="").read()
def ecrire(p, t):
    with p.open("w", encoding="utf-8", newline="") as f: f.write(t)

from urllib.parse import quote
for lang, (phrase, vocal, questions, msg, mots) in TXT.items():
    pre = f"/{lang}" if lang else ""; qurl = f"{pre}/plan-your-trip/questions/"
    p = ICI / lang / "plan-your-trip" / "index.html"; pq = p.parent / "questions" / "index.html"; t = lire(p); nl = "\r\n" if "\r\n" in t else "\n"
    # 1. le questionnaire, sur sa page
    q = t if "formDemande" in t else lire(pq)
    q = re.sub(r'  <div class="pf-direct">.*?</div>\r?\n', "", q, flags=re.S)
    q = re.sub(r'<link rel="alternate" hreflang="[^>]*>\r?\n?', "", q)
    q = re.sub(r'<script type="application/ld\+json">.*?</script>\r?\n?', "", q, flags=re.S)
    q = re.sub(r"<title>.*?</title>", f"<title>{questions} | Mishpacha Tours</title>", q, flags=re.S)
    q = re.sub(r'((?:href|src)=")\.\./', r"\1/", q)
    q = re.sub(r'(<a href="(?:/(?:fr|es|he))?/plan-your-trip/)(" hreflang=)', r"\1questions/\2", q)
    if 'name="robots"' not in q: q = q.replace("<title>", '<meta name="robots" content="noindex, follow">' + nl + "<title>", 1)
    assert "formDemande" in q and "demchef" in q and q.count("/plan-your-trip/questions/") == 4 and f'canonical" href="https://mishpachatours.com{pre}/plan-your-trip/"' in q, pq
    pq.parent.mkdir(exist_ok=True); ecrire(pq, q)
    # 2. la carte
    titre, h1, h2, liens = SEO[lang]
    main = nl.join(['<main class="cx">',
      '<img class="cx-fond" src="/img/h/reve-table-960.webp" srcset="/img/h/reve-table-640.webp 640w, /img/h/reve-table-960.webp 960w, /img/h/reve-table-1600.webp 1600w" sizes="100vw" alt="" fetchpriority="high">',
      f'<div class="cx-carte"><h1>{h1}</h1><p>{phrase}</p>',
      f'<a class="cx-btn" id="cx-wa" href="https://wa.me/33980492626?text={quote(msg)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#wa"/></svg><span>{vocal}</span></a>',
      f'<a class="cx-btn cx-q" id="cx-q" href="{qurl}">{questions}</a></div>', '</main>',
      f'<section class="cx-plus" aria-labelledby="cx-h2"><h2 id="cx-h2">{h2}</h2><ul>',
      *(f'<li><a href="{pre}/{u}/"><strong>{n}</strong><span>{x}</span></a></li>' for u, n, x in liens), '</ul></section>'])
    i, j = t.index("<main"), t.index("</main>") + 7
    j = j if '<section class="cx-plus"' not in t else t.index("</section>", t.index('<section class="cx-plus"')) + 10
    fin = t[j:]
    # scripts du formulaire (partis avec lui) et ancienne version de celui-ci
    fin = re.sub(r"<script>(?:(?!</script>).)*?(?:getElementById\('formDemande'\)|RET-0411:catalogue|CONTACT-2412)(?:(?!</script>).)*</script>\r?\n?", "", fin, flags=re.S)
    fin = fin.replace("</body>", JS % json.dumps(dict(mots, m=msg), ensure_ascii=False) + nl + "</body>", 1)
    t = t[:i] + main + fin
    t = re.sub(r"<script>/\*SAUT-2412\*/.*?</script>\r?\n?", "", t, flags=re.S)
    t = t.replace("<title>", SAUT % qurl + nl + "<title>", 1)
    t = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + META[lang], t)
    t = re.sub(r'("@type": "WebPage".*?"description": ")[^"]*', lambda m: m.group(1) + META[lang], t, count=1, flags=re.S)
    t = re.sub(r"<title>.*?</title>", f"<title>{titre} | Mishpacha Tours</title>", t, flags=re.S)
    t = re.sub(r'(<meta (?:name|property)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + titre, t)
    t = re.sub(r'("@type": "WebPage".*?"name": ")[^"]*', lambda m: m.group(1) + titre, t, count=1, flags=re.S)
    t = re.sub(r'("dateModified": ")[^"]*', r"\g<1>2026-12-25", t, count=1)
    assert t.count("cx-h2") == 2 and "formDemande" not in t and t.count("CONTACT-2412") == 1 and t.count("SAUT-2412") == 1, p
    ecrire(p, t); print("ok", p.relative_to(ICI), len(t), "+ questions", len(q))

s = ICI / "lv.css"; t = lire(s)
for b in ("DIRECT-2412", "CONTACT-2412"): t = re.sub(rf"\r?\n/\* {b}.*?/\* /{b} \*/\r?\n", "", t, flags=re.S)
ecrire(s, t + (CSS.replace("\n", "\r\n") if "\r\n" in t else CSS)); print("ok lv.css")

# Depuis le 20/12 (_numeros_2012.py), le numéro du Beth Habad remplacé par le 09 80 dans mesure.js : tout clic WhatsApp était classé
# « beth_habad_click », donc plus aucun whatsapp_click ni conversion. Un seul numéro sur le site : ce tri n'a plus lieu d'être.
m = ICI / "js" / "mesure.js"; t = lire(m)
t = re.sub(r"    if \(/33980492626/\.test\(href \|\| ''\)\) \{.*?\n    \}\r?\n", "", t, flags=re.S)
assert "beth_habad_click" not in t and "whatsapp_click" in t; ecrire(m, t); print("ok js/mesure.js")
