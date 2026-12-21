# -*- coding: utf-8 -*-
"""20/12/2026, ordre de Moshé : tous les liens WhatsApp du site mènent au numéro Mishpacha Tours (09 80 49 26 26, robot).
Remplace le numéro de Moshé, celui de la guide et celui du Beth Habad dans les pages, les miroirs .md, llms.txt et les scripts JS.
Le téléphone des données structurées (« telephone ») ne change pas. Idempotent ; À RELANCER EN DERNIER après tout script qui repose
des liens WhatsApp (_urgences_0712.py, _lot1_1611_wa.py, clonage de page)."""
import pathlib, re
ICI = pathlib.Path(__file__).parent
MOTIF = re.compile(r'(?<!"telephone": "\+)(?:33652092301|33767711259|33781823193)')
n = f = 0
for p in ICI.rglob("*"):
    if p.suffix not in (".html", ".md", ".js", ".txt") or not p.is_file():
        continue
    s = p.read_text(encoding="utf-8")
    t, k = MOTIF.subn("33980492626", s)
    if k:
        p.write_bytes(t.encode("utf-8")); n += k; f += 1
print(f"{n} numéros remplacés dans {f} fichiers")
