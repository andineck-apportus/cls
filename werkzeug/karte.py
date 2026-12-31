"""Zeichnet Karten, den Jahreskreis der Feste und den Bogen vom Alten zum Neuen Testament als SVG. Aufgerufen von werkzeug/sammlungen.py"""
import json, math, pathlib
from html import escape as h
G = json.loads((pathlib.Path(__file__).with_name('karte-grund.json')).read_text(encoding='utf-8')); B = 400   # Breite in Einheiten
GEWAESSER = [('Mittelmeer', 34.3, 32.55), ('See Gennesaret', 35.59, 32.82), ('Totes Meer', 35.48, 31.45)]; WEIT = [('Mittelmeer', 18.5, 34.6), ('Schwarzes Meer', 34.5, 43.2), ('Rotes Meer', 36.8, 25.6)]
SAHARA = [[(-13, 27.7), (33.9, 27.2), (35.5, 24), (37.2, 21), (37.4, 18.6), (39.4, 15.6), (43.2, 12.4), (43.2, 5), (-8, 5), (-13, 9), (-17.4, 14.7), (-16.3, 19), (-17, 21)],
          [(38, 45.5), (38, 60), (56, 60), (56, 45.5), (53, 46.5), (49, 46), (47, 44.6)]]   # südlich von Algerien, Libyen und Ägypten und in Russland fehlen Länder in den Daten: hier von Hand grob ergänzt
class Rahmen:
    """Ausschnitt in Grad, flächentreu genug für kleine Karten: Länge mit dem Kosinus der mittleren Breite gestaucht"""
    def __init__(s, w, o, u, n): s.w, s.o, s.u, s.n = w, o, u, n; s.k = math.cos(math.radians((u + n) / 2)); s.m = B / ((o - w) * s.k); s.h = round((n - u) * s.m)
    def xy(s, l, b): return (l - s.w) * s.k * s.m, (s.n - b) * s.m
def rahmen(P, rand=.16, spanne=1.15, hoch=(.78, 1.3)):
    """Ausschnitt um die Punkte (Länge, Breite), mit Rand und einem Seitenverhältnis, das am Smartphone gut liegt"""
    w, o, u, n = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); k = math.cos(math.radians((u + n) / 2))
    x, y = max((o - w) * k * (1 + 2 * rand), spanne), max((n - u) * (1 + 2 * rand), spanne); y = max(y, x * hoch[0]); x = max(x, y / hoch[1]); mx, my = (w + o) / 2, (u + n) / 2
    return Rahmen(mx - x / k / 2, mx + x / k / 2, my - y / 2, my + y / 2)
def schneide(P, r):
    """Fläche auf den Ausschnitt schneiden (Sutherland-Hodgman), mit etwas Überstand"""
    e = (r.o - r.w) * .04
    for a, g, gr in ((0, r.w - e, 1), (0, r.o + e, -1), (1, r.u - e, 1), (1, r.n + e, -1)):
        aus = []; drin = lambda p: (p[a] - g) * gr >= 0
        for i, q in enumerate(P):
            p = P[i - 1]
            if drin(p) != drin(q): t = (g - p[a]) / (q[a] - p[a]); aus.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            if drin(q): aus.append(q)
        P = aus
        if not P: return P
    return P
def weg(P, r, zu=True):
    o = []; vor = None
    for l, b in P:
        x, y = r.xy(l, b); q = (round(x, 1), round(y, 1))
        if vor is None or abs(q[0] - vor[0]) + abs(q[1] - vor[1]) >= 1.2: o.append(f'{q[0]:g} {q[1]:g}'); vor = q
    return 'M' + 'L'.join(o) + ('z' if zu else '') if len(o) > (2 if zu else 1) else ''
OSTEN = Rahmen(44, 54, 22.5, 45)   # Persien steht nur in den feinen Daten
def grund(r):
    westen = r.w < 8 or r.n > 46 or r.o > 54; land = G['westen'] + [q for p in G['land'] if (q := schneide([tuple(x) for x in p], OSTEN))] + SAHARA if westen else G['land']   # der feine Ausschnitt reicht von 8 bis 54 Grad Ost und bis 46 Grad Nord
    f = ''.join(weg(q, r) for p in land if (q := schneide([tuple(x) for x in p], r)))
    s = ''.join(weg(q, r) for p in G['seen'] if (q := schneide([tuple(x) for x in p], r)))
    drin = lambda p: r.w - .5 < p[0] < r.o + .5 and r.u - .5 < p[1] < r.n + .5
    fl = '' if westen else ''.join(weg([x for x in p if drin(x)], r, False) for p in G['fluesse'])
    return f'<rect class="meer" width="{B}" height="{r.h}"/><path class="land{" naht" if westen else ""}" d="{f}"/>' + (f'<path class="fluss" d="{fl}"/>' if fl else '') + (f'<path class="see" d="{s}"/>' if s else '')
ENG = lambda t, g: sum(.33 if c in 'iljtfrI1.,·- ' else .86 if c in 'mwMWÄÖ' else .57 for c in t) * g
def namen(P, r, g=14.5, linien=(), fest=()):
    """Beschriftung: jeder Name sucht einen freien Platz nahe bei seinem Punkt. P = [(x, y, Text)], Ergebnis = [(tx, ty, Anker, Strich)]"""
    def kasten(x, y, t, a): b = ENG(t, g); l = x if a == 'start' else x - b if a == 'end' else x - b / 2; return l - 2, y - g * .82, l + b + 2, y + g * .26
    def quer(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    punkte = [(x - 5, y - 5, x + 5, y + 5) for x, y, _ in P]; proben = [(x1 + (x2 - x1) * t / 12, y1 + (y2 - y1) * t / 12) for x1, y1, x2, y2 in linien for t in range(1, 12)]
    def plaetze(x, y):
        for d in (9, 17, 27, 40, 56, 74):
            for w in range(0, 360, 20):
                c, s = math.cos(math.radians(w)), math.sin(math.radians(w)); yield x + d * c, y + d * s + g * .3, 'start' if c > .3 else 'end' if c < -.3 else 'middle', d
    wahl = [None] * len(P); reihe = sorted(range(len(P)), key=lambda i: sum(math.dist(P[i][:2], q[:2]) < 60 for q in P), reverse=True)
    def platz(i):   # was sich in den vier Durchgängen nicht ändert, einmal rechnen
        x, y, t = P[i]
        for tx, ty, a, d in plaetze(x, y):
            k = kasten(tx, ty, t, a); aus = max(0, 4 - k[0]) + max(0, k[2] - B + 4) + max(0, 4 - k[1]) + max(0, k[3] - r.h + 4)
            yield tx, ty, a, d, k, aus, sum(quer(k, f) for f in fest), sum(quer(k, p) for p in punkte), sum(k[0] < px < k[2] and k[1] < py < k[3] for px, py in proben)
    orte = [list(platz(i)) for i in range(len(P))]
    for lauf in range(4):
        for i in reihe:
            x, y, t = P[i]; best = None; belegt = [w[4] for j, w in enumerate(wahl) if w and j != i]
            for tx, ty, a, d, k, aus, auf_fest, auf_punkt, auf_linie in orte[i]:
                if best and aus * 60 + d * .9 > best[0] + 1: continue
                andere = sum(quer(k, w) for w in belegt) + auf_fest
                # Striche sollen sich nicht kreuzen und nicht durch fremde Namen laufen
                strich = sum(k2[0] < x + (tx - x) * s < k2[2] and k2[1] < y + (ty - y) * s < k2[3] for k2 in belegt for s in (.3, .6, .9)) if d > 9 else 0
                kosten = aus * 60 + andere * 9 + auf_punkt * 3 + auf_linie * 3 + d * .9 + strich * 40 + (0 if a == 'start' else 1.5)
                if best is None or kosten < best[0]: best = (kosten, tx, ty, a, k, d)
            wahl[i] = best[1:4] + (best[5], best[4])
    return wahl
def schrift(P, W, g, klasse='name'):
    o = ''
    for (x, y, t, *n), (tx, ty, a, d, k) in zip(P, W):
        if d > 12: nx, ny = min(max(x, k[0] + 3), k[2] - 3), min(max(y, k[1] + 2), k[3] - 2); o += f'<path class="strich" d="M{x:.1f} {y:.1f}L{nx:.1f} {ny:.1f}"/>'
        nr, _, rest = t.partition(' ') if n else ('', '', t)
        o += f'<text class="{klasse}" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{a}"{n[0] if n else ""}>' + (f'<tspan class="nr">{nr}</tspan> ' if n else '') + f'{h(rest)}</text>'
    return o
def imland(S):
    """Weite Wege, die auch im Land viele Stationen haben, brauchen zwei Karten: Nummern der Stationen im Land, sonst leer"""
    L = [s['laenge'] for s in S]; N = {i for i, s in enumerate(S, 1) if 34 < s['laenge'] < 36.6 and 30.8 < s['breite'] < 33.7}
    return N if max(max(L) - min(L), max(s["breite"] for s in S) - min(s["breite"] for s in S)) > 4 and len({S[i - 1]['ort'] for i in N}) >= 4 else set()
def reihen(N):
    """{3, 4, 5, 9} -> «3–5·9»"""
    o = []
    for i in sorted(N):
        if o and o[-1][1] == i - 1: o[-1][1] = i
        else: o.append([i, i])
    return '·'.join(str(a) if a == b else f'{a}{"–" if b > a + 1 else "·"}{b}' for a, b in o)
def karte(S, titel, reise=True, r=None, g=14.5, lage=True, beine=None, nur=None, still=(), haufen='Kanaan'):
    """S = [{ort, breite, laenge}] in Reihenfolge. Gleicher Ort mehrmals: ein Punkt mit allen Nummern. beine = [(von, nach)], sonst der Reihe nach.
    nur = Nummern, die auf diesem Ausschnitt stehen; still = Nummern ohne eigenen Namen, sie stehen zusammen unter «haufen»"""
    nur = nur or set(range(1, len(S) + 1)); da = [s for i, s in enumerate(S, 1) if i in nur]
    r = r or rahmen([(s['laenge'], s['breite']) for s in da], spanne=.7); orte = {}; art = {(s['laenge'], s['breite']): s.get('art') for s in da}
    for i, s in enumerate(S, 1):
        if i in nur: orte.setdefault((s['laenge'], s['breite']), []).append((i, s['ort']))
    P = []
    for (l, b), z in orte.items():
        x, y = r.xy(l, b); name = ' / '.join(dict.fromkeys(o for _, o in z)); nr = '·'.join(str(i) for i, _ in z)
        P.append((x, y, f'{nr} {name}' if reise else name, *([f' data-n="{",".join(str(i) for i, _ in z)}"'] if reise else [])))
    farbe = [f' a{art[k]}' if art[k] else '' for k in orte]
    Q = [r.xy(s['laenge'], s['breite']) for s in S]; bein = ''; L = []
    if reise:
        for v, i in (beine if beine is not None else [(i, i + 1) for i in range(1, len(Q))]):
            (x1, y1), (x2, y2) = Q[v - 1], Q[i - 1]
            if (x1, y1) == (x2, y2) or not {v, i} & nur: continue
            mx, my = (x1 + x2) / 2 - (y2 - y1) * .13, (y1 + y2) / 2 + (x2 - x1) * .13; bein += f'<path class="bein" data-n="{i}" pathLength="1" d="M{x1:.1f} {y1:.1f}Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"/>'; L += [(x1, y1, (x1 + 2 * mx + x2) / 4, (y1 + 2 * my + y2) / 4), ((x1 + 2 * mx + x2) / 4, (y1 + 2 * my + y2) / 4, x2, y2)]
    breit = r.o - r.w; wasser = [(n, *r.xy(l, b)) for n, l, b in (WEIT if breit > 7 else GEWAESSER) if r.w < l < r.o and r.u < b < r.n and (breit > 7 or n == 'Mittelmeer' or r.m > 120)]
    N = [p for p, z in zip(P, orte.values()) if not {i for i, _ in z} & set(still)]
    if still: X = [p for p in P if p not in N]; N.append((sum(p[0] for p in X) / len(X), sum(p[1] for p in X) / len(X), f'{reihen(still)} {haufen}', f' data-n="{",".join(map(str, sorted(still)))}"'))
    W = namen([p[:3] for p in N], r, g, L); belegt = [w[4] for w in W] + [(x - 6, y - 6, x + 6, y + 6) for x, y in Q]
    linie = [(x1 + (x2 - x1) * t / 20 - 2, y1 + (y2 - y1) * t / 20 - 2, x1 + (x2 - x1) * t / 20 + 2, y1 + (y2 - y1) * t / 20 + 2) for x1, y1, x2, y2 in L for t in range(21)]
    ws = ''
    for n, x, y in wasser:
        b = ENG(n, 12)
        for dx, dy in ((0, 0), (b / 2 + 14, 0), (-b / 2 - 14, 0), (0, 40), (0, -40), (0, 90), (0, -90)):
            if dx and n == 'Mittelmeer' or dy and n != 'Mittelmeer': continue
            a = min(max(x + dx, b / 2 + 6), B - b / 2 - 6); k = (a - b / 2, y + dy - 10, a + b / 2, y + dy + 4)
            if k[1] > 0 and k[3] < r.h and not any(min(k[2], q[2]) > max(k[0], q[0]) and min(k[3], q[3]) > max(k[1], q[1]) for q in belegt + linie): ws += f'<text class="wasser" x="{a:.0f}" y="{y + dy:.0f}" text-anchor="middle">{n}</text>'; belegt.append(k); break
    punkte = ''.join(f'<circle class="ort{f}" cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="4.6"{p[3] if reise else ""}/>' for p, f in zip(P, farbe))
    klein = ''
    if lage and breit < 1.45:   # kleines Bild des ganzen Landes: Wo liegt der Ausschnitt?
        R = Rahmen(34, 36.3, 31, 33.5); f = 62 / B; (a, b), (c, d) = R.xy(r.w, r.n), R.xy(r.o, r.u); hh = R.h * f
        ecken = [(8, 8), (B - 70, 8), (8, r.h - hh - 8), (B - 70, r.h - hh - 8)]; ex, ey = min(ecken, key=lambda e: sum(max(0, min(e[0] + 66, q[2]) - max(e[0] - 4, q[0])) * max(0, min(e[1] + hh + 4, q[3]) - max(e[1] - 4, q[1])) for q in belegt))
        klein = f'<g class="lage" transform="translate({ex:.0f} {ey:.0f}) scale({f:.4f})"><g>{grund(R)}</g><rect class="rand" width="{B}" height="{R.h}"/><rect class="hier" x="{a:.0f}" y="{b:.0f}" width="{c - a:.0f}" height="{d - b:.0f}"/></g>'
    return f'<svg class="lk" viewBox="0 0 {B} {r.h}" role="img" aria-label="{h(titel)}"><g>{grund(r)}</g>{ws}{bein}{klein}{punkte}{schrift(N, W, g)}</svg>'
def kleinkarte(S, r=None, reise=True):
    """Ohne Schrift, für die Bildkarten"""
    r = r or rahmen([(s['laenge'], s['breite']) for s in S], .2, hoch=(.5, .5)); Q = [r.xy(s['laenge'], s['breite']) for s in S]
    return f'<svg class="lk mini" viewBox="0 0 {B} {r.h}" aria-hidden="true"><g>{grund(r)}</g>' + (f'<path class="bein" d="M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in Q) + '"/>' if reise else '') + ''.join(f'<circle class="ort" cx="{x:.0f}" cy="{y:.0f}" r="8"/>' for x, y in dict.fromkeys((round(a, 1), round(b, 1)) for a, b in Q)) + '</svg>'
MONATE = ['März/April', 'April/Mai', 'Mai/Juni', 'Juni/Juli', 'Juli/August', 'August/Sept.', 'Sept./Oktober', 'Okt./November', 'Nov./Dezember', 'Dez./Januar', 'Januar/Febr.', 'Febr./März']
def jahr(F, schrift_an=True):
    """Der Jahreskreis: zwölf Monate im Uhrzeigersinn, der erste beginnt oben. F = [(Kennung, Name, Monat, Tag, Dauer)]"""
    M = 200; p = lambda w, r: (M + r * math.sin(math.radians(w)), M - r * math.cos(math.radians(w)))
    def bogen(a, b, r): (x1, y1), (x2, y2) = p(a, r), p(b, r); return f'M{x1:.1f} {y1:.1f}A{r} {r} 0 {int(b - a > 180)} 1 {x2:.1f} {y2:.1f}'
    o = ''.join(f'<path class="monat{" g" if i % 2 else ""}" d="{bogen(i * 30, i * 30 + 30, 104)}"/>' for i in range(12))
    if schrift_an: o += ''.join(f'<text class="mt" x="{p(i * 30 + 15, 80)[0]:.1f}" y="{p(i * 30 + 15, 80)[1] + 5:.1f}" text-anchor="middle">{i + 1}</text>' for i in range(12))
    P = []
    for k, n, m, t, d in F:
        w = (m - 1) * 30 + t - .5; P.append((*p(w + (d - 1) / 2, 104), n)); o += f'<path class="fest" d="{bogen(w - 1, w + d, 104)}"/>'
    if schrift_an:
        for i, t in ((0, 'Frühling'), (3, 'Sommer'), (6, 'Herbst'), (9, 'Winter')): x, y = p(i * 30 + 45, 48); o += f'<text class="zeit" x="{x:.0f}" y="{y + 4:.0f}" text-anchor="middle">{t}</text>'
        r = type('R', (), {'h': B}); W = []
        for (x, y, n), (_, _, m, t, d) in zip(P, F):
            w = (m - 1) * 30 + t - .5 + (d - 1) / 2; W.append((x, y, n, w))
        # Namen aussen am Kreis, untereinander mit genug Abstand
        for seite in (1, -1):
            S = sorted((q for q in W if (math.sin(math.radians(q[3])) >= 0) == (seite > 0)), key=lambda q: q[1]); ys = []
            for x, y, n, w in S: ys.append(max(p(w, 142)[1], ys[-1] + 21 if ys else 16))
            if ys and ys[-1] > 390:
                ys[-1] = 390
                for i in range(len(ys) - 2, -1, -1): ys[i] = min(ys[i], ys[i + 1] - 21)
            for (x, y, n, w), yy in zip(S, ys):
                dx = math.sqrt(max(0, 128 ** 2 - (yy - M) ** 2)); tx = M + seite * max(dx, 34 if abs(yy - M) > 118 else dx); tx = min(tx, B - ENG(n, 14.5) - 6) if seite > 0 else max(tx, ENG(n, 14.5) + 6)
                o += f'<path class="strich" d="M{x:.1f} {y:.1f}L{tx - seite * 3:.1f} {yy - 4:.1f}"/><text class="name" x="{tx:.1f}" y="{yy:.1f}" text-anchor="{"start" if seite > 0 else "end"}">{h(n)}</text>'
    return f'<svg class="jahr{"" if schrift_an else " mini"}" viewBox="{"0 40 400 356" if schrift_an else "0 100 400 200"}" {"role=img aria-label=" + chr(34) + "Die Feste im Jahreskreis" + chr(34) if schrift_an else "aria-hidden=true"}>{o}</svg>'
KURZTEIL = {'mose': '1.–5. Mose', 'geschichte': 'Josua–Ester', 'weisheit': 'Psalmen & Co.', 'propheten': 'Propheten', 'evangelien': 'Evangelien', 'briefe': 'Apg, Briefe, Offb'}
def boegen(P, TEILE, KAP, mini=False):
    """P = [(Teil, Buch, Kapitel, Buch, Kapitel)]; links das Alte, rechts das Neue Testament, jeder Bogen verbindet zwei Kapitel"""
    K = list(KAP); anf = {}; x = 0
    at = sum(KAP[k] for k in K[:39]); nt = sum(KAP[k] for k in K[39:]); L = 560 / at; N = 400 / nt
    for i, k in enumerate(K): anf[k] = (x, L if i < 39 else N); x += KAP[k] * (L if i < 39 else N) + (40 if i == 38 else 0)
    o = ''; y = 392 if not mini else 392
    for t, a, c, b, d in P:
        x1, x2 = anf[a][0] + (c - .5) * anf[a][1], anf[b][0] + (d - .5) * anf[b][1]; m = (x1 + x2) / 2; o += f'<path class="bo" data-g="{t}" d="M{x1:.0f} {y}C{x1:.0f} {y - (x2 - x1) * .52:.0f} {x2:.0f} {y - (x2 - x1) * .52:.0f} {x2:.0f} {y}"/>'
    s = ''
    for i, (k, name, von, bis) in enumerate(TEILE):
        a = anf[K[von]][0]; e = anf[K[bis - 1]][0] + KAP[K[bis - 1]] * anf[K[bis - 1]][1]; s += f'<rect class="teil{" g" if i % 2 else ""}" data-g="{k}" x="{a:.0f}" y="{y}" width="{e - a - 3:.0f}" height="14" rx="3"/>' + ('' if mini else f'<text class="bt" x="{(a + e) / 2:.0f}" y="{y + 38}" text-anchor="middle">{h(KURZTEIL[k])}</text>')
    return f'<svg class="bogen{" mini" if mini else ""}" viewBox="0 {"-90 1000 500" if mini else "-6 1000 446"}" {"aria-hidden=true" if mini else "role=img aria-label=" + chr(34) + f"{len(P)} Bögen verbinden Kapitel des Alten mit Kapiteln des Neuen Testaments" + chr(34)}>{o}{s}</svg>'
