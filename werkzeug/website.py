"""Baut aus inhalte/*.json und website/ die fertige Website nach dist/. Aufruf: python3 werkzeug/website.py"""
import json, pathlib, re, shutil, sys, unicodedata
from html import escape as h
import abdeckung as AB, bibeltext as BT, lesepfade as LP, levelbible as LB, mitlesen as ML, plan as PL, projekte as PR, sammlungen as SA, stellen as ST
W = pathlib.Path(__file__).resolve().parent.parent; Q = W / 'website'; Z = W / 'dist'
lade = lambda n: json.loads((W / 'inhalte' / f'{n}.json').read_text(encoding='utf-8'))
BUCH, CODE, NAME = ST.BUCH, ST.CODE, ST.NAME
GRUPPEN = [('mose', '1. bis 5. Mose', 0, 5),
           ('geschichte', 'Josua bis Ester', 5, 17),
           ('weisheit', 'Hiob, Psalmen und Weisheit', 17, 22),
           ('propheten', 'Die Propheten', 22, 39),
           ('evangelien', 'Die Evangelien', 39, 43),
           ('briefe', 'Apostelgeschichte, Briefe, Offenbarung', 43, 66)]
START = 'F-001'   # Frage, die ohne Skript auf der Startseite steht; sonst zieht website/skript.js zufällig aus allen (fragen.json)
# Entdecken: je Teil der Bibel eine Frage aus einem Impuls (Titel, Frage)
FELDER = [('Müde Arme', 'Worauf sitzt Mose, als ihm die Arme schwer werden?'), ('Ein Haus für Gott', 'Salomo baut einen Tempel. Welche Geräusche hört man auf dieser Baustelle nicht?'), ('Alles hat seine Zeit', 'Weinen und lachen, pflanzen und ausreissen: Wie viele solche Paare stehen in Prediger 3,2–8?'),
          ('Jeremia in der Zisterne', 'Womit schützt Ebed-Melech Jeremias Arme vor den Seilen?'), ('Bartimäus', 'Was wirft Bartimäus weg, als Jesus ihn ruft?'), ('Zeltmacher in Korinth', 'Wer musste Rom verlassen und wohnt jetzt in Korinth?')]
def ht(t): return hilfe(t).replace('</a> (Schweiz, Tag und Nacht)', '</a> (Schweiz, Tag und Nacht, auch schriftlich: <a href="https://www.147.ch/">147.ch</a>)')
def hilfe(t): return re.sub(r'(?<!Ps )(?<!Psalm )(?<![\d,–])((?:Nummer )?(14[237]))\b(?!,\d|–)', r'<a href="tel:\2">\1</a>', nb(t))   # Hilfe für Kinder und Jugendliche (Schweiz): am Smartphone direkt anrufen
def nb(t): return re.sub(r'\b(?:\d?[A-ZÄÖÜ][a-zäöü]+ )?\d+,\d+(?:[–.]\d+)*(?:,\d+)?', lambda m: f'<span class="nb">{m[0]}</span>' if ' ' in m[0] or '–' in m[0] else m[0], h(t))   # Stellenangaben im Text nicht umbrechen
TEIL = {'einstieg': 'Einstieg', 'entdecken': 'Entdecken', 'beobachten': 'Beobachten', 'damals': 'Damals', 'weiterdenken': 'Weiterdenken', 'hinweis': 'Gut zu wissen'}
ZEICHEN = re.sub(r' (role|aria-label|fill)="[^"]*"', '', (Q / 'schriftzug.svg').read_text(encoding='utf-8').strip()).replace('<svg', '<svg aria-hidden="true"')
def slug(t):
    t = t.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()).strip('-')
buch = lambda s: s['usfm'][:3]
voll = lambda s: NAME[buch(s)] + ' ' + s['text'].split(' ', 1)[1]
def link(s):
    """Adresse für ein href="…" und, was daneben steht. Das Fenster mit dem Text kommt von Level Bible (FENSTER)"""
    k, _ = ST.teile(s); return f'bibel:{s["text"]}', '' if k in ST.VORHANDEN else 'Lutherbibel'
def uebersetzt():
    """Wie viel Level Bible schon übersetzt hat, für «Über uns». Ist die ganze Bibel da, fällt die Lutherbibel als Ersatz von selbst weg"""
    F = [('die ' if k == 'LAM' else '') + NAME[k] for k in CODE if k not in ST.VORHANDEN]
    if not F: return 'Übersetzt ist die ganze Bibel.'
    N = F if len(F) < 5 else F[:2]; namen = N[0] if len(N) == 1 else ', '.join(N[:-1]) + ' und ' + N[-1]
    return f'''Übersetzt sind {len(CODE) - len(F)} der {len(CODE)} Bücher{", darunter das ganze Neue Testament" if ST.VORHANDEN >= set(CODE[39:]) else ""}. Noch nicht dabei {"ist" if len(F) == 1 and namen[:4] != "die " else "sind"} {"zum Beispiel " if len(F) > 4 else ""}{namen}. Dort führt das Fenster zur Lutherbibel auf <a href="https://www.bibleserver.com/">bibleserver.com</a>.'''
def aussen(s): return ST.adresse(*ST.teile(s))   # wo schon dabeisteht, wohin es geht
def verse(s):
    a, _, b = s['usfm'].partition('-'); (k, c, v), (_, d, w) = a.split('.'), (b or a).split('.'); c, v, d, w = int(c), int(v), int(d), int(w); o = set()
    while (c, v) <= (d, w):
        o.add((k, c, v)); v += 1
        if v > BUCH[k]['verse'][c - 1]: c, v = c + 1, 1
    return o
ANSICHT = (Q / 'ansicht.js').read_text(encoding='utf-8').split('\n', 1)[1].strip()  # ohne Kommentarzeile, steht direkt im Seitenkopf
KNOPF = '<button class="ansicht" type="button" aria-label="Ansicht wechseln"><svg class="mond" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7z"/></svg><svg class="sonne" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4"/></svg></button>'
POST = 'team@clslife.org'
FENSTER = f'<script defer src="{LB.ADRESSE}bibelstelle.js" data-name="HERR"></script>'   # öffnet jeden Link mit data-b auf der Seite (docs/BIBELSTELLEN.md); unsere Worte und Farben dafür: skript.js, stil.css
def seite(pfad, titel, inhalt, aktiv='', beschreibung='', kopf=''):
    """kopf = Inhalt im Magenta-Feld unter der Navigation"""
    inhalt, kopf = ST.verlinke(inhalt), ST.verlinke(kopf)   # jede Bibelstelle ein Link
    r = '/' if pfad == '404.html' else '../' * pfad.count('/'); nav = ''.join(f'<a href="{r}{p}/"{" aria-current=page" if p == aktiv else ""}>{n}</a>' for p, n in (('leseplan', 'Leseplan'), ('lesepfade', 'Lesepfade'), ('entdecken', 'Entdecken'), ('raten', 'Raten'), ('welt', 'Welt')))
    t = f'''<!doctype html>
<html lang="de-CH"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(titel)}</title>
<meta name="description" content="{h(beschreibung or 'Geschichten der Bibel zum Lesen, Raten und Weiterdenken, für jedes Alter und ohne Vorwissen.')}"><meta name="robots" content="noindex"><meta name="theme-color" content="#cd0067"><script>{ANSICHT}</script>
<link rel="icon" href="{r}zeichen.svg" type="image/svg+xml"><link rel="stylesheet" href="{r}stil.css"></head><body>
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<div class="feld"><header class="kopf"><div class="innen"><a class="marke" href="{r or './'}" aria-label="CLS, zur Startseite">{ZEICHEN}<span>Christliche<br>Lebensschulung</span></a><nav aria-label="Hauptmenü">{nav}</nav>{KNOPF}</div></header>
{kopf}</div>
<main id="inhalt"{' class=leer' if not inhalt else ''}>{inhalt}</main>
<footer class="fuss tief"><div class="innen"><div>{ZEICHEN}<p>Christliche Lebensschulung</p></div><div><p>Entwurf vom Dezember 2026. Die Inhalte sind am Bibeltext geprüft.</p><a href="{r}hilfe/">Hilfe holen: 147, 143, 142</a><a href="{r}ueber/">Über uns</a><a href="mailto:{POST}">{POST}</a><a href="{r}projekte/">Level Bible und Zakkai</a><a href="{r}impressum/">Impressum und Datenschutz</a></div></div></footer>
{FENSTER}<script src="{r}skript.js"></script></body></html>
'''
    p = Z / pfad if pfad.endswith('.html') else Z / pfad / 'index.html' if pfad else Z / 'index.html'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding='utf-8')
def titel(ueber, h1, vor='', mehr='', klasse=''): return f'<div class="titel {klasse}"><div class="innen">{ueber}<h1>{h1}</h1>{f"<p class=vor>{vor}</p>" if vor else ""}{mehr}</div></div>'
band = lambda x, k='': f'<section class="band {k}"><div class="innen">{x}</div></section>'

def bauen():
    if Z.exists(): shutil.rmtree(Z)
    Z.mkdir(); shutil.copytree(Q / 'schriften', Z / 'schriften')
    ST.VORHANDEN.update(LB.buecher())
    for n in ('stil.css', 'skript.js', 'mitlesen.css', 'mitlesen.js', 'zeichen.svg'): shutil.copy(Q / n, Z / n)
    (Z / 'zeichensatz.svg').write_text(PL.satz(), encoding='utf-8')
    E = lade('entdecken')['eintraege']; R = lade('leseplan')['reihen']; PF = lade('lesepfade'); KP = lade('kurzpfade')['pfade']; ALTER = sorted({r['alter'] for r in R}); PL.adressen(R, slug)
    for k in KP: k['slug'] = slug(k['titel'])
    for e in E: e['slug'] = slug(e['titel']); e['v'] = set().union(*map(verse, e['stellen'])); e['haupt'] = verse(e['stellen'][0]); e['plan'] = []
    assert len({e['slug'] for e in E}) == len(E), 'Titel doppelt'
    NACH = {e['titel']: e for e in E}; ID = {e['id']: e for e in E}
    # Ein Impuls gehört zu einem Abschnitt im Leseplan, wenn seine erste Stelle mindestens zur Hälfte darin liegt
    for r in R:
        for a in r['abschnitte']:
            v = set().union(*map(verse, a['stellen'])); a['impulse'] = [e for e in E if len(e['haupt'] & v) * 2 >= len(e['haupt']) and r['alter'] >= e.get('ab', 0)]
            for e in a['impulse']: e['plan'].append(r) if r not in e['plan'] else None
    # Ein Abschnitt im Leseplan und eine Station gehören zusammen, wenn die Stelle der Station mindestens zur Hälfte darin liegt
    for x in PF['pfade']:
        x['slug'] = slug(x['titel'])
        for st in x['stationen']: st['v'] = set().union(*map(verse, st['stellen'])); st['plan'] = []
    for r in R:
        for a in r['abschnitte']:
            v = set().union(*map(verse, a['stellen'])); a['pfade'] = []
            for x in PF['pfade']:
                for i, st in enumerate(x['stationen'], 1):
                    if len(st['v'] & v) * 2 >= len(st['v']): st['plan'].append((r['alter'], a)); a['pfade'].append((x, i))
    WT = SA.Welt({k: lade(k) for k in ('at-im-nt', 'feste', 'aemter', 'personen-at', 'personen-nt', 'karten', 'zeit', 'buecher')}, NAME, CODE, {k: len(b['verse']) for k, b in BUCH.items()}, GRUPPEN, slug, dict(seite=seite, band=band, titel=titel, voll=voll, link=link, ht=ht, verse=verse)); WT.verweise(R)
    gruppe = lambda g: [e for e in E if g[2] <= CODE.index(buch(e['stellen'][0])) < g[3]]
    def stufen(p, jetzt=None): return '<div class="stufen">' + ''.join(f'<a href="{p}{i}/" aria-label="Leseplan für Alter {i}" style="--i:{i};--h:{(i / 15) ** 1.6:.3f}"{" aria-current=page" if i == jetzt else ""}>{i}</a>' for i in ALTER) + '</div>'

    # Startseite
    fr = [{'i': x['id'], 'f': x['frage'], 'a': x['antwort'], 's': '; '.join(s['text'] for s in x['stellen']), 't': ID[x['impuls']]['titel'], 'u': f"entdecken/{ID[x['impuls']]['slug']}/"} for x in lade('fragen')['eintraege']]
    # Dazu die Rate-Fragen aus dem Leseplan (k: für Kleine, g: für Grosse) und Geschichten, die man an drei Zeichen erkennt (z)
    for x in (x for r in R for x in r['abschnitte'] if 'frage' in x):
        g = {'g': 'k' if x['reihe']['alter'] < 6 else 'g' if x['reihe']['alter'] > 9 else 'm'}
        fr.append({'i': x['id'], 'f': x['frage'], 'a': x['antwort'], 's': x['fragestelle']['text'], 't': x['titel'], 'u': x['adr'], **g})
        if x.get('raten'): fr.append({'i': 'Z' + x['id'][1:], 'z': x['zeichen'], 'a': x['titel'], 's': x['stellen'][0]['text'], 't': x['titel'], 'u': x['adr'], **g})
    for k in KP:
        for n, x in enumerate(k['stationen'], 1): fr.append({'i': f"{k['id']}-{n}", 'f': x['frage'], 'a': x['antwort'], 's': x['fragestelle']['text'], 't': k['titel'], 'u': f"lesepfade/{k['slug']}/#s{n}", 'g': 'g'})
    fr += WT.fragen(); q = next(x for x in fr if x['i'] == START); (Z / 'fragen.json').write_text(json.dumps([{'b' if k == 's' else k: ST.fuer_js(v) if k == 's' else v for k, v in x.items()} for x in fr], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    kopf = f'''<div class="buehne"><div class="innen"><div class="frage" id="fragen"><p class="wozu">Geschichten der Bibel zum Lesen, Raten und Weiterdenken. Für jedes Alter, auch wenn du die Bibel nicht kennst.</p><h1>Rate mal</h1><p class="gross" id="frage">{h(q['f'])}</p><span class="bild" id="drei"></span>
<div class="knoepfe"><button class="kn nurjs" id="zeig" aria-expanded="false" aria-controls="antwort" hidden>Antwort zeigen</button><button class="kn leise nurjs" id="naechste" hidden>Andere Frage</button><a class="mehrr" href="raten/">Rätselrunde spielen</a></div>
<div class="antwort" aria-live="polite"><div id="antwort"><p id="loesung">{h(q['a'])}</p><p class="wo"><span id="ort">{h(q['s'])}</span> · <a id="mehr" href="{q['u']}">{h(q['t'])}</a></p></div></div></div>
<div class="treppe"><div class="txt"><h2>Leseplan nach Alter</h2><p>Raten, vorlesen, etwas daraus machen. Ab 10 Jahren auch zum Selberlesen. Tippe auf ein Alter.</p></div>{stufen('leseplan/')}</div></div></div>'''
    felder = ''
    for (g, (t, frage), f) in zip(GRUPPEN, FELDER, (1, 2, 3, 4, 1, 2)):
        assert any(x.get('frage') == frage for x in NACH[t]['teile']), f'Frage nicht gefunden: {frage}'
        felder += f'<li class="f{f}"><h3><a href="?teil={g[0]}">{g[1]}<span>{len(gruppe(g))} Impulse</span></a></h3><a class="gross" href="{NACH[t]["slug"]}/">{h(frage)}</a></li>'
    alle = [x for r in R for x in r['abschnitte']]; G = AB.stand(alle)
    tueren = band('''<h2>Wo möchtest du anfangen?</h2><ul class="tueren"><li class="t1"><a href="leseplan/"><span class="bild"><svg><use href="zeichensatz.svg#kind"/></svg><svg><use href="zeichensatz.svg#buch"/></svg></span><b>Mit Kindern lesen</b><span>Raten, vorlesen, etwas daraus machen: Geschichten für jedes Alter von 0 bis 15.</span></a></li><li class="t2"><a href="lesepfade/"><span class="bild"><svg><use href="zeichensatz.svg#frage"/></svg><svg><use href="zeichensatz.svg#weg"/></svg></span><b>Einer Frage nachgehen</b><span>Wohin mit der Angst? Wer hält zu mir? Lesepfade für Jugendliche und Erwachsene.</span></a></li><li class="t4"><a href="welt/zeit/"><span class="bild"><svg><use href="zeichensatz.svg#tuer"/></svg><svg><use href="zeichensatz.svg#wegweiser"/></svg></span><b>Die Bibel kennenlernen</b><span>Die ganze Geschichte in elf Schritten. Du brauchst nichts zu wissen.</span></a></li></ul><form class="suchfeld" action="leseplan/" method="get"><label for="wonach">Suchst du etwas Bestimmtes?</label><input id="wonach" type="search" name="q" placeholder="Noah, Weihnachten, Angst"><button class="kn tanne">Suchen</button></form>''')
    inhalt = tueren + \
        (band(f'<h2>Hast du dich das auch schon gefragt?</h2><p class="vor">Lesepfade gehen einer Frage nach, von Geschichte zu Geschichte.</p>{LP.karten(KP[:8], "lesepfade/", "")}<p class="knopfzeile"><a class="kn voll" href="lesepfade/">Alle Lesepfade</a></p>') if KP else '') + \
        PR.start(lambda x: band(x, 'zart')) + \
        band('''<h2>Was dasteht, und was offen bleibt</h2><div class="drei vier" style="margin-top:26px"><div><h3>Beim Text bleiben</h3><p>Die Antworten stehen im Bibeltext. Was wir von anderswo wissen, steht unter «Damals».</p></div><div><h3>Offen fragen</h3><p>«Weiterdenken» hat keine Lösung. Du darfst anders denken als die Person neben dir.</p></div><div><h3>Schwieriges zeigen</h3><p>Gewalt, Strafen und Wunder kommen vor. Lesen Kirchen einen Text verschieden, steht das ohne Wertung da.</p></div><div><h3>Frei bleiben</h3><p>Keine Anmeldung, keine Punkte, nichts zum Abliefern. Niemand wird gedrängt.</p></div></div>''') + \
        band(f'<h2>Beim Lesen hängen geblieben?</h2><p class="vor">Karten, Menschen, Zeiten und Bücher der Bibel. Von jedem Abschnitt im Leseplan führt ein Weg hierher und wieder zurück.</p>{WT.kacheln("welt/", "")}') + \
        band(f'''<div class="bibel">{AB.kasten_text(G, 'leseplan/')}{AB.feld(G)}</div>''', 'minze') + \
        band(f'''<div class="text"><h2>Wer sind wir?</h2><p>Die Christliche Lebensschulung CLS ist ein gemeinnütziger Verein aus Zürich. Wir möchten, dass Kinder, Jugendliche und Erwachsene die Bibel entdecken können, mit Freude und in ihrem Tempo.</p><p class="knopfzeile"><a class="kn voll" href="ueber/">Über uns</a></p></div>''')
    seite('', 'Geschichten der Bibel: lesen, raten, weiterdenken · CLS', inhalt, kopf=kopf)

    # Entdecken: Übersicht
    ab = lambda e: f' · ab {e["ab"]} Jahren' if 'ab' in e else ''
    text = lambda e: ' '.join([e['titel'], *(s['text'] + ' ' + voll(s) for s in e['stellen']), *(t.get('text') or t['frage'] for t in e['teile'])])
    liste = ''.join(f'<section class="gruppe klapp" id="{g[0]}"><details><summary><h2>{g[1]}</h2><span>{len(gruppe(g))}</span></summary><ul class="impulse">' + ''.join(f'<li data-t="{h(text(e))}"><a href="{e["slug"]}/"><b>{h(e["titel"])}</b><span>{h(voll(e["stellen"][0]))}{ab(e)}</span></a></li>' for e in gruppe(g)) + '</ul></details></section>' for g in GRUPPEN)
    wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{g[0]}" aria-pressed="false">{g[1]}</button>' for g in GRUPPEN)
    seite('entdecken/', 'Entdecken · CLS', f'<ul class="felder">{felder}</ul>' + band(f'<div class="suche" hidden><input id="suche" type="search" placeholder="Suchen: Name, Ort oder Bibelbuch" aria-label="Impulse durchsuchen"><div class="wahl" role="group" aria-label="Teil der Bibel">{wahl}</div></div><p class="stand" id="stand" aria-live="polite">{len(E)} Impulse</p>{liste}'), 'entdecken',
          kopf=titel('', 'Entdecken', f'{len(E)} kurze Fragen und Beobachtungen zu Geschichten der Bibel. Such dir einen Titel aus. Was du zuerst lesen kannst, steht auf jeder Seite.'))
    # Entdecken: jeder Impuls
    for i, e in enumerate(E):
        def teil(t):
            zu = f' <span>{h(t["zu"])}</span>' if 'zu' in t else ''; k = f'<h2>{TEIL[t["art"]]}{zu}</h2>'
            if t['art'] == 'entdecken': return f'<section class="teil entdecken">{k}<details><summary>{h(t["frage"])}<span class="zeig"></span></summary><p class="loesung">{h(t["antwort"])}</p></details></section>'
            if t['art'] == 'hinweis': return PL.notiz(ht(t['text']))
            return f'<section class="teil {t["art"]}">{k}<p>{h(t["text"])}</p></section>'
        teile = sorted(e['teile'], key=lambda t: {'einstieg': 0, 'hinweis': 1, 'weiterdenken': 3}.get(t['art'], 2))
        lies = '<aside class="seit"><div class="lies"><h2>Zuerst lesen</h2><ul>' + ''.join('<li><a href="{}">{}<small>{}</small></a></li>'.format(h(link(s)[0]), h(voll(s)), link(s)[1]) for s in e['stellen']) + '</ul></div>'
        if e['plan']: lies += '<div class="lies plan"><h2>Im Leseplan</h2><ul>' + ''.join(f'<li><a href="../../leseplan/{r["alter"]}/#{r["id"]}">{h(r["titel"])}<small>Alter {r["alter"]}</small></a></li>' for r in e['plan'][:4]) + '</ul></div>'
        vor, nach = E[i - 1] if i else None, E[i + 1] if i + 1 < len(E) else None
        weiter = '<nav class="weiter" aria-label="Weitere Impulse">' + (f'<a href="../{vor["slug"]}/"><small>Vorheriger Impuls</small>{h(vor["titel"])}</a>' if vor else '') + (f'<a class="r" href="../{nach["slug"]}/"><small>Nächster Impuls</small>{h(nach["titel"])}</a>' if nach else '') + '</nav>'
        seite(f'entdecken/{e["slug"]}/', f'{e["titel"]} · CLS', band(f'{ST.ort(e["stellen"])}<div class="impuls"><div class="teile">{"".join(map(teil, teile))}</div>{lies}</aside></div>{weiter}{PL.reden(e, "../../")}'), 'entdecken', f'Impuls zu {voll(e["stellen"][0])}',
              titel('<a class="ort" href="../">Entdecken</a>', h(e['titel']), h(voll(e['stellen'][0]) + ab(e))))

    # Leseplan: Übersicht
    zahl = sum(len(r['abschnitte']) for r in R)
    ueb = ''.join(f'<div class="zeile"><div><h3><a href="{a}/">{"Alter " + str(a)}</a></h3><p>{sum(len(r["abschnitte"]) for r in R if r["alter"] == a)} Abschnitte</p></div><ul>' + ''.join(f'<li><a href="{a}/#{r["id"]}">{h(r["titel"])}</a></li>' for r in R if r['alter'] == a) + '</ul></div>' for a in ALTER)
    seite('leseplan/', 'Leseplan · CLS', band(f'<div id="plansuche" hidden><input type="search" placeholder="Suchen: Name, Ort, Thema" aria-label="Leseplan durchsuchen"><p class="stand" aria-live="polite"></p><ul class="treffer"></ul></div><div id="alle">{ueb}</div>') + band(f'''<div class="bibel">{AB.kasten_text(G, '')}{AB.feld(G)}</div>''', 'minze'), 'leseplan',
          kopf=titel('', 'Leseplan', f'{zahl} Bibelabschnitte in {len(R)} Reihen, jeder mit einem Rätsel, einem Vers zum Mitnehmen und einer Idee, was man daraus machen kann. Das Alter ist ein Vorschlag.', f'<div class="alter">{stufen("")}</div>', 'mit'))
    # Leseplan: jedes Alter und jeder Abschnitt, Rätselrunde
    WZ = dict(seite=seite, band=band, titel=titel, voll=voll, link=link, aussen=aussen, ht=ht, TEIL=TEIL, streifen=WT.KO.streifen)
    PL.bauen(R, G, ALTER, stufen, {**WZ, 'verse': verse, 'kurzpfad': {k['id']: k for k in KP}, 'abend': lade('leseplan')['fuer_heute'], 'hier': lambda x, s, T=BT.lade(): BT.hier(x, T, verse, voll, s), 'abendzeile': lambda x, T=BT.lade(): f'{len(set().union(*map(verse, x.get("kern", x)["stellen"])))} Verse · ' + ('Text auf der Seite' if BT.da(x, T, verse) else 'in der Lutherbibel')}); PL.raten(fr, R, WZ)
    # Suche über alle Abschnitte und Lesepfade: Titel, Unterzeile, Adresse, Namen mit Kapiteln («Psalmen 23»), Inhalt
    def kapitel(s):
        t = s['text'].split(' ', 1)[1]; n = NAME[buch(s)]; return [n, *(f'{n} {k}' for k in dict.fromkeys(re.findall(r'(\d+),', t) if ',' in t else re.findall(r'\d+', t) if len(BUCH[buch(s)]['verse']) > 1 else ['1']))]
    def zeile(x): return [x['titel'], '; '.join(s['text'] for s in x['stellen'][:2]) + (' …' if len(x['stellen']) > 2 else '') + f" · Alter {x['reihe']['alter']}", x['adr'][len('leseplan/'):], ' | '.join(dict.fromkeys([*(k for s in x['stellen'] for k in kapitel(s)), *(p['name'] for p in x['wer']), *(o for o, *_ in x['wo'])])), re.sub(r'\[\[.*?\]\]', '', x['inhalt'])]
    (Z / 'leseplan.json').write_text(json.dumps([*map(zeile, alle), *([k['titel'], 'Lesepfad · ' + k['kurz'], f"../lesepfade/{k['slug']}/", '', k['kurz']] for k in KP), *WT.suchzeilen()], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    # Leseplan: Abdeckung der Bibel
    seite('leseplan/abdeckung/', 'Abdeckung der Bibel · CLS', AB.seite(R, G, NAME, [g[:4] for g in GRUPPEN], band, WT.KO.B), 'leseplan', 'Welche Kapitel der Bibel der CLS-Leseplan von 0 bis 15 Jahren abdeckt',
          titel('<a class="ort" href="../">Leseplan</a>', 'Wie viel Bibel ist das?', '', AB.regler(R), 'mit'))

    # Karten, Feste, Personen, Altes Testament im Neuen
    WT.bauen(fr)

    # Lesepfade
    LP.kurz_bauen(KP, WZ); LP.bauen(PF, WZ, KP)

    # Rückmeldungen für Eingeladene
    ML.bauen(lade('mitlesen'), WZ)

    # Hilfe: von jeder Seite aus mit einem Tipp erreichbar. Nummern geprüft am 29. Dezember 2026, Belege in QUELLEN.md
    seite('hilfe/', 'Hilfe holen · CLS', band(f'''<div class="text hilfe"><h2>Schweiz</h2><ul class="nummern">
<li><a href="tel:147">147</a><div><b>Für Kinder und Jugendliche</b><p>Pro Juventute. Telefon, WhatsApp und Mail, Tag und Nacht, kostenlos und vertraulich. <a href="https://www.147.ch/">147.ch</a></p></div></li>
<li><a href="tel:143">143</a><div><b>Für Erwachsene</b><p>Die Dargebotene Hand. Telefon Tag und Nacht, ohne deinen Namen. Dazu Chat und Mail. <a href="https://www.143.ch/">143.ch</a></p></div></li>
<li><a href="tel:142">142</a><div><b>Wenn dir jemand Gewalt antut</b><p>Opferhilfe, Tag und Nacht, kostenlos und vertraulich. Auch für Angehörige.</p></div></li>
<li><a href="tel:117">117</a><div><b>Bist du jetzt in Gefahr?</b><p>Polizei: 117. Ambulanz: <a href="tel:144">144</a>.</p></div></li></ul>
<h2>Österreich und Deutschland</h2><p>In Österreich erreichst du unter <a href="tel:147">147</a> Rat auf Draht, Tag und Nacht. In Deutschland hilft das Kinder- und Jugendtelefon <a href="tel:116111">116 111</a>, Montag bis Samstag am Nachmittag.</p>
<h2>Gut zu wissen</h2><p>Was dir jemand antut, ist nie deine Schuld.</p><p>Erzähl es einem Menschen, dem du vertraust. Glaubt dir die erste Person nicht, sag es der nächsten. Das gilt auch, wenn es jemand aus der Familie oder aus der Kirche ist.</p></div>'''), 'hilfe', 'Telefonnummern für Kinder, Jugendliche und Erwachsene, wenn es dir nicht gut geht', titel('', 'Hilfe holen', 'Du musst nicht wissen, ob es schlimm genug ist. Ruf einfach an.'))
    # Wenn Kinder fragen: verlinkt von jedem Alter bis 9
    KF = lade('kinderfragen'); seite('kinderfragen/', 'Wenn Kinder fragen · CLS', band(f'<div class="text"><p>{h(KF["vorspann"])}</p><div class="faecher">' + ''.join(PL.fach(h(x['frage']), ''.join(f'<p>{ht(t)}</p>' for t in x['antwort']) + (f'<p class="im">Dazu lesen: ' + ', '.join(f'<a href="../{WT.KO.ab[i][1]["adr"]}">{h(WT.KO.ab[i][1]["titel"])}</a>' for i in x['lesen']) + '</p>' if x.get('lesen') else ''), 'frag') for x in KF['fragen']) + f'</div><p>{ht(KF["schluss"])}</p></div>'), 'leseplan', 'Acht grosse Kinderfragen beim Bibellesen und was Erwachsene dazu sagen können',
          titel('<a class="ort" href="../leseplan/">Leseplan</a>', 'Wenn Kinder fragen', '«Das weiss ich nicht» ist eine gute Antwort. «Was denkst du?» auch.'))
    # Seite für falsche Adressen: Sie erscheint unter jeder Adresse, darum absolute Pfade
    seite('404.html', 'Seite nicht gefunden · CLS', band('<form class="text suchfeld" action="/leseplan/" method="get"><h2>Vielleicht findest du es hier</h2><input type="search" name="q" placeholder="Noah, Weihnachten, Angst" aria-label="Suchen"><button class="kn voll">Suchen</button></form>') + band('<ul class="tueren"><li class="t1"><a href="/leseplan/"><b>Leseplan</b><span>Geschichten für jedes Alter von 0 bis 15.</span></a></li><li class="t2"><a href="/lesepfade/"><b>Lesepfade</b><span>Einer Frage durch die Bibel nachgehen.</span></a></li><li class="t4"><a href="/"><b>Startseite</b><span>Von vorne anfangen.</span></a></li></ul>', 'zart'), kopf=titel('', 'Diese Seite gibt es nicht', 'Vielleicht ist die Adresse vertippt, oder die Seite heisst jetzt anders.'))

    # Level Bible und Zakkai
    PR.bauen(WZ, POST)

    # Über uns
    fach = lambda t, x: f'<details class="fach"><summary>{t}</summary>{x}</details>'
    seite('ueber/', 'Über uns · CLS', band(f'''<div class="text"><h2>Wer wir sind</h2><p>Die Christliche Lebensschulung CLS ist ein gemeinnütziger Verein mit Sitz in Zürich. Wir laden dazu ein, die Bibel kennenzulernen: Familien, Gruppen und alle, die neugierig sind. Hier findest du Geschichten, Fragen und Rätsel für jedes Alter.</p>
<p>Darin steckt viel Arbeit und Herzblut. Seit den 1990er-Jahren überlegen Menschen bei uns, wie man die ganze Bibel so weitergibt, dass Kinder und Jugendliche sie verstehen und Freude daran haben.</p>
<p>Unser Angebot ist kostenlos und steht allen offen, egal woher jemand kommt oder was jemand glaubt.</p>
<h2>Worauf wir achten</h2><ul><li>Wir geben wieder, was im Bibeltext steht, und nennen die Stelle.</li><li>Fragen dürfen offen bleiben. Niemand muss eine bestimmte Antwort finden.</li><li>Schwieriges kommt vor, ohne dass wir es ausmalen.</li><li>Verstehen Kirchen einen Text verschieden, steht das ohne Wertung da.</li><li>Niemand wird zu etwas gedrängt.</li><li>Es soll Freude machen.</li></ul></div>''') +
        band(f'''<h2>Was wir sonst noch machen</h2><p class="vor">Zwei Projekte mit derselben freien Bibel: eines zum Lesen, eines zum Spielen.</p>{PR.karten("../")}''', 'zart') +
        band(f'''<div class="text" id="kontakt"><h2>Schreib uns</h2><p>Hast du eine Frage, eine Idee oder einen Fehler gefunden? Wir freuen uns über jede Nachricht.</p><p class="knopfzeile"><a class="kn tanne" href="mailto:{POST}">{POST}</a></p></div>''', 'minze') +
        band('''<div class="text"><h2>Mehr über diese Website</h2><div class="faecher">''' +
            fach('Der Leseplan', '''<p>Der <a href="../leseplan/">Leseplan</a> begleitet Kinder und Jugendliche von 0 bis 15 Jahren durch die Bibel. Jedes Alter hat seine Auswahl. Manche Geschichte kommt später wieder, dann mit neuen Fragen. Zusammen kommen alle 66 Bücher vor, wie die <a href="../leseplan/abdeckung/">Abdeckung der Bibel</a> zeigt.</p>''') +
            fach('Wie wir prüfen', '''<p>Jeder Text wird mit dem Bibeltext verglichen. Danach stellen wir uns Fragen aus verschiedenen Blickwinkeln: Steht das so im Text? Stimmt die Geschichte dahinter? Kann ein Kind in diesem Alter etwas damit anfangen? Macht es Freude, oder macht es Angst? Reden wir mit Achtung über das Judentum? Findet sich zurecht, wer die Bibel nicht kennt? Dabei hilft uns auch künstliche Intelligenz (KI).</p><p>Angaben unter «Damals» stützen sich auf die genannte Bibelstelle oder auf allgemeines Grundwissen; einzelne Quellen sind erst zum Teil nachgeprüft.</p>''') +
            fach('Der Bibeltext', f'''<p>Tippe auf eine Bibelstelle, dann siehst du den Text gleich hier. Er stammt aus der kostenlosen Bibel-App <a href="https://levelbible.pages.dev/">Level Bible</a>, die nah am hebräischen und griechischen Urtext übersetzt ist. Unter dem Text steht, von wann die Fassung ist. Für Gottes Namen JHWH schreiben wir «der HERR».</p><p>{uebersetzt()} Gezählt wird überall wie in der Lutherbibel.</p><p>Hintergrund und Urtext zu einer Stelle zeigt Level Bible. Der Link steht unter dem Text.</p>''') +
            fach('Karten, Zeiten und Zeichen', '''<p>Der Bereich <a href="../welt/">Welt</a> hilft, wenn beim Lesen eine Frage auftaucht. Die Karten haben wir selbst gezeichnet. Bei Jahreszahlen steht dabei, was offen ist. Koordinaten: <a href="https://www.openbible.info/geo/">OpenBible.info</a> (CC BY 4.0). Küsten, Flüsse und Seen: <a href="https://www.naturalearthdata.com/">Natural Earth</a> (gemeinfrei).</p><p>Die meisten Zeichen stammen aus dem freien Symbolsatz <a href="https://lucide.dev/">Lucide</a> (ISC-Lizenz). Was dort fehlt, vom Schaf bis zur Arche, haben wir selbst gezeichnet. Die Schriften heissen <a href="https://github.com/googlefonts/literata">Literata</a> und <a href="https://github.com/erikdkennedy/figtree">Figtree</a> (SIL Open Font License).</p>''') + '</div></div>'), 'ueber',
        kopf=titel('', 'Über uns', 'Wir möchten, dass Kinder, Jugendliche und Erwachsene die Bibel entdecken können, mit Freude und in ihrem Tempo.'))
    # Impressum und Datenschutz: kurz, und nur was für diese Website stimmt. Kommt etwas dazu (Formular, Statistik, Spenden), hier nachführen
    seite('impressum/', 'Impressum und Datenschutz · CLS', band(f'''<div class="text"><h2>Impressum</h2><p>Christliche Lebensschulung CLS<br>Verein mit Sitz in Zürich<br><a href="mailto:{POST}">{POST}</a></p>
<p>Post an:<br>Andi Neck<br>Christliche Lebensschulung CLS<br>Bahnhofstrasse 5<br>8447 Dachsen, Schweiz</p>
<p>Der Verein ist gemeinnützig und steht im <a href="https://www.zh.ch/de/steuern-finanzen/steuern/steuern-natuerliche-personen/spenden-an-gemeinnuetzige-organisationen.html">Verzeichnis der steuerbefreiten Institutionen</a> des Kantons Zürich.</p>
<p>Für die Inhalte ist der Verein verantwortlich. Für verlinkte Seiten sind jene verantwortlich, die sie betreiben.</p>
<h2>Inhalte verwenden</h2><p>Du darfst unsere Texte frei brauchen, ausdrucken und weitergeben, auch in der Gruppe oder im Unterricht. Kartendaten, Zeichen und Schriften haben eigene freie Lizenzen. Sie stehen auf der Seite <a href="../ueber/">Über uns</a> bei «Karten, Zeiten und Zeichen».</p>
<h2 id="datenschutz">Datenschutz</h2><p>Diese Website braucht keine Anmeldung, setzt keine Cookies und zählt keine Besuche.</p>
<ul><li><b>Auf deinem Gerät:</b> Was ihr im Leseplan abhakt, welche Fragen schon dran waren und ob du hell oder dunkel liest, merkt sich nur dein Browser. Wir sehen es nicht. Es verschwindet, wenn du im Browser die Daten dieser Website löschst.</li>
<li><b>Beim Aufrufen:</b> Die Website liegt bei Cloudflare, einem Anbieter aus den USA. Damit sie bei dir ankommt, verarbeitet Cloudflare technische Angaben wie deine IP-Adresse, auch ausserhalb der Schweiz.</li>
<li><b>Bei Bibelstellen:</b> Das Fenster und der Text darin kommen von unserer Bibel-App <a href="https://levelbible.pages.dev/">Level Bible</a>. Darum fragt dein Browser schon beim Öffnen einer Seite auch dort an. Level Bible liegt ebenfalls bei Cloudflare, setzt dafür keine Cookies und zählt nichts.</li>
<li><b>Bei Links:</b> Eine andere Website öffnet sich erst, wenn du auf einen Link dorthin tippst. Level Bible{", bibleserver.com" if len(ST.VORHANDEN) < len(CODE) else ""} und andere verlinkte Seiten haben eigene Regeln.</li>
<li><b>Wenn du uns schreibst:</b> Wir brauchen deine Angaben nur, um dir zu antworten.</li>
<li><b>Wenn wir dich zum Mitlesen eingeladen haben:</b> Wir speichern deine Rückmeldung, die Seite und den Satz, zu denen sie gehört, die Zeit, deine Rolle und eine Nummer. Deinen Namen speichern wir nicht dazu, von deinem Code nur eine Prüfsumme. Den Code selbst merkt sich dein Browser. Die Datenbank liegt bei Cloudflare in der EU. Du kannst jede Rückmeldung selbst löschen.</li></ul>
<p>Möchtest du wissen, was wir über dich gespeichert haben, oder soll es gelöscht werden? Schreib an <a href="mailto:{POST}">{POST}</a>.</p></div>'''), 'impressum', kopf=titel('', 'Impressum und Datenschutz'))
    # Die Website spricht mit Achtung von der Arbeit, auf der sie aufbaut: Was nicht übernommen ist, steht nur in docs/
    for f in [Z / 'index.html', *(Z / x / 'index.html' for x in ('ueber', 'entdecken', 'leseplan', 'lesepfade', 'raten', 'welt'))]:
        for w in ('nicht übernommen', 'veraltet', 'aussortiert', 'draussen bleibt', 'nicht gut genug', 'Lehrplan', 'Register', 'aufbereitet', 'neu gezeichnet', 'neu geprüft'):
            assert w not in f.read_text(encoding='utf-8'), f'{f.relative_to(Z)}: «{w}» gehört nicht auf die Website (docs/MASSSTAB.md, Ton)'
    offen = sorted({f'{t.strip()} ({w})' for t, e, w in ST.PROTOKOLL if not e})
    if offen: sys.exit(f'{len(offen)} Bibelstellen ohne klares Ziel. Im Text das Buch dazuschreiben (docs/BIBELSTELLEN.md):\n' + '\n'.join(offen))
    print(f'{len(list(Z.rglob("*.html")))} Seiten in dist/, {sum(bool(e["plan"]) for e in E)} Impulse mit dem Leseplan verknüpft')
if __name__ == '__main__': bauen()
