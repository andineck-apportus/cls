"""Baut aus inhalte/*.json und website/ die fertige Website nach dist/. Aufruf: python3 werkzeug/website.py"""
import json, pathlib, re, shutil, unicodedata, urllib.parse
from html import escape as h
import abdeckung as AB, lesepfade as LP, plan as PL
W = pathlib.Path(__file__).resolve().parent.parent; Q = W / 'website'; Z = W / 'dist'
lade = lambda n: json.loads((W / 'inhalte' / f'{n}.json').read_text(encoding='utf-8'))
BUCH = json.loads((W / 'werkzeug/verse.json').read_text(encoding='utf-8')); CODE = list(BUCH)
NAME = dict(zip(CODE, '1. Mose|2. Mose|3. Mose|4. Mose|5. Mose|Josua|Richter|Rut|1. Samuel|2. Samuel|1. Könige|2. Könige|1. Chronik|2. Chronik|Esra|Nehemia|Ester|Hiob|Psalm|Sprüche|Prediger|Hoheslied|Jesaja|Jeremia|Klagelieder|Hesekiel|Daniel|Hosea|Joel|Amos|Obadja|Jona|Micha|Nahum|Habakuk|Zefanja|Haggai|Sacharja|Maleachi|Matthäus|Markus|Lukas|Johannes|Apostelgeschichte|Römer|1. Korinther|2. Korinther|Galater|Epheser|Philipper|Kolosser|1. Thessalonicher|2. Thessalonicher|1. Timotheus|2. Timotheus|Titus|Philemon|Hebräer|Jakobus|1. Petrus|2. Petrus|1. Johannes|2. Johannes|3. Johannes|Judas|Offenbarung'.split('|')))
# Bücher, die in Level Bible schon übersetzt sind; alle anderen öffnen sich in der Lutherbibel auf bibleserver.com
LEVEL = {'MAT', 'MRK', 'LUK', 'JHN', 'PHP', 'RUT', 'JON', 'TIT', '1JN', '2JN', '3JN', 'OBA'}
GRUPPEN = [('mose', '1. bis 5. Mose', 0, 5),
           ('geschichte', 'Josua bis Ester', 5, 17),
           ('weisheit', 'Hiob, Psalmen und Weisheit', 17, 22),
           ('propheten', 'Die Propheten', 22, 39),
           ('evangelien', 'Die Evangelien', 39, 43),
           ('briefe', 'Apostelgeschichte, Briefe, Offenbarung', 43, 66)]
START = 'F-001'   # Frage, die ohne Skript auf der Startseite steht; sonst zieht website/skript.js zufällig aus allen (fragen.json)
# Startseite: je Teil der Bibel eine Frage aus einem Impuls (Titel, Frage)
FELDER = [('Müde Arme', 'Worauf sitzt Mose, als ihm die Arme schwer werden?'), ('Ein Haus für Gott', 'Was hört man laut 1Kön 6,7 auf der Baustelle nicht?'), ('Alles hat seine Zeit', 'Wie viele Gegensatzpaare zählt Pred 3,2–8?'),
          ('Jeremia in der Zisterne', 'Womit schützt Ebed-Melech Jeremias Arme vor den Seilen?'), ('Bartimäus', 'Was wirft Bartimäus weg, als Jesus ihn ruft?'), ('Zeltmacher in Korinth', 'Wer musste Rom verlassen und wohnt jetzt in Korinth?')]
def ht(t): return re.sub(r'(?<!Ps )(?<!Psalm )(?<![\d,–])((?:Nummer )?(14[37]))\b(?!,\d|–)', r'<a href="tel:\2">\1</a>', nb(t))   # Hilfe für Kinder und Jugendliche (Schweiz): am Smartphone direkt anrufen
def nb(t): return re.sub(r'\b(?:\d?[A-ZÄÖÜ][a-zäöü]+ )?\d+,\d+(?:[–.]\d+)*(?:,\d+)?', lambda m: f'<span class="nb">{m[0]}</span>' if ' ' in m[0] or '–' in m[0] else m[0], h(t))   # Stellenangaben im Text nicht umbrechen
TEIL = {'einstieg': 'Einstieg', 'entdecken': 'Entdecken', 'beobachten': 'Beobachten', 'damals': 'Damals', 'weiterdenken': 'Weiterdenken', 'hinweis': 'Gut zu wissen'}
ZEICHEN = re.sub(r' (role|aria-label|fill)="[^"]*"', '', (Q / 'schriftzug.svg').read_text(encoding='utf-8').strip()).replace('<svg', '<svg aria-hidden="true"')
def slug(t):
    t = t.lower().replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()).strip('-')
buch = lambda s: s['usfm'][:3]
voll = lambda s: NAME[buch(s)] + ' ' + s['text'].split(' ', 1)[1]
def link(s):
    if buch(s) in LEVEL:
        b, c, v = s['usfm'].split('-')[0].split('.'); return f"https://levelbible.pages.dev/#/{b}/{c}{',' + v if int(v) > 1 else ''}", 'in Level Bible'
    t = s['text'].split(' ', 1)[1]; t = t if ',' in t else '1,' + t
    return 'https://www.bibleserver.com/LUT/' + urllib.parse.quote(NAME[buch(s)].replace('. ', '.') + t.replace('–', '-')), 'Lutherbibel, bibleserver.com'
def verse(s):
    a, _, b = s['usfm'].partition('-'); (k, c, v), (_, d, w) = a.split('.'), (b or a).split('.'); c, v, d, w = int(c), int(v), int(d), int(w); o = set()
    while (c, v) <= (d, w):
        o.add((k, c, v)); v += 1
        if v > BUCH[k]['verse'][c - 1]: c, v = c + 1, 1
    return o
ANSICHT = (Q / 'ansicht.js').read_text(encoding='utf-8').split('\n', 1)[1].strip()  # ohne Kommentarzeile, steht direkt im Seitenkopf
KNOPF = '<button class="ansicht" type="button" aria-label="Ansicht wechseln"><svg class="mond" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7z"/></svg><svg class="sonne" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M18.7 5.3l-1.4 1.4M6.7 17.3l-1.4 1.4"/></svg></button>'
def seite(pfad, titel, inhalt, aktiv='', beschreibung='', kopf=''):
    """kopf = Inhalt im Magenta-Feld unter der Navigation"""
    r = '../' * pfad.count('/'); nav = ''.join(f'<a href="{r}{p}/"{" aria-current=page" if p == aktiv else ""}>{n}</a>' for p, n in (('leseplan', 'Leseplan'), ('lesepfade', 'Lesepfade'), ('entdecken', 'Entdecken'), ('raten', 'Raten')))
    t = f'''<!doctype html>
<html lang="de-CH"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(titel)}</title>
<meta name="description" content="{h(beschreibung or 'Impulse, Leseplan und Lesepfade zur Bibel von der Christlichen Lebensschulung CLS.')}"><meta name="robots" content="noindex"><meta name="theme-color" content="#cd0067"><script>{ANSICHT}</script>
<link rel="icon" href="{r}zeichen.svg" type="image/svg+xml"><link rel="stylesheet" href="{r}stil.css"></head><body>
<a class="sprung" href="#inhalt">Zum Inhalt</a>
<div class="feld"><header class="kopf"><div class="innen"><a class="marke" href="{r or './'}" aria-label="CLS, zur Startseite">{ZEICHEN}<span>Christliche<br>Lebensschulung</span></a><nav aria-label="Hauptmenü">{nav}</nav>{KNOPF}</div></header>
{kopf}</div>
<main id="inhalt"{' class=leer' if not inhalt else ''}>{inhalt}</main>
<footer class="fuss tief"><div class="innen"><div>{ZEICHEN}<p>Christliche Lebensschulung</p></div><div><p>Entwurf vom Dezember 2026. Die Inhalte sind am Bibeltext geprüft, aber noch nicht von einer Fachperson durchgesehen.</p><a href="{r}ueber/">Über diese Website</a><a href="https://levelbible.pages.dev/">Level Bible</a></div></div></footer>
<script src="{r}skript.js"></script></body></html>
'''
    p = Z / pfad / 'index.html' if pfad else Z / 'index.html'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding='utf-8')
def titel(ueber, h1, vor='', mehr='', klasse=''): return f'<div class="titel {klasse}"><div class="innen">{ueber}<h1>{h1}</h1>{f"<p class=vor>{vor}</p>" if vor else ""}{mehr}</div></div>'
band = lambda x, k='': f'<section class="band {k}"><div class="innen">{x}</div></section>'

def bauen():
    if Z.exists(): shutil.rmtree(Z)
    Z.mkdir(); shutil.copytree(Q / 'schriften', Z / 'schriften')
    for n in ('stil.css', 'skript.js', 'zeichen.svg'): shutil.copy(Q / n, Z / n)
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
    q = next(x for x in fr if x['i'] == START); (Z / 'fragen.json').write_text(json.dumps(fr, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    kopf = f'''<div class="buehne"><div class="innen"><div class="frage" id="fragen"><h1>Rate mal</h1><p class="gross" id="frage">{h(q['f'])}</p>
<div class="knoepfe"><button class="kn nurjs" id="zeig" aria-expanded="false" aria-controls="antwort" hidden>Antwort zeigen</button><button class="kn leise nurjs" id="naechste" hidden>Andere Frage</button></div>
<div class="antwort" aria-live="polite"><div id="antwort"><p id="loesung">{h(q['a'])}</p><a id="mehr" href="{q['u']}">{h(q['s'])} · {h(q['t'])}</a></div></div></div>
<div class="treppe"><div class="txt"><h2>Leseplan nach Alter</h2><p>Von 0 bis 15 Jahren. Tippe auf eine Zahl.</p></div>{stufen('leseplan/')}</div></div></div>'''
    felder = ''
    for (g, (t, frage), f) in zip(GRUPPEN, FELDER, (1, 2, 3, 4, 1, 2)):
        assert any(x.get('frage') == frage for x in NACH[t]['teile']), f'Frage nicht gefunden: {frage}'
        felder += f'<li class="f{f}"><h3><a href="entdecken/?teil={g[0]}">{g[1]}<span>{len(gruppe(g))} Impulse</span></a></h3><a class="gross" href="entdecken/{NACH[t]["slug"]}/">{h(frage)}</a></li>'
    n = {k: lade(k) for k in ('at-im-nt', 'feste', 'aemter', 'karten')}
    alle = [x for r in R for x in r['abschnitte']]; G = AB.stand(alle)
    zr = next((x for x in alle if x.get('raten')), None)
    ratsel = band(f'''<div class="zeichenraetsel t2" id="zeichenraetsel">{PL.bild(zr['zeichen'], '')}<div><h2>Welche Geschichte ist das?</h2><p class="vor" style="margin-bottom:0">Drei Zeichen, eine Geschichte aus der Bibel.</p><div class="knopfreihe nurjs" hidden><button class="kn voll auf" type="button">Aufdecken</button><button class="kn tanne neu" type="button">Andere Geschichte</button></div><p class="loes" aria-live="polite"><a href="{zr['adr']}">{h(zr['titel'])}</a></p><p><a href="raten/">Rätselrunde für den Familientisch</a></p></div></div>''', 'zart') if zr else ''
    inhalt = ratsel + band(f'''<div class="bibel"><div><h2>{G['prozent']} der Bibel, aus allen {G['buecher']} Büchern</h2><p>So viel lesen Kinder, die den Leseplan von 0 bis 15 mitgehen: {len(alle)} Abschnitte aus {G['kapitel']} Kapiteln.{' Mit den Stellen unter «Mehr dazu» sind es ' + G['mit'] + '.' if G['mit'] != G['prozent'] else ''} Jedes Kästchen ist ein Kapitel.</p><p class="knopfzeile"><a class="kn tanne" href="leseplan/abdeckung/">Alter und Bücher ansehen</a></p></div>{AB.feld(G)}</div>''', 'minze') + \
        band(f'<h2>{len(E)} Impulse zum Entdecken</h2><p class="vor" style="margin-bottom:0">Jeder Impuls gehört zu einem Bibelabschnitt: ein Einstieg, etwas zum Beobachten und Fragen, die offen bleiben dürfen.</p>') + f'<ul class="felder">{felder}</ul>' + \
        (band(f'<h2>Hast du dich das auch schon gefragt?</h2><p class="vor">Lesepfade gehen einer Frage nach, von Geschichte zu Geschichte.</p>{LP.karten(KP[:8], "lesepfade/", "")}<p class="knopfzeile"><a class="kn voll" href="lesepfade/">Alle Lesepfade</a></p>') if KP else '') + \
        band('''<h2>Was dasteht, und was offen bleibt</h2><div class="drei" style="margin-top:26px"><div><h3>Beim Text bleiben</h3><p>Die Antworten stehen im Bibeltext. Was der Text nicht sagt, sagen wir auch nicht.</p></div><div><h3>Offen fragen</h3><p>«Weiterdenken» hat keine Lösung. Du darfst anders denken als die Person neben dir.</p></div><div><h3>Schwieriges zeigen</h3><p>Gericht, Gewalt und Wunder kommen vor. Lesen Kirchen einen Text verschieden, steht das ohne Wertung da.</p></div></div>''', 'zart') + \
        band(f'''<h2>Was noch kommt</h2><p class="vor">Diese Sammlungen sind zusammengestellt und folgen später.</p><ul class="kommt"><li><b>Altes Testament im Neuen</b>{len(n['at-im-nt']['eintraege'])} Bezüge, jeder kurz erklärt</li><li><b>Feste</b>{len(n['feste']['eintraege'])} Feste und besondere Zeiten</li><li><b>Ämter und Herrscher</b>Wer war Priester, Prophetin, König?</li><li><b>Karten</b>{len(n['karten']['wege'])} Wege, von Kadesch bis zu Philippus</li></ul>''')
    seite('', 'CLS · Impulse und Lesepläne zur Bibel', inhalt, kopf=kopf)

    # Entdecken: Übersicht
    ab = lambda e: f' · ab {e["ab"]} Jahren' if 'ab' in e else ''
    text = lambda e: ' '.join([e['titel'], *(s['text'] + ' ' + voll(s) for s in e['stellen']), *(t.get('text') or t['frage'] for t in e['teile'])])
    liste = ''.join(f'<section class="gruppe" id="{g[0]}"><h2>{g[1]}</h2><ul class="impulse">' + ''.join(f'<li data-t="{h(text(e))}"><a href="{e["slug"]}/"><b>{h(e["titel"])}</b><span>{h(voll(e["stellen"][0]))}{ab(e)}</span></a></li>' for e in gruppe(g)) + '</ul></section>' for g in GRUPPEN)
    wahl = '<button data-g="" aria-pressed="true">Alle</button>' + ''.join(f'<button data-g="{g[0]}" aria-pressed="false">{g[1]}</button>' for g in GRUPPEN)
    seite('entdecken/', 'Entdecken · CLS', band(f'<div class="suche" hidden><input id="suche" type="search" placeholder="Suchen: Name, Ort oder Bibelbuch" aria-label="Impulse durchsuchen"><div class="wahl" role="group" aria-label="Teil der Bibel">{wahl}</div></div><p class="stand" id="stand" aria-live="polite">{len(E)} Impulse</p>{liste}'), 'entdecken',
          kopf=titel('', 'Entdecken', f'{len(E)} Impulse in der Reihenfolge der Bibel. Lies zuerst den Abschnitt, dann den Impuls.'))
    # Entdecken: jeder Impuls
    for i, e in enumerate(E):
        def teil(t):
            zu = f' <span>{h(t["zu"])}</span>' if 'zu' in t else ''; k = f'<h2>{TEIL[t["art"]]}{zu}</h2>'
            if t['art'] == 'entdecken': return f'<section class="teil entdecken">{k}<details><summary>{h(t["frage"])}<span class="zeig"></span></summary><p class="loesung">{h(t["antwort"])}</p></details></section>'
            return f'<section class="teil {t["art"]}">{k}<p>{ht(t["text"]) if t["art"] == "hinweis" else h(t["text"])}</p></section>'
        teile = sorted(e['teile'], key=lambda t: {'hinweis': 0, 'einstieg': 1, 'weiterdenken': 3}.get(t['art'], 2))
        lies = '<aside class="seit"><div class="lies"><h2>Zuerst lesen</h2><ul>' + ''.join('<li><a href="{}">{}<small>{}</small></a></li>'.format(h(link(s)[0]), h(voll(s)), link(s)[1]) for s in e['stellen']) + '</ul></div>'
        if e['plan']: lies += '<div class="lies plan"><h2>Im Leseplan</h2><ul>' + ''.join(f'<li><a href="../../leseplan/{r["alter"]}/#{r["id"]}">{h(r["titel"])}<small>Alter {r["alter"]}</small></a></li>' for r in e['plan'][:4]) + '</ul></div>'
        vor, nach = E[i - 1] if i else None, E[i + 1] if i + 1 < len(E) else None
        weiter = '<nav class="weiter" aria-label="Weitere Impulse">' + (f'<a href="../{vor["slug"]}/"><small>Vorheriger Impuls</small>{h(vor["titel"])}</a>' if vor else '') + (f'<a class="r" href="../{nach["slug"]}/"><small>Nächster Impuls</small>{h(nach["titel"])}</a>' if nach else '') + '</nav>'
        seite(f'entdecken/{e["slug"]}/', f'{e["titel"]} · CLS', band(f'<div class="impuls"><div class="teile">{"".join(map(teil, teile))}</div>{lies}</aside></div>{weiter}'), 'entdecken', f'Impuls zu {voll(e["stellen"][0])}',
              titel('<a class="ort" href="../">Entdecken</a>', h(e['titel']), h(voll(e['stellen'][0]) + ab(e))))

    # Leseplan: Übersicht
    zahl = sum(len(r['abschnitte']) for r in R)
    ueb = ''.join(f'<div class="zeile"><div><h3><a href="{a}/">{"Alter " + str(a)}</a></h3><p>{sum(len(r["abschnitte"]) for r in R if r["alter"] == a)} Abschnitte</p></div><ul>' + ''.join(f'<li><a href="{a}/#{r["id"]}">{h(r["titel"])}</a></li>' for r in R if r['alter'] == a) + '</ul></div>' for a in ALTER)
    seite('leseplan/', 'Leseplan · CLS', band(f'''<div class="bibel"><div><h2>{G['prozent']} der Bibel, aus allen {G['buecher']} Büchern</h2><p>Jedes Kästchen ist ein Kapitel, gefüllt so weit, wie es im Leseplan vorkommt.</p><p class="knopfzeile"><a class="kn tanne" href="abdeckung/">Alter und Bücher ansehen</a></p></div>{AB.feld(G)}</div>''', 'minze') + band(ueb), 'leseplan',
          kopf=titel('', 'Leseplan', f'{zahl} Bibelabschnitte in {len(R)} Reihen, jeder mit einem Rätsel, einem Vers zum Mitnehmen und einer Idee, was man daraus machen kann. Das Alter ist ein Vorschlag.', f'<div class="alter">{stufen("")}</div>', 'mit'))
    # Leseplan: jedes Alter und jeder Abschnitt, Rätselrunde
    WZ = dict(seite=seite, band=band, titel=titel, voll=voll, link=link, ht=ht, TEIL=TEIL)
    PL.bauen(R, G, ALTER, stufen, WZ); PL.raten(fr, R, WZ)
    # Leseplan: Abdeckung der Bibel
    seite('leseplan/abdeckung/', 'Abdeckung der Bibel · CLS', AB.seite(R, G, NAME, [g[:4] for g in GRUPPEN], band), 'leseplan', 'Welche Kapitel der Bibel der CLS-Leseplan von 0 bis 15 Jahren abdeckt',
          titel('<a class="ort" href="../">Leseplan</a>', 'Wie viel Bibel ist das?', '', AB.regler(R), 'mit'))

    # Lesepfade
    LP.kurz_bauen(KP, WZ); LP.bauen(PF, WZ, KP)

    # Über
    seite('ueber/', 'Über diese Website · CLS', band('''<div class="text"><h2>Woher die Inhalte kommen</h2><p>In der Christlichen Lebensschulung CLS haben viele Menschen über Jahre Unterricht zur Bibel erarbeitet: Lektionen, Register, Karten und einen Lehrplan für jedes Alter. Diese Website baut auf ihrer Arbeit auf.</p>
<h2>Der Leseplan</h2><p>Der CLS-Lehrplan begleitet Kinder und Jugendliche von 0 bis 15 Jahren durch die Bibel. Daraus ist dieser Leseplan entstanden. Neue Abschnitte sind dazugekommen, vor allem aus Psalmen, Propheten und Briefen. So kommen alle 66 Bücher vor, wie die <a href="../leseplan/abdeckung/">Abdeckung der Bibel</a> zeigt.</p>
<h2>Worauf wir achten</h2><ul><li>Wir geben wieder, was im Bibeltext steht, und nennen die Stelle.</li><li>Fragen dürfen offen bleiben. Niemand muss eine bestimmte Antwort finden.</li><li>Schwieriges kommt vor, ohne dass wir es ausmalen.</li><li>Verstehen Kirchen einen Text verschieden, steht das ohne Wertung da.</li><li>Niemand wird zu etwas gedrängt.</li><li>Es soll Freude machen. Darum gibt es keine Punkte, keine Abzeichen und nichts zum Abliefern.</li></ul>
<h2>Die Verse zum Mitnehmen</h2><p>Der Wortlaut ist unsere eigene Übertragung aus dem Hebräischen und Griechischen, für die schon übersetzten Bücher die von Level Bible. Wo im Urtext der Gottesname steht, schreiben wir «der HERR».</p>
<h2>Die Zeichen</h2><p>Die meisten stammen aus dem freien Symbolsatz <a href="https://lucide.dev/">Lucide</a> (ISC-Lizenz). Was dort fehlt, vom Schaf bis zur Arche, haben wir selbst gezeichnet.</p>
<h2>Wie wir prüfen</h2><p>Jeder Text wird mit dem Bibeltext verglichen. Danach lesen wir ihn aus fünf Blickwinkeln. Drei passen auf: Stimmt er theologisch? Kann ein Kind in diesem Alter etwas damit anfangen? Würde eine Mutter ihn heute Abend mit ihrem Kind lesen? Zwei machen Lust: Will ein Kind wissen, wie es weitergeht? Und was würde eine gute Erzählerin noch aus der Geschichte hervorholen?</p><p>Fachpersonen und Familien haben noch nicht mitgelesen. Angaben unter «Damals» stützen sich auf die genannte Bibelstelle oder auf allgemeines Grundwissen, noch nicht auf einzelne Quellen.</p>
<h2>Wo du den Bibeltext liest</h2><p>Die Stellen öffnen sich in <a href="https://levelbible.pages.dev/">Level Bible</a>, wenn das Buch dort schon übersetzt ist. Alle anderen öffnen sich in der Lutherbibel auf <a href="https://www.bibleserver.com/">bibleserver.com</a>. Gezählt wird wie in der Lutherbibel.</p>
<h2>Kontakt und Impressum</h2><p>Folgen, bevor die Website online geht.</p></div>'''), 'ueber', kopf=titel('', 'Über diese Website'))
    # Die Website spricht mit Achtung von der Arbeit, auf der sie aufbaut: Was nicht übernommen ist, steht nur in docs/
    for f in [Z / 'index.html', *(Z / x / 'index.html' for x in ('ueber', 'entdecken', 'leseplan', 'lesepfade', 'raten'))]:
        for w in ('nicht übernommen', 'veraltet', 'aussortiert', 'draussen bleibt', 'nicht gut genug'):
            assert w not in f.read_text(encoding='utf-8'), f'{f.relative_to(Z)}: «{w}» gehört nicht auf die Website (docs/MASSSTAB.md, Ton)'
    print(f'{len(list(Z.rglob("*.html")))} Seiten in dist/, {sum(bool(e["plan"]) for e in E)} Impulse mit dem Leseplan verknüpft')
if __name__ == '__main__': bauen()
