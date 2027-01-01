"""Der Bereich «Welt»: Karten, Feste, Personen und das Alte Testament im Neuen. Aufgerufen von werkzeug/website.py"""
import json, re
from html import escape as h
import karte as K, kompass as KO, plan as PL, stellen as ST
ZWOELF = [('Abraham', 'zieht los, weil Gott ihn ruft'), ('Sara', 'lacht und bekommt doch ein Kind'), ('Josef', 'der mit den Träumen'), ('Mose', 'führt Israel aus Ägypten'), ('Rut', 'lässt Noomi nicht allein'), ('David', 'Hirte, Sänger, König'), ('Elija', 'Prophet, mutig und müde'), ('Ester', 'rettet ihr Volk'), ('Maria', 'Mutter von Jesus'), ('Jesus', 'von ihm erzählt das ganze Neue Testament'), ('Petrus', 'Fischer und Freund von Jesus'), ('Paulus', 'reist und schreibt Briefe')]
NAMEN = {'Petrus': 'Simon Petrus', 'Maria': 'Maria, die Mutter Jesu'}   # so heissen sie in der Liste
AMT = [('propheten', 'Prophetinnen und Propheten', ('Prophet', 'Seher')), ('priester', 'Priester', ('Priester', 'priester', 'Levit')), ('koenige', 'Könige von Israel und Juda', ('König', 'Königin')), ('richter', 'Richterinnen und Richter', ('Richter',)), ('apostel', 'Apostel', ('Apostel',)), ('herrscher', 'Weitere Herrscher', ()), ('andere', 'Weitere Personen', ())]
ZEIT = {'Urzeit': 'Ganz am Anfang', 'Väter': 'Von Abraham bis Josef', 'Auszug': 'Aus Ägypten durch die Wüste', 'Landnahme': 'Mit Josua ins Land', 'Richterzeit': 'Zur Zeit der Richter', 'Samuel und Saul': 'Samuel und Saul', 'David': 'Als David König war', 'Salomo': 'Als Salomo König war', 'Geteiltes Reich': 'Zwei Königreiche, Israel und Juda', 'Juda allein': 'Juda allein', 'Exil': 'In Babylon', 'Rückkehr': 'Zurück in Jerusalem', 'Zeit offen': 'Zeit unbekannt'}
ZEITNT = {'Geburt Jesu': 'Als Jesus zur Welt kam', 'Jesus unterwegs': 'Unterwegs mit Jesus', 'Die Zwölf': 'Die Zwölf', 'Kreuz und Ostern': 'In Jerusalem: Kreuz und Ostern', 'Erste Gemeinden': 'Die ersten Gemeinden', 'Mit Paulus': 'Unterwegs mit Paulus', 'In den Briefen': 'Aus Briefen und anderen Büchern'}
JAHR = {'Passa (Pessach)': (1, 14, 1), 'Fest der ungesäuerten Brote': (1, 15, 7), 'Wochenfest (Schawuot)': (3, 6, 1), 'Neunter Aw (Tischa beAw)': (5, 9, 1), 'Tag des Hörnerschalls': (7, 1, 1), 'Versöhnungstag (Jom Kippur)': (7, 10, 1), 'Laubhüttenfest (Sukkot)': (7, 15, 7), 'Schlussversammlung': (7, 22, 1), 'Tempelweihe (Chanukka)': (9, 25, 8), 'Purim': (12, 14, 2)}
KURZ = {'Passa (Pessach)': 'Passa', 'Neunter Aw (Tischa beAw)': 'Neunter Aw', 'Fest der ungesäuerten Brote': 'Ungesäuerte Brote', 'Wochenfest (Schawuot)': 'Wochenfest', 'Laubhüttenfest (Sukkot)': 'Laubhüttenfest', 'Tag des Hörnerschalls': 'Hörnerschall', 'Versöhnungstag (Jom Kippur)': 'Versöhnungstag', 'Schlussversammlung': 'Achter Tag', 'Tempelweihe (Chanukka)': 'Chanukka'}
CHRISTLICH = (('Advent', ('L-2PR1-01', 'L-2KI3-01')), ('Weihnachten', ('L-2DC3-01', 'L-2MI1-02')), ('Dreikönigstag', ('L-E06B-01',)), ('Taufe Jesu', ('L-2PR1-03', 'L-2MI1-03')), ('Palmsonntag', ('L-2MI1-07',)), ('Gründonnerstag', ('L-1PR3-03', 'L-2PT1-04')), ('Karfreitag', ('L-2PR1-10',)),
    ('Ostern', ('L-2KI3-12', 'L-2PR1-12')), ('Auffahrt oder Christi Himmelfahrt', ('L-2KI3-11',)), ('Pfingsten', ('L-2PS4-07', 'L-1PT3-07')))
FEST = [('Im Frühling', ('Passa (Pessach)', 'Fest der ungesäuerten Brote', 'Erstlingsgarbe', 'Wochenfest (Schawuot)')), ('Im Sommer', ('Neunter Aw (Tischa beAw)',)), ('Im Herbst', ('Tag des Hörnerschalls', 'Versöhnungstag (Jom Kippur)', 'Laubhüttenfest (Sukkot)', 'Schlussversammlung')), ('Im Winter', ('Tempelweihe (Chanukka)', 'Purim')), ('Immer wieder', ('Sabbat (Schabbat)', 'Neumond', 'Sabbatjahr', 'Erlassjahr (Jobeljahr)'))]
WEIT = {'O-paulusspaeter', 'O-siebengemeinden'}   # Orte ausserhalb des Landes
OHNE_LINIE = {'W-elischa'}; BEINE = {'W-nordreich': [(1, 2), (1, 3), (1, 4), (5, 6)], 'W-jona': [(1, 2), (2, 4)]}   # wo der Text keinen durchgehenden Weg erzählt
HAUFEN = {'vaeter': 'Kanaan', 'auszug': 'Kanaan', 'zwei': 'Israel und Juda', 'jesus': 'Galiläa bis Judäa', 'gemeinden': 'Galiläa bis Judäa'}   # viele Stationen dicht beisammen: so heisst das Gebiet auf der grossen Karte
REICH = {'Israel': 'i', 'Juda': 'j'}
def gruppen(p):
    if 'volk' in p: return ['at', 'herrscher']
    if p['id'][0] == 'M': return ['at', 'andere']
    if p['id'][0] == 'N': return ['nt'] + (['herrscher'] if p['amt'].startswith(('König', 'Kaiser', 'Statthalter', 'Herrscher')) else [k for k, _, W in AMT if k in ('propheten', 'priester', 'apostel') and any(p['amt'].startswith(w) for w in W + ('Hohepriester',) * (k == 'priester'))] or ['andere'] * (p['name'] != 'Jesus'))
    if p['amt'] in ('Priester (Ägypten)',) or 'Persien' in p['amt']: return ['at', 'andere']
    return ['at'] + ([k for k, _, W in AMT if any(w in p['amt'] for w in W)] or ['andere'])
FESTWEGE = {'F-12': ('L-2KI1-08', 'L-2KI1-09', 'L-2KI1-10', 'L-2KI1-11'), 'F-07': ('L-2PS4-07', 'L-1PT3-07'), 'F-06': ('L-E13D-04',)}   # Abschnitte, die vom Fest oder von seinem Anlass erzählen
class Welt:
    def __init__(s, D, NAME, CODE, KAP, GRUPPEN, slug, o):
        s.D, s.NAME, s.CODE, s.KAP, s.GR, s.slug = D, NAME, CODE, KAP, GRUPPEN, slug; s.__dict__.update(o)
        for w in D['karten']['wege'] + D['karten']['ortsebenen']: w['slug'] = slug(w['titel'])
        for f in D['feste']['eintraege']: f['slug'] = slug(f['name'])
        s.KO = KO.Kompass(D, NAME, CODE, KAP, GRUPPEN, slug, s.leute(), s.verse)
    def st(s, S, kurz=False): return ' '.join(f'<span class="nb"><a href="{h(s.link(x))}">{h(x["text"] if kurz else s.voll(x))}</a>{"," if i < len(S) - 1 else ""}</span>' for i, x in enumerate(S))
    def leute(s):
        """Alle Personen; Herrscher und weitere Menschen stehen dort, wo die Erzählung sie zum ersten Mal nennt"""
        if not hasattr(s, 'alle'):
            n = {c: i for i, c in enumerate(s.CODE)}; ERZ = ('GEN EXO NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI EZR NEH EST'.split())
            def ort(p): return min([(n[k], c, v) for x in p['stellen'] for k, c, v in s.verse(x) if k in ERZ], default=None)
            L = list(s.D['aemter']['personen']); O = [ort(p) for p in L]
            for p in [p for p in s.D['aemter']['herrscher'] if p.get('text')] + s.D['personen-at']['personen']:   # Herrscher, von denen wir nur die Stelle kennen, bleiben in den Daten
                q = ort(p); i = next((i for i, x in enumerate(L) if q and x['zeit'] == p['zeit'] and O[i] and O[i] > q), None)
                if i is None: i = max((i + 1 for i, x in enumerate(L) if x['zeit'] == p['zeit']), default=len(L))
                L.insert(i, p); O.insert(i, q)
            s.alle = L + s.D['personen-nt']['personen']
        return s.alle
    def suchzeilen(s):
        """Für die Suche im Leseplan: Menschen, Bücher, Feste und Karten, je mit Titel, Unterzeile und Adresse"""
        o = [[p['name'], 'Wer ist wer? · ' + (p.get('amt') or TITEL.get(p['id'], f'König von {p["volk"]}')), f'../welt/personen/#{p["id"]}', '', '', 1] for p in s.leute()]
        o += [[s.KO.name(k), 'Bücher der Bibel · ' + s.KO.B[k]['art'], f'../welt/buecher/#{s.KO.B[k]["slug"]}', '', '', 1] for k in s.CODE]
        o += [[f['name'], 'Fest', f'../welt/feste/#{f["slug"]}', '', '', 1] for f in s.D['feste']['eintraege']]
        return o + [[w['titel'], 'Karte', f'../welt/karten/{w["slug"]}/', ' | '.join(x['ort'] for x in w.get('stationen') or w['orte']), '', 1] for w in s.D['karten']['wege'] + s.D['karten']['ortsebenen']]
    # ---- Fragen für Startseite und Rätselrunde
    def fragen(s):
        o = []; q = lambda i, x, t, u, g='g': o.append({'i': i, 'f': x['frage'], 'a': x['antwort'], 's': x['fragestelle']['text'], 't': t, 'u': u, 'g': g}) if 'frage' in x else None
        for x in s.D['at-im-nt']['eintraege']: q(x['id'], x, 'Altes Testament im Neuen', f'welt/alt-im-neuen/#{x["id"]}')
        for x in s.D['feste']['eintraege']: q('J' + x['id'][1:], x, x['name'], f'welt/feste/#{x["slug"]}', 'm')
        for x in s.D['karten']['wege'] + s.D['karten']['ortsebenen']: q(x['id'], x, x['titel'], f'welt/karten/{x["slug"]}/', 'm')
        for x in s.leute():
            if 'wer_bin_ich' in x: w = x['wer_bin_ich']; o.append({'i': x['id'], 'f': w['text'] + (' Wer sind wir?' if ' und ' in x['name'] or (x['name'].startswith('Die ') and re.search(r'\b[Ww]ir\b', w['text'])) else ' Wer bin ich?'), 'a': x['name'], 's': w['stelle']['text'], 't': 'Wer ist wer?', 'u': f'welt/personen/#{x["id"]}', 'g': 'm' if w['stufe'] == 'leicht' else 'g'})
        return o + s.KO.fragen()
    def verweise(s, R):
        """Wann, wo, wer, welches Buch (kompass.py) und die Feste, die zu einem Abschnitt im Leseplan passen"""
        verse = s.verse; s.KO.verbinden(R)
        F = [(f['name'], f'welt/feste/#{f["slug"]}', 'Fest', set().union(*map(verse, f['was']['stellen'] + f['wozu']['stellen']))) for f in s.D['feste']['eintraege']]
        AN = [(e, [verse(x) for x in e['at'] + e['nt']]) for e in s.D['at-im-nt']['eintraege']]; FE = [(f, [(k in ('was', 'wozu'), verse(x)) for k in ('was', 'wozu', 'wann', 'im_neuen_testament') if k in f for x in f[k]['stellen']]) for f in s.D['feste']['eintraege']]
        for x, _ in AN + FE: x['plan'] = []
        for r in R:
            for a in r['abschnitte']:
                v = set().union(*map(verse, a['stellen']))
                f = sorted((x for x in F if len(x[3] & v) >= 5), key=lambda x: -len(x[3] & v))[:1]; a['welt'] = [x[:3] for x in f]
                W = [(max(len(q & v) / len(q) for q in Q), len(set().union(*Q) & v), e) for e, Q in AN if any(len(q & v) * 2 >= len(q) for q in Q)]
                for *_, e in sorted(W, key=lambda x: x[:2], reverse=True)[:2]: a['welt'].append((e['titel'], f'welt/alt-im-neuen/#{e["id"]}', 'Alte Worte, neu gehört'))
                for *_, e in W: e['plan'].append((r['alter'], a))
                for fe, Q in FE:
                    n = max((len(q & v) / len(q) + kern * 9 for kern, q in Q), default=0)
                    if n % 9 >= .5 or a['id'] in FESTWEGE.get(fe['id'], ()): fe['plan'].append((n, r['alter'], a))
    def quiz(s, vor, titel, satz, erste):
        """Rätselkasten: zieht aus fragen.json alle Kennungen, die mit einem der Buchstaben beginnen"""
        return f'<div class="quiz" data-q="{vor}"><h2>{titel}</h2><p class="vor">{satz}</p><p class="gross">{h(erste["f"])}</p><details class="rate"><summary><span class="kn voll">Antwort zeigen</span></summary><p><b>{h(erste["a"])}</b> <small><span class="ort">{h(erste["s"])}</span> · <a class="mehr" href="{s.r}{erste["u"]}">{"Mehr dazu" if erste["t"] == "Wer ist wer?" else h(erste["t"])}</a></small></p></details><button class="kn tanne nurjs" type="button" hidden>Nächstes Rätsel</button></div>'
    # ---- Bilder für Übersicht und Startseite
    def bilder(s):
        """Vier Fragen, die beim Lesen auftauchen, und zwei Sammlungen zum Stöbern"""
        w = next(x for x in s.D['karten']['wege'] if x['id'] == 'W-landnahme'); n = len(s.leute()); Z = lambda *X: '<span class="bild">' + ''.join(f'<svg><use href="@zeichensatz.svg#{z}"/></svg>' for z in X) + '</span>'
        return [('zeit', 'Wann war das?', 'Die ganze Geschichte der Bibel in elf Schritten.', Z('regenbogen', 'krone', 'krippe')),
                ('karten', 'Wo war das?', f'{len(s.D["karten"]["wege"])} Wege zum Mitgehen, von Abraham bis Paulus.', K.kleinkarte(w['stationen'])),
                ('personen', 'Wer war das?', f'{n} Menschen aus der Bibel. Such einen Namen oder stöbere.', Z('kind', 'rufen', 'frage')),
                ('buecher', 'Welches Buch ist das?', '66 Bücher, kurz vorgestellt, und wo du anfangen kannst.', Z('buch', 'rolle', 'brief')),
                ('feste', 'Feste', 'Wann bläst das Horn, wann wohnt man in Hütten? Das Festjahr als Kreis.', K.jahr(s.jahrpunkte(), False)),
                ('alt-im-neuen', 'Alte Worte, neu gehört', f'{len(s.D["at-im-nt"]["eintraege"])} Stellen, an denen das Neue Testament das Alte aufnimmt.', K.boegen(s.paare(), s.GR, s.KAP, True))]
    def kacheln(s, pfad, r, X=None): return '<ul class="welt">' + ''.join(f'<li><a href="{pfad}{u}/"><span class="wb w-{u}">{b.replace("@", r)}</span><b>{h(t)}</b><span>{h(x)}</span></a></li>' for u, t, x, b in (X or s.bilder()[:4])) + '</ul>'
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
        s.r = '../'; s.seite('welt/', 'Die Welt der Bibel · CLS', s.band(s.kacheln('', '../')) + s.band('<h2>Zum Stöbern</h2><p class="vor">Für alle, die gern noch ein Stück weitergehen.</p>' + s.kacheln('', '../', s.bilder()[4:]), 'zart'), 'welt', 'Wann, wo, wer und in welchem Buch: Hilfe beim Bibellesen', s.titel('', 'Die Welt der Bibel', 'Vier Fragen, die beim Lesen auftauchen. Hier findest du Antworten, und von hier geht es zurück in die Geschichten.'))
        s.F = {x['i']: x for x in fr}; s.karten(); s.feste(); s.personen(); s.altneu(); s.r = '../../'
        s.KO.zeitseite(s); s.KO.buchseite(s, next((x for x in fr if x['i'][:2] == 'B-'), None))
    def ort(s, frage): return f'<a class="ort" href="../">Die Welt der Bibel</a><span class="ort wo">{frage}</span>'
    def karten(s):
        D = s.D['karten']; s.r = '../../'; k = ''; wege = ''
        for t, Z in (('Von Abraham bis ins neue Land', KO.SCHRITTE[:4]), ('Könige, Prophetinnen und Propheten', KO.SCHRITTE[4:9]), ('Jesus und die ersten Gemeinden', KO.SCHRITTE[9:]), ('Unterwegs mit Paulus', ())):
            wege += f'<h2 class="g">{t}</h2><ul class="welt viele">' + ''.join(f'<li><a href="{w["slug"]}/"><span class="wb">{K.kleinkarte(w["stationen"], reise=w["id"] not in OHNE_LINIE | set(BEINE))}</span><b>{h(w["titel"])}</b><span>{len(w["stationen"])} Stationen</span></a></li>' for w in D['wege'] if (w['titel'].startswith('Paulus') if not Z else w['zeit'] in Z and not w['titel'].startswith('Paulus'))) + '</ul>'
        for w in D['ortsebenen']: k += f'<li><a href="{w["slug"]}/"><span class="wb">{K.kleinkarte([x for x in w["orte"] if x["laenge"] > 20 and (w["id"] in WEIT or 34 < x["laenge"] < 36.6)], reise=False)}</span><b>{h(w["titel"])}</b><span>{len(w["orte"])} Orte</span></a></li>'
        s.seite('welt/karten/', 'Karten · CLS', s.band(f'<div class="wege">{wege}</div>') + s.band(f'<h2>Orte auf einen Blick</h2><p class="vor">Kein Weg, sondern viele Orte auf einmal.</p><ul class="welt viele">{k}</ul>', 'zart') + s.band(s.KO.jetzt()) + s.dank(), 'welt', 'Karten zu Wegen und Orten der Bibel', s.titel(s.ort('Wo war das?'), 'Karten', 'Such dir einen Weg aus und geh mit.'))
        s.r = '../../../'
        A = D['wege'] + D['ortsebenen']
        for n, w in enumerate(A):
            nach = A[(n + 1) % len(A)]; w_ = f'<nav class="weiter" aria-label="Weitere Karten"><a href="../"><small>Zurück</small>Alle Karten</a><a class="r" href="../{nach["slug"]}/"><small>Nächste Karte</small>{h(nach["titel"])}</a></nav>'
            schwer = f'<p class="vorab">{s.ht(w["worum"])}</p>' if w['id'] == 'W-landnahme' else ''   # steht vor dem Rätsel: Wer hier liest, soll es zuerst wissen
            rate = f'<div class="szene"><div class="innen">{PL.bild(w["zeichen"], "../../../") if "zeichen" in w else ""}<div><a class="ort" href="../">Karten</a><h1>{h(w["titel"])}</h1>{schwer}' + (f'<p class="gross">{h(w["frage"])}</p><details class="rate"><summary><span class="kn">Antwort zeigen</span></summary><p>{h(w["antwort"])} <small>{h(w["fragestelle"]["text"])}</small></p></details>' if 'frage' in w else '') + '</div></div></div>'
            if 'stationen' in w:
                S = w['stationen']; marken = ''.join(f'<span class="anker" id="s{i}"></span>' for i in range(1, len(S) + 1)); li = ''.join(f'{ST.ort([x["stelle"]])}<li><span class="nr">{i}</span><div><h2>{h(x["ort"])}{UNSICHER if x["lage"] == "unsicher" else ""}</h2><p>{s.ht(x["text"])}</p><p class="st">{s.st([x["stelle"]])}</p>{s.KO.im_leseplan(x["plan"], "../../../")}</div></li>' for i, x in enumerate(S, 1))
                nah = K.imland(S); beine = [] if w['id'] in OHNE_LINIE else BEINE.get(w['id']); z = s.KO.SZ[w['zeit']]; name = f'Karte: {w["titel"]}, {len(S)} Stationen'
                if nah: alle = ','.join(str(i) for i in range(1, len(S) + 1) if i not in nah); bild = f'<figure data-n="{alle}">{K.karte(S, name, beine=beine, still=nah, haufen=HAUFEN[w["zeit"]])}<figcaption>Der ganze Weg</figcaption></figure><figure data-n="{",".join(map(str, sorted(nah)))}">{K.karte(S, "Ausschnitt: " + HAUFEN[w["zeit"]], beine=beine, nur=nah)}<figcaption>Näher dran: {HAUFEN[w["zeit"]]}</figcaption></figure>'
                else: bild = K.karte(S, name, beine=beine, r=K.rahmen([(x['laenge'], x['breite']) for x in S] + [(45.5, 34)]) if w['id'] == 'W-jona' else None)   # Platz für die Namen im Osten
                gut = PL.notiz(s.ht(w['hinweis'])) if w.get('hinweis') else ''
                inhalt = s.band(f'<p class="vor">{"" if schwer else h(w["worum"])} <span class="nb">Wann war das?</span> <a href="../../zeit/#{z["id"]}">Schritt {s.KO.nr[z["id"]]}: {h(z["titel"])}</a></p>{gut}{marken}<div class="reise" id="reise"><div class="kf">{bild}<div class="gang nurjs" hidden><p class="hier" aria-live="polite"></p><div class="knopfreihe"><button class="kn voll" type="button" id="vor">Losgehen</button><button class="kn tanne" type="button" id="rueck" hidden>Zurück</button></div></div></div><ol class="halte">{li}</ol></div>' + (f'<p class="fein">{h(w["unsicher"])}</p>' if w.get('unsicher') else '') + w_ + PL.reden(w, '../../../'))
            else:
                O = w['orte']; far = lambda x: not (34 < x['laenge'] < 36.6) if w['id'] == 'O-propheten' else x['laenge'] < 15; nah, weit = [x for x in O if not far(x)], [x for x in O if far(x)]
                name = lambda X: [{**x, 'ort': x['wer'] if w['id'] == 'O-propheten' else x['ort'], 'art': REICH.get(x.get('wer'), 'x') if w['id'] == 'O-geteiltesreich' else ''} for x in X]
                b = f'<figure>{K.karte(name(nah), "Karte: " + w["titel"], False)}</figure>'
                if weit: b += f'<figure>{K.karte(name(weit) + [{"ort": "Jerusalem", "laenge": 35.234, "breite": 31.777, "art": "x"}] if w["id"] == "O-propheten" else name(weit) + [{"ort": "Rom", "laenge": 12.48, "breite": 41.89, "art": "x"}, {"ort": "Korinth", "laenge": 22.879, "breite": 37.906, "art": "x"}], "Karte: weiter weg", False)}<figcaption>Weiter weg</figcaption></figure>'
                if w['id'] == 'O-geteiltesreich': b += '<p class="legende"><span><i class="ri"></i>Israel</span><span><i class="rj"></i>Juda</span><span><i class="rx"></i>Nachbarn, Grenze, umkämpft</span></p>'
                li = ''.join(f'{ST.ort([x["stelle"]])}<li><div><h2>{h(x["wer"] if w["id"] == "O-propheten" else x["ort"])} <span>{h(x["ort"] if w["id"] == "O-propheten" else x.get("wer", ""))}</span>{UNSICHER if x["lage"] == "unsicher" else ""}</h2><p>{s.ht(x["text"])}</p><p class="st">{s.st([x["stelle"]])}</p></div></li>' for x in O)
                inhalt = s.band(f'<p class="vor">{h(w["hinweis"])}</p><div class="reise"><div class="kf">{b}</div><ul class="halte ohne">{li}</ul></div>{w_}')
            s.seite(f'welt/karten/{w["slug"]}/', f'{w["titel"]} · CLS', inhalt + s.dank(), 'welt', f'Karte: {w["titel"]}', rate)
    def dank(s): return s.band('<p class="fein">Koordinaten: <a href="https://www.openbible.info/geo/">OpenBible.info</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Küsten, Flüsse und Seen: Natural Earth, gemeinfrei. Gezeichnet sind die heutigen Küsten.</p>', 'zart')
    def christlich(s):
        """Christliche Feste: nur der Weg zur Geschichte im Leseplan, die Bibel kennt diese Festtage noch nicht"""
        L = ''
        for t, I in CHRISTLICH: L += f'<div><dt>{t}</dt><dd>' + ', '.join(f'<a href="../../{s.KO.ab[i][1]["adr"]}">{h(s.KO.ab[i][1]["titel"])}</a>' for i in I) + '</dd></div>'
        return f'<div class="text"><h2>Und die christlichen Feste?</h2><p>Weihnachten und Ostern gehen auf Geschichten der Bibel zurück. Die Festtage selbst sind später entstanden, und die Kirchen feiern sie verschieden, manche auch an anderen Tagen. Hier findest du die Geschichte zum Fest.</p><dl class="festweg">{L}</dl></div>'
    def feste(s):
        F = {f['name']: f for f in s.D['feste']['eintraege']}; assert sorted(F) == sorted(n for _, N in FEST for n in N), 'Feste und Jahreszeiten passen nicht zusammen'; s.r = '../../'; o = ''
        punkt = lambda f, k, t: f'<section><h4>{t}</h4><p>{s.ht(f[k]["text"])}</p><p class="st">{s.st(f[k]["stellen"], True)}</p></section>' if k in f else ''
        for i, (t, N) in enumerate(FEST):
            o += f'<section class="festzeit t{i % 4 + 1}"><h2>{t}</h2><ul class="festkarten">'
            for n in N:
                f = F[n]; heute = f'<section><h4>Heute</h4><p>{s.ht(f["heute"])}</p></section>' if f.get('heute') else ''
                o += f'{ST.ort([x for k in ("wann", "was", "wozu", "im_neuen_testament") if k in f for x in f[k]["stellen"]])}<li id="{f["slug"]}">{PL.bild(f["zeichen"], "../../") if "zeichen" in f else ""}<h3>{h(n)}</h3><p class="wann">{s.ht(f["wann"]["text"])}</p>' + (f'<details class="rate"><summary>{h(f["frage"])}<span class="zeig"></span></summary><p>{h(f["antwort"])} <small>{h(f["fragestelle"]["text"])}</small></p></details>' if 'frage' in f else '') + \
                     f'<details class="fach"><summary>Mehr über dieses Fest</summary><div>{punkt(f, "was", "Was geschieht")}{punkt(f, "wozu", "Wozu")}{heute}{punkt(f, "im_neuen_testament", "Im Neuen Testament")}{"<p class=fein>" + s.ht(f["hinweis"]) + "</p>" if f.get("hinweis") else ""}{"<p class=st>Wann: " + s.st(f["wann"]["stellen"], True) + "</p>" if f["wann"]["stellen"] else ""}{s.KO.im_leseplan([x[1:] for x in sorted(f["plan"], key=lambda x: (-x[0], x[1]))[:4 if f["id"] == "F-12" else 3]], "../../")}</div></details></li>'
            o += '</ul></section>'
        s.seite('welt/feste/', 'Feste · CLS', s.band(f'<div class="kreis">{K.jahr(s.jahrpunkte())}<div><h2>Ein Jahr voller Feste</h2><p class="vor">Die Bibel zählt die Monate vom Frühling an. Jeder Monat beginnt mit dem neuen Mond, darum wandern die Feste in unserem Kalender ein wenig.</p><p>Jüdische Familien feiern viele davon bis heute, zu Hause und in der Synagoge. Unter «Heute» steht, was in vielen Familien Brauch ist; nicht alle machen es gleich. Opfer gibt es nicht mehr, seit römische Soldaten im Jahr 70 den Tempel zerstörten.</p></div></div>', 'minze') + s.band(o) + s.band(s.christlich(), 'zart') + s.band(s.KO.jetzt()), 'welt', 'Die Feste der Bibel im Jahreskreis', s.titel(s.ort('Zum Stöbern'), 'Feste', 'Singen, essen, fasten, Hütten bauen: Woran sich Israel beim Feiern erinnert.'))
    def personen(s):
        P = s.leute(); s.r = '../../'; alle = {**ZEIT, **ZEITNT}; Z = [z for z in alle if any(p['zeit'] == z for p in P)]; assert {p['zeit'] for p in P} <= set(alle)
        def zeile(p):
            g = gruppen(p); amt = p.get('amt') or TITEL.get(p['id'], f'König von {p["volk"]}'); amt = amt[0].upper() + amt[1:]; t = ' '.join([p['name'], amt, p.get('text', ''), *(x['text'] + ' ' + s.voll(x) for x in p['stellen'])])
            return f'{ST.ort(p["stellen"])}<li id="{p["id"]}" data-g="{" ".join(g)}" data-n="{h(p["name"])}" data-t="{h(t)}"><details><summary><b>{h(p["name"])}</b><span>{h(amt)}</span></summary><div>{"<p>" + s.ht(p["text"]) + "</p>" if p.get("text") else ""}<p class="st">{s.st(p["stellen"])}</p>{"<p class=fein>" + s.ht(p["hinweis"]) + "</p>" if p.get("hinweis") else ""}{PL.reden(p, "../../")}{s.KO.person_mehr(p, "../../")}</div></details></li>'
        def liste(X): return '<ul class="leute">' + ''.join(map(zeile, X)) + '</ul>'
        o = ''
        for z in Z:
            X = [p for p in P if p['zeit'] == z]
            if z == 'Geteiltes Reich':
                i, j = [p for p in X if p.get('amt', '').startswith('König') and '(Israel)' in p['amt']], [p for p in X if p.get('amt', '').startswith('König') and '(Juda)' in p['amt']]; rest = [p for p in X if p not in i and p not in j]
                teil = f'<div class="reiche"><div><h3>Könige von Israel</h3>{liste(i)}</div><div><h3>Könige von Juda</h3>{liste(j)}</div></div><h3>Und in derselben Zeit</h3>{liste(rest)}'
            else: teil = liste(X)
            zs = KO.GRUPPE.get(z); o += f'<section class="gruppe" id="{s.slug(z)}"><h2>{alle[z]}</h2>' + (f'<p class="im"><a href="../zeit/#{zs}">Was war damals los? Schritt {s.KO.nr[zs]}</a></p>' if zs else '') + f'{teil}</section>'
        wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{k}" aria-pressed="false">{n}</button>' for k, n in [('at', 'Altes Testament'), ('nt', 'Neues Testament')] + [a[:2] for a in AMT if a[0] != 'andere'])
        q = next((x for x in s.F.values() if x['i'][:2] in ('P-', 'H-', 'M-', 'N-')), None)
        zw = ''.join(f'<li><a href="#{p["id"]}"><b>{h(n)}</b><small>{h(x)}</small></a></li>' for n, x in ZWOELF for p in [next(p for p in P if p['name'] in (n, NAMEN.get(n)))])
        s.seite('welt/personen/', 'Wer ist wer? · CLS', s.band(f'<h2>Zwölf, denen du oft begegnest</h2><ul class="zwoelf">{zw}</ul>', 'minze') + s.band(f'<h2>Alle {len(P)} Menschen</h2><div class="suche" hidden><input id="suche" type="search" data-anfang="1" placeholder="Suchen: Name, Amt oder Bibelbuch" aria-label="Personen durchsuchen"><div class="wahl" role="group" aria-label="Amt">{wahl}</div></div><p class="stand" id="stand" data-eins="Person" data-viele="Personen" aria-live="polite">{len(P)} Personen</p><button class="kn tanne nurjs" id="auchbei" type="button" hidden></button><p class="fein">Von vielen erzählt die Bibel auch Krieg und Gewalt. Mit jüngeren Kindern schaust du die Stellen am besten vorher an.</p>{o}') + (s.band(s.quiz('P-,H-,M-,N-', 'Wer bin ich?', 'Aus der ganzen Bibel, quer durcheinander.', q), 'zart') if q else '') + s.band(s.KO.jetzt()), 'welt', 'Menschen aus dem Alten und dem Neuen Testament, mit Rätseln', s.titel(s.ort('Wer war das?'), 'Wer ist wer?', f'{len(P)} Menschen, der Reihe nach: Hirtinnen und Könige, Fischer und Prophetinnen, und manche ohne Namen.'))
    def altneu(s):
        E = s.D['at-im-nt']['eintraege']; s.r = '../../'; GR = []; [GR.append(e['gruppe']) for e in E if e['gruppe'] not in GR]; o = ''
        for g in GR:
            o += f'<section class="gruppe" id="{s.slug(g)}"><h2>{h(g)}</h2><ul class="leute worte">'
            for e in (x for x in E if x['gruppe'] == g):
                t = ' '.join([e['titel'], g, e['erklaerung'], *(x['text'] + ' ' + s.voll(x) for x in e['at'] + e['nt'])]); kurz = lambda S: h(S[0]['text']) + (' …' if len(S) > 1 else '')
                o += f'{ST.ort(e["at"] + e["nt"])}<li id="{e["id"]}" data-g="{" ".join(dict.fromkeys(s.teil(x["usfm"][:3]) for x in e["at"]))}" data-t="{h(t)}"><details><summary><b>{h(e["titel"])}</b><span>{kurz(e["at"])} <i aria-label="aufgenommen in">→</i> {kurz(e["nt"])}</span></summary><div><p>{s.ht(e["erklaerung"])}</p><p class="st">Im Alten Testament: {s.st(e["at"])}</p><p class="st">Im Neuen Testament: {s.st(e["nt"])}</p>{"<p class=fein>" + s.ht(e["hinweis"]) + "</p>" if e.get("hinweis") else ""}{PL.reden(e, "../../")}{s.KO.im_leseplan(e["plan"][:2], "../../")}</div></details></li>'
            o += '</ul></section>'
        P = s.paare(); wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{g[0]}" aria-pressed="false">{g[1]}</button>' for g in s.GR[:4]); q = next((x for x in s.F.values() if x['i'][:2] == 'A-'), None)
        s.seite('welt/alt-im-neuen/', 'Altes Testament im Neuen · CLS', s.band(f'<div class="bogenfeld">{K.boegen(P, s.GR, s.KAP)}</div><p class="vor">Links das Alte Testament, rechts das Neue. Jeder Bogen verbindet zwei Kapitel: Hier greift das Neue Testament ein altes Wort auf. Tippe auf einen Teil.</p><div class="wahl nurjs" role="group" aria-label="Teil des Alten Testaments" hidden>{wahl}</div>', 'minze') + (s.band(s.quiz('A-', 'Alt oder neu?', 'Rätsel aus beiden Testamenten.', q), 'zart') if q else '') + s.band(f'<div class="suche" hidden><input id="suche" type="search" placeholder="Suchen: Thema oder Bibelbuch" aria-label="Stellen durchsuchen"></div><p class="stand" id="stand" data-eins="Verbindung" data-viele="Verbindungen" aria-live="polite">{len(E)} Verbindungen</p>{o}') + s.band(s.KO.jetzt()), 'welt', 'Wo das Neue Testament das Alte zitiert, aufnimmt oder nennt', s.titel(s.ort('Zum Stöbern'), 'Alte Worte, neu gehört', f'Jesus und die ersten Christen leben mit den Schriften Israels. An {len(E)} Stellen siehst du, was sie daraus aufnehmen. Christen nennen diese Schriften Altes Testament, Juden nennen sie Tanach und lesen sie bis heute. Jeder dieser Texte hatte schon vorher etwas zu sagen.'))
TITEL = {'H-001': 'Herrscher in Schinar', 'H-002': 'Könige von Elam, Schinar, Ellasar und Gojim', 'H-006': 'König der Amoriter in Heschbon', 'H-009': 'Könige von Jerusalem, Hebron, Jarmut, Lachisch und Eglon', 'H-020': 'Herrscherin', 'H-024': 'Heerführer aus Kusch'}   # wo «König von …» nicht passt
UNSICHER = ' <small class="uns">Lage unsicher</small>'

