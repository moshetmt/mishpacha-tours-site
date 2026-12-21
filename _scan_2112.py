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
{S} main .sc-blocs{{display:grid;grid-template-columns:repeat(3,1fr);gap:48px}}
{S} main .sc-blocs>div{{border-bottom:0;padding:6px 0 0}}
}}
/* bonhomme du logo en chocolat partout où il était noir (Moshé 21/12) ; là où un filtre le passe en blanc, il reste blanc */
{S} img[src$="/picto-hassid.svg"]{{content:url(/img/picto-hassid-chocolat.svg)}}
/* ===/SCAN-2112=== */
"""

WA = "/fr/lyon-gateway-to-the-alps-kosher/"
A = ('<p class="sc-chapo">Lyon-Saint-Exupéry est l’aéroport de Val Thorens, Courchevel, Méribel, l’Alpe d’Huez et Les Deux Alpes.</p>'
     '<dl class="sc-faits"><div><dt>Vols directs</dt><dd>Tel-Aviv, avec El Al et Transavia</dd></div>'
     '<div><dt>Durée du vol</dt><dd>4 h 30 à 5 h</dd></div>'
     '<div><dt>Route vers les stations</dt><dd>2 h à 2 h 40</dd></div>'
     '<div><dt>Courses casher</dt><dd>À Lyon, pas à l’aéroport</dd></div></dl>'
     '<p class="sc-note">Nous ne vendons ni vols ni transferts : nous guidons à Lyon, et notre équipe casher organise votre semaine en station.</p>')
B = ('<div class="sc-blocs"><div><h3>Depuis Tel-Aviv</h3><ul class="sc-liste"><li>El Al et Transavia France, sans escale</li>'
     '<li>Un à deux vols par semaine selon le mois</li><li>El Al : mardi, jeudi et dimanche en saison</li><li>4 h 30 à 5 h de vol</li></ul>'
     '<p class="sc-note">Les fréquences changent selon la saison : vérifiez les horaires des compagnies pour vos dates.</p></div>'
     '<div><h3>Depuis les États-Unis et le Royaume-Uni</h3><ul class="sc-liste"><li>New York : aucun vol sans escale, correspondance par Paris, Amsterdam ou Francfort</li>'
     '<li>Londres : vols sans escale avec plusieurs compagnies</li></ul></div>'
     '<div><h3>Genève plutôt que Lyon ?</h3><ul class="sc-liste"><li>Genève : plus proche de Megève, de Chamonix et des Portes du Soleil</li>'
     '<li>Lyon : plus proche de Val Thorens, Courchevel, Méribel, l’Alpe d’Huez et Les Deux Alpes</li>'
     '<li>Les commerces casher certifiés sont sur la route de Lyon</li></ul></div></div>')
CC = ('<p class="sc-note">Depuis Lyon-Saint-Exupéry, sans circulation. Un samedi de février ou sous la neige : une heure de plus, voire davantage.</p>'
      '<ul class="sc-temps"><li><span>Chamonix, Méribel</span><b>2 h</b></li><li><span>Courchevel, Megève, Les Gets, Les Deux Alpes</span><b>2 h 10</b></li>'
      '<li><span>Morzine, l’Alpe d’Huez</span><b>2 h 20</b></li><li><span>Val Thorens</span><b>2 h 30</b></li><li><span>Tignes, Val d’Isère</span><b>2 h 40</b></li></ul>'
      '<ul class="sc-liste"><li>Navettes l’hiver depuis l’aéroport : Altibus, Ben’s Bus et d’autres</li><li>Transfert privé : de porte à porte</li></ul>'
      '<p style="margin:20px 0 0"><a class="sc-lien" href="%s">Navettes et courses casher</a></p>' % WA)
D = ('<ul class="sc-liste"><li>La plupart des vols de Tel-Aviv atterrissent le matin</li>'
     '<li>Votre transfert vous dépose dans le Vieux Lyon, vos bagages restent dans le van</li>'
     '<li>Avec votre guide : la rue Juiverie, puis l’intérieur de la Grande Synagogue du quai Tilsitt, fermée aux visiteurs en dehors des Journées du patrimoine</li>'
     '<li>Trois heures plus tard, vous repartez vers la station à l’heure prévue</li></ul>'
     '<p class="sc-prix"><b>390 €</b>par groupe de 1 à 5 personnes, en anglais, en français ou en espagnol</p>'
     '<p style="margin:0"><a class="sc-lien" href="/fr/tours/stopover/">Voir l’Escale</a></p>'
     '<div class="sc-suite"><h3>Avant de monter</h3><ul class="sc-liste">'
     '<li>Épiceries et boucheries casher certifiées à Lyon et à Villeurbanne, presque aucune en station : <a href="%s">courses casher à Lyon</a></li>'
     '<li>En station, notre équipe casher livre des repas, organise Shabbat et constitue un minyan : <a href="/fr/alps/">les Alpes, strictement casher</a></li></ul></div>' % WA)

def bloc(a, nom, motif, neuf):
    m = "<!--SC-%s-->" % nom; f = "<!--/SC-%s-->" % nom
    if m in a: return re.sub(re.escape(m) + ".*?" + re.escape(f), lambda _: m + neuf + f, a, count=1, flags=re.S), 1
    return re.subn(motif, lambda x: x.group(1) + m + neuf + f + x.group(2), a, count=1, flags=re.S)

def maquette():
    f = os.path.join(ICI, "fr", "flights-to-lyon", "index.html"); a = lire(f); b = a; n = []
    for nom, motif, neuf in (
        ("A", r'(<div class="pratique-tete"><div>)<p class="intro-fiche dk-intro">.*?<ul class="chips dk-chips">.*?</ul>(<p class="cta-hero">)', A),
        ("B", r'(<h2>Vols directs <i>vers Lyon</i></h2>)<ul class="dk-cartes">.*?</ul>(</section>)', B),
        ("C", r'(à votre station</i></h2>)<p>Temps de route.*?</ul>\s*<p>Des navettes.*?</p>(</div></div>)', CC),
        ("D", r'(<section class="ss wrap conseils) dk-recit"><h2>Trois heures à Lyon <i>entre l’avion et les pistes</i></h2>.*?(</section>)',
         ' sc-sec"><h2>Trois heures à Lyon <i>entre l’avion et les pistes</i></h2>' + D)):
        b, k = bloc(b, nom, motif, neuf); n.append(k)
    return ecrire(f, b), n

def main():
    s = lire(os.path.join(ICI, "img", "picto-hassid.svg")).replace('fill="currentColor"', 'fill="%s"' % C)
    io.open(os.path.join(ICI, "img", "picto-hassid-chocolat.svg"), "w", encoding="utf-8", newline="").write(s)
    f = os.path.join(ICI, "lv.css"); a = lire(f)
    c = ecrire(f, re.sub(r"\n/\* ===SCAN-2112===.*?===/SCAN-2112=== \*/\n", "", a, flags=re.S) + CSS)
    k, n = maquette()
    print("css", c, "| page maquette", k, "| blocs", n)
main()
