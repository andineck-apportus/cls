"""Der Bereich «Welt»: Karten, Feste, Personen und das Alte Testament im Neuen. Aufgerufen von werkzeug/website.py"""
import json, re
from html import escape as h
import karte as K, plan as PL
AMT = [('propheten', 'Prophetinnen und Propheten', ('Prophet', 'Seher')), ('priester', 'Priester', ('Priester', 'priester', 'Levit')), ('koenige', 'Könige von Israel und Juda', ('König', 'Königin')), ('richter', 'Richterinnen und Richter', ('Richter',)), ('apostel', 'Apostel', ('Apostel',)), ('herrscher', 'Weitere Herrscher', ()), ('andere', 'Weitere Personen', ())]
ZEIT = {'Urzeit': 'Ganz am Anfang', 'Väter': 'Von Abraham bis Josef', 'Auszug': 'Aus Ägypten durch die Wüste', 'Landnahme': 'Mit Josua ins Land', 'Richterzeit': 'Zur Zeit der Richter', 'Samuel und Saul': 'Samuel und Saul', 'David': 'Als David König war', 'Salomo': 'Als Salomo König war', 'Geteiltes Reich': 'Zwei Königreiche, Israel und Juda', 'Juda allein': 'Juda allein', 'Exil': 'In Babylon', 'Rückkehr': 'Zurück in Jerusalem', 'Zeit offen': 'Zeit unbekannt'}
ZEITNT = {'Geburt Jesu': 'Als Jesus zur Welt kam', 'Jesus unterwegs': 'Unterwegs mit Jesus', 'Die Zwölf': 'Die Zwölf', 'Kreuz und Ostern': 'In Jerusalem: Kreuz und Ostern', 'Erste Gemeinden': 'Die ersten Gemeinden', 'Mit Paulus': 'Unterwegs mit Paulus', 'In den Briefen': 'Aus Briefen und anderen Büchern'}
JAHR = {'Passa': (1, 14, 1), 'Fest der ungesäuerten Brote': (1, 15, 7), 'Wochenfest (Schawuot)': (3, 6, 1), 'Tag des Hörnerschalls': (7, 1, 1), 'Versöhnungstag (Jom Kippur)': (7, 10, 1), 'Laubhüttenfest (Sukkot)': (7, 15, 7), 'Schlussversammlung': (7, 22, 1), 'Tempelweihe (Chanukka)': (9, 25, 8), 'Purim': (12, 14, 2)}
KURZ = {'Fest der ungesäuerten Brote': 'Ungesäuerte Brote', 'Wochenfest (Schawuot)': 'Wochenfest', 'Laubhüttenfest (Sukkot)': 'Laubhüttenfest', 'Tag des Hörnerschalls': 'Hörnerschall', 'Versöhnungstag (Jom Kippur)': 'Versöhnungstag', 'Schlussversammlung': 'Achter Tag', 'Tempelweihe (Chanukka)': 'Chanukka'}
FEST = [('Im Frühling', ('Passa', 'Fest der ungesäuerten Brote', 'Erstlingsgarbe', 'Wochenfest (Schawuot)')), ('Im Herbst', ('Tag des Hörnerschalls', 'Versöhnungstag (Jom Kippur)', 'Laubhüttenfest (Sukkot)', 'Schlussversammlung')), ('Im Winter', ('Tempelweihe (Chanukka)', 'Purim')), ('Immer wieder', ('Sabbat', 'Neumond', 'Sabbatjahr', 'Erlassjahr (Jobeljahr)'))]
OHNE_LINIE = {'W-elischa'}; BEINE = {'W-nordreich': [(1, 2), (1, 3), (1, 4), (5, 6)]}   # wo der Text keinen durchgehenden Weg erzählt
REICH = {'Israel': 'i', 'Juda': 'j'}
def gruppen(p):
    if 'volk' in p: return ['at', 'herrscher']
    if p['id'][0] == 'N': return ['nt'] + (['herrscher'] if p['amt'].startswith(('König', 'Kaiser', 'Statthalter', 'Herrscher')) else [k for k, _, W in AMT if k in ('propheten', 'priester', 'apostel') and any(p['amt'].startswith(w) for w in W + ('Hohepriester',) * (k == 'priester'))] or ['andere'] * (p['name'] != 'Jesus'))
    if p['amt'] in ('Priester (Ägypten)',) or 'Persien' in p['amt']: return ['at', 'andere']
    return ['at'] + ([k for k, _, W in AMT if any(w in p['amt'] for w in W)] or ['andere'])
class Welt:
    def __init__(s, D, NAME, CODE, KAP, GRUPPEN, slug, o):
        s.D, s.NAME, s.CODE, s.KAP, s.GR, s.slug = D, NAME, CODE, KAP, GRUPPEN, slug; s.__dict__.update(o)
        for w in D['karten']['wege'] + D['karten']['ortsebenen']: w['slug'] = slug(w['titel'])
        for f in D['feste']['eintraege']: f['slug'] = slug(f['name'])
    def st(s, S, kurz=False): return ' '.join(f'<span class="nb"><a href="{h(s.link(x)[0])}">{h(x["text"] if kurz else s.voll(x))}</a>{"," if i < len(S) - 1 else ""}</span>' for i, x in enumerate(S))
    def leute(s): return s.D['aemter']['personen'] + s.D['aemter']['herrscher'] + s.D['personen-nt']['personen']
    # ---- Fragen für Startseite und Rätselrunde
    def fragen(s):
        o = []; q = lambda i, x, t, u, g='g': o.append({'i': i, 'f': x['frage'], 'a': x['antwort'], 's': x['fragestelle']['text'], 't': t, 'u': u, 'g': g}) if 'frage' in x else None
        for x in s.D['at-im-nt']['eintraege']: q(x['id'], x, 'Altes Testament im Neuen', f'welt/alt-im-neuen/#{x["id"]}')
        for x in s.D['feste']['eintraege']: q('J' + x['id'][1:], x, x['name'], f'welt/feste/#{x["slug"]}', 'm')
        for x in s.D['karten']['wege'] + s.D['karten']['ortsebenen']: q(x['id'], x, x['titel'], f'welt/karten/{x["slug"]}/', 'm')
        for x in s.leute():
            if 'wer_bin_ich' in x: w = x['wer_bin_ich']; o.append({'i': x['id'], 'f': w['text'] + (' Wer sind wir?' if ' und ' in x['name'] or (x['name'].startswith('Die ') and re.search(r'\b[Ww]ir\b', w['text'])) else ' Wer bin ich?'), 'a': x['name'], 's': w['stelle']['text'], 't': 'Wer ist wer?', 'u': f'welt/personen/#{x["id"]}', 'g': 'm' if w['stufe'] == 'leicht' else 'g'})
        return o
    def verweise(s, R, verse):
        """Karten und Feste, die zu einem Abschnitt im Leseplan passen"""
        Z = [(w['titel'], f'welt/karten/{w["slug"]}/#s{i}', 'Karte', verse(x['stelle'])) for w in s.D['karten']['wege'] for i, x in enumerate(w['stationen'], 1)]
        F = [(f['name'], f'welt/feste/#{f["slug"]}', 'Fest', set().union(*map(verse, f['was']['stellen'] + f['wozu']['stellen']))) for f in s.D['feste']['eintraege']]
        for r in R:
            for a in r['abschnitte']:
                v = set().union(*map(verse, a['stellen'])); a['welt'] = []; da = set()
                for t, u, n, w in Z:
                    if t not in da and w <= v: da.add(t); a['welt'].append((t, u, n))
                f = sorted((x for x in F if len(x[3] & v) >= 5), key=lambda x: -len(x[3] & v))[:1]; a['welt'] += [x[:3] for x in f]
    def quiz(s, vor, titel, satz, erste):
        """Rätselkasten: zieht aus fragen.json alle Kennungen, die mit einem der Buchstaben beginnen"""
        return f'<div class="quiz" data-q="{vor}"><h2>{titel}</h2><p class="vor">{satz}</p><p class="gross">{h(erste["f"])}</p><details class="rate"><summary><span class="kn voll">Antwort zeigen</span></summary><p><b>{h(erste["a"])}</b> <small><a href="{s.r}{erste["u"]}">{h(erste["s"])}</a></small></p></details><button class="kn tanne nurjs" type="button" hidden>Nächstes Rätsel</button></div>'
    # ---- Bilder für Übersicht und Startseite
    def bilder(s):
        w = next(x for x in s.D['karten']['wege'] if x['id'] == 'W-landnahme'); n = len(s.leute())
        return [('karten', 'Karten', 'Mit Josua über den Jordan, mit Philippus nach Gaza: Geh den Weg Station für Station mit.', K.kleinkarte(w['stationen'])),
                ('feste', 'Feste', 'Wann bläst das Horn, wann wohnt man in Hütten? Das Festjahr als Kreis.', K.jahr(s.jahrpunkte(), False)),
                ('personen', 'Wer ist wer?', f'{n} Menschen aus der Bibel, von Henoch bis Lydia. Errätst du sie?', '<span class="bild">' + ''.join(f'<svg><use href="@zeichensatz.svg#{z}"/></svg>' for z in ('krone', 'rufen', 'waage')) + '</span>'),
                ('alt-im-neuen', 'Alte Worte, neu gehört', f'{len(s.D["at-im-nt"]["eintraege"])} Stellen, an denen das Neue Testament das Alte aufnimmt.', K.boegen(s.paare(), s.GR, s.KAP, True))]
    def kacheln(s, pfad, r): return '<ul class="welt">' + ''.join(f'<li><a href="{pfad}{u}/"><span class="wb w{i}">{b.replace("@", r)}</span><b>{h(t)}</b><span>{h(x)}</span></a></li>' for i, (u, t, x, b) in enumerate(s.bilder(), 1)) + '</ul>'
    def jahrpunkte(s): return [(f['slug'], KURZ.get(f['name'], f['name']), *JAHR[f['name']]) for f in s.D['feste']['eintraege'] if f['name'] in JAHR]
    def teil(s, b): i = s.CODE.index(b); return next(g[0] for g in s.GR if g[2] <= i < g[3])
    def paare(s):
        o = {}
        for x in s.D['at-im-nt']['eintraege']:
            for i, a in enumerate(x['at']):
                for j, n in enumerate(x['nt']):
                    if i and j: continue
                    (b, c, _), (d, e, _) = a['usfm'].split('-')[0].split('.'), n['usfm'].split('-')[0].split('.'); o[b, int(c), d, int(e)] = s.teil(b)
        return [(t, *k) for k, t in o.items()]
    # ---- Seiten
    def bauen(s, fr):
        s.r = '../'; s.seite('welt/', 'Die Welt der Bibel · CLS', s.band(s.kacheln('', '../')), 'welt', 'Karten, Feste, Personen und das Alte Testament im Neuen', s.titel('', 'Die Welt der Bibel', 'Wo war das? Wer war das? Wann wurde gefeiert? Zum Stöbern, wenn du beim Lesen hängen bleibst.'))
        s.F = {x['i']: x for x in fr}; s.karten(); s.feste(); s.personen(); s.altneu()
    ort = '<a class="ort" href="../">Die Welt der Bibel</a>'
    def karten(s):
        D = s.D['karten']; s.r = '../../'; k = ''
        for i, w in enumerate(D['wege']): k += f'<li><a href="{w["slug"]}/"><span class="wb">{K.kleinkarte(w["stationen"], reise=w["id"] not in OHNE_LINIE | set(BEINE))}</span><b>{h(w["titel"])}</b><span>{len(w["stationen"])} Stationen</span></a></li>'
        for w in D['ortsebenen']: k += f'<li><a href="{w["slug"]}/"><span class="wb">{K.kleinkarte([x for x in w["orte"] if x["laenge"] > 20 and (w["id"] == "O-paulusspaeter" or 34 < x["laenge"] < 36.6)], reise=False)}</span><b>{h(w["titel"])}</b><span>{len(w["orte"])} Orte</span></a></li>'
        E = D['entfernungen_ab_jerusalem']; balken = lambda X: '<ul class="weit">' + ''.join(f'<li><span>{h(e["ort"])} <small>{s.st([e["stelle"]], True)}</small></span><i style="--b:{e["luftlinie_km"] / max(x["luftlinie_km"] for x in X):.3f}"></i><b>{K_TAUSEND(e["luftlinie_km"])} km</b></li>' for e in X) + '</ul>'
        nah, fern = [e for e in E if e['luftlinie_km'] <= 250], [e for e in E if e['luftlinie_km'] > 250]
        weitere = ''.join(f'<div><h3>{h(w["weg"])}</h3><ul>' + ''.join(f'<li><b>{h(x["ort"])}</b> {s.ht(x["text"])} {s.st([x["stelle"]], True)}</li>' for x in w['stationen']) + '</ul></div>' for w in D['weitere_stationen'])
        s.seite('welt/karten/', 'Karten · CLS', s.band(f'<ul class="welt">{k}</ul>') + s.band(f'<h2>Wie weit ist es von Jerusalem?</h2><p class="vor">Gemessen ist die Luftlinie. Zu Fuss ist der Weg immer länger.</p><div class="weitz"><div><h3>Im Land und nebenan</h3>{balken(nah)}</div><div><h3>Weit weg</h3>{balken(fern)}</div></div>', 'minze') + s.band(f'<details class="fach"><summary><h2>Noch mehr Orte</h2></summary><div class="luecken weitere">{weitere}</div></details>') + s.dank(), 'welt', 'Karten zu Wegen und Orten der Bibel', s.titel(s.ort, 'Karten', 'Such dir einen Weg aus und geh mit.'))
        s.r = '../../../'
        A = D['wege'] + D['ortsebenen']
        for n, w in enumerate(A):
            nach = A[(n + 1) % len(A)]; w_ = f'<nav class="weiter" aria-label="Weitere Karten"><a href="../"><small>Zurück</small>Alle Karten</a><a class="r" href="../{nach["slug"]}/"><small>Nächste Karte</small>{h(nach["titel"])}</a></nav>'
            rate = f'<div class="szene"><div class="innen">{PL.bild(w["zeichen"], "../../../") if "zeichen" in w else ""}<div><a class="ort" href="../">Karten</a><h1>{h(w["titel"])}</h1>' + (f'<p class="gross">{h(w["frage"])}</p><details class="rate"><summary><span class="kn">Antwort zeigen</span></summary><p>{h(w["antwort"])} <small>{h(w["fragestelle"]["text"])}</small></p></details>' if 'frage' in w else '') + '</div></div></div>'
            if 'stationen' in w:
                S = w['stationen']; li = ''.join(f'<li id="s{i}"><span class="nr">{i}</span><div><h2>{h(x["ort"])}{UNSICHER if x["lage"] == "unsicher" else ""}</h2><p>{s.ht(x["text"])}</p><p class="st">{s.st([x["stelle"]])}</p></div></li>' for i, x in enumerate(S, 1))
                bild = K.karte(S, f'Karte: {w["titel"]}, {len(S)} Stationen', beine=[] if w['id'] in OHNE_LINIE else BEINE.get(w['id']))
                inhalt = s.band(f'<p class="vor">{h(w["worum"])}</p><div class="reise" id="reise"><div class="kf">{bild}<div class="gang nurjs" hidden><p class="hier" aria-live="polite"></p><div class="knopfreihe"><button class="kn voll" type="button" id="vor">Losgehen</button><button class="kn tanne" type="button" id="rueck" hidden>Zurück</button></div></div></div><ol class="halte">{li}</ol></div>' + (f'<p class="fein">{h(w["unsicher"])}</p>' if w.get('unsicher') else '') + w_)
            else:
                O = w['orte']; far = lambda x: not (34 < x['laenge'] < 36.6) if w['id'] == 'O-propheten' else x['laenge'] < 15; nah, weit = [x for x in O if not far(x)], [x for x in O if far(x)]
                name = lambda X: [{**x, 'ort': x['wer'] if w['id'] == 'O-propheten' else x['ort'], 'art': REICH.get(x.get('wer'), 'x') if w['id'] == 'O-geteiltesreich' else ''} for x in X]
                b = f'<figure>{K.karte(name(nah), "Karte: " + w["titel"], False)}</figure>'
                if weit: b += f'<figure>{K.karte(name(weit) + [{"ort": "Jerusalem", "laenge": 35.234, "breite": 31.777, "art": "x"}] if w["id"] == "O-propheten" else name(weit) + [{"ort": "Rom", "laenge": 12.48, "breite": 41.89, "art": "x"}, {"ort": "Korinth", "laenge": 22.879, "breite": 37.906, "art": "x"}], "Karte: weiter weg", False)}<figcaption>Weiter weg</figcaption></figure>'
                if w['id'] == 'O-geteiltesreich': b += '<p class="legende"><span><i class="ri"></i>Israel</span><span><i class="rj"></i>Juda</span><span><i class="rx"></i>Nachbarn, Grenze, umkämpft</span></p>'
                li = ''.join(f'<li><div><h2>{h(x["wer"] if w["id"] == "O-propheten" else x["ort"])} <span>{h(x["ort"] if w["id"] == "O-propheten" else x.get("wer", ""))}</span>{UNSICHER if x["lage"] == "unsicher" else ""}</h2><p>{s.ht(x["text"])}</p><p class="st">{s.st([x["stelle"]])}</p></div></li>' for x in O)
                inhalt = s.band(f'<p class="vor">{h(w["hinweis"])}</p><div class="reise"><div class="kf">{b}</div><ul class="halte ohne">{li}</ul></div>{w_}')
            s.seite(f'welt/karten/{w["slug"]}/', f'{w["titel"]} · CLS', inhalt + s.dank(), 'welt', f'Karte: {w["titel"]}', rate)
    def dank(s): return s.band('<p class="fein">Koordinaten: <a href="https://www.openbible.info/geo/">OpenBible.info</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Küsten, Flüsse und Seen: Natural Earth, gemeinfrei. Gezeichnet sind die heutigen Küsten.</p>', 'zart')
    def feste(s):
        F = {f['name']: f for f in s.D['feste']['eintraege']}; assert sorted(F) == sorted(n for _, N in FEST for n in N), 'Feste und Jahreszeiten passen nicht zusammen'; s.r = '../../'; o = ''
        punkt = lambda f, k, t: f'<section><h4>{t}</h4><p>{s.ht(f[k]["text"])}</p><p class="st">{s.st(f[k]["stellen"], True)}</p></section>' if k in f else ''
        for i, (t, N) in enumerate(FEST):
            o += f'<section class="festzeit t{i % 4 + 1}"><h2>{t}</h2><ul class="festkarten">'
            for n in N:
                f = F[n]; heute = f'<section><h4>Heute</h4><p>{s.ht(f["heute"])}</p></section>' if f.get('heute') else ''
                o += f'<li id="{f["slug"]}">{PL.bild(f["zeichen"], "../../") if "zeichen" in f else ""}<h3>{h(n)}</h3><p class="wann">{s.ht(f["wann"]["text"])}</p>' + (f'<details class="rate"><summary>{h(f["frage"])}<span class="zeig"></span></summary><p>{h(f["antwort"])} <small>{h(f["fragestelle"]["text"])}</small></p></details>' if 'frage' in f else '') + \
                     f'<details class="fach"><summary>Mehr über dieses Fest</summary><div>{punkt(f, "was", "Was geschieht")}{punkt(f, "wozu", "Wozu")}{heute}{punkt(f, "im_neuen_testament", "Im Neuen Testament")}{"<p class=fein>" + s.ht(f["hinweis"]) + "</p>" if f.get("hinweis") else ""}<p class="st">Wann: {s.st(f["wann"]["stellen"], True)}</p></div></details></li>'
            o += '</ul></section>'
        s.seite('welt/feste/', 'Feste · CLS', s.band(f'<div class="kreis">{K.jahr(s.jahrpunkte())}<div><h2>Ein Jahr voller Feste</h2><p class="vor">Die Bibel zählt die Monate vom Frühling an. Jeder Monat beginnt mit dem neuen Mond, darum wandern die Feste in unserem Kalender ein wenig.</p><p>Jüdische Familien feiern viele davon bis heute.</p></div></div>', 'minze') + s.band(o), 'welt', 'Die Feste der Bibel im Jahreskreis', s.titel(s.ort, 'Feste', 'Singen, essen, fasten, Hütten bauen: Woran sich Israel beim Feiern erinnert.'))
    def personen(s):
        P = s.leute(); s.r = '../../'; alle = {**ZEIT, **ZEITNT}; Z = [z for z in alle if any(p['zeit'] == z for p in P)]; assert {p['zeit'] for p in P} <= set(alle)
        def zeile(p):
            g = gruppen(p); amt = p.get('amt') or p['volk']; amt = amt[0].upper() + amt[1:]; t = ' '.join([p['name'], amt, p.get('text', ''), *(x['text'] + ' ' + s.voll(x) for x in p['stellen'])])
            return f'<li id="{p["id"]}" data-g="{" ".join(g)}" data-t="{h(t)}"><details><summary><b>{h(p["name"])}</b><span>{h(amt)}</span></summary><div>{"<p>" + s.ht(p["text"]) + "</p>" if p.get("text") else ""}<p class="st">{s.st(p["stellen"])}</p>{"<p class=fein>" + s.ht(p["hinweis"]) + "</p>" if p.get("hinweis") else ""}</div></details></li>'
        def liste(X): return '<ul class="leute">' + ''.join(map(zeile, X)) + '</ul>'
        o = ''
        for z in Z:
            X = [p for p in P if p['zeit'] == z]
            if z == 'Geteiltes Reich':
                i, j = [p for p in X if p.get('amt', '').startswith('König') and '(Israel)' in p['amt']], [p for p in X if p.get('amt', '').startswith('König') and '(Juda)' in p['amt']]; rest = [p for p in X if p not in i and p not in j]
                teil = f'<div class="reiche"><div><h3>Könige von Israel</h3>{liste(i)}</div><div><h3>Könige von Juda</h3>{liste(j)}</div></div><h3>Und in derselben Zeit</h3>{liste(rest)}'
            else: teil = liste(X)
            o += f'<section class="gruppe" id="{s.slug(z)}"><h2>{alle[z]}</h2>{teil}</section>'
        wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{k}" aria-pressed="false">{n}</button>' for k, n in [('at', 'Altes Testament'), ('nt', 'Neues Testament')] + [a[:2] for a in AMT if a[0] != 'andere'])
        q = next((x for x in s.F.values() if x['i'][:2] in ('P-', 'H-', 'N-')), None)
        s.seite('welt/personen/', 'Wer ist wer? · CLS', (s.band(s.quiz('P-,H-,N-', 'Wer bin ich?', 'Aus der ganzen Bibel, quer durcheinander.', q), 'minze') if q else '') + s.band(f'<div class="suche" hidden><input id="suche" type="search" data-anfang="1" placeholder="Suchen: Name, Amt oder Bibelbuch" aria-label="Personen durchsuchen"><div class="wahl" role="group" aria-label="Amt">{wahl}</div></div><p class="stand" id="stand" data-eins="Person" data-viele="Personen" aria-live="polite">{len(P)} Personen</p><p class="fein">Von vielen erzählt die Bibel auch Krieg und Gewalt. Mit jüngeren Kindern schaust du die Stellen am besten vorher an.</p>{o}'), 'welt', 'Menschen aus dem Alten und dem Neuen Testament, mit Rätseln', s.titel(s.ort, 'Wer ist wer?', f'{len(P)} Menschen, der Reihe nach. Aus dem Alten Testament sind es Menschen mit einem Amt oder einem Thron, aus dem Neuen auch viele andere.'))
    def altneu(s):
        E = s.D['at-im-nt']['eintraege']; s.r = '../../'; GR = []; [GR.append(e['gruppe']) for e in E if e['gruppe'] not in GR]; o = ''
        for g in GR:
            o += f'<section class="gruppe" id="{s.slug(g)}"><h2>{h(g)}</h2><ul class="leute worte">'
            for e in (x for x in E if x['gruppe'] == g):
                t = ' '.join([e['titel'], g, e['erklaerung'], *(x['text'] + ' ' + s.voll(x) for x in e['at'] + e['nt'])]); kurz = lambda S: h(S[0]['text']) + (' …' if len(S) > 1 else '')
                o += f'<li id="{e["id"]}" data-g="{" ".join(dict.fromkeys(s.teil(x["usfm"][:3]) for x in e["at"]))}" data-t="{h(t)}"><details><summary><b>{h(e["titel"])}</b><span>{kurz(e["at"])} <i aria-label="aufgenommen in">→</i> {kurz(e["nt"])}</span></summary><div><p>{s.ht(e["erklaerung"])}</p><p class="st">Im Alten Testament: {s.st(e["at"])}</p><p class="st">Im Neuen Testament: {s.st(e["nt"])}</p>{"<p class=fein>" + s.ht(e["hinweis"]) + "</p>" if e.get("hinweis") else ""}</div></details></li>'
            o += '</ul></section>'
        P = s.paare(); wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{g[0]}" aria-pressed="false">{g[1]}</button>' for g in s.GR[:4]); q = next((x for x in s.F.values() if x['i'][:2] == 'A-'), None)
        s.seite('welt/alt-im-neuen/', 'Altes Testament im Neuen · CLS', s.band(f'<div class="bogenfeld">{K.boegen(P, s.GR, s.KAP)}</div><p class="vor">Links das Alte Testament, rechts das Neue. Jeder Bogen verbindet zwei Kapitel: Hier greift das Neue Testament ein altes Wort auf. Tippe auf einen Teil.</p><div class="wahl nurjs" role="group" aria-label="Teil des Alten Testaments" hidden>{wahl}</div>', 'minze') + (s.band(s.quiz('A-', 'Alt oder neu?', 'Rätsel aus beiden Testamenten.', q), 'zart') if q else '') + s.band(f'<div class="suche" hidden><input id="suche" type="search" placeholder="Suchen: Thema oder Bibelbuch" aria-label="Stellen durchsuchen"></div><p class="stand" id="stand" data-eins="Verbindung" data-viele="Verbindungen" aria-live="polite">{len(E)} Verbindungen</p>{o}'), 'welt', 'Wo das Neue Testament das Alte zitiert, aufnimmt oder nennt', s.titel(s.ort, 'Alte Worte, neu gehört', f'Jesus und die ersten Christen leben mit den Schriften Israels. An {len(E)} Stellen siehst du, was sie daraus aufnehmen.'))
UNSICHER = ' <small class="uns">Lage unsicher</small>'
K_TAUSEND = lambda n: str(n) if n < 10000 else f'{n:,}'.replace(',', '’')
