"""Aus JHWH wird «der HERR», in den richtigen Fall gesetzt. Der Fall steht je Vers in gottesname.json und wurde dort gelesen, nicht geraten.
Neue oder geänderte Verse: holen (werkzeug/bibeltext.py) nennt sie mit einem Vorschlag. Vorschlag am Satz prüfen und eintragen: python3 werkzeug/gottesname.py VERS FÄLLE, z. B. PSA.23.1 N"""
import json, pathlib, re, sys, zlib
DATEI = pathlib.Path(__file__).resolve().parent / 'gottesname.json'; ORT = re.compile(r'JHWHs?')
FORM = {'N': 'der HERR', 'G': 'des HERRN', 'D': 'dem HERRN', 'A': 'den HERRN', 'V': 'HERR'}
ZIEH = {'von': 'vom', 'Von': 'Vom', 'zu': 'zum', 'Zu': 'Zum', 'bei': 'beim', 'Bei': 'Beim', 'an': 'am', 'An': 'Am', 'in': 'im', 'In': 'Im'}   # von dem HERRN → vom HERRN
summe = lambda t: f'{zlib.crc32(t.encode()):08x}'
def lade(): return json.loads(DATEI.read_text(encoding='utf-8'))['verse']
def vorschlag(t):
    o = ''
    for m in ORT.finditer(t):
        w = (re.findall(r'\w+', t[:m.start()]) or [''])[-1].lower(); dicht = t[:m.start()].endswith(w + ' ')
        a = re.match(r', (?:(den)|(dem)|\w+(en)|\w+(em)) (?:Gott|Herrn|Heiligen|König)', t[m.end():])
        o += 'G' if m[0] == 'JHWHs' else 'A' if a and (a[1] or a[3]) or dicht and w in ('für', 'gegen', 'durch', 'ohne', 'über', 'auf') else 'D' if a or dicht and w in ('von', 'zu', 'mit', 'bei', 'vor', 'aus', 'nach', 'in') else 'N'
    return o
def setze(k, t, F, davor=''):
    """Vers k mit «der HERR»; davor ist der Vers vorher (für die Grossschreibung am Satzanfang). None: Vers ist neu oder geändert"""
    if 'JHWH' not in t: return t
    z = F.get(k, ' ').split(' ')
    if z[0] != summe(t): return None
    o = ''; p = 0
    for f, m in zip(z[1], ORT.finditer(t), **({'strict': True} if sys.version_info >= (3, 10) else {})):
        v = t[p:m.start()]; o += v; p = m.end(); x = FORM[f]
        if h := re.search(r'\b(der|des|dem|Der|Des|Dem) Herrn? $', o):   # der Herr JHWH → Gott der HERR
            o = o[:h.start()] + {'der': 'Gott ', 'des': 'Gottes ', 'dem': 'Gott '}[h[1].lower()]
            if h[1].lower() == 'dem': x = FORM['D']
        elif h := re.search(r'\bHerr $', o): o = o[:h.start()] + 'Gott, '; x = 'HERR'   # Anrede: Herr JHWH → Gott, HERR
        elif t[p:].startswith(' Gott') and not t[p:].startswith(' Gottes') and f != 'G':   # JHWH Gott → Gott der HERR
            x = 'Gott, HERR' if f == 'V' else 'Gott ' + FORM[f]; p += 5
        elif f == 'D' and (h := re.search(r'\b(\w+) $', o)) and h[1] in ZIEH: o = o[:h.start()] + ZIEH[h[1]] + ' '; x = 'HERRN'
        vorn = (davor + ' ' + o).rstrip() if not o.strip() else o.rstrip()
        if not vorn or re.search(r'[.!?:][»›“]*$|[«‹„]$', vorn): x = x[0].upper() + x[1:]
        o += x
    return o + t[p:]
if __name__ == '__main__':
    import bibeltext as BT
    T, _ = BT.vorlage(BT.APP); d = json.loads(DATEI.read_text(encoding='utf-8')); k, f = sys.argv[1:3]
    assert re.fullmatch('[NGDAV]+', f) and len(f) == len(ORT.findall(T[k])), T[k]
    d['verse'][k] = f'{summe(T[k])} {f}'; DATEI.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(setze(k, T[k], d['verse']))
