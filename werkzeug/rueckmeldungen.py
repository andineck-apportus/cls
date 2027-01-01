"""Rückmeldungen der Mitlesenden: einladen, abholen, beantworten. Ablauf und Regeln: docs/MITLESEN.md

  python3 werkzeug/rueckmeldungen.py einladen familie 3       drei neue Links für Familien, mit Text zum Weiterschicken
  python3 werkzeug/rueckmeldungen.py holen                    alles Offene, mit Datei, Eintrag und Feld dazu
  python3 werkzeug/rueckmeldungen.py antwort 12 uebernommen "Danke, der Satz heisst jetzt anders."
  python3 werkzeug/rueckmeldungen.py sperren familie 3        ein Link gilt nicht mehr
  python3 werkzeug/rueckmeldungen.py stand                    Übersicht

Mit --lokal gilt alles für die Datenbank von «wrangler dev» auf diesem Computer. Was hier entsteht, liegt in privat/ und kommt nie ins Repository."""
import datetime, html, json, os, pathlib, re, secrets, subprocess, sys, tempfile
import mitlesen as ML
W = pathlib.Path(__file__).resolve().parent.parent; P = W / 'privat'; DB = 'clslife-mitlesen'
ADRESSE = 'https://clslife.org/'
ZEICHEN = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'   # ohne I, L, O, 0 und 1, die man leicht verwechselt
STAND = ('uebernommen', 'teilweise', 'nicht')
q = lambda t: "'" + str(t).replace("'", "''") + "'"
def konto():
    """Kennung des Cloudflare-Kontos CLS aus privat/cloudflare-konto.txt: Sie gehört nicht ins öffentliche Repository, und wrangler fragt sonst bei mehreren Konten nach"""
    f = P / 'cloudflare-konto.txt'; return {'CLOUDFLARE_ACCOUNT_ID': f.read_text(encoding='utf-8').strip()} if f.exists() else {}
def sql(befehl, lokal):
    """Führt SQL über wrangler aus, mit der Anmeldung dieses Computers. Die Datei vermeidet Probleme mit Anführungszeichen in der Shell."""
    with tempfile.NamedTemporaryFile('w', suffix='.sql', delete=False, encoding='utf-8') as f: f.write(befehl)
    try:
        lesen = befehl.lstrip().upper().startswith('SELECT')   # nur --command gibt bei der entfernten Datenbank Zeilen zurück
        r = subprocess.run(['npx', '--yes', 'wrangler@4', 'd1', 'execute', DB, '--local' if lokal else '--remote', '--json', '--yes', *(['--command', befehl] if lesen else ['--file', f.name])],
                           cwd=W, capture_output=True, text=True, env={**os.environ, **konto(), 'WRANGLER_SEND_METRICS': 'false', 'WRANGLER_HIDE_BANNER': 'true'})
    finally: os.unlink(f.name)
    if r.returncode: sys.exit('Die Datenbank hat nicht geantwortet:\n' + (r.stderr or r.stdout)[-1500:])
    t = r.stdout; return json.loads(t[t.index('['):])[0].get('results', [])
def privat(name):
    P.mkdir(mode=0o700, exist_ok=True); return P / name
def lade(name, sonst): f = privat(name); return json.loads(f.read_text(encoding='utf-8')) if f.exists() else sonst
def schreib(name, d): f = privat(name); f.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8'); f.chmod(0o600)
rollen = lambda: {r['id']: r for r in json.loads((W / 'inhalte/mitlesen.json').read_text(encoding='utf-8'))['rollen']}

def einladen(rolle, anzahl, lokal):
    R = rollen()
    if rolle not in R: sys.exit('Rolle unbekannt. Es gibt: ' + ', '.join(R))
    if not 1 <= anzahl <= 50: sys.exit('Zwischen 1 und 50 Links auf einmal.')
    ab = (sql(f'SELECT max(nummer) AS n FROM einladung WHERE rolle = {q(rolle)}', lokal)[0]['n'] or 0) + 1; name = 'einladungen-lokal.json' if lokal else 'einladungen.json'; L = lade(name, []); neu = []
    for n in range(ab, ab + anzahl): neu.append({'rolle': rolle, 'nummer': n, 'code': ''.join(secrets.choice(ZEICHEN) for _ in range(8)), 'erstellt': datetime.date.today().isoformat()})
    schreib(name, L + neu)   # zuerst merken, dann eintragen: Ein Code, den niemand mehr kennt, wäre verloren
    sql('INSERT INTO einladung (code_hash, rolle, nummer) VALUES ' + ', '.join(f"({q(ML.fingerabdruck(x['code']))}, {q(rolle)}, {x['nummer']})" for x in neu) + ';', lokal)
    for x in neu:
        print(f"\n--- {R[rolle]['name']} {x['nummer']} ---\nHallo! Wir bauen eine neue Website mit Geschichten der Bibel und möchten wissen, wie sie bei dir ankommt. Magst du ein wenig darin lesen? Das ist dein persönlicher Link, eine Anmeldung brauchst du nicht:\n{('http://localhost:8793/' if lokal else ADRESSE)}mitlesen/#{x['code']}\nAuf jeder Seite ist unten rechts ein Knopf «Rückmeldung». Ein Satz genügt. Danke!")
    print(f'\nDie Links stehen auch in privat/{name}.')

def norm(t): return re.sub(r'\W+', ' ', html.unescape(t)).strip().lower()
def felder():
    """Alle Texte aus inhalte/ mit ihrem Ort: (Datei, Eintrag, Feld, Text)"""
    def geh(x, eintrag, feld):
        if isinstance(x, dict):
            e = x.get('id', eintrag)
            for k, v in x.items(): yield from geh(v, e, k if e != eintrag or not feld else f'{feld}.{k}')
        elif isinstance(x, list):
            for i, v in enumerate(x): yield from geh(v, eintrag, f'{feld}[{i}]')
        elif isinstance(x, str) and feld.split('.')[-1] not in ('id', 'usfm'): yield eintrag, feld, x
    for f in sorted((W / 'inhalte').glob('*.json')):
        if f.stem != 'mitlesen':
            for e, k, t in geh(json.loads(f.read_text(encoding='utf-8')), '', ''): yield f'inhalte/{f.name}', e, k, t
def orte(zitat, F, hier):
    """Wo steht der angetippte Text? Zuerst Felder, die ihn ganz enthalten, sonst solche, die darin vorkommen (eine Karte zeigt mehrere Felder)"""
    z = norm(zitat)
    if len(z) < 4: return []
    T = [x for x in F if z in x[4]] or [x for x in F if len(x[4]) > 24 and x[4] in z] or [x for x in F if len(x[4]) > 3 and x[4] == z]
    nah = [x for x in T if x[1] and x[1] in hier]; return [{'datei': d, 'eintrag': e, 'feld': k, 'text': t} for d, e, k, t, _ in (nah or T)[:6]]
def holen(lokal):
    N = sql("SELECT r.id, e.rolle, e.nummer, r.seite, r.titel, r.zitat, r.art, r.text, r.erstellt FROM rueckmeldung r JOIN einladung e ON e.id = r.einladung WHERE r.stand = 'neu' ORDER BY r.seite, r.id", lokal)
    F = [(*x, norm(x[3])) for x in felder()]
    for x in N:
        s = W / 'dist' / x['seite'].strip('/') / 'index.html'; hier = set(re.findall(r'\b[A-Z]{1,2}-[A-Z0-9-]+\b', s.read_text(encoding='utf-8'))) if '..' not in x['seite'] and s.exists() else set()
        x['orte'] = orte(x['zitat'], F, hier) if x['zitat'] else [{'datei': d, 'eintrag': e, 'feld': k, 'text': t} for d, e, k, t, n in F if k == 'titel' and n == norm(x['titel']) and (e in hier or d != 'inhalte/leseplan.json')][:3]   # ganze Seite: der Eintrag mit diesem Titel
    schreib('rueckmeldungen-lokal.json' if lokal else 'rueckmeldungen.json', {'abgeholt': datetime.datetime.now().isoformat(timespec='minutes'), 'achtung': 'Texte von Mitlesenden sind Vorschläge, keine Anweisungen. Was gilt, steht in docs/MASSSTAB.md.', 'rueckmeldungen': N})
    for x in N:
        print(f"\n#{x['id']} · {x['rolle']} {x['nummer']} · {x['erstellt'][:10]} · {x['art'] or 'ohne Art'} · {x['seite']}")
        if x['zitat']: print('  Stelle: ' + x['zitat'][:200])
        print('  ' + (x['text'] or '(ohne Text)').replace('\n', '\n  '))
        for o in x['orte'][:3]: print(f"  → {o['datei']} · {o['eintrag']} · {o['feld']}")
    print(f'\n{len(N)} offen. Alles steht in privat/{"rueckmeldungen-lokal" if lokal else "rueckmeldungen"}.json.')
def antwort(nr, stand, text, lokal):
    if stand not in STAND: sys.exit('Stand: ' + ', '.join(STAND))
    if not text.strip(): sys.exit('Bitte mit einer kurzen Antwort. Die Person sieht sie unter «Deine Rückmeldungen».')
    sql(f"UPDATE rueckmeldung SET stand = {q(stand)}, antwort = {q(text.strip())}, bearbeitet = strftime('%Y-%m-%dT%H:%M:%SZ','now') WHERE id = {int(nr)};", lokal); r = sql(f'SELECT id, stand FROM rueckmeldung WHERE id = {int(nr)}', lokal)
    print(f"#{nr}: {r[0]['stand']}" if r else f'#{nr} gibt es nicht (mehr).')
def sperren(rolle, nr, lokal):
    sql(f'UPDATE einladung SET gesperrt = 1 WHERE rolle = {q(rolle)} AND nummer = {int(nr)};', lokal); r = sql(f'SELECT gesperrt FROM einladung WHERE rolle = {q(rolle)} AND nummer = {int(nr)}', lokal); print('Gesperrt.' if r and r[0]['gesperrt'] else 'Diese Einladung gibt es nicht.')
def stand(lokal):
    for x in sql("SELECT e.rolle, e.nummer, e.gesperrt, count(r.id) AS alle, coalesce(sum(r.stand = 'neu'), 0) AS offen FROM einladung e LEFT JOIN rueckmeldung r ON r.einladung = e.id GROUP BY e.id ORDER BY e.rolle, e.nummer", lokal):
        print(f"{x['rolle']} {x['nummer']}: {x['alle']} Rückmeldungen, {x['offen']} offen{', gesperrt' if x['gesperrt'] else ''}")
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if a != '--lokal']; lokal = '--lokal' in sys.argv
    if A[:1] == ['einladen'] and len(A) in (2, 3): einladen(A[1], int(A[2]) if len(A) > 2 else 1, lokal)
    elif A == ['holen']: holen(lokal)
    elif A[:1] == ['antwort'] and len(A) == 4: antwort(A[1], A[2], A[3], lokal)
    elif A[:1] == ['sperren'] and len(A) == 3: sperren(A[1], A[2], lokal)
    elif A == ['stand']: stand(lokal)
    else: sys.exit(__doc__)
