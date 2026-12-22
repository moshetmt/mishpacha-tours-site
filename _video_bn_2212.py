# -*- coding: utf-8 -*-
"""Vidéo muette en boucle dans la bannière photo (section.lv-hero-photo) de pages choisies, comme l'accueil
(Moshé 22/12 : « il manque des vidéos de bannière comme à la page home »). La photo reste l'image principale ;
la vidéo n'arrive qu'après le chargement, jamais en économie de données ni si les animations sont réduites,
et se met en pause hors de l'écran. Fichiers : img/video/<nom>-pc.mp4 (1280x720) et <nom>-tel.mp4 (720x1280).
Idempotent.   python _video_bn_2212.py   (depuis site-v5/)"""
import re

PAGES = {"shabbat-in-lyon": "shabbat"}
VIDEO = '<video class="bn-video" data-v="{n}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
JS = """<script>/* BN-VIDEO-2212 */(function(){var v=document.querySelector('.bn-video');if(!v)return;
var c=navigator.connection||{};if(c.saveData||/(^|-)2g$/.test(c.effectiveType||'')||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
function go(){var t=matchMedia('(max-width:899.98px)').matches?'tel':'pc';
var s=document.createElement('source');s.src='/img/video/'+v.dataset.v+'-'+t+'.mp4?v=1';s.type='video/mp4';v.appendChild(s);v.load();
v.addEventListener('playing',function(){v.classList.add('on')},{once:true});var p=v.play();if(p&&p.catch)p.catch(function(){});
if('IntersectionObserver'in window)new IntersectionObserver(function(e){e[0].isIntersecting?v.play().catch(function(){}):v.pause()}).observe(v);}
if(document.readyState==='complete')setTimeout(go,300);else addEventListener('load',function(){setTimeout(go,300)});})();</script>"""
CSS = """
/* BN-VIDEO-2212 */ /* vidéo de bannière des pages photo, posée sur la photo sous le voile (Moshé 22/12) */
html body main>section.lv-hero-photo>video.bn-video{position:absolute !important;inset:0 !important;width:100% !important;height:100% !important;object-fit:cover !important;z-index:0 !important;opacity:0;transition:opacity 1s ease;pointer-events:none;margin:0 !important;max-width:none !important}
html body main>section.lv-hero-photo>video.bn-video.on{opacity:1}
@media (prefers-reduced-motion:reduce){html body main>section.lv-hero-photo>video.bn-video{display:none !important}}
"""
n = 0
for slug, nom in PAGES.items():
    for l in ("", "fr", "es", "he"):
        p = (l + "/" if l else "") + slug + "/index.html"
        h = open(p, encoding="utf-8").read()
        if "bn-video" in h:
            continue
        m = re.search(r'(<section class="lv-hero-photo">\s*<img[^>]*>)', h)
        assert m, p
        h = h[:m.end()] + VIDEO.format(n=nom) + h[m.end():]
        h = h.replace("</body>", JS + "</body>", 1)
        open(p, "w", encoding="utf-8").write(h)
        n += 1
css = open("lv.css", encoding="utf-8").read()
if "/* BN-VIDEO-2212 */" not in css:
    open("lv.css", "w", encoding="utf-8").write(css + CSS)
print(n, "pages")
