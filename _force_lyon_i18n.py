#!/usr/bin/env python3
"""Generateur idempotent des pages « visites de Lyon » au style « LV avec plus de force » (chantier Mishpacha 6, 10/12/2026).

Gabarit : _force_lyon_i18n.tpl.html (structure de la page francaise validee le 10/12, commit 92b4f86, avec des {{emplacements}}).
Textes  : _force_lyon_i18n.json (une entree par langue : fr, en, es, he). Les blocs repris des pages d'origine (title, description,
          canonical, og:*, JSON-LD, selecteur de langue, pied de page, aria-labels, formulaire de recherche) y sont geles.
Sortie  : fr/, (racine = en), es/, he/ + jewish-lyon-tours/index.html.

Usage :
  python _force_lyon_i18n.py                    ecrit les quatre pages
  python _force_lyon_i18n.py --out DIR          ecrit DIR/<langue>.html (rien dans le site)
  python _force_lyon_i18n.py --test-fr          rend le francais et le compare a la page validee (git show 92b4f86)
  python _force_lyon_i18n.py --verifie          rend deux fois, compare les empreintes sha256

Aucune dependance hors bibliotheque standard. N'analyse jamais les pages de sortie : tout vient du gabarit et du JSON.
"""
import argparse, difflib, hashlib, json, os, re, subprocess, sys, urllib.parse

ICI = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(ICI, '_force_lyon_i18n.tpl.html')
TXT = os.path.join(ICI, '_force_lyon_i18n.json')
WA_GUIDE = '33767711259'          # les visites de Lyon vont a la guide
BASE_VALIDEE = '92b4f86'          # commit de la page francaise validee
CHEMINS = {'fr': 'fr/jewish-lyon-tours/index.html', 'en': 'jewish-lyon-tours/index.html',
           'es': 'es/jewish-lyon-tours/index.html', 'he': 'he/jewish-lyon-tours/index.html'}
RE_SLOT = re.compile(r'\{\{(wa:)?(\w+)\}\}')


def lire(chemin):
    with open(chemin, encoding='utf-8', newline='') as f:
        return f.read()


def rendre(lang, textes=None, gabarit=None):
    textes = textes or json.loads(lire(TXT))
    t = textes[lang]
    s = gabarit if gabarit is not None else lire(TPL)
    # une balise dont l'emplacement est vide disparait avec sa ligne (og:locale absent de la page anglaise d'origine)
    for k, v in t.items():
        if v == '' and k == 'og_locale':
            s = re.sub(r'^[^\n]*\{\{%s\}\}[^\n]*\n' % k, '', s, flags=re.M)

    def sub(m):
        if m.group(1):
            return 'https://wa.me/%s?text=%s' % (WA_GUIDE, urllib.parse.quote(t['wa'][m.group(2)], safe=''))
        return t[m.group(2)]
    return RE_SLOT.sub(sub, s)


def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def page_validee():
    r = subprocess.run(['git', 'show', '%s:clients/mishpacha-tours/03-website/site-v5/fr/jewish-lyon-tours/index.html' % BASE_VALIDEE],
                       capture_output=True, cwd=ICI)
    return r.stdout.decode('utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out'); ap.add_argument('--test-fr', action='store_true'); ap.add_argument('--verifie', action='store_true')
    a = ap.parse_args()
    textes = json.loads(lire(TXT)); gab = lire(TPL)
    langues = [k for k in textes if not k.startswith('_')]
    if a.test_fr:
        ref = page_validee().replace('\r\n', '\n'); rendu = rendre('fr', textes, gab).replace('\r\n', '\n')
        d = list(difflib.unified_diff(ref.splitlines(), rendu.splitlines(), 'validee-92b4f86', 'rendu-fr', lineterm='', n=0))
        print('FR : %d ligne(s) de difference' % len([x for x in d if x[:1] in '+-' and x[:3] not in ('+++', '---')]))
        print('\n'.join(d)); return
    if a.verifie:
        h1 = {l: sha(rendre(l, textes, gab)) for l in langues}; h2 = {l: sha(rendre(l, textes, gab)) for l in langues}
        for l in langues: print(l, h1[l][:16], 'identique' if h1[l] == h2[l] else 'DIFFERENT')
        sys.exit(0 if h1 == h2 else 1)
    for l in langues:
        s = rendre(l, textes, gab)
        if a.out:
            os.makedirs(a.out, exist_ok=True); p = os.path.join(a.out, l + '.html')
        else:
            p = os.path.join(ICI, CHEMINS[l]); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(s)
        print(l, p, sha(s)[:16])


if __name__ == '__main__':
    main()
