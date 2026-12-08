# -*- coding: utf-8 -*-
"""Deux pages neuves, 08/12/2026, clonées de la fiche visite Memory: the CHRD (gabarit le plus proche : fiche visite de 2 h,
même carte de prix, même déroulé, même FAQ, même rail « autres visites ») :
  /lyon-resistance-and-jewish-history-tour/          (EN)
  /fr/visite-lyon-resistance-histoire-juive/          (FR)
Lancer depuis site-v5 : python -X utf8 _resistance_0812.py   (idempotent : réécrit les 2 pages à partir de la fiche CHRD, qui n'est jamais
modifiée ; régénère leurs index.md par _md_pages.py).
Ne touche à aucune page existante, ni au sitemap, ni aux CSS, ni aux liens entrants, ni aux générateurs globaux.

Sources des faits (aucun fait neuf) :
- durée 2 h, langues EN/FR/ES, 290 € par groupe de 1 à 4, +35 € de la 5e à la 10e, annulation gratuite 24 h, entrée du lieu payée sur place :
  fiches tours/memory-chrd et tours/memory-montluc-neveh-shalom ;
- CHRD = ancien siège de la Gestapo, Lyon 7e ; Montluc = prison où la Gestapo détenait résistants et Juifs avant la déportation, Lyon 3e ;
  les deux visites ne se combinent jamais le même jour : mêmes fiches ;
- rue Sainte-Catherine, rue Juiverie : fiche tours/jewish-lyon ;
- jours : étude 06-reports/2026-12-07-lyon-juif-pour-tous/rapport.md § 7 (CHRD et Montluc ouvrent du mercredi au dimanche, aucune visite le samedi ni
  les jours de fête : mercredi, jeudi, vendredi, dimanche) ;
- WhatsApp de la guide 33767711259 pour les demandes de visite de Lyon : ETAT.md, ligne du 08/12 et _urgences_0712.py.
Aucune promesse d'entrée dans une synagogue, aucun repas casher, aucun « only tour »."""
import html
import io
import json
import os
import re
import subprocess
import sys
import urllib.parse as U

os.chdir(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://mishpachatours.com"
GUIDE = "33767711259"
DATE = "2026-12-08"
SRC = {"en": "tours/memory-chrd/index.html", "fr": "fr/tours/memory-chrd/index.html"}
SLUG = {"en": "lyon-resistance-and-jewish-history-tour", "fr": "fr/visite-lyon-resistance-histoire-juive"}
URL = {l: BASE + "/" + SLUG[l] + "/" for l in SLUG}


def rd(p): return io.open(p, encoding="utf-8", newline="").read()


def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="").write(s)


def sub1(motif, rempl, s, flags=re.S):
    r, n = re.subn(motif, lambda m: rempl, s, count=0, flags=flags)
    assert n == 1, (motif[:80], n)
    return r


def esc(t): return html.escape(t, quote=False)
def escq(t): return html.escape(t, quote=True)


T = {
    "en": dict(
        nom="Lyon Resistance and Jewish history tour",
        sujet="Lyon Resistance and Jewish history tour",
        title="Lyon Resistance and Jewish History Tour | Mishpacha Tours",
        desc="A private 2-hour Resistance and Jewish memory visit in Lyon, at the CHRD or at Montluc. Licensed guide, from 290 € per group of 1 to 4 people. Ask on WhatsApp.",
        ogdesc="A private 2-hour Resistance and Jewish memory visit in Lyon, at the CHRD or at Montluc. Licensed guide, from 290 € per group of 1 to 4 people.",
        eyebrow="Resistance and memory",
        h1="Lyon Resistance and Jewish history",
        sub="Jewish heritage and Resistance walks in Lyon, open to every traveller",
        home="Home", home_url="/", tours="Tours", tours_url="/jewish-lyon-tours/#tours",
        intro=("A private 2-hour visit of Lyon under the Occupation, guided in English, French or Spanish by a licensed guide. You choose the place at booking: "
               "the Centre d’histoire de la résistance et de la déportation (CHRD), housed in the former Gestapo headquarters in Lyon 7e, or the Montluc prison "
               "memorial in Lyon 3e. Your guide tells the story of the Resistance in Lyon and of the city’s Jews during the war. Private visit from 290 € per group "
               "of 1 to 4 people, with free cancellation up to 24 hours before."),
        more="Read more",
        dl=[("Where", "Lyon 7e (CHRD) or Lyon 3e (Montluc)"), ("Duration", "2 hours"), ("Format", "Museum or memorial visit, private group"),
            ("Language", "English, French or Spanish"), ("Days", "Wednesday, Thursday, Friday and Sunday")],
        prix_span="per group, 1 to 4 people",
        prix_small="+35 € per extra person, 5th to 10th. The CHRD and Montluc visits are booked separately and never run on the same day.",
        wa_btn="Ask on WhatsApp",
        note="Same-day reply, never on Shabbat. Free cancellation up to 24 hours before the start time.",
        h_deroule="How the visit <i>unfolds</i>",
        steps=[("Introduction", "Your guide confirms the meeting point on WhatsApp once you book, then sets the history of Lyon under the Occupation before you go in."),
               ("At the CHRD or at Montluc", "At the CHRD, the permanent exhibition on the Resistance and the deportation from Lyon, in the former Gestapo headquarters. At Montluc, the "
                "prison where the Gestapo held resistance fighters and Jews before deportation, then the walk to Neveh Shalom, where we go inside when the community’s security rules allow, and the Institut culturel du judaïsme. "
                "The Jewish dimension of this history is told throughout."),
               ("Time to talk", "We close with time for your questions, at the pace your group needs.")],
        h_savoir="Know before you <i>go</i>",
        inc_h="Included", ninc_h="Not included",
        inc=["A private guide, 2 hours, in English, French or Spanish.",
             "Guiding through the CHRD exhibition or the Montluc memorial, whichever you choose, with the Jewish dimension of the history explained throughout."],
        ninc=["The CHRD or Montluc entry ticket, paid by you on the day.", "Transport to the meeting point.",
              "A security escort. Available on request on any tour, priced separately, quote on demand."],
        h_lieux="Two places to <i>choose</i> from",
        lieux=[("/img/cartes/c-chrd-1.webp", "Inside the CHRD exhibition", "CHRD, Lyon 7e"), ("/img/cartes/c-montluc-1.webp", "Cell block of the Montluc prison memorial", "Montluc, Lyon 3e")],
        h_gar="How we move through <i>Lyon</i>",
        gar=[("Private groups only.", "Your booking is never joined to strangers."),
             ("Discreet routes.", "Routes and meeting points are chosen in advance and kept discreet."),
             ("Security escort on request.", "On any tour, priced separately, quote on demand. Never included in the tour price.")],
        h_faq="Questions before you <i>book</i>",
        faq=[("What is the difference between the CHRD and Montluc visits?",
              "Both last 2 hours and cost the same. The CHRD is a museum in the former Gestapo headquarters, in Lyon 7e. Montluc is the prison memorial in Lyon 3e. "
              "They are booked separately and never run on the same day."),
             ("How much does it cost?", "A private visit from 290 € per group of 1 to 4 people, then +35 € per extra person, 5th to 10th."),
             ("Which days can we visit?",
              "Wednesday, Thursday, Friday and Sunday. The CHRD and Montluc are open Wednesday to Sunday, and we never guide on Saturdays or on Jewish holidays. "
              "Times are confirmed on WhatsApp."),
             ("Is the entry ticket included?", "No, the CHRD or Montluc entry ticket is paid by you on the day. Your guide tells you the current rate before you go in."),
             ("Which languages can the visit be in?", "English, French or Spanish. Tell us your preferred language when you write."),
             ("Where do we meet?", "Your guide confirms the meeting point on WhatsApp once you book."),
             ("Can I cancel if my plans change?", "Yes, free cancellation up to 24 hours before the start time.")],
        h_autres="Other <i>Mishpacha</i> tours",
        tag_m="Memory", tag_v="City walk",
        cartes=[("/tours/memory-chrd/", "/img/cartes/c-chrd-1.webp", "Memory", "Memory: the CHRD", "A private visit of the Centre d’histoire de la résistance et de la déportation", "290 €", "per group, 1 to 4 people"),
                ("/tours/memory-montluc-neveh-shalom/", "/img/cartes/c-montluc-1.webp", "Memory", "Memory: Montluc and Neveh Shalom", "A private walk from the Montluc memorial to Neveh Shalom", "290 €", "per group, 1 to 4 people"),
                ("/tours/jewish-lyon/", "/img/cartes/c-traboule-1.webp", "City walk", "Jewish Lyon", "A private 2-hour walk from rue Juiverie in Vieux Lyon to rue Sainte-Catherine", "290 €", "per group, 1 to 4 people"),
                ("/tours/izieu/", "/img/cartes/c-izieu-8.webp", "Day trip", "Izieu", "A full day at the Maison d’Izieu, one hour from Lyon", "from 990 €", "quote on request")],
        h_ticket="Ready to <i>book</i> the Lyon Resistance tour?",
        plan="Plan your trip", plan_url="/plan-your-trip/?i=d", wa_alt="Or message us on WhatsApp",
        wa_text=("Hello Mishpacha Tours, I am reading “Lyon Resistance and Jewish history tour”. I would like to ask about a private Resistance and memory visit in Lyon. "
                 "Dates: / Number of people: / Preferred language: / CHRD or Montluc:"),
        bc_home="Home", bc_tours="Tours",
        trip_desc=("A private 2-hour Resistance and Jewish memory visit in Lyon, at the CHRD or at Montluc, guided in English, French or Spanish, from 290 € per group of 1 to 4 people "
                   "(+35 € per extra person up to 10), with free cancellation up to 24 hours before."),
        offer_desc="From 290 € per group, 1 to 4 people. +35 € per extra person, 5th to 10th. Entry ticket paid on the day.",
        itin=["Meeting and introduction", "At the CHRD or at Montluc", "Time to talk"],
        ttype="History and heritage travellers", lang_code="en",
    ),
    "fr": dict(
        nom="Visite Résistance et histoire juive de Lyon",
        sujet="Visite Résistance et histoire juive de Lyon",
        title="Visite Résistance et histoire juive de Lyon | Mishpacha Tours",
        desc="Une visite privée de 2 h sur la Résistance et la mémoire juive à Lyon, au CHRD ou à Montluc. Guide-conférencière, dès 290 € par groupe de 1 à 4 personnes. Réservation sur WhatsApp.",
        ogdesc="Une visite privée de 2 h sur la Résistance et la mémoire juive à Lyon, au CHRD ou à Montluc. Guide-conférencière, dès 290 € par groupe de 1 à 4 personnes.",
        eyebrow="Résistance et mémoire",
        h1="Résistance et histoire juive de Lyon",
        sub="Patrimoine juif et Résistance à Lyon, ouvert à tous",
        home="Accueil", home_url="/fr/", tours="Visites", tours_url="/fr/jewish-lyon-tours/#tours",
        intro=("Une visite privée de 2 h dans Lyon sous l’Occupation, guidée en anglais, en français ou en espagnol par une guide-conférencière. Vous choisissez le lieu à la réservation : "
               "le Centre d’histoire de la résistance et de la déportation (CHRD), installé dans l’ancien siège de la Gestapo à Lyon 7e, ou le mémorial de la prison de Montluc "
               "à Lyon 3e. Votre guide raconte la Résistance à Lyon et le sort des Juifs de la ville pendant la guerre. Visite privée dès 290 € par groupe de 1 à 4 personnes, "
               "annulation gratuite jusqu’à 24 heures avant."),
        more="Lire la suite",
        dl=[("Lieu", "Lyon 7e (CHRD) ou Lyon 3e (Montluc)"), ("Durée", "2 h"), ("Format", "Visite de musée ou de mémorial, groupe privé"),
            ("Langue", "Anglais, français ou espagnol"), ("Jours", "Mercredi, jeudi, vendredi et dimanche")],
        prix_span="par groupe, de 1 à 4 personnes",
        prix_small="+35 € par personne supplémentaire, de la 5e à la 10e. Les visites du CHRD et de Montluc se réservent séparément et n’ont jamais lieu le même jour.",
        wa_btn="Demander sur WhatsApp",
        note="Réponse dans la journée, jamais le Shabbat. Annulation gratuite jusqu’à 24 heures avant l’heure de début.",
        h_deroule="Déroulement de la <i>visite</i>",
        steps=[("Introduction", "Votre guide confirme le point de rendez-vous sur WhatsApp après la réservation, puis pose le cadre de l’histoire de Lyon sous l’Occupation avant l’entrée."),
               ("Au CHRD ou à Montluc", "Au CHRD, l’exposition permanente sur la Résistance et la déportation depuis Lyon, dans l’ancien siège de la Gestapo. À Montluc, "
                "la prison où la Gestapo détenait résistants et Juifs avant leur déportation, puis la marche jusqu’à Neveh Shalom, où nous entrons quand la sécurité de la communauté le permet, et l’Institut culturel du judaïsme. "
                "La dimension juive de cette histoire est racontée tout au long de la visite."),
               ("Un temps d’échange", "Nous terminons par un temps pour vos questions, au rythme de votre groupe.")],
        h_savoir="À savoir avant de <i>partir</i>",
        inc_h="Compris", ninc_h="Non compris",
        inc=["Une guide privée, 2 h, en anglais, en français ou en espagnol.",
             "La visite guidée de l’exposition du CHRD ou du mémorial de Montluc, selon votre choix, avec la dimension juive de cette histoire expliquée tout au long."],
        ninc=["Le billet d’entrée du CHRD ou de Montluc, payé par vos soins sur place.", "Le transport jusqu’au point de rendez-vous.",
              "Une escorte de sécurité. Disponible sur demande pour toute visite, facturée à part, sur devis."],
        h_lieux="Deux lieux au <i>choix</i>",
        lieux=[("/img/cartes/c-chrd-1.webp", "Dans l’exposition du CHRD", "CHRD, Lyon 7e"), ("/img/cartes/c-montluc-1.webp", "Coursive du mémorial de la prison de Montluc", "Montluc, Lyon 3e")],
        h_gar="Notre façon de circuler à <i>Lyon</i>",
        gar=[("Groupes privés uniquement.", "Votre réservation n’est jamais associée à d’autres voyageurs."),
             ("Itinéraires discrets.", "Les itinéraires et les points de rendez-vous sont choisis à l’avance et restent discrets."),
             ("Escorte de sécurité sur demande.", "Pour toute visite, facturée à part, sur devis. Jamais comprise dans le prix de la visite.")],
        h_faq="Questions avant de <i>réserver</i>",
        faq=[("Quelle différence entre la visite du CHRD et celle de Montluc ?",
              "Les deux durent 2 h et coûtent le même prix. Le CHRD est un musée installé dans l’ancien siège de la Gestapo, à Lyon 7e. Montluc est le mémorial de la prison, à Lyon 3e. "
              "Elles se réservent séparément et n’ont jamais lieu le même jour."),
             ("Combien ça coûte ?", "Une visite privée dès 290 € par groupe de 1 à 4 personnes, puis +35 € par personne supplémentaire, de la 5e à la 10e."),
             ("Quels jours peut-on visiter ?",
              "Le mercredi, le jeudi, le vendredi et le dimanche. Le CHRD et Montluc ouvrent du mercredi au dimanche, et nous ne guidons jamais le samedi ni les jours de fête juive. "
              "Les horaires se confirment sur WhatsApp."),
             ("Le billet d’entrée est-il compris ?", "Non, le billet d’entrée du CHRD ou de Montluc est payé par vos soins sur place. Votre guide vous indique le tarif en vigueur avant l’entrée."),
             ("En quelles langues se fait la visite ?", "En anglais, en français ou en espagnol. Indiquez la langue souhaitée dans votre message."),
             ("Où se retrouve-t-on ?", "Votre guide confirme le point de rendez-vous sur WhatsApp après la réservation."),
             ("Puis-je annuler si mes plans changent ?", "Oui, annulation gratuite jusqu’à 24 heures avant l’heure de début.")],
        h_autres="Nos autres visites <i>Mishpacha</i>",
        tag_m="Mémoire", tag_v="Visite de ville",
        cartes=[("/fr/tours/memory-chrd/", "/img/cartes/c-chrd-1.webp", "Mémoire", "Mémoire : le CHRD", "Une visite privée du Centre d’histoire de la résistance et de la déportation", "290 €", "par groupe, de 1 à 4 personnes"),
                ("/fr/tours/memory-montluc-neveh-shalom/", "/img/cartes/c-montluc-1.webp", "Mémoire", "Mémoire : Montluc et Neveh Shalom", "Une marche privée du mémorial de Montluc à Neveh Shalom", "290 €", "par groupe, de 1 à 4 personnes"),
                ("/fr/tours/jewish-lyon/", "/img/cartes/c-traboule-1.webp", "Visite de ville", "Visite juive à Lyon", "Une marche privée de 2 h, de la rue Juiverie dans le Vieux Lyon à la rue Sainte-Catherine", "290 €", "par groupe, de 1 à 4 personnes"),
                ("/fr/tours/izieu/", "/img/cartes/c-izieu-8.webp", "Excursion", "Izieu", "Une journée à la Maison d’Izieu, à une heure de Lyon", "à partir de 990 €", "sur devis")],
        h_ticket="Prêts à <i>réserver</i> la visite Résistance de Lyon ?",
        plan="Personnaliser mon séjour", plan_url="/fr/plan-your-trip/?i=d", wa_alt="Ou écrivez-nous sur WhatsApp",
        wa_text=("Bonjour Mishpacha Tours, je lis « Visite Résistance et histoire juive de Lyon ». Je souhaite me renseigner sur une visite privée Résistance et mémoire à Lyon. "
                 "Dates : / Nombre de personnes : / Langue souhaitée : / CHRD ou Montluc :"),
        bc_home="Accueil", bc_tours="Visites",
        trip_desc=("Une visite privée de 2 h sur la Résistance et la mémoire juive à Lyon, au CHRD ou à Montluc, guidée en anglais, en français ou en espagnol, dès 290 € par groupe "
                   "de 1 à 4 personnes (+35 € par personne supplémentaire jusqu’à 10), annulation gratuite jusqu’à 24 heures avant."),
        offer_desc="Dès 290 € par groupe, de 1 à 4 personnes. +35 € par personne supplémentaire, de la 5e à la 10e. Billet d’entrée payé sur place.",
        itin=["Rendez-vous et introduction", "Au CHRD ou à Montluc", "Un temps d’échange"],
        ttype="Voyageurs intéressés par l’histoire et le patrimoine", lang_code="fr",
    ),
}


def wa_url(l): return "https://wa.me/" + GUIDE + "?text=" + U.quote(T[l]["wa_text"], safe="")


def ld(l):
    t = T[l]
    u = URL[l]
    data = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["bc_home"], "item": BASE + t["home_url"]},
            {"@type": "ListItem", "position": 2, "name": t["bc_tours"], "item": BASE + "/#tours" if l == "en" else BASE + "/fr/#tours"},
            {"@type": "ListItem", "position": 3, "name": t["nom"], "item": u}]},
        {"@context": "https://schema.org", "@type": "WebPage", "@id": u, "url": u, "name": t["title"], "description": t["desc"], "inLanguage": l,
         "dateModified": DATE, "author": {"@id": BASE + "/#organization"}, "publisher": {"@id": BASE + "/#organization"},
         "isPartOf": {"@type": "WebSite", "url": BASE + "/", "name": "Mishpacha Tours"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]},
        {"@context": "https://schema.org", "@type": "TouristTrip", "@id": u + "#trip", "name": t["title"].split(" | ")[0], "description": t["trip_desc"], "url": u,
         "image": BASE + "/img/c-chrd-1.jpg", "touristType": t["ttype"], "inLanguage": ["en", "fr", "es"], "provider": {"@id": BASE + "/#organization"},
         "itinerary": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "item": {"@type": "Place", "name": n}} for i, n in enumerate(t["itin"])]},
         "offers": {"@type": "Offer", "url": u, "priceCurrency": "EUR", "availability": "https://schema.org/InStock", "description": t["offer_desc"], "price": "290",
                    "priceSpecification": {"@type": "UnitPriceSpecification", "price": "290", "priceCurrency": "EUR",
                                           "unitText": "per group, 1 to 4 people" if l == "en" else "par groupe, de 1 à 4 personnes"}}},
    ]
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def main_html(l, svg_btn, svg_wa, ticket_img):
    t = T[l]
    wa = wa_url(l)
    dl = "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in t["dl"])
    steps = "".join(f"<li><b>{i + 1}</b><div><h3>{esc(h)}</h3><p>{esc(p)}</p></div></li>" for i, (h, p) in enumerate(t["steps"]))
    inc = "".join(f"<li>{esc(x)}</li>" for x in t["inc"])
    ninc = "".join(f"<li>{esc(x)}</li>" for x in t["ninc"])
    lieux = "".join(f'<figure><img src="{u}" alt="{escq(a)}" loading="lazy" width="900" height="1100"><figcaption>{esc(c)}</figcaption></figure>' for u, a, c in t["lieux"])
    gar = "".join(f"<li><b>{esc(a)}</b> {esc(b)}</li>" for a, b in t["gar"])
    faq = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faq"])
    cartes = "".join(
        f'<a class="carte autre" href="{h}"><div class="photo"><img src="{im}" alt="" loading="lazy"><span class="tag">{esc(tag)}</span></div>'
        f'<div class="corps"><h3>{esc(n)}</h3><p class="ital">{esc(d)}</p><p class="prix"><b>{p}</b> <span>{esc(s)}</span></p></div></a>'
        for h, im, tag, n, d, p, s in t["cartes"])
    return f"""<main>
<section class="hero bn-fiche">
  <img src="/img/h/c-chrd-1-960.webp" srcset="/img/h/c-chrd-1-640.webp 640w, /img/h/c-chrd-1-960.webp 960w, /img/h/c-chrd-1-1600.webp 1600w" sizes="100vw" alt="" fetchpriority="high">
  <div class="hero-texte"><p class="lv-eyebrow">{esc(t["eyebrow"])}</p><h1>{esc(t["h1"])}<br><i>{esc(t["sub"])}</i></h1></div>
</section><!--BN-0511--><div class="bn-fil wrap"><p class="fil"><a href="{t["home_url"]}">{esc(t["home"])}</a> / <a href="{t["tours_url"]}">{esc(t["tours"])}</a> / {esc(t["nom"])}</p></div><!--BN-1611-->
<section class="fiche-hero fiche-suite">
  <div class="fiche-texte">
    <p class="intro-fiche dk-intro">{esc(t["intro"])}</p><button class="dk dk-plus" type="button" aria-expanded="false" onclick="this.previousElementSibling.classList.add('dk-ouvert');this.remove()">{esc(t["more"])}</button>
  </div>
  <aside class="fiche-carte">
    <dl>
      {dl}
    </dl>
    <p class="fiche-prix"><b>290 €</b><span>{esc(t["prix_span"])}</span><small>{esc(t["prix_small"])}</small></p>
    <a class="btn-noir large" href="{wa}" rel="noopener">{svg_btn}{esc(t["wa_btn"])}</a>
    <p class="fiche-note">{esc(t["note"])}</p>
  </aside>
</section>

<section class="ss wrap deroule">
  <h2>{t["h_deroule"]}</h2>
  <ol>{steps}</ol>
</section>

<section class="ss beige">
  <div class="wrap inclus">
    <h2 class="centre">{t["h_savoir"]}</h2>
    <div class="deux-cartes">
      <div><h3>{esc(t["inc_h"])}</h3><ul>{inc}</ul></div>
      <div><h3>{esc(t["ninc_h"])}</h3><ul>{ninc}</ul></div>
    </div>
  </div>
</section>

<section class="ss wrap" id="places">
  <h2 class="centre">{t["h_lieux"]}</h2>
  <div class="lieux-galerie">{lieux}</div>
</section>

<section class="ss wrap garanties-fiche">
  <h2>{t["h_gar"]}</h2>
  <ul>
    {gar}
  </ul>
</section>

<section class="ss wrap faq">
  <h2 class="centre">{t["h_faq"]}</h2>
  {faq}
</section>

<section class="ss beige">
  <div class="wrap centre"><h2>{t["h_autres"]}</h2></div>
  <div class="rail autres">{cartes}</div>
</section>

<div class="ticket-zone" id="book">
  <div class="ticket">
    <h2>{ticket_img}{t["h_ticket"]}</h2>
    <p class="ticket-plan"><a class="btn-noir" href="{t["plan_url"]}">{esc(t["plan"])}</a></p>
    <a class="wa" href="{wa}" rel="noopener">{svg_wa}{esc(t["wa_alt"])}</a>
  </div>
</div>
"""


def build(l):
    t = T[l]
    s = rd(SRC[l])
    if l == "en":
        s = s.replace('"../../', '"/')
    i, j = s.index("<main>"), s.index("</main>")
    pre, mid, post = s[:i], s[i:j], s[j:]
    svg_btn = re.search(r'<a class="btn-noir large"[^>]*>(<svg.*?</svg>)', mid, re.S).group(1)
    svg_wa = re.search(r'<a class="wa"[^>]*>(<svg.*?</svg>)', mid, re.S).group(1)
    ticket_img = re.search(r'<img class="ticket-hassid"[^>]*>', mid).group(0)
    u = URL[l]
    # --- <head>
    pre = sub1(r"<title>.*?</title>", f"<title>{escq(t['title'])}</title>", pre)
    pre = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escq(t["desc"])}">', pre)
    pre = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{u}">', pre)
    pre = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{escq(t["title"])}">', pre)
    pre = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{escq(t["ogdesc"])}">', pre)
    pre = sub1(r'<script type="application/ld\+json">.*?</script>', ld(l), pre)
    hl = (f'<link rel="alternate" hreflang="en" href="{URL["en"]}">\n<link rel="alternate" hreflang="x-default" href="{URL["en"]}">\n'
          f'<link rel="alternate" hreflang="fr" href="{URL["fr"]}">\n')
    pre = sub1(r'(?:<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*)+', hl, pre)
    pre, n = re.subn(r'(<body class="[^"]*") data-wa-sujet="[^"]*">', lambda m: m.group(1) + ' data-wa-sujet="%s">' % escq(t["sujet"]), pre)
    assert n == 1, "body"
    # --- sélecteur de langue : EN et FR seulement
    def langue(m):
        blk = m.group(0)
        summ = re.search(r"<summary.*?</summary>", blk, re.S).group(0)
        summ = re.sub(r'aria-label="[^"]*"', 'aria-label="%s, language: %s"' % (("EN", "English") if l == "en" else ("FR", "Français")), summ)
        summ = re.sub(r'<span class="mt-code">[A-Z]+</span>', '<span class="mt-code">%s</span>' % l.upper(), summ)
        lis = []
        for code, nom, fl, href, extra in (("en", "English", "gb", "/" + SLUG["en"] + "/", ""), ("fr", "Français", "fr", "/" + SLUG["fr"] + "/", ' lang="fr"')):
            cur = ' aria-current="true"' if code == l else ""
            lis.append(f'<li><a href="{href}" hreflang="{code}"{extra}{cur}><span class="mt-drapeau mt-fl-{fl}" aria-hidden="true"></span>'
                       f'<span class="mt-code">{code.upper()}</span><span class="mt-nom">{nom}</span></a></li>')
        return '<details class="mt-langue">' + summ + "<ul>" + "".join(lis) + "</ul></details>"
    pre, n = re.subn(r'<details class="mt-langue">.*?</details>', langue, pre, count=1, flags=re.S)
    assert n == 1, "langue"
    # --- WhatsApp : tout lien de la page va à la guide, avec le message de la page
    wa = wa_url(l)
    wre = re.compile(r"https://wa\.me/\d+\?text=[^\"'\s<>`]*")
    pre, post = wre.sub(wa, pre), wre.sub(wa, post)
    # code mort du « chercheur » (pas d'élément #chercheur sur la page) : sujet remplacé pour qu'aucun nom de fiche ne subsiste
    for old in ("Memory tour, CHRD", "Mémoire : le CHRD", "Memory: the CHRD"):
        post = post.replace(old, t["sujet"])
    out = pre + main_html(l, svg_btn, svg_wa, ticket_img) + post
    return out


def main():
    outs = []
    for l in ("en", "fr"):
        h = build(l)
        assert '"../' not in h, "chemin relatif restant"
        assert "memory-chrd" not in h.replace("/tours/memory-chrd/", "").replace("/fr/tours/memory-chrd/", ""), "résidu memory-chrd"
        wr(os.path.join(SLUG[l], "index.html"), h)
        outs.append(SLUG[l])
        print("ok", SLUG[l], len(h))
    r = subprocess.run([sys.executable, "-X", "utf8", "_md_pages.py", *outs], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout, r.stderr[-400:])


if __name__ == "__main__":
    main()
