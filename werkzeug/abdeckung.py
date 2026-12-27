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
    V = menge(X); M = V | weiter(X); je = {}
    for k, c, _ in V: je[k, c] = je.get((k, c), 0) + 1
    return {'v': len(V), 'prozent': prozent(len(V), ALLE), 'kapitel': len(je), 'buecher': len({k for k, _ in je}), 'je': je, 'mit': prozent(len(M), ALLE), 'mitk': len({(k, c) for k, c, _ in M})}
def kaestchen(k, G): return ''.join(f'<i style="--p:{z}"></i>' if (z := zehntel(G['je'].get((k, c), 0), n)) else '<i></i>' for c, n in enumerate(BUCH[k]['verse'], 1))
def feld(G): return f'<div class="kap" role="img" aria-label="{G["kapitel"]} von {KAPITEL} Kapiteln der Bibel kommen im Leseplan vor">{"".join(kaestchen(k, G) for k in BUCH)}</div>'
def regler(R):
    s = ''; bis = max(r['alter'] for r in R); voll = len(menge([x for r in R for x in r['abschnitte']]))
    for a in range(bis + 1): s += f'<button type="button" data-a="{a}" aria-label="Bis Alter {a}" aria-pressed="{str(a == bis).lower()}" class="an" style="--h:{len(menge([x for r in R if r["alter"] <= a for x in r["abschnitte"]])) / voll:.3f}">{a}</button>'
    return f'<p class="vor">Tippe auf ein Alter: Die Stufen zeigen, wie viel bis dahin zusammenkommt.</p><div class="alter regler"><div class="stufen" role="group" aria-label="Bis zu welchem Alter">{s}</div></div>'
LUECKEN = json.loads((W / 'werkzeug/luecken.json').read_text(encoding='utf-8'))
def seite(R, G, NAME, GRUPPEN, band):
    ps = sum(k == 'PSA' for k, _ in G['je'])
    for l in LUECKEN:   # jede Angabe unter «Zum Weiterlesen» am Plan prüfen
        for f in l['fehlt']:
            k, b = f.split('.'); a, b = map(int, b.split('-')); da = [c for c in range(a, b + 1) if (k, c) in G['je']]
            assert not da, f'{f}: Kapitel {da} kommen doch vor'
        if l['titel'] == 'Die meisten Psalmen': l['text'] = f'{ps} von 150 Psalmen kommen vor, manche nur mit einigen Versen. Wer gern dabei bleibt, kann den Psalter auch einfach der Reihe nach lesen.'
    K = list(BUCH); b = ''; t = ''
    summe = lambda k: sum(n for (x, _), n in G['je'].items() if x == k)
    for _, name, von, bis in GRUPPEN:
        b += f'<h2>{name}</h2><ul>' + ''.join(f'<li data-b="{k}"><h3>{"Psalmen" if k == "PSA" else NAME[k]}<span>{prozent(summe(k), sum(BUCH[k]["verse"]))}</span></h3><div class="kap">{kaestchen(k, G)}</div></li>' for k in K[von:bis]) + '</ul>'
    for k in K: t += f'<tr data-b="{k}"><td>{"Psalmen" if k == "PSA" else NAME[k]}</td><td>{tausend(summe(k))}</td><td>{tausend(sum(BUCH[k]["verse"]))}</td><td>{sum(x == k for x, _ in G["je"])} von {len(BUCH[k]["verse"])}</td></tr>'
    daten = {'v': {k: x['verse'] for k, x in BUCH.items()}, 'n': {k: 'Psalm' if k == 'PSA' else NAME[k] for k in K}, 'a': [[r['alter'], x['id'], x['titel'], [s['usfm'] for s in x['stellen']], x['slug'], [m['stelle']['usfm'] for m in x.get('mehr', [])]] for r in R for x in r['abschnitte']]}
    luecken = ''.join(f'<div><h3>{h(l["titel"])}</h3><p>{h(l["text"])}</p></div>' for l in LUECKEN)
    return band(f'''<ul class="zahlen" aria-live="polite"><li><b id="z-p">{G['prozent']}</b><span id="z-v">{tausend(G['v'])} von {tausend(ALLE)} Versen</span></li><li><b id="z-k">{G['kapitel']}</b>von {tausend(KAPITEL)} Kapiteln</li><li><b id="z-b">{G['buecher']}</b>von {len(K)} Büchern</li></ul>
<div class="sicht nurjs" role="group" aria-label="Was gezählt wird" hidden><button type="button" data-s="plan" aria-pressed="true">Im Leseplan</button><button type="button" data-s="mehr" aria-pressed="false">Mit «Mehr dazu»</button><button type="button" data-s="gelesen" aria-pressed="false">Von uns abgehakt</button></div>
<p class="legende"><span><i></i>kommt nicht vor</span><span><i style="--p:4"></i>ein Teil der Verse</span><span><i style="--p:10"></i>ganzes Kapitel</span></p>
<div class="buecher" id="buecher">{b}</div>
<details class="tab"><summary>Als Tabelle</summary><div><table><thead><tr><th scope="col">Buch</th><th scope="col">Verse im Plan</th><th scope="col">Verse im Buch</th><th scope="col">Kapitel</th></tr></thead><tbody>{t}</tbody></table></div></details>
<script type="application/json" id="abdeckung">{json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script>''', 'minze') + band(f'<h2>Zum Weiterlesen</h2><p class="vor">Der Leseplan ist eine Auswahl. Diese Teile kommen darin nicht oder nur kurz vor.</p><div class="luecken">{luecken}</div>')
