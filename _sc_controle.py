# -*- coding: utf-8 -*-
"""Contrôle d'une page passée au modèle « à survoler » (main.sc-page) contre sa version d'avant (commit 4f86610).
python _sc_controle.py fr/lyon-weather [autres pages]   Sortie : BLOQUANT (à corriger) et À VOIR (à justifier)."""
import io, os, re, subprocess, sys, html
sys.stdout.reconfigure(encoding="utf-8")
ICI = os.path.dirname(os.path.abspath(__file__)); BASE = "4f86610"
def main_de(a): return re.sub(r"<!--.*?-->|<(script|style|svg)\b.*?</\1>", "", a[a.find("<main"):a.find("</main>")], flags=re.S)
def texte(m): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", m))).replace("’", "'")
def titres(m, n): return [re.sub(r"\s+", " ", texte(x)).strip() for x in re.findall(r"<h%d\b.*?</h%d>" % (n, n), m, flags=re.S)]
for page in sys.argv[1:]:
    rel = page.strip("/") + "/index.html"
    v = subprocess.run(["git", "show", "%s:./%s" % (BASE, rel)], cwd=ICI, capture_output=True).stdout.decode("utf-8").replace("\r\n", "\n")
    n = io.open(os.path.join(ICI, rel), encoding="utf-8").read().replace("\r\n", "\n")
    mv, mn = main_de(v), main_de(n); tv, tn = texte(mv), texte(mn); B, W = [], []
    if v[:v.find("<main")] != n[:n.find("<main")] or v[v.find("</main>"):] != n[n.find("</main>"):]: B.append("du code hors de <main> a changé")
    if re.findall(r"<script.*?</script>", v[v.find("<main"):v.find("</main>")], flags=re.S) != re.findall(r"<script.*?</script>", n[n.find("<main"):n.find("</main>")], flags=re.S): B.append("un <script> de <main> a changé")
    if '<main class="sc-page"' not in n: B.append('<main class="sc-page"> absent')
    for k in (1, 2):
        if titres(mv, k) != titres(mn, k): B.append("titres h%d changés : perdus %s, neufs %s" % (k, [x for x in titres(mv, k) if x not in titres(mn, k)], [x for x in titres(mn, k) if x not in titres(mv, k)]))
    num = lambda t: set(re.findall(r"\d+(?:[.,:]\d+)?", t))
    if num(tn) - num(tv): B.append("nombres inventés : %s" % sorted(num(tn) - num(tv)))
    if num(tv) - num(tn): W.append("nombres perdus : %s" % sorted(num(tv) - num(tn)))
    L = lambda m: set(html.unescape(x) for x in re.findall(r'href="([^"]+)"', m))
    if L(mv) - L(mn): B.append("liens perdus : %s" % sorted(L(mv) - L(mn)))
    if L(mn) - L(mv): W.append("liens neufs : %s" % sorted(L(mn) - L(mv)))
    mots = lambda t: set(w.lower() for w in re.findall(r"[^\W\d_]{4,}", t))
    noms = lambda t: set(re.findall(r"(?<![.!?:»] )(?<!^)\b[A-ZÀ-Þ][\w'-]{2,}", t))
    p = sorted(w for w in noms(tv) if w.lower() not in tn.lower())
    if p: W.append("noms propres perdus : %s" % p)
    w = sorted(mots(tn) - mots(tv))
    if w: W.append("mots neufs (aucun fait neuf permis) : %s" % w)
    for x in ("dk-plus", "—", "mm-s"):
        if x in mn: B.append("reste « %s »" % x)
    longs = [texte(x).strip() for x in re.findall(r"<(?:p|li|dd|small|span)\b[^>]*>(.*?)</(?:p|li|dd|small|span)>", re.sub(r"<details.*?</details>", "", mn, flags=re.S), flags=re.S)]
    longs = [x for x in longs if len(x.split()) > 32]
    if longs: B.append("textes de plus de 32 mots : %s" % [(len(x.split()), x[:50]) for x in longs])
    if len(re.findall(r'class="sc-liste"', mn)) > 2: B.append("plus de 2 listes à tirets")
    suite = re.findall(r'class="(sc-(?:liste|carte|villes|duel|temps|photos|rang|grille|faits))"', mn); 
    for src in set(re.findall(r'src="(/img/[^"]+)"', mn)):
        if not os.path.exists(ICI + src): B.append("image absente : " + src)
    for o, f in (("<%s" % t, "</%s>" % t) for t in ("div", "section", "ul", "li", "p", "a", "dl", "figure", "span", "h3")):
        if len(re.findall(o + r"\b", mn)) != mn.count(f): B.append("balises %s mal fermées (%d/%d)" % (o, len(re.findall(o + r"\b", mn)), mn.count(f)))
    print("\n== %s | %d mots avant, %d après | formes : %s" % (page, len(tv.split()), len(tn.split()), suite))
    for x in B: print("BLOQUANT", x)
    for x in W: print("À VOIR  ", x)
    if not B: print("OK : aucun bloquant")
