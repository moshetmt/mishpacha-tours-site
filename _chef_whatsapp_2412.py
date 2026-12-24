# -*- coding: utf-8 -*-
"""24/12/2026 (Moshé) : 1) le prix du chef sort du calculateur de /plan-your-trip/ (« sur demande ») ;
2) WhatsApp en choix direct en tête du formulaire. 4 langues. Idempotent, à relancer après _build_demande.py.
    python _chef_whatsapp_2412.py"""
import re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
TXT = {
 "": ("Answer a few questions here, or write to us directly.", "Write on WhatsApp", ", plus the private chef and any services on request"),
 "fr": ("Répondez à quelques questions ici, ou écrivez-nous directement.", "Écrire sur WhatsApp", ", plus le chef privé et les services sur demande"),
 "es": ("Responda aquí unas preguntas o escríbanos directamente.", "Escribir por WhatsApp", ", más el chef privado y los servicios a consultar"),
 "he": ("אפשר לענות כאן על כמה שאלות, או לכתוב לנו ישירות.", "כתבו לנו בוואטסאפ", ", ועוד שף פרטי ושירותים לפי בקשה"),
}
JS = [  # (avant, après) : mêmes chaînes dans les pages et dans _build_demande.py
 ('"chef": 1568, ', ''),
 ("if(G.c_chef_vente>0)C.prix.chef=G.c_chef_vente;", ""),
 ("chef:['chef'],", ""),
 ("Chef c_chef_vente ; repas", "Chef : jamais chiffre (Moshe 24/12) ; repas"),
 ("chef : 1 568 x nuits ;", "chef : sur demande, jamais compte (Moshe 24/12) ;"),
 ("if(s.chef)e+=P.chef*nn;else{if(s.livre)e+=P.soir*p*nn+P.livraison*Math.ceil(nn/2);if(s.shabbat)e+=P.shabbat*p*nshab(nn)}",
  "if(!s.chef){if(s.livre)e+=P.soir*p*nn+P.livraison*Math.ceil(nn/2);if(s.shabbat)e+=P.shabbat*p*nshab(nn)}"),
 ("if(!R.hi)return '';return b<R.lo*.9?'below':b<=R.hi*1.1?'around':'above'}",
  "if(!R.hi)return '';if(b<R.lo*.9)return 'below';if(R.es.s.chef)return '';return b<=R.hi*1.1?'around':'above'}"),
 ("createTextNode(es.dem?C.t.dem:'')", "createTextNode(es.s.chef?(C.t.demchef||C.t.dem):es.dem?C.t.dem:'')"),
]
P = "html body.valora.lv" + "".join(f":not(#lv{i})" for i in range(1, 8))
CSS = f"""
/* DIRECT-2412 : WhatsApp en choix direct en tete du formulaire (Moshe 24/12) */
{P} .pf-direct{{display:flex;align-items:center;justify-content:space-between;gap:12px 24px;margin:0 0 28px;padding:0 0 20px;border-bottom:1px solid #E6E6E6}}
{P} .pf-direct p{{margin:0;font-size:15px;line-height:1.45;color:#111111!important;text-align:start}}
{P} .pf-direct a{{flex:none;display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;padding:0 18px;box-sizing:border-box;border:1px solid #111111;border-radius:4px;background:#FFFFFF;color:#111111!important;font-size:13px;letter-spacing:.06em;text-decoration:none;white-space:nowrap;transition:background .2s,color .2s}}
{P} .pf-direct svg{{width:18px;height:18px;fill:currentColor;flex:none}}
{P} .pf-direct a:hover,{P} .pf-direct a:focus-visible,{P} .pf-direct a:active{{background:#111111;color:#FFFFFF!important}}
{P} .pf-form.avance .pf-direct{{display:none}}
@media (max-width:699px){{
  {P} .pf-direct{{gap:12px;margin:0 0 16px;padding:0 0 14px}}
  {P} .pf-direct p{{font-size:14px}}
  {P} .pf-direct a{{padding:0 12px;font-size:12px;letter-spacing:.03em}}
}}
@media (max-width:359px){{{P} .pf-direct{{flex-direction:column;align-items:stretch}}}}
@media (prefers-reduced-motion:reduce){{{P} .pf-direct a{{transition:none}}}}
/* /DIRECT-2412 */
"""

def lire(p): return p.open(encoding="utf-8", newline="").read()
def ecrire(p, t):
    with p.open("w", encoding="utf-8", newline="") as f: f.write(t)

def js(t, nom):
    for a, b in JS:
        n = t.count(a)
        if n: t = t.replace(a, b)
        elif b and b not in t: sys.exit(f"{nom} : introuvable : {a[:60]}")
    return t

for lang, (phrase, bouton, demchef) in TXT.items():
    if "formDemande" not in lire(ICI / lang / "plan-your-trip" / "index.html"): continue  # déjà déplacé par _contact_2412.py
    p = ICI / lang / "plan-your-trip" / "index.html"; t = js(lire(p), str(p)); nl = "\r\n" if "\r\n" in t else "\n"
    if '"demchef"' not in t: t = t.replace('"dem": "', f'"demchef": "{demchef}", "dem": "', 1)
    lien = re.search(r'<noscript><p class="pf-note">.*?href="(https://wa\.me/33980492626[^"]*)"', t, re.S).group(1)
    bloc = (f'<div class="pf-direct"><p>{phrase}</p><a href="{lien}" target="_blank" rel="noopener">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true"><use href="#wa"/></svg><span>{bouton}</span></a></div>')
    t = re.sub(r'  <div class="pf-direct">.*?</div>\r?\n', '', t, flags=re.S)
    t = t.replace('  <div class="pf-prog" id="dm-prog">', "  " + bloc + nl + '  <div class="pf-prog" id="dm-prog">', 1)
    assert '"demchef"' in t and 'pf-direct' in t and not re.search(r"1568|1 568|P\.chef|prix\.chef", t), p
    ecrire(p, t); print("ok", p.relative_to(ICI))

b = ICI / "_build_demande.py"; ecrire(b, js(lire(b), "_build_demande.py")); print("ok _build_demande.py")
s = ICI / "lv.css"; t = lire(s); t = re.sub(r"\r?\n/\* DIRECT-2412.*?/\* /DIRECT-2412 \*/\r?\n", "", t, flags=re.S)
ecrire(s, t + (CSS.replace("\n", "\r\n") if "\r\n" in t else CSS)); print("ok lv.css")
