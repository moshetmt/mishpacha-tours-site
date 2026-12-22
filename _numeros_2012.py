# -*- coding: utf-8 -*-
"""20/12/2026, ordre de Moshé : tous les liens WhatsApp du site mènent au numéro Mishpacha Tours (09 80 49 26 26, robot).
22/12/2026, ordre de Moshé (« Je veux changer tous les numéros ») : le numéro écrit en clair (pied des pages, miroirs .md, llms.txt)
et le « telephone » des données structurées passent aussi au 09 80 49 26 26.
Remplace le numéro de Moshé, celui de la guide et celui du Beth Habad dans les pages, les miroirs .md, llms.txt et les scripts JS.
Idempotent ; À RELANCER EN DERNIER après tout script qui repose des numéros (_urgences_0712.py, _lot1_1611_wa.py, clonage de page)."""
import pathlib, re
ICI = pathlib.Path(__file__).parent
MOTIF = re.compile(r'33652092301|33767711259|33781823193')
CLAIR = re.compile(r'\+33([ \u00a0\u202f])6[ \u00a0\u202f]52[ \u00a0\u202f]09[ \u00a0\u202f]23[ \u00a0\u202f]01')
n = f = 0
for p in ICI.rglob("*"):
    if p.suffix not in (".html", ".md", ".js", ".txt") or not p.is_file():
        continue
    s = p.read_bytes().decode("utf-8")
    t, k = MOTIF.subn("33980492626", s)
    t, c = CLAIR.subn(lambda m: "+33 9 80 49 26 26".replace(" ", m.group(1)), t)
    if k + c:
        p.write_bytes(t.encode("utf-8")); n += k + c; f += 1
print(f"{n} numéros remplacés dans {f} fichiers")
