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
{P} main>section.kwp-accueil .kwp-chiffres svg{{stroke:#EDE3D0 !important}}
{P} main>section.kwp-accueil a{{text-decoration-color:#EDE3D0 !important;border-color:#EDE3D0 !important}}
{P} main>section.kwp-accueil{{padding-top:48px !important;padding-bottom:44px !important}}
{P} main>section.kwp-accueil{{box-shadow:0 0 0 100vmax {C} !important;clip-path:inset(0 -100vmax) !important}}
{P} main>section.kwp-accueil .kwp-tous{{margin:24px 0 0 !important;padding:0 !important}}
{P} main>section.kwp-accueil :is(.kwp-cartes,.kwp-rail){{padding-bottom:0 !important;margin-bottom:0 !important}}
{P} main>section.kwp-accueil .kwp-carte{{padding-bottom:0 !important;margin-bottom:0 !important}}
/* sur le chocolat : ivoire #EDE3D0, l'or reste sur le blanc (choix 2 de Moshe du 18/12, apres l'essai en or) */
{P} main>section.etapes img[src$=".svg"]{{filter:invert(1) brightness(.72) sepia(1) saturate(.5) !important}}
{P} main>section.etapes :is(.lv-eyebrow,li>b,h2 em,h2 i,h2 i em),{P} main>section.kwp-accueil :is(.lv-eyebrow,h2 em,.kwp-lieu,.kwp-dispo){{color:#EDE3D0 !important;-webkit-text-fill-color:#EDE3D0 !important}}
{P} main>section.etapes ol>li{{border-color:rgba(237,227,208,.32) !important}}
{P} main>section.etapes .wrap{{border-top:1px solid rgba(237,227,208,.32) !important;border-bottom:1px solid rgba(237,227,208,.32) !important;padding-top:40px !important;padding-bottom:40px !important}}
/* cartes des chalets : cadre dore fin, pour voir ou chaque carte commence (Moshe 18/12 : « on ne voit pas la demarcation ») */
{P} main>section.kwp-accueil .kwp-carte{{border:1px solid rgba(237,227,208,.32) !important;padding:0 0 22px !important;background:rgba(255,255,255,.035) !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-corps{{padding:18px 18px 0 !important}}
{P} main>section.kwp-accueil .kwp-carte .kwp-photo{{margin:0 !important}}
/* demarcations (Moshe 18/12 : « toujours le meme probleme ») : filet dore entre deux blocs de meme fond */
{P} header.mt-tete{{box-shadow:0 1px 0 rgba(194,168,116,.5) !important}}
{P} footer.pied{{border-top:1px solid rgba(194,168,116,.55) !important}}
{P} footer.pied .logo-pied{{margin-top:36px !important;padding-top:36px !important;border-top:1px solid rgba(237,227,208,.32) !important}}
{P} footer.pied .legal{{margin-top:0 !important}}
{P} main>.mr-filet{{border-top:1px solid rgba(168,143,94,.5) !important}}
/* bouton pose sur la photo de banniere : contour blanc, fond transparent (Moshe 18/12 : « ce bouton en marron, j'aime pas ») */
{P} .hero-texte a.btn-hero{{background:transparent !important;background-color:transparent !important;border:1px solid #FFFFFF !important;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;box-shadow:none !important}}
{P} .hero-texte a.btn-hero:is(:hover,:focus-visible){{background:#FFFFFF !important;color:{C} !important;-webkit-text-fill-color:{C} !important}}
/* ligne de progression sous une rangee a faire glisser (posee par js/entete.js) */
.mr-rail-barre{{height:1px;margin:20px 24px 0;background:rgba(168,143,94,.35)}}
.mr-rail-barre i{{display:block;height:3px;margin-top:-1px;background:#A88F5E;transition:margin .12s linear}}
section.kwp-accueil .mr-rail-barre{{background:rgba(255,255,255,.28)}}
section.kwp-accueil .mr-rail-barre i{{background:#EDE3D0}}
.mr-rail-barre:last-child{{margin-bottom:40px}}
@media (min-width:900px){{.mr-rail-barre{{max-width:420px;margin-inline:auto}}}}
/* ===/MAR-1812=== */
""".replace("{P}", P).replace("{C}", CHOCO).replace("{{", "{").replace("}}", "}")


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
function poser(){var s=document.querySelectorAll('main>section,main>div.ticket-zone'),p=null;for(var i=0;i<s.length;i++){var e=s[i];if(!e.offsetHeight||/(^| )(hero|ac-hero|bn-hero)( |$)/.test(e.className)){p=null;continue}var f=fond(e);if(p===f&&!e.querySelector(':scope>img:first-child,:scope>picture:first-child,:scope>video:first-child'))e.classList.add('mr-filet');p=f}}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',poser);else poser()})();
/* MAR-1812 rangees a faire glisser : ligne de progression sous la rangee et petit va-et-vient a la premiere apparition */
(function(){function init(){var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
[].forEach.call(document.querySelectorAll('main .reve-grille,main .kwp-rail,main .ac-portes'),function(r){if(r.scrollWidth<=r.clientWidth+20||r.dataset.mrRail)return;r.dataset.mrRail='1';
var b=document.createElement('div'),i=document.createElement('i');b.className='mr-rail-barre';b.setAttribute('aria-hidden','true');b.appendChild(i);r.insertAdjacentElement('afterend',b);
var touche=false;function maj(){var m=r.scrollWidth-r.clientWidth,w=Math.max(12,r.clientWidth/r.scrollWidth*100),p=m>0?Math.min(1,Math.abs(r.scrollLeft)/m):0;i.style.width=w+'%';i.style.marginInlineStart=(p*(100-w))+'%'}
r.addEventListener('scroll',maj,{passive:true});['touchstart','pointerdown','wheel'].forEach(function(e){r.addEventListener(e,function(){touche=true},{passive:true})});window.addEventListener('resize',maj);maj();
if(rm||!('IntersectionObserver' in window))return;var io=new IntersectionObserver(function(x){if(!x[0].isIntersecting)return;io.disconnect();setTimeout(function(){if(touche||Math.abs(r.scrollLeft)>2)return;var s=getComputedStyle(r).direction==='rtl'?-1:1;r.style.setProperty('scroll-snap-type','none','important');r.scrollBy({left:64*s,behavior:'smooth'});setTimeout(function(){if(!touche)r.scrollTo({left:0,behavior:'smooth'});setTimeout(function(){r.style.removeProperty('scroll-snap-type')},700)},750)},450)},{threshold:.55});io.observe(r)})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init()})();
/* /MAR-1812 */
"""
    p = "js/entete.js"
    a = io.open(p, encoding="utf-8").read()
    b = re.sub(r"\n?/\* MAR-1812 :.*?/\* /MAR-1812 \*/\n?", "\n", a, flags=re.S).rstrip("\n") + "\n" + JS
    if a != b:
        io.open(p, "w", encoding="utf-8", newline="").write(b)
    for f in glob.glob("**/*.html", recursive=True):
        a = io.open(f, encoding="utf-8").read()
        b = re.sub(r"js/entete\.js\?v=[\w.]+", "js/entete.js?v=1812c", a)
        if a != b:
            io.open(f, "w", encoding="utf-8", newline="").write(b)
            h += 1
    print("fichiers css modifies", n, "| pages modifiees", h)


if __name__ == "__main__":
    main()
