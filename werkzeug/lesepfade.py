"""Die Lesepfade: Übersicht, Liste für die Startseite und je Pfad eine Seite mit Stationen, Vergleich und Lesarten."""
from html import escape as h
zahl = lambda n: {2: 'Zwei', 3: 'Drei', 4: 'Vier', 5: 'Fünf', 6: 'Sechs', 7: 'Sieben', 8: 'Acht', 9: 'Neun', 10: 'Zehn'}.get(n, str(n))
satz = lambda t: t[:-1] if t.endswith('.') else t   # Überschriften ohne Schlusspunkt
def kurz(S):
    """«5Mo 7,7–9» → «5Mo 7»; kommt ein Kapitel mehrmals vor, bleibt der erste Vers stehen"""
    k = [s['stellen'][0]['text'].split('–')[0] for s in S]; c = [x.split(',')[0] for x in k]
    return [x if c.count(y) > 1 else y for x, y in zip(k, c)]
def liste(D, pfad):
    """Jeder Pfad als Linie mit Stationen"""
    return '<ul class="pfade">' + ''.join(f'<li><a href="{pfad}{p["slug"]}/"><h3>{h(p["titel"])}</h3><p>{h(p["untertitel"])}</p><ol class="linie" aria-label="{len(p["stationen"])} Stationen">' + ''.join(f'<li>{h(x)}</li>' for x in kurz(p['stationen'])) + '</ol></a></li>' for p in D['pfade']) + '</ul>'
def bauen(D, W):
    seite, band, titel, voll, link, ht, TEIL = (W[k] for k in ('seite', 'band', 'titel', 'voll', 'link', 'ht', 'TEIL')); Q = {q['id']: q for q in D['quellen']}; P = D['pfade']
    seite('lesepfade/', 'Lesepfade · CLS', band(liste(D, '')), 'lesepfade', 'Fünf Wege durch die Bibel, je zu einem Thema',
          titel('', 'Lesepfade', 'Der Leseplan geht nach Alter. Ein Lesepfad folgt einem Thema, Station um Station durch die Bibel. Für Jugendliche, Erwachsene und Gruppen.'))
    def teile(T):
        o = ''; nach = {}
        for t in T: nach.setdefault(t['art'], []).append(t)
        for art in ('hinweis', 'einstieg', 'beobachten', 'damals', 'entdecken', 'weiterdenken'):
            if art not in nach: continue
            if art == 'entdecken': x = ''.join(f'<details><summary>{h(t["frage"])}<span class="zeig"></span></summary><p class="loesung">{ht(t["antwort"])}</p></details>' for t in nach[art])
            else: x = ''.join(f'<p>{ht(t["text"])}</p>' for t in nach[art])
            o += f'<section class="teil {art}"><h3>{TEIL[art]}</h3>{x}</section>'
        return o
    for n, p in enumerate(P):
        st = ''
        for i, s in enumerate(p['stationen'], 1):
            zitat = f'<blockquote>«{h(s["zitat"]["text"])}»<cite>{h(voll(s["zitat"]["stelle"]))}</cite></blockquote>' if 'zitat' in s else ''
            plan = ''.join(f'<a href="../../leseplan/{a}/#{x["id"]}">Leseplan, Alter {a}: {h(x["titel"])}</a>' for a, x in s['plan'][:3])
            stellen = ''.join(f'<a href="{h(link(x)[0])}">{h(voll(x))} <small>{link(x)[1]}</small></a>' for x in s['stellen'])
            st += f'<li id="s{i}"><h2>{h(satz(s["titel"]))}</h2><p class="st">{stellen}</p>{zitat}{teile(s["teile"])}{f"<p class=im>{plan}</p>" if plan else ""}</li>'
        gut = f'<p class="gut">{ht(p["hinweis"])}</p>' if 'hinweis' in p else ''
        if 'fuer_kleine_kinder' in p: gut += '<p class="gut"><a href="#vorlesen">Zum Vorlesen für die Kleinen</a></p>'
        o = f'<div class="pfad"><p class="einl">{ht(p["einleitung"])}</p>{gut}<ol class="stationen">{st}</ol></div>'
        mehr = ''
        if 'vergleich' in p:
            v = p['vergleich']; k = v['kopf']
            mehr += band(f'<h2>{h(v["titel"])}</h2><table class="vergleich"><thead><tr>' + ''.join(f'<th scope="col">{h(x)}</th>' for x in k) + '</tr></thead><tbody>' + ''.join(f'<tr><th scope="row">{h(z[0])}</th>' + ''.join(f'<td data-k="{h(k[i])}">{ht(x)}</td>' for i, x in enumerate(z[1:], 1)) + '</tr>' for z in v['zeilen']) + '</tbody></table>', 'zart')
        if 'fuer_kleine_kinder' in p:
            v = p['fuer_kleine_kinder']; mehr += band(f'<div class="klein" id="vorlesen"><h2>Zum Vorlesen für die Kleinen</h2><p class="lese">{h(v["text"])}</p><p class="lese"><b>{h(v["frage"])}</b></p><p>{ht(v["hinweis"])}</p></div>', 'minze')
        les = ''.join(f'<li><h3>{h(x["titel"])}</h3><p>{ht(x["text"])}</p><p class="q">Quelle{"n" if len(x["quellen"]) > 1 else ""}: ' + '; '.join(f'<a href="{h(Q[q]["link"])}">{h(Q[q]["angabe"])}</a>' if Q[q].get('link') else h(Q[q]['angabe']) for q in x['quellen']) + '</p></li>' for x in p['lesarten'])
        nach = P[(n + 1) % len(P)]
        mehr += band(f'<h2>Verschieden verstanden</h2><p class="vor">Kirchen und Ausleger lesen diese Stellen nicht gleich. Hier stehen ihre Sichtweisen nebeneinander.</p><ul class="lesarten">{les}</ul>') + \
            band(f'<div class="schluss"><h2>Zum Schluss</h2><p class="lese">{ht(p["schluss"])}</p></div><nav class="weiter" aria-label="Weitere Lesepfade"><a href="../"><small>Zurück</small>Alle Lesepfade</a><a class="r" href="../{nach["slug"]}/"><small>Nächster Lesepfad</small>{h(nach["titel"])}</a></nav>' + ('<p class="zq">Zitate in «…»: Übersetzung von Level Bible.</p>' if any('zitat' in s for s in p['stationen']) else ''))
        seite(f'lesepfade/{p["slug"]}/', f'{p["titel"]} · CLS', band(o) + mehr, 'lesepfade', p['untertitel'], titel('<a class="ort" href="../">Lesepfade</a>', h(p['titel']), h(p['untertitel'])))
