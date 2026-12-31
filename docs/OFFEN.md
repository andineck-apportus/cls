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

- **Verse zum Mitnehmen angleichen.** Wo Level Bible ein Buch übersetzt hat, gilt dessen Wortlaut ([QUELLEN.md](../QUELLEN.md)). Am 31.12.2026 stehen 216 von 343 vergleichbaren Versen ab 6 Jahren nicht wörtlich so im Bibeltext, am meisten in 1. Mose, 2. Mose, Apostelgeschichte und Römer. `python3 -B werkzeug/merkverse.py` zählt sie, mit einem Buch (`GEN`) zeigt es beide Fassungen. Ein Teil ist bewusst gekürzt, damit er allein verständlich ist (Regeln 26, 30 und 34 in [PRUEFUNG.md](PRUEFUNG.md)). Jeder braucht einen Blick: Wortlaut übernehmen oder die Kürzung lassen. Bis 5 Jahre darf der Vers einfacher sein.
- **Kurze Lesepfade mit dem Leseplan verbinden.** Zu 17 der 29 führt kein Abschnitt, und keiner der 29 führt in den Leseplan zurück. Beides verlangt der [Massstab](MASSSTAB.md): Neues steht nicht für sich allein.
- **Ein Vers doppelt:** Rut 1,16 ist in zwei kurzen Lesepfaden der Vers zum Mitnehmen (`K-anfang` und `K-familie`), gegen Entscheid 21. Einen ersetzen und die Prüfung in `werkzeug/pruefen.py` ergänzen.
- **Mitlesende einladen.** Alles ist bereit ([MITLESEN.md](MITLESEN.md), [PRUEFAUFTRAEGE.md](PRUEFAUFTRAEGE.md)). Bis jetzt ist keine Rückmeldung eingegangen. Zurzeit stehen keine Personen zur Verfügung.
- **Belege:** Viele Angaben unter «Damals» haben noch keine einzelne Quelle. Die Koordinaten der Karten sind nur grob geprüft.
- **Lücken im Leseplan,** harte Texte, die je einen guten Platz brauchen: Entscheid 109.
- **Später, wenn es gebraucht wird:** Entscheide 78 (Bauten, Gottes Namen, Gruppenstunden, Gleichnisse und Wunder, Themenreihen) und 110 (Filter nach Dauer und Material). Nicht vorgesehen: Entscheid 79.

## In Level Bible

- **Ein Vers zu früh:** Ein Link zu mehreren Versen (`#/GEN/1,26`) landet beim ersten Öffnen manchmal einen Vers davor, am 31.12.2026 bei 26 von 72 Stichproben. Links zu einem einzelnen Vers und zu einem Kapitel sind nicht betroffen. Der Fehler liegt in Level Bible und ist dort in der Roadmap vermerkt.
- **Noch nicht übersetzt:** 19 Bücher, darunter die Psalmen und die meisten Propheten. Dort führt das Fenster zur Lutherbibel. Neue Bücher erscheinen im Fenster von selbst. Für «Hier lesen» neu bauen und aufschalten ([BIBELSTELLEN.md](BIBELSTELLEN.md#neue-bücher-und-neue-fassungen)), danach die Verse zum Mitnehmen aus diesem Buch vergleichen.
