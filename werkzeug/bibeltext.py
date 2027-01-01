"""Bibeltext, der auf einer Seite selbst steht («Hier lesen» im Leseplan). Er kommt beim Bauen aus Level Bible (werkzeug/levelbible.py), mit «der HERR» für JHWH.
Das Fenster, das jede Bibelstelle öffnet, kommt fertig von Level Bible und lädt seinen Text selbst (docs/BIBELSTELLEN.md)"""
import functools, re
from html import escape as h
import levelbible as LB, stellen as ST
OFFEN = 'MRK.16.8'   # Hier endet Markus in den ältesten Handschriften, und im Leseplan ist genau dieser offene Schluss das Thema. Der spätere Zusatz im selben Vers fehlt darum bei «Hier lesen»; im Fenster steht er, leiser und mit Hinweis
@functools.lru_cache(None)
def lade():
    T = {f'{b}.{c}.{v["v"]}': v.get('lord', v['text']) for b, K in LB.buecher().items() for c, k in K.items() for v in k['verses']}
    ab = next(v for v in LB.buecher()['MRK'][16]['verses'] if v['v'] == 8).get('later_from'); return {**T, OFFEN: T[OFFEN][:ab].strip()}
def hinweise(k, c, v):   # fertige Sätze, etwa zu Versen, die in den ältesten Handschriften fehlen
    return [n for n in LB.buecher()[k][c].get('notes', []) if n['from'] <= v <= n['to'] and f'{k}.{c}.{n["from"]}' != OFFEN]
def quelle(V, herr):
    """So zitieren wir: mit dem jüngsten Datum der gezeigten Abschnitte. Es meint immer die letzte Fassung bis zu diesem Tag"""
    d = max(f['date'] for k, c, v in V for f in LB.buecher()[k][c]['versions'] if f['from'] <= v <= f['to'])
    return f'Level Bible, nah am Urtext übersetzt. Fassung vom {".".join(reversed(d.split("-")))}.' + (' Für Gottes Namen JHWH schreiben wir hier «der HERR».' if herr else '')
AUF = '«‹„'; ZU = '»›“'; DOPPELT = re.compile(r'«\s*«|»\s*»|‹\s*‹|›\s*›|„\s*„|“\s*“')
def rede(L):
    '''Ein Ausschnitt beginnt oder endet oft mitten in einer Rede: fehlende Anführungszeichen am Rand ergänzen, nie eines doppelt (gleich wie im Fenster).
    Geht es nicht auf, bleibt der Text unverändert und der zweite Wert ist True (meldet pruefen.py)'''
    if not L: return L, False
    vorn = []; offen = 0   # Tiefen: 0 «…», 1 ‹…›, 2 „…“
    for z in ''.join(L):
        if z in AUF:
            if not offen: offen = AUF.index(z); vorn += range(offen)   # ein Zitat in einer Rede, die vorher begonnen hat
            if AUF.index(z) != offen: return L, True
            offen += 1
        elif z in ZU:
            if offen and ZU.index(z) == offen - 1: offen -= 1
            elif not offen: vorn.append(ZU.index(z))
            else: return L, True
    M = list(L); M[0] = ''.join(AUF[i] for i in sorted(vorn)) + M[0]; M[-1] += ''.join(ZU[i] for i in reversed(range(offen)))
    return (L, True) if len(set(vorn)) < len(vorn) or DOPPELT.search(' '.join(M)) else (M, False)
WORTE = (   # Wörter, die fast niemand kennt, mit einem Satz unter dem Text. Bücher angeben, wo das Wort noch etwas anderes heissen kann (Sela ist auch ein Ort)
    ({'PSA', 'HAB'}, r'\bSela\b', 'Was «Sela» heisst, weiss heute niemand sicher. Vielleicht war es ein Zeichen für die Musik.'),
    (None, r'\bJah\b', '«Jah» ist die kurze Form von Gottes Namen. Die lange ist JHWH, dafür steht hier «der HERR». «Jah» steckt auch in «Halleluja», das heisst: Lobt Jah!'),
    (None, r'\bFrevler', '«Frevler» sind Menschen, die Unrecht tun.'),
    ({'EXO', 'NUM'}, r'\bHeerscharen\b', '«Heerscharen» sind hier die Israeliten, geordnet wie ein Heer.'),
    (None, r'\bder Heerscharen\b', '«Heerscharen» sind grosse Heere. Bei «HERR der Heerscharen» denken viele an die Engel oder an die Sterne.'),
    (None, r'\bZion\b', '«Zion» ist ein Hügel in Jerusalem. Oft ist die ganze Stadt gemeint.'),
    ({'HOS', 'ISA', 'JER'}, r'(?<!Gebirge )\bEfraim\b', '«Efraim» ist hier meist Israel, das Reich im Norden.'),
    ({'ZEC'}, r'\bEfraim\b', '«Efraim» ist hier der Norden des Landes.'),
    ({'HOS'}, r'\b(Lo-)?(Ruhama|Ammi)\b', '«Lo-Ruhama» heisst «Kein Erbarmen», «Lo-Ammi» heisst «Nicht mein Volk». Ohne «Lo» heisst es «Erbarmen» und «Mein Volk».'),
    ({'ISA'}, r'\bReis\b', '«Reis» ist hier kein Korn, sondern ein junger Zweig.'),
    ({'ISA'}, r'\bKopfbund\b', 'Ein «Kopfbund» ist ein Tuch, das man um den Kopf wickelt.'),
    ({'EZK'}, r'\bMenschenkind\b', '«Menschenkind» heisst hier der Prophet Hesekiel.'),
    ({'DAN'}, r'\bBeltschazzar\b', '«Beltschazzar» heisst Daniel in Babylon. König Belschazzar ist jemand anders.'),
    ({'DAN', 'EST', 'EZR'}, r'\bSatrapen\b', '«Satrapen» waren hohe Beamte. Jeder verwaltete ein Gebiet.'),
    ({'DAN'}, r'\bChaldäer', '«Chaldäer» war der Name eines Volks in Babylon. Im Buch Daniel heissen auch Gelehrte so.'),
    ({'JER', 'EZK', 'ISA', '2KI', '2CH', 'HAB'}, r'\bChaldäer', 'Die «Chaldäer» waren ein Volk in Babylon.'),
    ({'JER', 'EZK'}, r'\bNebukadrezzar', '«Nebukadrezzar» ist König Nebukadnezzar. Die Bibel schreibt seinen Namen auf zwei Arten.'),
    ({'JER'}, r'\bJechonja', 'König «Jechonja» heisst an anderen Stellen Jojachin.'),
    ({'JER'}, r'\bWachthof\b', 'Der «Wachthof» war ein Hof beim Königshaus. Dort bewachte man Gefangene.'),
    ({'JER'}, r'\bLöserecht\b', '«Löserecht» heisst: Verwandte durften ein Feld zuerst kaufen, damit es in der Familie blieb.'),
    ({'JOB'}, r'\bLöser\b', 'Ein «Löser» befreit Verwandte aus der Not. In anderen Bibeln steht hier «Erlöser».'),
    ({'RUT'}, r'\bLöser\b', 'Ein «Löser» war ein naher Verwandter, der in der Not half, zum Beispiel ein Feld zurückkaufte.'),
    (None, r'\bSchl(auch|äuchen?)\b', 'Ein «Schlauch» war ein Beutel aus Leder, für Wasser oder Wein.'),
    ({'JER'}, r'\bSchilo\b', 'In «Schilo» stand früher Gottes Heiligtum. Später wurde es zerstört.'),
    ({'DAN'}, r'\bHochbetagt', '«Hochbetagt» heisst sehr alt.'),
    ({'JOL'}, r'\bNager\b|\bFresser\b', '«Nager» und «Fresser» sind hier Heuschrecken.'),
    ({'LAM', 'MIC', 'ZEP', 'ZEC'}, r'\bTochter (Zion|Jerusalem)\b', '«Tochter Zion» heisst die Stadt Jerusalem, als wäre sie eine Frau.'),
    ({'AMO', 'ZEC'}, r'\bim Tor\b|\bin euren Toren\b', 'Das «Tor» ist das Stadttor. Dort sprachen die Ältesten Recht.'),
    ({'AMO', 'LAM'}, r'\bWermut\b', '«Wermut» ist eine Pflanze, die sehr bitter schmeckt.'),
    ({'AMO'}, r'\bMaulbeerfeigen\b', '«Maulbeerfeigen» sind kleine Feigen. Man ritzte sie wohl an, damit sie reif wurden.'),
    ({'AMO', 'MIC'}, r'\bEfa\b', 'Mit dem «Efa» mass man Getreide.'),
    ({'AMO'}, r'\bSchekel\b', 'Mit dem «Schekel», einem Gewicht, wog man das Silber zum Bezahlen.'),
    ({'MIC'}, r'\bPflugschar', '«Pflugscharen» schneiden beim Pflügen den Boden auf. «Winzermesser» braucht man für die Reben.'),
    ({'HAB'}, r'\bBollwerk\b', 'Ein «Bollwerk» ist eine starke Mauer zum Schutz vor Feinden.'),
    ({'HAB'}, r'Für den Chorleiter', '«Für den Chorleiter» steht auch über vielen Psalmen. Es ist eine Angabe zur Musik.'),
    ({'MAL'}, r'\bLäuterer', 'Ein «Läuterer» schmilzt Silber oder Gold, bis es rein ist.'),
    ({'MAL'}, r'\bZehnten\b', 'Der «Zehnte» ist ein Zehntel von Ernte und Vieh, das man abgab.'),
    ({'MAL'}, r'\bBann\b', '«Bann» heisst hier: völlige Vernichtung.'),
    ({'PSA'}, r'Für den Chorleiter|\b[Ee]in Maskil\b', 'Die ersten Worte sind eine Überschrift. Sie sagt zum Beispiel, von wem oder für wen das Lied ist. Nicht alles davon versteht man heute noch.'))
def worte(k, t): return [satz for B, m, satz in WORTE if (not B or k in B) and re.search(m, t)]
def hier(x, T, verse, voll, haupt=None):
    """Je Stelle ein Aufklapper mit Länge. Steht ein Vers nicht im Text, sagt das der Hinweis von Level Bible darunter"""
    o = ''
    for s in x['stellen']:
        t = ''; kap = None; fein = []; V = sorted(verse(s), key=lambda q: q[1:]); da_ = [q for q in V if '%s.%d.%d' % q in T]
        ohne = [q for q in V if q not in da_ and not hinweise(*q)]; assert not ohne, f'Level Bible hat keinen Text und keinen Hinweis zu {ohne}'
        if not da_: o += f'<p class="wohin">{h(voll(s))}: {h(" ".join(dict.fromkeys(z["text"] for q in V for z in hinweise(*q))))}</p>'; continue
        text = dict(zip(da_, rede([T['%s.%d.%d' % q] for q in da_])[0])); minuten = max(1, round(sum(len(z.split()) for z in text.values()) / 130))   # vorgelesen
        for q in V:
            c2, n = ST.luther(*q); fein += [z['text'] for z in hinweise(*q) if z['text'] not in fein]
            if q not in text: continue
            if c2 != kap: t += ('</p>' if kap else '') + '<p>'
            t += f'<sup>{f"{c2},{n}" if c2 != kap else n}</sup>{h(text[q])} '; kap = c2
        fein += worte(V[0][0], ' '.join(text.values()))
        laenge = f'{len(da_)} Vers{"e" if len(da_) > 1 else ""}, etwa {minuten} Minute{"n" if minuten > 1 else ""}'
        o += f'<details class="hier"><summary><span class="kn {"voll" if s is haupt else "tanne"}">{"Hier lesen" if len(x["stellen"]) == 1 else h(voll(s))}</span> <small>{laenge}</small></summary><div class="bibeltext"><h3>{h(voll(s))}</h3>{t}</p>' + ''.join(f'<p class="fein">{h(z)}</p>' for z in fein) + \
             f'<p class="fein">{quelle(da_, "HERR" in t)} <a href="{h(ST.adresse(*ST.teile(s)))}">Hintergrund und Urtext in Level Bible&nbsp;<span aria-hidden="true">↗︎</span></a></p></div></details>'
    return o
