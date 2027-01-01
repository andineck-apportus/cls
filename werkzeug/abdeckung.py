"""Welche Verse der Bibel der Leseplan abdeckt: Zahlen, Kapitelfeld und die Seite leseplan/abdeckung/."""
import json, pathlib
from html import escape as h
W = pathlib.Path(__file__).resolve().parent.parent
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); ALLE = sum(sum(b['verse']) for b in BUCH.values()); KAPITEL = sum(len(b['verse']) for b in BUCH.values())
def verse(u):
    a, _, b = u.partition('-'); (k, c, v), (_, d, w) = a.split('.'), (b or a).split('.'); c, v, d, w = int(c), int(v), int(d), int(w); o = set()
    while (c, v) <= (d, w):
        o.add((k, c, v)); v += 1
        if v > BUCH[k]['verse'][c - 1]: c, v = c + 1, 1
    return o
menge = lambda X: set().union(*(verse(s['usfm']) for x in X for s in x['stellen'])) if X else set()
prozent = lambda n, v: ('unter 1' if 0 < n / v < .01 else f'{100 * n / v:.0f}') + ' %'
tausend = lambda n: str(n) if n < 10000 else f'{n:,}'.replace(',', '’')
def zehntel(n, v): return 0 if not n else 10 if n == v else min(9, max(1, round(10 * n / v)))   # voll nur, wenn wirklich jeder Vers dabei ist
weiter = lambda X: set().union(*(verse(m['stelle']['usfm']) for x in X for m in x.get('mehr', []))) if X else set()   # Stellen unter «Mehr dazu»
def stand(X):
    '''lese = nur die Lesetexte; ohne Zusatz = Lesetexte und «Mehr dazu» zusammen'''
    V = menge(X); M = V | weiter(X); lese = {}; je = {}
    for k, c, _ in V: lese[k, c] = lese.get((k, c), 0) + 1
    for k, c, _ in M: je[k, c] = je.get((k, c), 0) + 1
    return {'v': len(M), 'prozent': prozent(len(M), ALLE), 'kapitel': len(je), 'buecher': len({k for k, _ in je}), 'je': je, 'lese': lese, 'lesep': prozent(len(V), ALLE)}
def kasten(p, m, n):
    '''--p: Zehntel aus den Lesetexten, --q: Zehntel mit «Mehr dazu»; ein kleiner Zuwachs bleibt als ein Zehntel sichtbar'''
    a, b = zehntel(p, n), zehntel(m, n); a = min(a, 9) if m > p else a; b = min(10, max(b, a + 1)) if m > p else a
    return f'<i style="--p:{a};--q:{b}"></i>' if b else '<i></i>'
def kaestchen(k, G): return ''.join(kasten(G['lese'].get((k, c), 0), G['je'].get((k, c), 0), n) for c, n in enumerate(BUCH[k]['verse'], 1))
LEGENDE = '<p class="legende"><span><i style="--p:10;--q:10"></i><span id="l-voll">Lesetext</span></span><span id="l-mehr"><i style="--p:0;--q:10"></i>Mehr dazu</span><span><i></i><span id="l-leer">kommt nicht vor</span></span></p>'
def feld(G): return f'<div><div class="kap" role="img" aria-label="{G["kapitel"]} von {KAPITEL} Kapiteln der Bibel kommen vor">{"".join(kaestchen(k, G) for k in BUCH)}</div>{LEGENDE}</div>'
def zahlen(G, ids=False):
    '''Bücher, Kapitel, Verse, immer in dieser Reihenfolge und gleich gebaut: Anteil gross, Zahl darunter. Ein Kapitel zählt, sobald ein Vers daraus vorkommt.'''
    Z = [('b', prozent(G['buecher'], len(BUCH)), G['buecher'] / len(BUCH), f'{G["buecher"]} von {len(BUCH)} Büchern'), ('k', prozent(G['kapitel'], KAPITEL), G['kapitel'] / KAPITEL, f'{G["kapitel"]} von {tausend(KAPITEL)} Kapiteln'), ('v', G['prozent'], G['v'] / ALLE, f'{tausend(G["v"])} von {tausend(ALLE)} Versen')]
    return f'<ul class="zahlen"{" aria-live=polite" if ids else ""}>' + ''.join(f'<li style="--a:{a:.3f}"><b{f" id=z-{k}p" if ids else ""}>{p}</b><span{f" id=z-{k}" if ids else ""}>{t}</span></li>' for k, p, a, t in Z) + '</ul>'
def kasten_text(G, r):
    '''Überschrift und Satz neben dem Feld, auf der Startseite und im Leseplan gleich'''
    assert G['buecher'] == len(BUCH), 'Die Überschrift sagt: aus jedem Buch etwas'
    return f'<div><h2>Aus jedem Buch etwas</h2>{zahlen(G)}<p>So viel kommt im Leseplan vor, von 0 bis 15 Jahren. Gezählt sind die 66 Bücher, die evangelische, katholische und orthodoxe Bibeln gemeinsam haben.</p><p>Jedes Kästchen ist ein Kapitel, gefüllt so weit, wie es vorkommt.</p><p class="knopfzeile"><a class="kn tanne" href="{r}abdeckung/">Alter und Bücher ansehen</a></p></div>'
def regler(R):
    s = ''; bis = max(r['alter'] for r in R); bei = lambda a: len(menge(X := [x for r in R if r['alter'] <= a for x in r['abschnitte']]) | weiter(X)); voll = bei(bis)
    for a in range(bis + 1): s += f'<button type="button" data-a="{a}" aria-label="Bis Alter {a}" aria-pressed="{str(a == bis).lower()}" class="an" style="--h:{bei(a) / voll:.3f}">{a}</button>'
    return f'<p class="vor">Tippe auf ein Alter: Die Stufen zeigen, wie viel bis dahin zusammenkommt.</p><div class="alter regler"><div class="stufen" role="group" aria-label="Bis zu welchem Alter">{s}</div></div>'
LUECKEN = json.loads((W / 'werkzeug/luecken.json').read_text(encoding='utf-8'))
def seite(R, G, NAME, GRUPPEN, band, buch):
    ps = sum(k == 'PSA' for k, _ in G['je'])
    for l in LUECKEN:   # jede Angabe unter «Zum Weiterlesen» am Plan prüfen
        for f in l['fehlt']:
            k, b = f.split('.'); a, b = map(int, b.split('-')); da = [c for c in range(a, b + 1) if (k, c) in G['lese']]
            assert not da, f'{f}: Kapitel {da} kommen doch vor'
        if l['titel'] == 'Die meisten Psalmen': l['text'] = f'{ps} von 150 Psalmen kommen vor, manche nur mit einigen Versen. Wer gern dabei bleibt, kann den Psalter auch einfach der Reihe nach lesen.'
    K = list(BUCH); b = ''; t = ''
    summe = lambda k: sum(n for (x, _), n in G['je'].items() if x == k)
    for _, name, von, bis in GRUPPEN:
        b += f'<h2>{name}</h2><ul>' + ''.join(f'<li data-b="{k}"><h3><a href="../../welt/buecher/#{buch[k]["slug"]}">{"Psalmen" if k == "PSA" else NAME[k]}</a><span>{prozent(summe(k), sum(BUCH[k]["verse"]))}</span></h3><div class="kap">{kaestchen(k, G)}</div></li>' for k in K[von:bis]) + '</ul>'
    for k in K: t += f'<tr data-b="{k}"><td>{"Psalmen" if k == "PSA" else NAME[k]}</td><td>{tausend(summe(k))}</td><td>{tausend(sum(BUCH[k]["verse"]))}</td><td>{sum(x == k for x, _ in G["je"])} von {len(BUCH[k]["verse"])}</td></tr>'
    daten = {'v': {k: x['verse'] for k, x in BUCH.items()}, 'n': {k: 'Psalm' if k == 'PSA' else NAME[k] for k in K}, 'a': [[r['alter'], x['id'], x['titel'], [s['usfm'] for s in x['stellen']], x['slug'], [m['stelle']['usfm'] for m in x.get('mehr', [])]] for r in R for x in r['abschnitte']]}
    luecken = ''.join(f'<div><h3>{h(l["titel"])}</h3><p>{h(l["text"])}</p></div>' for l in LUECKEN)
    ganz = [k for k in K if summe(k) == sum(BUCH[k]['verse'])]; T = lambda S: (sum(k in S for k, _ in G['je']), sum(len(BUCH[k]['verse']) for k in S)); (a, av), (n, nv) = T(K[:39]), T(K[39:])
    dicht = f'<h2>Ganz dabei</h2><p class="vor">{len(ganz)} Bücher kommen Vers für Vers vor: {", ".join(NAME[k] for k in ganz[:-1])} und {NAME[ganz[-1]]}. Vom Neuen Testament sind {n} von {nv} Kapiteln dabei, vom Alten {a} von {av}.</p>'
    return band(f'''{zahlen(G, True)}<p class="fein" style="margin-bottom:22px">Gezählt sind die 66 Bücher, die evangelische, katholische und orthodoxe Bibeln gemeinsam haben.</p>
<div class="sicht nurjs" role="group" aria-label="Was gezählt wird" hidden><button type="button" data-s="mehr" aria-pressed="true">Mit «Mehr dazu»</button><button type="button" data-s="plan" aria-pressed="false">Nur die Lesetexte</button><button type="button" data-s="gelesen" aria-pressed="false">Das haben wir schon gelesen</button></div>
<p class="vor nurjs" id="z-s" aria-live="polite" hidden></p>
{LEGENDE}
<div class="buecher" id="buecher">{b}</div>
<details class="tab"><summary>Als Tabelle</summary><div><table><thead><tr><th scope="col">Buch</th><th scope="col">Verse, die vorkommen</th><th scope="col">Verse im Buch</th><th scope="col">Kapitel</th></tr></thead><tbody>{t}</tbody></table></div></details>
<script type="application/json" id="abdeckung">{json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script>''', 'minze') + band(f'{dicht}<h2 class="ab">Zum Weiterlesen</h2><p class="vor">Der Leseplan ist eine Auswahl. Diese Teile kommen darin nicht oder nur mit wenigen Versen vor.</p><div class="luecken">{luecken}</div>')
