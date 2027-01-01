"""Die Lesepfade: Übersicht, Liste für die Startseite und je Pfad eine Seite mit Stationen, Vergleich und Lesarten."""
from html import escape as h
import plan as PL, stellen as ST
zahl = lambda n: {2: 'Zwei', 3: 'Drei', 4: 'Vier', 5: 'Fünf', 6: 'Sechs', 7: 'Sieben', 8: 'Acht', 9: 'Neun', 10: 'Zehn'}.get(n, str(n))
satz = lambda t: t[:-1] if t.endswith('.') else t   # Überschriften ohne Schlusspunkt
def kurz(S):
    """«5Mo 7,7–9» → «5Mo 7»; kommt ein Kapitel mehrmals vor, bleibt der erste Vers stehen"""
    k = [s['stellen'][0]['text'].split('–')[0] for s in S]; c = [x.split(',')[0] for x in k]
    return [x if c.count(y) > 1 else y for x, y in zip(k, c)]
def liste(D, pfad, r='../'):
    """Jeder Pfad als Linie mit Stationen"""
    return '<ul class="pfade">' + ''.join(f'<li><a href="{pfad}{p["slug"]}/"><h3>{h(p["titel"])}</h3><p>{h(p["untertitel"])}</p><ol class="linie" aria-label="{len(p["stationen"])} Stationen">' + ''.join(f'<li><svg><use href="{r}zeichensatz.svg#{s["zeichen"]}"/></svg>{h(x)}</li>' for x, s in zip(kurz(p['stationen']), p['stationen'])) + '</ol></a></li>' for p in D['pfade']) + '</ul>'
def karten(K, pfad, r):
    '''Die kurzen Pfade als Bildkarten, jede mit ihrer Frage'''
    return '<ul class="karten kurz">' + ''.join(f'<li class="karte t{(i + i // 4) % 4 + 1}"><a href="{pfad}{k["slug"]}/">{PL.bild(k["zeichen"], r)}<b>{h(k["titel"])}</b><small>{h(k["kurz"])}{" · ab " + str(k["ab"]) if k["ab"] > 10 else ""}</small></a></li>' for i, k in enumerate(K)) + '</ul>'
def kurz_bauen(K, W):
    '''Kurze Lesepfade: eine Frage, fünf bis sieben Stationen mit je einem Satz und einem Rätsel, eine Streitfrage, ein Vers'''
    seite, band, voll, link, ht = (W[k] for k in ('seite', 'band', 'voll', 'link', 'ht'))
    for n, k in enumerate(K):
        st = ''.join(f'''{ST.ort([s["stelle"]])}<li id="s{i}"><span class="punkt" aria-hidden="true"><svg><use href="../../zeichensatz.svg#{s["zeichen"]}"/></svg></span><h2>{h(satz(s["titel"]))}</h2><p class="sz">{ht(s["satz"])}</p><p class="st"><a href="{h(link(s["stelle"]))}">{h(voll(s["stelle"]))}</a></p><details class="rate"><summary>{h(s["frage"])}<span class="zeig"></span></summary><p>{h(s["antwort"])} <small>{h(s["fragestelle"]["text"])}</small></p></details>{"".join(f'<p class="im"><a href="../../{x["adr"]}">Im Leseplan, Alter {a}: {h(x["titel"])}</a></p>' for a, x in s["plan"])}</li>''' for i, s in enumerate(k['stationen'], 1))
        gut = PL.notiz(ht(k['hinweis'])) if k.get('hinweis') else ''
        t = k['streit']; nach = K[(n + 1) % len(K)]
        kopf = f'<div class="szene"><div class="innen">{PL.bild(k["zeichen"], "../../")}<div><a class="ort" href="../">Lesepfade · ab {k["ab"]} Jahren</a><h1 class="gross">{h(k["titel"])}</h1><p class="einf">{ht(k["einleitung"])}</p></div></div></div>'
        seite(f'lesepfade/{k["slug"]}/', f'{k["titel"]} · CLS', band(f'<div class="kurzpfad">{gut}<ol class="stationen">{st}</ol></div>') +
              band(f'{ST.ort([])}<div class="streit"><h2>Was meinst du?</h2><p class="gross">{h(t["frage"])}</p><div class="seiten"><p><b>Einerseits</b>{ht(t["a"])}</p><p><b>Andererseits</b>{ht(t["b"])}</p></div></div>', 'zart') +
              band(f'<div class="blatt">{PL.vers(k["merkvers"], voll)}<section class="tun"><h2>Mach was draus</h2><p>{ht(k["anregung"])}</p></section></div><nav class="weiter" aria-label="Weitere Lesepfade"><a href="../"><small>Zurück</small>Alle Lesepfade</a><a class="r" href="../{nach["slug"]}/"><small>Nächste Frage</small>{h(nach["titel"])}</a></nav>{PL.reden(k, "../../")}'), 'lesepfade', k['kurz'], kopf)
def bauen(D, W, K=()):
    seite, band, titel, voll, link, ht, TEIL = (W[k] for k in ('seite', 'band', 'titel', 'voll', 'link', 'ht', 'TEIL')); Q = {q['id']: q for q in D['quellen']}; P = D['pfade']
    seite('lesepfade/', 'Lesepfade · CLS', (band(f'<h2 class="g">{len(K)} Fragen, die sich viele stellen</h2><p class="vor">Für Erwachsene und Jugendliche ab 10 Jahren, allein oder zusammen. Wo es schwerer wird, steht ein höheres Alter dabei.</p>{karten(K, "", "../")}') if K else '') + band(f'<h2 class="g">Fünf lange Wege</h2><p class="vor">Zum Dranbleiben: mehr Hintergrund, und am Schluss steht, wie verschieden die Stellen verstanden werden.</p>{liste(D, "")}', 'zart' if K else ''), 'lesepfade', 'Wege durch die Bibel, je zu einer Frage oder einem Thema',
          titel('', 'Lesepfade', 'Ein Lesepfad folgt einer Frage durch die Bibel. Für Jugendliche, Erwachsene und Gruppen. Fang an, wo du willst.'))
    def teile(T):
        o = ''; nach = {}
        for t in T: nach.setdefault(t['art'], []).append(t)
        for art in ('einstieg', 'hinweis', 'beobachten', 'damals', 'entdecken', 'weiterdenken'):
            if art not in nach: continue
            if art == 'entdecken': x = ''.join(f'<details><summary>{h(t["frage"])}<span class="zeig"></span></summary><p class="loesung">{ht(t["antwort"])}</p></details>' for t in nach[art])
            else: x = ''.join(f'<p>{ht(t["text"])}</p>' for t in nach[art])
            o += PL.fach(TEIL[art], x, 'notiz') if art == 'hinweis' else f'<div class="faecher">{PL.fach(TEIL[art], x)}</div>' if art == 'damals' else f'<section class="teil {art}"><h3>{TEIL[art]}</h3>{x}</section>'
        return o
    for n, p in enumerate(P):
        st = ''
        for i, s in enumerate(p['stationen'], 1):
            zitat = f'<blockquote>«{h(s["zitat"]["text"])}»<cite>{h(voll(s["zitat"]["stelle"]))}</cite></blockquote>' if 'zitat' in s else ''
            plan = ''.join(f'<a href="../../{x["adr"]}">Leseplan, Alter {a}: {h(x["titel"])}</a>' for a, x in s['plan'][:3])
            stellen = ''.join(f'<a href="{h(link(x))}">{h(voll(x))}</a>' for x in s['stellen'])
            st += f'{ST.ort(s["stellen"])}<li id="s{i}"><span class="punkt" aria-hidden="true"><svg><use href="../../zeichensatz.svg#{s["zeichen"]}"/></svg></span><h2>{h(satz(s["titel"]))}</h2><p class="st">{stellen}</p>{zitat}{teile(s["teile"])}{f"<p class=im>{plan}</p>" if plan else ""}</li>'
        gut = f'<p class="gut">{ht(p["hinweis"])}</p>' if 'hinweis' in p else ''
        if 'fuer_kleine_kinder' in p: gut += '<p class="gut"><a href="#vorlesen">Zum Vorlesen für die Kleinen</a></p>'
        o = f'<div class="pfad kurzpfad"><p class="einl">{ht(p["einleitung"])}</p>{gut}<ol class="stationen">{st}</ol></div>'
        mehr = ST.ort([])
        if 'vergleich' in p:
            v = p['vergleich']; k = v['kopf']
            mehr += band(f'<h2>{h(v["titel"])}</h2><table class="vergleich"><thead><tr>' + ''.join(f'<th scope="col">{h(x)}</th>' for x in k) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{h(z[0])}</th>' + ''.join(f'{ST.ort([ST.ziel(b, y) for *_, b, y in ST.finde(k[i])])}<td data-k="{h(k[i])}">{ht(x)}</td>' for i, x in enumerate(z[1:], 1)) + '</tr>' for z in v['zeilen']) + '</tbody></table>', 'zart')
        if 'fuer_kleine_kinder' in p:
            v = p['fuer_kleine_kinder']; mehr += band(f'<div class="klein" id="vorlesen"><h2>Zum Vorlesen für die Kleinen</h2><p class="lese">{h(v["text"])}</p><p class="lese"><b>{h(v["frage"])}</b></p><p>{ht(v["hinweis"])}</p></div>', 'minze')
        les = ''.join(f'<li><h3>{h(x["titel"])}</h3><p>{ht(x["text"])}</p><p class="q">Quelle{"n" if len(x["quellen"]) > 1 else ""}: ' + '; '.join(f'<a href="{h(Q[q]["link"])}">{h(Q[q]["angabe"])}</a>' if Q[q].get('link') else h(Q[q]['angabe']) for q in x['quellen']) + '</p></li>' for x in p['lesarten'])
        nach = P[(n + 1) % len(P)]
        mehr += band(f'<h2>Verschieden verstanden</h2><p class="vor">Kirchen und Ausleger lesen diese Stellen nicht gleich. Hier stehen ihre Sichtweisen nebeneinander.</p><ul class="lesarten">{les}</ul>') + \
            band(f'<div class="schluss"><h2>Zum Schluss</h2><p class="lese">{ht(p["schluss"])}</p></div><nav class="weiter" aria-label="Weitere Lesepfade"><a href="../"><small>Zurück</small>Alle Lesepfade</a><a class="r" href="../{nach["slug"]}/"><small>Nächster Lesepfad</small>{h(nach["titel"])}</a></nav>' + ('<p class="zq">Zitate in «…»: Level Bible.</p>' if any('zitat' in s for s in p['stationen']) else '') + PL.reden(p, '../../'))
        seite(f'lesepfade/{p["slug"]}/', f'{p["titel"]} · CLS', band(o) + mehr, 'lesepfade', p['untertitel'], titel('<a class="ort" href="../">Lesepfade</a>', h(p['titel']), h(p['untertitel'])))
