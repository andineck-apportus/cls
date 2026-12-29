"""Bibeltext zum Lesen auf der Seite: unsere eigene Übersetzung (CC0) aus Level Bible, nur die Verse, die der Leseplan braucht.
Holen: python3 werkzeug/bibeltext.py <Ordner von bible-app>  →  inhalte/bibeltext.json. Anzeigen: hier(), aufgerufen von werkzeug/plan.py"""
import json, pathlib, re, sys
from html import escape as h
W = pathlib.Path(__file__).resolve().parent.parent; ZIEL = W / 'inhalte/bibeltext.json'
# Diese Verse zählt die Lutherbibel mit, sie stehen aber nicht in den ältesten Handschriften und darum nicht in unserer Übersetzung
SPAETER = {'MAT.17.21', 'MAT.18.11', 'MAT.23.14', 'MRK.7.16', 'MRK.9.44', 'MRK.9.46', 'MRK.11.26', 'MRK.15.28', 'LUK.17.36', 'LUK.23.17', 'JHN.5.4'}
# Der Gottesname steht in Level Bible als JHWH, hier wie überall auf der Website als «der HERR», in den richtigen Fall gesetzt
NAME = [(r'der Herr JHWH', 'Gott der HERR'), (r'JHWH Gott\b', 'Gott der HERR'), (r'JHWHs', 'des HERRN'), (r'\bvon JHWH', 'vom HERRN'), (r'\bzu JHWH', 'zum HERRN'), (r'\b(an|für) JHWH', r'\1 den HERRN'), (r'JHWH(?=, den\b)|(?<=die Männer )JHWH', 'den HERRN'),
        (r'(?<=wird )JHWH(?= gehören)|(?<=gehört )JHWH', 'dem HERRN'), (r'(?<=Ach, )JHWH|(?<=du, )JHWH|(?<=herauf, )JHWH|(?<=Und nun, )JHWH', 'HERR'), (r'(^|[.!?:] |«)JHWH', r'\1Der HERR'), (r'JHWH', 'der HERR')]
# Reden, denen in der Vorlage ein Anführungszeichen fehlt: erster und letzter Vers. ergaenze() setzt nur, was wirklich noch fehlt;
# ist die Vorlage korrigiert, bleibt der Text, wie er ist. Dann darf die Zeile hier weg, muss aber nicht.
REDEN = [('RUT.2.8', 'RUT.2.9'), ('MAT.25.26', 'MAT.25.30'), ('JHN.14.1', 'JHN.14.4'), ('JHN.16.16', 'JHN.16.16')]
PAAR = {'»': '«', '›': '‹'}; DOPPELT = re.compile(r'«\s*«|»\s*»|‹\s*‹|›\s*›')
def ort(k): return tuple(map(int, k.split('.')[1:]))
def ergaenze(T):
    '''Gibt T mit ergänzten Zeichen zurück. Geht das ganze Buch durch und weiss so bei jedem Vers, ob schon eine Rede offen ist'''
    T = dict(T)
    for b in {a[:3] for a, _ in REDEN}:
        offen = []
        for k in sorted((k for k in T if k[:3] == b), key=ort):
            t = T[k].strip()
            if any(k == a for a, _ in REDEN) and not offen and '«' not in t: t = '«' + t
            for z in t:
                if z in '«‹': offen.append((z, ort(k)))
                elif z in PAAR and offen and offen[-1][0] == PAAR[z]: offen.pop()
            for a, e in REDEN:   # schliessen nur, was in dieser Rede aufging, nicht eine längere Rede darum herum
                if k == e and offen and offen[-1][0] == '«' and ort(a) <= offen[-1][1]: t += '»'; offen.pop()
            T[k] = t
    return T
def lesbar(k, t):
    t = t.strip()
    if k == 'MRK.16.8': t = re.sub(r'\s*⟦.*?⟧', '', t)   # ein späterer, kurzer Schluss
    for a, b in NAME: t = re.sub(a, b, t)
    return re.sub('[⟦⟧]', '', t).strip()
def lade(): return json.loads(ZIEL.read_text(encoding='utf-8'))['verse'] if ZIEL.exists() else {}
def nummer(k, c, v): return (2, 1) if (k, c, v) == ('JON', 1, 17) else (c, v + 1) if (k, c) == ('JON', 2) else (c, v)   # gezählt wird wie in der Lutherbibel
def rede(L):
    '''Ein Ausschnitt beginnt oder endet oft mitten in einer Rede: fehlende Anführungszeichen am Rand ergänzen, nie eines doppelt.
    Geht es nicht auf, bleibt der Text unverändert und der zweite Wert ist True (meldet pruefen.py)'''
    vorn = ''; offen = []
    for z in ''.join(L):
        if z in '«‹':
            if z == '‹' and not offen: vorn = '«' + vorn; offen = ['«']   # ein Zitat in einer Rede, die vorher begonnen hat
            elif offen and offen[-1] == z: return L, True
            offen.append(z)
        elif z in PAAR:
            if offen and offen[-1] == PAAR[z]: offen.pop()
            elif not offen: vorn = PAAR[z] + vorn
            else: return L, True
    M = list(L); M[0] = vorn + M[0]; M[-1] += ''.join({'«': '»', '‹': '›'}[z] for z in reversed(offen))
    return (L, True) if DOPPELT.search(' '.join(M)) else (M, False)
def ganz(T, V): return all('%s.%d.%d' % x in T or '%s.%d.%d' % x in SPAETER for x in V)
def da(x, T, verse): return [s for s in x['stellen'] if ganz(T, verse(s))]
def hier(x, T, verse, voll, haupt=None):
    """Je Stelle, die ganz übersetzt ist, ein Aufklapper mit Länge; dazu die Stellen, die es nur ausserhalb gibt"""
    D = da(x, T, verse); o = ''
    for i, s in enumerate(D):
        t = ''; kap = None; fehlt = []; V = sorted(verse(s), key=lambda q: q[1:]); da_ = ['%s.%d.%d' % q for q in V if '%s.%d.%d' % q in T]
        text = dict(zip(da_, rede([T[q] for q in da_])[0])); minuten = max(1, round(sum(len(z.split()) for z in text.values()) / 130))   # vorgelesen
        for k, c, v in V:
            c2, n = nummer(k, c, v); key = f'{k}.{c}.{v}'
            if key not in T: fehlt.append(n); continue
            if c2 != kap: t += ('</p>' if kap else '') + '<p>'
            t += f'<sup>{f"{c2},{n}" if c2 != kap else n}</sup>{h(text[key])} '; kap = c2
        if {('JHN', 8, 11), ('MRK', 16, 20)} & set(verse(s)): fehlt = []; t += '</p><p class="fein">Diese Verse stehen nicht in den ältesten Handschriften.'
        laenge = f'{len(da_)} Vers{"e" if len(da_) > 1 else ""}, etwa {minuten} Minute{"n" if minuten > 1 else ""}'
        o += f'<details class="hier"><summary><span class="kn {"voll" if s is haupt else "tanne"}">{"Hier lesen" if len(x["stellen"]) == 1 else h(voll(s))}</span> <small>{laenge}</small></summary><div class="bibeltext"><h3>{h(voll(s))}</h3>{t}</p>' + (f'<p class="fein">Vers {fehlt[0]} steht nicht in den ältesten Handschriften.</p>' if fehlt else '') + \
             f'<p class="fein">Unsere eigene Übersetzung, nah am Urtext und noch nicht von einer Fachperson geprüft.{" Wo «der HERR» steht, nennt der Urtext Gottes Namen." if "HERR" in t else ""}</p></div></details>'
    return o, [s for s in x['stellen'] if s not in D]
def holen(app):
    import website as B, subprocess
    T = {}
    for f in sorted((pathlib.Path(app) / 'data/translations').glob('TRANS-*-DE-WORKING.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        for k, v in d.get('text_by_reference', {}).items(): assert k not in T, k; T[k] = v
    T = ergaenze(T); o = {}
    for r in B.lade('leseplan')['reihen']:
        for a in r['abschnitte']:
            for s in a['stellen']:
                if ganz(T, B.verse(s)): o.update({'%s.%d.%d' % x: lesbar('%s.%d.%d' % x, T['%s.%d.%d' % x]) for x in B.verse(s) if '%s.%d.%d' % x in T})
    n = {k: i for i, k in enumerate(B.CODE)}; key = lambda q: (n[q[:3]], *map(int, q.split('.')[1:])); stand = subprocess.run(['git', '-C', app, 'log', '-1', '--format=%h vom %ad', '--date=format:%d.%m.%Y', '--', 'data/translations'], capture_output=True, text=True).stdout.strip()
    d = {'titel': 'Bibeltext zum Lesen auf der Seite', 'zweck': 'Unsere eigene Übersetzung aus dem Urtext, soweit der Leseplan sie braucht. Nicht hier ändern: Sie kommt aus Level Bible und wird mit `python3 werkzeug/bibeltext.py <Ordner von bible-app>` neu geholt.', 'stand': f'Level Bible, {stand}. Arbeitsübersetzung, CC0, noch nicht von einer Fachperson geprüft.', 'verse': {k: o[k] for k in sorted(o, key=key)}}
    assert not [k for k, v in o.items() if re.search(r'[⟦⟧\[\]]|JHWH', v) or DOPPELT.search(v)]
    ZIEL.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(len(o), 'Verse')
if __name__ == '__main__': sys.dont_write_bytecode = True; holen(sys.argv[1])
