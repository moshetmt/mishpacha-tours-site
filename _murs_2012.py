# -*- coding: utf-8 -*-
"""Moshé 20/12 : « oui » au découpage des gros murs de mots (paragraphes de 10 lignes et plus sur téléphone).
Idempotent, à lancer après _kashrut_2012.py. Aucun mot changé : le script pose seulement des respirations
(<span class="mm-s">) entre groupes de phrases, dans les paragraphes listés par _murs_2012_cibles.json
(mesure du 20/12, 06-reports/2026-12-20-murs-de-mots/)."""
import io, os, re, json, html
ICI = os.path.dirname(os.path.abspath(__file__))
SEP = '<span class="mm-s"></span>'
MOTS = 40  # un groupe de phrases fait 40 mots au plus (5 à 6 lignes sur téléphone)
def lire(p): return io.open(p, encoding="utf-8", newline="").read()
def norm(s): return re.sub(r"\s+", " ", html.unescape(s).replace("\xa0", " ")).strip()
def texte(h): return norm(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", h.replace(SEP, " "))))
FIN = re.compile(r'(?<=[.!?…])(\s+)(?=["«“¿¡(]?[A-ZÀ-ÖØ-Þ\u0590-\u05FF])')

def couper(inner):
    if SEP in inner: return inner  # déjà découpé : on ne repasse pas (retirer les mm-s à la main pour rejouer)
    if re.search(r"<br\s*/?>\s*<br\s*/?>", inner):
        return re.sub(r"\s*<br\s*/?>\s*<br\s*/?>\s*", SEP, inner)
    if 'class="dk-g ' in inner: return inner  # déjà en lignes à icône
    # 1. phrases : on ne coupe qu'au niveau du paragraphe (ou dans un <small> seul), jamais dans un lien ou un gras
    jetons = re.split(r"(<[^>]+>)", inner); pile = []; phrases = [""]
    for j in jetons:
        if j.startswith("<"):
            nom = re.match(r"</?(\w+)", j)
            if nom and nom.group(1) not in ("br", "img"):
                if j.startswith("</"): pile and pile.pop()
                elif not j.endswith("/>"): pile.append(nom.group(1))
            phrases[-1] += j; continue
        if pile and pile != ["small"]: phrases[-1] += j; continue
        morceaux = FIN.split(j)
        for k in range(0, len(morceaux), 2):
            phrases[-1] += morceaux[k]
            if k + 1 < len(morceaux):
                mots = morceaux[k].split(); dernier = mots[-1] if mots else ""
                if re.fullmatch(r"[A-ZÀ-Þ][a-zà-ÿ]?\.", dernier) or re.search(r"\d\.$", dernier): phrases[-1] += morceaux[k + 1]
                else: phrases.append("")
    # 2. groupes de 40 mots au plus (une phrase plus longue reste entière), pas de dernier groupe de moins de 10 mots
    n = [len(texte(p).split()) for p in phrases]; groupes = [[0]]
    for k in range(1, len(phrases)):
        if sum(n[x] for x in groupes[-1]) + n[k] <= MOTS: groupes[-1].append(k)
        else: groupes.append([k])
    if len(groupes) > 1 and sum(n[x] for x in groupes[-1]) < 10 and sum(n[x] for x in groupes[-2] + groupes[-1]) <= 55:
        groupes[-2] += groupes.pop()
    if len(groupes) < 2: return inner
    return SEP.join(" ".join(phrases[x].strip() if pile == [] else phrases[x] for x in g) for g in groupes)

def main():
    C = json.load(open(os.path.join(ICI, "_murs_2012_cibles.json"), encoding="utf-8")); pages = faits = 0; rate = []
    for u, cles in C.items():
        f = os.path.join(ICI, u.strip("/"), "index.html"); a = lire(f); m0 = a.find("<main"); tete, corps = a[:m0], a[m0:]
        for cle in cles:
            cand = [m for m in re.finditer(r"<(p|li|dd|blockquote|div)\b[^>]*>((?:(?!<(?:p|li|dd|blockquote|div|section|ul|ol|h[1-6])\b).)*?)</\1>", corps, flags=re.S)
                    if texte(m.group(2)).lower().startswith(cle.lower())]
            if not cand: rate.append((u, cle)); continue
            m = max(cand, key=lambda x: len(x.group(2)))
            neuf = couper(m.group(2))
            if SEP in neuf: faits += 1
            elif 'class="dk-g ' not in neuf: rate.append((u, "SANS COUPE " + cle))
            corps = corps[:m.start(2)] + neuf + corps[m.end(2):]
        if tete + corps != a: io.open(f, "w", encoding="utf-8", newline="").write(tete + corps); pages += 1
    f = os.path.join(ICI, "lv.css"); a = lire(f)
    css = "\n/* ===MURS-2012=== respiration entre groupes de phrases des longs paragraphes */\nhtml body .mm-s{display:block !important;height:.75em;margin:0;padding:0;border:0;background:none}\n/* ===/MURS-2012=== */\n"
    b = re.sub(r"\n/\* ===MURS-2012===.*?===/MURS-2012=== \*/\n", "", a, flags=re.S) + css
    c = 0
    if a != b: io.open(f, "w", encoding="utf-8", newline="").write(b); c = 1
    print("pages modifiees", pages, "| paragraphes decoupes", faits, "| css", c, "| rates", len(rate))
    for r in rate: print("  ", r)
main()
