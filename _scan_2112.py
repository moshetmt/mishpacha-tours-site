# -*- coding: utf-8 -*-
"""Moshé 21/12 (retours sur /fr/flights-to-lyon/) : idempotent, à lancer après _murs_2012.py.
1. Bannières à photo (92 pages, section.lv-hero-photo) : le surtitre était calé à gauche et le titre au centre ; tout part du même bord gauche (reel Clic Droit envoyé par Moshé : centré = une seule ligne).
2. Barre du bas (WhatsApp | Plan your trip) visible dès l'arrivée sur téléphone quand la bannière n'a pas de bouton,
   texte de la bannière remonté d'autant.
3. MAQUETTE, une seule page : /fr/flights-to-lyon/ réécrite pour être survolée (faits en lignes, listes courtes,
   temps de route en tableau, plus de « Lire la suite »). Seulement des faits déjà écrits sur la page.
   À étendre aux autres pages et langues après validation de Moshé."""
import io, os, re
ICI = os.path.dirname(os.path.abspath(__file__))
C = "#2E1A10"; OR = "rgba(168,143,94,.45)"
S = "html body.lv" + "".join(":not(#sc%d)" % i for i in range(1, 23))
def lire(p): return io.open(p, encoding="utf-8", newline="").read()
def ecrire(p, s):
    if lire(p) == s: return 0
    io.open(p, "w", encoding="utf-8", newline="").write(s); return 1

CSS = f"""
/* ===SCAN-2112=== Moshé 21/12 : bannière centrée, barre du bas dès l'arrivée, page à survoler (maquette vols) */
{S} main>section.lv-hero-photo .hero-texte{{text-align:start !important}}
{S} main>section.lv-hero-photo .hero-texte>:is(.lv-eyebrow,h1,p){{text-align:start !important;margin-inline:0 !important;padding-inline:0 !important}}
{S} main>section.lv-hero-photo .hero-texte>.lot1-prix{{text-align:start !important;justify-self:start !important;margin-inline:0 !important}}
{S} main.sc-page .meteo-live :is(p,div){{text-align:start !important}}
{S} main>section.lv-hero-photo .hero-texte>.lv-eyebrow{{margin:0 0 12px !important}}
{S} main .sc-sec>h2{{margin-bottom:22px !important}}
@media (max-width:899.98px){{
{S}:has(main>section.lv-hero-photo:first-child) .barre-basse{{transform:none !important}}
{S}:has(main>section.lv-hero-photo:first-child) .cb{{bottom:calc(65px + env(safe-area-inset-bottom)) !important}}
{S} main>section.lv-hero-photo:first-child .hero-texte{{padding-bottom:calc(92px + env(safe-area-inset-bottom)) !important}}
{S}:has(.cb:not([hidden])) main>section.lv-hero-photo:first-child .hero-texte{{padding-bottom:calc(150px + env(safe-area-inset-bottom)) !important}}
}}
{S} main .sc-chapo{{font:400 19px/1.45 Jost,sans-serif !important;color:{C} !important;margin:0 0 22px !important;max-width:34em}}
{S} main .sc-faits{{margin:0 0 22px !important;padding:0 !important;border-top:1px solid {OR};max-width:560px}}
{S} main .sc-faits>div{{display:flex;justify-content:space-between;align-items:baseline;gap:18px;padding:13px 0;border-bottom:1px solid {OR}}}
{S} main .sc-faits dt{{flex:none;max-width:46%;font:500 11px/1.4 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important;margin:0 !important}}
{S} main .sc-faits dd{{margin:0 !important;font:400 15.5px/1.35 Jost,sans-serif !important;color:{C} !important;text-align:end}}
{S} main .sc-note{{font:400 14px/1.5 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important;margin:0 0 22px !important;max-width:36em}}
{S} main .sc-blocs>div{{padding:26px 0;border-bottom:1px solid {OR}}}
{S} main .sc-blocs>div:first-child{{padding-top:6px}}
{S} main .sc-blocs>div:last-child{{border-bottom:0;padding-bottom:0}}
{S} main :is(.sc-blocs,.sc-sec) h3{{font:500 13px/1.4 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase;color:{C} !important;-webkit-text-fill-color:{C} !important;margin:0 0 14px !important;text-align:start}}
{S} main ul.sc-liste{{list-style:none !important;margin:0 !important;padding:0 !important;display:block !important}}
{S} main ul.sc-liste>li{{display:block !important;position:relative;margin:0 0 9px !important;padding:0 0 0 20px !important;padding-inline-start:20px !important;font:400 16px/1.45 Jost,sans-serif !important;color:{C} !important;background:none !important;border:0 !important;min-height:0 !important;box-shadow:none !important}}
{S} main ul.sc-liste>li::before{{content:"" !important;position:absolute;inset-inline-start:0;top:.72em;width:9px;height:1px;background:#A88F5E !important}}
{S} main ul.sc-liste>li:last-child{{margin-bottom:0 !important}}
{S} main .sc-blocs .sc-note{{margin:14px 0 0 !important}}
{S} main ul.sc-temps{{list-style:none !important;margin:0 0 22px !important;padding:0 !important;display:block !important;border-top:1px solid {OR};max-width:560px}}
{S} main ul.sc-temps>li{{display:flex !important;justify-content:space-between;align-items:baseline;gap:18px;margin:0 !important;padding:14px 0 !important;border:0 !important;border-bottom:1px solid {OR} !important;background:none !important;min-height:0 !important;box-shadow:none !important}}
{S} main ul.sc-temps>li>span{{font:400 16px/1.35 Jost,sans-serif !important;color:{C} !important}}
{S} main ul.sc-temps>li>b{{flex:none;font:500 16px/1.35 Jost,sans-serif !important;color:{C} !important;white-space:nowrap}}
{S} main .sc-prix{{margin:24px 0 16px !important;font:400 14.5px/1.5 Jost,sans-serif !important;color:{C} !important}}
{S} main .sc-prix b{{display:block;font:400 30px/1.15 Jost,sans-serif !important;color:{C} !important;margin-bottom:4px}}
{S} main a.sc-lien{{display:inline-block;font:500 13px/1 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase;color:{C} !important;-webkit-text-fill-color:{C} !important;text-decoration:none !important;padding:0 0 6px;border-bottom:1px solid {C}}}
{S} main a.sc-lien::after{{content:"";display:inline-block;width:6px;height:6px;border-top:1px solid {C};border-right:1px solid {C};transform:rotate(45deg);margin-inline-start:10px;vertical-align:1px}}
{S} main .sc-sec .sc-suite{{margin-top:34px;padding-top:26px;border-top:1px solid {OR}}}
@media (min-width:900px){{
{S} main>section.lv-hero-photo .hero-texte>.lot1-prix{{position:static !important;display:block !important;width:auto !important;margin:18px 0 0 !important;padding:0 !important;text-align:start !important;transform:none !important}}
{S} main>section.lv-hero-photo .hero-texte{{display:block !important;max-width:1200px !important;width:100% !important;margin-inline:auto !important;padding-inline:56px !important;padding-bottom:150px !important}}
{S} main .sc-blocs{{display:grid;grid-template-columns:repeat(3,1fr);gap:48px}}
{S} main .sc-blocs>div{{border-bottom:0;padding:6px 0 0}}
}}
/* bonhomme du logo en chocolat partout où il était noir (Moshé 21/12) ; là où un filtre le passe en blanc, il reste blanc */
{S} img[src$="/picto-hassid.svg"]{{content:url(/img/picto-hassid-chocolat.svg)}}
/* invert() sur le chocolat donne un blanc bleuté : on repasse par le noir avant d'inverser (Moshé 21/12, « bleu ») */
{S} :is(.mt-picto,.nav .logo .forme,.logo-pied img,.forme-pied,.kwp-pied img)[src$="/picto-hassid.svg"]{{filter:brightness(0) invert(1) !important}}
{S}:is(.lv-plein,:not(.lv-transp)):not(.menu-ouvert) header.mt-tete .mt-picto{{filter:none !important}}
{S} .ticket-hassid{{content:url(/img/picto-hassid-chocolat.svg) !important;filter:none !important}}
/* page à survoler : un seul vide entre deux sections, une forme différente par section */
@media (max-width:899.98px){{
{S} main.sc-page>:is(section,div):not(.lv-hero-photo):not(.bn-fil):not(.cta-etapes){{padding-top:36px !important;padding-bottom:36px !important;margin-top:0 !important;margin-bottom:0 !important}}
{S} main.sc-page>.pratique-hero{{padding-top:22px !important}}
{S} main.sc-page>.cta-etapes{{margin:0 !important;padding:28px 24px 8px !important}}
}}
{S} main.sc-page :is(section,.beige)>:is(h2,.wrap>h2){{margin-top:0 !important}}
{S} main.sc-page :is(section,.beige)>:last-child,{S} main.sc-page .beige>.wrap>:last-child{{margin-bottom:0 !important}}
{S} main .sc-grille{{display:grid;grid-template-columns:1fr 1fr;margin:0 0 20px !important;padding:0 !important;border-top:1px solid {OR};max-width:560px}}
{S} main .sc-grille>div{{display:flex;flex-direction:column;padding:16px 12px 16px 0;border-bottom:1px solid {OR}}}
{S} main .sc-grille>div:nth-child(even){{padding-inline-start:16px;border-inline-start:1px solid {OR}}}
{S} main .sc-grille dd{{order:-1;margin:0 0 4px !important;font:400 21px/1.2 Jost,sans-serif !important;color:{C} !important}}
{S} main .sc-grille dt{{font:400 14px/1.35 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important;margin:0 !important}}
{S} main .sc-carte{{background:{C};border-radius:4px;padding:24px 22px;margin:0 0 30px}}
{S} main .sc-carte :is(h3,p){{color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;text-align:start !important;margin:0 !important;max-width:none}}
{S} main .sc-carte h3{{font:500 13px/1.4 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase}}
{S} main .sc-carte .sc-gros{{font:400 32px/1.15 Jost,sans-serif !important;margin:12px 0 4px !important}}
{S} main .sc-carte .sc-ligne{{font:400 16px/1.45 Jost,sans-serif !important}}
{S} main .sc-carte .sc-ligne+.sc-ligne{{margin-top:12px !important;padding-top:12px;border-top:1px solid rgba(255,255,255,.22)}}
{S} main .sc-villes{{margin:0 0 30px !important;padding:0 !important}}
{S} main .sc-villes>div{{padding:14px 0;border-bottom:1px solid {OR}}}
{S} main .sc-villes>div:first-child{{border-top:1px solid {OR}}}
{S} main .sc-villes dt{{font:400 20px/1.25 Jost,sans-serif !important;color:{C} !important;margin:0 !important}}
{S} main .sc-villes dd{{font:400 15px/1.45 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important;margin:2px 0 0 !important}}
{S} main .sc-duel{{display:grid;grid-template-columns:1fr 1fr;gap:0}}
{S} main .sc-duel>div{{padding-inline-end:14px}}
{S} main .sc-duel>div+div{{border-inline-start:1px solid {OR};padding-inline:16px 0}}
{S} main .sc-duel b{{display:block;font:400 20px/1.25 Jost,sans-serif !important;color:{C} !important;margin:0 0 8px}}
{S} main .sc-duel span{{display:block;font:400 15px/1.7 Jost,sans-serif !important;color:{C} !important}}
{S} main .sc-duel span.sc-plus{{margin-top:8px;font-size:14px !important;line-height:1.4 !important;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important}}
{S} main .sc-t{{font:500 13px/1.4 Jost,sans-serif !important;letter-spacing:.14em;text-transform:uppercase;color:{C} !important;-webkit-text-fill-color:{C} !important;margin:0 0 14px !important;text-align:start}}
{S} main .sc-chapo2{{font:400 16.5px/1.5 Jost,sans-serif !important;color:{C} !important;margin:0 0 20px !important;max-width:34em}}
{S} main .sc-photos{{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:760px}}
{S} main .sc-photos figure{{margin:0 !important}}
{S} main .sc-photos img{{display:block;width:100% !important;height:auto !important;aspect-ratio:4/5;object-fit:cover;border-radius:4px}}
{S} main .sc-photos figcaption{{font:400 16px/1.3 Jost,sans-serif !important;color:{C} !important;margin:10px 0 0;text-align:start}}
{S} main .sc-photos small{{display:block;font:400 13.5px/1.4 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important;margin-top:3px}}
{S} main .sc-achat{{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:24px 0 32px;padding:18px 0;border-top:1px solid {OR};border-bottom:1px solid {OR};max-width:760px}}
{S} main .sc-achat p{{margin:0 !important;font:400 14px/1.4 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important}}
{S} main .sc-achat p b{{display:block;font:400 30px/1.1 Jost,sans-serif !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
{S} main .sc-achat a{{flex:none;display:flex;align-items:center;min-height:48px;padding:0 20px;border-radius:4px;background:{C} !important;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;font:500 13px/1.2 Jost,sans-serif !important;letter-spacing:.12em;text-transform:uppercase;text-decoration:none !important;border:0 !important}}
{S} main a.sc-rang{{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:16px 0 !important;height:auto !important;min-height:0 !important;border-bottom:1px solid {OR} !important;text-decoration:none !important;max-width:760px}}
{S} main.sc-page .etapes li{{grid-template-columns:34px 1fr !important;gap:0 10px !important;padding:0 0 26px !important;align-items:start !important}}
{S} main.sc-page .etapes li:last-child{{padding-bottom:0 !important}}
{S} main.sc-page .etapes li>b{{width:auto !important;font:400 28px/1 Jost,sans-serif !important;text-align:start !important}}
{S} main.sc-page .etapes li h3{{margin:6px 0 4px !important}}
{S} main.sc-page :is(section,.beige,.beige>.wrap)>h2{{margin-bottom:20px !important;text-align:start !important;margin-inline:0 !important}}
{S} main.sc-page :is(section,.beige,.beige>.wrap)>h2::after{{display:none !important}}
{S} main.sc-page :is(.carte-note,.osm-note,.meteo-note,section>p,.wrap>p):not(.cta-hero){{text-align:start !important}}
{S} main.sc-page :is(.sc-photos,.sc-duel,.sc-liste,.sc-grille,.sc-carte)+:is(a.sc-rang,dl,.sc-lieux,.sc-achat){{margin-top:22px !important}}
{S} main details.sc-lieu{{border:0 !important;border-bottom:1px solid {OR} !important;border-radius:0 !important;background:none !important;box-shadow:none !important;padding:0 !important;margin:0 !important;max-width:760px}}
{S} main :not(a)+details.sc-lieu:not(details+details),{S} main .sc-lieux:not(a+.sc-lieux)>details.sc-lieu:first-child{{border-top:1px solid {OR} !important}}
{S} main a.sc-rang+.sc-lieux{{margin-top:0 !important}}
{S} main .sc-lieu>summary{{display:flex !important;align-items:center;justify-content:space-between;gap:18px;padding:16px 0 !important;cursor:pointer;list-style:none;color:{C} !important;font:400 16px/1.4 Jost,sans-serif !important}}
{S} main .sc-lieu>summary::-webkit-details-marker{{display:none}}
{S} main .sc-lieu>summary::before{{display:none !important}}
{S} main .sc-lieu>summary::after{{content:"" !important;flex:none;position:static !important;width:9px !important;height:9px !important;margin:0 6px 4px 0 !important;border:0 !important;border-right:1px solid {C} !important;border-bottom:1px solid {C} !important;border-radius:0 !important;background:none !important;transform:rotate(45deg) !important;transition:transform .2s ease}}
{S} main .sc-lieu[open]>summary::after{{transform:rotate(225deg) !important;margin-bottom:-4px !important}}
{S} main .sc-lieu>summary b{{display:block;font:400 20px/1.25 Jost,sans-serif !important;color:{C} !important}}
{S} main .sc-lieu>summary small{{display:block;margin-top:5px;font:400 14px/1.4 Jost,sans-serif !important;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important}}
{S} main .sc-lieu>p{{margin:0 0 12px !important;font:400 15.5px/1.5 Jost,sans-serif !important;color:{C} !important;max-width:36em}}
{S} main .sc-lieu>p:last-child{{margin-bottom:20px !important}}
{S} main.sc-page .sc-duel+.sc-note{{margin-top:20px !important}}
{S} main.sc-page>.cta-pratique .btn-noir :is(img,svg){{filter:brightness(0) invert(1) !important}}
{S} main.sc-page *+.sc-t{{margin-top:30px !important}}
{S} main.sc-page h2+.sc-t{{margin-top:0 !important}}
{S} main.sc-page a.sc-rang+.sc-note,{S} main.sc-page :is(ul,dl)+.sc-note{{margin-top:18px !important}}
{S} main.sc-page>.cta-pratique>div{{margin-block:0 !important;padding-block:0 !important}}
{S} main .of-lyon a.of-btn :is(img,svg){{filter:brightness(0) invert(1) !important}}
{S} main.sc-page>.cta-pratique>div{{padding-inline:0 !important}}
{S} main.sc-page>.cta-pratique :is(div,h2,p){{text-align:start !important;margin-inline:0 !important;justify-items:start !important;align-items:flex-start !important}}
{S} main .sc-t+a.sc-rang{{border-top:1px solid {OR} !important}}
{S} main a.sc-rang span{{font:400 17px/1.3 Jost,sans-serif !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
{S} main a.sc-rang small{{display:block;font:400 14px/1.4 Jost,sans-serif !important;color:#6B5A4E !important;-webkit-text-fill-color:#6B5A4E !important;margin-top:3px}}
{S} main a.sc-rang::after{{content:"";flex:none;width:8px;height:8px;border-top:1px solid {C};border-right:1px solid {C};transform:rotate(45deg);margin-inline-end:4px}}
@media (min-width:900px){{
{S} main.sc-page>:is(section,div):not(.lv-hero-photo):not(.bn-fil):not(.cta-etapes){{padding-top:64px !important;padding-bottom:64px !important;margin-top:0 !important;margin-bottom:0 !important}}
{S} main.sc-page>.cta-etapes{{margin-block:0 !important;padding-top:40px !important}}
{S} main.sc-page>.ss.wrap:is(.conseils,.faq){{max-width:1200px !important}}
{S} main.sc-page>.faq details{{max-width:820px}}
{S} main .sc-grille{{grid-template-columns:repeat(4,1fr);max-width:none}}
{S} main .sc-grille>div:nth-child(n+2){{padding-inline-start:16px;border-inline-start:1px solid {OR}}}
{S} main .sc-trio{{display:grid;grid-template-columns:repeat(3,1fr);gap:48px;align-items:start}}
{S} main .sc-photos img{{aspect-ratio:4/3}}
}}
/* ===/SCAN-2112=== */
"""

WA = "/fr/lyon-gateway-to-the-alps-kosher/"
A = ('<p class="sc-chapo">Lyon-Saint-Exupéry est l’aéroport de Val Thorens, Courchevel, Méribel, l’Alpe d’Huez et Les Deux Alpes.</p>'
     '<dl class="sc-grille"><div><dt>depuis Tel-Aviv</dt><dd>Vols directs</dd></div>'
     '<div><dt>de vol</dt><dd>4 h 30 à 5 h</dd></div>'
     '<div><dt>de route vers les stations</dt><dd>2 h à 2 h 40</dd></div>'
     '<div><dt>à Lyon, pas à l’aéroport</dt><dd>Courses casher</dd></div></dl>'
     '<p class="sc-note">Nous ne vendons ni vols ni transferts : nous guidons à Lyon, et notre équipe casher organise votre semaine en station.</p>')
B = ('<div class="sc-trio"><div class="sc-carte"><h3>Depuis Tel-Aviv</h3><p class="sc-gros">Sans escale</p>'
     '<p class="sc-ligne">El Al et Transavia France</p><p class="sc-ligne">Un à deux vols par semaine selon le mois</p>'
     '<p class="sc-ligne">El Al : mardi, jeudi et dimanche en saison, à vérifier pour vos dates</p></div>'
     '<div><h3 class="sc-t">Depuis l’étranger</h3><dl class="sc-villes"><div><dt>New York</dt><dd>Une escale : Paris, Amsterdam ou Francfort</dd></div>'
     '<div><dt>Londres</dt><dd>Sans escale, plusieurs compagnies</dd></div></dl></div>'
     '<div><h3 class="sc-t">Genève ou Lyon ?</h3><div class="sc-duel"><div><b>Genève</b><span>Megève</span><span>Chamonix</span><span>Portes du Soleil</span></div>'
     '<div><b>Lyon</b><span>Val Thorens</span><span>Courchevel</span><span>Méribel</span><span>L’Alpe d’Huez</span><span>Les Deux Alpes</span>'
     '<span class="sc-plus">et les commerces casher sur la route</span></div></div></div></div>')
CC = ('<ul class="sc-temps"><li><span>Chamonix, Méribel</span><b>2 h</b></li><li><span>Courchevel, Megève, Les Gets, Les Deux Alpes</span><b>2 h 10</b></li>'
      '<li><span>Morzine, l’Alpe d’Huez</span><b>2 h 20</b></li><li><span>Val Thorens</span><b>2 h 30</b></li><li><span>Tignes, Val d’Isère</span><b>2 h 40</b></li></ul>'
      '<p class="sc-note">Sans circulation. Un samedi de février ou sous la neige : une heure de plus, voire davantage.</p>'
      '<a class="sc-rang" href="%s"><span>Navettes et transferts<small>Altibus, Ben’s Bus et d’autres l’hiver, ou transfert privé de porte à porte</small></span></a>' % WA)
D = ('<p class="sc-chapo2">Votre transfert vous dépose dans le Vieux Lyon, vos bagages restent dans le van.</p>'
     '<div class="sc-photos"><figure><img src="/img/h/c-juiverie-5-640.webp" alt="La rue Juiverie, dans le Vieux Lyon" width="640" height="800" loading="lazy"><figcaption>La rue Juiverie<small>avec votre guide</small></figcaption></figure>'
     '<figure><img src="/img/h/synagogue-tilsitt-galerie-640.webp" alt="L’intérieur de la Grande Synagogue de Lyon, quai Tilsitt" width="640" height="800" loading="lazy"><figcaption>La Grande Synagogue<small>fermée aux visiteurs hors Journées du patrimoine</small></figcaption></figure></div>'
     '<div class="sc-achat"><p><b>390 €</b>par groupe de 1 à 5<br>en français, anglais ou espagnol</p><a href="/fr/tours/stopover/">Voir l’Escale</a></div>'
     '<h3 class="sc-t">Avant de monter</h3>'
     '<a class="sc-rang" href="%s"><span>Courses casher à Lyon<small>Épiceries et boucheries certifiées, presque aucune en station</small></span></a>'
     '<a class="sc-rang" href="/fr/alps/"><span>Les Alpes, strictement casher<small>Repas livrés, Shabbat et minyan en station</small></span></a>' % WA)

def bloc(a, nom, motif, neuf):
    m = "<!--SC-%s-->" % nom; f = "<!--/SC-%s-->" % nom
    if m in a: return re.sub(re.escape(m) + ".*?" + re.escape(f), lambda _: m + neuf + f, a, count=1, flags=re.S), 1
    return re.subn(motif, lambda x: x.group(1) + m + neuf + f + x.group(2), a, count=1, flags=re.S)

def maquette():
    f = os.path.join(ICI, "fr", "flights-to-lyon", "index.html"); a = lire(f); n = []
    b = re.sub(r'conseils<!--SC-D-->.*?<!--/SC-D-->', 'conseils sc-sec"><h2>Trois heures à Lyon <i>entre l’avion et les pistes</i></h2>', a, count=1, flags=re.S)
    b = b.replace('conseils dk-recit"><h2>Trois heures', 'conseils sc-sec"><h2>Trois heures').replace('<main>', '<main class="sc-page">', 1)
    for nom, motif, neuf in (
        ("A", r'(<div class="pratique-tete"><div>)<p class="intro-fiche dk-intro">.*?<ul class="chips dk-chips">.*?</ul>(<p class="cta-hero">)', A),
        ("B", r'(<h2>Vols directs <i>vers Lyon</i></h2>)<ul class="dk-cartes">.*?</ul>(</section>)', B),
        ("C", r'(à votre station</i></h2>)<p>Temps de route.*?</ul>\s*<p>Des navettes.*?</p>(</div></div>)', CC),
        ("D", r'(<h2>Trois heures à Lyon <i>entre l’avion et les pistes</i></h2>).*?(</section>)', D)):
        b, k = bloc(b, nom, motif, neuf); n.append(k)
    # espace insécable avant : ; ? ! € dans le texte visible (jamais de signe seul en début de ligne)
    i, j = b.index('<main'), b.index('</main>')
    b = b[:i] + re.sub(r'>[^<]+<', lambda m: re.sub(r' (?=[:;?!€»])', '\u00a0', m.group(0)), b[i:j]) + b[j:]
    return ecrire(f, b), n

def toutes():
    # toutes les pages passées au modèle : espaces insécables, et plus de retrait dk-note autour des formes sc-
    n = 0
    for d, _, fs in os.walk(ICI):
        if "index.html" not in fs: continue
        p = os.path.join(d, "index.html"); a = lire(p); i, j = a.find('<main class="sc-page"'), a.find("</main>")
        if i < 0: continue
        m = re.sub(r'<(section|div) class="([^"]*) dk-note([^"]*)">((?:(?!<h2|\bdk-note\b).)*?<h2(?:(?!<h2|\bdk-note\b).)*?class="sc-)', r'<\1 class="\2\3">\4', a[i:j], flags=re.S)
        if "/he/" not in p.replace("\\", "/") and "/fr/" in p.replace("\\", "/"):
            m = re.sub(r'>[^<]+<', lambda x: re.sub(r' (?=[:;?!€»])', '\u00a0', x.group(0)), m)
        n += ecrire(p, a[:i] + m + a[j:])
    return n

def main():
    s = lire(os.path.join(ICI, "img", "picto-hassid.svg")).replace('fill="currentColor"', 'fill="%s"' % C)
    io.open(os.path.join(ICI, "img", "picto-hassid-chocolat.svg"), "w", encoding="utf-8", newline="").write(s)
    f = os.path.join(ICI, "lv.css"); a = lire(f)
    c = ecrire(f, re.sub(r"\n/\* ===SCAN-2112===.*?===/SCAN-2112=== \*/\n", "", a, flags=re.S) + CSS)
    k, n = maquette()
    print("pages sc-page touchées", toutes(), "| css", c, "| page maquette", k, "| blocs", n)
main()
