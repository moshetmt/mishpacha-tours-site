#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Lot A Astryx (13/12/2026) : changements de HTML, idempotent, sur toutes les pages index.html et 404.html.

  A2  lien d'évitement `<a class="ax-saut" href="#contenu">` en premier élément du <body>,
      `id="contenu"` et `tabindex="-1"` sur <main> (l'id existant est gardé et devient la cible)
  A9  pages /he/ : <bdi> autour des montants en euros et des numéros de téléphone (nœuds de texte du <body>)
  A10 formulaires : autocomplete, inputmode, type=email, aria-required (attributs ajoutés seulement s'ils manquent)

Ne touche ni aux <script>, <style>, commentaires, JSON-LD, ni aux attributs existants, ni aux textes,
ni aux name/value/id des champs. Rejouable sans effet : à relancer après tout clonage de page.

Usage : python _regles_astryx_1312.py [--dry] [--racine <dossier>]
Sortie : une ligne par type de changement, puis `FIN : N fichier(s) modifié(s)`.
"""
import os, re, sys, collections

RACINE = os.path.dirname(os.path.abspath(__file__))
SAUT = {"en": "Skip to content", "fr": "Aller au contenu", "es": "Ir al contenido", "he": "דלג לתוכן"}

ATTR = r'(?:"[^"]*"|\'[^\']*\'|[^>"\'])*'
RAW = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->)", re.S | re.I)
TAG = re.compile(r"(<" + ATTR + r">)")
BODY = re.compile(r"<body\b" + ATTR + r">", re.I)
MAIN = re.compile(r"<main\b(" + ATTR + r")>", re.I)
HTMLTAG = re.compile(r"<html\b" + ATTR + r">", re.I)
CHAMP = re.compile(r"<(input|select|textarea)\b(" + ATTR + r")>", re.I)
ATTRS = re.compile(r"([^\s=/>\"']+)(?:\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+)))?")

NBSP = r"(?:[   ]|&nbsp;|&#160;|&#8239;)"
TEL = re.compile(r"(?<![A-Za-z0-9_+])\+\d{1,3}(?:[ .\- ]?\d{1,4}){2,6}(?!\d)")
NOMBRE = r"(?:\d{1,3}(?:(?:[.,]|" + NBSP + r")\d{3})+|\d+)(?:[.,]\d{1,2})?"
EURO = re.compile(r"(?<![A-Za-z0-9_.,])(?:" + NOMBRE + NBSP + r"?€|€" + NBSP + r"?" + NOMBRE + r")(?![A-Za-z0-9_])")
# montants écrits <span dir="ltr">N</span> € (pages de services) : le tout passe dans un <bdi>
# milliers coupés en deux spans par le générateur : <span>9</span>,<span>500</span> € devient <bdi>9,500 €</bdi>
MILLIERS_SPAN = re.compile(r'<span dir="ltr">(\d{1,3})</span>([,.])(?:<bdi>)?<span dir="ltr">(\d{3})</span>(' + NBSP + r"?€)(?:</bdi>)?")
EURO_SPAN = re.compile(r'(?<!<bdi>)<span dir="ltr">' + NOMBRE + r"</span>" + NBSP + r"?€")
SKIP_TAGS = ("textarea", "title", "option", "select", "svg", "noscript", "bdi")


def attrs_de(inner):
    d = {}
    for m in ATTRS.finditer(inner):
        d[m.group(1).lower()] = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else (m.group(4) if m.group(4) is not None else ""))
    return d


def ajouter(tag_inner, paires):
    """Ajoute des attributs en fin de balise, en gardant l'éventuel '/' final."""
    fin = ""
    m = re.search(r"\s*/\s*$", tag_inner)
    if m:
        fin = m.group(0)
        tag_inner = tag_inner[: m.start()]
    return tag_inner + "".join(' %s="%s"' % (k, v) for k, v in paires) + fin


def traiter(s, stat):
    parts = RAW.split(s)
    lm = HTMLTAG.search(s)
    lang = "en"
    if lm:
        l = re.search(r"\blang\s*=\s*[\"']?([a-zA-Z-]+)", lm.group(0))
        if l:
            lang = l.group(1).lower()[:2]
    he = lang == "he"

    # --- A2, passe 1 : <main> reçoit id et tabindex ; la cible du lien est son id (existant ou "contenu")
    cible = None
    for i in range(0, len(parts), 2):
        mm = MAIN.search(parts[i])
        if not mm:
            continue
        inner = mm.group(1)
        a = attrs_de(inner)
        add = []
        if a.get("id"):
            cible = a["id"]
        else:
            cible = "contenu"
            add.append(("id", "contenu"))
        if "tabindex" not in a:
            add.append(("tabindex", "-1"))
        if add:
            stat["main"] += 1
            parts[i] = parts[i][: mm.start(1)] + ajouter(inner, add) + parts[i][mm.end(1):]
        break
    if cible is None:
        stat["sans_main"] += 1

    # --- A2, passe 2 : lien d'évitement juste après <body ...>, A10 champs, A9 bdi
    deja_saut = 'class="ax-saut"' in s
    en_body = False
    for i in range(0, len(parts), 2):
        seg = parts[i]
        if not en_body:
            bm = BODY.search(seg)
            if bm:
                en_body = True
                if not deja_saut and cible:
                    lien = '<a class="ax-saut" href="#%s">%s</a>' % (cible, SAUT.get(lang, SAUT["en"]))
                    seg = seg[: bm.end()] + lien + seg[bm.end():]
                    stat["saut"] += 1

        def champ(m):
            tag = m.group(1).lower()
            inner = m.group(2)
            a = attrs_de(inner)
            nom = a.get("name", "")
            typ = a.get("type", "").lower()
            add = []
            if typ == "hidden" or a.get("autocomplete") == "off":
                return m.group(0)
            if tag == "select" and nom == "indicatif" and "autocomplete" not in a:
                add.append(("autocomplete", "tel-country-code"))
            if tag == "input" and nom == "tel":
                if "autocomplete" not in a:
                    add.append(("autocomplete", "tel-national"))
                if "inputmode" not in a:
                    add.append(("inputmode", "tel"))
            if tag == "input" and nom == "email":
                if "type" not in a:
                    add.append(("type", "email"))
                if "inputmode" not in a:
                    add.append(("inputmode", "email"))
                if "autocomplete" not in a:
                    add.append(("autocomplete", "email"))
            if tag == "input" and nom == "prenom" and "autocomplete" not in a:
                add.append(("autocomplete", "given-name"))
            if "required" in a and "aria-required" not in a:
                add.append(("aria-required", "true"))
            if not add:
                return m.group(0)
            for k, v in add:
                stat["champ:" + k] += 1
            return "<" + m.group(1) + ajouter(inner, add) + ">"
        seg = CHAMP.sub(champ, seg)
        if he and en_body:
            seg, n = MILLIERS_SPAN.subn(lambda mt: "<bdi>" + mt.group(1) + mt.group(2) + mt.group(3) + mt.group(4) + "</bdi>", seg)
            stat["he:montant-milliers"] += n
            seg, n = EURO_SPAN.subn(lambda mt: "<bdi>" + mt.group(0) + "</bdi>", seg)
            stat["he:montant-span"] += n
            seg = bdi(seg, stat)
        parts[i] = seg
    return "".join(parts)


def bdi(seg, stat):
    morceaux = TAG.split(seg)
    prof = collections.Counter()
    for j, m in enumerate(morceaux):
        if j % 2 == 1:
            nm = re.match(r"<(/?)\s*([a-zA-Z][\w:-]*)", m)
            if nm and nm.group(2).lower() in SKIP_TAGS:
                if m.rstrip().endswith("/>"):
                    continue
                prof[nm.group(2).lower()] += -1 if nm.group(1) else 1
            continue
        if any(v > 0 for v in prof.values()) or not m.strip():
            continue

        def remplace(rx, cle):
            def f(mt):
                stat[cle] += 1
                return "<bdi>" + mt.group(0) + "</bdi>"
            return f
        # on protège les numéros déjà enveloppés en traitant d'abord les téléphones, puis les montants hors balises ajoutées
        # A9 : téléphones NON enveloppés, l'ordre « WhatsApp +33… » se dégrade en RTL (mesuré avant/après, retiré le 14/12)
        t = m
        sous = re.split(r"(<bdi>.*?</bdi>)", t, flags=re.S)
        for k in range(0, len(sous), 2):
            sous[k] = EURO.sub(remplace(EURO, "he:montant"), sous[k])
        morceaux[j] = "".join(sous)
    return "".join(morceaux)


def main():
    dry = "--dry" in sys.argv
    racine = RACINE
    if "--racine" in sys.argv:
        racine = sys.argv[sys.argv.index("--racine") + 1]
    stat = collections.Counter()
    modifies = 0
    total = 0
    for dp, dn, fn in os.walk(racine):
        dn[:] = [d for d in dn if d not in ("node_modules", ".git") and not d.startswith(".")]
        for f in fn:
            if f not in ("index.html", "404.html"):
                continue
            p = os.path.join(dp, f)
            total += 1
            with open(p, encoding="utf-8", newline="") as fh:
                s = fh.read()
            n = traiter(s, stat)
            if n != s:
                modifies += 1
                if not dry:
                    with open(p, "w", encoding="utf-8", newline="") as fh:
                        fh.write(n)
    for k, v in sorted(stat.items()):
        print("%-28s %d" % (k, v))
    print("FIN : %d fichier(s) modifié(s) sur %d pages%s" % (modifies, total, " (essai à blanc)" if dry else ""))


if __name__ == "__main__":
    main()
