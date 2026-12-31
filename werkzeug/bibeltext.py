"""Bibeltext zum Lesen auf der Seite: Level Bible (CC0), alle Bücher, die dort fertig sind.
Holen: python3 werkzeug/bibeltext.py [Ordner von bible-app]  →  inhalte/bibeltext.json. Gelesen wird origin/main, nicht der Ordner selbst.
Anzeigen: hier() im Leseplan, kapitel() für das Fenster, das jede Bibelstelle öffnet (website/bibelstelle.js, docs/BIBELSTELLEN.md)"""
import functools, json, pathlib, re, subprocess, sys
from html import escape as h
import gottesname as GN, stellen as ST
W = pathlib.Path(__file__).resolve().parent.parent; ZIEL = W / 'inhalte/bibeltext.json'; APP = W.parent.parent / 'bible-app'
# Diese Verse zählt die Lutherbibel mit, sie stehen aber nicht in den ältesten Handschriften und darum nicht in unserer Übersetzung
SPAETER = {'MAT.17.21', 'MAT.18.11', 'MAT.23.14', 'MRK.7.16', 'MRK.9.44', 'MRK.9.46', 'MRK.11.26', 'MRK.15.28', 'LUK.17.36', 'LUK.23.17', 'JHN.5.4', 'ACT.8.37', 'ACT.15.34', 'ACT.24.7', 'ACT.28.29', 'NEH.7.68'}
HANDSCHRIFT = {'NEH.7.68': 'Vers 68 steht nur in einem Teil der hebräischen Handschriften.', **{k: f'Vers {k.split(".")[2]} steht nicht in den ältesten Handschriften.' for k in SPAETER - {'NEH.7.68'}},
               'MAT.16.2-3': 'Die Worte über das Wetter in den Versen 2 und 3 stehen nicht in den ältesten Handschriften.', 'MRK.16.9-20': 'Die Verse 9 bis 20 stehen nicht in den ältesten Handschriften.',
               'JHN.7.53-53': 'Die Verse 7,53 bis 8,11 stehen nicht in den ältesten Handschriften.', 'JHN.8.1-11': 'Die Verse 7,53 bis 8,11 stehen nicht in den ältesten Handschriften.', 'ROM.16.24': 'Vers 24 steht nicht in den ältesten Handschriften.',
               'JOS.21.36-37': 'Die Verse 36 und 37 fehlen in einigen hebräischen Handschriften.'}
def handschrift(k, c):   # [von, bis, Satz] für ein Kapitel
    o = []
    for x, t in HANDSCHRIFT.items():
        b, d, v = x.split('.'); a, _, e = v.partition('-')
        if (b, int(d)) == (k, c): o.append([int(a), int(e or a), t])
    return sorted(o)
# Reden, denen in der Vorlage ein Anführungszeichen fehlt: erster und letzter Vers. ergaenze() setzt nur, was wirklich noch fehlt;
# ist die Vorlage korrigiert, bleibt der Text, wie er ist. Dann darf die Zeile hier weg, muss aber nicht.
REDEN = [('RUT.2.8', 'RUT.2.9'), ('MAT.25.26', 'MAT.25.30'), ('JHN.14.1', 'JHN.14.4'), ('JHN.16.16', 'JHN.16.16')]
PAAR = {'»': '«', '›': '‹'}; DOPPELT = re.compile(r'«\s*«|»\s*»|‹\s*‹|›\s*›')
def ort(k): return tuple(map(int, k.split('.')[1:]))
def ergaenze(T):
    '''Gibt T mit ergänzten Zeichen zurück. Geht das ganze Buch durch und weiss so bei jedem Vers, ob schon eine Rede offen ist'''
    T = dict(T)
    for b in {a[:3] for a, _ in REDEN}:
        offen = []
        for k in sorted((k for k in T if k[:3] == b), key=ort):
            t = T[k].strip()
            if any(k == a for a, _ in REDEN) and not offen and '«' not in t: t = '«' + t
            for z in t:
                if z in '«‹': offen.append((z, ort(k)))
                elif z in PAAR and offen and offen[-1][0] == PAAR[z]: offen.pop()
            for a, e in REDEN:   # schliessen nur, was in dieser Rede aufging, nicht eine längere Rede darum herum
                if k == e and offen and offen[-1][0] == '«' and ort(a) <= offen[-1][1]: t += '»'; offen.pop()
            T[k] = t
    return T
def lesbar(k, t):
    if k == 'MRK.16.8': t = re.sub(r'\s*⟦.*?⟧', '', t)   # ein späterer, kurzer Schluss
    return re.sub('[⟦⟧]', '', t).strip()
@functools.lru_cache(None)
def lade(): return json.loads(ZIEL.read_text(encoding='utf-8'))['verse'] if ZIEL.exists() else {}
@functools.lru_cache(None)
def fassungen():
    """Je Buch die Verse, ab denen ein anderes Datum gilt: [((Kapitel, Vers), Datum)]. Level Bible datiert jeden Abschnitt (dort docs/VERSIONIERUNG.md)"""
    F = {}
    for k, d in json.loads(ZIEL.read_text(encoding='utf-8'))['fassung'].items(): F.setdefault(k[:3], []).append((ort(k), d))
    return F
def fassung(k): return next((d for o, d in reversed(fassungen()[k[:3]]) if o <= ort(k)), '')
def quelle(K, herr):
    """So zitieren wir: mit dem jüngsten Datum der gezeigten Abschnitte. Es meint immer die letzte Fassung bis zu diesem Tag"""
    d = max(map(fassung, K)); return 'Level Bible, nah am Urtext übersetzt.' + (f' Fassung vom {".".join(reversed(d.split("-")))}.' if d else '') + (' Für Gottes Namen JHWH schreiben wir hier «der HERR».' if herr else '')
def rede(L):
    '''Ein Ausschnitt beginnt oder endet oft mitten in einer Rede: fehlende Anführungszeichen am Rand ergänzen, nie eines doppelt.
    Geht es nicht auf, bleibt der Text unverändert und der zweite Wert ist True (meldet pruefen.py)'''
    vorn = ''; offen = []
    for z in ''.join(L):
        if z in '«‹':
            if z == '‹' and not offen: vorn = '«' + vorn; offen = ['«']   # ein Zitat in einer Rede, die vorher begonnen hat
            elif offen and offen[-1] == z: return L, True
            offen.append(z)
        elif z in PAAR:
            if offen and offen[-1] == PAAR[z]: offen.pop()
            elif not offen: vorn = PAAR[z] + vorn
            else: return L, True
    M = list(L); M[0] = vorn + M[0]; M[-1] += ''.join({'«': '»', '‹': '›'}[z] for z in reversed(offen))
    return (L, True) if DOPPELT.search(' '.join(M)) else (M, False)
def ganz(T, V): return all('%s.%d.%d' % x in T or '%s.%d.%d' % x in SPAETER for x in V)
def da(x, T, verse): return [s for s in x['stellen'] if ganz(T, verse(s))]
def hier(x, T, verse, voll, haupt=None):
    """Je Stelle, die ganz übersetzt ist, ein Aufklapper mit Länge; dazu die Stellen, die es nur ausserhalb gibt"""
    D = da(x, T, verse); o = ''
    for i, s in enumerate(D):
        t = ''; kap = None; fein = []; V = sorted(verse(s), key=lambda q: q[1:]); da_ = ['%s.%d.%d' % q for q in V if '%s.%d.%d' % q in T]
        text = dict(zip(da_, rede([T[q] for q in da_])[0])); minuten = max(1, round(sum(len(z.split()) for z in text.values()) / 130))   # vorgelesen
        for k, c, v in V:
            c2, n = ST.luther(k, c, v); key = f'{k}.{c}.{v}'; fein += [z for a, b, z in handschrift(k, c) if a <= v <= b and z not in fein]
            if key not in T: continue
            if c2 != kap: t += ('</p>' if kap else '') + '<p>'
            t += f'<sup>{f"{c2},{n}" if c2 != kap else n}</sup>{h(text[key])} '; kap = c2
        laenge = f'{len(da_)} Vers{"e" if len(da_) > 1 else ""}, etwa {minuten} Minute{"n" if minuten > 1 else ""}'
        o += f'<details class="hier"><summary><span class="kn {"voll" if s is haupt else "tanne"}">{"Hier lesen" if len(x["stellen"]) == 1 else h(voll(s))}</span> <small>{laenge}</small></summary><div class="bibeltext"><h3>{h(voll(s))}</h3>{t}</p>' + ''.join(f'<p class="fein">{h(z)}</p>' for z in fein) + \
             f'<p class="fein">{quelle(da_, "HERR" in t)} <a href="{h(ST.adresse(*ST.teile(s)))}">Hintergrund und Urtext in Level Bible&nbsp;<span aria-hidden="true">↗︎</span></a></p></div></details>'
    return o, [s for s in x['stellen'] if s not in D]
def kapitel(ziel):
    """Je Kapitel eine kleine Datei: {k: Buch, v: [[Vers, Text]], f: [[ab Vers, Datum der Fassung]], h: [[von, bis, Satz zu den Handschriften]]}. Gezählt wird wie in Level Bible; wo die Lutherbibel anders zählt, stehen Kapitel und Vers dahinter"""
    K = {}; ziel.mkdir()
    for x, t in lade().items(): k, c, v = x.split('.'); c, v = int(c), int(v); l = ST.luther(k, c, v); K.setdefault((k, c), []).append([v, t] + ([*l] if l != (c, v) else []))
    F = lambda k, c, V: [[V[0][0], d]] if (d := fassung(f'{k}.{c}.{V[0][0]}')) else []
    for (k, c), V in K.items(): g = handschrift(k, c); f = F(k, c, V) + [[o[1], d] for o, d in fassungen()[k] if o[0] == c and o[1] > V[0][0]]; (ziel / f'{k}.{c}.json').write_text(json.dumps({'k': ST.NAME[k], 'v': V, 'f': f, **({'h': g} if g else {})}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return {k for k, _ in K}
def vorlage(app):
    git = lambda *a, ein='': subprocess.run(['git', '-C', str(app), *a], input=ein.encode(), capture_output=True, check=True).stdout
    L = [f for f in git('ls-tree', '--name-only', 'origin/main', 'data/translations/').decode().split() if re.search(r'/TRANS-[\w-]+-DE-WORKING\.json$', f)]; assert L, 'keine Übersetzung gefunden'
    roh = git('cat-file', '--batch', ein=''.join(f'origin/main:{f}\n' for f in L)); p = 0; T = {}; D = {}
    for f in L:
        e = roh.index(b'\n', p); n = int(roh[p:e].split()[2]); d = json.loads(roh[e + 1:e + 1 + n]); p = e + n + 2
        for k, v in d.get('text_by_reference', {}).items(): assert k not in T, k; T[k] = v.strip(); D[k] = (d.get('version') or {}).get('date') or ''
    return T, D
def holen(app):
    T, D = vorlage(app); n = {k: i for i, k in enumerate(ST.CODE)}; key = lambda q: (n[q[:3]], *ort(q)); soll = lambda b: {f'{b}.{c}.{v}' for c, z in enumerate(ST.BUCH[b]['verse'], 1) for v in range(1, z + 1)}
    B = {k[:3] for k in T}; halb = {b for b in B if soll(b) - set(T) - SPAETER}; print('Noch nicht ganz übersetzt:', ', '.join(sorted(halb, key=n.get)) or 'keines')
    T = {k: T[k] for k in sorted(T, key=key) if k[:3] not in halb}; F = GN.lade(); o = {}; offen = []; davor = ''
    for k, t in T.items():   # zuerst der Gottesname, dann die Anführungszeichen: So bleibt die Prüfsumme die der Vorlage
        o[k] = GN.setze(k, t, F, davor[4:] if davor[:3] == k[:3] else ''); davor = k[:4] + t
        if o[k] is None: offen.append(k)
    if offen: sys.exit(f'{len(offen)} Verse sind neu oder geändert. In welchem Fall steht der Gottesname? Vorschlag prüfen, dann eintragen:\n' + '\n'.join(f'python3 werkzeug/gottesname.py {k} {GN.vorschlag(T[k])}   # {T[k]}' for k in offen))
    o = {k: lesbar(k, t) for k, t in ergaenze(o).items()}
    W_ = {}; vor = None
    for k in o:
        if (k[:3], D[k]) != vor: W_[k] = D[k]; vor = k[:3], D[k]
    stand = subprocess.run(['git', '-C', str(app), 'log', '-1', '--format=%h vom %ad', '--date=format:%d.%m.%Y', 'origin/main', '--', 'data/translations'], capture_output=True, text=True).stdout.strip()
    d = {'titel': 'Bibeltext zum Lesen auf der Seite', 'zweck': 'Level Bible, nah am Urtext übersetzt, alle Bücher, die dort fertig sind. Nicht hier ändern: Der Text wird mit `python3 werkzeug/bibeltext.py` neu geholt. `fassung`: Ab diesem Vers gilt dieses Datum.', 'stand': f'Level Bible, {stand}. Arbeitsübersetzung, CC0, noch nicht von einer Fachperson geprüft.', 'fassung': W_, 'verse': o}
    assert not [k for k, v in o.items() if re.search(r'[⟦⟧\[\]]|JHWH', v) or DOPPELT.search(v)]
    ZIEL.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); print(len(o), 'Verse aus', len(B - halb), 'Büchern')
if __name__ == '__main__': sys.dont_write_bytecode = True; holen(sys.argv[1] if len(sys.argv) > 1 else APP)
