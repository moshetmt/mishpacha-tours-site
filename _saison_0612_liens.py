# -*- coding: utf-8 -*-
"""Lot 2 du 06/12 : liens entrants vers les deux pages de saison (yeshiva week, février), EN, FR et HE.
Sur chaque page qui porte déjà la phrase Pessah de _maillage.py (stations, chalets, hub des chalets, accueil),
une phrase « dates d'hiver » s'ajoute juste après. Pas d'espagnol (les pages de saison n'existent pas en ES).
Idempotent (marqueur SAISON-0612-L). Depuis site-v5/, APRÈS _saison_0612.py. python _saison_0612_liens.py [--sec]"""
import io, os, re, sys, glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SEC = "--sec" in sys.argv
Y, F = "kosher-yeshiva-week-ski-alps", "kosher-february-ski-holidays-alps"
ANCRE = {"en": "Pesach in the Alps, private chalet and kashered kitchen",
         "fr": "Pessah dans les Alpes, chalet privé et cuisine cachérisée",
         "he": "פסח באלפים, צ'אלה פרטית ומטבח מוכשר"}
PH = {"en": ' Winter dates: <a href="{p}%s/">kosher ski for yeshiva week 2027</a> and <a href="{p}%s/">kosher ski in February 2027</a>.' % (Y, F),
      "fr": ' Dates d’hiver : <a href="{p}%s/">ski casher en janvier 2027, la yeshiva week</a> et <a href="{p}%s/">ski casher pendant les vacances de février 2027</a>.' % (Y, F),
      "he": ' תאריכי החורף: <a href="{p}%s/">סקי כשר בינואר 2027</a> ו<a href="{p}%s/">סקי כשר בפברואר 2027</a>.' % (Y, F)}
M = "<!--SAISON-0612-L-->"
n = 0
for f in sorted(glob.glob("**/index.html", recursive=True)):
    f = f.replace("\\", "/")
    if f.startswith(("es/", "_", "preview/", Y, F)) or "/" + Y in f or "/" + F in f: continue
    lang = "fr" if f.startswith("fr/") else "he" if f.startswith("he/") else "en"
    if not os.path.isdir(("" if lang == "en" else lang + "/") + Y): sys.exit("page de saison absente : lancer _saison_0612.py d'abord")
    s = io.open(f, encoding="utf-8", newline="").read()
    if M in s: continue
    m = re.search(r'<a href="((?:\.\./|/(?:fr/|he/)?))kosher-pesach-french-alps/">' + re.escape(ANCRE[lang]) + r"</a>\.", s)
    if not m: continue
    s = s[:m.end()] + M + PH[lang].format(p=m.group(1)) + s[m.end():]
    n += 1
    if not SEC: io.open(f, "w", encoding="utf-8", newline="").write(s)
    else: print(f)
print(n, "pages", "(à sec)" if SEC else "modifiées")
