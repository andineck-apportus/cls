"""Welche Verse zum Mitnehmen und welche Zitate stehen nicht so in Level Bible? (docs/PRUEFUNG.md, Regeln 26, 30, 34 und 69)
Verse zum Mitnehmen: Kürzen ist erlaubt, wenn der Vers allein stimmt. Wo es das Kürzen verlangt, dürfen dieselben Wörter anders stehen («dass dem HERRN die Erde gehört»: «Dem HERRN gehört die Erde»).
Ein Wort, das im Bibelvers nicht vorkommt, meldet pruefen.py als Fehler, ab 6 Jahren; bis 5 Jahre darf der Vers einfacher sein. Statt «Jah» steht «der HERR».
Zitate «…» ab drei Wörtern: Der Text dazu steht auf derselben Seite, da sollen dieselben Worte stehen. Das ist ein Hinweis zum Durchsehen, kein Fehler.
Aufruf: python3 -B werkzeug/merkverse.py [BUCH …], zum Beispiel PSA: zeigt die gekürzten Verse und die Zitate eines Buchs. Ohne Buch kommt die Übersicht."""
import collections, json, pathlib, re, sys
import bibeltext as BT, gegenlesen as GL
W = pathlib.Path(__file__).resolve().parent.parent
n = lambda t: ' '.join(re.sub(r'[^\w ]', ' ', t.lower()).split()); zaehl = lambda t: collections.Counter(n(t).split())
lies = lambda datei: json.loads((W / f'inhalte/{datei}.json').read_text(encoding='utf-8'))
def eintraege(o, wo='', alter=99):
    """Jeder Eintrag mit Kennung und Alter; Lesepfade und Fragen haben kein Alter und zählen zu den Älteren"""
    if isinstance(o, dict):
        wo, alter = o.get('id', wo), o.get('alter', alter); yield wo, alter, o
        for x in o.values(): yield from eintraege(x, wo, alter)
    elif isinstance(o, list):
        for x in o: yield from eintraege(x, wo, alter)
def verse():
    """Alle Verse zum Mitnehmen ab 6 Jahren: Kennung, Stelle, unser Wortlaut, Bibelvers"""
    for datei in ('leseplan', 'kurzpfade'):
        for wo, alter, o in eintraege(lies(datei)):
            if alter > 5 and isinstance(o.get('merkvers'), dict): m = o['merkvers']; yield wo, m['stelle'], m['text'], GL.text(m['stelle']['usfm'])
def fremd():
    """Verse mit Wörtern, die im Bibelvers nicht stehen"""
    for wo, s, a, t in verse():
        w = zaehl(a) - zaehl(t + (' der den HERR HERRN' if re.search(r'\bJah\b', t) else ''))
        if w: yield wo, s['text'], ', '.join(w)
def zitate():
    """Zitate, die nicht wörtlich in den Stellen ihres Eintrags stehen; «…» darf für eine Lücke stehen"""
    for datei in ('leseplan', 'kurzpfade', 'fragen'):
        for wo, alter, o in eintraege(lies(datei)):
            U = [s['usfm'] for s in GL.stellen(o)]; text = n(' '.join(map(GL.text, U)))
            for f in ('frage', 'antwort', 'inhalt', 'satz') if alter > 5 and U else ():
                for z in re.findall('«([^»]+)»', o.get(f, '')):
                    if len(z.split()) > 2 and any(n(t) not in text for t in z.split('…')): yield U[0][:3], wo, f, z
if __name__ == '__main__':
    V = list(verse()); G = [x for x in V if n(x[2]) not in n(x[3])]; B = sys.argv[1:]
    for wo, s, a, t in G:
        if s['usfm'][:3] in B: print(f'{s["text"]}  ({wo})\n  hier:        {a}\n  Level Bible: {t}\n')
    print(f'{len(V)} Verse zum Mitnehmen ab 6 Jahren: {len(V) - len(G)} am Stück, {len(G)} gekürzt, {len(list(fremd()))} mit fremden Wörtern')
    Z = [z for z in zitate() if not B or z[0] in B]; print(f'{len(Z)} Zitate stehen nicht wörtlich im Text daneben' + (':' if Z else ''))
    for z in Z: print('  ' + ' · '.join(z))
