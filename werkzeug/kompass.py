"""Wann, wo, wer, welches Buch? Verbindet den Leseplan mit dem Zeitstrahl, den Karten, den Personen und den 66 Büchern, in beide Richtungen.
Dazu die Seiten welt/zeit/ und welt/buecher/. Aufgerufen von werkzeug/sammlungen.py und werkzeug/plan.py"""
import json, re
from html import escape as h
import plan as PL
EVANGELISTEN = {'Matthäus', 'Markus', 'Lukas', 'Johannes'}   # im Leseplan sind mit dem Namen meist die Bücher gemeint
RUFNAME = {'Simon Petrus': 'Petrus', 'Pontius Pilatus': 'Pilatus', 'Porzius Festus': 'Festus', 'Klaudius Lysias': 'Lysias'}   # so heissen sie im Leseplan
SCHRITTE = ('ur', 'vaeter', 'auszug', 'richter', 'koenige', 'zwei', 'exil', 'rueckkehr', 'zwischen', 'jesus', 'gemeinden')
GRUPPE = {'Urzeit': 'ur', 'Väter': 'vaeter', 'Auszug': 'auszug', 'Landnahme': 'richter', 'Richterzeit': 'richter', 'Samuel und Saul': 'koenige', 'David': 'koenige', 'Salomo': 'koenige', 'Geteiltes Reich': 'zwei', 'Juda allein': 'zwei', 'Exil': 'exil', 'Rückkehr': 'rueckkehr',
          'Geburt Jesu': 'jesus', 'Jesus unterwegs': 'jesus', 'Die Zwölf': 'jesus', 'Kreuz und Ostern': 'jesus', 'Erste Gemeinden': 'gemeinden', 'Mit Paulus': 'gemeinden', 'In den Briefen': 'gemeinden'}   # Zeit einer Person -> Schritt
JAHRE = {'koenige': 120, 'zwei': 344, 'exil': 48, 'rueckkehr': 138, 'zwischen': 395, 'jesus': 35, 'gemeinden': 70}   # Dauer für die Zeitleiste; die ersten vier lassen sich nicht datieren
GANZ = {**dict.fromkeys(('EXO', 'LEV', 'NUM', 'DEU'), 'auszug'), **dict.fromkeys(('JOS', 'JDG', 'RUT'), 'richter'), **dict.fromkeys(('1SA', '2SA'), 'koenige'), **dict.fromkeys(('HOS', 'AMO', 'JON', 'MIC', 'NAM', 'HAB', 'ZEP'), 'zwei'),
        **dict.fromkeys(('LAM', 'EZK', 'DAN', 'OBA'), 'exil'), **dict.fromkeys(('EZR', 'NEH', 'EST', 'HAG', 'ZEC', 'MAL'), 'rueckkehr'), **dict.fromkeys(('MAT', 'MRK', 'LUK', 'JHN'), 'jesus'), **dict.fromkeys(('JOB', 'PSA', 'PRO', 'ECC', 'SNG', 'JOL'))}
def schritt(k, c):
    """Zu welchem Schritt ein Kapitel gehört. None, wo die Bibel keine Zeit nennt oder die Zeit verschieden gesehen wird (Jesaja 40–66)"""
    if k in GANZ: return GANZ[k]
    if k == 'GEN': return 'ur' if c < 12 else 'vaeter'
    if k == '1KI': return 'koenige' if c < 12 else 'zwei'
    if k == '2KI': return 'zwei' if c < 25 else 'exil'
    if k == '1CH': return 'koenige' if c > 9 else None
    if k == '2CH': return 'koenige' if c < 10 else 'zwei'
    if k == 'ISA': return 'zwei' if c < 40 else None
    if k == 'JER': return 'exil' if c == 29 or 40 <= c <= 44 or c == 52 else 'zwei'
    return 'gemeinden'   # Apostelgeschichte, Briefe, Offenbarung
TUEREN = [('Etwas Kurzes', [('JON', 'Ein Prophet läuft davon. Vier Kapitel.'), ('RUT', 'Eine Familiengeschichte. Vier Kapitel.')]), ('Wer ist Jesus?', [('MRK', 'Das kürzeste der vier Evangelien.'), ('LUK', 'Mit der Geburt im Stall und vielen Geschichten.')]),
          ('Es ist gerade schwer', [('PSA', 'Lieder und Gebete, zum Beispiel Psalm 23.'), ('PHP', 'Ein froher Brief aus dem Gefängnis.')]), ('Ich habe Fragen', [('ECC', 'Einer hat alles probiert und wundert sich.'), ('HAB', 'Einer streitet mit Gott und bekommt Antwort.')])]   # vier Einstiege vor den 66 Karten
class Kompass:
    def __init__(s, D, NAME, CODE, KAP, GRUPPEN, slug, leute, verse):
        s.Z = D['zeit']['schritte']; s.ZUERST = D['zeit']['zuerst']; s.B = {b['buch']: b for b in D['buecher']['buecher']}; s.NAME, s.CODE, s.KAP, s.GR, s.slug, s.leute, s.wege = NAME, CODE, KAP, GRUPPEN, slug, leute, D['karten']['wege']
        assert [z['id'] for z in s.Z] == list(SCHRITTE) and list(s.B) == CODE and {w['zeit'] for w in s.wege} <= set(SCHRITTE); s.verse = verse
        s.name = lambda k: 'Psalmen' if k == 'PSA' else NAME[k]
        for k, b in s.B.items(): b['slug'] = slug(s.name(k))
        s.nr = {z['id']: i for i, z in enumerate(s.Z, 1)}; s.SZ = {z['id']: z for z in s.Z}
    # ---- verbinden
    def verbinden(s, R):
        JESUS = next(p for p in s.leute if p['name'] == 'Jesus'); reihen = {}
        A = [(r['alter'], a) for r in R for a in r['abschnitte']]; V = lambda S: set().union(*map(s.verse, S)); s.ab = {a['id']: (al, a) for al, a in A}
        P = []; zeit = lambda p: 'nt' if GRUPPE.get(p['zeit']) in ('jesus', 'gemeinden') else GRUPPE.get(p['zeit']); namen = {}
        for p in s.leute:
            n = re.sub(r'\s*\(.*?\)', '', re.sub(r'^(Der|Die|Das) ', '', p['name'])); worte = re.findall(r'[A-ZÄÖÜ][\w-]+', n)[:9 if ' und ' in n and 'Frau' not in n else 1]; worte = [RUFNAME[p['name']]] if p['name'] in RUFNAME else worte
            for x in worte: namen.setdefault((zeit(p), x), []).append(p['id'])
            p['plan'] = []; p['haupt'] = worte[0]; m = re.compile(r'\b(' + '|'.join(map(re.escape, worte)) + r')s?\b')
            P.append((p, [s.verse(x) for x in p['stellen']], (lambda t, m=m, n=min(2, len(worte)): len(set(m.findall(t))) >= n)))   # eine Gruppe ist gemeint, wenn mindestens zwei ihrer Namen vorkommen
        S = [(w, i, x, s.verse(x['stelle'])) for w in s.wege for i, x in enumerate(w['stationen'], 1)]
        for *_, x, _ in S: x['plan'] = []
        for al, a in A:
            v = V(a['stellen']); z = {}
            for k, c, _ in v: z[schritt(k, c)] = z.get(schritt(k, c), 0) + 1
            best = max(z, key=z.get); a['wann'] = best if best and z[best] * 2 > len(v) else None
            a['buch'] = list(dict.fromkeys(x['usfm'][:3] for x in a['stellen'])); a['wo'] = []; a['wer'] = []; da = {}; text = ' '.join(a.get(k, '') for k in ('titel', 'inhalt', 'frage', 'antwort'))
            for w, i, x, sv in S:   # eine Station gehört dazu, wenn mindestens die Hälfte ihrer Verse gelesen wird
                if len(sv & v) * 2 >= len(sv):
                    x['plan'].append((len(sv & v) / len(v | sv), al, a))
                    da.setdefault(w['id'], []).append((x['ort'] in a['titel'], x['ort'] in text, len(sv & v), -i, x['ort'], w))
            a['wo'] = [(m[4], m[5], -m[3]) for m in (max(L, key=lambda q: q[:4]) for L in da.values())]; wer = []; jetzt = 'nt' if a['wann'] in ('jesus', 'gemeinden') else a['wann']; kern = f"{a['titel']} {a.get('inhalt', '')}"
            for p, sv, m in P:
                teil = max((len(x & v) / len(x), len(x & v)) for x in sv); n = len(set().union(*sv) & v)
                if p['name'] == 'Jesus': continue
                imtitel, imtext = m(a['titel']), m(text)
                # Hauptpersonen kommen in mehr Kapiteln vor, als bei ihrem Eintrag stehen: Es genügt der Name, wenn ihn in dieser Zeit nur eine Person trägt
                if not n and not (jetzt and zeit(p) == jetzt and len(set(namen[jetzt, p['haupt']])) == 1 and p['haupt'] not in EVANGELISTEN and not p['name'].startswith(('Der ', 'Die ', 'Das ')) and m(kern)): continue
                if imtext or (teil[0] >= .5 and teil[1] >= 4): wer.append((imtitel, imtext, n, p))
                if imtext: p['plan'].append((imtitel, n, -al, a))
            a['wer'] = [x[3] for x in sorted(wer, key=lambda x: x[:3], reverse=True)[:4]]
            if a['wann'] == 'jesus' and re.search(r'\bJesus\b', kern): a['wer'] = [JESUS, *a['wer'][:3]]   # ihn will nachschlagen, wer die Bibel nicht kennt
            for p in a['wer']: reihen.setdefault(p['id'], {}).setdefault(a['reihe']['id'], []).append(a)
        for p in s.leute:   # wer oft vorkommt, bekommt ganze Reihen und seine Karten statt drei einzelner Abschnitte
            L = sorted((X for X in reihen.get(p['id'], {}).values() if len(X) > 3), key=lambda X: (bool(p.get('haupt')) and p['haupt'] in X[0]['reihe']['titel'], len(X)), reverse=True)[:3]; p['reihen'] = [(X[0]['reihe'], len(X)) for X in L]
            m = re.compile(r'\b' + re.escape(p['haupt'] if 'haupt' in p else p['name']) + r's?\b'); p['wege'] = [w for w in s.wege if zeit(p) == ('nt' if w['zeit'] in ('jesus', 'gemeinden') else w['zeit']) and m.search(w['titel'] + ' ' + w['worum']) and p['haupt'] not in EVANGELISTEN and not p['name'].startswith(('Der ', 'Die ', 'Das ')) and len(set(namen[zeit(p), p['haupt']])) == 1 or p['id'] in w.get('wer', [])]
        for p in s.leute: p['plan'] = [(-al, a) for _, _, al, a in sorted(p['plan'], key=lambda x: x[:3], reverse=True)[:3]]
        for *_, x, _ in S: x['plan'] = [(al, a) for _, al, a in sorted(x['plan'], key=lambda q: (-q[0], q[1]))[:2]]
    def im_leseplan(s, L, r):
        """Von Karte, Person, Schritt oder Buch zurück zum Lesen"""
        T = {}
        for al, a in sorted(L, key=lambda x: x[0]): T.setdefault(a['titel'], []).append((al, a))   # derselbe Titel in zwei Altern steht nur einmal da
        return '<p class="im">Im Leseplan: ' + ', '.join(f'<a href="{r}{X[0][1]["adr"]}">{h(t)}</a> <small>(Alter {X[0][0]}' + ''.join(f' oder <a href="{r}{a["adr"]}">{al}</a>' for al, a in X[1:]) + ')</small>' for t, X in T.items()) + '</p>' if L else ''
    def person_mehr(s, p, r):
        o = ''.join(f'<p class="im">Zum Lesen: Reihe <a href="{r}leseplan/{q["alter"]}/#{q["id"]}">{h(q["titel"])}</a> <small>(Alter {q["alter"]}, {n} Abschnitte mit {h(p["haupt"])})</small></p>' for q, n in p['reihen']) or s.im_leseplan(p['plan'], r)
        return o + ('<p class="im">Auf der Karte: ' + ', '.join(f'<a href="{r}welt/karten/{w["slug"]}/">{h(w["titel"])}</a>' for w in p['wege']) + '</p>' if p['wege'] else '')
    def elf(s, n): return f'<span class="elf" role="img" aria-label="Schritt {n} von 11">' + ''.join(f'<i{" class=an" if i == n else ""}></i>' for i in range(1, 12)) + '</span>'
    def streifen(s, x, r):
        """Auf jeder Leseplan-Seite: Wann, wo, wer und welches Buch, je ein kleiner Weg in die Welt der Bibel"""
        o = ''
        if x['wann']: z = s.SZ[x['wann']]; o += f'<li><h3>Wann?</h3><a href="{r}welt/zeit/#{z["id"]}">Schritt {s.nr[z["id"]]} von 11: {h(z["titel"])}</a>{s.elf(s.nr[z["id"]])}<small>{h(z["wann"])}</small></li>'
        if x['wo']: o += '<li><h3>Wo?</h3>' + ''.join(f'<a href="{r}welt/karten/{w["slug"]}/#s{i}">{h(ort)}</a><small>Karte «{h(w["titel"])}»</small>' for ort, w, i in x['wo'][:2]) + '</li>'
        if x['wer']: o += '<li><h3>Wer?</h3>' + ''.join(f'<a href="{r}welt/personen/#{p["id"]}">{h(p["name"])}</a>' for p in x['wer']) + '</li>'
        o += f'<li><h3>Welches Buch?</h3>' + ''.join(f'<a href="{r}welt/buecher/#{s.B[k]["slug"]}">{h(s.name(k))}</a><small>{h(s.B[k]["art"])}</small>' for k in x['buch'][:2]) + '</li>'
        if x['reihe']['alter'] < 6: return f'<details class="fach kompass zu"><summary>Wo sind wir da gelandet?</summary><ul>{o}</ul></details>'   # bei den Kleinen zählt die nächste Geschichte, nicht die Jahreszahl
        return f'<section class="kompass"><h2>Wo sind wir da gelandet?</h2><ul>{o}</ul></section>'
    # ---- Seiten
    def leiste(s, r=''):
        """Die elf Schritte als Zeitleiste: undatierte gleich breit und gestrichelt, die übrigen nach ihrer Dauer"""
        return '<ol class="leiste">' + ''.join(f'<li style="--j:{JAHRE.get(z["id"], 110)}"{"" if z["id"] in JAHRE else " class=offen"}><a href="{r}#{z["id"]}" title="{h(z["titel"])}" aria-label="Schritt {i}: {h(z["titel"])}">{i}</a></li>' for i, z in enumerate(s.Z, 1)) + '</ol>'
    def buecher_von(s, z, r):
        o = []
        for k in s.CODE:
            K = [c for c in range(1, s.KAP[k] + 1) if schritt(k, c) == z]
            if K and k in s.CODE[44:65]: continue
            if K: o.append(f'<a href="{r}#{s.B[k]["slug"]}">{h(s.name(k))}{"" if len(K) == s.KAP[k] else f" {K[0]}–{K[-1]}" if len(K) == K[-1] - K[0] + 1 and len(K) > 1 else ""}</a>')
        if z == 'gemeinden': o.insert(1, f'<a href="{r}#{s.B["ROM"]["slug"]}">21 Briefe</a>')
        return o
    def zeitseite(s, W):
        o = ''; r = '../../'; n = {k: sum(GRUPPE.get(p['zeit']) == k for p in s.leute) for k in SCHRITTE}; anker = {}
        for p in s.leute: anker.setdefault(GRUPPE.get(p['zeit']), s.slug(p['zeit']))
        for i, z in enumerate(s.Z, 1):
            k = z['id']; E = [s.ab[e] for e in z['einstieg']]; zeile = lambda al, a: f'{a["stellen"][0]["text"]} · Alter {al}'
            zeilen = [('Nachlesen', W.st(z['stellen'], True))]; B = s.buecher_von(k, '../buecher/'); wege = [w for w in s.wege if w['zeit'] == k]
            if len(E) > 1: zeilen.insert(0, ('Auch schön zum Einsteigen', ', '.join(f'<a href="{r}{a["adr"]}">{h(a["titel"])}</a> <small>(Alter {al})</small>' for al, a in E[1:])))
            if B: zeilen.append(('Diese Bücher erzählen davon', ', '.join(B)))
            if wege: zeilen.append(('Auf der Karte', ', '.join(f'<a href="../karten/{w["slug"]}/">{h(w["titel"])}</a>' for w in wege)))
            if n[k]: zeilen.append(('Wer kommt vor', f'<a href="../personen/#{anker[k]}">{n[k]} Menschen</a>'))
            if k == 'zwischen': zeilen.append(('Bis heute', '<a href="../feste/#tempelweihe-chanukka">Das Fest Chanukka</a>'))
            mehr = '<dl>' + ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in zeilen) + f'</dl><p><b>Und sonst in der Welt?</b> {W.ht(z["welt"])}</p><p><b>Was offen ist:</b> {W.ht(z["offen"])}</p>'
            o += f'<li id="{k}"><span class="nr">{i}</span><div class="kopfz">{PL.bild(z["zeichen"], r)}<div><h2>{h(z["titel"])}</h2><p class="wann">{h(z["wann"])}</p></div></div><p class="sz">{W.ht(z["text"])}</p>' + \
                 (f'<ul class="karten t{i % 4 + 1}">{PL.tuer(E[0][1], r, zeile(*E[0]))}</ul>' if E else '') + f'<div class="faecher">{PL.fach("Mehr zu diesem Schritt", mehr)}</div></li>'
        spiel = json.dumps([[s.nr[x['schritt']], x['text'], x['stelle']['text'], s.SZ[x['schritt']]['titel'], x['schritt']] for x in s.ZUERST], ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
        jetzt = f'''<h2>Und jetzt lesen?</h2><ul class="tueren"><li class="t1"><a href="../buecher/#rut"><span class="bild"><svg><use href="{r}zeichensatz.svg#aehre"/></svg></span><b>Eine kurze Geschichte</b><span>Rut: eine Familiengeschichte, vier Kapitel lang.</span></a></li><li class="t2"><a href="{r}{s.ab['L-2KI3-04'][1]['adr']}"><span class="bild"><svg><use href="{r}zeichensatz.svg#herz"/></svg></span><b>Etwas von Jesus</b><span>Ein Vater, der seinem Sohn entgegenrennt: Lukas 15.</span></a></li><li class="t3"><a href="{r}{s.ab['L-E05A-01'][1]['adr']}"><span class="bild"><svg><use href="{r}zeichensatz.svg#schaf"/></svg></span><b>Ein Gebet</b><span>Psalm 23, nur sechs Verse.</span></a></li><li class="t4"><a href="{r}lesepfade/hoert-mich-jemand/"><span class="bild"><svg><use href="{r}zeichensatz.svg#frage"/></svg></span><b>Eine Frage</b><span>Hört mich jemand?</span></a></li></ul>'''
        W.seite('welt/zeit/', 'Die Bibel in elf Schritten · CLS', W.band(f'{s.leiste()}<p class="fein">Gestrichelt: Wann das war, weiss man nicht genau. Die anderen Felder sind ungefähr so breit, wie die Zeit gedauert hat.</p>', 'minze') + W.band(f'<ol class="schritte">{o}</ol>') + W.band(jetzt) +
                W.band(f'<div class="zuerst nurjs" id="zuerst" hidden><h2>Was war zuerst?</h2><p class="vor">Tippe auf das, was früher kam.</p><div class="paar"></div><p class="loes" aria-live="polite"></p><button class="kn tanne" type="button" hidden>Nochmals zwei</button><script type="application/json">{spiel}</script></div>', 'zart') +
                W.band(f'<div class="text"><h2>Und die Psalmen?</h2><p>Lieder, Gebete und Weisheit gehören zu keinem einzelnen Schritt. Sie sind über lange Zeit entstanden, und viele Menschen lesen sie bis heute.</p><p>Auch bei <a href="../buecher/#hiob">Hiob</a> und <a href="../buecher/#joel">Joel</a> nennt die Bibel keine Zeit.</p></div>'),
                'welt', 'Die ganze Geschichte der Bibel in elf Schritten, ohne Vorwissen', W.titel(W.ort('Wann war das?'), 'Die Bibel in elf Schritten', 'Die Bibel erzählt, was Menschen mit Gott erleben: wie alles anfängt, was schiefgeht und worauf sie hoffen. Hier steht die ganze Geschichte. Das Lesen dauert etwa drei Minuten.'))
    def buchseite(s, W, q):
        o = ''; r = '../../'
        for g, name, von, bis, *_ in s.GR:
            o += f'<section class="gruppe" id="{g}"><h2>{h(name)}</h2><ul class="buchkarten">'
            for k in s.CODE[von:bis]:
                b = s.B[k]; al, a = s.ab[b['anfangen']]; zs = [z for z in dict.fromkeys(schritt(k, c) for c in range(1, s.KAP[k] + 1)) if z]
                zeit = ', '.join(f'<a href="../zeit/#{z}">{h(s.SZ[z]["titel"])}</a>' for z in zs[:2])
                z3 = ''.join(f'<svg><use href="{r}zeichensatz.svg#{x}"/></svg>' for x in b['zeichen'])
                o += f'<li id="{b["slug"]}"><details><summary><span class="z3" aria-hidden="true">{z3}</span><h3>{h(s.name(k))}</h3><span class="wann">{h(b["art"])} · {s.KAP[k]} Kapitel</span></summary><div><p class="sz">{W.ht(b["kern"])}</p>' + (f'<p class="fw">{W.ht(b["fuer_wen"])}</p>' if b.get('fuer_wen') else '') + \
                     f'<p class="los"><a href="{r}{a["adr"]}">{h(a["titel"])}</a><small>Hier anfangen: {h(b["warum"])}</small></p>' + (f'<p class="im">Wann? {zeit}</p>' if zeit else '') + (f'<p class="fein">{W.ht(b["hinweis"])}</p>' if b.get('hinweis') else '') + '</div></details></li>'
            o += '</ul></section>'
        los = ''.join(f'<li class="t{i % 4 + 1}"><b>{t}</b>' + ''.join(f'<a href="#{s.B[k]["slug"]}"><b>{h(s.name(k))}</b><small>{x}</small></a>' for k, x in L) + '</li>' for i, (t, L) in enumerate(TUEREN))
        W.seite('welt/buecher/', 'Die 66 Bücher der Bibel · CLS', W.band(f'<h2>Wo fange ich an?</h2><ul class="wofange">{los}</ul>', 'minze') + W.band(f'<nav class="sprungb" aria-label="Zu den Buchgruppen">' + ''.join(f'<a href="#{g[0]}">{h(g[1])}</a>' for g in s.GR) + f'</nav>{o}<p class="fein">Hier steht die Reihenfolge der meisten evangelischen Bibeln. In der Lutherbibel kommen der Hebräerbrief und der Jakobusbrief erst nach den Briefen von Johannes. Jüdische Bibeln ordnen die ersten 39 Bücher anders. Katholische und orthodoxe Bibeln enthalten einige Bücher mehr.</p>') + (W.band(W.quiz('B-', 'Welches Buch bin ich?', 'Rätsel zu allen 66 Büchern.', q), 'zart') if q else ''),
                'welt', 'Alle Bücher der Bibel kurz vorgestellt, mit einem Vorschlag zum Anfangen', W.titel(W.ort('Welches Buch ist das?'), '66 Bücher in einem', 'Lieder, Briefe, Abenteuer, Gesetze: Die Bibel ist eine ganze Bibliothek. Niemand muss vorne anfangen.'))
    def fragen(s):
        return [{'i': f'B-{k}', 'f': b['raetsel'] + ' Welches Buch bin ich?', 'a': s.name(k), 's': '; '.join(x['text'] for x in b['raetselstellen'][:2]), 't': 'Welches Buch bin ich?', 'u': f'welt/buecher/#{b["slug"]}', 'g': 'm' if b['stufe'] == 'leicht' else 'g'} for k, b in s.B.items()]
