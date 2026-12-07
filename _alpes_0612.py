# -*- coding: utf-8 -*-
"""Lot 2 du 06/12 : une seule page vise les recherches générales « ski casher Alpes ».
/kosher-ski-holidays-french-alps/ garde « kosher ski holidays / vacations » ; /kosher-ski-anywhere/ et /alps/
changent de title pour ne plus viser la même recherche (elles gardent leurs liens vers la page d'entrée) ;
en hébreu, /he/shabbat-holiday-meals-alps/ perd « לחופשת סקי כשרה » dans son title et son lien vers la page
d'entrée prend l'ancre « סקי כשר באלפים ». Idempotent : remplacements exacts, sans effet au second passage.
Depuis site-v5/. Aucune URL ne change, aucune redirection."""
import io, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
M = " | Mishpacha Tours"
R = {
 "kosher-ski-holidays-french-alps/index.html": [
  ("Kosher Ski Holidays in the Alps" + M, "Kosher Ski Holidays &amp; Vacations in the Alps" + M),
  ('content="Kosher ski in the Alps: Chabad minyanim', 'content="Kosher ski holidays and vacations in the Alps: Chabad minyanim')],
 "kosher-ski-anywhere/index.html": [
  ("Kosher Ski Anywhere: Chef, Shabbat, Minyan" + M, "Another Resort? Private Kosher Stay on Request" + M)],
 "alps/index.html": [
  ("Kosher Alps: Chef, Shabbat and Minyan" + M, "The Alps, Strictly Kosher: Winter and Summer" + M)],
 "fr/kosher-ski-anywhere/index.html": [
  ("Ski casher ailleurs : chef et Shabbat" + M, "Une autre station ? Séjour casher sur demande" + M)],
 "he/kosher-ski-anywhere/index.html": [
  ("סקי כשר בכל יעד: שף, שבת ומניין" + M, "יעד אחר? חופשה כשרה פרטית לפי בקשה" + M)],
 "he/shabbat-holiday-meals-alps/index.html": [
  ("ארוחות שבת וחגים באלפים לחופשת סקי כשרה, ושירות שומר שבת" + M, "ארוחות שבת וחגים באלפים, בשירות שומר שבת" + M),
  ('href="/he/kosher-ski-holidays-french-alps/">חופשת סקי כשרה באלפים</a>', 'href="/he/kosher-ski-holidays-french-alps/">סקי כשר באלפים</a>')],
}
for f, paires in R.items():
    s = io.open(f, encoding="utf-8", newline="").read()
    for a, b in paires:
        n = s.count(a)
        if n: s = s.replace(a, b)
        print(f, "|", n, "remplacement(s)" if n else ("déjà fait" if b in s else "INTROUVABLE"), "|", b[:50])
    io.open(f, "w", encoding="utf-8", newline="").write(s)
