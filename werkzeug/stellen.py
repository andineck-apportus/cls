"""Bibelstellen: erkennen, umrechnen, anschreiben. Eine Stelle ist überall ein Link und öffnet den Text (docs/BIBELSTELLEN.md).
Programme zählen wie Level Bible (King-James-Zählung, `usfm`), Menschen lesen die Zählung der Lutherbibel. luther() und usfm() rechnen um."""
import functools, json, pathlib, re, urllib.parse
from html import escape as h
W = pathlib.Path(__file__).resolve().parent.parent
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); CODE = list(BUCH)
NAME = dict(zip(CODE, '1. Mose|2. Mose|3. Mose|4. Mose|5. Mose|Josua|Richter|Rut|1. Samuel|2. Samuel|1. Könige|2. Könige|1. Chronik|2. Chronik|Esra|Nehemia|Ester|Hiob|Psalm|Sprüche|Prediger|Hoheslied|Jesaja|Jeremia|Klagelieder|Hesekiel|Daniel|Hosea|Joel|Amos|Obadja|Jona|Micha|Nahum|Habakuk|Zefanja|Haggai|Sacharja|Maleachi|Matthäus|Markus|Lukas|Johannes|Apostelgeschichte|Römer|1. Korinther|2. Korinther|Galater|Epheser|Philipper|Kolosser|1. Thessalonicher|2. Thessalonicher|1. Timotheus|2. Timotheus|Titus|Philemon|Hebräer|Jakobus|1. Petrus|2. Petrus|1. Johannes|2. Johannes|3. Johannes|Judas|Offenbarung'.split('|')))
# Wo Luther anders zählt: Buch, Kapitel, von Vers, bis Vers (King James) → Kapitel, Vers (Luther) für den ersten dieser Verse
ANDERS = '''GEN 31 55 55 32 1|GEN 32 1 32 32 2|EXO 8 1 4 7 26|EXO 8 5 32 8 1|EXO 22 1 1 21 37|EXO 22 2 31 22 1|LEV 6 1 7 5 20|LEV 6 8 30 6 1|NUM 16 36 50 17 1|NUM 17 1 13 17 16|NUM 29 40 40 30 1|NUM 30 1 16 30 2|DEU 12 32 32 13 1|DEU 13 1 18 13 2
DEU 22 30 30 23 1|DEU 23 1 25 23 2|DEU 29 1 1 28 69|DEU 29 2 29 29 1|1SA 21 1 15 21 2|1SA 23 29 29 24 1|1SA 24 1 22 24 2|2SA 18 33 33 19 1|2SA 19 1 43 19 2|1KI 4 21 34 5 1|1KI 5 1 18 5 15|1KI 22 44 53 22 45|2KI 11 21 21 12 1|2KI 12 1 21 12 2
1CH 6 1 15 5 27|1CH 6 16 81 6 1|1CH 12 5 40 12 6|2CH 2 1 1 1 18|2CH 2 2 18 2 1|2CH 14 1 1 13 23|2CH 14 2 15 14 1|NEH 4 1 6 3 33|NEH 4 7 23 4 1|NEH 9 38 38 10 1|NEH 10 1 39 10 2|JOB 41 1 8 40 25|JOB 41 9 34 41 1|ECC 5 1 1 4 17|ECC 5 2 20 5 1
SNG 6 13 13 7 1|SNG 7 1 13 7 2|ISA 9 1 1 8 23|ISA 9 2 21 9 1|ISA 64 2 12 64 1|JER 9 1 1 8 23|JER 9 2 26 9 1|EZK 20 45 49 21 1|EZK 21 1 32 21 6|DAN 4 1 3 3 31|DAN 4 4 37 4 1|DAN 5 31 31 6 1|DAN 6 1 28 6 2|HOS 1 10 11 2 1|HOS 2 1 23 2 3
HOS 11 12 12 12 1|HOS 12 1 14 12 2|HOS 13 16 16 14 1|HOS 14 1 9 14 2|JOL 2 28 32 3 1|JOL 3 1 21 4 1|JON 1 17 17 2 1|JON 2 1 10 2 2|MIC 5 1 1 4 14|MIC 5 2 15 5 1|NAM 1 15 15 2 1|NAM 2 1 13 2 2|ZEC 1 18 21 2 1|ZEC 2 1 13 2 5|MAL 4 1 6 3 19'''
PS1 = {*range(3, 10), 12, 13, *range(18, 23), 30, 31, 34, 36, *range(38, 43), *range(44, 50), 53, *range(55, 60), *range(61, 66), *range(67, 71), 75, 76, 77, 80, 81, 83, 84, 85, 88, 89, 92, 102, 108, 140, 142}; PS2 = {51, 52, 54, 60}   # Psalmen, deren Überschrift Luther als Vers 1 (und 2) zählt
HIN = {}
for z in re.split(r'[|\n]', ANDERS):
    k, *n = z.split(); c, a, b, d, w = map(int, n)
    for i in range(b - a + 1): HIN[k, c, a + i] = (d, w + i)
for p in PS1 | PS2:
    for v in range(1, BUCH['PSA']['verse'][p - 1] + 1): HIN['PSA', p, v] = (p, v + (2 if p in PS2 else 1))
HIN['PSA', 13, 6] = (13, 6); ZURUECK = {(k, d, w): (c, v) for (k, c, v), (d, w) in HIN.items()}
def luther(k, c, v): return HIN.get((k, c, v), (c, v))
@functools.lru_cache(None)
def laenge(k, c):   # letzter Vers des Kapitels, wie Luther zählt
    n = [w for (b, d, w) in ZURUECK if b == k and d == c]; eigen = BUCH[k]['verse'][c - 1] if c <= len(BUCH[k]['verse']) else 0
    return max(n + [v for v in range(1, eigen + 1) if (k, c, v) not in HIN], default=0)
def usfm(k, c, v):
    """Vers in Luthers Zählung → King James, oder None, wenn es ihn nicht gibt"""
    if (k, c, v) in ZURUECK: return ZURUECK[k, c, v]
    if (k, c, v) == ('3JN', 1, 15): return 1, 14   # Luther teilt den letzten Vers
    if (k, c, v) in HIN or not 1 <= c <= len(BUCH[k]['verse']) or not 1 <= v <= BUCH[k]['verse'][c - 1]:
        return (c, 1) if (k, c, v) in HIN and v <= 2 else None   # Überschrift eines Psalms, 1Sam 21,1
    return c, v
KURZ = {x['kurz']: k for k, x in BUCH.items()}
WORT = {**KURZ, **{n: k for k, n in NAME.items()}, 'Psalmen': 'PSA'}
EIN = {k for k, x in BUCH.items() if len(x['verse']) == 1}   # nur ein Kapitel: «Jud 3» meint Vers 3
_B = '|'.join(sorted(map(re.escape, WORT), key=len, reverse=True)).replace(r'\ ', r'[  ]')
_Z = r'\d+,\d+[a-f]?(?:[–.]\d+(?!,?\d)[a-f]?)*(?:–\d+,\d+[a-f]?(?:\.\d+(?!,?\d))*)?'   # 4,35 · 4,35–41 · 4,3–5.8 · 3,16–4,2
STELLE = re.compile(rf'(?<![\w.])({_B})[  ]({_Z}|\d+(?:(?:–| bis )\d+)?(?!,?\d))(?!\. (?:und|bis|Tag|Monat)\b)')   # «Am 14. Tag» ist nicht Amos
FOLGE = re.compile(rf'(;[  ]|[  ]und[  ]|,[  ])({_Z})(?!\w)')   # «Lk 22,2; 23,24»: gleiches Buch
UNDKAP = re.compile(r'(?:, | und )(\d+)(?:(?:–| bis )(\d+))?(?!\w|,?\d|\.[  ]?\w)')
def bereiche(k, z):
    """«4,3–5.8» → [((4,3),(4,5)), ((4,8),(4,8))] in Luthers Zählung; ganze Kapitel: Vers 1 bis zum letzten"""
    z = re.sub(r'(?<=\d)[a-f]', '', z); m = re.fullmatch(r'(\d+)(?:–(\d+))?', z)
    if m and k not in EIN: a, b = int(m[1]), int(m[2] or m[1]); return [((a, 1), (b, laenge(k, b)))]
    if ',' not in z: z = '1,' + z
    c = 0; o = []
    for t in z.split('.'):
        a, _, b = t.partition('–'); p = [int(q) for q in a.split(',')]; c = p[0] if len(p) > 1 else c; von = (c, p[-1])
        q = [int(x) for x in b.split(',')] if b else [von[1]]; c = q[0] if len(q) > 1 else c; o.append((von, (c, q[-1])))
    return o
@functools.lru_cache(None)
def ziel(k, z):
    """Stelle für Programme: «GEN.4.3-GEN.4.5 GEN.4.8» (King James); None, wenn es sie nicht gibt"""
    o = []
    for a, b in bereiche(k, z):
        x, y = usfm(k, *a), usfm(k, *b)
        if not x or not y or x > y: return None
        o.append(f'{k}.{x[0]}.{x[1]}' + (f'-{k}.{y[0]}.{y[1]}' if y != x else ''))
    return ' '.join(o)
def finde(t):
    """Alle Stellen in einem Text: (Anfang, Ende, Buch, Zahlen)"""
    p = 0
    while m := STELLE.search(t, p):
        k = WORT[m[1].replace(' ', ' ')]; yield m.start(), m.end(), k, m[2].replace(' bis ', '–'); p = m.end()
        while ',' in m[2] and (n := FOLGE.match(t, p)): yield n.start(2), n.end(2), k, n[2]; p = n.end()
        while ',' not in m[2] and k not in EIN and (n := UNDKAP.match(t, p)) and ziel(k, n[1] + (f'–{n[2]}' if n[2] else '')): yield n.start(1), n.end(), k, n[1] + (f'–{n[2]}' if n[2] else ''); p = n.end()   # «Psalm 109 und 137»
# ---- Links
VORHANDEN = set()   # Bücher, deren Text es auf der Website gibt; setzt website.py aus inhalte/bibeltext.json
def levelbible(b):
    """«GEN.1.31» → Ansicht des Verses, «GEN.1.26-GEN.1.31» → Lesen ab Vers 26, ab Vers 1 → das Kapitel. Gleich wie lb() in website/bibelstelle.js"""
    k, c, v = b.split(' ')[0].split('-')[0].split('.'); return f"https://levelbible.pages.dev/#/{k}/{c}" + (f'/{v}' if not re.search('[ -]', b) else f',{v}' if v != '1' else '')
def adresse(k, z):
    """Wohin der Link ohne Skript führt: Level Bible, bei Büchern, die dort noch fehlen, die Lutherbibel"""
    if k in VORHANDEN: return levelbible(ziel(k, z))
    return 'https://www.bibleserver.com/LUT/' + urllib.parse.quote(NAME[k].replace('. ', '.') + ('1,' if k in EIN and ',' not in z else '') + z.replace('–', '-'))
def teile(s):
    """Stelle aus inhalte/ → Buch und Zahlen, wie sie angeschrieben ist («1Kor 11,20–22.33–34» sagt mehr als usfm). Bei «Mk 3,20; Mk 3,31» die erste"""
    k, z = next((k, z) for *_, k, z in finde(s['text'])); b = ziel(k, z)
    assert b and k == s['usfm'][:3] and abs(int(b.split('.')[1]) - int(s['usfm'].split('.')[1])) <= 1, f'Link führt ins falsche Kapitel: {s}'
    return k, z
def marke(text, *P):
    """Was in <a …> steht: Ziel ohne Skript, Verse für das Fenster und dessen Titel, falls der Link anders heisst"""
    t = '; '.join(f'{NAME[k]} {z}' for k, z in P); return f'href="{h(adresse(*P[0]))}" data-b="{" ".join(ziel(*p) for p in P)}"' + (f' data-t="{h(t)}"' if text != t else '')
def fuer_js(t):
    """«Mk 4,38; Lk 8,24» → [[Text, Ziel, voller Name, Adresse der Lutherbibel, falls nötig]]"""
    F = list(finde(t)); assert '; '.join(t[a:b] for a, b, *_ in F) == t, t
    return [[t[a:b], ziel(k, z), f'{NAME[k]} {z}'] + ([] if k in VORHANDEN else [adresse(k, z)]) for a, b, k, z in F]
def ort(S): return '<!--st:' + ' '.join(s if isinstance(s, str) else s['usfm'] for s in S) + '-->'   # ab hier meinen «Vers 9» und «Kapitel 3» ohne Buch diese Stellen
RAUS = set('a button summary script style svg h1 label textarea select title'.split()); BLOCK = set('p li div section h2 h3 h4 ul ol td th tr blockquote figcaption details'.split())
STUECK = re.compile(r'<!--st:(.*?)-->|<(/?)([a-z][a-z0-9]*)\b([^>]*)>')
VERS = re.compile(r'\b(?:Verse?n?|Vers)[ \u00a0](\d+(?:–\d+)?(?:(?:, | und | bis | oder )\d+(?:–\d+)?)*)(?![\d,]*\d)'); KAPITEL = re.compile(r'\bKapiteln?[ \u00a0](\d+)(?:(?:–| bis )(\d+))?(?![\d,]*\d)')
NUR = re.compile(rf'(?<![\w,.–])({_Z})(?![\w%])'); PROTOKOLL = []   # Kurzformen ohne Buch, zum Nachlesen: python3 werkzeug/website.py --stellen
def _aus(S):
    o = {}
    for s in S:
        if len(s) == 3: o.setdefault((s, 0), set()); continue
        a, _, b = s.partition('-'); (k, c, v), (_, d, w) = a.split('.'), (b or a).split('.'); c, v, d, w = int(c), int(v), int(d), int(w)
        while (c, v) <= (d, w):
            x, y = luther(k, c, v); o.setdefault((k, x), set()).add(y); v += 1
            if v > BUCH[k]['verse'][c - 1]: c, v = c + 1, 1
    return o
def _kurz(art, m, S, letzt, nah):
    """Buch und Zahlen zu einer Kurzform. letzt: Buch und Kapitel der Stelle davor im Absatz, nah: sie steht im selben Satz. S: Stellen des Eintrags.
    Es gilt der Reihe nach: derselbe Satz, sonst die einzige passende Stelle des Eintrags, sonst derselbe Absatz. Ohne eindeutige Antwort None"""
    eins = lambda L: L[0] if len(set(L)) == 1 else None
    if art == 'kapitel': z = m[1] + (f'–{m[2]}' if m[2] else ''); k = letzt[0] if letzt else eins([k for k, _ in S]); return (k, z) if k and ziel(k, z) else None
    if art == 'nur': z = m[1]; c = int(z.split(',')[0]); v = {int(x) for x in re.findall(r'(?<=[,.–])\d+', z)}
    else: z = m[1].replace(' bis ', '–').replace(', ', '.').replace(' und ', '.').replace(' oder ', '.'); c = None; v = {int(x) for x in re.findall(r'\d+', z)}
    voll = lambda k, d: (k, z if c else f'{d},{z}')
    if letzt and nah and ziel(*voll(*letzt)): return voll(*letzt)
    da = [q for q, V in S.items() if c in (None, q[1]) and v <= V]; T = eins(da) or eins([q for q in S if c == q[1]]) or (None if da else letzt) or eins([(k, c or d or (1 if k in EIN else 0)) for k, d in S] if c is None else [(k, c) for k, _ in S])
    return voll(*T) if T and (c or T[1]) and ziel(*voll(*T)) else None
SATZ = re.compile(r'[.!?][»›“)]* +(?=[«‹(„]*[A-ZÄÖÜ])'); BEI = re.compile(r'\b(?:[Bb]ei|[Nn]ach|[Ii]n) (Matthäus|Markus|Lukas|Johannes)\b'); FREMDE = re.compile(r'(?:Makkabäer|Altertümer) $')
def verlinke(t):
    """Jede Bibelstelle im fertigen HTML wird ein Link; was schon Link, Knopf oder Titel ist, bleibt"""
    t = re.sub(r'<span class="nb">([^<]*)</span>', '\ue000\\1\ue001', t); o = []; p = 0; raus = None; tief = 0; S = {}; letzt = None
    def text(x):
        nonlocal letzt
        if raus: return x.replace('\ue000', '<span class="nb">').replace('\ue001', '</span>')
        x = re.sub('[\ue000\ue001]', '', x); F = []
        for a, b, k, z in finde(x):
            if ziel(k, z): F.append((a, b, k, z))
            else: PROTOKOLL.append((x[max(0, a - 60):a] + '[' + x[a:b] + ']' + x[b:b + 25], None, 'gibt es nicht'))
        for art, R in (('nur', NUR), ('vers', VERS), ('kapitel', KAPITEL)): F += [(m.start(), m.end(), art, m) for m in R.finditer(x) if not any(a < m.end() and m.start() < b for a, b, *_ in F) and not FREMDE.search(x[:m.start()])]
        for m in [f[3] for f in F if f[2] == 'kapitel']:   # «Kapitel 7 und 20»
            while m := UNDKAP.match(x, m.end()): F.append((m.start(1), m.end(), 'kapitel', m))
        u = ''; q = 0
        for a, b, k, z in sorted(F, key=lambda f: f[0]):
            if k in ('nur', 'vers', 'kapitel'):
                davor = x[max(q, 0):a]; bei = BEI.findall(SATZ.split(davor)[-1])
                e = _kurz(k, z, S, (WORT[bei[-1]], 0) if bei and k == 'nur' else letzt, bool(bei) or not SATZ.search(davor) and q > 0); PROTOKOLL.append((x[max(0, a - 60):a] + '[' + x[a:b] + ']' + x[b:b + 25], e and f'{e[0]} {e[1]}', 'Absatz' if letzt else 'Eintrag'))
                if not e: continue
                k, z = e
            letzt = (k, bereiche(k, z)[-1][1][0]); u += x[q:a] + f'<a class="bs{" nb" if b - a < 26 else ""}" {marke(x[a:b], (k, z))}>{x[a:b]}</a>'; q = b
        return u + x[q:]
    for m in STUECK.finditer(t):
        o.append(text(t[p:m.start()])); p = m.end()
        if m[1] is not None: S = _aus(m[1].split()); letzt = None; continue
        zu, name, rest = m[2], m[3], m[4]; leer = rest.endswith('/')
        if raus:
            if name == raus and not leer: tief += -1 if zu else 1; raus = raus if tief else None
        elif not zu and not leer and (name in RAUS or 'class="bibeltext"' in rest): raus, tief = name, 1
        if name in BLOCK and not raus: letzt = None
        o.append(m[0])
    o.append(text(t[p:])); o = [re.sub(r'href="bibel:([^"]+)"', lambda m: marke(None, *(f[2:] for f in finde(m[1]))), ''.join(o))]; return re.sub(r' ?<small></small>', '', ''.join(o))
