"""Prüft die gebaute Website (dist/): Jeder Verweis führt irgendwohin, jede Bibelstelle ist ein Link zu Level Bible, und zu jedem Link gibt es den Text.
Aufruf nach website.py: python3 -B werkzeug/links.py"""
import collections, json, pathlib, re, sys
from html.parser import HTMLParser
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import bibeltext as BT, stellen as ST
D = ST.W / 'dist'; LEER = set('area base br circle col hr img input link meta path source use wbr'.split())
# Hier ist eine Stelle mit Absicht kein eigener Link (docs/BIBELSTELLEN.md): Karte oder Knopf als Ganzes, Rätselfrage, Titel, der Bibeltext selbst
AUSSER = ST.RAUS; NUMMER = re.compile(r'(?<![\w,.–])\d+,\d+(?:–\d+)?(?![\w%])|\b(?:Verse?n?|Kapiteln?) \d+')
class Seite(HTMLParser):
    def __init__(s): super().__init__(); s.auf = []; s.ids = set(); s.ziele = []; s.stellen = []; s.frei = []; s.falsch = []; s.noindex = False
    def handle_startendtag(s, t, a): s.merke(t, dict(a))
    def merke(s, t, a):
        if a.get('id'): s.ids.add(a['id'])
        s.ziele += [a[k] for k in ('href', 'src') if a.get(k)]
        if t == 'a' and a.get('data-b'): s.stellen.append(a['data-b']); s.falsch += [a['href']] if a['href'] != ST.levelbible(a['data-b']) else []
        if t == 'meta' and a.get('name') == 'robots': s.noindex = 'noindex' in a['content']
    def handle_starttag(s, t, a):
        a = dict(a); s.merke(t, a)
        if t not in LEER: s.auf.append((t, t in AUSSER or 'bibeltext' in (a.get('class') or '')))
    def handle_endtag(s, t):
        while t not in LEER and s.auf and s.auf.pop()[0] != t: pass
    def handle_data(s, d):
        if any(x for _, x in s.auf): return
        s.frei += [d[max(0, a - 40):b + 20] for a, b, *_ in ST.finde(d)] + [d[max(0, m.start() - 40):m.end() + 20] for m in NUMMER.finditer(d) if not ST.FREMDE.search(d[:m.start()])]
def lies(p): x = Seite(); x.feed(p.read_text(encoding='utf-8')); return str(p.relative_to(D)), x.ids, x.ziele, x.stellen, x.frei, x.falsch, x.noindex
def text_da(b):
    """Fehlende Verse zu «GEN.4.3-GEN.5.2 GEN.6.1» in Level Bible; fehlt ein Vers in den ältesten Handschriften, steht dort stattdessen ein Hinweis"""
    for t in b.split():
        a, _, z = t.partition('-'); (k, c, v), (_, d, w) = a.split('.'), (z or a).split('.')
        for e in range(int(c), int(d) + 1):
            von, bis = int(v) if e == int(c) else 1, int(w) if e == int(d) else ST.BUCH[k]['verse'][e - 1]
            yield from (f'{k}.{e}.{n}' for n in range(von, bis + 1) if f'{k}.{e}.{n}' not in BT.lade() and not BT.hinweise(k, e, n))
def main():
    P = sorted(D.rglob('*.html')); fehler = []
    with Pool(4) as q: S = {x[0]: x[1:] for x in q.map(lies, P, 40)}
    n = 0; B = set()
    for p, (ids, ziele, stellen, frei, falsch, noindex) in S.items():
        B.update(stellen); fehler += [f'{p}: Bibelstelle ohne Link: {x}' for x in frei] + [f'{p}: Bibelstelle führt nicht an die richtige Stelle in Level Bible: {x}' for x in falsch]
        if not noindex: fehler.append(f'{p}: ohne noindex')
        for a in ziele:
            if re.match(r'(https?|mailto|data|tel):', a): continue
            n += 1; u, _, f = a.partition('#'); u = u.split('?')[0]; z = ((D / u.lstrip('/')) if u[:1] == '/' else (D / p).parent / u).resolve() if u else D / p
            if z.is_dir(): z /= 'index.html'
            r = str(z.relative_to(D.resolve())) if D.resolve() in z.parents else ''
            if not z.exists(): fehler.append(f'{p}: führt ins Leere: {a}')
            elif f and r in S and f not in S[r][0]: fehler.append(f'{p}: Anker fehlt: {a}')
    F = json.loads((D / 'fragen.json').read_text(encoding='utf-8')); B.update(b[1] for q in F for b in q.get('b', []))
    fehler += [f'fragen.json {q["u"]}: führt nicht an die richtige Stelle in Level Bible: {b[3]}' for q in F for b in q.get('b', []) if b[3] != ST.levelbible(b[1])]
    fehler += [f'{p.relative_to(D)}: Verweis auf bibleserver.com, der Bibeltext ist immer der von Level Bible' for p in sorted(D.rglob('*')) if p.is_file() and b'bibleserver.com' in p.read_bytes().lower()]
    fehler += [f'fragen.json {q["u"]}: ohne Stelle' for q in F if not q.get('b')] + [f'{b}: kein Text für {x}' for b in sorted(B) for x in text_da(b)]
    fehler += [f'app.webmanifest: Logo fehlt: {i["src"]}' for i in json.loads((D / 'app.webmanifest').read_text(encoding='utf-8'))['icons'] if not (D / i['src']).exists()]
    print('\n'.join(fehler[:60])); print(f'{len(P)} Seiten, {n} Verweise, {len(B)} verschiedene Bibelstellen, {sum(len(x[2]) for x in S.values())} Links darauf, {len(fehler)} Fehler'); sys.exit(bool(fehler))
if __name__ == '__main__': main()
