# -*- coding: utf-8 -*-
"""24/12 : mention Microsoft Clarity sur les 4 pages privacy (en, fr, es, he). Idempotent (repere <!--clarity-->).
Texte seulement, rien d'autre ne change. A relancer apres _mesure.py, qui regenere la section « Cookies et mesure ».
Sources : learn.microsoft.com/clarity (setup-and-installation/data-retention : enregistrements 30 jours, donnees de clics 9 mois ;
clarity-cookies : _clck et _clsk, premiere partie ; clarity-masking : masquage des champs). L'hebreu est a relire (relecture-hebreu).
Ne publier que lorsque CLARITY_ID est rempli dans js/mesure.js : sinon la page annoncerait un outil qui ne charge pas."""
import io, os
ICI = os.path.dirname(os.path.abspath(__file__)); os.chdir(ICI)
MARQ = "<!--clarity-->"
TEXTE = {
 "en": "With the same consent, the site also loads Microsoft Clarity (Microsoft, United States), a tool that shows where visitors click and how far they scroll, to improve the site. It sets the cookies _clck and _clsk. Visit recordings are kept for 30 days and aggregated click data for 9 months. Form fields are masked, and nothing is loaded on the contact and thank-you pages. To withdraw, click \"Cookies\" at the bottom of any page and choose Refuse: the page reloads and the Clarity cookies are deleted.",
 "fr": "Avec ce même accord, le site charge aussi Microsoft Clarity (Microsoft, États-Unis), un outil qui montre où les visiteurs cliquent et jusqu'où ils font défiler une page, pour améliorer le site. Il dépose les cookies _clck et _clsk. Les enregistrements de visite sont conservés 30 jours, les données de clics agrégées 9 mois. Les champs de formulaire sont masqués, et rien n'est chargé sur les pages de contact et de remerciement. Pour retirer votre accord, cliquez sur « Cookies » en bas de n'importe quelle page et choisissez « Refuser » : la page se recharge et les cookies de Clarity sont supprimés.",
 "es": "Con ese mismo consentimiento, el sitio también carga Microsoft Clarity (Microsoft, Estados Unidos), una herramienta que muestra dónde hacen clic los visitantes y hasta dónde se desplazan por una página, para mejorar el sitio. Instala las cookies _clck y _clsk. Las grabaciones de visitas se conservan 30 días y los datos de clics agregados 9 meses. Los campos de formulario se enmascaran y no se carga nada en las páginas de contacto y de agradecimiento. Para retirar su consentimiento, pulse «Cookies» al final de cualquier página y elija «Rechazar»: la página se recarga y las cookies de Clarity se eliminan.",
 "he": "באותה הסכמה, האתר טוען גם את Microsoft Clarity (מיקרוסופט, ארצות הברית), כלי שמראה היכן המבקרים לוחצים ועד לאן הם גוללים בדף, כדי לשפר את האתר. הוא שומר את העוגיות _clck ו-_clsk. הקלטות של ביקורים נשמרות 30 יום ונתוני לחיצות מצטברים נשמרים 9 חודשים. שדות הטפסים מוסתרים, ושום דבר לא נטען בדפי יצירת הקשר וההודיה. כדי לבטל את ההסכמה, לחצו על ״עוגיות״ בתחתית כל עמוד ובחרו ״לסרב״: הדף נטען מחדש ועוגיות Clarity נמחקות.",
}
# Phrase de la section « Lorsque vous visitez le site » qui ne citait que Google.
PHRASE = {
 "en": ("After Accept, Google Analytics and Google Ads load,", "After Accept, Google Analytics, Google Ads and Microsoft Clarity load,"),
 "fr": ("Après « Accepter », Google Analytics et Google Ads se chargent,", "Après « Accepter », Google Analytics, Google Ads et Microsoft Clarity se chargent,"),
 "es": ("Tras «Aceptar» se cargan Google Analytics y Google Ads,", "Tras «Aceptar» se cargan Google Analytics, Google Ads y Microsoft Clarity,"),
 "he": ("נטענים Google Analytics ו-Google Ads,", "נטענים Google Analytics, Google Ads ו-Microsoft Clarity,"),
}
FIN = "</p></section><section class=\"clair ss wrap conseils\"><h2>"  # fin de la section cookies-mesure (suivie de « Keep reading »)
for lang, chemin in (("en", "privacy"), ("fr", "fr/privacy"), ("es", "es/privacy"), ("he", "he/privacy")):
    p = chemin + "/index.html"
    s = io.open(p, encoding="utf-8", newline="").read()
    if MARQ in s:
        print(lang, "deja fait"); continue
    i = s.index('id="cookies-mesure"'); j = s.index(FIN, i)
    s = s[:j] + "</p>" + MARQ + "<p>" + TEXTE[lang] + s[j:]
    a, b = PHRASE[lang]
    assert s.count(a) == 1, (lang, s.count(a))
    s = s.replace(a, b)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
    print(lang, "ok")
