# -*- coding: utf-8 -*-
"""Deux promesses corrigées (oui de Moshé du 06/12/2026, Espace, ids mishpacha-promesse-programme-0612
et mishpacha-call-you-back-0612) :
1. « programme jour par jour (avec le prix) » -> « proposition chiffrée sur WhatsApp » (le devis v2 du 31/10
   n'a plus de programme jour par jour) ;
2. « We call you back » -> réponse sur WhatsApp (contact par WhatsApp, jamais d'appel).
4 langues, pages HTML, miroirs .md, llms.txt, JS, JSON et générateurs .py (pour qu'une régénération
ne ramène pas l'ancien texte). Idempotent. À relancer après toute régénération.
    python _promesse_0612.py          applique
    python _promesse_0612.py --sec    compte sans écrire
    python _promesse_0612.py --reste  liste ce qui parle encore de programme jour par jour ou de rappel"""
import io, os, re, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Ordre : les phrases longues avant les courtes qu'elles contiennent.
R = [
    # ---------- EN
    ("Two more minutes on the next page, then a day-by-day programme the same day.",
     "Two more minutes on the next page, then a priced proposal on WhatsApp the same day."),
    ("We send a day-by-day programme the same day.", "We send a priced proposal on WhatsApp the same day."),
    ("A day-by-day programme and one written quote for the whole stay, before you commit to anything.",
     "One priced proposal on WhatsApp for the whole stay, before you commit to anything."),
    ("A day-by-day programme and one written quote, before you commit to anything.",
     "One priced proposal on WhatsApp, before you commit to anything."),
    ("You get one programme", "You get one proposal"),
    ("One WhatsApp request, a day-by-day programme in return.", "One WhatsApp request, a priced proposal in return."),
    ("One request, a day-by-day programme in return.", "One request, a priced proposal on WhatsApp in return."),
    ("You leave with a full programme.", "You leave with a priced proposal."),
    ("Receive your programme", "Receive your proposal"),
    ("Day by day: arrival, ski, meals, Shabbat, minyan, outings and departure, with photos. The price comes at the end.",
     "On WhatsApp: the chalet with photos, what is included, and the price for the whole stay."),
    ("A day-by-day programme for every request", "A priced proposal for every request"),
    ("You get a day-by-day programme with the price.", "You get a priced proposal on WhatsApp."),
    ("We send you a day-by-day programme with the price.", "We send you a priced proposal on WhatsApp."),
    ("You receive a day-by-day programme with the price.", "You receive a priced proposal on WhatsApp."),
    ("Two minutes now help us prepare a precise programme with the price:",
     "Two minutes now help us prepare a precise priced proposal:"),
    ("Send your dates; you receive a day-by-day programme and a written quote the same day.",
     "Send your dates; you receive a priced proposal on WhatsApp the same day."),
    ("A day-by-day programme and a written quote the same day, never on Shabbat.",
     "A priced proposal on WhatsApp the same day, never on Shabbat."),
    ("every request answered with a day-by-day programme, price at the end.",
     "every request answered with a priced proposal on WhatsApp."),
    ("How to call us: every request is answered by a human, with a day-by-day programme and the price at the end.",
     "How to reach us: every request is answered by a human, with a priced proposal on WhatsApp."),
    ("Strictly kosher stays in the Alps, one day-by-day programme.",
     "Strictly kosher stays in the Alps, one priced proposal on WhatsApp."),
    ("We call you back the same day with ideas and prices, never on Shabbat.",
     "We answer on WhatsApp the same day with ideas and prices, never on Shabbat."),
    ("We call you back with ideas and prices.", "We answer on WhatsApp with ideas and prices."),
    # ---------- FR
    ("Encore deux minutes sur la page suivante, puis un programme jour par jour le jour même.",
     "Encore deux minutes sur la page suivante, puis une proposition chiffrée sur WhatsApp le jour même."),
    ("Nous envoyons un programme jour par jour le jour même.",
     "Nous envoyons une proposition chiffrée sur WhatsApp le jour même."),
    ("Un programme jour par jour et un devis écrit pour tout le séjour, avant tout engagement.",
     "Une seule proposition chiffrée sur WhatsApp pour tout le séjour, avant tout engagement."),
    ("Un programme jour par jour et un devis écrit, avant tout engagement.",
     "Une seule proposition chiffrée sur WhatsApp, avant tout engagement."),
    ("Vous recevez un seul programme", "Vous recevez une seule proposition"),
    ("Une demande sur WhatsApp, un programme jour par jour en retour.",
     "Une demande sur WhatsApp, une proposition chiffrée en retour."),
    ("Une demande, un programme jour par jour.", "Une demande, une proposition chiffrée sur WhatsApp."),
    ("Vous repartez avec un programme complet.", "Vous repartez avec une proposition chiffrée."),
    ("Recevez votre programme", "Recevez votre proposition"),
    ("Jour par jour : arrivée, ski, repas, Shabbat, minyan, sorties et départ, avec des photos. Le prix vient à la fin.",
     "Sur WhatsApp : le chalet en photos, ce qui est compris, et le prix pour tout le séjour."),
    ("Un programme jour par jour pour chaque demande", "Une proposition chiffrée pour chaque demande"),
    ("Vous recevez un programme jour par jour avec le prix.", "Vous recevez une proposition chiffrée sur WhatsApp."),
    ("Nous vous envoyons un programme jour par jour avec le prix.",
     "Nous vous envoyons une proposition chiffrée sur WhatsApp."),
    ("Séjours strictement casher dans les Alpes, un programme jour par jour.",
     "Séjours strictement casher dans les Alpes, une proposition chiffrée sur WhatsApp."),
    # ---------- ES
    ("Dos minutos más en la página siguiente y le enviamos un programa día a día el mismo día.",
     "Dos minutos más en la página siguiente y le enviamos una propuesta con precio por WhatsApp el mismo día."),
    ("Enviamos un programa día a día el mismo día.", "Enviamos una propuesta con precio por WhatsApp el mismo día."),
    ("Un programa día a día y un presupuesto por escrito para toda la estancia, antes de comprometerse.",
     "Una sola propuesta con precio por WhatsApp para toda la estancia, antes de comprometerse."),
    ("Un programa día a día y un presupuesto por escrito, antes de comprometerse.",
     "Una sola propuesta con precio por WhatsApp, antes de comprometerse."),
    ("Recibe un programa", "Recibe una propuesta"),
    ("Una solicitud, un programa día a día.", "Una solicitud, una propuesta con precio por WhatsApp."),
    ("Se va con un programa completo.", "Se va con una propuesta con precio."),
    ("Reciba su programa", "Reciba su propuesta"),
    ("Día a día: llegada, esquí, comidas, Shabat, minyan, salidas y regreso, con fotos. El precio viene al final.",
     "Por WhatsApp: el chalé con fotos, lo que está incluido y el precio de toda la estancia."),
    ("Un programa día a día para cada solicitud", "Una propuesta con precio para cada solicitud"),
    ("Recibirá un programa día por día con el precio.", "Recibirá una propuesta con precio por WhatsApp."),
    ("Le enviamos un programa día por día con el precio.", "Le enviamos una propuesta con precio por WhatsApp."),
    ("Un programa día por día.", "Una propuesta con precio por WhatsApp."),
    ("Estancias estrictamente kosher en los Alpes, un programa día a día.",
     "Estancias estrictamente kosher en los Alpes, una propuesta con precio por WhatsApp."),
    # ---------- HE (relecture : 06-reports/2026-12-06-relecture-hebreu-promesse.md)
    ("עוד שתי דקות בעמוד הבא, ואנחנו שולחים תוכנית יום אחר יום באותו יום.",
     "עוד שתי דקות בעמוד הבא, ואנחנו שולחים הצעת מחיר בוואטסאפ באותו יום."),
    ("נשלח באותו יום תוכנית יום אחר יום.", "נשלח באותו יום הצעת מחיר בוואטסאפ."),
    ("תוכנית יום אחר יום והצעת מחיר אחת בכתב לשהייה כולה, לפני שאתם מתחייבים לדבר.",
     "הצעת מחיר אחת בוואטסאפ לשהייה כולה, לפני שאתם מתחייבים לדבר."),
    ("תוכנית יום אחר יום והצעת מחיר אחת בכתב, לפני שאתם מתחייבים לדבר.",
     "הצעת מחיר אחת בוואטסאפ, לפני שאתם מתחייבים לדבר."),
    ("אתם מקבלים תוכנית אחת", "אתם מקבלים הצעה אחת"),
    ("פנייה אחת בוואטסאפ, ובחזרה תוכנית מפורטת יום אחר יום.", "פנייה אחת בוואטסאפ, ובחזרה הצעת מחיר."),
    ("פנייה אחת, ובחזרה תוכנית מפורטת יום אחר יום.", "פנייה אחת, ובחזרה הצעת מחיר בוואטסאפ."),
    ("אתם הולכים עם תוכנית מלאה.", "אתם יוצאים עם הצעת מחיר."),
    ("קבלו את התוכנית", "קבלו את ההצעה"),
    ("יום אחר יום: הגעה, סקי, ארוחות, שבת, מניין, טיולים ויציאה, עם תמונות. המחיר מגיע בסוף.",
     "בוואטסאפ: הצ'אלה בתמונות, מה כלול, והמחיר לשהייה כולה."),
    ("תוכנית מפורטת יום אחר יום לכל בקשה", "הצעת מחיר לכל בקשה"),
    ("אנחנו שולחים לכם תוכנית מפורטת יום אחר יום, עם המחיר.", "אנחנו שולחים לכם הצעת מחיר בוואטסאפ."),
    ("תקבלו תוכנית מפורטת יום אחר יום, עם המחיר.", "תקבלו הצעת מחיר בוואטסאפ."),
    ("בחזרה תוכנית מפורטת יום אחר יום, עם המחיר.", "בחזרה הצעת מחיר בוואטסאפ."),
    ("חופשות כשרות באלפים, תוכנית מפורטת יום אחר יום.", "חופשות כשרות באלפים, הצעת מחיר בוואטסאפ."),
]

RESTE = re.compile(r"day[- ]by[- ]day|jour par jour|d[ií]a (?:a|por) d[ií]a|יום אחר יום|call you back|call back"
                   r"|vous rappel|le llamamos|te llamamos|נתקשר אלי", re.I)
EXT = (".html", ".md", ".txt", ".js", ".json", ".py")
MOI = os.path.basename(__file__)


def fichiers():
    for d, ds, fs in os.walk("."):
        ds[:] = [x for x in ds if x not in ("node_modules", ".git", "img", "fonts", ".vercel")]
        for f in fs:
            if f.endswith(EXT) and f != MOI:
                yield os.path.join(d, f)


def variantes(a, b):
    """La même phrase telle qu'elle s'écrit en HTML (apostrophe typographique, entités)."""
    yield a, b
    if "'" in a or "'" in b:
        yield a.replace("'", "’"), b.replace("'", "’")
        yield a.replace("'", "&#39;"), b.replace("'", "&#39;")
        yield a.replace("'", "\\'"), b.replace("'", "\\'")


if "--reste" in sys.argv:
    n = 0
    for p in fichiers():
        t = open(p, encoding="utf-8", errors="ignore").read()
        for m in RESTE.finditer(t):
            n += 1
            print(p.replace(os.sep, "/"), "|", t[max(0, m.start() - 70):m.end() + 70].replace("\n", " "))
    print(n, "reste(s)")
    sys.exit()

sec = "--sec" in sys.argv
touches, total = 0, 0
for p in fichiers():
    try:
        t = open(p, encoding="utf-8").read()
    except UnicodeDecodeError:
        continue
    u = t
    for a, b in R:
        for x, y in variantes(a, b):
            if x in u:
                total += u.count(x)
                u = u.replace(x, y)
    if u != t:
        touches += 1
        if not sec:
            open(p, "w", encoding="utf-8", newline="").write(u)
print(("à modifier" if sec else "modifiés"), ":", touches, "fichiers,", total, "remplacements")
