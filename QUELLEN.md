# Quellen

| Teil | Herkunft |
|---|---|
| Auswahl der Themen, Bibelstellen und Kartenstationen | Unterrichtsmaterial und Website der Christlichen Lebensschulung CLS, vom Verein zur Verwendung freigegeben |
| 175 Abschnitte im Leseplan (`herkunft: ergaenzung`) | 2026 ergänzt, um Lücken zu schliessen; nicht aus dem CLS-Material |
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

## Belege aus der sechsten Prüfung

Stand 29.12.2026. Am Schluss jeder Zeile steht, wie weit die Quelle gelesen ist: **N** laut Prüfprotokoll an der Quelle nachgelesen, **A** nur Auszug oder Zusammenfassung einer Websuche. Kennungen mit «F-» stehen bei den Festen, «A-» beim Alten Testament im Neuen, «H-» und «N-» bei den Personen, «W-» bei den Karten, «B-» bei den Büchern, «LP-» und «K-» bei den Lesepfaden.

| Eintrag | Angabe | Quelle | |
|---|---|---|---|
| L-1DC1-10 | Ochse und Esel kennen wir von Bildern, die viel später entstanden sind | [smb.museum-digital.de](https://smb.museum-digital.de/pdf/object/141408.pdf?lang=de) | A |
| L-1KI1-10 | Langes Gebet nach Dan 3,23 in katholischen und orthodoxen Bibeln | [bibleserver.com](https://www.bibleserver.com/EU/Daniel3) | N |
| L-1MI1-03 | In Babylonien nahm man für grosse Tempel gebrannte Ziegel und Asphalt, weil es dort kaum Steine gab (1Mo 11,3) | [courses.lumenlearning.com](https://courses.lumenlearning.com/suny-arthistory1/chapter/ziggurat-of-ur/) | A |
| L-1MI1-09 | Abraham wiegt das Silber ab, denn Münzen gab es noch nicht (1Mo 23,16) | [economics.yale.edu](https://economics.yale.edu/sites/default/files/2024-09/First_Coins_Working_Version_Yale_20240909.pdf) | A |
| L-1MI2-08 | Eiserne Wagen: wohl Holz mit Teilen aus Eisen | [library.biblicalarchaeology.org](https://library.biblicalarchaeology.org/sidebar/did-the-canaanites-really-have-iron-chariots/) | A |
| L-1PR4-09 | Weintropfen für jede Plage | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/alles-in-ordnung) | N |
| L-1PS2-07 | eine Tasche und eine Schleuder dabei, ein Band zum Steinewerfen (1Sam 17,40) | [dadslife.de](https://dadslife.de/steinschleuder/) | A |
| L-1PS4-05 | Brot aus Tonofen und Glut | [biblicalarchaeology.org](https://www.biblicalarchaeology.org/daily/ancient-cultures/daily-life-and-practice/biblical-bread-baking-like-the-ancient-israelites/) | N |
| L-1PT1-09 | «Auge für Auge» als Geldersatz (Talmud, Bawa Kamma 83b–84a) | [myjewishlearning.com](https://www.myjewishlearning.com/article/bava-kamma-84/) | N |
| L-1PT3-07 | Schawuot erinnert an die Tora vom Sinai | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/schawuot-fest-der-tora) | N |
| L-1YT1-03 | Assyrien wird unter Tiglat-Pileser III. wieder Grossmacht | [Wikipedia: Tiglath-Pileser III](https://en.wikipedia.org/wiki/Tiglath-Pileser_III) | N |
| L-1YT2-01 | Echter Purpur war so teuer, dass nur sehr Reiche ihn trugen | [arkeonews.net](https://arkeonews.net/a-2000-year-old-fashion-fraud-roman-textiles-imitated-royal-murex-purple/) | A |
| L-2KI4-05 | Schriftrollen waren kostbar, und lesen konnten wohl nur wenige | [jjar.huji.ac.il](https://jjar.huji.ac.il/publications/literacy-kingdom-judah-typology-approaches-and-criticism-quantitative-perspectives) | A |
| L-2KI4-07 | «Äthiopien» hiess damals das Land südlich von Ägypten, im heutigen Sudan | [biblegateway.com](https://www.biblegateway.com/resources/encyclopedia-of-the-bible/Ethiopian-Eunuch), [Wikipedia: Ethiopian eunuch](https://en.wikipedia.org/wiki/Ethiopian_eunuch) | A |
| L-2MI3-04 | Drei Sea Mehl sind rund 36 Liter | [biblicaltraining.org](https://www.biblicaltraining.org/library/seah), [biblehub.com](https://biblehub.com/greek/4568.htm) | A |
| L-2MI3-05 | Felsgräber hatten vor allem Wohlhabende | [cambridge.org](https://www.cambridge.org/core/books/abs/archaeology-of-the-holy-land/ancient-jewish-tombs-and-burial-customs-to-70-ce/0C0B48471EC795D191D583248B24FD92) | A |
| L-2MI3-07 | Ein Hauptmann befehligt etwa achtzig Soldaten | [Wikipedia: Centuria](https://en.wikipedia.org/wiki/Centuria) | A |
| L-2PR1-12 | Am Sabbat kauft man nicht ein (Mischna Schabbat 23,5) | [sefaria.org](https://www.sefaria.org/Mishnah_Shabbat.23.5) | N |
| L-2PR3-05 | Areopag heisst ein Felshügel gleich daneben und auch der Rat der Stadt | [tyndalebulletin.org](https://tyndalebulletin.org/article/30550-the-speeches-of-acts-ii-the-areopagus-address.pdf) | A |
| L-2PS2-07 | das sonst Priester trugen (1Sam 2,18; 22,18) | [studylight.org](https://www.studylight.org/encyclopedias/tje/e/ephod) | A |
| L-2PT1-04 | Weintropfen für jede Plage | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/alles-in-ordnung) | N |
| L-2PT1-11 | Viele denken dabei an Aramäisch, die Alltagssprache im Land, andere an Hebräisch selbst | [cambridge.org](https://www.cambridge.org/core/journals/new-testament-studies/article/ancient-names-for-hebrew-and-aramaic-a-case-for-lexical-revision/81C2FAE3CE30151A091D4F632C92DCC6) | A |
| L-2YT2-01 | Ob man die Todesstrafe für Untreue noch vollstreckte, ist fraglich | [Wikipedia: Matthew 1:19](https://en.wikipedia.org/wiki/Matthew_1:19) | A |
| L-3YT1-01 | Verstümmelung von Mädchen ist in der Schweiz verboten | [bag.admin.ch](https://www.bag.admin.ch/de/massnahmen-gegen-weibliche-genitalverstuemmelung) | N |
| L-3YT1-03 | Wie man über Suizid berichtet, ohne zu schaden | [bag.admin.ch](https://www.bag.admin.ch/de/ueber-suizid-berichten) | N |
| L-3YT3-01 | Mit jeder Minute siehst du mehr schwache Sterne | [ncbi.nlm.nih.gov](https://www.ncbi.nlm.nih.gov/books/NBK11525/) | A |
| L-E04A-02 | Klippdachse sind etwa so gross wie Murmeltiere (Grösse nachgesehen, Vergleich eigenes Wissen) | [Wikipedia: Rock hyrax](https://en.wikipedia.org/wiki/Rock_hyrax) | A |
| L-E10A-03 | Vaterunser und Kaddisch | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/vom-kaddisch-zum-vaterunser/) | N |
| L-E11A-06 | Bei Lebensgefahr hilft man auch am Sabbat (Mischna, Joma 8,6) | [Wikipedia: Pikuach nefesh](https://en.wikipedia.org/wiki/Pikuach_nefesh) | N |
| L-E11B-03 | Fleisch gab es für die meisten Leute selten, vor allem an Festen | [Wikipedia: Ancient Israelite cuisine](https://en.wikipedia.org/wiki/Ancient_Israelite_cuisine) | A |
| L-E13B-02 | Ob Todesurteile vollstreckt wurden, ist unsicher (Mischna, Makkot 1,10) | [myjewishlearning.com](https://www.myjewishlearning.com/article/makkot-7/) | N |
| L-E13C-07 | Psalm 22 im jüdischen Gebet | [myjewishlearning.com](https://www.myjewishlearning.com/article/psalm-22-queen-esther-and-us/) | N |
| L-E13D-05 | Die Gemeinden trafen sich oft in Wohnhäusern (Röm 16,5) | [verbum.com](https://verbum.com/product/52224/the-earliest-christian-meeting-places-almost-exclusively-houses) | A |
| L-E15A-01 | Lage von Jugendlichen, die nicht heterosexuell sind; Beratung | [zhaw.ch](https://www.zhaw.ch/de/forschung/projekt/73495), [lgbtiq-helpline.ch](https://www.lgbtiq-helpline.ch) | N |
| L-E15A-02 | Gemeinsame Erklärung zur Rechtfertigung 1999 | [evangelisch.de](https://www.evangelisch.de/inhalte/144762/05-07-2017/historische-oekumene-erklaerung-wittenberg) | N |
| A-063 | Raschi zu 5Mo 18,15: Propheten wie Mose | [hebrewbible.app](https://hebrewbible.app/en/resources/commentary/Dewarim.18.15) | N |
| A-138 | Ps 31,6 im Abendgebet (Talmud, Berachot 5a) | [myjewishlearning.com](https://www.myjewishlearning.com/article/bedtime-shema/) | N |
| A-143 | 5Mo 21,22–23: Begräbnis am selben Tag | [jewishencyclopedia.com](https://www.jewishencyclopedia.com/articles/3842-burial) | N |
| A-279 | Jochanan ben Sakkai tröstet mit Hos 6,6 (Avot de-Rabbi Natan 4) | [intertextual.bible](https://intertextual.bible/text/matthew-9.13/avot-drabbi-natan-a-4) | N |
| B-EST | Der hebräische Estertext nennt Gott nicht | [opus.bibliothek.uni-wuerzburg.de](https://opus.bibliothek.uni-wuerzburg.de/files/10894/Schmitz_Ester_Erzaehlungen.pdf), [die-bibel.de](https://www.die-bibel.de/luther-und-die-apokryphen) | N |
| F-04 | Name Pessach | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/doppelter-genuss) | N |
| F-04 | Sederabend: Mazza und bittere Kräuter, kein Passalamm mehr | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/doppelter-genuss), [myjewishlearning.com](https://www.myjewishlearning.com/article/shankbone-zroah/) | N |
| F-07 | Schawuot ist heute vor allem das Fest der Tora | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/schawuot-fest-der-tora), [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/nacht-des-lernens/) | N |
| F-09 | Jom Kippur: rund 25 Stunden fasten | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/konzentriert-beim-fasten) | N |
| F-14 | Chanukka: acht Kerzen, das Ölwunder (Talmud, Schabbat 21b) | [juedische-allgemeine.de](https://www.juedische-allgemeine.de/religion/wundern-ueber-das-wunder) | N |
| H-026 | Mescha-Stele im Louvre | [collections.louvre.fr](https://collections.louvre.fr/en/ark:/53355/cl010120339) | N |
| H-042 | Belschazzar ist nach babylonischen Texten Sohn Nabonids | [Wikipedia: Belshazzar](https://en.wikipedia.org/wiki/Belshazzar) | N |
| H-044 | Kyros-Zylinder im British Museum | [britishmuseum.org](https://www.britishmuseum.org/explore/highlights/highlight_objects/me/c/cyrus_cylinder.aspx), [biblicalarchaeology.org](https://www.biblicalarchaeology.org/daily/ancient-cultures/the-cyrus-cylinder/) | N |
| H-046 | Xerxes bei griechischen Geschichtsschreibern, Ester nur in der Bibel | [thetorah.com](https://www.thetorah.com/article/if-achashverosh-is-xerxes-is-esther-his-wife-amestris), [Wikipedia: Ahasuerus](https://en.wikipedia.org/wiki/Ahasuerus) | N |
| K-anders | Wie Kirchen über andere Religionen denken | [vatican.va](https://www.vatican.va/archive/catechism_ge/p123a9p3_ge.htm), [lausanne.org](https://lausanne.org/de/lausanner-verpflichtung/lausanner-verpflichtung) | N |
| LP-J13-T4-L02 | Gebetsrichtung Jerusalem und Mekka (Sure 2,142–150) | [legacy.quran.com](https://legacy.quran.com/2/142-150) | N |
| LP-J13-T4-L09 | Hoffnung für Menschen ohne christlichen Glauben (Lumen gentium 16, Lausanner Verpflichtung 3) | [vatican.va](https://www.vatican.va/archive/hist_councils/ii_vatican_council/documents/vat-ii_const_19641121_lumen-gentium_ge.html), [lausanne.org](https://lausanne.org/statement/lausanne-covenant) | N |
| LP-J15-T4-L11 | Kirchen und Evolution | [vatican.va](https://www.vatican.va/archive/catechism_ge/p1s2c1p4_ge.htm), [bible-researcher.com](https://bible-researcher.com/chicago2.html) | A |
| N-009 | Herodes lässt eigene Söhne töten | [nationalgeographic.com](https://www.nationalgeographic.com/history/article/who-was-the-real-king-herod-the-great-bible-christmas-birth-of-jesus) | N |
| N-011 | Quirinius kommt nach Josephus um 6 n. Chr. nach Syrien | [Wikipedia: Census of Quirinius](https://en.wikipedia.org/wiki/Census_of_Quirinius), [tyndale.cam.ac.uk](https://tyndale.cam.ac.uk/explore/articles/was-luke-wrong-about-the-census/) | N |
| N-054 | Pilatus: Amt und Grausamkeit | [worldhistory.org](https://www.worldhistory.org/Pontius_Pilate), [Wikipedia: Pilate stone](https://en.wikipedia.org/wiki/Pilate_stone) | N |
| W-heimkehr | Arme Leute bleiben im Land (2Kön 25,12) | [cris.tau.ac.il](https://cris.tau.ac.il/en/publications/the-rural-settlement-in-judah-in-the-sixth-century-bce-a-rejoinde/), [Wikipedia: Babylonian Yehud](https://en.wikipedia.org/wiki/Babylonian_Yehud) | N |
| W-nordreich | Die Samariter und was sie selbst über ihre Herkunft sagen | [Wikipedia: Samaritans](https://en.wikipedia.org/wiki/Samaritans) | N |
| exil | Jojachin und Tausende werden 597 v. Chr. weggeführt | [livius.org](https://www.livius.org/sources/content/mesopotamian-chronicles-content/abc-5-jerusalem-chronicle/) | N |
| jesus | Herodes, danach Statthalter in Judäa; Volkszählung unter Quirinius | [Wikipedia: Census of Quirinius](https://en.wikipedia.org/wiki/Census_of_Quirinius) | N |
| jesus | Herodes stirbt 4 v. Chr. | [Wikipedia: Herod the Great](https://en.wikipedia.org/wiki/Herod_the_Great) | N |
| richter | Wie Israel ins Land kam, ist umstritten | [library.biblicalarchaeology.org](https://library.biblicalarchaeology.org/collections/where-did-early-israelites-come/) | N |
| zwei | Sanherib zieht 701 v. Chr. gegen Jerusalem, von einer Eroberung steht nichts da | [Wikipedia: Sennacherib's Annals](https://en.wikipedia.org/wiki/Sennacherib%27s_Annals), [metmuseum.org](https://www.metmuseum.org/exhibitions/listings/2014/assyria-to-iberia/blog/posts/sennacherib-and-jerusalem) | N |
| zwischen | Alexander, Hasmonäer, Römer | [livius.org](https://www.livius.org/dynasty/hasmonaeans/), [bu.edu](https://www.bu.edu/mzank/Jerusalem/cp/hasmoneans.htm) | N |

**Eigenes Wissen ohne nachgeschlagene Quelle** sind weiterhin die meisten übrigen Angaben unter «Damals», dazu die Stellen bei Josephus zu L-2MI3-10 (Jüdische Altertümer 17,299–314). Wer eine davon belegt oder widerlegt, trägt sie hier ein.

## Hilfe-Nummern

Geprüft am 29.12.2026. Vor jeder grösseren Fassung neu prüfen, eine falsche Nummer ist hier schlimmer als keine.

| Nummer | Angabe auf der Website | Quelle |
|---|---|---|
| 147 (Schweiz) | Kinder und Jugendliche, Tag und Nacht, Telefon und Nachricht | [147.ch](https://www.147.ch/de/beratung/dein-kontakt-zu-uns/), [NPG](https://www.npg-rsp.ch/fileadmin/npg-rsp/Vernetzungsanlass_Mitgliederanlass/2026/Session_2/4._Beratung_Unterstuetzung_durch_147_pro_Juventute.pdf) |
| 143 (Schweiz) | Erwachsene, Telefon Tag und Nacht, Chat zu bestimmten Zeiten | [143.ch](https://www.143.ch/Beratung/Chat-Kontakt) |
| 142 (Schweiz) | Opferhilfe, seit Mai 2026, Tag und Nacht | [Kanton St. Gallen](https://www.sg.ch/news/sgch_allgemein/2026/04/einfuehrung-der-nationalen-opferhilfe-nummer-142.html), [SRF](https://www.srf.ch/news/schweiz/neue-anlaufstelle-bei-gewalt-100-anrufe-pro-tag-neue-opferhilfe-hotline-142-wird-oft-genutzt), [Bundesamt für Justiz](https://www.bj.admin.ch/de/opferhilfe) |
| 147 (Österreich) | Rat auf Draht | [DocCheck](https://flexikon.doccheck.com/de/Sorgentelefon) |
| 116 111 (Deutschland) | Nummer gegen Kummer, nicht rund um die Uhr | [Infokarte](https://www.nummergegenkummer.de/wp-content/uploads/2023/02/NgK_Infokarte_Kinder-und-Jugendliche.pdf) von 2023, Zeiten für 2026 nicht bestätigt |
