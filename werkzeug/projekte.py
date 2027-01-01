"""Was wir sonst noch machen: Level Bible und Zakkai, als Abschnitt auf der Startseite und als eigene Seite (projekte/).
Was hier steht, ist in den beiden Projekten belegt: Level Bible in LIZENZEN.md und docs/SCHNITTSTELLE.md, Zakkai in README.md und docs/VISION.md. Ändert sich dort etwas, hier nachführen"""
from html import escape as h
import levelbible as LB, plan as PL
LEVEL, ZAKKAI, CC0 = 'https://levelbible.pages.dev/', 'https://zakkai.andineck.workers.dev/', 'https://creativecommons.org/publicdomain/zero/1.0/deed.de'
DOKU = 'https://github.com/andineck-apportus/bible-app/blob/main/'
VERS = ('LUK', 19, 5)   # «Zachäus, komm schnell herunter!» Derselbe Vers zeigt beide Sprachen und führt zu Zakkai
def vers(sprache):
    b, c, v = VERS; t = next(x for x in LB.hole(f'{sprache}/{b}.{c}.json')['verses'] if x['v'] == v)['text']
    return t[t.index('«'):]   # nur, was Jesus sagt
def knopf(adr, t, k=''): return f'<a class="kn {k}" href="{adr}">{t}</a>'
def karten(r):
    """Zwei Karten nebeneinander: ausprobieren oder zuerst mehr wissen"""
    return f'''<ul class="projekte"><li class="t4">{PL.bild(('buch', 'sprachen'), r)}<h3>Level Bible</h3><p>Die Bibel, neu aus dem Urtext übersetzt, auf Hochdeutsch und auf Züritüütsch. Sie gehört allen: Du darfst sie lesen, drucken, vertonen und in deine eigene App einbauen.</p><p class="knopfzeile">{knopf(LEVEL, 'Jetzt lesen')}<a href="{r}projekte/#level-bible">Was heisst frei?</a></p></li>
<li class="t2">{PL.bild(('feige', 'wuerfel'), r)}<h3>Zakkai</h3><p>Die Bibel spielen: kurze Spiele mit Bild und Ton, für Kinder, Jugendliche und Erwachsene. Die ersten Geschichten sind da, und es kommen neue dazu.</p><p class="knopfzeile">{knopf(ZAKKAI, 'Jetzt spielen')}<a href="{r}projekte/#zakkai">Wer ist Zakkai?</a></p></li></ul>'''
def start(band): return band(f'<h2>Was wir sonst noch machen</h2><p class="vor">Zwei Projekte mit derselben freien Bibel: eines zum Lesen, eines zum Spielen.</p>{karten("")}')
def bauen(o, post):
    band = o['band']; frei = (('rolle', 'Drucken', 'Ein Heft fürs Lager, ein Blatt für die Gruppe, ein Plakat.'), ('ohr', 'Hörbar machen', 'Vorlesen, aufnehmen, ein Lied oder ein Theater daraus machen.'),
        ('schreiben', 'Verändern', 'Kürzen, umschreiben, in deinen Dialekt übertragen.'), ('hammer', 'Einbauen', 'In deine Website, dein Spiel oder deine App.'))
    o['seite']('projekte/', 'Level Bible und Zakkai · CLS',
        band(f'''<div class="paar" id="level-bible"><div class="text"><h2>Level Bible: die Bibel, die allen gehört</h2><p>Alle 66 Bücher, die den Kirchen gemeinsam sind, neu aus dem Hebräischen, Aramäischen und Griechischen übersetzt, auf Hochdeutsch und auf Züritüütsch. Du liest im Browser, am Handy oder am Computer. Wer mehr wissen will, findet zu vielen Stellen den Urtext und was man über die Zeit von damals weiss.</p>
<p>Die Übersetzung entsteht mit künstlicher Intelligenz (KI). Sie ist ein Entwurf, den wir laufend verbessern. Darum steht bei jedem Text, von wann die Fassung ist.</p><p class="knopfzeile">{knopf(LEVEL, 'Level Bible öffnen', 'voll')}</p></div>
<div class="proben"><figure><blockquote>{h(vers('de'))}</blockquote><figcaption>Hochdeutsch</figcaption></figure><figure><blockquote lang="gsw">{h(vers('gsw'))}</blockquote><figcaption>Züritüütsch</figcaption></figure><p>Jesus ruft einen Mann vom Baum (Lk 19,5).</p></div></div>''') +
        band(f'''<h2>Frei heisst: Mach etwas daraus</h2><p class="vor">Die Übersetzung steht unter <a href="{CC0}">CC0</a>. Das heisst: Du darfst sie ohne Bedingung verwenden, auch für Geld, und musst niemanden fragen.</p>
<ul class="frei">{''.join(f'<li>{PL.bild((z,), "../")}<h3>{t}</h3><p>{x}</p></li>' for z, t, x in frei)}</ul>
<div class="faecher">{PL.fach('Gilt das für alles in Level Bible?', f'<p>Es gilt für die Übersetzung und für alles andere, was wir für Level Bible selbst gemacht haben. Der hebräische und griechische Text, Wörterbücher und andere Daten kommen aus fremden Quellen und haben eigene Lizenzen. Manche davon darf man nicht für Geld verwenden. Die Übersichtsbilder und Filme gehören BibleProject und sind nicht frei. Die Übersicht steht unter <a href="{DOKU}LIZENZEN.md">Lizenzen</a>.</p><p>Wir freuen uns, wenn du Level Bible als Quelle nennst. Du musst aber nicht.</p>')}
{PL.fach('Für alle, die programmieren', f'<p>Jedes Kapitel gibt es als Datei im Format JSON, auf Hochdeutsch und auf Züritüütsch. Dazu kommt ein kleines Skript, das Bibelstellen auf deiner Website in einem Fenster öffnet. Auf dieser Seite läuft es schon: Tippe auf Lk 19,1–10.</p><p>Zum Ausprobieren: <a href="{LEVEL}api/v1/">Bibelstellen einbinden</a>. Die ganze <a href="{DOKU}docs/SCHNITTSTELLE.md">Anleitung</a> steht bei GitHub.</p>')}</div>''', 'minze') +
        band(f'''<div class="paar" id="zakkai"><div class="text"><h2>Zakkai: die Bibel spielen</h2><p>Zachäus war klein und wollte Jesus unbedingt sehen. Also kletterte er auf einen Baum (Lk 19,1–10). Auf Hebräisch heisst er Zakkai, und so neugierig ist auch Zakkai im Spiel.</p>
<p>Du hörst und siehst eine Geschichte und spielst mittendrin, mit wenig Text. Das geht für Kinder, Jugendliche und Erwachsene, allein oder zusammen, auf Hochdeutsch oder Züritüütsch.</p>
<p>Zakkai ist noch jung. Ein paar Geschichten kannst du schon spielen, zum Beispiel Jona, Rut und natürlich Zachäus. Anderes fehlt noch oder wird noch anders. Der Bibeltext kommt aus Level Bible. So kann es aussehen, wenn man aus der freien Bibel etwas Eigenes macht.</p><p class="knopfzeile">{knopf(ZAKKAI, 'Zakkai ausprobieren', 'voll')}</p></div>
<div class="probe">{PL.bild(('feige',), "../")}<p class="gross">Zachäus will Jesus sehen und klettert auf einen Baum. Ist es eine Palme, ein Ölbaum oder ein Maulbeerfeigenbaum?</p><details class="rate"><summary><span class="kn">Antwort zeigen</span></summary><p>Ein Maulbeerfeigenbaum. Darum ist Zakkai im Spiel eine Feige. <small>Lk 19,4</small></p></details></div></div>''') +
        band(f'''<div class="text"><h2>Hast du etwas ausprobiert?</h2><p>Erzähl uns, was dir gefallen hat und wo du hängen geblieben bist. Oder zeig uns, was du mit der freien Bibel gemacht hast.</p><p class="knopfzeile"><a class="kn tanne" href="mailto:{post}">{post}</a></p><p>Geschichten, Fragen und Rätsel für jedes Alter findest du weiterhin hier: im <a href="../leseplan/">Leseplan</a> und in den <a href="../lesepfade/">Lesepfaden</a>.</p></div>''', 'zart'),
        '', 'Level Bible: alle 66 Bücher neu übersetzt und frei verwendbar. Zakkai: die Bibel spielen',
        o['titel']('<a class="ort" href="../ueber/">Über uns</a>', 'Was wir sonst noch machen', 'Level Bible zum Lesen und Weiterverwenden, Zakkai zum Spielen. Beides ist kostenlos.'))
