# -*- coding: utf-8 -*-
"""24/12/2026 (Moshé) : /plan-your-trip/ = une petite carte et deux boutons, 4 langues.
1) « Expliquez-nous en vocal sur WhatsApp » (message prérempli avec ce que porte le lien) ;
2) « Répondre à quelques questions » : ouvre le questionnaire, déplacé sur /plan-your-trip/questions/ (noindex), chargé au clic seulement.
Les liens personnels (lead, wa, prenom, #wa=, #prenom=) vont tout droit au questionnaire, paramètres gardés.
Idempotent, à relancer APRÈS _build_demande.py et _chef_whatsapp_2412.py : prend le formulaire dans plan-your-trip s'il y est, sinon dans questions.
    python _contact_2412.py"""
import json, re
from pathlib import Path

ICI = Path(__file__).resolve().parent
# phrase, bouton vocal, bouton questions, message, {mots du message}
TXT = {
 "": ("Either way, you receive a priced proposal on WhatsApp.", "Tell us in a voice note on WhatsApp", "Answer a few questions",
      "Hello Mishpacha Tours, here is a voice note about our trip.",
      dict(lieu="Resort", cat="Catalogue", d="Private Jewish tour of Lyon", c="Van transfer", e="Pesach in the Alps", dates="Dates", ad="Adults", en="Children")),
 "fr": ("Dans les deux cas, vous recevez une proposition chiffrée sur WhatsApp.", "Expliquez-nous en vocal sur WhatsApp", "Répondre à quelques questions",
      "Bonjour Mishpacha Tours, je vous explique notre voyage dans un vocal.",
      dict(lieu="Station", cat="Catalogue", d="Visite juive privée de Lyon", c="Transfert en van", e="Pessah dans les Alpes", dates="Dates", ad="Adultes", en="Enfants")),
 "es": ("En ambos casos, recibe una propuesta con precios por WhatsApp.", "Cuéntenos por nota de voz en WhatsApp", "Responder unas preguntas",
      "Hola Mishpacha Tours, les explico nuestro viaje en una nota de voz.",
      dict(lieu="Estación", cat="Catálogo", d="Visita judía privada de Lyon", c="Traslado en furgoneta", e="Pésaj en los Alpes", dates="Fechas", ad="Adultos", en="Niños")),
 "he": ("בשני המקרים תקבלו הצעה עם מחירים בוואטסאפ.", "ספרו לנו בהודעה קולית בוואטסאפ", "לענות על כמה שאלות",
      "שלום Mishpacha Tours, אספר לכם על החופשה שלנו בהודעה קולית.",
      dict(lieu="אתר", cat="קטלוג", d="סיור יהודי פרטי בליון", c="הסעה בוואן", e="פסח באלפים", dates="תאריכים", ad="מבוגרים", en="ילדים")),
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
@media (prefers-reduced-motion:reduce){{{P} main.cx .cx-btn,{P} main.cx .cx-btn:active{{transition:none;transform:none}}}}
{P}:has(main.cx) .wa-flottant,{P}:has(main.cx) .pyt-flottant,{P}:not(#lv8):not(#lv9):not(#lv10):not(#lv11):not(#lv12):not(#lv13):not(#lv14):has(main.cx) .barre-basse{{display:none!important}}
/* /CONTACT-2412 */
"""

META = {
 "": "Plan your kosher trip to the Alps or Lyon with Mishpacha Tours: chalet, chef and meals, Shabbat, transfers, visits of Lyon. Send a voice note on WhatsApp or answer a few questions.",
 "fr": "Préparez votre séjour casher dans les Alpes ou à Lyon avec Mishpacha Tours : chalet, chef et repas, Shabbat, transferts, visites de Lyon. Un vocal sur WhatsApp ou quelques questions.",
 "es": "Planifique su viaje kosher a los Alpes o a Lyon con Mishpacha Tours: chalé, chef y comidas, Shabat, traslados, visitas de Lyon. Una nota de voz por WhatsApp o unas preguntas.",
 "he": "תכננו חופשה כשרה באלפים או בליון עם Mishpacha Tours: צ'אלה, שף וארוחות, שבת, הסעות וסיורים בליון. הודעה קולית בוואטסאפ או כמה שאלות.",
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
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)
    main = nl.join(['<main class="cx">',
      '<img class="cx-fond" src="/img/h/reve-table-960.webp" srcset="/img/h/reve-table-640.webp 640w, /img/h/reve-table-960.webp 960w, /img/h/reve-table-1600.webp 1600w" sizes="100vw" alt="" fetchpriority="high">',
      f'<div class="cx-carte"><h1>{h1}</h1><p>{phrase}</p>',
      f'<a class="cx-btn" id="cx-wa" href="https://wa.me/33980492626?text={quote(msg)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#wa"/></svg><span>{vocal}</span></a>',
      f'<a class="cx-btn cx-q" id="cx-q" href="{qurl}">{questions}</a></div>', '</main>'])
    i, j = t.index("<main"), t.index("</main>") + 7
    fin = t[j:]
    # scripts du formulaire (partis avec lui) et ancienne version de celui-ci
    fin = re.sub(r"<script>(?:(?!</script>).)*?(?:getElementById\('formDemande'\)|RET-0411:catalogue|CONTACT-2412)(?:(?!</script>).)*</script>\r?\n?", "", fin, flags=re.S)
    fin = fin.replace("</body>", JS % json.dumps(dict(mots, m=msg), ensure_ascii=False) + nl + "</body>", 1)
    t = t[:i] + main + fin
    t = re.sub(r"<script>/\*SAUT-2412\*/.*?</script>\r?\n?", "", t, flags=re.S)
    t = t.replace("<title>", SAUT % qurl + nl + "<title>", 1)
    t = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + META[lang], t)
    t = re.sub(r'("@type": "WebPage".*?"description": ")[^"]*', lambda m: m.group(1) + META[lang], t, count=1, flags=re.S)
    assert "formDemande" not in t and t.count("CONTACT-2412") == 1 and t.count("SAUT-2412") == 1, p
    ecrire(p, t); print("ok", p.relative_to(ICI), len(t), "+ questions", len(q))

s = ICI / "lv.css"; t = lire(s)
for b in ("DIRECT-2412", "CONTACT-2412"): t = re.sub(rf"\r?\n/\* {b}.*?/\* /{b} \*/\r?\n", "", t, flags=re.S)
ecrire(s, t + (CSS.replace("\n", "\r\n") if "\r\n" in t else CSS)); print("ok lv.css")

# Depuis le 20/12 (_numeros_2012.py), le numéro du Beth Habad remplacé par le 09 80 dans mesure.js : tout clic WhatsApp était classé
# « beth_habad_click », donc plus aucun whatsapp_click ni conversion. Un seul numéro sur le site : ce tri n'a plus lieu d'être.
m = ICI / "js" / "mesure.js"; t = lire(m)
t = re.sub(r"    if \(/33980492626/\.test\(href \|\| ''\)\) \{.*?\n    \}\r?\n", "", t, flags=re.S)
assert "beth_habad_click" not in t and "whatsapp_click" in t; ecrire(m, t); print("ok js/mesure.js")
