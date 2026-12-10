# -*- coding: utf-8 -*-
"""Generateur du gabarit STATION « LV avec plus de force » (10/12/2026).

Usage : python _force_station.py <slug> [<slug> ...] [--out <dossier>] [--sans-surcharge]
  <slug>            courchevel, megeve, val-thorens, les-deux-alpes, les-menuires, chamonix, zermatt
  --out <dossier>   ecrit <dossier>/<slug>.html au lieu de fr/kosher-<slug>/index.html (test d'acceptation)
  --sans-surcharge  ignore les textes ecrits a la main du JSON (mode purement mecanique)

Source : TOUJOURS la page de l'ancien gabarit lue par `git show <source_commit>:<page>` (commit epingle dans le JSON), jamais
l'arbre de travail : le meme JSON donne donc le meme fichier a chaque passe (idempotent). Les donnees propres a chaque station
(photos, ordre des cartes, etiquette du H1, variante) vivent dans _force_station.json. Les TEXTES et FAITS viennent de la page d'origine.
Ne lance rien d'autre (jamais _zones, _kit_wp, _galerie_chalets, _contacts_bh_hebcal, _build_*)."""
import re, sys, os, json, glob, subprocess, html, urllib.parse
from bs4 import BeautifulSoup
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, '_force_station.json'), encoding='utf-8'))
REL = CFG['source_rel']
WA_ICON = '<svg aria-hidden="true"><use href="#wa"/></svg>'


# ----------------------------------------------------------------- utilitaires
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def src_of(slug):
    r = subprocess.run(['git', 'show', '%s:%s' % (CFG['source_commit'], REL.format(slug=slug))], capture_output=True, cwd=HERE)
    if r.returncode:
        raise SystemExit('git show a echoue pour %s : %s' % (slug, r.stderr.decode('utf8', 'replace')))
    return r.stdout.decode('utf8')


def inner(el):
    return el.decode_contents().strip()


def txt(el):
    return re.sub(r'\s+', ' ', el.get_text()).strip()


def lead_rest(li):
    """<li><b>Lead.</b> reste</li> -> (Lead sans point final, reste HTML)"""
    h = inner(li)
    m = re.match(r'<b>(.*?)</b>\s*(.*)$', h, re.S)
    if not m:
        return None, h
    return re.sub(r'[.:]\s*$', '', re.sub(r'\s+', ' ', BeautifulSoup(m.group(1), 'lxml').get_text()).strip()), m.group(2).strip()


def img_widths(key):
    ws = []
    for f in glob.glob(os.path.join(HERE, 'img', 'force', key + '-*.webp')):
        m = re.match(r'^' + re.escape(key) + r'-(\d+)\.webp$', os.path.basename(f))
        if m:
            ws.append(int(m.group(1)))
    if not ws:
        raise SystemExit('image absente : img/force/%s-*.webp' % key)
    return sorted(ws)


def img_dims(key):
    w = img_widths(key)[-1]
    with Image.open(os.path.join(HERE, 'img', 'force', '%s-%d.webp' % (key, w))) as im:
        return im.size


def rng(key, only=None):
    return ', '.join('/img/force/%s-%d.webp %dw' % (key, w, w) for w in img_widths(key) if not only or w in only)


def pick(key, near):
    ws = img_widths(key)
    le = [w for w in ws if w <= near]
    return le[-1] if le else ws[0]


# ----------------------------------------------------------------- lecture de l'ancienne page
def lire(slug, src):
    d = {}
    if 'class="ms-b"' in src[:src.index('<body') + 200]:
        raise SystemExit('%s : la source est deja au gabarit force ; mettre un commit plus ancien dans source_commit' % slug)
    d['head'] = src[: src.index('<body')]
    bm = re.search(r'<body[^>]*data-wa-sujet="([^"]*)"', src)
    d['sujet'] = bm.group(1)
    d['sprite'] = re.search(r'<body[^>]*>\s*(<svg.*?</svg>)', src, re.S).group(1)
    d['entete'] = re.search(r'(<script>try\{if\(!sessionStorage.getItem\("wpEntete"\).*?)<!--/MT-ENTETE-->', src, re.S).group(1).replace(' data-fond="photo"', '') + '<!--/MT-ENTETE-->'
    d['pied'] = re.search(r'<footer class="pied">.*?</footer>', src, re.S).group(0)
    main = re.search(r'<main>(.*)</main>', src, re.S).group(1)
    S = BeautifulSoup(main, 'lxml')
    hero = S.select_one('section.hero')
    h1 = hero.find('h1')
    it = h1.find('i')
    d['h1_sous'] = txt(it) if it else ''
    if it:
        it.extract()
    d['h1'] = re.sub(r'\s+', ' ', h1.get_text()).strip().rstrip(',')
    d['mf'] = txt(S.select_one('.mf-phrase'))
    lead = S.select_one('section.lead-intro')
    # phrases d'introduction (apres le manifeste)
    paras = []
    mfdiv = lead.select_one('.mf')
    for p in lead.find_all('p'):
        if mfdiv and mfdiv in p.parents:
            continue
        paras.append(txt(p))
    d['lead_p'] = paras
    d['bn_intro'] = txt(S.select_one('.bn-intro p')) if S.select_one('.bn-intro p') else ''
    d['hero_sous'] = txt(S.select_one('p.hero-sous')) if S.select_one('p.hero-sous') else ''
    # cartes chalet (kwp-carte)
    cards = []
    for a in S.select('article.kwp-carte'):
        c = {}
        c['h3'] = txt(a.find('h3'))
        c['href'] = a.find('h3').find('a')['href']
        c['chiffres'] = [(txt(li.find('b')), re.sub(r'\s+', ' ', li.find('span').get_text().replace(li.find('b').get_text(), '', 1)).strip()) for li in a.select('ul.kwp-chiffres li')]
        pr = a.select_one('.kwp-prix')
        c['prix_txt'] = txt(pr)
        c['prix_tpl'] = pr.get('data-prix-tpl', '')
        m = re.search(r'([\d][\d  .]*)\s*€', c['prix_txt'])
        c['prix_num'] = int(re.sub(r'\D', '', m.group(1))) if m else None
        c['alt'] = a.select_one('.kwp-photo img').get('alt', '')
        cta = a.select_one('.kwp-pied a.btn-noir')
        c['cta_href'] = cta['href'] if cta else ''
        cards.append(c)
    d['cards'] = cards
    # chalets « les plus proches » (liste mini)
    mini = []
    for a in S.select('section.kwp-mini a.kwp-v'):
        b = a.find('b')
        sp = a.find('span')
        rest = sp.get_text().replace(b.get_text(), '', 1).strip()
        mini.append({'href': a['href'], 'nom': txt(b), 'faits': rest})
    d['mini'] = mini
    d['mini_h2'] = txt(S.select_one('section.kwp-mini h2')) if S.select_one('section.kwp-mini h2') else ''
    tous = S.select_one('.l3-tous a')
    d['mini_tous'] = (tous['href'], txt(tous)) if tous else None
    d['kwp_h2'] = ''
    k = S.select_one('section.kwp-noir h2')
    if k:
        d['kwp_h2'] = txt(k)
    # ce que nous organisons
    conseils = [s for s in S.select('section.conseils') if s.find('h2') and txt(s.find('h2')).startswith('Ce que nous organisons')][0]
    d['org_h2'] = txt(conseils.find('h2'))
    d['org'] = [lead_rest(li) for li in conseils.select('ul.dk-cartes > li')]
    g = conseils.select('.dk-garanties .dk-g-ligne')
    d['garanties'] = [inner(x) for x in g]
    d['garanties_txt'] = [txt(x) for x in g]
    cach = conseils.select_one('.cach')
    d['cach_or'] = re.sub(r'\s+', ' ', cach.select_one('.cach-or').get_text(' ')).strip() if cach and cach.select_one('.cach-or') else ''
    d['cach_p'] = txt(cach.select_one('.cach-p')) if cach and cach.select_one('.cach-p') else ''
    tail = [p for p in conseils.find_all('p', recursive=False) if not p.get('class')]
    d['org_liens'] = [(a['href'], txt(a)) for p in tail for a in p.find_all('a')]
    d['org_tail_html'] = [inner(p) for p in tail]
    # sections beige « Casher a X » et « Se rendre » + sections conseils annexes
    beiges = S.select('div.beige')
    d['casher'] = None
    d['rendre'] = None
    for b in beiges:
        h2 = b.find('h2')
        t = txt(h2)
        wrap = b.find('div', class_='wrap')
        items = []
        intro = []
        for ch in wrap.children:
            if getattr(ch, 'name', None) == 'p' and not ch.find_parent('ul'):
                intro.append(inner(ch))
        lis = [lead_rest(li) for li in wrap.select('ul > li')]
        rec = {'h2': t, 'intro': intro, 'lis': lis}
        if t.startswith('Casher'):
            d['casher'] = rec
        elif t.startswith('Se rendre'):
            d['rendre'] = rec
    d['extras'] = []
    for s in S.select('section.conseils'):
        h2 = s.find('h2')
        if not h2:
            continue
        t = txt(h2)
        if t.startswith('Ce que nous organisons') or 'dk-note' in (s.get('class') or []) or s.get('id') == 'voisines' or t.startswith('Pour aller plus loin') or t.startswith('Stations voisines'):
            continue
        d['extras'].append({'h2': t, 'lis': [lead_rest(li) for li in s.select('ul.dk-cartes > li')]})
    notes = S.select('section.dk-note')
    d['dk_note'] = []
    d['notes'] = []
    for nt in notes:
        h2n = txt(nt.find('h2')) if nt.find('h2') else ''
        ps_ = [inner(p) for p in nt.find_all('p')]
        if not d['dk_note'] and h2n.startswith('Minyan'):
            d['dk_note'] = ps_
        else:
            d['notes'].append((h2n, ps_))
    lo = S.select_one('section.lead-offre')
    d['lead_offre'] = None
    if lo:
        d['lead_offre'] = (txt(lo.find('h2')), [(txt(f.find('b')), re.sub(r'\s+', ' ', f.find('figcaption').get_text().replace(f.find('b').get_text(), '', 1)).strip()) for f in lo.select('figure') if f.find('figcaption') and f.find('b')])
    # Chabbat
    scr = re.search(r'latitude=([\d.]+)&longitude=([\d.\-]+)&tzid=([\w/]+)', main)
    d['geo'] = scr.groups()
    d['sh_ville'] = txt(S.select_one('.sh-ville'))
    # etapes
    d['etapes'] = [(txt(li.find('h3')), inner(li.find('p'))) for li in S.select('section.etapes ol > li')]
    cta = S.select_one('.cta-etapes a.btn-noir')
    d['wa_main'] = cta['href']
    # carte
    osm = S.select_one('.carte-osm')
    pts = json.loads(html.unescape(osm['data-points']))
    d['osm'] = pts[0]
    d['carte_titre'] = txt(S.select_one('.carte-titre'))
    cn = S.select_one('.carte-note')
    d['carte_note'] = inner(cn) if cn else ''
    # minyan beth habad
    mb = S.select_one('section.minyan-bh')
    ps = [p for p in mb.select('.minyan-corps > p') if not p.get('class')]
    d['mb_minyan'] = inner(ps[0])
    d['mb_repas'] = inner(ps[1])
    was = mb.select('a.btn-noir')
    d['wa_minyan'] = was[0]['href']
    d['wa_repas'] = was[1]['href']
    d['mb_btn'] = [re.sub(r'^Repas casher livrés', 'Repas livrés', re.sub(r'\s*sur WhatsApp\s*$', '', txt(a))) for a in was]
    # FAQ
    d['faq'] = [(txt(x.find('summary')), inner(x.find('p'))) for x in S.select('section.faq details')]
    # final
    lf = S.select_one('section.lead-final')
    d['final_h2'] = re.sub(r'\s*\.\s*$', '', txt(lf.find('h2')))
    d['final_p'] = inner(lf.select_one('.lead-final-tete div p'))
    d['final_small'] = inner(lf.find('small'))
    d['final_lieu'] = lf.select_one('input[name=lieu]')['value']
    d['final_ph'] = [i.get('placeholder', '') for i in lf.select('input[type=number]')]
    # voisines et aller plus loin
    def liens(sec):
        return [(a['href'], inner(a)) for a in sec.select('ul.dk-suite a')]
    d['voisines'] = liens(S.select_one('#voisines'))
    plus = [s for s in S.select('section.conseils') if s.find('h2') and txt(s.find('h2')).startswith('Pour aller plus loin')][0]
    d['plus'] = liens(plus)
    mf_ = re.search(r'class="wa-flottant" href="([^"]+)"', src)
    d['wa_float'] = mf_.group(1) if mf_ else None
    d['main_links'] = [(a['href'], txt(a)) for a in S.find_all('a', href=True)]
    return d


# ----------------------------------------------------------------- <head>
def build_head(d, cfg, slug):
    head = d['head']
    head = re.sub(r'<link rel="preload"[^>]*>\s*', '', head)
    head = re.sub(r'<link rel="stylesheet" href="/(styles|valora|valora-clair|valora-alterne|lv|wp-v3)\.css">\s*', '', head)
    head = re.sub(r'<!--KIT-WP:vt-->.*?<!--/KIT-WP:vt-->\s*', '', head, flags=re.S)
    head = re.sub(r'<!--CHARTE-LV-->.*?<!--/CHARTE-LV-->\s*', '', head, flags=re.S)
    head = head.replace('<link rel="stylesheet" href="/entete.css?v=1611">', '')
    head = head.replace('<script src="/js/entete.js?v=1611" defer></script>', '')
    head = head.replace('</head>', '')
    h = cfg['hero']
    wm = img_widths(h['m'])
    wd = img_widths(h['d'])
    pre = ('<link rel="preload" as="image" media="(max-width:899.98px)" href="/img/force/%s-%d.webp" imagesrcset="%s" imagesizes="100vw" fetchpriority="high">\n'
           '<link rel="preload" as="image" media="(min-width:900px)" href="/img/force/%s-%d.webp" imagesrcset="%s" imagesizes="100vw" fetchpriority="high">') % (
        h['m'], pick(h['m'], 720), rng(h['m']), h['d'], pick(h['d'], 1600), rng(h['d']))
    head = head.rstrip() + '''
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500&family=Suez+One&display=swap">
<link rel="stylesheet" href="/entete.css?v=1611">
<link rel="stylesheet" href="/css/maquette-station-0812.css?v=3">
<link rel="stylesheet" href="/css/force-1012.css?v=1">
<script src="/js/entete.js?v=1611" defer></script>
%s
</head>
''' % pre
    assert 'valora' not in head and 'lv.css' not in head and 'wp-v3' not in head
    return head


# ----------------------------------------------------------------- blocs
def prix_ligne(d, cfg):
    """Prix du premier ecran : le plus bas des prix connus des cartes ; sinon devis ecrit (jamais de prix d'un chalet etranger a la station)."""
    cs = [c for c in d['cards'] if c['prix_num']] if cfg['variante'] == 'chalets' else []
    if not cs:
        return None
    c = min(cs, key=lambda x: x['prix_num'])
    nom = re.match(r'Chalet ([^,]+)', c['h3']).group(1)
    pers = [b + ' ' + t for b, t in c['chiffres'] if re.search(r'personnes|familles', t)]
    pers = pers[0] if pers else ''
    pers = pers[:1].lower() + pers[1:] if pers.startswith('Jusqu') else pers
    return {'prix': c['prix_txt'].replace('À partir de ', '').replace(' la semaine', '').strip(), 'nom': nom, 'pers': pers}


def desc_carte(c, ov):
    if ov and 'desc' in ov:
        return ov['desc']
    rest = [(b, t) for b, t in c['chiffres'] if not re.search(r'personnes|familles', t) and not re.search(r'chambre|suite', t)]
    parts = []
    for b, t in rest:
        parts.append((b + ' ' + t).strip())
    return '. '.join(parts) + '.'


def meta_carte(c, ov):
    if ov and 'meta' in ov:
        return ov['meta']
    pr = [b + ' ' + t for b, t in c['chiffres'] if re.search(r'chambre|suite', t)]
    ps = [b + ' ' + t for b, t in c['chiffres'] if re.search(r'personnes|familles', t)]
    m = (pr[:1] + ps[:1]) or [b + ' ' + t for b, t in c['chiffres'][:2]]
    return m


def carte_html(i, n, c, ov, chal, plan, pleine, variante):
    cls = 'lm-carte'
    if i == 0:
        cls += ' lm-carte--phare'
    if pleine:
        cls += ' lm-carte--pleine'
    meta = meta_carte(c, ov)
    meta_h = ' '.join('<span>%s</span>' % esc_keep(m) for m in meta if m)
    # photo
    key = chal['img']
    ws = img_widths(key)
    W, H = img_dims(key)
    sz_m = '100vw' if (i == 0 or pleine) else '50vw'
    sizes = '(min-width:1000px) 373px, (min-width:700px) 46vw, ' + sz_m
    if pleine and chal.get('img_pleine'):
        k2 = chal['img_pleine']
        W2, H2 = img_dims(k2)
        img = ('<picture><source media="(min-width:700px)" srcset="%s" sizes="%s">'
               '<img src="/img/force/%s-%d.webp" srcset="%s" sizes="100vw" alt="%s" width="%d" height="%d" loading="lazy"></picture>') % (
            rng(key), '(min-width:1000px) 373px, 46vw', k2, pick(k2, 960), rng(k2), esc(chal['alt']), W2, H2)
    else:
        img = '<img src="/img/force/%s-%d.webp" srcset="%s" sizes="%s" alt="%s" width="%d" height="%d" loading="lazy">' % (
            key, pick(key, 720), rng(key), sizes, esc(chal['alt']), W, H)
    # bas
    if c.get('prix_txt') is not None and variante == 'chalets':
        if c['prix_num']:
            prix = '<p class="lm-prix" data-prix-tpl=\'Dès {tok} € la semaine\'><b>Dès %s</b> la semaine</p>' % c['prix_txt'].replace('À partir de ', '').replace(' la semaine', '').strip()
            tok = re.search(r'\{(\w+)\}', c['prix_tpl'])
            prix = prix.replace('{tok}', '{%s}' % tok.group(1)) if tok else prix.replace('{tok}', '')
        else:
            tok = re.search(r'\{(\w+)\}', c['prix_tpl'])
            prix = '<p class="lm-prix lm-prix--demande" data-prix-tpl="Dès {%s} € la semaine">%s</p>' % (tok.group(1) if tok else '', esc(c['prix_txt']))
        bas = prix + '<a class="%s" href="%s">Vérifier mes dates</a>' % ('lm-btn' if i == 0 else 'lm-lien', c.get('cta_href') or plan)
    else:
        bas = '<a class="%s" href="%s">%s</a>' % ('lm-btn' if i == 0 else 'lm-lien', c['href_cta'], c.get('cta', 'Voir le chalet'))
    return ('<article class="%s">\n<div class="lm-carte-photo">%s</div>\n'
            '<div class="lm-carte-corps">%s<h3><a href="%s">%s</a></h3><p class="lm-desc">%s</p></div>\n'
            '<div class="lm-carte-bas">%s</div>\n</article>') % (cls, img, ('<p class="lm-meta">%s</p>' % meta_h) if meta_h else '', c['href'], esc_keep(c['h3']), desc_carte(c, ov), bas)


def esc_keep(s):
    """echappe & < > seulement (les apostrophes et guillemets typographiques restent tels quels)"""
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def cacher_li(d, ov):
    if ov:
        return ov
    cor = d['cach_or']
    h3 = re.split(r',\s*', cor)[0] if cor else 'Cacher'
    parts = []
    g0 = d['garanties_txt'][0] if d['garanties_txt'] else ''
    if g0:
        parts.append(g0)
    if 'Lahiany' not in g0 and 'Lahiany' in cor:
        parts.append('Certifié par le Beth Habad de Grenoble‑Alpes, Rav Yehia Lahiany.')
    if d['cach_p']:
        parts.append(d['cach_p'] + '.' if not d['cach_p'].endswith('.') else d['cach_p'])
    return {'h3': h3, 'p': ' '.join(parts)}


def preuves(d, cfg, over):
    """liste lm-preuves : (h3, p) ; fusion Chabbat + fetes ; l'item cacher est insere avant le dernier item"""
    org = list(d['org'])
    skip = set(cfg.get('offre_items', [])) if cfg['variante'] == 'services' else set()
    out = []
    i = 0
    while i < len(org):
        lead, rest = org[i]
        if i in skip:
            i += 1
            continue
        if lead and lead.startswith(('Shabbat', 'Chabbat')) and i + 1 < len(org) and org[i + 1][0] and org[i + 1][0].startswith('Les fêtes') and (i + 1) not in skip:
            out.append(('Chabbat et fêtes, préparés', rest + ' ' + org[i + 1][1]))
            i += 2
            continue
        out.append((lead, rest))
        i += 1
    return out


def noir_html(d, cfg, over, geo_ville):
    items = over.get('compris') if over else None
    pv = items if items else preuves(d, cfg, over)
    cach = cacher_li(d, over.get('cacher') if over else None)
    lis, plus = [], []
    for k, (h, p) in enumerate(pv):
        if k == len(pv) - 1:
            lis.append('<li class="ms-cacher"><div class="ms-cacher-l"><img src="/img/logo-bh-or-300.webp" alt="Beth Habad Grenoble-Alpes" width="300" height="240" loading="lazy"><div><h3>%s</h3><p>%s</p></div></div></li>' % (esc_keep(cach['h3']), cach['p']))
        li = '<li><h3>%s</h3><p>%s</p></li>' % (esc_keep(h), p)
        (plus if re.search(r'minyan|devis', h, re.I) else lis).append(li)
    return '\n'.join(lis), plus


def js_block(d, cfg):
    q = d['geo']
    nav_ids = cfg['nav_ids']
    ville = cfg.get('ville_a') or d['sh_ville']
    return r'''<script>
(function(){
var D=document;
if(matchMedia('(min-width:900px)').matches)D.querySelectorAll('.pied details,.ms-auto,.lm-plus').forEach(function(d){d.open=true});
/* barre du bas : visible quand le bouton du premier ecran sort de la vue */
var cta=D.getElementById('hero-cta'),barre=D.getElementById('barre');
if(cta&&barre&&'IntersectionObserver' in window){new IntersectionObserver(function(e){barre.classList.toggle('on',!e[0].isIntersecting&&e[0].boundingClientRect.top<0)},{threshold:0}).observe(cta)}else if(barre){barre.classList.add('on')}
/* repere de la page */
var liens={};D.querySelectorAll('.lm-nav a').forEach(function(a){liens[a.dataset.s]=a});
var ids=[@@IDS@@];
function maj(){var best=null,y=innerHeight*0.35;ids.forEach(function(id){var s=D.getElementById(id);if(!s||!s.getClientRects().length)return;if(s.getBoundingClientRect().top<=y)best=id});Object.keys(liens).forEach(function(k){if(k===best)liens[k].setAttribute('aria-current','true');else liens[k].removeAttribute('aria-current')})}
addEventListener('scroll',maj,{passive:true});addEventListener('resize',maj);maj();
/* Chabbat de la semaine (Hebcal, coordonnees de la station) */
var B=D.getElementById('chabbat'),T=D.getElementById('ch-t'),H=D.getElementById('ch-h');
if(B){
var Z='@@TZ@@',U='https://www.hebcal.com/shabbat?cfg=json&latitude=@@LAT@@&longitude=@@LON@@&tzid=@@TZ@@&M=on&lg=fr';
var f=function(s){return new Date(s).toLocaleTimeString('fr-FR',{hour:'2-digit',minute:'2-digit',timeZone:Z})};
var dd=function(s){return new Date(s).toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',timeZone:Z})};
var lire=function(d){var it=d.items||[];return{c:it.find(function(i){return i.category==='candles'}),h:it.find(function(i){return i.category==='havdalah'}),p:it.find(function(i){return i.category==='parashat'})}};
var rendre=function(x,etat){
 var nm=x.p?x.p.title.replace(/^\S+\s+/,'').replace(/[<>&]/g,''):'';
 T.textContent='Chabbat'+(nm?' '+nm:'')+' @@VILLE@@';
 if(etat==='pendant'){H.textContent='Chabbat Chalom. Nous répondons aux messages après la havdala.';return}
 var h='';
 if(x.c)h+='<i class="ms-ch-i">Bougies <b>'+f(x.c.date)+'</b> <span>'+dd(x.c.date)+'</span></i>';
 if(x.h)h+='<i class="ms-ch-i">Havdala <b>'+f(x.h.date)+'</b> <span>'+dd(x.h.date)+'</span></i>';
 H.innerHTML=h;
};
fetch(U).then(function(r){return r.json()}).then(function(d){
 var x=lire(d);if(!x.c&&!x.h){B.hidden=true;return}
 var t=new Date();
 if(x.c&&x.h&&t>=new Date(x.h.date)){var j=new Date(t.getTime()+864e5).toLocaleDateString('sv-SE',{timeZone:Z});return fetch(U+'&dt='+j).then(function(r){return r.json()}).then(function(d2){var y=lire(d2);rendre(y.c||y.h?y:x,'apres')})}
 rendre(x,x.c&&x.h&&t>=new Date(x.c.date)?'pendant':'avant');
}).catch(function(){B.hidden=true});
}
})();
</script>
'''.replace('@@IDS@@', ','.join("'%s'" % i for i in nav_ids)).replace('@@TZ@@', q[2]).replace('@@LAT@@', q[0]).replace('@@LON@@', q[1]).replace('@@VILLE@@', ville.replace("'", "\\'"))


def p_pairs(lis):
    out = []
    for lead, rest in lis:
        if not lead and not re.sub(r'<[^>]+>|\s', '', rest):
            continue  # <li> vide dans la source (ex. Zermatt « Minyan et Shabbat. » sans texte), ecarte
        if lead:
            out.append('<p><b>%s.</b>%s</p>' % (esc_keep(lead), (' ' + rest) if rest else ''))
        else:
            out.append('<p>%s</p>' % rest)
    return out


# ----------------------------------------------------------------- page
def page(slug, use_over=True):
    cfg = CFG['stations'][slug]
    over = cfg.get('surcharge', {}) if use_over else {}
    src = src_of(slug)
    d = lire(slug, src)
    ville_a = cfg.get('ville_a') or d['sh_ville']  # « à Courchevel », « aux Deux Alpes »...
    head = build_head(d, cfg, slug)
    h = cfg['hero']
    pl = prix_ligne(d, cfg)
    plan = '/fr/plan-your-trip/?i=a&amp;lieu=%s&amp;voyage=Ski%%20holiday%%20with%%20a%%20chalet' % urllib.parse.quote(d['final_lieu'])
    plan_srv = '/fr/plan-your-trip/?i=a&amp;lieu=%s' % urllib.parse.quote(d['final_lieu'])
    wa = d['wa_main']
    saison = cfg.get('saison')
    note = 'Strictement casher, cacher lamehadrin · Chomer Chabbat. %sRéponse dans la journée, jamais pendant Chabbat.' % ((saison + ' ') if saison else '')
    # ---- hero
    Wd, Hd = img_dims(h['d'])
    Wm, Hm = img_dims(h['m'])
    sup = {c.strip() for c in over.get('hero_sous', [])} if over else set()
    if pl:
        prixligne = '<p class="lm-prixligne"><b>Dès %s</b><span>la semaine · chalet %s%s</span></p>' % (pl['prix'], esc_keep(pl['nom']), (', ' + pl['pers']) if pl['pers'] else '')
        barre = '<span>%s, dès</span><b>%s</b>' % (esc_keep(pl['nom']), pl['prix'])
    else:
        prixligne = '<p class="lm-prixligne"><b>Devis écrit</b><span>le jour même · prix selon vos dates, votre groupe et le menu</span></p>'
        barre = '<span>Devis écrit</span><b>le jour même</b>'
    hero = '''<section class="lm-hero">
<div class="lm-hero-photo"><picture><source media="(min-width:900px)" srcset="%s" sizes="100vw" width="%d" height="%d"><img src="/img/force/%s-%d.webp" srcset="%s" sizes="100vw" alt="%s" width="%d" height="%d" fetchpriority="high"></picture>
<div class="lm-hero-titre">
<p class="lm-etiq">%s</p>
<h1 class="lm-h1">%s</h1>
</div>
</div>
<div class="lm-hero-texte">
<p class="lm-h1-sous">%s</p>
%s
<div class="lm-hero-actions">
<a class="lm-btn" id="hero-cta" href="%s" rel="noopener">%sÉcrire sur WhatsApp</a>
<a class="lm-lien" href="#%s">%s</a>
</div>
<p class="lm-note">%s</p>
</div>
</section>''' % (rng(h['d']), Wd, Hd, h['m'], pick(h['m'], 720), rng(h['m']), esc(h['alt']), Wm, Hm,
                 esc_keep(cfg['etiq']), ' '.join('<span>%s</span>' % esc_keep(x) for x in cfg.get('h1_lignes') or split_h1(d['h1'])),
                 d['mf'], prixligne, wa, WA_ICON, cfg['nav_ids'][0], cfg['hero_lien'], note)
    # ---- bloc chalets / offre
    chal = CFG['chalets']
    cards_html = ''
    if cfg['variante'] == 'chalets':
        cards = []
        for i, (c, spec) in enumerate(zip(d['cards'], cfg['cartes'])):
            assert spec['chalet'] in chal, spec['chalet']
            cards.append((c, spec))
        n = len(cards)
        reste = n - 1
        out = []
        for i, (c, spec) in enumerate(cards):
            pleine = (i == n - 1 and i > 0 and reste % 2 == 1)
            out.append(carte_html(i, n, c, spec, chal[spec['chalet']], plan, pleine, 'chalets'))
        sous = cfg.get('chalets_sous', 'Chaque chalet est privé, avec chef ou repas livrés. Les prix sont à la semaine.')
        h2 = over.get('chalets_h2') or d['kwp_h2']
        bloc = '''<section class="lm-corps lm-bloc" id="chalets" aria-labelledby="t-chalets">
<h2 class="lm-h2" id="t-chalets">%s</h2>
<p class="lm-sous">%s</p>
<div class="lm-liste ms-chalets">
%s
</div>
</section>''' % (esc_keep(h2), sous, '\n'.join(out))
    elif cfg['variante'] == 'proches':
        minis = {m['href']: m for m in d['mini']}
        out = []
        for i, spec in enumerate(cfg['cartes']):
            m = minis[spec['href']]
            nom = m['nom'].replace(' · ', ', ')
            faits = [x.strip() for x in m['faits'].split('·')]
            c = {'h3': nom, 'href': m['href'], 'chiffres': [], 'prix_txt': None, 'prix_num': None, 'href_cta': m['href'], 'cta': 'Voir le chalet'}
            ov = {'meta': faits[:1], 'desc': (' · '.join(faits[1:]) or faits[0]).capitalize() + '.' if len(faits) > 1 else ''}
            n = len(cfg['cartes'])
            out.append(carte_html(i, n, c, ov, chal[spec['chalet']], plan, False, 'proches'))
        tous = d['mini_tous']
        bloc = '''<section class="lm-corps lm-bloc" id="chalets" aria-labelledby="t-chalets">
<h2 class="lm-h2" id="t-chalets">%s</h2>
<p class="lm-sous">%s</p>
<div class="lm-liste ms-chalets">
%s
</div>
<p class="lm-suite"><a class="lm-lien" href="%s">%s</a></p>
</section>''' % (esc_keep(d['mini_h2']), cfg['chalets_sous'], '\n'.join(out), tous[0], esc_keep(tous[1]))
    else:  # services : l'offre d'abord, les chalets en bande secondaire
        out = []
        for i, spec in enumerate(cfg['offre']):
            lead, rest = d['org'][spec['item']]
            c = {'h3': spec.get('titre', lead), 'href': plan_srv, 'chiffres': [], 'prix_txt': None, 'prix_num': None, 'href_cta': plan_srv, 'cta': 'Demander un devis'}
            ov = {'meta': [spec['meta']], 'desc': rest}
            n = len(cfg['offre'])
            html_c = carte_html(i, n, c, ov, chal[spec['chalet']], plan, False, 'services')
            html_c = html_c.replace('class="lm-carte', 'class="lm-carte lm-carte--offre', 1)
            out.append(html_c)
        bloc = '''<section class="lm-corps lm-bloc" id="offre" aria-labelledby="t-chalets">
<h2 class="lm-h2" id="t-chalets">%s</h2>
<p class="lm-sous">%s</p>
<div class="lm-liste ms-chalets">
%s
</div>
</section>''' % (esc_keep(cfg['offre_h2']), cfg['offre_sous'], '\n'.join(out))
    # ---- pont + noir
    pk = cfg['pont']
    Wp, Hp = img_dims(pk['m'])
    Wpd, Hpd = img_dims(pk['d'])
    pont = ('<figure class="lm-pont"><picture><source media="(min-width:900px)" srcset="%s" sizes="100vw" width="%d" height="%d">'
            '<img src="/img/force/%s-%d.webp" srcset="%s" sizes="100vw" alt="%s" width="%d" height="%d" loading="lazy"></picture></figure>') % (
        rng(pk['d']), Wpd, Hpd, pk['m'], pick(pk['m'], 960), rng(pk['m']), esc(pk['alt']), Wp, Hp)
    noir_lis, noir_plus = noir_html(d, cfg, over, ville_a)
    noir_plus_html = ('<details class="lm-plus" open><summary>%s</summary><ul class="lm-preuves">\n%s\n</ul></details>' % (cfg.get('plus_titre', 'Minyan et devis écrit'), '\n'.join(noir_plus))) if noir_plus else ''
    # ---- etapes
    et = '\n'.join('<li><div><b>%s</b><p>%s</p></div></li>' % (esc_keep(t), p) for t, p in d['etapes'])
    # ---- guide replie
    det = []
    en_bref = [x for x in ([d['hero_sous'] or d['bn_intro']] + d['lead_p']) if x]
    if cfg.get('en_bref', True) and en_bref:
        det.append('<details><summary>%s</summary><div class="ms-pli">\n%s\n</div></details>' % (esc_keep(cfg['en_bref_titre']), '\n'.join('<p>%s</p>' % esc_keep(x) for x in en_bref)))
    cs = d['casher']
    ps = ['<p>%s</p>' % (('Sources : ' + x) if x.lstrip().startswith('<a ') and len(re.sub(r'<[^>]+>', '', x)) < 80 else x) for x in cs['intro'] if re.sub(r'<[^>]+>|\s', '', x)] + p_pairs(cs['lis'])
    ps += ['<p>%s</p>' % x for x in cfg.get('sources_p', [])]
    det.append('<details><summary>Le casher %s</summary><div class="ms-pli">\n%s\n</div></details>' % (esc_keep(re.sub(r'^Casher ', '', cs['h2'])), '\n'.join(ps)))
    for ex in d['extras']:
        det.append('<details><summary>%s</summary><div class="ms-pli">\n%s\n</div></details>' % (esc_keep(ex['h2']), '\n'.join(p_pairs(ex['lis']))))
    for h2n, ps_ in d['notes']:
        det.append('<details><summary>%s</summary><div class="ms-pli">\n%s\n</div></details>' % (esc_keep(h2n), '\n'.join('<p>%s</p>' % x for x in ps_)))
    if d['lead_offre'] and d['lead_offre'][1]:
        det.append('<details><summary>%s</summary><div class="ms-pli">\n%s\n</div></details>' % (esc_keep(d['lead_offre'][0]), '\n'.join('<p><b>%s.</b> %s</p>' % (esc_keep(b), esc_keep(t)) for b, t in d['lead_offre'][1])))
    mb = d['dk_note'] + [d['mb_minyan'], d['mb_repas']]
    det.append('<details><summary>Minyan et repas livrés avec le Beth Habad</summary><div class="ms-pli">\n%s\n<div class="ms-actions"><a class="lm-btn lm-btn--ligne" href="%s" rel="noopener">%s%s</a><a class="lm-btn lm-btn--ligne" href="%s" rel="noopener">%s%s</a></div>\n</div></details>' % (
        '\n'.join('<p>%s</p>' % x for x in mb), d['wa_minyan'], WA_ICON, esc_keep(d['mb_btn'][0]), d['wa_repas'], WA_ICON, esc_keep(d['mb_btn'][1])))
    rd = d['rendre']
    q = urllib.parse.quote(d['osm']['a'] + ', ' + cfg.get('pays', 'France'), safe='')
    carte_p = '<p><b>%s.</b> %s : <a href="https://www.google.com/maps/search/?api=1&amp;query=%s" rel="noopener">voir sur la carte</a>%s</p>' % (
        esc_keep(d['carte_titre']), esc_keep(d['osm']['a']), q, ('. ' + d['carte_note']) if d['carte_note'] else '.')
    det.append('<details><summary>%s</summary><div class="ms-pli">\n%s\n%s\n</div></details>' % (esc_keep(rd['h2'].replace('Se rendre', 'Se rendre')), '\n'.join(p_pairs(rd['lis'])), carte_p))
    guide = '\n'.join(det)
    faq = '\n'.join('<details><summary>%s</summary><p>%s</p></details>' % (esc_keep(q_), a) for q_, a in d['faq'])
    # ---- final
    ph = d['final_ph']
    final = '''<div class="lm-bande">
<section class="lm-corps lm-bloc" id="book" aria-labelledby="t-fin">
<div class="ms-final">
<div class="ms-final-t"><h2 class="lm-h2" id="t-fin">%s</h2><p class="lm-sous">%s</p></div>
<div class="ms-final-f">
<form class="ms-form" action="/fr/plan-your-trip/" method="get"><input type="hidden" name="i" value="a"><input type="hidden" name="lieu" value="%s">
<label>Arrivée<input name="arrivee" type="date"></label><label>Départ<input name="depart" type="date"></label>
<label>Adultes<input name="adultes" type="number" inputmode="numeric" min="1" max="99" placeholder="%s"></label><label>Enfants<input name="enfants" type="number" inputmode="numeric" min="0" max="99" placeholder="%s"></label>
<button class="lm-btn" type="submit">Continuer ma demande</button>
<small>%s</small>
</form>
<div class="ms-final-wa"><a class="lm-btn lm-btn--ligne" href="%s" rel="noopener">%sOu écrire sur WhatsApp</a></div>
</div>
</div>
</section>
</div>''' % (esc_keep(d['final_h2']), d['final_p'], esc(d['final_lieu']), ph[0], ph[1], d['final_small'], wa, WA_ICON)
    # ---- autour
    def a_list(ls):
        return ''.join('<a href="%s">%s</a>' % (h_, t[:1].upper() + t[1:]) for h_, t in ls)
    plus = [x for x in d['plus'] if x[0] != '/fr/alps/'] + [x for x in d['org_liens'] if x[0] not in {y[0] for y in d['plus']}] + [x for x in d['plus'] if x[0] == '/fr/alps/']
    details_extra = ''
    if cfg['variante'] in ('proches', 'services'):
        shown = {s['href'] for s in cfg.get('cartes', [])}
        rest = [m for m in d['mini'] if m['href'] not in shown]
        tous = d['mini_tous']
        links = ''.join('<a href="%s">%s<span> · %s</span></a>' % (m['href'], esc_keep(m['nom']), esc_keep(m['faits'])) for m in rest) + '<a href="%s">%s</a>' % (tous[0], esc_keep(tous[1]))
        details_extra = '<details class="ms-auto"><summary>%s</summary><div class="lm-liens">\n%s\n</div></details>\n' % (esc_keep(cfg.get('mini_titre', d['mini_h2'])), links)
    autour = '''<section class="lm-corps lm-bloc" id="autour" aria-label="Autour %s">
<div class="lm-deux lm-faq">
%s<details class="ms-auto"><summary>Stations voisines</summary><div class="lm-liens">
%s
</div></details>
<details class="ms-auto"><summary>Pour aller plus loin</summary><div class="lm-liens">
%s
</div></details>
</div>
</section>''' % (esc_keep(cfg.get('autour_de') or ('de ' + cfg['ville'])), details_extra, a_list(d['voisines']), a_list(plus) + '<!--PLUS-EXTRA-->')
    nav = ''.join('<li><a href="#%s" data-s="%s">%s</a></li>' % (i, i, l) for i, l in zip(cfg['nav_ids'], cfg['nav_labels']))
    s_pre = '<section class="lm-corps lm-bloc" id="chabbat-ancre"></section>' if False else ''
    chab = '<div class="ms-chabbat" id="chabbat"><p class="ms-chabbat-t" id="ch-t">Chabbat %s</p><p class="ms-chabbat-h" id="ch-h">Horaires calculés pour %s.</p></div>' % (
        esc_keep(ville_a), esc_keep(cfg['ville']))
    body = '''
%s
<a class="lm-sr" href="#contenu">Aller au contenu</a>
%s
<nav class="lm-nav" aria-label="Sur cette page">
<ul>%s</ul>
</nav>
<main id="contenu">
%s

%s

%s
<div class="lm-bande lm-noir">
<section class="lm-corps lm-bloc" id="compris" aria-labelledby="t-compris">
<h2 class="lm-h2" id="t-compris">%s</h2>
<ul class="lm-preuves">
%s
</ul>
%s
</section>
</div>

<div class="lm-bande">
<section class="lm-corps lm-bloc" id="etapes" aria-labelledby="t-etapes">
<h2 class="lm-h2" id="t-etapes">Comment ça se passe</h2>
<ol class="lm-etapes">
%s
</ol>
</section>
</div>

<section class="lm-corps lm-bloc" id="guide" aria-labelledby="t-guide">
<h2 class="lm-h2" id="t-guide">Le guide de la station</h2>
<div class="lm-faq">
%s
</div>
</section>

<section class="lm-corps lm-bloc" id="faq" aria-labelledby="t-faq">
<h2 class="lm-h2" id="t-faq">Vos questions</h2>
<div class="lm-faq">
%s
</div>
</section>

%s

%s
</main>

%s

<div class="lm-barre" id="barre" role="region" aria-label="Réserver">
<p class="lm-barre-prix">%s</p>
<a class="lm-btn" href="%s" rel="noopener">%sÉcrire sur WhatsApp</a>
</div>

%s
</body>
</html>
''' % (d['sprite'], d['entete'], nav, hero, bloc, pont, cfg.get('noir_h2', 'Ce que nous organisons'), noir_lis, (noir_plus_html + '\n' if noir_plus_html else '') + chab, et, guide, faq, final, autour, d['pied'], barre, (d['wa_float'] if cfg['variante'] == 'services' and d.get('wa_float') else wa), WA_ICON, js_block(d, cfg))
    body_open = '<body class="ms-b" data-wa-sujet="%s">' % d['sujet']
    out = head.rstrip() + '\n' + body_open + body
    # filet : tout lien interne de l'ancienne page absent de la nouvelle est range dans « Pour aller plus loin »
    deja = set(re.findall(r'href="([^"]+)"', out))
    extra = ''
    for h_, t in d['main_links']:
        h2 = h_.replace('&amp;', '&')
        if h_.startswith('/') and h_ not in deja and h2 not in deja and t and h_ not in extra:
            extra += '<a href="%s">%s</a>' % (h_, t[:1].upper() + t[1:])
    out = out.replace('<!--PLUS-EXTRA-->', extra)
    # defaut de la source : un lien sans texte recoit le nom du site (Chamonix : seechamonix)
    out = re.sub(r'(<a href="https?://(?:www\.)?([^/"]+)[^"]*"[^>]*>)</a>', lambda m: m.group(1) + m.group(2) + '</a>', out)
    out = re.sub(r'href="([^"]*)"', lambda m: 'href="%s"' % re.sub(r'&(?!(?:amp|lt|gt|quot|#\d+|#x[0-9a-fA-F]+);)', '&amp;', m.group(1)), out)
    if use_over:
        for a, b in cfg.get('remplacements', []):
            assert out.count(a) >= 1, 'remplacement sans cible : ' + a[:80]
            out = out.replace(a, b)
    return out


def split_h1(h1):
    """H1 sur deux spans : coupe au dernier mot « a/aux/de » quand la phrase est longue"""
    m = re.match(r'^(.*?)\s+((?:à|aux|près de|au)\s+.*)$', h1)
    return [m.group(1), m.group(2)] if m else [h1]


if __name__ == '__main__':
    args = sys.argv[1:]
    out_dir = None
    use_over = True
    if '--out' in args:
        i = args.index('--out')
        out_dir = args[i + 1]
        del args[i:i + 2]
    if '--sans-surcharge' in args:
        use_over = False
        args.remove('--sans-surcharge')
    for slug in args:
        txt_out = page(slug, use_over)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
            p = os.path.join(out_dir, slug + '.html')
        else:
            p = os.path.join(HERE, 'fr', 'kosher-' + slug, 'index.html')
        with open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(txt_out)
        print('ecrit', p, len(txt_out))
