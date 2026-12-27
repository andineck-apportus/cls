"""Prüft die Inhalte in inhalte/*.json gegen docs/MASSSTAB.md, soweit das maschinell geht. Aufruf: python3 werkzeug/pruefen.py"""
import json, pathlib, re, sys
sys.dont_write_bytecode = True
W = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(W / 'werkzeug'))
import ansicht
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); NT = set(list(BUCH)[39:]); fehler = []; ids = set(); zahl = 0
def f(wo, was): fehler.append(f'{wo}: {was}')
FELDER = {'entdecken': {'id', 'titel', 'stellen', 'teile'}, 'leseplan': {'id', 'alter', 'titel', 'abschnitte', 'stellen'}, 'at-im-nt': {'id', 'gruppe', 'titel', 'art', 'erklaerung', 'hinweis', 'nt', 'at'},
          'feste': {'id', 'name', 'wann', 'was', 'wozu', 'im_neuen_testament', 'hinweis'}, 'aemter': {'id', 'name', 'amt', 'volk', 'zeit', 'text', 'stellen', 'hinweis'},
          'karten': {'id', 'titel', 'worum', 'unsicher', 'hinweis', 'stationen', 'orte', 'weg', 'ort', 'breite', 'laenge', 'lage', 'openbible_id', 'stelle', 'wer', 'text', 'luftlinie_km'}}
TEIL = {'einstieg', 'entdecken', 'beobachten', 'damals', 'weiterdenken', 'hinweis'}
SCHREIB = {'ß': 'ss schreiben', r'\bElias?\b': 'Elija', r'\bElisas?\b': 'Elischa', r'\bHiskias?\b': 'Hiskija', r'\bJosias?\b': 'Joschija', r'\bBethlehem': 'Betlehem', r'\bNazareth': 'Nazaret', r'\bKapernaum': 'Kafarnaum', r'\bBeth-?[Ee]l\b': 'Bet-El', r'\bPessach': 'Passa', r'\bNoemi\b': 'Noomi', r'\d-\d': 'Bis-Strich «–»', r'  ': 'doppelter Leerschlag'}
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
            if k not in ('id', 'openbible_id'): gang(x, wo, art)
    elif isinstance(o, list):
        for x in o: gang(x, wo, art)
    elif isinstance(o, str):
        if not o.strip() or o != o.strip(): f(wo, f'leer oder Leerschlag am Rand: {o!r}')
        for m, r in SCHREIB.items():
            if re.search(m, o): f(wo, f'Schreibweise ({r}): {o[:80]}')
D = {n: json.loads((W / 'inhalte' / f'{n}.json').read_text(encoding='utf-8')) for n in FELDER}
for n, d in D.items():
    gang({k: v for k, v in d.items() if k not in ('stand',)}, n, n)
for e in D['entdecken']['eintraege']:
    if not e['stellen'] or not e['teile']: f(e['id'], 'ohne Stelle oder ohne Teil')
    for t in e['teile']:
        if t['art'] not in TEIL: f(e['id'], f"Art {t['art']}")
        if set(t) - {'art', 'zu', 'text', 'frage', 'antwort'}: f(e['id'], f'Felder {set(t)}')
        if (t['art'] == 'entdecken') != ('frage' in t and 'antwort' in t): f(e['id'], 'Entdecken braucht Frage und Antwort')
        if t['art'] == 'weiterdenken' and '?' not in t['text']: f(e['id'], 'Weiterdenken ohne Frage')
    if APPELL.search(e['titel']) and '?' not in e['titel'] and 'dir möglich' not in e['titel']: f(e['id'], f"Titel mit Anrede: {e['titel']}")
for r in D['leseplan']['reihen']:
    for a in r['abschnitte']:
        if not a['stellen']: f(a['id'], 'ohne Stelle')
        if APPELL.search(a['titel']) or '!' in a['titel']: f(a['id'], f"Titel mit Anrede oder Appell: {a['titel']}")
for e in D['at-im-nt']['eintraege']:
    if e['art'] not in ('Zitat', 'Anspielung', 'im Neuen Testament genannt'): f(e['id'], f"Art {e['art']}")
    if not e['nt'] or not e['at']: f(e['id'], 'braucht Stellen aus beiden Testamenten')
    if any(s['usfm'][:3] not in NT for s in e['nt']) or any(s['usfm'][:3] in NT for s in e['at']): f(e['id'], 'Stelle im falschen Testament')
for n in ansicht.ANSICHTEN:
    p = W / 'ansicht' / f'{n}.md'
    if not p.exists() or p.read_text(encoding='utf-8') != ansicht.text(n): f(f'ansicht/{n}.md', 'veraltet, python3 werkzeug/ansicht.py ausführen')
print(f'{len(ids)} Einträge, {zahl} Stellenangaben geprüft, {len(fehler)} Fehler'); print('\n'.join(fehler)); sys.exit(bool(fehler))
