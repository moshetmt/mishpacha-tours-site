# -*- coding: utf-8 -*-
"""Deux pages de saison, 06/12/2026, en EN, FR et HE (pas d'espagnol), clonées de la page Pessah :
  /kosher-yeshiva-week-ski-alps/      (yeshiva week, janvier 2027)
  /kosher-february-ski-holidays-alps/ (vacances d'hiver françaises, février 2027)
Lancer depuis site-v5 : python _saison_0612.py   (idempotent : réécrit les 6 pages à partir de la page Pessah, marqueurs
<!--SAISON-0612-->, puis régénère leurs index.md par _md_pages.py).
Ne touche à aucune page existante, ni au sitemap, ni aux CSS, ni aux générateurs globaux.

Faits (relevés le 06/12/2026) :
- yeshiva week : écoles juives américaines en vacances du jeudi 14 au dimanche 24 janvier 2027 ou du jeudi 21 au dimanche
  31 janvier 2027 selon l'école (calendrier du Jewish Education Project, fourni par Moshé, non rouvert) ;
- vacances d'hiver 2027, service-public.gouv.fr https://www.service-public.gouv.fr/particuliers/vosdroits/F31952 :
  zone A samedi 13 février au lundi 1er mars, zone B samedi 20 février au lundi 8 mars, zone C samedi 6 au lundi 22 février ;
  confirmé aussi par l'arrêté du 22 octobre 2025 (Légifrance). Aucune date de half term britannique n'est écrite.
- aucun prix, aucune disponibilité, aucun nombre de chalets ; formule de cacherout recopiée des pages services."""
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
SRC = "kosher-pesach-french-alps"
A, Z = "<!--SAISON-0612-->", "<!--/SAISON-0612-->"
DATE = "2026-12-06"
PREFIX = {"en": "", "fr": "fr/", "he": "he/"}
URLPRE = {"en": "/", "fr": "/fr/", "he": "/he/"}
SP_URL = "https://www.service-public.gouv.fr/particuliers/vosdroits/F31952"
SP_TXT = "service-public.gouv.fr"

CACHER = {"en": "Kosher lamehadrin, certified by Beth Habad Grenoble‑Alpes",
          "fr": "Cacher lamehadrin, certifié par le Beth Habad de Grenoble‑Alpes",
          "he": "כשר למהדרין בהשגחת בית חב״ד גרנובל-אלפים"}
OLD_PHRASE = {"en": "We are planning Pesach in the Alps.", "fr": "Nous préparons Pessah dans les Alpes.",
              "he": "אנחנו מתכננים פסח באלפים."}


def rd(p): return io.open(p, encoding="utf-8", newline="").read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="").write(s)


def sub1(motif, rempl, s, flags=re.S):
    r, n = re.subn(motif, rempl, s, flags=flags)
    assert n == 1, (motif[:90], n)
    return r


# ---------------------------------------------------------------- texte riche : [[slug|texte]] et {{url|texte}}
LTR_RE = re.compile(r"([A-Za-z](?:[A-Za-z' .\-]*[A-Za-z])?|\d[\d .:\-]*\d|\d)")
TOK = re.compile(r"\[\[(.+?)\|(.+?)\]\]|\{\{(.+?)\|(.+?)\}\}")
USED_LINKS = []


def ltr(l, s):
    return s if l != "he" else LTR_RE.sub(r'<span dir="ltr">\1</span>', s)


def rich(l, s):
    out, pos = [], 0
    for m in TOK.finditer(s):
        out.append(ltr(l, s[pos:m.start()]))
        if m.group(1):
            USED_LINKS.append((l, m.group(1)))
            out.append(f'<a href="{URLPRE[l]}{m.group(1)}/">{ltr(l, m.group(2))}</a>')
        else:
            out.append(f'<a href="{m.group(3)}" rel="noopener">{ltr(l, m.group(4))}</a>')
        pos = m.end()
    out.append(ltr(l, s[pos:]))
    return "".join(out)


def plain(s):
    return TOK.sub(lambda m: m.group(2) or m.group(4), s)


def cartes(l, items):
    return '<ul class="dk-cartes">' + "".join(
        f'<li class="dk-sans-ico"><b>{ltr(l, b)}</b> {rich(l, t)}</li>' for b, t in items) + "</ul>"


def h2(l, a, b):
    return f"<h2>{ltr(l, a)}<i>{ltr(l, b)}</i></h2>"


# ---------------------------------------------------------------- contenus
# Clés communes à chaque page et langue :
# title, desc, crumb, h1 (2 lignes), alt, wa (phrase), bn, phrase, cols (3), para,
# A (h2 a, b, p, cartes, extra), B (h2 a, b, p1, p2), C (h2 a, b, cartes), D (h2 a, b, p, steps),
# faq (4), final (h2 a, h2 b, p, small), svc (name, type), hero (image)
LINKS_B = {
    "en": "See [[kosher-chalets|all our kosher chalets]] or start from a resort: [[kosher-val-thorens|Val Thorens]], [[kosher-courchevel|Courchevel]], [[kosher-les-deux-alpes|Les Deux Alpes]] and [[kosher-val-disere|Val d'Isère]]. The overview is on the page [[kosher-ski-holidays-french-alps|kosher ski holidays in the French Alps]].",
    "fr": "Voyez [[kosher-chalets|tous nos chalets casher]] ou partez d'une station : [[kosher-val-thorens|Val Thorens]], [[kosher-courchevel|Courchevel]], [[kosher-les-deux-alpes|Les Deux Alpes]] et [[kosher-val-disere|Val d'Isère]]. Le panorama est sur la page [[kosher-ski-holidays-french-alps|vacances au ski casher dans les Alpes]].",
    "he": "אפשר לראות את [[kosher-chalets|כל הצ'אלות הכשרות שלנו]] או להתחיל מאתר: [[kosher-val-thorens|ואל טורנס]], [[kosher-courchevel|קורשבל]], [[kosher-les-deux-alpes|לה דז אלפ]] ו[[kosher-val-disere|ואל דיזר]]. הסקירה הכללית בעמוד [[kosher-ski-holidays-french-alps|סקי כשר באלפים]].",
}
C_CARDS = {
    "en": [("Kosher.", "{c}."),
           ("A chef or delivered meals.", "A [[private-kosher-chef-alps|private kosher chef]] cooks in the chalet, or [[kosher-meals-delivered-alps|kosher meals are delivered]] to your door."),
           ("Shabbat and minyan.", "Shabbat meals are ready on Friday, and a [[minyan-sefer-torah-alps|minyan with a Sefer Torah]] comes on request. More on [[kosher-services-french-alps|our kosher services]].")],
    "fr": [("Cacherout.", "{c}."),
           ("Un chef ou des repas livrés.", "Un [[private-kosher-chef-alps|chef privé casher]] cuisine au chalet, ou des [[kosher-meals-delivered-alps|repas casher livrés]] arrivent chez vous."),
           ("Chabbat et minyan.", "Les repas de Chabbat sont prêts le vendredi, et un [[minyan-sefer-torah-alps|minyan avec Sefer Torah]] vient sur demande. Plus de détails sur [[kosher-services-french-alps|nos services casher]].")],
    "he": [("כשרות.", "{c}."),
           ("שף או משלוח.", "אפשר [[private-kosher-chef-alps|שף פרטי כשר]] שמבשל בצ'אלה, או [[kosher-meals-delivered-alps|ארוחות כשרות במשלוח]] עד הדלת."),
           ("שבת ומניין.", "ארוחות השבת מוכנות ביום שישי, ו[[minyan-sefer-torah-alps|מניין עם ספר תורה]] מגיע לפי בקשה. עוד על [[kosher-services-french-alps|השירותים הכשרים שלנו]].")],
}
STEPS = {
    "en": [("Send your dates and your group", "The dates, the number of adults and children, and the resort if you already have one in mind."),
           ("We check the chalets", "Our team in the Alps checks which chalets are free for your dates, then the meals and the minyan."),
           ("You receive a written quote by WhatsApp", "Availability, what is included and the price, before you commit to anything.")],
    "fr": [("Donnez vos dates et votre groupe", "Les dates, le nombre d'adultes et d'enfants, et la station si vous en avez déjà une en tête."),
           ("Nous vérifions les chalets", "Notre équipe dans les Alpes regarde les chalets libres à vos dates, puis les repas et le minyan."),
           ("Vous recevez un devis écrit par WhatsApp", "Les disponibilités, le détail de ce qui est compris et le prix, avant tout engagement.")],
    "he": [("שלחו את התאריכים ואת הקבוצה", "התאריכים, מספר המבוגרים והילדים, והאתר אם כבר יש לכם אחד בראש."),
           ("אנחנו בודקים את הצ'אלות", "הצוות שלנו באלפים בודק אילו צ'אלות פנויות בתאריכים שלכם, ואחר כך את הארוחות והמניין."),
           ("אתם מקבלים הצעת מחיר בכתב בוואטסאפ", "הזמינות, מה כלול והמחיר, לפני כל התחייבות.")],
}
D_P = {
    "en": "Stays are a minimum of 4 nights, from Sunday to Sunday or from Friday. We do not work on Shabbat or Jewish holidays.",
    "fr": "Les séjours font 4 nuits au minimum, du dimanche au dimanche ou à partir du vendredi. Nous ne travaillons pas pendant Chabbat ni les jours de fête.",
    "he": "שהות של 4 לילות לפחות, מיום ראשון עד יום ראשון או מיום שישי. אנחנו לא עובדים בשבת ובחגים.",
}
D_H = {"en": ("How a stay ", "works"), "fr": ("Comment ", "ça marche"), "he": ("איך זה ", "עובד")}
C_H = {"en": ("Meals, Shabbat ", "and minyan"), "fr": ("Repas, Chabbat ", "et minyan"), "he": ("ארוחות, שבת ", "ומניין")}
B_H = {"en": ("Where to ", "stay"), "fr": ("Où ", "séjourner"), "he": ("איפה ", "לשהות")}
STAY_FAQ = {
    "en": ("How long can we stay?", "A minimum of 4 nights, from Sunday to Sunday or from Friday. Send us your dates and we quote them."),
    "fr": ("Quelle durée de séjour ?", "4 nuits au minimum, du dimanche au dimanche ou à partir du vendredi. Envoyez-nous vos dates et nous les chiffrons."),
    "he": ("לכמה זמן אפשר להזמין?", "4 לילות לפחות, מיום ראשון עד יום ראשון או מיום שישי. שלחו לנו את התאריכים ונכתוב הצעה לפיהם."),
}
MEAL_FAQ = {
    "en": ("Are the meals kosher?", "Yes. {c}. You choose a private chef in the chalet or meals delivered."),
    "fr": ("Les repas sont-ils casher ?", "Oui. {c}. Vous choisissez un chef privé au chalet ou des repas livrés."),
    "he": ("האם הארוחות כשרות?", "כן. {c}. אפשר לבחור שף פרטי בצ'אלה או ארוחות במשלוח."),
}
MINYAN_FAQ = {
    "en": ("Can we have a minyan?", "Yes, on request, with a Sefer Torah. Mention it in your request."),
    "fr": ("Peut-on avoir un minyan ?", "Oui, sur demande, avec un Sefer Torah. Précisez-le dans votre demande."),
    "he": ("אפשר מניין?", "כן, לפי בקשה, עם ספר תורה. ציינו זאת בפנייה שלכם."),
}

PAGES = {
 "kosher-yeshiva-week-ski-alps": {
  "wa_id": "yeshiva", "hero": ("wp-soleil", (640, 960, 1600), (1600, 1600)),
  "en": dict(
    title="Kosher yeshiva week ski, French Alps 2027 | Mishpacha Tours",
    desc="Yeshiva week 2027 in a private kosher chalet in the French Alps: kosher meals, Shabbat and a minyan on request. Written quote by WhatsApp.",
    crumb="Yeshiva week in the Alps", h1=("Kosher yeshiva week", "in the French Alps"),
    alt="Fresh snow and sun over a resort in the French Alps",
    wa="We are planning a yeshiva week ski stay in the Alps.",
    bn="Yeshiva week in a private kosher chalet in the French Alps: meals, Shabbat and a minyan on request, with a written quote by WhatsApp.",
    phrase="Yeshiva week in the mountains, with the kosher side taken care of.",
    cols=[("A private kosher chalet", "Your family or your group alone, in a resort in the French Alps."),
          ("Meals and Shabbat", "A private chef or delivered meals, and Shabbat meals ready on Friday."),
          ("A written quote by WhatsApp", "Your dates, your group. One contact from start to finish.")],
    para="Many Jewish schools in the United States close for yeshiva week in mid to late January 2027. We offer private kosher chalets in the French resorts, with kosher meals and a minyan on request. Send us your school's dates and your group: you receive a priced proposal by WhatsApp. The stay is quoted and invoiced by our kosher team based in the Alps.",
    A=("The dates: ", "mid to late January 2027",
       "According to the Jewish Education Project calendar, Jewish schools in the United States are off either from Thursday 14 to Sunday 24 January 2027, or from Thursday 21 to Sunday 31 January 2027. Each school sets its own dates, so tell us yours when you write.",
       [("First window.", "Thursday 14 to Sunday 24 January 2027."), ("Second window.", "Thursday 21 to Sunday 31 January 2027."),
        ("Your school's dates.", "If your school follows neither window, send us your dates and we quote what you ask for.")], ""),
    B=("Where to ", "stay", None,
       "Tell us your group and the resort you prefer. We check which chalets are free for your dates and we send you a quote."),
    faq=[("When is yeshiva week 2027?", "Jewish schools in the United States are off either from Thursday 14 to Sunday 24 January 2027, or from Thursday 21 to Sunday 31 January 2027, depending on the school. Send us your school's dates."),
         STAY_FAQ["en"], MEAL_FAQ["en"], MINYAN_FAQ["en"]],
    final=("Your yeshiva week in the Alps, ", "organised", "Tell us your school's dates. We come back to you on WhatsApp with a written quote.",
           "Two more minutes on the next page, then a priced proposal by WhatsApp. We do not work on Shabbat."),
    svc=("Kosher yeshiva week ski stay in a private chalet in the French Alps", "Kosher ski stay"),
    h2faq=("Yeshiva week in the Alps: ", "questions")),
  "fr": dict(
    title="Ski casher en janvier 2027, yeshiva week | Mishpacha Tours",
    desc="Ski casher en janvier 2027 pendant la yeshiva week : chalet privé dans les Alpes françaises, repas casher, Chabbat et minyan sur demande.",
    crumb="Yeshiva week dans les Alpes", h1=("Ski casher en janvier 2027", "yeshiva week dans les Alpes"),
    alt="Neige fraîche et soleil sur une station des Alpes françaises",
    wa="Nous préparons notre yeshiva week dans les Alpes.",
    bn="La yeshiva week dans un chalet casher privé des Alpes françaises : repas, Chabbat et minyan sur demande, avec un devis écrit par WhatsApp.",
    phrase="La yeshiva week à la montagne, avec le casher qui est réglé.",
    cols=[("Un chalet casher privé", "Votre famille ou votre groupe seuls, dans une station des Alpes françaises."),
          ("Repas et Chabbat", "Un chef privé ou des repas livrés, et les repas de Chabbat prêts le vendredi."),
          ("Un devis écrit par WhatsApp", "Vos dates, votre groupe. Un seul interlocuteur du début à la fin.")],
    para="La yeshiva week est la semaine de vacances des écoles juives américaines, à la mi-janvier ou fin janvier 2027. Nous proposons des chalets casher privés dans les stations françaises, avec des repas casher et un minyan sur demande. Envoyez-nous les dates de l'école et votre groupe : vous recevez une proposition chiffrée par WhatsApp. Le séjour est devisé et facturé par notre équipe casher basée dans les Alpes.",
    A=("Les dates de la ", "yeshiva week 2027",
       "Selon le calendrier du Jewish Education Project, les écoles juives américaines sont en vacances soit du jeudi 14 au dimanche 24 janvier 2027, soit du jeudi 21 au dimanche 31 janvier 2027. Chaque école fixe ses dates : indiquez-nous les vôtres en nous écrivant.",
       [("Première fenêtre.", "Du jeudi 14 au dimanche 24 janvier 2027."), ("Seconde fenêtre.", "Du jeudi 21 au dimanche 31 janvier 2027."),
        ("Les dates de votre école.", "Si votre école n'entre dans aucune des deux, envoyez-nous vos dates : nous chiffrons ce que vous demandez.")], ""),
    B=("Où ", "séjourner", None,
       "Dites-nous votre groupe et la station que vous préférez. Nous regardons quels chalets sont libres à vos dates et nous vous envoyons un devis."),
    faq=[("Quand tombe la yeshiva week 2027 ?", "Les écoles juives américaines sont en vacances soit du jeudi 14 au dimanche 24 janvier 2027, soit du jeudi 21 au dimanche 31 janvier 2027, selon l'école. Envoyez-nous les dates de la vôtre."),
         STAY_FAQ["fr"], MEAL_FAQ["fr"], MINYAN_FAQ["fr"]],
    final=("Votre yeshiva week dans les Alpes, ", "organisée", "Donnez-nous les dates de votre école. Nous revenons vers vous par WhatsApp avec un devis écrit.",
           "Encore deux minutes sur la page suivante, puis une proposition chiffrée par WhatsApp. Jamais pendant Chabbat."),
    svc=("Séjour de ski casher pour la yeshiva week en chalet privé dans les Alpes françaises", "Séjour de ski casher"),
    h2faq=("Yeshiva week dans les Alpes : ", "vos questions")),
  "he": dict(
    title="חופשת סקי כשרה בינואר 2027 באלפים | Mishpacha Tours",
    desc="חופשת סקי כשרה בינואר 2027 באלפים הצרפתיים: צ'אלה פרטית, ארוחות כשרות, שבת ומניין לפי בקשה. הצעת מחיר בכתב בוואטסאפ.",
    crumb="חופשת סקי בינואר באלפים", h1=("חופשת סקי כשרה", "בינואר 2027"),
    alt="שלג טרי ושמש מעל אתר סקי באלפים הצרפתיים",
    wa="אנחנו מתכננים חופשת סקי כשרה בינואר באלפים.",
    bn="חופשת סקי בינואר 2027 בצ'אלה כשרה פרטית באלפים הצרפתיים: ארוחות, שבת ומניין לפי בקשה, והצעת מחיר בכתב בוואטסאפ.",
    phrase="חופשת ינואר בהרים, וכל הכשרות מסודרת.",
    cols=[("צ'אלה כשרה פרטית", "המשפחה או הקבוצה שלכם לבד, באתר סקי באלפים הצרפתיים."),
          ("ארוחות ושבת", "שף פרטי או ארוחות במשלוח, וארוחות שבת מוכנות ביום שישי."),
          ("הצעת מחיר בכתב בוואטסאפ", "התאריכים שלכם, הקבוצה שלכם. איש קשר אחד מההתחלה ועד הסוף.")],
    para="באמצע ובסוף ינואר 2027 בתי ספר יהודיים רבים בארה״ב סוגרים לשבוע או יותר, בתקופה שנקראת Yeshiva Week. אנחנו מציעים צ'אלות כשרות פרטיות באתרי הסקי בצרפת, עם ארוחות כשרות ומניין לפי בקשה. שלחו לנו את התאריכים של בית הספר ואת הקבוצה, ותקבלו הצעת מחיר בוואטסאפ. השהייה מתומחרת ומחויבת על ידי הצוות הכשר שלנו שבסיסו באלפים.",
    A=("התאריכים: ", "אמצע וסוף ינואר 2027",
       "לפי לוח השנה של Jewish Education Project, בתי הספר היהודיים בארה״ב בחופשה או מיום חמישי, 14 בינואר, עד יום ראשון, 24 בינואר 2027, או מיום חמישי, 21 בינואר, עד יום ראשון, 31 בינואר 2027. כל בית ספר קובע את התאריכים שלו, אז כתבו לנו את שלכם.",
       [("חלון ראשון.", "מיום חמישי, 14 בינואר, עד יום ראשון, 24 בינואר 2027."), ("חלון שני.", "מיום חמישי, 21 בינואר, עד יום ראשון, 31 בינואר 2027."),
        ("התאריכים של בית הספר שלכם.", "אם בית הספר שלכם לא נמצא באף אחד מהחלונות, שלחו לנו את התאריכים ונכתוב הצעה לפיהם.")], ""),
    B=("איפה ", "לשהות", None,
       "כתבו לנו את הקבוצה ואת האתר המועדף עליכם. אנחנו בודקים אילו צ'אלות פנויות בתאריכים שלכם ושולחים הצעת מחיר."),
    faq=[("מתי חופשת הסקי של בתי הספר בינואר 2027?", "בתי ספר יהודיים בארה״ב בחופשה או מיום חמישי, 14 בינואר, עד יום ראשון, 24 בינואר 2027, או מיום חמישי, 21 בינואר, עד יום ראשון, 31 בינואר 2027, לפי בית הספר. כתבו לנו את התאריכים של בית הספר שלכם."),
         STAY_FAQ["he"], MEAL_FAQ["he"], MINYAN_FAQ["he"]],
    final=("חופשת הסקי שלכם בינואר, ", "מאורגנת", "ספרו לנו את התאריכים של בית הספר. נחזור אליכם בוואטסאפ עם הצעת מחיר בכתב.",
           "עוד שתי דקות בעמוד הבא, ואנחנו שולחים הצעת מחיר בוואטסאפ. לא בשבת."),
    svc=("שהות סקי כשרה בינואר בצ'אלה פרטית באלפים הצרפתיים", "שהות סקי כשרה"),
    h2faq=("סקי כשר בינואר: ", "שאלות")),
 },
 "kosher-february-ski-holidays-alps": {
  "wa_id": "fev", "hero": ("polaire-chalets-neige", (640, 960, 1440), (1440, 960)),
  "en": dict(
    title="Kosher ski February 2027, French Alps | Mishpacha Tours",
    desc="Kosher ski in February 2027: private chalets in the French Alps, kosher meals, Shabbat and a minyan on request. Book early for the winter holidays.",
    crumb="February ski holidays in the Alps", h1=("Kosher ski holidays", "in February 2027"),
    alt="Snow-covered chalets in a French Alps resort",
    wa="We are planning a February ski stay in the Alps.",
    bn="February ski holidays in a private kosher chalet in the French Alps: kosher meals, Shabbat and a minyan on request, with a written quote by WhatsApp.",
    phrase="February in the mountains, with the kosher side taken care of.",
    cols=[("A private kosher chalet", "Your family or your group alone, in a resort in the French Alps."),
          ("Meals and Shabbat", "A private chef or delivered meals, and Shabbat meals ready on Friday."),
          ("A written quote by WhatsApp", "Your dates, your group. One contact from start to finish.")],
    para="February is high season in the French resorts, so book early. We offer private kosher chalets in the French resorts, with kosher meals and a minyan on request. Send us your dates and your group now: you receive a priced proposal by WhatsApp. The stay is quoted and invoiced by our kosher team based in the Alps.",
    A=("The ", "February 2027 dates",
       "The French winter school holidays depend on the zone. Official dates for 2027: zone C from Saturday 6 to Monday 22 February, zone A from Saturday 13 February to Monday 1 March, zone B from Saturday 20 February to Monday 8 March. Source: {{" + SP_URL + "|" + SP_TXT + "}}.",
       [("Zone C.", "Saturday 6 to Monday 22 February 2027. The Paris region is in zone C."), ("Zone A.", "Saturday 13 February to Monday 1 March 2027."),
        ("Zone B.", "Saturday 20 February to Monday 8 March 2027.")],
       "Coming for the UK half term, or from a school with other dates? Tell us your dates and we quote what you ask for."),
    B=("Where to ", "stay", None,
       "February is high season, so book early: send us your group, your dates and the resort you prefer. We check which chalets are free and we send you a quote."),
    faq=[("When are the French winter holidays in 2027?", "Zone C from Saturday 6 to Monday 22 February 2027, zone A from Saturday 13 February to Monday 1 March, zone B from Saturday 20 February to Monday 8 March. Source: service-public.gouv.fr."),
         ("Should we book early for February?", "Yes. February is high season in the resorts. Send us your dates early: availability is confirmed with your written quote."),
         STAY_FAQ["en"], ("Are the meals kosher, and can we have a minyan?", "Yes. {c}. A minyan with a Sefer Torah comes on request: mention it in your request.")],
    final=("Your February ski holiday, ", "organised", "Tell us your dates. We come back to you on WhatsApp with a written quote.",
           "Two more minutes on the next page, then a priced proposal by WhatsApp. We do not work on Shabbat."),
    svc=("Kosher February ski stay in a private chalet in the French Alps", "Kosher ski stay"),
    h2faq=("February ski holidays: ", "questions")),
  "fr": dict(
    title="Ski casher en février 2027 dans les Alpes | Mishpacha Tours",
    desc="Vacances d'hiver et ski casher en février 2027 : chalet privé dans les Alpes françaises, repas casher, Chabbat et minyan sur demande.",
    crumb="Vacances de février dans les Alpes", h1=("Ski casher en février 2027", "dans les Alpes"),
    alt="Chalets sous la neige dans une station des Alpes françaises",
    wa="Nous préparons nos vacances de février dans les Alpes.",
    bn="Les vacances de février en chalet casher privé dans les Alpes françaises : repas, Chabbat et minyan sur demande, avec un devis écrit par WhatsApp.",
    phrase="Février à la montagne, avec le casher qui est réglé.",
    cols=[("Un chalet casher privé", "Votre famille ou votre groupe seuls, dans une station des Alpes françaises."),
          ("Repas et Chabbat", "Un chef privé ou des repas livrés, et les repas de Chabbat prêts le vendredi."),
          ("Un devis écrit par WhatsApp", "Vos dates, votre groupe. Un seul interlocuteur du début à la fin.")],
    para="Février est la haute saison dans les stations françaises : réservez tôt. Nous proposons des chalets casher privés dans les stations françaises, avec des repas casher et un minyan sur demande. Envoyez-nous vos dates et votre groupe dès maintenant : vous recevez une proposition chiffrée par WhatsApp. Le séjour est devisé et facturé par notre équipe casher basée dans les Alpes.",
    A=("Les dates des ", "vacances de février 2027",
       "Les vacances d'hiver 2027 dépendent de la zone scolaire. Dates officielles : zone C du samedi 6 au lundi 22 février, zone A du samedi 13 février au lundi 1er mars, zone B du samedi 20 février au lundi 8 mars. Source : {{" + SP_URL + "|" + SP_TXT + "}}.",
       [("Zone C.", "Du samedi 6 au lundi 22 février 2027. La région parisienne est en zone C."), ("Zone A.", "Du samedi 13 février au lundi 1er mars 2027."),
        ("Zone B.", "Du samedi 20 février au lundi 8 mars 2027.")],
       "Vos dates sont différentes ? Indiquez-les nous : nous chiffrons ce que vous demandez."),
    B=("Où ", "séjourner", None,
       "Février est la haute saison : réservez tôt. Dites-nous votre groupe, vos dates et la station que vous préférez. Nous regardons quels chalets sont libres et nous vous envoyons un devis."),
    faq=[("Quelles sont les dates des vacances d'hiver 2027 ?", "Zone C du samedi 6 au lundi 22 février 2027, zone A du samedi 13 février au lundi 1er mars, zone B du samedi 20 février au lundi 8 mars. Source : service-public.gouv.fr."),
         ("Faut-il réserver tôt pour février ?", "Oui. Février est la haute saison dans les stations. Envoyez-nous vos dates tôt : les disponibilités sont confirmées avec votre devis écrit."),
         STAY_FAQ["fr"], ("Les repas sont-ils casher, et peut-on avoir un minyan ?", "Oui. {c}. Un minyan avec Sefer Torah vient sur demande : précisez-le dans votre demande.")],
    final=("Vos vacances de février dans les Alpes, ", "organisées", "Donnez-nous vos dates. Nous revenons vers vous par WhatsApp avec un devis écrit.",
           "Encore deux minutes sur la page suivante, puis une proposition chiffrée par WhatsApp. Jamais pendant Chabbat."),
    svc=("Séjour de ski casher en février en chalet privé dans les Alpes françaises", "Séjour de ski casher"),
    h2faq=("Vacances de février : ", "vos questions")),
  "he": dict(
    title="סקי כשר בפברואר 2027 באלפים הצרפתיים | Mishpacha Tours",
    desc="סקי כשר בפברואר 2027 באלפים הצרפתיים: צ'אלה פרטית, ארוחות כשרות, שבת ומניין לפי בקשה. כדאי להזמין מוקדם לחופשת החורף.",
    crumb="חופשת סקי בפברואר באלפים", h1=("חופשת סקי כשרה", "בפברואר 2027"),
    alt="צ'אלות מכוסות שלג באתר סקי באלפים הצרפתיים",
    wa="אנחנו מתכננים חופשת סקי כשרה בפברואר באלפים.",
    bn="חופשת סקי בפברואר 2027 בצ'אלה כשרה פרטית באלפים הצרפתיים: ארוחות, שבת ומניין לפי בקשה, והצעת מחיר בכתב בוואטסאפ.",
    phrase="פברואר בהרים, וכל הכשרות מסודרת.",
    cols=[("צ'אלה כשרה פרטית", "המשפחה או הקבוצה שלכם לבד, באתר סקי באלפים הצרפתיים."),
          ("ארוחות ושבת", "שף פרטי או ארוחות במשלוח, וארוחות שבת מוכנות ביום שישי."),
          ("הצעת מחיר בכתב בוואטסאפ", "התאריכים שלכם, הקבוצה שלכם. איש קשר אחד מההתחלה ועד הסוף.")],
    para="פברואר הוא עונת שיא באתרי הסקי בצרפת, ולכן כדאי להזמין מוקדם. אנחנו מציעים צ'אלות כשרות פרטיות באתרי הסקי בצרפת, עם ארוחות כשרות ומניין לפי בקשה. שלחו לנו עכשיו את התאריכים ואת הקבוצה, ותקבלו הצעת מחיר בוואטסאפ. השהייה מתומחרת ומחויבת על ידי הצוות הכשר שלנו שבסיסו באלפים.",
    A=("התאריכים: ", "פברואר 2027",
       "חופשת החורף בצרפת נקבעת לפי אזור לימודים. התאריכים הרשמיים לשנת 2027: אזור C מיום שבת, 6 בפברואר, עד יום שני, 22 בפברואר; אזור A מיום שבת, 13 בפברואר, עד יום שני, 1 במרץ; אזור B מיום שבת, 20 בפברואר, עד יום שני, 8 במרץ. מקור: {{" + SP_URL + "|" + SP_TXT + "}}.",
       [("אזור C.", "מיום שבת, 6 בפברואר, עד יום שני, 22 בפברואר 2027. אזור פריז נמצא באזור C."), ("אזור A.", "מיום שבת, 13 בפברואר, עד יום שני, 1 במרץ 2027."),
        ("אזור B.", "מיום שבת, 20 בפברואר, עד יום שני, 8 במרץ 2027.")],
       "התאריכים שלכם שונים? כתבו לנו אותם ונכתוב הצעה לפיהם."),
    B=("איפה ", "לשהות", None,
       "פברואר הוא עונת שיא, ולכן כדאי להזמין מוקדם: כתבו לנו את הקבוצה, את התאריכים ואת האתר המועדף עליכם. אנחנו בודקים אילו צ'אלות פנויות ושולחים הצעת מחיר."),
    faq=[("מתי חופשת החורף בצרפת בשנת 2027?", "אזור C מיום שבת, 6 בפברואר, עד יום שני, 22 בפברואר 2027; אזור A מיום שבת, 13 בפברואר, עד יום שני, 1 במרץ; אזור B מיום שבת, 20 בפברואר, עד יום שני, 8 במרץ. מקור: service-public.gouv.fr."),
         ("צריך להזמין מוקדם לפברואר?", "כן. פברואר הוא עונת שיא באתרי הסקי. שלחו את התאריכים מוקדם: הזמינות מאושרת עם הצעת המחיר בכתב."),
         STAY_FAQ["he"], ("האם הארוחות כשרות, ואפשר מניין?", "כן. {c}. מניין עם ספר תורה מגיע לפי בקשה: ציינו זאת בפנייה שלכם.")],
    final=("חופשת הסקי שלכם בפברואר, ", "מאורגנת", "ספרו לנו את התאריכים. נחזור אליכם בוואטסאפ עם הצעת מחיר בכתב.",
           "עוד שתי דקות בעמוד הבא, ואנחנו שולחים הצעת מחיר בוואטסאפ. לא בשבת."),
    svc=("שהות סקי כשרה בפברואר בצ'אלה פרטית באלפים הצרפתיים", "שהות סקי כשרה"),
    h2faq=("סקי כשר בפברואר: ", "שאלות")),
 },
}


# ---------------------------------------------------------------- construction
def wa_fix(s, olds, l, new_phrase):
    def one(m):
        href = m.group(0)
        txt = U.unquote(href.split("?text=", 1)[1].rstrip('"'))
        if not any(o in txt for o, _ in olds):
            return href
        for o, n in olds:
            txt = txt.replace(o, n)
        txt = txt.replace(OLD_PHRASE[l], new_phrase)
        return "https://wa.me/33652092301?text=" + U.quote(txt, safe="")
    return re.sub(r'https://wa\.me/33652092301\?text=[^"\']+', one, s)


def build(slug, l, d, hero):
    src = rd(f"{PREFIX[l]}{SRC}/index.html")
    s = src
    old_title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).replace(" | Mishpacha Tours", "")
    old_h1 = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.search(r"<h1>(.*?)</h1>", s, re.S).group(1))).strip()
    new_title = d["title"].replace(" | Mishpacha Tours", "")
    url = f"{BASE}/{PREFIX[l]}{slug}/"
    c = CACHER[l]
    assert len(d["title"]) <= 60, (slug, l, len(d["title"]))
    assert len(d["desc"]) <= 155, (slug, l, len(d["desc"]))
    esc = lambda x: html.escape(x, quote=True).replace("&#x27;", "'")

    # --- head
    s = sub1(r"<title>.*?</title>", lambda m: f"<title>{esc(d['title'])}</title>", s)
    s = sub1(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{esc(d["desc"])}">', s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', lambda m: f'<meta property="og:title" content="{esc(d["title"])}">', s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', lambda m: f'<meta property="og:description" content="{esc(d["desc"])}">', s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">', s)
    # hreflang : en, he, fr, x-default (pas d'espagnol)
    hl = "".join(f'<link rel="alternate" hreflang="{k}" href="{BASE}/{PREFIX.get(k, "")}{slug}/">\n' for k in ("en", "x-default", "fr", "he"))
    s, n = re.subn(r'(?:<link rel="alternate" hreflang="[^"]*" href="[^"]*">\r?\n?)+', lambda m: hl, s, count=1)
    assert n == 1
    assert '<link rel="alternate" hreflang="es"' not in s
    # JSON-LD
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    ld = json.loads(m.group(1))
    faq_pairs = [(q, a.replace("{c}", c)) for q, a in d["faq"]]
    for e in ld:
        t = e["@type"]
        if t == "BreadcrumbList":
            e["itemListElement"][2]["name"] = d["crumb"]
            e["itemListElement"][2]["item"] = url
        elif t == "FAQPage":
            e["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq_pairs]
        elif t == "WebPage":
            e.update({"@id": url, "url": url, "name": new_title, "description": d["desc"], "dateModified": DATE})
            e["inLanguage"] = l
            e["mainEntityOfPage"] = e.get("mainEntityOfPage")
            if e["mainEntityOfPage"] is None: del e["mainEntityOfPage"]
        elif t == "Service":
            e.update({"@id": url + "#service", "name": d["svc"][0], "serviceType": d["svc"][1], "description": d["desc"], "url": url,
                      "mainEntityOfPage": {"@id": url}})
    for e in ld:  # contrôle : plus de Pessah dans le JSON-LD
        assert not re.search(r"Pesach|Pessah|פסח|seder|matza", json.dumps(e, ensure_ascii=False), re.I), e["@type"]
    s = s[:m.start(1)] + json.dumps(ld, ensure_ascii=False) + s[m.end(1):]

    # --- sélecteur de langue : ES vers l'accueil /es/, les autres vers la nouvelle page
    def lang_fix(mm):
        blk = mm.group(0)
        blk = blk.replace(f'href="/es/{SRC}/"', 'href="/es/"')
        for k in ("en", "fr", "he"):
            blk = blk.replace(f'href="/{PREFIX[k]}{SRC}/"', f'href="/{PREFIX[k]}{slug}/"')
        return blk
    s = sub1(r'<details class="mt-langue">.*?</details>', lang_fix, s)

    # --- main : héros
    img, widths, (iw, ih) = hero
    srcset = ", ".join(f"/img/h/{img}-{w}.webp {w}w" for w in widths)
    for w in widths:
        assert os.path.exists(f"img/h/{img}-{w}.webp"), (img, w)
    hero_img = (f'<img src="/img/h/{img}-{widths[1]}.webp" srcset="{srcset}" sizes="100vw" alt="{esc(d["alt"])}" '
                f'width="{iw}" height="{ih}" fetchpriority="high">')
    s = sub1(r'<img src="/img/h/pessah-table-960\.webp"[^>]*>', lambda m: hero_img, s)
    s = sub1(r"<h1>.*?</h1>", lambda m: f"<h1>{ltr(l, d['h1'][0])}<br><i>{ltr(l, d['h1'][1])}</i></h1>", s)
    s = s.replace("?i=e&amp;voyage=Pesach%20in%20the%20Alps", "?i=a")
    s = sub1(r'<input type="hidden" name="i" value="e"><input type="hidden" name="voyage" value="Pesach in the Alps">',
             lambda m: '<input type="hidden" name="i" value="a">', s)
    # fil d'Ariane et intro
    s = sub1(r'(<p class="fil lead-fil">.*?/ )[^<]*(</p>)', lambda m: m.group(1) + d["crumb"] + m.group(2), s)
    s = sub1(r'(<div class="bn-intro wrap"><p>).*?(</p></div>)', lambda m: m.group(1) + ltr(l, d["bn"]) + m.group(2), s)

    # --- corps de page
    mf = ('<div class="mf"><p class="mf-phrase">' + ltr(l, d["phrase"]) + '</p><div class="mf-col">' +
          "".join(f"<div><b>{ltr(l, b)}</b><span>{ltr(l, t)}</span></div>" for b, t in d["cols"]) + "</div></div>")
    intro = (f'<section class="clair ss wrap lead-intro"><img class="lead-mascotte" src="/img/picto-hassid-vert.svg" alt="" '
             f'width="797" height="806" loading="lazy"><div>{mf}<p>{rich(l, d["para"])}</p></div></section>')
    a1, a2, ap, acards, aextra = d["A"]
    secA = (f'<section class="clair clair-2 ss wrap conseils">{h2(l, a1, a2)}<p>{rich(l, ap)}</p>{cartes(l, acards)}'
            + (f"<p>{rich(l, aextra)}</p>" if aextra else "") + "</section>")
    b1, b2, _, bp2 = d["B"]
    secB = f'<section class="clair ss wrap conseils">{h2(l, b1, b2)}<p>{rich(l, LINKS_B[l])}</p><p>{rich(l, bp2)}</p></section>'
    cc = [(b, t.replace("{c}", c)) for b, t in C_CARDS[l]]
    secC = f'<section class="clair clair-2 ss wrap conseils">{h2(l, *C_H[l])}{cartes(l, cc)}</section>'
    steps = "".join(f'<li><b>{i}</b><div><h3>{ltr(l, t)}</h3><p>{ltr(l, p)}</p></div></li>' for i, (t, p) in enumerate(STEPS[l], 1))
    secD = f'<section class="ss wrap etapes">{h2(l, *D_H[l])}<p>{ltr(l, D_P[l])}</p><ol>{steps}</ol></section>'
    bloc = A + intro + secA + secB + secC + secD + Z
    s = sub1(r'<section class="clair ss wrap lead-intro">.*?</ol></section>(?=<div class="wrap cta-etapes">)', lambda m: bloc, s)

    # --- FAQ
    faq_html = "".join(f"<details open><summary>{q}</summary><p>{rich(l, a)}</p></details>" for q, a in faq_pairs)
    s = sub1(r'<section class="clair ss wrap faq">.*?</section>',
             lambda m: f'<section class="clair ss wrap faq">{h2(l, *d["h2faq"])}{faq_html}</section>', s)

    # --- bloc final
    f1, f2, fp, fsmall = d["final"]
    s = sub1(r'(<div class="lead-final-tete">.*?<div>)<h2>.*?</h2><p>.*?</p>(</div></div>)',
             lambda m: m.group(1) + f"<h2>{ltr(l, f1)}<i>{ltr(l, f2)}</i>.</h2><p>{ltr(l, fp)}</p>" + m.group(2), s)
    s = sub1(r"<small>[^<]*</small></form>", lambda m: f"<small>{ltr(l, fsmall)}</small></form>", s)

    # --- WhatsApp, sujet, script
    s = wa_fix(s, [(old_title, new_title), (old_h1, " ".join(d["h1"]))], l, d["wa"])
    for o in (old_title, old_title.replace("'", "&#x27;")):
        s = s.replace(o, new_title)
    return s


def main():
    outs = []
    for slug, P in PAGES.items():
        for l in ("en", "fr", "he"):
            s = build(slug, l, P[l], P["hero"])
            s = s.replace(chr(13) + chr(10), chr(10)).replace(chr(10), chr(13) + chr(10))  # les pages du site sont en CRLF
            wr(f"{PREFIX[l]}{slug}/index.html", s)
            outs.append(f"{PREFIX[l]}{slug}")
            print("écrit", f"{PREFIX[l]}{slug}/index.html")
    # liens internes : le dossier cible existe dans la langue
    for l, sl in sorted(set(USED_LINKS)):
        assert os.path.exists(f"{PREFIX[l]}{sl}/index.html"), (l, sl)
    r = subprocess.run([sys.executable, "_md_pages.py", *outs], capture_output=True, text=True)
    print(r.stdout, r.stderr)
    assert r.returncode == 0


if __name__ == "__main__":
    main()
