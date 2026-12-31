# Was offen ist

Stand 31.12.2026. Wer etwas erledigt, streicht es hier und hält den Entscheid in [ENTSCHEIDE.md](ENTSCHEIDE.md) fest.

## Vor dem Wechsel auf clslife.org

Der Wechsel geschieht erst auf Auftrag des Herausgebers. Stand der Domains: `clslife.org` ist registriert und empfängt Mails, die Adresse im Browser zeigt aber noch nicht auf diese Website. Unter `cls4all.ch` läuft die bisherige Website.

1. **Auf echten Geräten testen:** Smartphone, Safari, Firefox, Bildschirmleser. Bisher nur in Chromium am Computer geprüft, auch in schmaler Ansicht.
2. **Rückmelden testen:** Knopf und Antippen eines Satzes zusammen mit dem Fenster für Bibelstellen. Das ist im Browser noch nicht ausprobiert.
3. **DNS zu Cloudflare umziehen.** Eine eigene Domain an einem Worker braucht die DNS-Zone bei Cloudflare. **Die Einträge für Mails müssen mit, sonst kommt nichts mehr an:** MX, SPF, DKIM und DMARC. Vor dem Umzug notieren, danach vergleichen:

```bash
dig +short clslife.org MX; dig +short clslife.org TXT; dig +short _dmarc.clslife.org TXT
```

   Den Namen des DKIM-Eintrags zeigt der Mailanbieter. Nach dem Umzug eine Mail hin und zurück schicken.
4. **Domain verbinden:** `clslife.org` und `www.clslife.org` als eigene Domain des Workers `clslife`, `www` leitet weiter. Den heutigen Platzhalter für `www` (CNAME) zuerst löschen, sonst nimmt Cloudflare die Adresse nicht an.
5. **Sperre aufheben:** `noindex` steht in `werkzeug/website.py` im Seitenkopf. `werkzeug/links.py` verlangt es heute auf jeder Seite; diese Prüfung im selben Schritt umkehren.
6. **Fuss anpassen:** «Entwurf vom Dezember 2026» in `werkzeug/website.py`.
7. **Vorschau-Adresse schliessen:** Ohne `noindex` wäre auch `clslife.andineck.workers.dev` für Suchmaschinen offen. Sie in `wrangler.jsonc` mit `"workers_dev": false` abschalten, sobald niemand mehr einen alten Link braucht.
8. **Adresse nachführen:** `ADRESSE` in `werkzeug/rueckmeldungen.py`, dazu die Links in `docs/PRUEFUNG.md`, `docs/PRUEFAUFTRAEGE.md` und `AGENTS.md`. Der Code einer Einladung ist im Browser je Adresse gespeichert: Wer schon mitliest, braucht seinen Link mit der neuen Adresse.
9. **Impressum und Datenschutz** nochmals lesen: Stimmt jeder Satz noch?
10. **`cls4all.ch` ablösen:** auf `clslife.org` weiterleiten, alte Mails sichern, entscheiden, wie lange die alten Mailadressen noch gelten. Erst danach das bisherige Hosting kündigen.

## An den Inhalten

- **Verse zum Mitnehmen angleichen, sobald die ganze Bibel übersetzt ist.** Ab 6 Jahren sollen sie im Wortlaut von Level Bible stehen, gekürzt, aber nicht umformuliert (Entscheid 141, Regeln 26, 30 und 34 in [PRUEFUNG.md](PRUEFUNG.md)). Am 31.12.2026 stehen 340 von 481 vergleichbaren Versen nicht wörtlich so im Bibeltext, dazu 45 Zitate im Leseplan (Regel 69). 26 Verse liegen in Büchern, die noch fehlen. `python3 -B werkzeug/merkverse.py` zählt beides, mit einem Buch (`GEN`) zeigt es die Fassungen nebeneinander. Wird ein Vers so zu schwer oder zu lang, einen anderen aus demselben Abschnitt nehmen.
- **Kurze Lesepfade mit dem Leseplan verbinden.** Zu 17 der 29 führt kein Abschnitt, und keiner der 29 führt in den Leseplan zurück. Beides verlangt der [Massstab](MASSSTAB.md): Neues steht nicht für sich allein.
- **Ein Vers doppelt:** Rut 1,16 ist in zwei kurzen Lesepfaden der Vers zum Mitnehmen (`K-anfang` und `K-familie`), gegen Entscheid 21. Einen ersetzen und die Prüfung in `werkzeug/pruefen.py` ergänzen.
- **Mitlesende einladen.** Alles ist bereit ([MITLESEN.md](MITLESEN.md), [PRUEFAUFTRAEGE.md](PRUEFAUFTRAEGE.md)). Bis jetzt ist keine Rückmeldung eingegangen. Zurzeit stehen keine Personen zur Verfügung.
- **Belege:** Viele Angaben unter «Damals» haben noch keine einzelne Quelle. Die Koordinaten der Karten sind nur grob geprüft.
- **Lücken im Leseplan,** harte Texte, die je einen guten Platz brauchen: Entscheid 109.
- **Später, wenn es gebraucht wird:** Entscheide 78 (Bauten, Gottes Namen, Gruppenstunden, Gleichnisse und Wunder, Themenreihen) und 110 (Filter nach Dauer und Material). Nicht vorgesehen: Entscheid 79.

## In Level Bible

- **Noch nicht übersetzt:** 10 Bücher, Jeremia, Klagelieder und Amos bis Maleachi ohne Obadja und Jona (Stand 31.12.2026). Voraussichtlich ist die Bibel in den ersten Januartagen 2027 vollständig. Dann neu bauen und aufschalten ([BIBELSTELLEN.md](BIBELSTELLEN.md#neue-bücher-und-neue-fassungen)) und die Verse zum Mitnehmen angleichen.
- **«Jah» in den Psalmen:** In der Fassung mit «der HERR» bleibt «Jah» stehen, die kurze Form von JHWH, zum Beispiel in Ps 150,6. Unter «Hier lesen» erklären wir es, ebenso «Sela» (`WORTE` in `werkzeug/bibeltext.py`). Im Fenster fehlt die Erklärung. Das gehört in Level Bible gelöst, dann kann sie hier weg.
