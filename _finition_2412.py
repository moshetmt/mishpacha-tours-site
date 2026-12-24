# -*- coding: utf-8 -*-
"""Finition du 24/12/2026 (branche finition-mishpacha-2412).
Idempotent : réécrit le bloc `FIN-2412` en fin de lv.css (CSS) et retire le doublon de la section photos des fiches chalet (HTML).
Ne relance AUCUN générateur global (_zones, _kit_wp, _build_*, _galerie_chalets, _contacts_bh_hebcal). Usage : python _finition_2412.py [--css] [--html]
lv.css est appelé sans paramètre de version (<link href="/lv.css">) : rien à changer dans les pages pour le CSS."""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = [p for p in ROOT.rglob("index.html") if not any(s.startswith("_") for s in p.relative_to(ROOT).parts) and ".claude" not in p.parts]

# Chaîne de :not(#id) qui sert à dépasser en spécificité les règles `html body.lv:not(#l1)…` de lv.css
N = lambda pre, n: "".join(f":not(#{pre}{i})" for i in range(1, n + 1))
NF = N("fa", 18)

CSS = {}

# 1. Pages au logo Winter Prestige (body.wp-nav), sous 360 px : le bloc logo + mot du pied faisait 312 px (76 + 16 + 220) pour 272 px de place
# et poussait la page à 336 px de large. Fleur 72, écart 14, mot 176 = 262 px. À 360 px et plus : rien ne change.
CSS[1] = f"""@media (max-width:359.98px){{
  html body.wp-nav{NF} footer.pied .wp-lock{{gap:14px !important;max-width:100%}}
  html body.wp-nav{NF} footer.pied .wp-lock .wp-lock-fl{{width:72px !important;height:72px !important}}
  html body.wp-nav{NF} footer.pied .wp-lock .wp-lock-mot{{width:176px !important}}
}}"""

# 2. Téléphone : la réserve de 56 px du body pour la barre du bas laissait une bande blanche sous le pied noir.
# Le pied porte déjà sa propre réserve (padding-bottom 88 ou 96 px + zone de sécurité) : le body ne réserve plus rien là où le pied est affiché.
# Exception : /plan-your-trip/ (pied masqué par body:has(#formDemande) .pied) garde la réserve du body.
CSS[2] = f"""@media (max-width:899.98px){{
  html body.lv{NF}:not(:has(#formDemande)){{padding-bottom:0 !important}}
}}"""

# 3. Accueil au téléphone : le rail des chalets commençait à 8 px du bord (rail à 8 px, scroll-padding auto, carte collée à gauche),
# les rails « Un séjour de rêve » et « Plus de façons » à 24 px. Rail à 8 px + 16 px de marge intérieure = 24 px, scroll-padding égal (miroir en hébreu : propriétés logiques).
CSS[3] = f"""@media (max-width:699.98px){{
  html body.lv{N("zq", 16)}{N("fb", 4)} main>section.kwp-accueil .kwp-cartes.kwp-rail{{padding-inline:16px !important;scroll-padding-inline:16px !important}}
}}"""

# 5. Menu ouvert : le bandeau cookies (fixe, en bas) recouvrait le dernier élément (bouton « Plan your trip »).
# Tant que le bandeau est affiché (html.cb-on, hauteur --cb-h posée par js/mesure.js), le panneau défilable réserve sa hauteur en bas.
CSS[5] = """html.cb-on .mt-panneau{padding-bottom:calc(var(--cb-h,0px) + 24px)}"""

# 6. Retour au toucher : boutons noirs et cartes-liens des rails reculent à l'appui (échelle .97 / .98, 120 ms), sans ombre ni couleur.
# Les flèches › des rails Rêve et Plus de façons ont déjà leur :active (lv.css 1096 et 1121), elles restent telles quelles.
CSS[6] = f"""@media (prefers-reduced-motion:no-preference){{
  html body.lv{NF} :is(a.btn-noir,a.btn-hero,a.lc-btn,.mt-cta,.barre-basse a,.cb button){{transition:transform .12s ease,filter .2s}}
  html body.lv{NF} :is(a.btn-noir,a.btn-hero,a.lc-btn,.mt-cta,.barre-basse a,.cb button):active{{transform:scale(.97) !important}}
  html body.lv{NF} :is(a.lc-aut,a.lc-fl,a.kwp-v){{transition:transform .12s ease}}
  html body.lv{NF} :is(a.lc-aut,a.lc-fl,a.kwp-v):active{{transform:scale(.98) !important}}
}}"""

# 7. /fr/privacy/ sous 360 px : le mot « Confidentialité » (314 px à 36 px de corps) dépassait la place (272 px) et faisait déborder la page de 18 px.
CSS[7] = f"""@media (max-width:359.98px){{
  html body.lv{NF}[data-wa-sujet="Politique de confidentialité"] main h1{{font-size:31px !important}}
}}"""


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
    corps = "\n".join(f"/* FIN-2412-{k} */\n{v}\n/* /FIN-2412-{k} */" for k, v in sorted(CSS.items()))
    bloc = f"/* FIN-2412 */\n{corps}\n/* /FIN-2412 */\n"

    def f(s):
        s = re.sub(r"\n?/\* FIN-2412 \*/.*?/\* /FIN-2412 \*/\n?", "\n", s, flags=re.S)
        return s.rstrip("\n") + "\n" + bloc
    return rw(ROOT / "lv.css", f)


# 4. Fiches chalet : la section « photos du chalet » (div.lc-bas-photos) apparaissait deux fois, mêmes images.
# Ordre de la fiche récente (saint-gervais) : certificat, photos, accordéons, autres chalets. On garde l'exemplaire qui suit le certificat
# et on retire celui qui précède « autres chalets ». Retrait seulement si les deux blocs sont identiques image par image ; sinon la page reste et est signalée.
OUV = '<div class="lc-bas-photos">'


def _bloc(s, i):
    """Retourne la fin (exclusive) du <div> qui s'ouvre à l'indice i, par comptage des div."""
    d = 0
    for m in re.finditer(r"<(/?)div\b", s[i:]):
        d += -1 if m.group(1) else 1
        if d == 0:
            return i + m.end() + s[i + m.end():].find(">") + 1
    return -1


def _imgs(b):
    return re.findall(r'<img\b[^>]*>', b)


A_SIGNALER = []


def html4(s):
    if s.count(OUV) != 2:
        return s
    a = s.find(OUV)
    b = s.find(OUV, a + 1)
    fa, fb = _bloc(s, a), _bloc(s, b)
    if fa < 0 or fb < 0:
        return s
    ba, bb = s[a:fa], s[b:fb]
    if _imgs(ba) != _imgs(bb) or not _imgs(ba):
        A_SIGNALER.append("blocs différents")
        return s
    # on retire le second bloc et l'espace qui le précède
    debut = b
    while debut > 0 and s[debut - 1] in " \n":
        debut -= 1
    return s[:debut] + s[fb:]


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or "--css" in a:
        print("lv.css", "modifié" if ecrire_css() else "inchangé")
    if not a or "--html" in a:
        n = 0
        for p in PAGES:
            A_SIGNALER.clear()
            if rw(p, html4):
                n += 1
            if A_SIGNALER:
                print("  À SIGNALER (laissée telle quelle) :", p.relative_to(ROOT), A_SIGNALER)
        print(f"HTML 4 : {n} pages modifiées")
