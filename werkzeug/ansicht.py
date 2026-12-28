"""Erzeugt aus inhalte/*.json die lesbaren Ansichten in ansicht/*.md. Aufruf: python3 werkzeug/ansicht.py"""
import json, pathlib
W = pathlib.Path(__file__).resolve().parent.parent
lade = lambda n: json.loads((W / 'inhalte' / f'{n}.json').read_text(encoding='utf-8'))
st = lambda l: '; '.join(s['text'] for s in l)
z = lambda t: str(t).replace('|', '\\|')
def tabelle(kopf, zeilen): return ['| ' + ' | '.join(kopf) + ' |', '|' + '---|' * len(kopf)] + ['| ' + ' | '.join(z(c) for c in r) + ' |' for r in zeilen] + ['']
def kopf(d): return [f"# {d['titel']}", '', d['zweck'], '', '_Erzeugt aus den Daten in `inhalte/`. Änderungen bitte dort machen._', '']
NAME = {'einstieg': 'Einstieg', 'entdecken': 'Entdecken', 'beobachten': 'Beobachten', 'damals': 'Damals', 'weiterdenken': 'Weiterdenken', 'hinweis': 'Hinweis'}
def entdecken():
    d = lade('entdecken'); o = kopf(d)
    for e in d['eintraege']:
        o += [f"## {e['titel']}", '', f"{st(e['stellen'])} · `{e['id']}`{' · ab 12 Jahren' if 'ab' in e else ''}", '']
        for t in e['teile']:
            zu = f" zu {t['zu']}" if 'zu' in t else ''
            o.append(f"- **{NAME[t['art']]}{zu}:** " + (f"{t['frage']} _{t['antwort']}_" if t['art'] == 'entdecken' else t['text']))
        o.append('')
    return o
def leseplan():
    d = lade('leseplan'); o = kopf(d); a = None; T = {x['id']: x['titel'] for r in d['reihen'] for x in r['abschnitte']}
    o += ['**Für heute Abend** (kurz und ohne Hinweis): ' + '; '.join(f'Alter {k}: ' + ', '.join(T[i] for i in v) for k, v in d['heute_abend'].items()), '']
    for r in d['reihen']:
        if r['alter'] != a: a = r['alter']; o += [f"## Alter {a}" if a else '## Alter 0 (bis 2 Jahre)', '']
        o += [f"### {r['titel']}", '']
        for x in r['abschnitte']: o += [f"#### {x['titel']}", '', f"{st(x['stellen'])} · `{x['id']}`{' · 2026 ergänzt' if 'herkunft' in x else ''}", '', x['inhalt'], ''] + ([f"> **{'Vor dem Vorlesen' if r['alter'] < 10 else 'Bevor du liest'}:** {x['hinweis']}", ''] if 'hinweis' in x else []) + [f"- **Damals:** {x['damals']}", f"- **Heute:** {x['heute']}", f"- **Mach was draus:** {x['anregung']}"] + ([f"- **Zeichen:** {', '.join(x['zeichen'])}", f"- **Rate-Frage:** {x['frage']} _{x['antwort']}_ ({x['fragestelle']['text']})", f"- **Zum Mitnehmen:** {x['merkvers']['text']} ({x['merkvers']['wer']}, {x['merkvers']['stelle']['text']})"] + [f"- **Mehr dazu:** {m['stelle']['text']}: {m['satz']}" for m in x['mehr']] if 'frage' in x else []) + ['']
    return o
def raetsel(X):
    Z = [(x['id'], x['frage'], x['antwort'], st([x['fragestelle']])) for x in X if 'frage' in x] + [(x['id'], x['wer_bin_ich']['text'], x['name'], st([x['wer_bin_ich']['stelle']])) for x in X if 'wer_bin_ich' in x]
    return ['', '## Zum Raten', ''] + tabelle(['Kennung', 'Rätsel', 'Antwort', 'Stelle'], Z) if Z else []
def atnt():
    d = lade('at-im-nt'); o = kopf(d); g = {}
    for e in d['eintraege']: g.setdefault(e['gruppe'], []).append(e)
    for k, l in g.items(): o += [f'## {k}', ''] + tabelle(['Stichwort', 'Art', 'Worin der Bezug besteht', 'Neues Testament', 'Altes Testament'], [(e['titel'], e['art'], e['erklaerung'] + (f" _{e['hinweis']}_" if 'hinweis' in e else ''), st(e['nt']), st(e['at'])) for e in l])
    return o + raetsel(d['eintraege'])
def feste():
    d = lade('feste'); o = kopf(d)
    for f in d['eintraege']:
        o += [f"## {f['name']}", ''] + [f"- **{n}:** {f[k]['text']} ({st(f[k]['stellen'])})" if f[k]['stellen'] else f"- **{n}:** {f[k]['text']}" for k, n in (('wann', 'Wann'), ('was', 'Was'), ('wozu', 'Wozu'), ('im_neuen_testament', 'Im Neuen Testament')) if k in f]
        if 'heute' in f: o.append(f"- **Heute:** {f['heute']}")
        if 'hinweis' in f: o.append(f"- **Hinweis:** {f['hinweis']}")
        o.append('')
    return o + raetsel(d['eintraege'])
def aemter():
    d = lade('aemter'); o = kopf(d); g = {}
    for p in d['personen']: g.setdefault(p['zeit'], []).append(p)
    for k, l in g.items(): o += [f'## {k}', ''] + tabelle(['Name', 'Amt', 'Wer', 'Stellen'], [(p['name'], p['amt'], p['text'] + (f" _{p['hinweis']}_" if 'hinweis' in p else ''), st(p['stellen'])) for p in l])
    return o + ['## Herrscher anderer Völker', ''] + tabelle(['Name', 'Volk oder Ort', 'Zeit', 'Wer', 'Stellen', 'Hinweis'], [(h['name'], h['volk'], h['zeit'], h.get('text', ''), st(h['stellen']), h.get('hinweis', '')) for h in d['herrscher']]) + raetsel(d['personen'] + d['herrscher'])
def zeit():
    d = lade('zeit'); o = kopf(d); T = {a['id']: (r['alter'], a['titel']) for r in lade('leseplan')['reihen'] for a in r['abschnitte']}
    for i, x in enumerate(d['schritte'], 1): o += [f"## {i}. {x['titel']}", '', f"_{x['wann']}_ · `{x['id']}`", '', f"{x['text']} ({st(x['stellen'])})", '', f"- **Und sonst in der Welt:** {x['welt']}", f"- **Was offen ist:** {x['offen']}"] + ([f"- **Hier einsteigen:** " + ', '.join(f'{T[e][1]} (Alter {T[e][0]}, `{e}`)' for e in x['einstieg'])] if x['einstieg'] else []) + ['']
    n = {x['id']: i for i, x in enumerate(d['schritte'], 1)}
    return o + ['## Was war zuerst?', ''] + tabelle(['Schritt', 'Ereignis', 'Stelle'], [(n[x['schritt']], x['text'], x['stelle']['text']) for x in d['zuerst']])
BUCHNAME = dict(zip(json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')), '1. Mose|2. Mose|3. Mose|4. Mose|5. Mose|Josua|Richter|Rut|1. Samuel|2. Samuel|1. Könige|2. Könige|1. Chronik|2. Chronik|Esra|Nehemia|Ester|Hiob|Psalmen|Sprüche|Prediger|Hoheslied|Jesaja|Jeremia|Klagelieder|Hesekiel|Daniel|Hosea|Joel|Amos|Obadja|Jona|Micha|Nahum|Habakuk|Zefanja|Haggai|Sacharja|Maleachi|Matthäus|Markus|Lukas|Johannes|Apostelgeschichte|Römer|1. Korinther|2. Korinther|Galater|Epheser|Philipper|Kolosser|1. Thessalonicher|2. Thessalonicher|1. Timotheus|2. Timotheus|Titus|Philemon|Hebräer|Jakobus|1. Petrus|2. Petrus|1. Johannes|2. Johannes|3. Johannes|Judas|Offenbarung'.split('|')))
def buecher():
    d = lade('buecher'); o = kopf(d); T = {a['id']: (r['alter'], a['titel']) for r in lade('leseplan')['reihen'] for a in r['abschnitte']}
    for b in d['buecher']: o += [f"## {BUCHNAME[b['buch']]}", '', f"_{b['art']}_ · `{b['id']}`", '', b['kern'], ''] + ([f"- **Für wen:** {b['fuer_wen']}"] if b.get('fuer_wen') else []) + [f"- **Hier anfangen:** {T[b['anfangen']][1]} (Alter {T[b['anfangen']][0]}): {b['warum']}"] + ([f"- **Hinweis:** {b['hinweis']}"] if b.get('hinweis') else []) + [f"- **Rätsel ({b['stufe']}):** {b['raetsel']} ({st(b['raetselstellen'])})", '']
    return o
def personen_at(): return personen_nt('personen-at')
def personen_nt(n='personen-nt'):
    d = lade(n); o = kopf(d); g = {}
    for p in d['personen']: g.setdefault(p['zeit'], []).append(p)
    for k, l in g.items(): o += [f'## {k}', ''] + tabelle(['Name', 'Wer', 'Was die Bibel erzählt', 'Stellen'], [(p['name'], p['amt'], p['text'] + (f" _{p['hinweis']}_" if 'hinweis' in p else ''), st(p['stellen'])) for p in l])
    return o + raetsel(d['personen'])
def karten():
    d = lade('karten'); Z = {z['id']: z['titel'] for z in lade('zeit')['schritte']}; o = kopf(d) + [f"Koordinaten: {d['koordinaten']}", '']
    lage = lambda s: f"{s['breite']}, {s['laenge']} ({s['lage']})" if 'breite' in s else s['lage']
    o += ['## Wege', '']
    for w in d['wege']: o += [f"### {w['titel']}", '', f"_{Z[w['zeit']]}_ · `{w['id']}`", '', w['worum'], ''] + ([f"> **Bevor du losgehst:** {w['hinweis']}", ''] if w.get('hinweis') else []) + ([f"_Unsicher: {w['unsicher']}_", ''] if w.get('unsicher') else []) + tabelle(['Ort', 'Stelle', 'Was geschieht', 'Lage'], [(s['ort'], s['stelle']['text'], s['text'], lage(s)) for s in w['stationen']])
    o += ['## Orte ohne Weg', '']
    for e in d['ortsebenen']: o += [f"### {e['titel']}", '', e['hinweis'], ''] + tabelle(['Ort', 'Wer', 'Stelle', 'Bemerkung', 'Lage'], [(s['ort'], s.get('wer', ''), s['stelle']['text'], s['text'], lage(s)) for s in e['orte']])
    return o + ['## Entfernungen ab Jerusalem (Luftlinie)', ''] + tabelle(['Ort', 'Kilometer', 'Stelle'], [(e['ort'], e['luftlinie_km'], e['stelle']['text']) for e in d['entfernungen_ab_jerusalem']]) + raetsel(d['wege'] + d['ortsebenen'])
def lesepfade():
    d = lade('lesepfade'); o = kopf(d) + [d['zitate'], '']; q = {x['id']: i for i, x in enumerate(d['quellen'], 1)}
    ref = lambda x: ''.join(f" [{q[i]}]({next(y['link'] for y in d['quellen'] if y['id'] == i)})" for i in x.get('quellen', []))
    for p in d['pfade']:
        o += [f"## {p['titel']}", '', f"*{p['untertitel']}* · `{p['id']}`", '', p['einleitung'], '']
        for n, s in enumerate(p['stationen'], 1):
            o += [f"### {n}. {s['titel']}", '', f"{st(s['stellen'])} · `{s['id']}`", ''] + ([f"> «{s['zitat']['text']}» ({s['zitat']['stelle']['text']})", ''] if 'zitat' in s else [])
            o += [f"- **{NAME[t['art']]}:** " + (f"{t['frage']} _{t['antwort']}_" if t['art'] == 'entdecken' else t['text']) + ref(t) for t in s['teile']] + ['']
        if 'vergleich' in p: o += [f"### {p['vergleich']['titel']}", ''] + tabelle(p['vergleich']['kopf'], p['vergleich']['zeilen'])
        if 'fuer_kleine_kinder' in p: k = p['fuer_kleine_kinder']; o += ['### Für kleine Kinder erzählt', '', f"_{k['hinweis']}_", '', k['text'], '', f"Frage dazu: {k['frage']}", '']
        o += ['### Zum Schluss', '', p['schluss'], '', '### Verschieden verstanden', ''] + [f"- **{l['titel']}{'' if l['titel'].endswith('?') else ':'}** {l['text']}{ref(l)}" for l in p['lesarten']] + ['']
        if 'hinweis' in p: o += [f"**Hinweis:** {p['hinweis']}", '']
    return o + ['## Quellen', ''] + [f"{i}. [{x['angabe']}]({x['link']})" for i, x in enumerate(d['quellen'], 1)]
def kurzpfade():
    d = lade('kurzpfade'); o = kopf(d)
    for k in d['pfade']:
        o += [f"## {k['titel']}", '', f"*{k['kurz']}* · ab {k['ab']} Jahren · `{k['id']}`", '', k['einleitung'], ''] + ([f"> **Bevor du liest:** {k['hinweis']}", ''] if k.get('hinweis') else [])
        for n, s in enumerate(k['stationen'], 1): o += [f"{n}. **{s['titel']}** ({s['stelle']['text']}): {s['satz']} {s['frage']} _{s['antwort']}_"]
        t = k['streit']; o += ['', f"- **Was meinst du?** {t['frage']} Einerseits: {t['a']} Andererseits: {t['b']}", f"- **Mach was draus:** {k['anregung']}", f"- **Zum Mitnehmen:** {k['merkvers']['text']} ({k['merkvers']['wer']}, {k['merkvers']['stelle']['text']})", '']
    return o
ANSICHTEN = {'entdecken': entdecken, 'lesepfade': lesepfade, 'kurzpfade': kurzpfade, 'leseplan': leseplan, 'at-im-nt': atnt, 'feste': feste, 'aemter': aemter, 'personen-at': personen_at, 'personen-nt': personen_nt, 'zeit': zeit, 'buecher': buecher, 'karten': karten}
text = lambda n: '\n'.join(ANSICHTEN[n]()).rstrip() + '\n'
if __name__ == '__main__':
    for n in ANSICHTEN: (W / 'ansicht' / f'{n}.md').write_text(text(n), encoding='utf-8'); print(f'ansicht/{n}.md')
