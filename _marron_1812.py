# -*- coding: utf-8 -*-
"""MAR-1812 : le noir des aplats devient chocolat #3F2617 (choix de Moshé du 18/12/2026,
« plain marron », aucun reflet), le sable #F3EEE7 disparaît, les sections « étapes » et
« chalets de l'accueil » passent en chocolat pour alterner avec le blanc.
Idempotent. À relancer après tout clonage de page ou régénération de CSS.
Le texte noir sur fond blanc ne change pas. Les voiles rgba posés sur les photos non plus.
"""
import re, glob, io, sys

CHOCO = "#2E1A10"
NOIRS = ["#3f2617", "#111111", "#111", "#000000", "#000", "#141416", "#1c1b1f", "#222222", "#222",
         "#141518", "#24272c", "#1b1d21", "#131416", "#1d2024", "#0b0c0e", "#0f0f0f"]
PROPS = r"(?:background(?:-color)?|border(?:-(?:top|bottom|left|right|inline-start|inline-end|block-start|block-end))?(?:-color)?|outline(?:-color)?)"
DECL = re.compile(r"(?<![\w-])(" + PROPS + r")(\s*:\s*)([^;{}]*)", re.I)
COUL = re.compile(r"#[0-9a-fA-F]{3,8}\b")
VARS = re.compile(r"(--(?:mt-bg|lv-noir)\s*:\s*)(#[0-9a-fA-F]{3,8})\b", re.I)


def _decl(m):
    val = COUL.sub(lambda c: CHOCO if c.group(0).lower() in NOIRS else c.group(0), m.group(3))
    return m.group(1) + m.group(2) + val


def css(t):
    t = DECL.sub(_decl, t)
    t = VARS.sub(lambda m: m.group(1) + (CHOCO if m.group(2).lower() in NOIRS else m.group(2)), t)
    return t


P = "html body.lv" + "".join(":not(#mr%d)" % i for i in range(1, 19))
BLOC = """
/* ===MAR-1812=== chocolat uni a la place du noir et du sable (Moshe 18/12) ; script _marron_1812.py */
{P} main>section.etapes,{P} main>section.kwp-accueil{{background:{C} !important;background-image:none !important;box-shadow:none !important}}
{P} main>section.etapes :is(h2,h2 i,h2 em,h3,b,strong,li>span),{P} main>section.kwp-accueil :is(h2,h2 i,h2 em,h3,h3 a,b,strong){{color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important}}
{P} main>section.etapes :is(.lv-eyebrow,.sous,li,li p,p),{P} main>section.kwp-accueil :is(.lv-eyebrow,p,li,li span,span,a,.kwp-lieu,.kwp-dispo,.kwp-chiffres,.kwp-chiffres span){{color:rgba(255,255,255,.84) !important;-webkit-text-fill-color:rgba(255,255,255,.84) !important}}
{P} main>section.etapes li>b{{color:rgba(255,255,255,.84) !important;-webkit-text-fill-color:rgba(255,255,255,.84) !important}}
{P} main>section.etapes img[src$=".svg"]{{filter:invert(1) !important}}
{P} main>section.kwp-accueil :is(.kwp-carte,.kwp-corps,.kwp-pied,.kwp-cartes){{background:transparent !important;background-color:transparent !important;border-color:rgba(255,255,255,.18) !important}}
{P} main>section.kwp-accueil .kwp-chiffres svg{{stroke:#FFFFFF !important}}
{P} main>section.kwp-accueil a{{text-decoration-color:#FFFFFF !important;border-color:#FFFFFF !important}}
{P} main>section.kwp-accueil{{padding-top:48px !important;padding-bottom:44px !important}}
{P} main>section.kwp-accueil{{box-shadow:0 0 0 100vmax {C} !important;clip-path:inset(0 -100vmax) !important}}
{P} main>section.kwp-accueil .kwp-tous{{margin:24px 0 0 !important;padding:0 !important}}
{P} main>section.kwp-accueil :is(.kwp-cartes,.kwp-rail){{padding-bottom:0 !important;margin-bottom:0 !important}}
{P} main>section.kwp-accueil .kwp-carte{{padding-bottom:0 !important;margin-bottom:0 !important}}
/* sur le chocolat : blanc pur (l'ivoire tirait sur le jaune, Moshe 18/12), l'or reste sur le blanc (choix 2 de Moshe du 18/12, apres l'essai en or) */
{P} main>section.etapes img[src$=".svg"]{{filter:invert(1) !important}}
{P} main>section.etapes :is(.lv-eyebrow,li>b,h2 em,h2 i,h2 i em),{P} main>section.kwp-accueil :is(.lv-eyebrow,h2 em,.kwp-lieu,.kwp-dispo){{color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important}}
{P} main>section.etapes ol>li{{border-color:rgba(255,255,255,.3) !important}}
{P} main>section.etapes .wrap{{border-top:1px solid rgba(255,255,255,.3) !important;border-bottom:1px solid rgba(255,255,255,.3) !important;padding-top:40px !important;padding-bottom:40px !important}}
/* cartes des chalets : cadre dore fin, pour voir ou chaque carte commence (Moshe 18/12 : « on ne voit pas la demarcation ») */
{P} main>section.kwp-accueil .kwp-carte{{border:1px solid rgba(255,255,255,.3) !important;padding:0 0 22px !important;background:rgba(255,255,255,.035) !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps{{padding:18px 18px 0 !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-photo{{margin:0 !important}}
/* demarcations (Moshe 18/12 : « toujours le meme probleme ») : filet dore entre deux blocs de meme fond */
{P} header.mt-tete{{box-shadow:0 1px 0 rgba(194,168,116,.5) !important}}
{P} footer.pied{{border-top:1px solid rgba(194,168,116,.55) !important}}
{P} footer.pied .logo-pied{{margin-top:36px !important;padding-top:36px !important;border-top:1px solid rgba(255,255,255,.3) !important}}
{P} footer.pied .legal{{margin-top:0 !important}}
{P} main>.mr-filet{{border-top:1px solid rgba(168,143,94,.5) !important}}
/* bouton pose sur la photo de banniere : contour blanc, fond transparent (Moshe 18/12 : « ce bouton en marron, j'aime pas ») */
{P} .hero-texte a.btn-hero{{background:transparent !important;background-color:transparent !important;border:1px solid #FFFFFF !important;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;box-shadow:none !important}}
{P} .hero-texte a.btn-hero:is(:hover,:focus-visible){{background:#FFFFFF !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
/* ligne de progression sous une rangee a faire glisser (posee par js/entete.js) */
.mr-rail-barre{{height:1px;margin:20px 24px 0;background:rgba(168,143,94,.35)}}
.mr-rail-barre i{{display:block;height:3px;margin-top:-1px;background:#A88F5E;transition:margin .12s linear}}
section.kwp-accueil .mr-rail-barre{{background:rgba(255,255,255,.28)}}
section.kwp-accueil .mr-rail-barre i{{background:#FFFFFF}}
.mr-rail-barre:last-child{{margin-bottom:40px}}
@media (min-width:900px){{.mr-rail-barre{{max-width:420px;margin-inline:auto}}}}
/* cartes des rangees rapetissees au telephone, proportions gardees (Moshe 18/12 : « trop grosses, au moins 40 % », « pas plus etroites, rapetissees ») : photo au meme format, textes et marges reduits ensemble */
@media (max-width:700px){{
{P} main .reve-grille>*,{P} main .ac-portes>*,{P} main .kwp-rail>.kwp-carte{{flex:0 0 54% !important}}
{P} main .kwp-rail .kwp-photo svg{{width:40px !important;height:40px !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps{{padding:12px 12px 0 !important}}
{P} main>section.kwp-accueil .kwp-carte{{padding-bottom:14px !important}}
{P} main .kwp-rail .kwp-carte h3,{P} main .kwp-rail .kwp-carte h3 a{{font-size:13px !important;line-height:1.3 !important}}
{P} main .kwp-rail .kwp-chiffres,{P} main .kwp-rail .kwp-chiffres :is(li,span,b){{font-size:11px !important}}
{P} main .kwp-rail .kwp-lieu{{font-size:8.5px !important}}
{P} main .kwp-rail .kwp-prix{{font-size:12px !important}}
{P} main .kwp-rail .kwp-pied a{{font-size:10.5px !important;padding:8px 0 !important}}
{P} main .reve-grille figcaption{{font-size:12.5px !important}}
{P} main .ac-portes .hub-carte h3{{font-size:13px !important}}
{P} main .ac-portes .hub-carte p{{font-size:12px !important}}
}}
/* marron sur marron (Moshe 18/12, variante 4) : en-tete blanc a logo chocolat des qu'il est plein, cartes de chalets blanches sur la section chocolat */
{Q1} header.mt-tete,{Q2} header.mt-tete{{background:#FFFFFF !important;box-shadow:0 1px 0 rgba(168,143,94,.7) !important}}
{Q1} header.mt-tete :is(.mt-mot,summary .mt-code),{Q2} header.mt-tete :is(.mt-mot,summary .mt-code){{color:{C} !important;-webkit-text-fill-color:{C} !important}}
{Q1} header.mt-tete .mt-picto,{Q2} header.mt-tete .mt-picto{{filter:none !important}}
{Q1} header.mt-tete .mt-burger span,{Q2} header.mt-tete .mt-burger span{{background:{C} !important}}
{P} main>section.kwp-accueil .kwp-carte,{P} main>section.kwp-accueil .kwp-carte :is(.kwp-corps,.kwp-pied){{background:#FFFFFF !important;border-color:#FFFFFF !important}}
{P} main>section.kwp-accueil .kwp-carte :is(h3,h3 a,b,strong,.kwp-prix,.kwp-pied a){{color:{C} !important;-webkit-text-fill-color:{C} !important}}
{P} main>section.kwp-accueil .kwp-carte :is(li,li span,.kwp-chiffres,.kwp-chiffres span){{color:#4A3A30 !important;-webkit-text-fill-color:#4A3A30 !important}}
{P} main>section.kwp-accueil .kwp-carte :is(.kwp-lieu,.kwp-dispo){{color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-chiffres svg{{stroke:#7A6440 !important}}
{P} main>section.kwp-accueil .kwp-carte a{{text-decoration-color:#A88F5E !important;border-color:#A88F5E !important}}
/* au telephone : la photo d'abord, seulement le nom et le lieu dessous, toute la carte mene a la fiche (Moshe 18/12 : « plus de photos que de texte ») */
@media (max-width:700px){{
{P} main>section.kwp-accueil .kwp-carte :is(.kwp-chiffres,.kwp-lieu,.kwp-dispo,.kwp-prix,.kwp-pied){{display:none !important}}
{P} main>section.kwp-accueil .kwp-carte{{position:relative !important;padding-bottom:14px !important}}
{P} main>section.kwp-accueil .kwp-carte h3{{margin:0 !important}}
{P} main>section.kwp-accueil .kwp-carte h3 a::after{{content:"" !important;position:absolute !important;inset:0 !important}}
}}
/* cartes de chalets : le lieu d'abord, en grand, le nom dessous en petit (Moshe 18/12 : « je devrais lire Courchevel en premier ») ; decoupe faite par js/entete.js */
{P} main>section.kwp-accueil .kwp-carte h3 a:has(.mr-lieu){{display:flex !important;flex-direction:column !important;gap:5px !important;text-decoration:none !important}}
{P} main>section.kwp-accueil .kwp-carte h3 a .mr-virg{{display:none !important}}
{P} main>section.kwp-accueil .kwp-carte h3 a .mr-lieu{{order:-1 !important;font-size:15px !important;line-height:1.2 !important;font-weight:500 !important;letter-spacing:.06em !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
{P} main>section.kwp-accueil .kwp-carte h3 a .mr-nom{{font-size:10.5px !important;line-height:1.35 !important;font-weight:400 !important;letter-spacing:.14em !important;color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important}}
/* cartes de chalets de l'accueil (Moshe 18/12) : tampon retire, texte centre dans la zone blanche, petite fleche qui dit « ca s'ouvre » */
{P} main>section.kwp-accueil .kwp-carte .kwp-seau{{display:none !important}}
@media (max-width:700px){{
{P} main>section.kwp-accueil .kwp-carte{{display:flex !important;flex-direction:column !important;padding-bottom:0 !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps{{flex:1 1 auto !important;display:flex !important;flex-direction:row !important;min-height:0 !important;text-align:start !important;align-items:center !important;justify-content:space-between !important;gap:10px !important;padding:16px 12px !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps::after{{content:"" !important;flex:0 0 auto !important;width:7px !important;height:7px !important;margin-inline-end:4px !important;border-top:1.5px solid #A88F5E !important;border-right:1.5px solid #A88F5E !important;transform:rotate(45deg) !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-casher{{display:none !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-photo img{{aspect-ratio:4/5 !important;height:auto !important;width:100% !important;object-fit:cover !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps:dir(rtl)::after{{transform:rotate(-135deg) !important}}
}}
/* ===/MAR-1812=== */
""".replace("{Q1}", P.replace("html body.lv", "html body.lv.lv-plein:not(.menu-ouvert)", 1)).replace("{Q2}", P.replace("html body.lv", "html body.lv:not(.lv-transp):not(.menu-ouvert)", 1)).replace("{P}", P).replace("{C}", CHOCO).replace("{{", "{").replace("}}", "}")


def bloc(t):
    t = re.sub(r"\n?/\* ===MAR-1812===.*?/\* ===/MAR-1812=== \*/\n?", "\n", t, flags=re.S)
    return t.rstrip("\n") + "\n" + BLOC


def main():
    n = 0
    for f in sorted(glob.glob("*.css")):
        a = io.open(f, encoding="utf-8").read()
        b = css(a)
        if f == "lv.css":
            b = bloc(b)
        if a != b:
            io.open(f, "w", encoding="utf-8", newline="").write(b)
            n += 1
            print("css", f)
    h = 0
    for f in glob.glob("**/*.html", recursive=True):
        if f.replace("\\", "/").startswith("espace/"):  # Espace Mendel : hors du chantier
            continue
        a = io.open(f, encoding="utf-8").read()
        b = re.sub(r'style="[^"]*"', lambda m: css(m.group(0)), a)
        b = re.sub(r'(<meta name="theme-color" content=")#(?:111111|111|000000|141416)(")', r"\g<1>" + CHOCO + r"\2", b, flags=re.I)
        if a != b:
            io.open(f, "w", encoding="utf-8", newline="").write(b)
            h += 1
    # filet entre deux sections voisines de meme fond : pose par js/entete.js (classe mr-filet), version du script relevee
    JS = """
/* MAR-1812 : deux sections voisines de meme fond recoivent un filet dore (classe mr-filet, style dans lv.css) */
(function(){function fond(e){while(e&&e!==document.documentElement){var c=getComputedStyle(e).backgroundColor;if(c&&c!=='rgba(0, 0, 0, 0)'&&c!=='transparent')return c;e=e.parentElement}return 'rgb(255, 255, 255)'}
function poser(){var s=document.querySelectorAll('main>section,main>div.ticket-zone,main>div.clair,main>div.ss,main.lc>div.lc-haut,main.lc>div.lc-bas,main.lc>div.lc-fleches'),p=null;for(var i=0;i<s.length;i++){var e=s[i];if(!e.offsetHeight||/(^| )(hero|ac-hero|bn-hero)( |$)/.test(e.className)){p=null;continue}var f=fond(e);if(p===f&&!e.querySelector(':scope>img:first-child,:scope>picture:first-child,:scope>video:first-child'))e.classList.add('mr-filet');p=f}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',poser);else poser()})();
/* MAR-1812 rangees a faire glisser : ligne de progression sous la rangee sans aucun mouvement automatique (Moshe 18/12 : « je deteste cette animation ») */
(function(){function init(){var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
[].forEach.call(document.querySelectorAll('main .reve-grille,main .kwp-rail,main .ac-portes,main .lc-autres,main .of-grille,main .lieux-galerie,main .rail.autres'),function(r){if(r.scrollWidth<=r.clientWidth+20||r.dataset.mrRail)return;r.dataset.mrRail='1';
var b=document.createElement('div'),i=document.createElement('i');b.className='mr-rail-barre';b.setAttribute('aria-hidden','true');b.appendChild(i);r.insertAdjacentElement('afterend',b);
var touche=false;function maj(){var m=r.scrollWidth-r.clientWidth,w=Math.max(12,r.clientWidth/r.scrollWidth*100),p=m>0?Math.min(1,Math.abs(r.scrollLeft)/m):0;i.style.width=w+'%';i.style.marginInlineStart=(p*(100-w))+'%'}
r.addEventListener('scroll',maj,{passive:true});['touchstart','pointerdown','wheel'].forEach(function(e){r.addEventListener(e,function(){touche=true},{passive:true})});window.addEventListener('resize',maj);maj();
})}

function noms(){[].forEach.call(document.querySelectorAll('main>section.kwp-accueil .kwp-carte h3 a'),function(a){if(a.querySelector('.mr-lieu'))return;var x=a.textContent.replace(/\\s+/g,' ').trim(),k=x.lastIndexOf(',');if(k<1)return;var n=document.createElement('span'),v=document.createElement('span'),l=document.createElement('span');n.className='mr-nom';v.className='mr-virg';l.className='mr-lieu';n.textContent=x.slice(0,k).trim();v.textContent=', ';l.textContent=x.slice(k+1).trim();a.textContent='';a.appendChild(n);a.appendChild(v);a.appendChild(l)});
}
function tout(){init();noms()}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',tout);else tout()})();
/* /MAR-1812 */
"""
    p = "js/entete.js"
    a = io.open(p, encoding="utf-8").read()
    b = re.sub(r"\n?/\* MAR-1812 :.*?/\* /MAR-1812 \*/\n?", "\n", a, flags=re.S).rstrip("\n") + "\n" + JS
    if a != b:
        io.open(p, "w", encoding="utf-8", newline="").write(b)
    for f in glob.glob("**/*.html", recursive=True):
        a = io.open(f, encoding="utf-8").read()
        b = re.sub(r"js/entete\.js\?v=[\w.]+", "js/entete.js?v=1812g", a)
        if a != b:
            io.open(f, "w", encoding="utf-8", newline="").write(b)
            h += 1
    print("fichiers css modifies", n, "| pages modifiees", h)


if __name__ == "__main__":
    main()
