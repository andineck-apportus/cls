"""Seite mitlesen/: Hier landet, wer einen persönlichen Link bekommen hat. Rollen und Fragen stehen in inhalte/mitlesen.json."""
import hashlib, re
from html import escape as h
def glatt(code): return re.sub(r'[^A-Z0-9]', '', code.upper())
def fingerabdruck(code): return hashlib.sha256(('clslife:' + glatt(code)).encode()).hexdigest()   # gleich wie in server/index.js
def rolle(x):
    lesen = ''.join(f'<li><a href="../{l["adr"]}">{h(l["titel"])}</a><br>{h(l["satz"])}</li>' for l in x['lesen'])
    return f'''<section data-rolle="{x['id']}" hidden><p class="vor">{h(x['einladung'])}</p><h2>Zum Anfangen</h2><ul>{lesen}</ul><h2>Das interessiert uns besonders</h2><ul>{''.join(f'<li>{h(f)}</li>' for f in x['fragen'])}</ul>{f"<p>{h(x['hinweis'])}</p>" if 'hinweis' in x else ''}</section>'''
def bauen(D, W):
    seite, band, titel = (W[k] for k in ('seite', 'band', 'titel'))
    seite('mitlesen/', 'Mitlesen · CLS', band(f'''<div class="text" id="mitlesen"><noscript><p>Für Rückmeldungen braucht diese Seite JavaScript.</p></noscript>
<form id="ml-anmelden" class="suche"><h2>Dein Code</h2><p>Am einfachsten öffnest du den Link, den du von uns bekommen hast. Oder du gibst hier den Code ein.</p><input type="text" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="ABCD-2345" aria-label="Code"><p class="stand" aria-live="polite"></p><button class="kn voll">Los geht’s</button></form>
<div id="ml-offen" hidden>{''.join(map(rolle, D['rollen']))}
<h2>So geht es</h2><ul><li>Auf jeder Seite steht unten rechts der Knopf «Rückmeldung».</li><li>Tippe darauf und schreib, was dir auffällt. Ein Satz genügt.</li><li>Geht es um einen bestimmten Satz, wähle «Eine Stelle antippen» und tippe ihn an.</li></ul><p>Du musst nicht alles lesen. Sag uns auch, was gut ist und so bleiben soll.</p>
<h2 id="deine">Deine Rückmeldungen</h2><p class="stand" id="ml-listenstand" aria-live="polite"></p><ul id="ml-liste"></ul>
<h2>Gut zu wissen</h2><ul><li>Wir speichern, was du schreibst, zu welcher Seite und wann. Deinen Namen speichern wir nicht dazu.</li><li>Du kannst jede Rückmeldung wieder löschen.</li><li>Dein Code ist <b id="ml-deincode"></b>. Damit kannst du auf einem anderen Gerät weiterlesen. Gib ihn bitte nicht weiter.</li></ul>
<p class="knopfzeile"><button class="kn tanne" type="button" id="ml-ende">Mitlesen auf diesem Gerät beenden</button></p></div></div>'''),
          kopf=titel('', '<span id="ml-gruss">Mitlesen</span>'), beschreibung='Rückmeldungen für eingeladene Mitlesende')
