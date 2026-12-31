"""Welche Verse zum Mitnehmen und welche Zitate im Leseplan stehen nicht wörtlich so in Level Bible? Nur ein Hinweis zum Durchsehen, kein Fehler: Kürzen ist erlaubt, wenn der Vers allein stimmt
(docs/PRUEFUNG.md, Regeln 26, 30 und 34). Verglichen werden die Wörter ohne Satzzeichen, ab 6 Jahren; bis 5 Jahre darf der Vers einfacher sein.
Aufruf: python3 -B werkzeug/merkverse.py [BUCH …], zum Beispiel PSA. Ohne Buch kommt die Übersicht."""
import collections, json, pathlib, re, sys
import bibeltext as BT
W = pathlib.Path(__file__).resolve().parent.parent; BIBEL = BT.lade()
n = lambda t: ' '.join(re.sub(r'[^\w ]', ' ', t.lower()).split())
def verse(o, wo='', alter=99):
    """Alle Verse zum Mitnehmen mit Eintrag und Alter; Lesepfade haben kein Alter und zählen zu den Älteren"""
    if isinstance(o, dict):
        wo, alter = o.get('id', wo), o.get('alter', alter)
        if isinstance(o.get('merkvers'), dict): yield wo, alter, o['merkvers']
        for x in o.values(): yield from verse(x, wo, alter)
    elif isinstance(o, list):
        for x in o: yield from verse(x, wo, alter)
gleich = 0; anders = collections.defaultdict(list); fehlt = collections.Counter()
for datei in ('leseplan', 'kurzpfade'):
    for wo, alter, m in verse(json.loads((W / f'inhalte/{datei}.json').read_text(encoding='utf-8'))):
        if alter < 6: continue
        von, _, bis = m['stelle']['usfm'].partition('-'); b, k, v = von.split('.'); K = [f'{b}.{k}.{x}' for x in range(int(v), int((bis or von).split('.')[2]) + 1)]
        if any(q not in BIBEL for q in K): fehlt[b] += 1; continue
        text = ' '.join(BIBEL[q] for q in K)
        if n(m['text']) in n(text): gleich += 1
        else: anders[b].append((wo, m['stelle']['text'], m['text'], text))
for b in sys.argv[1:]:
    for wo, s, a, t in anders.get(b, []): print(f'{s}  ({wo})\n  hier:        {a}\n  Level Bible: {t}\n')
print(f'{gleich} wörtlich, {sum(map(len, anders.values()))} anders, {sum(fehlt.values())} in Büchern, die Level Bible noch nicht hat')
print('Anders:', ', '.join(f'{b} {len(x)}' for b, x in sorted(anders.items(), key=lambda x: -len(x[1]))))
# ---- Zitate «…» ab drei Wörtern in Frage, Antwort und Inhalt: Der Text dazu steht auf derselben Seite, da sollen dieselben Worte stehen
def bereich(u):
    o = []
    for t in u.split():
        von, _, bis = t.partition('-'); (b, k, v), (_, l, w) = von.split('.'), (bis or von).split('.'); o += [T for q, T in KAPITEL.get(b, ()) if (int(k), int(v)) <= q <= (int(l), int(w))]
    return n(' '.join(o))
KAPITEL = collections.defaultdict(list)
for q, T in BIBEL.items(): b, k, v = q.split('.'); KAPITEL[b].append(((int(k), int(v)), T))
zitate = []
for r in json.loads((W / 'inhalte/leseplan.json').read_text(encoding='utf-8'))['reihen']:
    for x in r['abschnitte'] if r['alter'] > 5 else ():
        U = [s['usfm'] for s in x['stellen'] + [x[f] for f in ('fragestelle',) if f in x]]
        if any(u[:3] not in KAPITEL for u in U): continue
        text = ' '.join(map(bereich, U)); zitate += [(U[0][:3], x['id'], f, z) for f in ('frage', 'antwort', 'inhalt') for z in re.findall('«([^»]+)»', x.get(f, '')) if len(z.split()) > 2 and any(n(t) not in text for t in z.split('…'))]
print(f'{len(zitate)} Zitate im Leseplan stehen nicht wörtlich im Text daneben' + (':' if zitate else ''))
for z in zitate:
    if not sys.argv[1:] or z[0] in sys.argv[1:]: print('  ' + ' · '.join(z[1:]))
