"""Der Leseplan: je Alter eine Seite mit Bildkarten, je Abschnitt eine eigene Seite, dazu die Rätselrunde. Aufgerufen von werkzeug/website.py"""
import json, pathlib
from html import escape as h
W = pathlib.Path(__file__).resolve().parent.parent
ZEICHEN = json.loads((W / 'werkzeug/zeichen.json').read_text(encoding='utf-8'))
def satz():
    """Alle Zeichen in einer Datei, die der Browser nur einmal lädt"""
    return '<!-- Die meisten Zeichen: Lucide, https://lucide.dev/\n' + (W / 'werkzeug/zeichen-lizenz.txt').read_text(encoding='utf-8').replace('---', '***') + '-->\n<svg xmlns="http://www.w3.org/2000/svg">' + ''.join(f'<symbol id="{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in ZEICHEN.items()) + '</svg>'
def bild(Z, r): return f'<span class="bild" aria-hidden="true">' + ''.join(f'<svg><use href="{r}zeichensatz.svg#{z}"/></svg>' for z in Z) + '</span>'
def ton(a):
    """Ein Satz, der entlastet, statt anzutreiben"""
    return 'Zwei Minuten reichen. Nochmals ist erlaubt, Aufhören auch.' if a < 6 else 'Sucht euch aus, was euch gluschtet. Überspringen ist erlaubt.' if a < 10 else 'Such dir etwas aus, allein oder zusammen. Überspringen ist erlaubt.' if a < 13 else 'Fang an, wo du willst. Nichts davon ist Pflicht.'
def adressen(R, slug):
    """Jeder Abschnitt bekommt seine Adresse leseplan/<Alter>/<Titel>/"""
    da = set()
    for r in R:
        for x in r['abschnitte']:
            s = slug(x['titel']); n = 2
            while (r['alter'], s) in da: s = f'{slug(x["titel"])}-{n}'; n += 1
            da.add((r['alter'], s)); x['slug'] = s; x['adr'] = f'leseplan/{r["alter"]}/{s}/'; x['reihe'] = r
def tuer(x, r, st=None): return f'<li class="karte"><a href="{r}{x["adr"]}">{bild(x["zeichen"], r)}<b>{h(x["titel"])}</b><small>{h(st or x["stellen"][0]["text"])}</small></a></li>'   # Karte ohne Haken, als Einstieg von anderen Seiten
def karte(x, r='', c=1):
    st = '; '.join(s['text'] for s in x['stellen'][:2]) + (' …' if len(x['stellen']) > 2 else '')
    return f'<li class="karte" id="{x["id"]}"{" data-h" if "hinweis" in x and x["reihe"]["alter"] < 10 else ""}><a href="{r}{x["slug"]}/">{bild(x["zeichen"], r + "../../") if "zeichen" in x else ""}<b>{h(x["titel"])}</b><small>{h(st)}</small></a><label><input type="checkbox" value="{x["id"]}" aria-label="{h(x["titel"])} gelesen"></label></li>'
def bauen(R, G, ALTER, stufen, o):
    seite, band, titel, voll, link, ht = (o[k] for k in ('seite', 'band', 'titel', 'voll', 'link', 'ht'))
    for a in ALTER:
        RA = [r for r in R if r['alter'] == a]; t = ''
        for i, r in enumerate(RA):
            t += f'<section class="reihe t{i % 4 + 1}" id="{r["id"]}"><div class="rk"><h2>{h(r["titel"])}</h2><p class="zahl">{len(r["abschnitte"])} Abschnitte</p></div><ul class="karten">{"".join(karte(x) for x in r["abschnitte"])}</ul></section>'
        abend = {x['id']: x for r in RA for x in r['abschnitte']}; abend = [abend[i] for i in o['abend'].get(str(a), [])]
        if abend: t = f'<section class="abend"><h2>Für heute Abend</h2><p class="vor">Kurz und ohne Vorbereitung.</p><ul class="karten t{(1, 2, 4)[a % 3]}">{"".join(tuer(x, "../../", o["abendzeile"](x)) for x in abend)}</ul></section>' + t
        haken = 'Was ihr abhakt, bleibt auf diesem Gerät: <a href="../abdeckung/?sicht=gelesen">Das haben wir schon gelesen</a>.' if a < 10 else 'Was du abhakst, bleibt auf diesem Gerät: <a href="../abdeckung/?sicht=gelesen">Das habe ich schon gelesen</a>.'
        seite(f'leseplan/{a}/', f'Leseplan, Alter {a} · CLS', band(f'<div class="vorspann"><p class="vor">{ton(a)} {haken}</p><button class="kn tanne nurjs" id="zufall" type="button" hidden>Überrasch {"uns" if a < 10 else "mich"}</button></div>{t}'), 'leseplan', f'Bibelabschnitte für Alter {a}',
              titel('<a class="ort" href="../">Leseplan</a>', f'Alter {a}', '', f'<div class="alter">{stufen("../", a)}</div>', 'mit'))
        alle = [x for r in RA for x in r['abschnitte']]
        for i, x in enumerate(alle): abschnitt(x, a, alle[i - 1] if i else None, alle[i + 1] if i + 1 < len(alle) else None, o)
def vers(mv, voll): return f'<section class="vers" id="vers"><h2>Zum Mitnehmen</h2><blockquote>{h(mv["text"])}</blockquote><cite>{h(mv["wer"][0].upper() + mv["wer"][1:])}<br><b>{h(voll(mv["stelle"]))}</b></cite><div class="knopfreihe nurjs" hidden><button class="kn" type="button" id="weg">Wörter verstecken</button><button class="kn leise" type="button" id="her" hidden>Alle zeigen</button></div></section>'
def fach(name, inhalt, k=''): return f'<details class="fach {k}"><summary>{name}</summary><div>{inhalt}</div></details>'
def abschnitt(x, a, vor, nach, o):
    seite, band, voll, link, ht = (o[k] for k in ('seite', 'band', 'voll', 'link', 'ht')); ihr = a < 10; r = x['reihe']
    rate = f'<p class="gross">{h(x["frage"])}</p><details class="rate"><summary><span class="kn">Antwort zeigen</span></summary><p>{ht(x["antwort"])} <small>{h(x["fragestelle"]["text"])}</small></p></details>' if 'frage' in x else ''
    kopf = f'<div class="szene"><div class="innen">{bild(x["zeichen"], "../../../") if "zeichen" in x else ""}<div><a class="ort" href="../#{r["id"]}">Alter {a} · {h(r["titel"])}</a><h1>{h(x["titel"])}</h1>{rate}</div></div></div>'
    hier, rest = o['hier'](x); ort = lambda s: 'in Level Bible' if 'Level' in link(s)[1] else 'in der Lutherbibel auf bibleserver.com'
    lies = '<div class="knopfreihe">' + ''.join(f'<a class="kn voll" href="{h(link(s)[0])}">{h(voll(s))} öffnen&nbsp;<span aria-hidden="true">↗︎</span></a>' for s in rest) + f'</div><p class="wohin">{"Der Text öffnet" if len(rest) == 1 else "Die Texte öffnen"} sich {" und ".join(dict.fromkeys(map(ort, rest)))}.</p>' if rest else ''
    aussen = [s for s in x['stellen'] if s not in rest]
    if aussen: A = [f'<a href="{h(link(s)[0])}">{h(voll(s))}</a>' for s in aussen]; hier += f'<p class="wohin">{"Eine Stelle genügt. " if len(x["stellen"]) > 1 else ""}Oder öffne {", ".join(A[:-1])}{" oder " if A[1:] else ""}{A[-1]} {ort(aussen[0])}.</p>'
    vorher = f'<div class="vorher"><h2>{"Vor dem Vorlesen" if ihr else "Bevor du liest"}</h2><p>{ht(x["hinweis"])}</p></div>' if 'hinweis' in x else ''
    kurz = f'<h2 class="kurz">{"Kurz erzählt" if ihr else "Darum geht es"}</h2><p>{ht(x["inhalt"])}</p>'   # bei den Kleinen zuerst: Am Abend genügt das
    klein = f'<section class="lesen">{kurz}<p class="wohin">Für kleine Kinder genügt das. Wer mag, liest danach den Bibeltext.</p></section>' if a < 6 else ''
    links = f'{vorher}{klein}<section class="lesen"><h2>{"Lest in der Bibel" if ihr else "Lies in der Bibel"}</h2><p class="nurdruck">{" · ".join(h(voll(s)) for s in x["stellen"])}</p>{hier}{lies}{"" if a < 6 else kurz}</section>'
    links += f'<section class="tun"><h2>Macht was draus</h2><p>{ht(x["anregung"])}</p></section>' if ihr else f'<section class="tun"><h2>Mach was draus</h2><p>{ht(x["anregung"])}</p></section>'
    mv = x.get('merkvers'); rechts = vers(mv, voll) if mv else ''
    f = fach('Damals', f'<p>{ht(x["damals"])}</p>') + fach('Heute', f'<p>{ht(x["heute"])}</p>')
    mehr = ''.join(f'<li><a href="{h(link(m["stelle"])[0])}">{h(voll(m["stelle"]))}</a>{ht(m["satz"])}</li>' for m in x.get('mehr', []))
    im = ''.join(f'<li><a href="../../../entdecken/{e["slug"]}/">{h(e["titel"])}</a>Impuls zum Entdecken</li>' for e in x['impulse'][:3]) + ''.join(f'<li><a href="../../../lesepfade/{q["slug"]}/#s{i}">{h(q["titel"])}</a>Lesepfad</li>' for q, i in x['pfade'][:3]) + ''.join(f'<li><a href="../../../{u}">{h(t)}</a>{n}</li>' for t, u, n in x.get('welt', [])[:4])
    if mehr or im: f += fach('Mehr dazu', f'<ul>{mehr}{im}</ul>', 'weitere')
    w = '<nav class="weiter" aria-label="Weitere Abschnitte">' + (f'<a href="../{vor["slug"]}/"><small>Davor</small>{h(vor["titel"])}</a>' if vor else '') + (f'<a class="r" href="../{nach["slug"]}/"><small>Danach</small>{h(nach["titel"])}</a>' if nach else '') + '</nav>'
    seite(x['adr'], f'{x["titel"]} · CLS', band(f'<div class="blatt"><div class="links">{links}</div><div class="rechts">{rechts}<div class="faecher">{f}</div></div></div>{o["streifen"](x, "../../../")}<label class="gelesen"><input type="checkbox" value="{x["id"]}">{"Haben wir gelesen" if ihr else "Habe ich gelesen"}</label>{w}'), 'leseplan', f'{x["titel"]}: {voll(x["stellen"][0])}, Leseplan für Alter {a}', kopf)
def raten(FR, X, o):
    """Rätselrunde: fünf zufällige Rätsel für den Familientisch. Ohne Skript stehen fünf feste da."""
    seite, titel, voll = o['seite'], o['titel'], o['voll']
    fest = ''.join(f'<li><details class="rate"><summary>{h(q["f"])}<span class="kn">Antwort zeigen</span></summary><p>{h(q["a"])} <small>{h(q["s"])}</small></p></details></li>' for q in FR[3:8])
    seite('raten/', 'Rätselrunde · CLS', '', 'raten', 'Fünf zufällige Rätsel aus der Bibel für den Familientisch, das Auto oder den Schulweg', f'''<div class="runde" id="runde"><div class="innen"><h1>Rätselrunde</h1>
<div class="wahl nurjs" role="group" aria-label="Für wen?" hidden><button type="button" data-w="k">Mit Kleinen</button><button type="button" data-w="" aria-pressed="true">Gemischt</button><button type="button" data-w="g">Für Grosse</button></div>
<ol class="fest">{fest}</ol><div class="spiel" hidden aria-live="polite"><p class="wo"></p><p class="gross"></p><span class="bild"></span><div class="knoepfe"><button class="kn" type="button" id="auf">Aufdecken</button><button class="kn leise" type="button" id="weiter">Nächstes Rätsel</button></div><p class="loes"></p></div></div></div>''')
