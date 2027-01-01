"""Prüft die Inhalte in inhalte/*.json gegen docs/MASSSTAB.md, soweit das maschinell geht. Aufruf: python3 werkzeug/pruefen.py"""
import json, pathlib, re, sys
sys.dont_write_bytecode = True
W = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(W / 'werkzeug'))
import ansicht, bibeltext as BT, merkverse as MV, website as WEB
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); NT = set(list(BUCH)[39:]); fehler = []; ids = set(); zahl = 0
def f(wo, was): fehler.append(f'{wo}: {was}')
KONTEXT = {'inhalt': (8, 42), 'damals': (10, 52), 'heute': (10, 48), 'anregung': (8, 48)}   # Texte je Abschnitt im Leseplan, mit erlaubter Zahl der Wörter
ZUSATZ = {'hinweis': (8, 60)}   # nur, wo ein Text Vorbereitung braucht: docs/PRUEFUNG.md, «Der Hinweis»
FORM = ('zeichen', 'frage', 'antwort', 'fragestelle', 'merkvers', 'mehr')   # was neugierig macht und weiterführt: docs/PRUEFUNG.md, Regeln 22 bis 27
SCHWER = re.compile(r'[Tt]odeswunsch|[Vv]ergewalt')   # nichts davon als Einstieg für Menschen, die neu anfangen
RAETSEL = ('frage', 'antwort', 'fragestelle')   # in den vier Sammlungen, wo sich etwas zum Raten anbietet
REGEL = re.compile(r'zeigt uns|[Ww]ir sollen|[Gg]ott will, dass|[Gg]ott möchte, dass|[Mm]ama und Papa|!')
FELDER = {'fragen': {'id', 'impuls', 'frage', 'antwort', 'stellen'}, 'entdecken': {'id', 'titel', 'stellen', 'teile', 'ab'}, 'kinderfragen': {'id', 'frage', 'antwort', 'lesen'}, 'leseplan': {'id', 'lesepfad', 'alter', 'titel', 'abschnitte', 'stellen', 'herkunft', *KONTEXT, 'hinweis', *FORM, 'raten', 'kern', 'satz', 'parallel'}, 'at-im-nt': {'id', 'gruppe', 'titel', 'art', 'erklaerung', 'hinweis', 'nt', 'at', *RAETSEL},
          'feste': {'id', 'name', 'wann', 'was', 'wozu', 'im_neuen_testament', 'hinweis', 'heute', 'zeichen', *RAETSEL}, 'aemter': {'id', 'name', 'amt', 'volk', 'zeit', 'text', 'stellen', 'hinweis', 'wer_bin_ich'}, **dict.fromkeys(('personen-at', 'personen-nt'), {'id', 'name', 'amt', 'zeit', 'text', 'stellen', 'hinweis', 'wer_bin_ich'}),
          'zeit': {'id', 'titel', 'wann', 'zeichen', 'text', 'stellen', 'welt', 'offen', 'einstieg'}, 'buecher': {'id', 'buch', 'art', 'kern', 'fuer_wen', 'anfangen', 'warum', 'hinweis', 'raetsel', 'raetselstellen', 'stufe', 'zeichen'},
          'karten': {'id', 'titel', 'zeit', 'herkunft', 'worum', 'unsicher', 'hinweis', 'stationen', 'orte', 'weg', 'ort', 'breite', 'laenge', 'lage', 'openbible_id', 'stelle', 'wer', 'text', 'luftlinie_km', 'zeichen', *RAETSEL},
          'kurzpfade': {'id', 'titel', 'kurz', 'ab', 'zeichen', 'einleitung', 'stationen', 'streit', 'anregung', 'merkvers', 'hinweis'},
          'lesepfade': {'id', 'titel', 'untertitel', 'einleitung', 'stationen', 'zeichen', 'stellen', 'zitat', 'teile', 'vergleich', 'fuer_kleine_kinder', 'schluss', 'lesarten', 'hinweis', 'angabe', 'link'}}
for n in ('entdecken', 'leseplan', 'at-im-nt', 'aemter', 'personen-at', 'personen-nt', 'karten', 'kurzpfade', 'lesepfade'): FELDER[n] = FELDER[n] | {'hilfe'}
TEIL = {'einstieg', 'entdecken', 'beobachten', 'damals', 'weiterdenken', 'hinweis'}
SCHREIB = {'ß': 'ss schreiben', r'\bElias?\b': 'Elija', r'\bElisas?\b': 'Elischa', r'\bHiskias?\b': 'Hiskija', r'\bJosias?\b': 'Joschija', r'\bBethlehem': 'Betlehem', r'\bNazareth': 'Nazaret', r'\bKapernaum': 'Kafarnaum', r'\bBeth-?[Ee]l\b': 'Bet-El', r'\bNoemi\b': 'Noomi', r'(?<![A-Z])\d-\d': 'Bis-Strich «–»', r'  ': 'doppelter Leerschlag'}
APPELL = re.compile(r'\b(ich|du|dich|dir|dein\w*|wir|uns|unser\w*|euch|euer|sollst|sollen|musst|müssen|darfst|immer|jeder|alle Menschen)\b', re.I)
def stelle(s, wo):
    global zahl; zahl += 1
    if set(s) != {'text', 'usfm'}: return f(wo, f'Stelle mit falschen Feldern {s}')
    a, _, b = s['usfm'].partition('-'); v = []
    for x in (a, b or a):
        m = re.fullmatch(r'([1-3A-Z]{3})\.(\d+)\.(\d+)', x)
        if not m or m[1] not in BUCH: return f(wo, f"USFM ungültig: {s['usfm']}")
        c, n = int(m[2]), int(m[3]); vv = BUCH[m[1]]['verse']
        if not (1 <= c <= len(vv) and 1 <= n <= vv[c - 1]): f(wo, f"Vers gibt es nicht: {s['usfm']}")
        v.append((m[1], c, n))
    if v[0][0] != v[1][0] or v[0] > v[1]: f(wo, f"Reihenfolge: {s['usfm']}")
    if s['text'].split(' ')[0] != BUCH[v[0][0]]['kurz']: f(wo, f"Kürzel passt nicht: {s}")
    return v[0][0]
def gang(o, wo, art):
    if isinstance(o, dict):
        if 'usfm' in o: stelle(o, wo); return
        if 'id' in o:
            wo = o['id']
            if wo in ids: f(wo, 'Kennung doppelt')
            ids.add(wo)
            if set(o) - FELDER[art]: f(wo, f'unbekannte Felder {set(o) - FELDER[art]}')
        for k, x in o.items():
            if k not in ('id', 'openbible_id', 'link', 'zeichen', 'zeit', 'schritt', 'einstieg', 'anfangen', 'buch'): gang(x, wo, art)
    elif isinstance(o, list):
        for x in o: gang(x, wo, art)
    elif isinstance(o, str):
        if not o.strip() or o != o.strip(): f(wo, f'leer oder Leerschlag am Rand: {o!r}')
        if BT.DOPPELT.search(o): f(wo, f'Anführungszeichen doppelt: {o[:80]}')
        for m, r in SCHREIB.items():
            if re.search(m, o): f(wo, f'Schreibweise ({r}): {o[:80]}')
D = {n: json.loads((W / 'inhalte' / f'{n}.json').read_text(encoding='utf-8')) for n in FELDER}
for n, d in D.items():
    gang({k: v for k, v in d.items() if k not in ('stand',)}, n, n)
for e in D['entdecken']['eintraege']:
    if e.get('ab', 12) != 12: f(e['id'], f"ab {e['ab']}: vorgesehen ist nur 12")
    if not e['stellen'] or not e['teile']: f(e['id'], 'ohne Stelle oder ohne Teil')
    for t in e['teile']:
        if t['art'] not in TEIL: f(e['id'], f"Art {t['art']}")
        if set(t) - {'art', 'zu', 'text', 'frage', 'antwort'}: f(e['id'], f'Felder {set(t)}')
        if (t['art'] == 'entdecken') != ('frage' in t and 'antwort' in t): f(e['id'], 'Entdecken braucht Frage und Antwort')
        if t['art'] == 'weiterdenken' and '?' not in t['text']: f(e['id'], 'Weiterdenken ohne Frage')
    if APPELL.search(e['titel']) and '?' not in e['titel'] and 'dir möglich' not in e['titel']: f(e['id'], f"Titel mit Anrede: {e['titel']}")
impulse = {e['id'] for e in D['entdecken']['eintraege']}; gleich = set()
for q in D['fragen']['eintraege']:
    if q['impuls'] not in impulse: f(q['id'], f"Impuls {q['impuls']} gibt es nicht")
    if not q['frage'].rstrip('.»').endswith('?') and '?' not in q['frage'] and 'Dinge' not in q['frage']: f(q['id'], 'ohne Fragezeichen')
    if not q['stellen'] or len(q['frage'].split()) > 26 or len(q['antwort'].split()) > 18: f(q['id'], 'ohne Stelle oder zu lang')
    if q['frage'] in gleich: f(q['id'], 'Frage doppelt')
    gleich.add(q['frage'])
LP = D['lesepfade']; belegt = set(); quellen = {q['id'] for q in LP['quellen']}
for q in LP['quellen']:
    if not q['link'].startswith('https://'): f(q['id'], 'Link ohne https')
for p in LP['pfade']:
    for l in p['lesarten']:
        if not l.get('quellen'): f(p['id'], f"Lesart ohne Quelle: {l['titel']}")
    for s in p['stationen']:
        if not s['stellen'] or not any(t['art'] == 'weiterdenken' for t in s['teile']): f(s['id'], 'braucht Stelle und Weiterdenken')
        for t in s['teile']:
            if t['art'] not in TEIL or set(t) - {'art', 'text', 'frage', 'antwort', 'quellen'}: f(s['id'], f'Teil {set(t)}')
            if (t['art'] == 'entdecken') != ('frage' in t and 'antwort' in t): f(s['id'], 'Entdecken braucht Frage und Antwort')
            if t['art'] == 'weiterdenken' and not t['text'].endswith('?'): f(s['id'], 'Weiterdenken endet nicht mit Frage')
    for x in p['lesarten'] + [t for s in p['stationen'] for t in s['teile']]: belegt |= set(x.get('quellen', []))
    if 'vergleich' in p and any(len(z) != len(p['vergleich']['kopf']) for z in p['vergleich']['zeilen']): f(p['id'], 'Tabelle mit ungleichen Zeilen')
if belegt != quellen: f('lesepfade', f'Quellen fehlen oder sind unbenutzt: {belegt ^ quellen}')
# Bis 5 Jahre nichts Kleines oder Hartes, an dem ein Kind (oder ein Geschwister am selben Tisch) ersticken kann: docs/PRUEFUNG.md, P5
VERSCHLUCKBAR = re.compile(r'\b(Nuss|Nüssen?|Erdnüsse\w*|Mandeln?|Knopf|Knöpfen?|Murmeln?|Perlen?|Münzen?|Rüebli|Karotten?)\b')
saetze = {}
for r in D['leseplan']['reihen']:
    for a in r['abschnitte']:
        if a.get('herkunft', 'ergaenzung') != 'ergaenzung': f(a['id'], f"Herkunft {a['herkunft']}")
        for k, (von, bis) in {**KONTEXT, **(ZUSATZ if 'hinweis' in a else {})}.items():
            t = a.get(k, ''); n = len(t.split())
            if not von <= n <= bis: f(a['id'], f'{k}: {n} Wörter')
            if REGEL.search(t): f(a['id'], f'{k}: Appell oder Regel («{REGEL.search(t).group()}»)')
            for s in re.split(r'(?<=[.?]) ', t):
                if len(s.split()) > (6 if k == 'hinweis' else 3) and saetze.setdefault(s, a['id']) != a['id']: f(a['id'], f'{k}: gleicher Satz wie in {saetze[s]}: {s[:60]}')
        alle_ = set().union(*map(WEB.verse, a['stellen'])); K = a.get('kern')
        if K:   # Kern für heute: liegt im Abschnitt, enthält die Antwort auf die Rate-Frage, ist deutlich kürzer (docs/PRUEFUNG.md, Regel 52)
            kv = set().union(*map(WEB.verse, K['stellen']))
            if not kv < alle_ or not WEB.verse(a['fragestelle']) <= kv or len(kv) > 30 or len(K.get('satz', '').split()) > 14: f(a['id'], f"Kern für heute passt nicht: {[s['text'] for s in K['stellen']]}")
        elif len(alle_) > (33 if r['alter'] < 9 else 45 if r['alter'] == 9 else 999): f(a['id'], f'{len(alle_)} Verse ohne Kern für heute')
        for k in ('hinweis', 'anregung'):
            if re.search(r'[Ff]ür (heute|einen Abend|den Abend) (genüg|reich)', a.get(k, '')) and K: f(a['id'], f'{k}: Der Kern steht schon im eigenen Feld')
        if r['alter'] <= 5 and VERSCHLUCKBAR.search(a['anregung']): f(a['id'], f"Anregung für kleine Kinder mit «{VERSCHLUCKBAR.search(a['anregung']).group()}»: Erstickungsgefahr")
        if not a['stellen']: f(a['id'], 'ohne Stelle')
        if APPELL.search(re.sub('«[^»]*»', '', a['titel'])) or '!' in a['titel']: f(a['id'], f"Titel mit Anrede oder Appell: {a['titel']}")
# Zeichen, Rate-Frage, Vers zum Mitnehmen und «Mehr dazu»
ZEICHEN = set(json.loads((W / 'werkzeug/zeichen.json').read_text(encoding='utf-8'))); SCHULE = re.compile(r'\b(Tabelle|Spalten?|[Uu]nterstreich\w*|Liste|[Nn]otier\w*|lernt)\b'); fragen = {q['frage']: q['id'] for q in D['fragen']['eintraege']}
def verse(s):
    a, _, b = s['usfm'].partition('-'); (k, c, v), (_, d, w) = a.split('.'), (b or a).split('.'); c, v, d, w = int(c), int(v), int(d), int(w); o = set()
    while (c, v) <= (d, w):
        o.add((k, c, v)); v += 1
        if v > BUCH[k]['verse'][c - 1]: c, v = c + 1, 1
    return o
def raetsel(wo, x, eigene):
    w = lambda t: len(t.split())
    if '?' not in x['frage'] or w(x['frage']) > 24 or w(x['antwort']) > 16: f(wo, f"Rate-Frage ohne Fragezeichen oder zu lang: {x['frage'][:50]}")
    if fragen.setdefault(x['frage'], wo) != wo: f(wo, f"Rate-Frage doppelt, auch in {fragen[x['frage']]}")
    if not verse(x['fragestelle']) <= set().union(*map(verse, eigene)): f(wo, f"Antwort steht nicht im Abschnitt: {x['fragestelle']['text']}")
def mitnehmen(wo, m, bis):
    if m['stelle']['usfm'] == 'JHN.3.16': bis = 26  # nur ganz: ohne «ewiges Leben» wäre der Vers unvollständig (docs/ENTSCHEIDE.md, 24)
    if not 2 <= len(m['text'].split()) <= bis: f(wo, f"Vers zum Mitnehmen: {len(m['text'].split())} Wörter, höchstens {bis}")
    if 'JHWH' in m['text'] or '…' in m['text'] or m['text'][0] == '«' or m['text'].rstrip('»')[-1:] not in tuple('.!?'): f(wo, f"Vers zum Mitnehmen, Form: {m['text'][:50]}")
    if re.match(r'(Denn|Und|Aber|Darum|Doch|Da) ', m['text']): f(wo, f"Vers zum Mitnehmen beginnt mit einem Bindewort: {m['text'][:40]}")
    if not 2 <= len(m.get('wer', '').split()) <= 9: f(wo, 'Vers zum Mitnehmen: es fehlt, wer das zu wem sagt')
wortlaut = {}
HAELFTEN = {'ZEP.3.17'}   # langer Vers: ein Abschnitt nimmt die erste Hälfte mit, ein Lesepfad die zweite
def einheitlich(wo, m):
    '''Derselbe Vers heisst überall gleich, ein Teil davon ist erlaubt: docs/PRUEFUNG.md, Regel 34'''
    if m['stelle']['usfm'] in HAELFTEN: return
    n = lambda t: re.sub(r'[^\w ]', '', t.lower()); t = n(m['text'])
    for wo2, t2 in wortlaut.setdefault(m['stelle']['usfm'], []):
        if t not in t2 and t2 not in t: f(wo, f"Vers zum Mitnehmen, {m['stelle']['text']}: anderer Wortlaut als in {wo2}")
    wortlaut[m['stelle']['usfm']].append((wo, t))
def zeichen(wo, z, n):
    if len(set(z)) != n or set(z) - ZEICHEN: f(wo, f'Zeichen {z}')
for r in D['leseplan']['reihen']:
    al = r['alter']
    for a in r['abschnitte']:
        if set(FORM) - set(a): f(a['id'], f'es fehlt {sorted(set(FORM) - set(a))}'); continue
        zeichen(a['id'], a['zeichen'], 3); raetsel(a['id'], a, a['stellen']); mitnehmen(a['id'], a['merkvers'], 9 if al < 6 else 16 if al < 10 else 24)
        if al > 5: einheitlich(a['id'], a['merkvers'])
        if not 1 <= len(a['mehr']) <= 4: f(a['id'], f"Mehr dazu: {len(a['mehr'])} Stellen")
        eigen = set().union(*map(verse, a['stellen']))
        for m in a['mehr']:
            if verse(m['stelle']) <= eigen: f(a['id'], f"Mehr dazu wird schon gelesen: {m['stelle']['text']}")
            if len(m['satz'].split()) > 20 or REGEL.search(m['satz']): f(a['id'], f"Mehr dazu, Satz: {m['satz'][:50]}")
        if SCHULE.search(a['anregung']): f(a['id'], f"Anregung riecht nach Schule: «{SCHULE.search(a['anregung']).group()}»")
verse_mit = [k['merkvers']['stelle']['text'] for k in D['kurzpfade']['pfade']]
for v in {v for v in verse_mit if verse_mit.count(v) > 1}: f('kurzpfade', f'{v} steht in zwei Lesepfaden zum Mitnehmen (Entscheid 21)')
for k in D['kurzpfade']['pfade']:
    zeichen(k['id'], k['zeichen'], 3); mitnehmen(k['id'], k['merkvers'], 24); einheitlich(k['id'], k['merkvers'])
    if not 5 <= len(k['stationen']) <= 7 or len(k['einleitung'].split()) > 42: f(k['id'], 'fünf bis sieben Stationen, Einleitung höchstens 42 Wörter')
    if not k['streit']['frage'].endswith('?') or SCHULE.search(k['anregung']): f(k['id'], 'Streitfrage oder Anregung')
    for s in k['stationen']:
        zeichen(k['id'], [s['zeichen']], 1); raetsel(k['id'], s, [s['stelle']])
        if len(s['satz'].split()) > 30: f(k['id'], f"Satz zu lang: {s['satz'][:50]}")
    for t in (k['titel'], k['einleitung'], k['anregung'], *k['streit'].values(), *(x for s in k['stationen'] for x in (s['titel'], s['satz'], s['frage'], s['antwort']))):
        if REGEL.search(re.sub('«[^»]*»', '', t)): f(k['id'], f'Appell oder Regel: {t[:60]}')
for e in D['at-im-nt']['eintraege']:
    if e['art'] not in ('Zitat', 'Anspielung', 'im Neuen Testament genannt'): f(e['id'], f"Art {e['art']}")
    if not e['nt'] or not e['at']: f(e['id'], 'braucht Stellen aus beiden Testamenten')
    if any(s['usfm'][:3] not in NT for s in e['nt']) or any(s['usfm'][:3] in NT for s in e['at']): f(e['id'], 'Stelle im falschen Testament')
for n, X, eigene in (('at-im-nt', D['at-im-nt']['eintraege'], lambda x: x['at'] + x['nt']), ('feste', D['feste']['eintraege'], lambda x: [s for k in ('wann', 'was', 'wozu', 'im_neuen_testament') for s in x.get(k, {}).get('stellen', [])]), ('karten', D['karten']['wege'] + D['karten']['ortsebenen'], lambda x: [s['stelle'] for s in x.get('stationen', x.get('orte'))])):
    for x in X:
        if n != 'at-im-nt' and 'zeichen' in x: zeichen(x['id'], x['zeichen'], 3)
        if 'frage' in x: raetsel(x['id'], x, eigene(x) if n == 'at-im-nt' else [x['fragestelle']])
        elif n != 'at-im-nt': f(x['id'], 'ohne Rate-Frage')
        if n != 'at-im-nt' and 'zeichen' not in x: f(x['id'], 'ohne Zeichen')
for p in D['personen-nt']['personen'] + D['personen-at']['personen']:
    if len(p['text'].split()) > 32 or not p['stellen'] or any((s['usfm'][:3] in NT) != (p['id'][0] == 'N') for s in p['stellen']): f(p['id'], 'Text zu lang, ohne Stelle oder Stelle im falschen Testament')
for x in ('personen-nt', 'personen-at'):
    n = [p['name'] for p in D[x]['personen']]
    if len(n) != len(set(n)): f(x, 'Name doppelt')
n = [re.sub(r' \(.*', '', p['name']) for p in D['aemter']['personen'] + D['aemter']['herrscher']]
for p in D['personen-at']['personen']:
    if p['name'] in n: f(p['id'], f"steht schon bei den Ämtern: {p['name']}")
for paket, d in D.items():   # überall dieselbe Form, damit man sie wiedererkennt
    for m in re.findall(r'\bKorans?\b|[Hh]omosexu\w*|[Gg]leichgeschlechtlich\w*|\b[Ss]chwule?\w?\b|\b[Ll]esb(?:e|en|isch\w*)\b|unter Frauen und unter Männern|[Ss]exuelle\w* Orientierung|\b[Qq]ueer\w*|LGBT\w*|lilli\.ch|damals als Unrecht|über Sexualität', json.dumps(d, ensure_ascii=False)): f(paket, f'«{m}»: Dazu äussert sich die Website nicht (docs/MASSSTAB.md)')
# Niemand weiss, wann jemand liest: docs/PRUEFUNG.md, Regel 67
def tageszeit(o, wo):
    if isinstance(o, dict): [tageszeit(x, o.get('id', wo)) for x in o.values()]
    elif isinstance(o, list): [tageszeit(x, wo) for x in o]
    elif isinstance(o, str) and (m := re.search(r'\b[Hh]eute (?:Abend|Nacht|Morgen|früh|Nachmittag)\b', o)): f(wo, f'«{m[0]}»: Es ist nicht für alle dieselbe Tageszeit')
for paket, d in D.items(): tageszeit(d, paket)
# Hinweise leise: Hilfe steht nur als kleine Zeile am Schluss (Feld `hilfe`), nie als Anrede im Hinweis: docs/PRUEFUNG.md, «Der Hinweis»
LAUT = re.compile(r'(?<!Ps )(?<!Psalm )\b14[237]\b(?!,)|de[mr] du vertraust|de[mr] es vertraut|nie deine Schuld|Kennst du (?:solche|das)|(?:Tut|Tust|Bedrängt|Schlägt) dir? |Hol(?:e| dir)? Hilfe|hol(?:e| dir)? Hilfe')
def leise(o, wo, alter=None):
    if isinstance(o, list): [leise(x, wo, alter) for x in o]
    if not isinstance(o, dict): return
    wo = o.get('id', wo); alter = o.get('alter', alter); t = o.get('hinweis', '') if isinstance(o.get('hinweis', ''), str) else ''
    if o.get('art') == 'hinweis': t = o['text']
    if LAUT.search(t): f(wo, f'Hinweis zu laut: «{LAUT.search(t).group()}». Dafür gibt es das Feld hilfe')
    if 'hilfe' in o and (o['hilfe'] is not True or alter is not None and alter < 10): f(wo, 'hilfe ist nur true, im Leseplan erst ab 10 Jahren')
    for x in o.values(): leise(x, wo, alter)
for paket, d in D.items(): leise(d, paket)
# Nichts aus der Tagespolitik, in keine Richtung: docs/MASSSTAB.md, docs/PRUEFUNG.md, Regel 70. Titel von Quellen und die Politik von damals sind ausgenommen
TAGES = re.compile(r'\b(?:[Kk]lima\w*|[Ee]rderwärmung\w*|[Gg]letscher\w*|[Uu]mwelt\w*|CO2|\w*[Pp]arlament\w*|[Pp]artei(?:en)?|\w*[Aa]bstimmung\w*|[Ww]ahlkampf\w*|[Dd]emokrat\w*|[Rr]egierung\w*|[Bb]undesrat\w*|[Gg]eflüchtete\w*|[Ff]lüchtling\w*|[Mm]igra\w*|[Zz]uwander\w*|[Ee]inwander\w*|[Aa]syl\w*|[Dd]emonstration\w*|\w*[Ss]treiks?|[Aa]ktivis\w*|[Gg]leichstellung\w*|[Gg]leichberechti\w*|[Ff]emini[sn]\w*|[Gg]ender\w*|[Vv]ölkerrecht\w*|[Mm]enschenrecht\w*|[Vv]ereinten? Nationen|UNO|[Kk]orrupt\w*|[Kk]onzern\w*|[Pp]alästinens\w*|[Rr]assis\w*|[Kk]olonial\w*|[Ee]volution\w*|[Aa]btreibung\w*|(?<!assyrischen )\w*[Pp]olitik\w*|[Pp]olitisch\w*|(?:aus|in) den Nachrichten|[Ss]chlagzeile\w*|halal)\b')
def tages(o, wo):
    if isinstance(o, dict):
        for k, x in o.items():
            if k not in ('quellen', 'merkvers', 'zitat'): tages(x, o.get('id', wo))   # Zitate folgen dem Wortlaut von Level Bible
    elif isinstance(o, list):
        for x in o: tages(x, wo)
    elif isinstance(o, str):
        for m in TAGES.findall(re.sub('«[^»]*»', '', o)): f(wo, f'«{m}» klingt nach Tagespolitik (docs/PRUEFUNG.md, Regel 70): {o[:60]}')
for paket, d in D.items(): tages(d, paket)
for n in ('website.py', 'projekte.py', 'sammlungen.py', 'kompass.py', 'plan.py', 'lesepfade.py', 'abdeckung.py', 'luecken.json'): tages((W / 'werkzeug' / n).read_text(encoding='utf-8'), n)
for x in D['kinderfragen']['fragen']:
    if not x['frage'].endswith('?') or len(x['antwort']) != 2 or any(len(t.split()) > 52 for t in x['antwort']): f(x['id'], 'zwei kurze Absätze zu einer Frage')
    if not set(x.get('lesen', [])) <= {a['id'] for r in D['leseplan']['reihen'] for a in r['abschnitte']}: f(x['id'], 'Abschnitt gibt es nicht')
    for t in x['antwort']:
        if REGEL.search(t): f(x['id'], f'Appell oder Regel: {t[:60]}')
# Wege, Zeitstrahl und Bücher: docs/PRUEFUNG.md, Regeln 42 bis 47
schritte = [z['id'] for z in D['zeit']['schritte']]; abschnitte = {a['id']: a for r in D['leseplan']['reihen'] for a in r['abschnitte']}; w = lambda t: len(t.split())
for x in D['karten']['wege']:
    if x.get('zeit') not in schritte: f(x['id'], 'ohne Schritt auf dem Zeitstrahl')
    for s in x['stationen']:
        if w(s['text']) > 32: f(x['id'], f"Station zu lang: {s['ort']}")
for z in D['zeit']['schritte']:
    zeichen(z['id'], z['zeichen'], 3)
    if w(z['text']) > 45 or w(z['welt']) > 30 or w(z['offen']) > 32 or REGEL.search(re.sub('«[^»]*»', '', z['text'])): f(z['id'], 'Text zu lang oder mit Appell')
    if not set(z['einstieg']) <= set(abschnitte): f(z['id'], f"Einstieg gibt es nicht: {z['einstieg']}")
    for e in z['einstieg']:
        if abschnitte[e].get('hilfe') or SCHWER.search(abschnitte[e].get('hinweis', '')): f(z['id'], f'Einstieg {e} ist schwer')
for x in D['zeit']['zuerst']:
    if x['schritt'] not in schritte or w(x['text']) > 11: f('zuerst', x['text'])
if [b['buch'] for b in D['buecher']['buecher']] != list(BUCH): f('buecher', 'nicht 66 Bücher in der Reihenfolge der Bibel')
for b in D['buecher']['buecher']:
    zeichen(b['id'], b['zeichen'], 3)
    if b['art'] not in ('Erzählung', 'Gesetz und Erzählung', 'Lieder und Gebete', 'Weisheit', 'Propheten', 'Evangelium', 'Brief', 'Bilder und Visionen'): f(b['id'], f"Art {b['art']}")
    if w(b['kern']) > 24 or w(b.get('fuer_wen', '')) > 12 or w(b['warum']) > 14 or w(b.get('hinweis', '')) > 26 or w(b['raetsel']) > 24 or b['stufe'] not in ('leicht', 'mittel', 'knifflig'): f(b['id'], 'Text zu lang oder Stufe falsch')
    if not b.get('raetselstellen') or any(s['usfm'][:3] != b['buch'] for s in b['raetselstellen'][:1]): f(b['id'], 'Rätsel ohne Stelle aus diesem Buch')
    if b['anfangen'] not in abschnitte or b['buch'] not in {s['usfm'][:3] for s in abschnitte[b['anfangen']]['stellen']}: f(b['id'], f"Hier anfangen: {b['anfangen']} liest nicht in diesem Buch")
for p in D['aemter']['personen'] + D['aemter']['herrscher'] + D['personen-at']['personen'] + D['personen-nt']['personen']:
    if 'wer_bin_ich' in p:
        w = p['wer_bin_ich']; vorname = re.search(r'[A-ZÄÖÜ][\w-]+', re.sub(r'^(Der|Die|Das) ', '', p['name']))[0]
        if set(w) != {'text', 'stelle', 'stufe'} or w['stufe'] not in ('leicht', 'mittel', 'knifflig') or len(w['text'].split()) > 24 or vorname in w['text']: f(p['id'], f"Wer bin ich: {w['text'][:60]}")
        if not verse(w['stelle']): f(p['id'], 'Wer bin ich ohne Stelle')
for alter, A in D['leseplan']['fuer_heute'].items():   # «Für heute»: drei je Alter, alle ohne Hinweis
    da = {a['id']: a for r in D['leseplan']['reihen'] if r['alter'] == int(alter) for a in r['abschnitte']}
    if len(set(A)) != 3 or any(a not in da or 'hinweis' in da[a] for a in A): f('fuer_heute', f'Alter {alter}: {A}')
if set(D['leseplan']['fuer_heute']) != {str(r['alter']) for r in D['leseplan']['reihen'] if r['alter'] < 10}: f('fuer_heute', 'fehlt für ein Alter unter 10')
# Bibeltext auf der Seite: Anführungszeichen gehen in jedem Ausschnitt auf, keines steht doppelt
BIBEL = BT.lade()
for a, s, t in MV.fremd(): f(a, f'Vers zum Mitnehmen, {s}: nicht in Level Bible: {t}')   # Regel 26: gekürzt, nicht umformuliert
for k, t in BIBEL.items():
    if BT.DOPPELT.search(t): f(k, f'Anführungszeichen doppelt: {t[:80]}')
for a in abschnitte.values():
    for s in a['stellen']:
        if BT.rede([BIBEL['%s.%d.%d' % q] for q in sorted(WEB.verse(s), key=lambda q: q[1:]) if '%s.%d.%d' % q in BIBEL])[1]: f(a['id'], f"Anführungszeichen gehen nicht auf: {s['text']}")
# Ein Ausschnitt mitten aus einer Rede: ergänzt wird nur am Rand und nur, was fehlt
for vor, nach in [(('«a', 'b'), ('«a', 'b»')), (('a', 'b»'), ('«a', 'b»')), (('«a', 'b»'), ('«a', 'b»')), (('a ‹b›', 'c'), ('«a ‹b›', 'c»')), (('a›', 'b»'), ('«‹a›', 'b»')), (('a „b“', 'c'), ('«‹a „b“', 'c›»'))]:
    if tuple(BT.rede(vor)[0]) != nach: f('bibeltext', f'rede() setzt Zeichen falsch: {vor} wird {BT.rede(vor)[0]}')
for n in ansicht.ANSICHTEN:
    p = W / 'ansicht' / f'{n}.md'
    if not p.exists() or p.read_text(encoding='utf-8') != ansicht.text(n): f(f'ansicht/{n}.md', 'veraltet, python3 werkzeug/ansicht.py ausführen')
print(f'{len(ids)} Einträge, {zahl} Stellenangaben geprüft, {len(fehler)} Fehler'); print('\n'.join(fehler)); sys.exit(bool(fehler))
