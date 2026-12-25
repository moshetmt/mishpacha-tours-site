"""Lien discret vers notre annonce goKosher en bas de la page À propos, 4 langues (promis à Michael, goKosher, 25/12/2026). Idempotent."""
import pathlib
URL = "https://www.gokosher.com/en/v75983"
T = {"": "Our kosher stays are also listed on {}.", "fr/": "Nos séjours casher sont aussi présentés sur {}.",
     "es/": "Nuestras estancias kosher también figuran en {}.", "he/": "החופשות הכשרות שלנו מופיעות גם באתר {}."}
ici = pathlib.Path(__file__).parent
for l, t in T.items():
    f = ici / l / "about/index.html"
    s = f.read_bytes().decode("utf-8")
    if URL not in s:
        i = s.index('<ul class="dk-suite">'); j = s.index("</ul></section>", i) + 5
        assert s.count('<ul class="dk-suite">') == 1
        a = f'<a href="{URL}" rel="noopener" style="text-decoration:underline"><bdi>goKosher</bdi></a>'
        f.write_bytes((s[:j] + f'<p class="fiche-note">{t.format(a)}</p>' + s[j:]).encode("utf-8"))
    m = ici / l / "about/index.md"
    s = m.read_bytes().decode("utf-8")
    if URL not in s:
        nl = "\r\n" if "\r\n" in s else "\n"
        k = s.index("/contact/)", s.rindex("/jewish-lyon-guide/)")) + 10
        m.write_bytes((s[:k] + nl * 2 + t.format(f"[goKosher]({URL})") + s[k:]).encode("utf-8"))
    print(l or "en", "ok")
