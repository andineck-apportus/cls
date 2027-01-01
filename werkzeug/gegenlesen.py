"""Was ist gegenzulesen, wenn Level Bible neue Bücher hat? Alle Texte, die sich auf diese Bücher beziehen, mit dem Bibeltext darunter (Regel 69 in docs/PRUEFUNG.md).
Aufruf: python3 -B werkzeug/gegenlesen.py ISA DAN > liste.md"""
import json, pathlib, sys
import bibeltext as BT, levelbible as LB
NEU = set(sys.argv[1:]); W = pathlib.Path(__file__).resolve().parent.parent
VERSE = {}
for q, t in BT.lade().items(): b, k, v = q.split('.'); VERSE.setdefault(b, []).append(((int(k), int(v)), t))
def text(u):
    o = []
    for t in u.split():
        von, _, bis = t.partition('-'); (b, k, v), (_, l, w) = von.split('.'), (bis or von).split('.')
        o += [T for q, T in VERSE.get(b, ()) if (int(k), int(v)) <= q <= (int(l), int(w))]
    return ' '.join(o)
def stellen(o):
    """Die Stellen, die direkt zu diesem Eintrag gehören, nicht die seiner Untereinträge"""
    for v in o.values():
        for s in v if isinstance(v, list) else [v]:
            if isinstance(s, dict) and 'usfm' in s and set(s) <= {'text', 'usfm'}: yield s
KEIN_TEXT = {'id', 'usfm', 'zeichen', 'slug', 'herkunft', 'art', 'adr', 'link', 'url', 'datum'}
def felder(o, vor=''):
    """Alle Texte eines Eintrags, auch aus Untereinträgen ohne eigene Stelle (sie beziehen sich auf seine)"""
    for k, v in o.items() if isinstance(o, dict) else enumerate(o):
        name = f'{vor}[{k}]' if isinstance(o, list) else vor + ('.' if vor else '') + k
        if isinstance(v, str):
            if k not in KEIN_TEXT and not str(k).startswith('_') and v.strip(): yield name, v
        elif isinstance(v, (dict, list)) and not (isinstance(v, dict) and (set(v) <= {'text', 'usfm'} or any(stellen(v)))): yield from felder(v, name)
def lauf(o, name, wo):
    if isinstance(o, list):
        for i, v in enumerate(o): yield from lauf(v, name, f'{wo}[{i}]')
    elif isinstance(o, dict):
        w = o.get('id') or wo; S = {s['usfm']: s for s in stellen(o) if any(t[:3] in NEU for t in s['usfm'].split())}
        if S: yield f'## {w} · {name}\n' + ''.join(f'- {k}: {v}\n' for k, v in felder(o)) + ''.join(f'- TEXT {s["text"]}: {text(s["usfm"])}\n' for s in S.values())
        for k, v in o.items():
            if isinstance(v, (dict, list)): yield from lauf(v, name, f'{w}.{k}')
if __name__ == '__main__':
    if not NEU or NEU - set(LB.buecher()): sys.exit(f'Bücher angeben, die es in Level Bible gibt. Nicht dabei: {" ".join(sorted(NEU - set(LB.buecher()))) or "keine Angabe"}')
    for name in ('leseplan', 'kurzpfade', 'lesepfade', 'fragen', 'entdecken', 'buecher', 'feste', 'zeit', 'karten', 'at-im-nt', 'personen-at', 'aemter'):
        for a in lauf(json.loads((W / f'inhalte/{name}.json').read_text(encoding='utf-8')), name, name): print(a)
