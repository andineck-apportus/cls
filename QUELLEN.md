# Quellen

| Teil | Herkunft |
|---|---|
| Auswahl der Themen, Bibelstellen und Kartenstationen | Unterrichtsmaterial und Website der Christlichen Lebensschulung CLS, vom Verein zur Verwendung freigegeben |
| 171 Abschnitte im Leseplan (`herkunft: ergaenzung`) | 2026 ergänzt, um Lücken zu schliessen; nicht aus dem CLS-Material |
| Texte | neu verfasst, 2026 |
| Koordinaten der Orte (`breite`, `laenge`, `lage`, `openbible_id`) | [OpenBible.info](https://www.openbible.info/geo/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Küsten, Flüsse und Seen der Karten (`werkzeug/karte-grund.json`) | [Natural Earth](https://www.naturalearthdata.com/), 1:50 Mio., gemeinfrei, auf den Ausschnitt zugeschnitten. Es sind die heutigen Küsten |
| Schriftzug und Magenta | nach einem CLS-Entwurf von 2018, Schriftzug als Vektor nachgezeichnet. Minze und Tannengrün sind neu dazugekommen |
| Zeichen (`werkzeug/zeichen.json`) | [Lucide](https://lucide.dev/), ISC-Lizenz (Teile aus Feather, MIT), Lizenztext in `werkzeug/zeichen-lizenz.txt`. Im selben Stil selbst gezeichnet: Brot, Schaf, Löwe, Esel, Kamel, Schlange, Taube, Öllampe, Harfe, Horn, Leiter, Brunnen, Krippe, Kreuz, Stein, Stab, Netz, Tafeln, Arche, Wal, Schleuder, Mantel, Finger, Sterne, Heuschrecke, Nase |
| Schriften | [Literata](https://github.com/googlefonts/literata) und [Figtree](https://github.com/erikdkennedy/figtree), beide SIL Open Font License 1.1, Lizenztexte in `website/schriften/` |
| Entfernungen | aus diesen Koordinaten gerechnet, Luftlinie |

Wer die Karten zeigt, nennt OpenBible.info als Quelle der Koordinaten.

Bibeltext aus gedruckten Bibeln ist nicht enthalten, nur Stellenangaben, eigene Umschreibungen und Verse aus unserer eigenen Übersetzung in Level Bible (CC0, `inhalte/bibeltext.json`, Stand der Übernahme steht in der Datei). Sie ist aus dem Urtext übersetzt, noch nicht von einer Fachperson geprüft und hier an drei Stellen angepasst: «der HERR» statt JHWH, fünf ergänzte Anführungszeichen und ohne den späteren kurzen Schluss nach Mk 16,8. Kurze Zitate in den Lesepfaden stammen aus der eigenen Übersetzung von Level Bible (CC0). Die Verse zum Mitnehmen (`merkvers`) sind eigene Übertragungen aus dem Hebräischen und Griechischen; wo es die Übersetzung von Level Bible schon gibt, gilt ihr Wortlaut.

Für die Lesarten und einzelne Angaben zum Hintergrund in den Lesepfaden stehen die Quellen mit Link in `inhalte/lesepfade.json`. Sie sind nur zusammengefasst, nicht übernommen.

## Nachgeschlagene Angaben

Stand 28.12.2026. Geprüft ist, ob die Angabe mit der Quelle übereinstimmt. Kennungen mit «L-» stehen im Leseplan (unter «Damals» oder in der Anregung), die übrigen im Zeitstrahl (`inhalte/zeit.json`).

| Abschnitt | Angabe | Quelle |
|---|---|---|
| L-E12B-05 | Steintafel zu den Gebeinen Usijas | [Israel Museum](https://artsandculture.google.com/asset/epitaph-of-king-uzziah-of-judah-unknown/mwG1JLYHEx7fMA), [COJS](https://cojs.org/?p=6504) |
| L-E12B-06 | Manasse liefert mit anderen Königen Baumaterial nach Ninive | [Livius: Esarhaddon's Prism B](https://www.livius.org/sources/content/anet/291-esarhaddons-prism-b/) |
| L-E12B-07 | Tontafeln über Öl für König Jojachin und seine Söhne | [Jehoiachin's Rations Tablets](https://en.wikipedia.org/wiki/Jehoiachin%27s_Rations_Tablets), [COJS](https://cojs.org/babylonian_ration_list-_king_jehoiakhin_in_exile-_592-1_bce/) |
| L-1YT3-05, L-1KI4-03 | Sanherib schliesst Hiskija ein «wie einen Vogel im Käfig» und behauptet keine Eroberung | [Metropolitan Museum](https://www.metmuseum.org/exhibitions/listings/2014/assyria-to-iberia/blog/posts/sennacherib-and-jerusalem), [Sennacherib's Annals](https://en.wikipedia.org/wiki/Sennacherib%27s_Annals) |
| L-E10B-04 | Satz aus 3Mo 25,10 auf der Freiheitsglocke | [National Park Service](https://www.nps.gov/inde/learn/historyculture/stories-libertybell.htm) |
| L-2PR3-03 | Ovid: Zwei Götter klopfen verkleidet an, nur ein altes Paar öffnet | [Metamorphosen 8,611–724](https://poets.org/poem/metamorphosis-viii-611-724/print) |
| L-2YT4-06 | Papyrusbrief um 407 v. Chr.: Sanballat, Statthalter von Samaria | [Elephantine papyri](https://en.wikipedia.org/wiki/Elephantine_papyri_and_ostraca), [Biblical Archaeology Society](https://library.biblicalarchaeology.org/sidebar/dear-jerusalem-priests-petition-to-rebuild-their-temple/) |
| L-2PR2-11 | Bileams Satz steht am Anfang eines jüdischen Gebets beim Betreten der Synagoge | [Ma tovu](https://en.wikipedia.org/wiki/Ma_tovu), [My Jewish Learning](https://www.myjewishlearning.com/article/mah-tovu-seeking-the-good/) |
| L-E13A-04 | «I know that my Redeemer liveth» in Händels «Messias» | [Messiah Part III](https://en.wikipedia.org/wiki/Messiah_Part_III) |
| ur | Flutgeschichte im Gilgamesch-Epos, elfte Tafel | [British Museum](https://www.britishmuseum.org/collection/object/W_K-3375), [Gilgamesh flood myth](https://en.wikipedia.org/wiki/Gilgamesh_flood_myth) |
| auszug | Stele des Pharao Merenptah, um 1208 v. Chr.: ältester bekannter Beleg für «Israel» ausserhalb der Bibel | [Merneptah Stele](https://en.wikipedia.org/wiki/Merneptah_Stele) |
| koenige | Inschrift von Tel Dan, 9. Jahrhundert v. Chr.: nach verbreiteter Lesung «Haus Davids» | [Tel Dan stele](https://en.wikipedia.org/wiki/Tel_Dan_stele), [The Jewish Museum](https://thejewishmuseum.org/exhibitions/tel-dan-stele/) |
| jesus | Jesus kommt vor dem Tod des Herodes zur Welt, also vor 4 v. Chr.; unsere Jahreszählung rechnet anders | [Biblical Archaeology Society](https://www.biblicalarchaeology.org/daily/people-cultures-in-the-bible/jesus-historical-jesus/when-was-jesus-born-bc-or-ad/) |

Nachgelesen ist jeweils nur die Stelle, um die es geht. Die Seiten der Biblical Archaeology Society, des Metropolitan Museum und des National Park Service lagen nur als Auszug einer Websuche vor, ebenso alle vier Zeilen zum Zeitstrahl.
