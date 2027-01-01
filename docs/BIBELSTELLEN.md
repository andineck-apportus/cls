# Bibelstellen auf der Website

Jede Bibelstelle ist ein Link. Wer sie antippt, liest den Text in einem Fenster auf derselben Seite. Niemand landet ungefragt auf einer anderen Website.

## Was man sieht

| | Im Fenster |
|---|---|
| **Alle** | die Stelle als Titel und der Text, sonst nichts. Ein einzelner Vers steht ohne Nummer |
| **Wer mehr lesen will** | «Ganzes Kapitel», die Stelle ist darin hervorgehoben. Lange Stellen kommen in Teilen («Weiterlesen») |
| **Wer mehr wissen will** | ein leiser Link «Hintergrund und Urtext in Level Bible». Urtext und Erklärungen bauen wir hier nicht nach |
| **Quelle** | «Level Bible, nah am Urtext übersetzt. Fassung vom 28.12.2026.» |
| **Vers fehlt** | 16 Verse, die man aus anderen Bibeln kennt, stehen in Level Bible nicht, weil sie im Grundtext fehlen ([Liste und Regel](https://github.com/andineck-apportus/bible-app/blob/main/docs/VERSBESTAND.md)). Dort steht ein kurzer Satz, zum Beispiel bei Apg 8,37: «Vers 37 steht hier nicht: Er fehlt in den ältesten erhaltenen Handschriften.» Den Satz liefert Level Bible, im Fenster und unter «Hier lesen» |

Ohne JavaScript, mit gedrückter Ctrl- oder Cmd-Taste und wenn Level Bible nicht erreichbar ist, führt derselbe Link direkt zur Stelle in Level Bible. Auf eine andere Bibel verweisen wir nirgends (Entscheid 150).

## Wohin der Link nach Level Bible führt

| Im Fenster steht | Ansicht in Level Bible | Adresse |
|---|---|---|
| ein einzelner Vers | dieser Vers, mit Hintergrund und Urtext | `#/GEN/1/31` |
| mehrere Verse | Lesen ab dem ersten Vers | `#/GEN/1,26` |
| das ganze Kapitel | das Kapitel von Anfang an | `#/GEN/1` |

## Wie wir zitieren

Der Text heisst «Level Bible», nicht «unsere Übersetzung», und ohne das Kürzel `LVL-DEU`. Dazu steht das Datum der Fassung. Level Bible datiert jeden Abschnitt einzeln; zeigt das Fenster mehrere, gilt das jüngste Datum. Es meint immer die letzte Fassung bis zu diesem Tag. Weil Level Bible «JHWH» schreibt und wir «der HERR», steht das dabei, wo es vorkommt.

## Regeln für Texte

1. **Jede Stelle nennt ihr Buch, oder der Satz macht es eindeutig.** «Mk 4,38», danach im selben Satz «4,40» oder «Vers 40». In einem Eintrag mit nur einer Lesestelle genügt auch «Vers 40».
2. **Ist nicht klar, welches Buch gemeint ist, bricht `website.py` ab** und nennt den Satz. Dann schreibt man das Buch dazu.
3. **Kein eigener Link** steht dort, wo schon etwas anderes angetippt wird oder der Text selbst steht: Karten, Knöpfe, Rate-Fragen (die Stelle folgt mit der Antwort), Seitentitel und der Bibeltext.
4. **Nicht verlinkt** sind Bücher ausserhalb der 66, etwa Makkabäer und Josephus.
5. **Gezählt wird wie in der Lutherbibel.** Level Bible zählt an einigen Orten anders; `werkzeug/stellen.py` rechnet um.

## Wie es gebaut ist

Das Fenster und der Text darin kommen fertig von Level Bible. Dort gibt es dafür ein Skript zum Einbinden und die Texte als Dateien, für alle Websites gleich ([Beispiel und Anleitung](https://levelbible.pages.dev/api/v1/)). Wir halten keine Kopie. Eine neue Fassung oder ein neues Buch ist im Fenster nach höchstens einer Stunde da, ohne dass wir etwas tun.

| Datei | Aufgabe |
|---|---|
| `werkzeug/website.py` (`FENSTER`) | bindet das Skript von Level Bible in jede Seite ein, mit «der HERR» für JHWH |
| `website/skript.js`, `website/stil.css` (`--lb-…`) | unsere Worte und Farben für das Fenster |
| `werkzeug/levelbible.py` | holt beim Bauen Text und Verszählung und behält sie eine Stunde in `.cache/` (nicht im Git) |
| `werkzeug/stellen.py` | erkennt Stellen, rechnet Zählungen um, setzt am Schluss in jeder Seite die Links |
| `werkzeug/bibeltext.py` | setzt den Text, der im Leseplan auf der Seite selbst steht («Hier lesen») |
| `werkzeug/links.py` | prüft nach dem Bauen: keine Stelle ohne Link, jeder Link an der richtigen Stelle in Level Bible, zu jedem Link der Text oder der Hinweis, kein toter Verweis, nirgends bibleserver.com |

Ein Link sieht so aus:

```html
<a class="bs" href="https://levelbible.pages.dev/#/MRK/4,35" data-b="MRK.4.35-MRK.4.41" data-t="Markus 4,35–41">Mk 4,35–41</a>
```

**Eine Ausnahme:** In Mk 16,8 haben spätere Handschriften einen Zusatz. Im Leseplan geht es bei diesem Vers gerade um den offenen Schluss, darum steht der Zusatz bei «Hier lesen» nicht. Im Fenster steht er leiser und mit einem Hinweis.

## Neue Bücher und neue Fassungen

Alles, was Level Bible neu übersetzt oder verbessert, übernehmen wir, immer und ohne Rückfrage (Entscheid 140). Das Fenster zeigt es von selbst. Der Text unter «Hier lesen» ändert sich mit dem nächsten Bauen. Neue Bücher kommen keine mehr dazu, seit dem 1.1.2027 ist die Bibel vollständig. Verbesserte Fassungen kommen weiterhin. Den neusten Stand holen:

```bash
python3 -B werkzeug/levelbible.py
```

Dann wie immer bauen, prüfen, pushen und die Vorschau aktualisieren ([AGENTS.md](../AGENTS.md#arbeiten)). Ein paar der neuen Abschnitte im Browser lesen. Fragen, Antworten, Zitate und Verse zum Mitnehmen sind eigene Texte und kommen nicht von selbst mit. Eine andere Instanz liest die betroffenen Texte gegen den neuen Bibeltext (Regel 69 in [PRUEFUNG.md](PRUEFUNG.md)). Was dazugehört, stellt `python3 -B werkzeug/gegenlesen.py ISA DAN` mit dem Bibeltext zusammen. `python3 -B werkzeug/merkverse.py` zeigt Zitate, die abweichen. Passt ein Vers zum Mitnehmen nicht mehr zum neuen Wortlaut, meldet das `pruefen.py` als Fehler. Wörter, die fast niemand kennt, erklärt `WORTE` in `werkzeug/bibeltext.py` unter dem Text.

In welchem Fall «der HERR» steht, pflegt Level Bible, Vers für Vers. Fällt ein Fehler auf, wird er dort berichtigt.
