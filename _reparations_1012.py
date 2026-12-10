# -*- coding: utf-8 -*-
"""Réparations sûres du 10/12/2026 (préversion, branche mishpacha-reparations-1012).
Idempotent : réécrit le bloc `REP-1012` en fin de lv.css (CSS) et applique les retouches HTML marquées.
La chaîne de génération globale est cassée : ce script ne relance AUCUN _build_*. Usage : python _reparations_1012.py [--css] [--html]
Chaque réparation vit dans CSS[n] (bloc daté) et/ou HTML[n] (fonction)."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = [p for p in ROOT.rglob("index.html") if not any(s.startswith("_") for s in p.relative_to(ROOT).parts) and ".claude" not in p.parts]

CSS = {}
HTML = {}

# 1. « Nous vérifions le chalet » : marge égale des deux côtés sur téléphone (scan : padding 19 / 0)
CSS[1] = """@media (max-width:799.98px){
  html body .l3-cm-nous{padding-inline-end:18px}
}"""

# 3. Fiche visite : prix et bouton WhatsApp dès le premier écran du téléphone, sous le titre de la bannière (pas de cadre, pas de pastille)
CSS[3] = """@media (max-width:799.98px){
  html body.lv:not(#r1):not(#r2):not(#r3):not(#r4):not(#r5):not(#r6):not(#r7):not(#r8):not(#r9):not(#r10):not(#r11):not(#r12):not(#r13):not(#r14):not(#r15) main>section.bn-fiche .hero-texte{padding-bottom:112px !important}
  html body main>section.bn-fiche .rep-prix{margin:14px 0 0;color:#fff;font-family:var(--lv-sans,Jost,sans-serif);font-size:15px;font-weight:300;letter-spacing:.04em;line-height:1.4}
  html body main>section.bn-fiche .rep-prix b{font-size:26px;font-weight:400;letter-spacing:.06em;display:block;margin:0 0 2px}
  html body main>section.bn-fiche .rep-prix span{display:block;font-size:13px;letter-spacing:.12em;text-transform:uppercase}
  html body main>section.bn-fiche .rep-wa{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:48px;margin:16px 0 0;padding:0 26px;border-radius:4px}
  html body main>section.bn-fiche .rep-wa svg{width:20px;height:20px;flex:none}
}
@media (min-width:800px){html body main>section.bn-fiche .rep-prix,html body main>section.bn-fiche .rep-wa{display:none}}"""


def html3(s):
    if "<!--REP-1012-3-->" in s or 'class="hero bn-fiche"' not in s:
        return s
    m = re.search(r'<p class="fiche-prix"><b>(.*?)</b><span>(.*?)</span>', s)
    a = re.search(r'<a class="btn-noir large" (href="https://wa\.me/[^"]*") rel="noopener">(<svg><use href="#wa"/></svg>)(.*?)</a>', s)
    if not (m and a):
        print("  rien à copier (prix ou bouton absent)")
        return s
    bloc = (f'<!--REP-1012-3--><p class="rep-prix"><b>{m.group(1)}</b><span>{m.group(2)}</span></p>'
            f'<a class="btn-noir rep-wa" {a.group(1)} rel="noopener">{a.group(2)}{a.group(3)}</a>')
    return re.sub(r'(<section class="hero bn-fiche">.*?</h1>)', lambda x: x.group(1) + bloc, s, count=1, flags=re.S)


HTML[3] = html3

# 4. Fiche visite : numéros d'étapes sans disque doré (chiffres Jost seuls), puces sans disque plein (filet or brossé)
_Q = ":not(#q1):not(#q2):not(#q3):not(#q4):not(#q5):not(#q6):not(#q7):not(#q8):not(#q9):not(#q10):not(#q11):not(#q12)"
CSS[4] = """html body.lv:not(#q1):not(#q2):not(#q3):not(#q4):not(#q5):not(#q6):not(#q7):not(#q8):not(#q9):not(#q10):not(#q11):not(#q12) main .deroule li b{width:44px;height:auto;background:transparent !important;border-radius:0 !important;box-shadow:none !important;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important;font-family:var(--lv-sans,Jost,sans-serif);font-size:26px;font-weight:300;line-height:1.1;display:block;place-items:unset;padding-top:2px}
html body.lv:not(#q1):not(#q2):not(#q3):not(#q4):not(#q5):not(#q6):not(#q7):not(#q8):not(#q9):not(#q10):not(#q11):not(#q12) main .deux-cartes li::before{width:12px !important;height:1px !important;border-radius:0 !important;background:#A88F5E !important;background-color:#A88F5E !important;top:.85em !important}
html[dir=rtl] body.lv:not(#q1):not(#q2):not(#q3):not(#q4):not(#q5):not(#q6):not(#q7):not(#q8):not(#q9):not(#q10):not(#q11):not(#q12) main .deroule li b{text-align:start}"""

# 5. Pages station : « Shabbat … à … » (.sh-gros) et « Le centre de … » (h2.carte-titre) en Jost capitales comme les autres titres.
# Cause : .sh-gros (styles.css, graisse 700, taille 52) n'a jamais reçu la règle de titre LV ; h2.carte-titre est forcé en 700 / minuscules par lv.css l.881.
CSS[5] = """html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main .sh-gros,html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main .sh-gros *{font-family:var(--lv-sans,Jost,sans-serif) !important;font-weight:300 !important;text-transform:uppercase !important;letter-spacing:.06em !important;font-size:24px;line-height:1.15}
html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main h2.carte-titre{font-family:var(--lv-sans,Jost,sans-serif) !important;font-weight:300 !important;text-transform:uppercase !important;letter-spacing:.06em !important;font-size:24px !important;line-height:1.15 !important}
@media (min-width:800px){html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main .sh-gros,html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main .sh-gros *{font-size:38px !important}
html body.lv:not(#s1):not(#s2):not(#s3):not(#s4):not(#s5):not(#s6):not(#s7):not(#s8):not(#s9):not(#s10):not(#s11):not(#s12):not(#s13):not(#s14):not(#s15):not(#s16):not(#s17):not(#s18):not(#s19) main h2.carte-titre{font-size:38px !important}}"""

# 6. Pied de page hébreu : ordre bidi de la ligne de copyright (« © 2026 Mishpacha Tours » et « 123 Digital » isolés en LTR) ;
# libellés anglais de he/kosher-chalet-megeve (seule page concernée) remis comme sur les 94 autres pages HE.
_LEGAL_EN = [(">Photo credits</a>", ">קרדיטים לתמונות</a>"), (">About</a>", ">אודות</a>"), (">Contact</a>", ">יצירת קשר</a>"),
             (">Privacy</a>", ">פרטיות</a>"), (">Terms</a>", ">תנאי שימוש</a>"),
             ("Mishpacha Tours, Lyon, France · Website by", "Mishpacha Tours, ליון, צרפת · האתר נבנה על ידי")]


def html6(s):
    i = s.find('<p class="legal">')
    if i < 0 or 'lang="he"' not in s[:400]:
        return s
    j = s.find("</p>", i)
    seg = s[i:j]
    new = seg
    for a, b in _LEGAL_EN:
        new = new.replace(a, b)
    if "<bdi" not in new:
        new = new.replace("© 2026 Mishpacha Tours", '<bdi dir="ltr">© 2026 Mishpacha Tours</bdi>', 1)
        new = re.sub(r'<a (href="https://123digital\.fr[^"]*") rel="noopener">123 Digital</a>', r'<a \1 rel="noopener" dir="ltr">123 Digital</a>', new)
    return s[:i] + new + s[j:] if new != seg else s


HTML[6] = html6

# 7. Fil d'Ariane « Avant de venir » : /#before n'existe pas ; la section « Avant de venir » est sur la page Visites de la langue
# (/<lang>/jewish-lyon-tours/#before, id="before"). Touche index.html et le miroir index.md (16 pages x 2).
def _cible7(lang):
    return f"/{lang}/jewish-lyon-tours/#before" if lang else "/jewish-lyon-tours/#before"


def html7(s):
    def r(m):
        return f'href="{_cible7(m.group(1) or "")}"'
    s2 = re.sub(r'href="(?:\.\./|/)(?:(fr|es|he)/)?#before"', r, s)
    return s2


def md7(s):
    return re.sub(r'\]\(https://mishpachatours\.com/(?:(fr|es|he)/)?#before\)',
                  lambda m: "](https://mishpachatours.com" + _cible7(m.group(1) or "") + ")", s)


HTML[7] = html7
MD = {7: md7}

# 8. Cartes de synagogues (page /synagogues-lyon/, 4 langues) : bouton « Voir la visite » calé en bas de chaque carte.
# Les 8 autres constats du scan (ul.dk-cartes) sont des liens dans le texte, pas des boutons : non touchés.
CSS[8] = """@media (min-width:800px){
  html body.lv:not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7):not(#t8):not(#t9):not(#t10):not(#t11) main .syns>article.syn{display:grid;grid-template-rows:auto 1fr}
  html body.lv:not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7):not(#t8):not(#t9):not(#t10):not(#t11) main .syns>article.syn>.photo{align-self:start;aspect-ratio:16/9;height:auto;overflow:hidden}
  html body.lv:not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7):not(#t8):not(#t9):not(#t10):not(#t11) main .syns>article.syn>.corps{flex:1;display:flex;flex-direction:column}
  html body.lv:not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7):not(#t8):not(#t9):not(#t10):not(#t11) main .syns>article.syn>.corps>.btn-noir{margin-top:auto;align-self:flex-start}
  html body.lv:not(#t1):not(#t2):not(#t3):not(#t4):not(#t5):not(#t6):not(#t7):not(#t8):not(#t9):not(#t10):not(#t11) main .syns>article.syn>.corps>.note-syn{margin-bottom:22px}
}"""


def rw(p, fn):
    raw = p.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    s = raw.replace("\r\n", "\n")
    n = fn(s)
    if n != s:
        p.write_bytes((n.replace("\n", "\r\n") if crlf else n).encode("utf-8"))
        return True
    return False


def ecrire_css():
    corps = "\n".join(f"/* REP-1012-{k} */\n{v}\n/* /REP-1012-{k} */" for k, v in sorted(CSS.items()))
    bloc = f"/* REP-1012 */\n{corps}\n/* /REP-1012 */\n"

    def f(s):
        s = re.sub(r"\n?/\* REP-1012 \*/.*?/\* /REP-1012 \*/\n?", "\n", s, flags=re.S)
        return s.rstrip("\n") + "\n" + bloc
    return rw(ROOT / "lv.css", f)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or "--css" in a:
        print("lv.css", "modifié" if ecrire_css() else "inchangé")
    if not a or "--html" in a:
        for k, fn in sorted(HTML.items()):
            n = sum(rw(p, fn) for p in PAGES)
            print(f"HTML {k} : {n} pages modifiées")
        for k, fn in sorted(MD.items()):
            n = sum(rw(p.with_name("index.md"), fn) for p in PAGES if p.with_name("index.md").exists())
            print(f"MD {k} : {n} miroirs modifiés")
