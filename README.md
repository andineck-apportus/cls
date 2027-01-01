# Christliche Lebensschulung CLS: Inhalte für clslife.org

Dieses Repository enthält die Inhalte für die neue Website des Vereins CLS. Sie löst `cls4all.ch` ab und kommt auf `clslife.org`.

Aufgenommen ist nur, was geprüft ist, beim Bibeltext bleibt und einen Mehrwert bietet. Der [Massstab](docs/MASSSTAB.md) beschreibt die Auswahl und den Ton, [PRUEFUNG.md](docs/PRUEFUNG.md) die Rollen und Regeln der Prüfung, [QUELLEN.md](QUELLEN.md) die Herkunft. Wie der Leseplan entstanden ist, steht als interne Notiz in [ENTSTEHUNG.md](docs/ENTSTEHUNG.md).

**Neu hier?** [AGENTS.md](AGENTS.md) sagt auf einer Seite, was feststeht und wie wir arbeiten. [OFFEN.md](docs/OFFEN.md) sagt, was noch zu tun ist, auch für den Wechsel auf clslife.org.

**Stand 1.1.2027:** Alle Inhalte sind in sieben Fachrollen geprüft und überarbeitet, danach nochmals auf Zeitgeist und Politik und aus fünf kirchlichen Sichten gelesen, alles von einer KI, nicht von Personen. Von der Website gibt es einen Entwurf mit Startseite, Leseplan, Lesepfaden, Entdecken, Raten, Abdeckung der Bibel und dem Bereich «Welt» (Zeit, Karten, Personen, Bücher, Feste, Altes Testament im Neuen), dazu einer Seite über [Level Bible](https://levelbible.pages.dev) und [Zakkai](https://zakkai.andineck.workers.dev) (`werkzeug/projekte.py`). Er liegt als Vorschau bei Cloudflare, gesperrt für Suchmaschinen. Unter clslife.org ist er noch nicht. Menschen können jetzt direkt auf der Seite mitlesen und Rückmeldungen geben, ohne Konto und ohne Mail: [MITLESEN.md](docs/MITLESEN.md) sagt, wie es geht, die [Prüfaufträge](docs/PRUEFAUFTRAEGE.md) sagen, worauf es ankommt. Was entschieden wurde und warum, steht in [ENTSCHEIDE.md](docs/ENTSCHEIDE.md), was Kinder je Alter brauchen, in [KINDER.md](docs/KINDER.md).

## Inhalte

| Paket | Umfang | Lesen | Daten |
|---|---|---|---|
| Entdecken | 211 Texte zu Bibelabschnitten: beobachten, fragen, weiterdenken | [Ansicht](ansicht/entdecken.md) | [JSON](inhalte/entdecken.json) |
| Lesepfade | 5 Wege mit 28 Stationen, dazu Lesarten mit Quellen | [Ansicht](ansicht/lesepfade.md) | [JSON](inhalte/lesepfade.json) |
| Kurze Lesepfade | 30 Fragen von Jugendlichen und Kindern, je mit mehreren Stationen quer durch die Bibel | [Ansicht](ansicht/kurzpfade.md) | [JSON](inhalte/kurzpfade.json) |
| Leseplan | 640 Abschnitte in 80 Reihen, von 0 bis 15 Jahren. Jeder mit Rate-Frage, drei Zeichen, Vers zum Mitnehmen, Damals, Heute, Anregung und «Mehr dazu» (1877 weiterführende Stellen). 275 haben einen Hinweis vor schweren Texten, 63 lange einen Kern für heute | [Ansicht](ansicht/leseplan.md) | [JSON](inhalte/leseplan.json) |
| Altes Testament im Neuen | 215 Bezüge, jeder kurz erklärt, 28 mit Rate-Frage | [Ansicht](ansicht/at-im-nt.md) | [JSON](inhalte/at-im-nt.json) |
| Feste | 15 Feste und besondere Zeiten, jedes mit Rate-Frage, drei Zeichen und «Heute» | [Ansicht](ansicht/feste.md) | [JSON](inhalte/feste.json) |
| Ämter und Herrscher | 145 Einträge zu Ämtern, 47 Herrscher anderer Völker, 45 Rätsel «Wer bin ich?» | [Ansicht](ansicht/aemter.md) | [JSON](inhalte/aemter.json) |
| Personen im Alten Testament | 106 Personen und Gruppen ohne Amt, zum Beispiel Eva, Sara, Rut und Hiob, 69 Rätsel «Wer bin ich?» | [Ansicht](ansicht/personen-at.md) | [JSON](inhalte/personen-at.json) |
| Personen im Neuen Testament | 161 Personen und Gruppen, jede mit kurzem Text und Bibelstellen, 82 Rätsel «Wer bin ich?» | [Ansicht](ansicht/personen-nt.md) | [JSON](inhalte/personen-nt.json) |
| Karten | 22 Wege mit 210 Stationen und 4 Ortslisten, jeder und jede mit Rate-Frage und drei Zeichen, dazu 18 Entfernungen ab Jerusalem (nur Daten, nicht auf der Website) | [Ansicht](ansicht/karten.md) | [JSON](inhalte/karten.json) |
| Die Bibel in elf Schritten | die ganze Geschichte in elf kurzen Texten, je mit Zeit, Einstieg, «Und sonst in der Welt?» und «Was offen ist» | [Ansicht](ansicht/zeit.md) | [JSON](inhalte/zeit.json) |
| Die 66 Bücher | worum es geht, für wen, wo anfangen, Hinweis vor Schwerem und ein Rätsel | [Ansicht](ansicht/buecher.md) | [JSON](inhalte/buecher.json) |
| Fragen von Kindern | 8 Fragen, die beim Lesen aufkommen, je mit kurzer Antwort | | [JSON](inhalte/kinderfragen.json) |
| Mitlesen | 8 Rollen: was sie lesen und wonach wir fragen | | [JSON](inhalte/mitlesen.json) |

## Was geprüft ist und was nicht

- **Geprüft:** Jede Stellenangabe existiert. Die Antworten unter «Entdecken» sind einzeln mit den Versen verglichen, die übrigen Texte gegengelesen. Die Texte im Leseplan sind am Bibeltext geschrieben und danach unabhängig gegengelesen. Entdecken, Leseplan und Lesepfade sind zusätzlich in den Rollen Theologie, Pädagogik und Mutter gelesen und überarbeitet, der Leseplan und die kurzen Lesepfade danach auch in den Rollen Kind und Erzählerin. Karten, Zeit, Bücher, Feste, Personen und das Alte Testament im Neuen hat eine weitere Instanz Eintrag für Eintrag mit den Versen verglichen ([PRUEFUNG.md](docs/PRUEFUNG.md)). Am 29.12.2026 folgte eine Prüfung aller Inhalte in den Rollen Theologie, Geschichte, jüdische Sicht, Pädagogik, Familie, Jugend und Gast. Alle Rollen hat eine KI übernommen, keine Personen. Aussagen über hebräische und griechische Wörter sind grösstenteils am Urtext nachgesehen.
- **Nicht geprüft:** Keine theologische, pädagogische oder historische Fachperson hat die Inhalte durchgesehen, keine jüdische Person die Texte zu den Festen, und keine Familie hat sie ausprobiert.
- **Ohne Einzelbeleg:** Angaben unter «Damals» im Leseplan stützen sich auf die genannte Bibelstelle oder auf allgemeines Grundwissen. Belegt sind bisher rund achtzig Angaben ([QUELLEN.md](QUELLEN.md)), darunter das meiste zu «Heute» bei den jüdischen Festen. Auch einige Hinweise bei den Personen im Neuen Testament, etwa wer mit wem verwandt war, sind Grundwissen ohne Einzelbeleg.
- **Bibeltext auf der Seite:** Level Bible ist eine Arbeitsfassung. Eine Fachperson hat sie noch nicht geprüft.
- **Offen:** «Wer ist wer?» enthält nicht alle Personen der Bibel, sondern jene, die im Leseplan vorkommen, ein Amt hatten oder eine eigene Geschichte haben. Die Koordinaten sind übernommen und nur grob geprüft.

## Ändern

Die Dateien in `inhalte/` sind die Quelle. Die Ansichten werden daraus erzeugt. Alle Werkzeuge brauchen nur Python 3, zum Bauen und Prüfen einmal auch das Netz: Bibeltext und Verszählung kommen aus Level Bible ([BIBELSTELLEN.md](docs/BIBELSTELLEN.md)).

```bash
python3 werkzeug/ansicht.py
```

```bash
python3 werkzeug/pruefen.py
```

## Website

Die Gestaltung liegt in `website/`, das Bauwerkzeug ist `werkzeug/website.py`. Es schreibt fertige Seiten nach `dist/` (nicht im Git).

```bash
python3 werkzeug/website.py
```

```bash
python3 -m http.server 8791 --bind 127.0.0.1 --directory dist
```

Danach ist der Entwurf unter `http://localhost:8791` zu sehen. Vor dem Aufschalten prüfen, ob jeder Verweis stimmt und jede Bibelstelle ein Link mit Text ist:

```bash
python3 -B werkzeug/links.py
```

Jeder Push nach `main` wird von GitHub geprüft, gebaut und ins Cloudflare-Konto CLS ausgeliefert, nach demselben Muster wie Level Bible und Zakkai ([deploy.yml](.github/workflows/deploy.yml)): https://clslife.cls-622.workers.dev, gesperrt für Suchmaschinen.

Bis `clslife.org` umgestellt ist, die bisherige Vorschau von Hand aktualisieren (nach dem Bauen, mit Anmeldung bei Cloudflare über `npx wrangler@4 login`; Einstellungen in `wrangler.jsonc`):

```bash
npx --yes wrangler@4 deploy
```

Seit den Rückmeldungen gehört ein kleiner Server dazu (`server/`). Der einfache Python-Server oben zeigt darum alle Seiten, aber keine Rückmeldungen. Wie man auch diese lokal ausprobiert, steht in [MITLESEN.md](docs/MITLESEN.md).

- **Verwandt mit Level Bible:** Leseschrift Literata, viel Ruhe, helle und dunkle Ansicht (wie das Gerät, mit Sonne/Mond umschaltbar), Links direkt auf die Bibelstelle.
- **Klar CLS:** Magenta, dazu Minze als Gegenfarbe und Tannengrün statt Schwarz. Hell stehen die drei Farben als grosse Flächen, dunkel liegt alles auf neutralem Grau, und Magenta und Minze setzen Akzente. Dazu der eigene Schriftzug, Überschriften in Figtree und die Treppe der Alter von 0 bis 15.
- **Fragen:** Die Startseite zieht zufällig aus dem ganzen Fundus (`dist/fragen.json`, beim Bauen erzeugt), 1262 Fragen und 329 Rätsel, bei denen man eine Geschichte an drei Zeichen erkennt. Beim ersten Besuch kommt eine Frage zum Auswählen. Das Gerät merkt sich, was schon dran war. `raten/` macht daraus die Rätselrunde für den Familientisch.
- **Abdeckung** (`leseplan/abdeckung/`): jedes der 1189 Kapitel ein Kästchen in zwei Tönen, kräftig für die Lesetexte, heller für «Mehr dazu», gefüllt nach dem Anteil der Verse. Umschaltbar nach Alter, nur Lesetexte und «Das haben wir schon gelesen» (die eigenen Häkchen, nur auf diesem Gerät gespeichert). Mit «Mehr dazu» sind es alle 66 Bücher, 746 Kapitel (63 Prozent) und 44 Prozent der Verse, mit den Lesetexten allein ebenfalls alle Bücher, 598 Kapitel (50 Prozent) und 38 Prozent der Verse. Startseite und Leseplan zeigen dasselbe Feld. Gerechnet wird in `werkzeug/abdeckung.py`. Was ganz fehlt, steht in `werkzeug/luecken.json` und wird beim Bauen am Plan geprüft.
- **Lesepfade** (`lesepfade/`): jeder Pfad eine Linie mit Stationen, dazu Vergleich, «Verschieden verstanden» mit Quellen und Verweise zum Leseplan. Gebaut in `werkzeug/lesepfade.py`.
- **Leseplan** (`leseplan/`): Suche über alle Abschnitte und Lesepfade (`dist/leseplan.json`, erst beim Suchen geladen), bis 9 Jahre «Für heute» mit drei Abschnitten ohne Hinweis (`fuer_heute` in `inhalte/leseplan.json`). Wo Level Bible das Buch übersetzt hat, steht der Bibeltext auf der Seite. Er wird beim Bauen geholt.
- **Welt** (`welt/`): vier Fragen, die beim Lesen auftauchen. Wann? Die Bibel in elf Schritten. Wo? Karten, auf denen man mit «Losgehen» von Station zu Station geht. Wer? 443 Menschen mit Suche und Ratespiel. Welches Buch? Alle 66 mit vier Einstiegen. Dazu der Jahreskreis der Feste und das Bogenbild zum Alten Testament im Neuen. Jeder Abschnitt im Leseplan führt dorthin und zurück; die Verknüpfungen rechnet `werkzeug/kompass.py` beim Bauen aus den Bibelstellen und Namen. Gebaut in `werkzeug/sammlungen.py`, `werkzeug/kompass.py` und `werkzeug/karte.py`, die Umrisse der Küsten, Flüsse und Seen liegen in `werkzeug/karte-grund.json`.
- **Ton:** Das Bauwerkzeug bricht ab, wenn die eigenen Seitentexte abwertend von früherer Arbeit reden (Liste in `werkzeug/website.py`).
- **Bibelstellen** sind überall Links und öffnen den Text in einem Fenster auf der Seite. Fenster und Text kommen von Level Bible. Dort sind alle 66 Bücher übersetzt. Regeln und Aufbau: [BIBELSTELLEN.md](docs/BIBELSTELLEN.md).
- **Über uns** (`ueber/`) und **Impressum und Datenschutz** (`impressum/`): stehen in `werkzeug/website.py`, die Mailadresse einmal in `POST`.
- **Vor dem Wechsel auf clslife.org nötig:** Die Schritte stehen in [OFFEN.md](docs/OFFEN.md#vor-dem-wechsel-auf-clslifeorg).

## Was die Prüfung leistet

`werkzeug/pruefen.py` kontrolliert Stellenangaben, Kennungen, Felder, Schreibweise der Namen und Titel, die Länge von Fragen und Versen und ob derselbe Vers überall gleich lautet. Ob ein Satz dem Bibeltext entspricht, muss ein Mensch lesen.
