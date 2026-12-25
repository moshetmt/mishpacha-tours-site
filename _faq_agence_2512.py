"""FAQ « agence de voyages » de la page À propos : elle disait « visites guidées uniquement » alors que nous organisons des séjours. 4 langues, page, données structurées, .md et source. Idempotent."""
import pathlib
T = {"": ("No. We sell guided tours only. We do not book hotels, flights or transport, and we tell you when we recommend a van or a driver so you can book it yourself.",
          "We do two things. In Lyon, we guide private Jewish tours. In the Alps, your kosher stay, meals and transfers are organised and invoiced by our kosher team based there. We do not book flights."),
     "fr/": ("Non. Nous vendons uniquement des visites guidées. Nous ne réservons ni hôtels, ni vols, ni transports, et nous vous signalons quand nous recommandons un minibus ou un chauffeur afin que vous le réserviez vous-même.",
             "Nous faisons deux choses. À Lyon, nous guidons des visites juives privées. Dans les Alpes, votre séjour casher, vos repas et vos transferts sont organisés et facturés par notre équipe casher sur place. Nous ne réservons pas les vols."),
     "es/": ("No. Vendemos únicamente visitas guiadas. No reservamos hoteles, vuelos ni transporte, y le avisamos cuando recomendamos un vehículo o un conductor para que usted mismo lo contrate.",
             "Hacemos dos cosas. En Lyon, guiamos visitas judías privadas. En los Alpes, su estancia kosher, sus comidas y sus traslados los organiza y factura nuestro equipo kosher en la zona. No reservamos vuelos."),
     "he/": ("לא. אנו מוכרים סיורים מודרכים בלבד. איננו מזמינים מלונות, טיסות או הסעות, ואנו מודיעים לכם כשאנו ממליצים על רכב או נהג, כדי שתוכלו להזמין אותם בעצמכם.",
             "אנו עושים שני דברים. בליון אנו מדריכים סיורים יהודיים פרטיים. באלפים, הצוות שלנו במקום מארגן את החופשה הכשרה, הארוחות וההסעות שלכם, ומוציא את החשבונית. איננו מזמינים טיסות.")}
ici = pathlib.Path(__file__).parent
for l, (avant, apres) in T.items():
    for f in [ici / l / "about/index.html", ici / l / "about/index.md"] + ([ici / "_pages/about.py"] if not l else []):
        s = f.read_bytes().decode("utf-8")
        n = s.count(avant)
        f.write_bytes(s.replace(avant, apres).encode("utf-8"))
        print(f.relative_to(ici), n, "remplacé(s),", s.replace(avant, apres).count(apres), "en place")
