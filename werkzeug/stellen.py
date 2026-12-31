"""Bibelstellen: erkennen, umrechnen, anschreiben. Eine Stelle ist überall ein Link und öffnet den Text (docs/BIBELSTELLEN.md).
Programme zählen wie Level Bible (King-James-Zählung, `usfm`), Menschen lesen die Zählung der Lutherbibel. luther() und usfm() rechnen um."""
import functools, json, pathlib, re, urllib.parse
from html import escape as h
import levelbible as LB
W = pathlib.Path(__file__).resolve().parent.parent
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); CODE = list(BUCH)
NAME = dict(zip(CODE, '1. Mose|2. Mose|3. Mose|4. Mose|5. Mose|Josua|Richter|Rut|1. Samuel|2. Samuel|1. Könige|2. Könige|1. Chronik|2. Chronik|Esra|Nehemia|Ester|Hiob|Psalm|Sprüche|Prediger|Hoheslied|Jesaja|Jeremia|Klagelieder|Hesekiel|Daniel|Hosea|Joel|Amos|Obadja|Jona|Micha|Nahum|Habakuk|Zefanja|Haggai|Sacharja|Maleachi|Matthäus|Markus|Lukas|Johannes|Apostelgeschichte|Römer|1. Korinther|2. Korinther|Galater|Epheser|Philipper|Kolosser|1. Thessalonicher|2. Thessalonicher|1. Timotheus|2. Timotheus|Titus|Philemon|Hebräer|Jakobus|1. Petrus|2. Petrus|1. Johannes|2. Johannes|3. Johannes|Judas|Offenbarung'.split('|')))
# Wo Luther anders zählt, sagt Level Bible (numbering.json): je Vers dort der Vers bei Luther und zurück; zurück können es zwei Verse sein (2Kor 13,12)
_v = lambda t: tuple(map(int, t.split('.'))); ZAEHLUNG = LB.hole('numbering.json')['books']
HIN = {(k, *_v(a)): _v(b) for k, x in ZAEHLUNG.items() for a, b in x['to_shown'].items()}; ZURUECK = {(k, *_v(b)): (_v(a[0]), _v(a[1])) for k, x in ZAEHLUNG.items() for b, a in x['to_internal'].items()}
def luther(k, c, v): return HIN.get((k, c, v), (c, v))
def laenge(k, c):
    """Letzter Vers des Kapitels, wie Luther zählt. Offb 12,18 zählt nicht: In Level Bible ist er der Anfang von 13,1"""
    n = ZAEHLUNG.get(k, {}).get('shown_verses') or BUCH[k]['verse']; v = n[c - 1] if c <= len(n) else 0
    while v and luther(k, *usfm(k, c, v)[1]) != (c, v): v -= 1
    return v
def usfm(k, c, v):
    """Vers in Luthers Zählung → erster und letzter Vers in der King-James-Zählung, oder None, wenn es ihn nicht gibt"""
    if (k, c, v) in ZURUECK: return ZURUECK[k, c, v]
    if (k, c, v) in HIN or not 1 <= c <= len(BUCH[k]['verse']) or not 1 <= v <= BUCH[k]['verse'][c - 1]:
        return ((c, 1), (c, 1)) if k == 'PSA' and (k, c, v) in HIN and v <= 2 else None   # Überschrift eines Psalms
    return (c, v), (c, v)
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
        if not x or not y or x[0] > y[1]: return None
        x, y = x[0], y[1]; o.append(f'{k}.{x[0]}.{x[1]}' + (f'-{k}.{y[0]}.{y[1]}' if y != x else ''))
    return ' '.join(o)
def finde(t):
    """Alle Stellen in einem Text: (Anfang, Ende, Buch, Zahlen)"""
    p = 0
    while m := STELLE.search(t, p):
        k = WORT[m[1].replace(' ', ' ')]; yield m.start(), m.end(), k, m[2].replace(' bis ', '–'); p = m.end()
        while ',' in m[2] and (n := FOLGE.match(t, p)): yield n.start(2), n.end(2), k, n[2]; p = n.end()
        while ',' not in m[2] and k not in EIN and (n := UNDKAP.match(t, p)) and ziel(k, n[1] + (f'–{n[2]}' if n[2] else '')): yield n.start(1), n.end(), k, n[1] + (f'–{n[2]}' if n[2] else ''); p = n.end()   # «Psalm 109 und 137»
# ---- Links
VORHANDEN = set()   # Bücher, deren Text es auf der Website gibt; setzt website.py
def levelbible(b):
    """«GEN.1.31» → Ansicht des Verses, «GEN.1.26-GEN.1.31» → Lesen ab Vers 26, ab Vers 1 → das Kapitel. Gleich verlinkt das Fenster von Level Bible"""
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
def marke(*P):
    """Was in <a …> steht: Ziel ohne Skript, dazu für das Fenster die Verse und der Titel"""
    t = '; '.join(f'{NAME[k]} {z}' for k, z in P); return f'href="{h(adresse(*P[0]))}" data-b="{" ".join(ziel(*p) for p in P)}" data-t="{h(t)}"'
def fuer_js(t):
    """«Mk 4,38; Lk 8,24» → [[Text, Ziel, voller Name, Adresse]] für stellen() in website/skript.js"""
    F = list(finde(t)); assert '; '.join(t[a:b] for a, b, *_ in F) == t, t
    return [[t[a:b], ziel(k, z), f'{NAME[k]} {z}', adresse(k, z)] for a, b, k, z in F]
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
            letzt = (k, bereiche(k, z)[-1][1][0]); u += x[q:a] + f'<a class="bs{" nb" if b - a < 26 else ""}" {marke((k, z))}>{x[a:b]}</a>'; q = b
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
    o.append(text(t[p:])); o = [re.sub(r'href="bibel:([^"]+)"', lambda m: marke(*(f[2:] for f in finde(m[1]))), ''.join(o))]; return re.sub(r' ?<small></small>', '', ''.join(o))
