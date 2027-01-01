# Was offen ist

Stand 1.1.2027. Wer etwas erledigt, streicht es hier und hält den Entscheid in [ENTSCHEIDE.md](ENTSCHEIDE.md) fest.

## Vor dem Wechsel auf clslife.org

Der Wechsel geschieht erst auf Auftrag des Herausgebers. **Vorbereitet am 1.1.2027:** Die Website wird im Cloudflare-Konto CLS ausgeliefert, und die DNS-Zone `clslife.org` liegt dort bereit, mit allen Einträgen für Mails (Schritt 3). Umgestellt sind die Nameserver noch nicht. Beim Wechsel auch die Einladungen aus der bisherigen Datenbank übernehmen. Stand der Domains: `clslife.org` ist registriert und empfängt Mails, die Adresse im Browser zeigt aber noch nicht auf diese Website. Unter `cls4all.ch` läuft die bisherige Website.

1. **Auf echten Geräten testen:** Smartphone, Safari, Firefox, Bildschirmleser. Bisher nur in Chromium am Computer geprüft, auch in schmaler Ansicht.
2. **Rückmelden testen:** Knopf und Antippen eines Satzes zusammen mit dem Fenster für Bibelstellen. Das ist im Browser noch nicht ausprobiert.
3. **DNS zu Cloudflare umziehen.** Eine eigene Domain an einem Worker braucht die DNS-Zone bei Cloudflare. **Die Einträge für Mails müssen mit, sonst kommt nichts mehr an:** MX, SPF, DKIM und DMARC. Vor dem Umzug notieren, danach vergleichen:

```bash
dig +short clslife.org MX; dig +short clslife.org TXT; dig +short _dmarc.clslife.org TXT
```

   Den Namen des DKIM-Eintrags zeigt der Mailanbieter. Nach dem Umzug eine Mail hin und zurück schicken.
4. **Domain verbinden:** `clslife.org` und `www.clslife.org` als eigene Domain des Workers `clslife`, `www` leitet weiter. Den heutigen Platzhalter für `www` (CNAME) zuerst löschen, sonst nimmt Cloudflare die Adresse nicht an.
5. **Sperre aufheben:** `noindex` steht in `werkzeug/website.py` im Seitenkopf. `werkzeug/links.py` verlangt es heute auf jeder Seite; diese Prüfung im selben Schritt umkehren.
6. **Fuss anpassen:** «Entwurf vom Januar 2027» in `werkzeug/website.py`. Was dort künftig steht, entscheidet der Herausgeber.
7. **Vorschau-Adresse schliessen:** Ohne `noindex` wäre auch `clslife.andineck.workers.dev` für Suchmaschinen offen. Sie in `wrangler.jsonc` mit `"workers_dev": false` abschalten, sobald niemand mehr einen alten Link braucht.
8. **Adresse nachführen:** `ADRESSE` in `werkzeug/rueckmeldungen.py`, dazu die Links in `docs/PRUEFUNG.md`, `docs/PRUEFAUFTRAEGE.md` und `AGENTS.md`. Der Code einer Einladung ist im Browser je Adresse gespeichert: Wer schon mitliest, braucht seinen Link mit der neuen Adresse.
9. **Impressum und Datenschutz** nochmals lesen: Stimmt jeder Satz noch?
10. **`cls4all.ch` ablösen:** auf `clslife.org` weiterleiten, alte Mails sichern, entscheiden, wie lange die alten Mailadressen noch gelten. Erst danach das bisherige Hosting kündigen.

## An den Inhalten

- **Zwei kurze Lesepfade ohne Weg vom Leseplan her:** Zu `K-anfang` und `K-ruhe` führt kein Abschnitt (Feld `lesepfad`), weil keiner gut passt. Die übrigen 28 sind in beide Richtungen verbunden.
- **Ein Einstieg für Gruppen.** CLS soll auch Gruppen und Gemeinden Material geben. Heute muss sich eine Gruppe selbst zusammensuchen, was sie braucht. Empfehlung: eine einzige Seite «Mit einer Gruppe», die zu jedem Abschnitt im Leseplan denselben einfachen Ablauf vorschlägt (raten, lesen, etwas daraus machen, Vers mitnehmen), mit zehn ausgewählten Abschnitten zum Anfangen und einer Druckansicht. Keine fertigen Gruppenstunden (Entscheid 78). Zuerst die Positionierung klären, siehe unten.
- **Themen für Erwachsene.** Der Leseplan hört bei 15 auf, danach gibt es nur die Lesepfade. Empfehlung: zwei oder drei kurze Lesepfade aus der Sicht von Erwachsenen, etwa zum Loslassen, zum Alleinsein und zum Älterwerden, im gleichen Aufbau.
- **Anregungen bei 14 und 15 Jahren abwechseln.** «Schreib auf», «frag jemanden» und «ohne Handy» kommen dort oft vor, bei 10 bis 12 das Kissen und die Sprachnachricht. Empfehlung: bei der nächsten Überarbeitung je Reihe höchstens einmal (Regel 76).
- **«Entdecken» ist die textlastigste Seite.** Viele Fragen unter «Weiterdenken» sind abstrakt. Empfehlung: nicht neu schreiben, sondern die schwächsten dreissig Texte streichen oder in den Leseplan holen.
- **«Heute» bei 8 Jahren** endet oft mit «Warum wohl …?». Das klingt nach Schulstunde. Empfehlung: in der nächsten Runde die Hälfte davon als Beobachtung stehen lassen.
- **Mitlesende einladen.** Alles ist bereit ([MITLESEN.md](MITLESEN.md), [PRUEFAUFTRAEGE.md](PRUEFAUFTRAEGE.md)). Bis jetzt ist keine Rückmeldung eingegangen. Zurzeit stehen keine Personen zur Verfügung.
- **Belege:** Viele Angaben unter «Damals» haben noch keine einzelne Quelle. Die Koordinaten der Karten sind nur grob geprüft.
- **Lücken im Leseplan,** harte Texte, die je einen guten Platz brauchen: Entscheid 109.
- **Später, wenn es gebraucht wird:** Entscheide 78 (Bauten, Gottes Namen, Gruppenstunden, Gleichnisse und Wunder, Themenreihen) und 110 (Filter nach Dauer und Material). Nicht vorgesehen: Entscheid 79.

## Positionierung: CLS, Level Bible und Zakkai

Der Herausgeber will das später schärfen. Es ist noch nichts davon umgesetzt. Seine Richtung:

| | Für wen | Art |
|---|---|---|
| **CLS** | Familien, Gruppen und Gemeinden | Material zum gemeinsamen Lesen, Raten und Weiterdenken |
| **Zakkai** | eine Person für sich | spielerisch, mit Bild und Ton, zum Behalten |
| **Level Bible** | eine Person für sich | Bibelstudium, ohne viel Spielerisches |

Offene Fragen an den Herausgeber:

1. Sollen alle drei unter dem Namen CLS auftreten, oder bleiben es drei eigene Namen, die aufeinander verweisen?
2. Die Fragen auf der Startseite und die Rätselrunde sind spielerisch und für eine Person. Bleiben sie bei CLS, oder verweist CLS dafür stärker auf Zakkai?
3. Der Leseplan ab 10 Jahren spricht Jugendliche selbst an. Ist CLS dann für Jugendliche allein oder für Gruppen von Jugendlichen gedacht?
4. Was bekommt eine Gemeinde, das eine Familie nicht braucht: einen Ablauf für Gruppen, Druckvorlagen, einen Jahresplan nach dem Kirchenjahr?
5. Zeigen Level Bible und Zakkai umgekehrt auf CLS, und wo?
6. Zakkai lässt sich heute allein oder zusammen spielen, und so steht es auf der Website. Bleibt das, wenn Zakkai das persönliche Angebot ist?

## In Level Bible

- **«Jah» in den Psalmen:** In der Fassung mit «der HERR» bleibt «Jah» stehen, die kurze Form von JHWH, zum Beispiel in Ps 150,6. Unter «Hier lesen» erklären wir es, ebenso «Sela» (`WORTE` in `werkzeug/bibeltext.py`). Im Fenster fehlt die Erklärung. Das gehört in Level Bible gelöst, dann kann sie hier weg.
