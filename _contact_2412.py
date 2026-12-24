# -*- coding: utf-8 -*-
"""24/12/2026 (Moshé : « la page est trop chargée. Remplace-la par un petit pop-up statique avec un bouton
« Contactez-nous » […] le logo WhatsApp bien visible ») : /plan-your-trip/ = une carte et un seul bouton WhatsApp, 4 langues.
Remplace le formulaire. Idempotent, à relancer APRÈS _build_demande.py et _chef_whatsapp_2412.py.
L'adresse ne change pas ; lieu, catalogue, dates et personnes des liens entrants passent dans le message WhatsApp.
    python _contact_2412.py"""
import json, re
from pathlib import Path

ICI = Path(__file__).resolve().parent
# phrase, bouton, message, {mots du message}
TXT = {
 "": ("Tell us your dates and your resort, we take care of the rest.", "Contact us",
      "Hello Mishpacha Tours, we are planning a kosher trip.",
      dict(lieu="Resort", cat="Catalogue", d="Private Jewish tour of Lyon", c="Van transfer", e="Pesach in the Alps", dates="Dates", ad="Adults", en="Children")),
 "fr": ("Dites-nous vos dates et votre station, on s'occupe du reste.", "Contactez-nous",
      "Bonjour Mishpacha Tours, nous préparons un voyage casher.",
      dict(lieu="Station", cat="Catalogue", d="Visite juive privée de Lyon", c="Transfert en van", e="Pessah dans les Alpes", dates="Dates", ad="Adultes", en="Enfants")),
 "es": ("Díganos sus fechas y su estación, nosotros nos ocupamos del resto.", "Contáctenos",
      "Hola Mishpacha Tours, estamos planificando un viaje kosher.",
      dict(lieu="Estación", cat="Catálogo", d="Visita judía privada de Lyon", c="Traslado en furgoneta", e="Pésaj en los Alpes", dates="Fechas", ad="Adultos", en="Niños")),
 "he": ("כתבו לנו תאריכים ואתר סקי, ואנחנו נדאג לכל השאר.", "דברו איתנו",
      "שלום Mishpacha Tours, אנחנו מתכננים חופשה כשרה.",
      dict(lieu="אתר", cat="קטלוג", d="סיור יהודי פרטי בליון", c="הסעה בוואן", e="פסח באלפים", dates="תאריכים", ad="מבוגרים", en="ילדים")),
}
JS = """<script>/*CONTACT-2412*/(function(){var a=document.getElementById('cx-wa');if(!a)return;var T=%s,q;try{q=new URLSearchParams(location.search)}catch(e){return}
var g=function(k){return (q.get(k)||'').replace(/[\\r\\n]+/g,' ').trim().slice(0,60)},L=[T.m],i=g('i'),l=g('lieu'),c=g('catalogue')||g('chalet'),d=[g('arrivee'),g('depart')].filter(Boolean).join(' > ');
if('dce'.indexOf(i)>-1&&i.length===1)L.push(T[i]);
if(l)L.push(T.lieu+': '+l);
if(c)L.push(T.cat+': '+c.replace(/-/g,' ').replace(/(^| )[a-z]/g,function(x){return x.toUpperCase()}));
L.push(T.dates+': '+d);L.push(T.ad+': '+g('adultes'));L.push(T.en+': '+g('enfants'));
a.href='https://wa.me/33980492626?text='+encodeURIComponent(L.join('\\n'))})();</script>"""
P = "html body.valora.lv" + "".join(f":not(#lv{i})" for i in range(1, 8))
CSS = f"""
/* CONTACT-2412 : /plan-your-trip/ = une carte, un bouton WhatsApp (Moshe 24/12) */
{P} main.cx{{position:relative;display:flex;align-items:center;justify-content:center;min-height:calc(100svh - 64px);margin:0;padding:32px 24px 104px;box-sizing:border-box;background:#111111;overflow:hidden}}
{P} main.cx .cx-fond{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;margin:0;border-radius:0}}
{P} main.cx::before{{content:"";position:absolute;inset:0;z-index:1;background:rgba(0,0,0,.38)}}
{P} main.cx .cx-carte{{position:relative;z-index:2;width:100%;max-width:400px;box-sizing:border-box;padding:36px 28px 28px;background:#FFFFFF;border-radius:4px;text-align:center}}
{P} main.cx h1{{margin:0 0 12px;font-size:26px;line-height:1.2;letter-spacing:.04em;text-transform:uppercase;font-weight:400;color:#111111!important;-webkit-text-fill-color:#111111!important;text-align:center;text-wrap:balance}}
{P} main.cx p{{margin:0 0 24px;font-size:16px;line-height:1.5;color:#111111!important;-webkit-text-fill-color:#111111!important;text-align:center;text-wrap:balance}}
{P} main.cx .cx-btn,{P} main.cx .cx-btn:hover,{P} main.cx .cx-btn:focus,{P} main.cx .cx-btn:active,{P} main.cx .cx-btn:visited{{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;min-height:60px;padding:0 16px;box-sizing:border-box;border:0;border-radius:4px;background:#111111!important;color:#FFFFFF!important;-webkit-text-fill-color:#FFFFFF!important;font-size:18px;letter-spacing:.03em;text-decoration:none;text-transform:none;opacity:1}}
{P} main.cx .cx-btn svg{{flex:none;width:32px;height:32px;fill:#FFFFFF!important;color:#FFFFFF!important}}
{P} main.cx .cx-btn:focus-visible{{outline:2px solid #111111;outline-offset:3px}}
{P}:has(main.cx) .wa-flottant,{P}:has(main.cx) .pyt-flottant,{P}:not(#lv8):not(#lv9):not(#lv10):not(#lv11):not(#lv12):not(#lv13):not(#lv14):has(main.cx) .barre-basse{{display:none!important}}
/* /CONTACT-2412 */
"""

META = {
 "": "Plan your kosher trip to the Alps or Lyon with Mishpacha Tours: chalet, chef and meals, Shabbat, transfers, visits of Lyon. Write to us on WhatsApp.",
 "fr": "Préparez votre séjour casher dans les Alpes ou à Lyon avec Mishpacha Tours : chalet, chef et repas, Shabbat, transferts, visites de Lyon. Écrivez-nous sur WhatsApp.",
 "es": "Planifique su viaje kosher a los Alpes o a Lyon con Mishpacha Tours: chalé, chef y comidas, Shabat, traslados, visitas de Lyon. Escríbanos por WhatsApp.",
 "he": "תכננו חופשה כשרה באלפים או בליון עם Mishpacha Tours: צ'אלה, שף וארוחות, שבת, הסעות וסיורים בליון. כתבו לנו בוואטסאפ.",
}

def lire(p): return p.open(encoding="utf-8", newline="").read()
def ecrire(p, t):
    with p.open("w", encoding="utf-8", newline="") as f: f.write(t)

from urllib.parse import quote
for lang, (phrase, bouton, msg, mots) in TXT.items():
    p = ICI / lang / "plan-your-trip" / "index.html"; t = lire(p); nl = "\r\n" if "\r\n" in t else "\n"
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1)
    base = "\n".join([msg, mots["dates"] + ":", mots["ad"] + ":", mots["en"] + ":"])
    main = nl.join(['<main class="cx">',
      '<img class="cx-fond" src="/img/h/reve-table-960.webp" srcset="/img/h/reve-table-640.webp 640w, /img/h/reve-table-960.webp 960w, /img/h/reve-table-1600.webp 1600w" sizes="100vw" alt="" fetchpriority="high">',
      f'<div class="cx-carte"><h1>{h1}</h1><p>{phrase}</p>',
      f'<a class="cx-btn" id="cx-wa" href="https://wa.me/33980492626?text={quote(base)}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#wa"/></svg><span>{bouton}</span></a></div>', '</main>'])
    i, j = t.index("<main"), t.index("</main>") + 7
    fin = t[j:]
    # scripts de l'ancien formulaire (inutiles sans lui) et ancienne version de celui-ci
    fin = re.sub(r"<script>(?:(?!</script>).)*?(?:getElementById\('formDemande'\)|RET-0411:catalogue|CONTACT-2412)(?:(?!</script>).)*</script>\r?\n?", "", fin, flags=re.S)
    fin = fin.replace("</body>", JS % json.dumps(dict(mots, m=msg), ensure_ascii=False) + nl + "</body>", 1)
    t = t[:i] + main + fin
    t = re.sub(r'(<meta (?:name|property)="(?:og:|twitter:)?description" content=")[^"]*', lambda m: m.group(1) + META[lang], t)
    t = re.sub(r'("description": ?")(?:One form|Un seul formulaire|Un solo formulario|טופס אחד)[^"]*', lambda m: m.group(1) + META[lang], t)
    assert "formDemande" not in t and t.count("CONTACT-2412") == 1, p
    ecrire(p, t); print("ok", p.relative_to(ICI), len(t))

s = ICI / "lv.css"; t = lire(s)
for b in ("DIRECT-2412", "CONTACT-2412"): t = re.sub(rf"\r?\n/\* {b}.*?/\* /{b} \*/\r?\n", "", t, flags=re.S)
ecrire(s, t + (CSS.replace("\n", "\r\n") if "\r\n" in t else CSS)); print("ok lv.css")

# Depuis le 20/12 (_numeros_2012.py), le numéro du Beth Habad remplacé par le 09 80 dans mesure.js : tout clic WhatsApp était classé
# « beth_habad_click », donc plus aucun whatsapp_click ni conversion. Un seul numéro sur le site : ce tri n'a plus lieu d'être.
m = ICI / "js" / "mesure.js"; t = lire(m)
t = re.sub(r"    if \(/33980492626/\.test\(href \|\| ''\)\) \{.*?\n    \}\r?\n", "", t, flags=re.S)
assert "beth_habad_click" not in t and "whatsapp_click" in t; ecrire(m, t); print("ok js/mesure.js")
