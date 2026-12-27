# Christliche Lebensschulung CLS: Inhalte für clslife.org

Dieses Repository enthält die Inhalte für die neue Website des Vereins CLS. Sie löst `cls4all.ch` ab und kommt auf `clslife.org`.

Aufgenommen ist nur, was geprüft ist, beim Bibeltext bleibt und einen Mehrwert bietet. Der [Massstab](docs/MASSSTAB.md) beschreibt die Auswahl, [QUELLEN.md](QUELLEN.md) die Herkunft.

**Stand 27.12.2026:** Die Inhalte sind bereit zur Durchsicht. Von der Website gibt es einen ersten Entwurf mit Startseite, Entdecken und Leseplan. Er liegt als Vorschau bei Cloudflare, gesperrt für Suchmaschinen. Unter clslife.org ist er noch nicht.

## Inhalte

| Paket | Umfang | Lesen | Daten |
|---|---|---|---|
| Entdecken | 211 Impulse zu Bibelabschnitten: beobachten, fragen, weiterdenken | [Ansicht](ansicht/entdecken.md) | [JSON](inhalte/entdecken.json) |
| Lesepfade | 5 Wege mit 28 Stationen, dazu Lesarten mit Quellen | [Ansicht](ansicht/lesepfade.md) | [JSON](inhalte/lesepfade.json) |
| Leseplan | 468 Abschnitte in 56 Reihen, von 0 bis 15 Jahren | [Ansicht](ansicht/leseplan.md) | [JSON](inhalte/leseplan.json) |
| Altes Testament im Neuen | 217 Bezüge, jeder kurz erklärt | [Ansicht](ansicht/at-im-nt.md) | [JSON](inhalte/at-im-nt.json) |
| Feste | 14 Feste und besondere Zeiten | [Ansicht](ansicht/feste.md) | [JSON](inhalte/feste.json) |
| Ämter und Herrscher | 145 Einträge zu Ämtern, 47 Herrscher anderer Völker | [Ansicht](ansicht/aemter.md) | [JSON](inhalte/aemter.json) |
| Karten | 6 Wege, 3 Ortslisten, 25 Stationen zu weiteren Wegen | [Ansicht](ansicht/karten.md) | [JSON](inhalte/karten.json) |

## Was geprüft ist und was nicht

- **Geprüft:** Jede Stellenangabe existiert. Die Antworten unter «Entdecken» sind einzeln mit den Versen verglichen, die übrigen Texte gegengelesen. Aussagen über hebräische und griechische Wörter sind grösstenteils am Urtext nachgesehen.
- **Nicht geprüft:** Eine theologische oder pädagogische Fachperson hat die Inhalte noch nicht durchgesehen.
- **Offen:** Für Cäsarea Philippi, den Ölberg und Rhegion fehlen die Koordinaten.

## Ändern

Die Dateien in `inhalte/` sind die Quelle. Die Ansichten werden daraus erzeugt. Alle Werkzeuge brauchen nur Python 3.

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

Danach ist der Entwurf unter `http://localhost:8791` zu sehen.

Vorschau aktualisieren (nach dem Bauen, mit Anmeldung bei Cloudflare über `npx wrangler@4 login`; Einstellungen in `wrangler.jsonc`):

```bash
npx --yes wrangler@4 deploy
```

- **Verwandt mit Level Bible:** Leseschrift Literata, viel Ruhe, helle und dunkle Ansicht (wie das Gerät, mit Sonne/Mond umschaltbar), Links direkt auf die Bibelstelle.
- **Klar CLS:** Magenta, hell als grosse Fläche, dunkel als Treppe auf neutralem Grau ohne Farbstich; eigener Schriftzug, Überschriften in Figtree, die Treppe der Alter von 0 bis 15.
- **Bibelstellen** öffnen sich in Level Bible, wenn das Buch dort übersetzt ist (Liste `LEVEL` im Bauwerkzeug), sonst in der Lutherbibel auf bibleserver.com.
- **Vor dem Aufschalten nötig:** Kontakt und Impressum, die Sperre für Suchmaschinen (`noindex`) entfernen.

## Was die Prüfung leistet

`werkzeug/pruefen.py` kontrolliert Stellenangaben, Kennungen, Felder, Schreibweise der Namen und Titel. Ob ein Satz dem Bibeltext entspricht, muss ein Mensch lesen.
