# Bibelstellen auf der Website

Jede Bibelstelle ist ein Link. Wer sie antippt, liest den Text in einem Fenster auf derselben Seite. Niemand landet ungefragt auf einer anderen Website.

## Was man sieht

| | Im Fenster |
|---|---|
| **Alle** | die Stelle als Titel und der Text, sonst nichts. Ein einzelner Vers steht ohne Nummer |
| **Wer mehr lesen will** | «Ganzes Kapitel», die Stelle ist darin hervorgehoben. Lange Stellen kommen in Teilen («Weiterlesen») |
| **Wer mehr wissen will** | ein leiser Link «Hintergrund und Urtext in Level Bible». Urtext und Erklärungen bauen wir hier nicht nach |
| **Quelle** | «Level Bible, nah am Urtext übersetzt. Fassung vom 28.12.2026.» |
| **Buch noch nicht übersetzt** | ein Satz dazu und ein Knopf zur Lutherbibel auf bibleserver.com |

Ohne JavaScript, mit gedrückter Ctrl- oder Cmd-Taste und bei einem Ladefehler führt derselbe Link direkt zu Level Bible oder zur Lutherbibel.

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

| Datei | Aufgabe |
|---|---|
| `werkzeug/stellen.py` | erkennt Stellen, rechnet Zählungen um, setzt am Schluss in jeder Seite die Links |
| `werkzeug/bibeltext.py` | holt den Text aus Level Bible (`inhalte/bibeltext.json`) und schreibt je Kapitel eine Datei nach `dist/bibel/` |
| `werkzeug/gottesname.py` | setzt für JHWH «der HERR» im richtigen Fall. Die Fälle stehen in `gottesname.json`, Vers für Vers entschieden |
| `website/bibelstelle.js` | das Fenster |
| `werkzeug/links.py` | prüft nach dem Bauen: keine Stelle ohne Link, zu jedem Link der Text, kein toter Verweis |

Ein Link sieht so aus:

```html
<a class="bs" href="https://levelbible.pages.dev/#/MRK/4,35" data-b="MRK.4.35-MRK.4.41" data-t="Markus 4,35–41">Mk 4,35–41</a>
```

`dist/bibel/MRK.4.json` enthält das Kapitel: `k` der Name des Buchs, `f` das Datum der Fassung (`[ab Vers, Datum]`), `v` die Verse als `[Vers, Text]` (zählt die Lutherbibel anders, folgen deren Kapitel und Vers), `h` Hinweise zu Versen, die in den ältesten Handschriften fehlen.

## Neue Bücher übernehmen

Ist in Level Bible ein weiteres Buch übersetzt:

```bash
python3 -B werkzeug/bibeltext.py ../../bible-app
```

Kommt Gottes Name in neuen oder geänderten Versen vor, hält das Werkzeug an, zeigt je Vers einen Vorschlag für den Fall und übernimmt ihn erst nach `werkzeug/gottesname.py`. Danach wie immer bauen und prüfen. Die Links wechseln von selbst von der Lutherbibel zum eigenen Text.
