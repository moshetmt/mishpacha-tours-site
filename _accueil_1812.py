# -*- coding: utf-8 -*-
"""Accueil, retours de Moshé du 18/12 (disposition 3 validée) : zone services = rangée de photos
(une page par service) puis lignes sans photo ; zone voyages allégée ; chevron à la place du bouton carré ;
photo de carte du chalet King David. Idempotent. À lancer après _marron_1812.py."""
import io, re, urllib.parse

C = "#2E1A10"
Q = "html body.lv" + "".join(":not(#ac%d)" % i for i in range(1, 23))

# (clé, page, photo)
PHOTOS = [
    ("chef", "/private-kosher-chef-alps/", "/img/cartes/reve-chef.webp"),
    ("repas", "/kosher-meals-delivered-alps/", "/img/repas/diner-800.webp"),
    ("chabbat", "/shabbat-holiday-meals-alps/", "/img/repas/chabbat-soir-800.webp"),
    ("pizza", "/kosher-services-french-alps/", "/img/repas/pizza-800.webp"),
    ("ski", "/kosher-ski-holidays-french-alps/", "/img/cartes/reve-ski.webp"),
    ("activites", "/activities-alps-kosher-families/", "/img/cartes/reve-traineau.webp"),
    ("spa", "/spa-massage-alps/", "/img/chalet/min/megeve-spa-mont-blanc-672.webp"),
    ("van", "/kosher-van-transfers/", "/img/h/st-val-thorens-960.webp"),
]
LIGNES = [("minyan", "/minyan-sefer-torah-alps/"), ("securite", None)]

T = {
    "": {"e": "Services", "h": "Everything around <i>your chalet</i>",
         "chef": ("Private chef", "In your chalet"), "repas": ("Meals delivered", "Chalet or hotel"),
         "chabbat": ("Shabbat table", "Ready before Shabbat"), "pizza": ("Pizza evening", "A pizzaiolo at the chalet"),
         "ski": ("Ski lessons and passes", "Booked for you"), "activites": ("Family activities", "Dog sledding and more"),
         "spa": ("Spa and massage", "At the chalet"), "van": ("Private van", "From the airport to the chalet"),
         "minyan": ("Minyan and Sefer Torah", "In your resort"), "securite": ("Discreet security", "On request, on WhatsApp"),
         "wa": "Hello Mishpacha Tours, I would like discreet security for our stay."},
    "/fr": {"e": "Services", "h": "Tout autour de <i>votre chalet</i>",
            "chef": ("Chef privé", "Dans votre chalet"), "repas": ("Repas livrés", "Chalet ou hôtel"),
            "chabbat": ("Table de Chabbat", "Prête avant Chabbat"), "pizza": ("Soirée pizza", "Un pizzaïolo au chalet"),
            "ski": ("Cours de ski et forfaits", "Réservés pour vous"), "activites": ("Activités en famille", "Chiens de traîneau et plus"),
            "spa": ("Spa et massage", "Au chalet"), "van": ("Van privé", "De l'aéroport au chalet"),
            "minyan": ("Minyan et Sefer Torah", "Dans votre station"), "securite": ("Sécurité discrète", "Sur demande, par WhatsApp"),
            "wa": "Bonjour Mishpacha Tours, je souhaite une sécurité discrète pour notre séjour."},
    "/es": {"e": "Servicios", "h": "Todo alrededor de <i>su chalet</i>",
            "chef": ("Chef privado", "En su chalet"), "repas": ("Comidas a domicilio", "Chalet u hotel"),
            "chabbat": ("Mesa de Shabat", "Lista antes de Shabat"), "pizza": ("Noche de pizza", "Un pizzero en el chalet"),
            "ski": ("Clases de esquí y forfaits", "Reservados para usted"), "activites": ("Actividades en familia", "Trineo de perros y más"),
            "spa": ("Spa y masaje", "En el chalet"), "van": ("Van privado", "Del aeropuerto al chalet"),
            "minyan": ("Minyán y Sefer Torá", "En su estación"), "securite": ("Seguridad discreta", "A petición, por WhatsApp"),
            "wa": "Hola Mishpacha Tours, deseo seguridad discreta para nuestra estancia."},
    "/he": {"e": "שירותים", "h": "כל מה שמסביב <i>לצ'אלה</i>",
            "chef": ("שף פרטי", "בצ'אלה שלכם"), "repas": ("ארוחות במשלוח", "לצ'אלה או למלון"),
            "chabbat": ("שולחן שבת", "מוכן לפני שבת"), "pizza": ("ערב פיצה", "פיצאיולו בצ'אלה"),
            "ski": ("שיעורי סקי וסקי-פס", "מוזמנים עבורכם"), "activites": ("פעילויות למשפחה", "מזחלת כלבים ועוד"),
            "spa": ("ספא ועיסוי", "בצ'אלה"), "van": ("ואן פרטי", "משדה התעופה לצ'אלה"),
            "minyan": ("מניין וספר תורה", "באתר הסקי שלכם"), "securite": ("אבטחה דיסקרטית", "לפי בקשה, בוואטסאפ"),
            "wa": "שלום Mishpacha Tours, נשמח לאבטחה דיסקרטית בזמן השהות שלנו."},
}


def section(l):
    t = T[l]
    cartes = "".join(
        '<a class="srv-carte" href="%s%s"><img src="%s" alt="" width="672" height="672" loading="lazy" decoding="async"><b>%s</b><i>%s</i></a>'
        % (l, p, img, t[k][0], t[k][1]) for k, p, img in PHOTOS)
    lignes = ""
    for k, p in LIGNES:
        href = (l + p) if p else "https://wa.me/33652092301?text=" + urllib.parse.quote(t["wa"])
        lignes += '<a class="srv-ligne" href="%s"><span><b>%s</b><i>%s</i></span></a>' % (href, t[k][0], t[k][1])
    return ('<section class="ss reve srv" id="services"><!--ACC-1812--><div class="wrap centre"><p class="lv-eyebrow">%s</p><h2>%s</h2></div>'
            '<div class="wrap reve-grille srv-rail">%s</div><div class="wrap srv-lignes">%s</div></section>') % (t["e"], t["h"], cartes, lignes)


K = Q + " main>section.srv"
H1 = Q.replace("html body.lv", "html body.lv.lv-plein:not(.menu-ouvert)", 1)
H2 = Q.replace("html body.lv", "html body.lv:not(.lv-transp):not(.menu-ouvert)", 1)
CSS = f"""
/* ===ACC-1812=== accueil, retours de Moshe du 18/12 */
{K}{{padding:44px 0 36px !important;background:#FFFFFF !important}}
{K} h2{{margin-bottom:26px !important}}
{K} .srv-rail{{display:flex !important;gap:12px !important;overflow-x:auto !important;scroll-snap-type:x mandatory !important;padding:0 24px !important;scrollbar-width:none !important;grid-template-columns:none !important}}
{K} .srv-rail::-webkit-scrollbar{{display:none !important}}
{K} .srv-rail>.srv-carte{{flex:0 0 40% !important;scroll-snap-align:start !important;display:block !important;text-decoration:none !important;min-width:0 !important}}
{K} .srv-carte img{{position:static !important;inset:auto !important;transform:none !important;display:block !important;width:100% !important;height:auto !important;aspect-ratio:1/1 !important;object-fit:cover !important}}
{K} .srv-carte b{{display:block !important;margin-top:9px !important;font:500 12.5px/1.3 Jost,Heebo,sans-serif !important;letter-spacing:.1em !important;text-transform:uppercase !important;color:{C} !important}}
{K} .srv-carte i,{K} .srv-ligne i{{display:block !important;font:400 12px/1.4 Jost,Heebo,sans-serif !important;font-style:normal !important;color:#7A6440 !important;margin-top:2px !important}}
{K} .srv-lignes{{margin-top:22px !important;padding:0 24px !important}}
{K} .srv-ligne{{display:flex !important;align-items:center !important;justify-content:space-between !important;gap:12px !important;padding:15px 2px !important;border-bottom:1px solid rgba(168,143,94,.4) !important;text-decoration:none !important}}
{K} .srv-ligne:first-child{{border-top:1px solid rgba(168,143,94,.4) !important}}
{K} .srv-ligne b{{display:block !important;font:500 14px/1.3 Jost,Heebo,sans-serif !important;letter-spacing:.1em !important;text-transform:uppercase !important;color:{C} !important}}
{K} .srv-ligne::after{{content:"" !important;flex:0 0 auto !important;width:7px !important;height:7px !important;margin-inline-end:6px !important;border-top:1.5px solid #A88F5E !important;border-right:1.5px solid #A88F5E !important;transform:rotate(45deg) !important}}
{K} .srv-ligne:dir(rtl)::after{{transform:rotate(-135deg) !important}}
@media (min-width:701px){{
{K} .srv-rail{{display:grid !important;grid-template-columns:repeat(4,1fr) !important;gap:28px 16px !important;overflow:visible !important;max-width:1180px !important;margin-inline:auto !important}}
{K} .srv-rail>.srv-carte{{flex:none !important}}
{K} .srv-lignes{{max-width:1180px !important;margin-inline:auto !important;display:grid !important;grid-template-columns:1fr 1fr !important;gap:0 32px !important}}
{K} .srv-ligne:nth-child(2){{border-top:1px solid rgba(168,143,94,.4) !important}}
}}
/* zone voyages au telephone : petit chevron a la place du bouton carre, stations sur une ligne a faire glisser */
@media (max-width:700px){{
{Q} #trips .ac-portes .hub-carte .photo::after{{display:none !important;content:none !important}}
{Q} #trips .ac-portes .hub-carte h3{{display:flex !important;align-items:center !important;justify-content:space-between !important;gap:8px !important}}
{Q} #trips .ac-portes .hub-carte h3::after{{content:"" !important;flex:0 0 auto !important;width:7px !important;height:7px !important;margin-inline-end:4px !important;border-top:1.5px solid #A88F5E !important;border-right:1.5px solid #A88F5E !important;transform:rotate(45deg) !important}}
{Q} #trips .ac-portes .hub-carte h3:dir(rtl)::after{{transform:rotate(-135deg) !important}}
{Q} #trips ul.ac-stations{{display:flex !important;flex-wrap:nowrap !important;justify-content:flex-start !important;overflow-x:auto !important;scrollbar-width:none !important;margin-inline:-24px !important;padding:0 24px 4px !important}}
{Q} #trips ul.ac-stations::-webkit-scrollbar{{display:none !important}}
{Q} #trips ul.ac-stations li{{flex:0 0 auto !important}}
{Q} #trips ul.ac-stations a{{white-space:nowrap !important}}
{Q} main>section.etapes .wrap{{border-bottom:0 !important;padding-bottom:0 !important}}
}}
/* en-tete blanc sur ordinateur : les liens du menu passent en chocolat (ils restaient blancs sur blanc) */
{H1} header.mt-tete .mt-nav .mt-lien,{H2} header.mt-tete .mt-nav .mt-lien{{color:{C} !important;-webkit-text-fill-color:{C} !important}}
/* audit du 18/12 : en-tete blanc, tout ce qui restait blanc passe en chocolat (bouton, nom sous Winter Prestige, anneau de focus) */
{H1} header.mt-tete .mt-corps>.mt-cta,{H2} header.mt-tete .mt-corps>.mt-cta{{color:{C} !important;-webkit-text-fill-color:{C} !important;border-color:{C} !important;background:transparent !important}}
{H1} header.mt-tete .mt-corps>.mt-cta:hover,{H2} header.mt-tete .mt-corps>.mt-cta:hover{{background:{C} !important;color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important}}
{H1} header.mt-tete .mt-wp-pw-m,{H2} header.mt-tete .mt-wp-pw-m{{color:{C} !important;-webkit-text-fill-color:{C} !important}}
{H1} header.mt-tete .mt-wp-pw,{H2} header.mt-tete .mt-wp-pw{{color:#7A6440 !important;-webkit-text-fill-color:#7A6440 !important}}
{H1} header.mt-tete :focus-visible,{H2} header.mt-tete :focus-visible{{outline-color:{C} !important}}
/* audit : texte sombre ou dore reste sur fond chocolat */
{Q} section.etapes p a{{color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important;text-decoration-color:rgba(255,255,255,.6) !important}}
{Q} .l3-cm-noir .l3-cm-k{{color:#FFFFFF !important;-webkit-text-fill-color:#FFFFFF !important}}
/* fiches chalet (Moshe 18/12 : « oui super separe ») : le filet du bloc « a lire aussi » court sur toute la largeur comme les autres */
{Q} main.lc>.lc-fleches.mr-filet{{border-top:1px solid transparent !important;border-image:linear-gradient(rgba(168,143,94,.5),rgba(168,143,94,.5)) 1/1px 0 0 0/0 100vw !important}}
/* ===/ACC-1812=== */
"""


def main():
    n = 0
    import glob
    kd = re.compile(r'<img src="/img/chalet/min/wp-table-fete-(?:336|672)\.webp"([^>]*?)>')
    for f in glob.glob("**/index.html", recursive=True):
        a = io.open(f, encoding="utf-8", newline="").read()
        b = kd.sub(lambda x: '<img src="/img/chalet/w/wp-salon-1-640.webp"' + re.sub(r' (srcset|sizes)="[^"]*"', "", x.group(1)).replace("Set table", "Living room") + ">", a)
        if b != a:
            io.open(f, "w", encoding="utf-8", newline="").write(b); n += 1
    for l in T:
        f = (l.strip("/") + "/" if l else "") + "index.html"
        a = io.open(f, encoding="utf-8", newline="").read()
        m = re.search(r'<section class="ss reve[^"]*"[^>]*>.*?</section>', a, re.S)
        b = a[:m.start()] + section(l) + a[m.end():]
        # King David : la photo de table montre des bouteilles en plastique, premiere image de la carte = le salon
        b = re.sub(r'<img src="/img/chalet/min/wp-table-fete-672\.webp"([^>]*?)>(?=<svg class="kwp-seau"|</div>)',
                   lambda x: '<img src="/img/chalet/w/wp-salon-1-640.webp"' + re.sub(r' (srcset|sizes)="[^"]*"', "", x.group(1)).replace("Set table", "Living room") + ">", b, count=1)
        if b != a:
            io.open(f, "w", encoding="utf-8", newline="").write(b); n += 1
    c = io.open("lv.css", encoding="utf-8", newline="").read()
    c2 = re.sub(r"\n/\* ===ACC-1812===.*?/\* ===/ACC-1812=== \*/\n", "", c, flags=re.S) + CSS
    if c2 != c:
        io.open("lv.css", "w", encoding="utf-8", newline="").write(c2)
    print("pages modifiees", n, "| css", int(c2 != c))


main()
