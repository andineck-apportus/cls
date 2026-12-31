"""Holt Bibeltext und Verszählung aus Level Bible, über die Textschnittstelle für andere Programme (Anleitung: https://levelbible.pages.dev/api/v1/).
Was geholt ist, liegt eine Stunde in .cache/ (nicht im Git), damit Bauen und Prüfen denselben Stand sehen. Ohne Netz gilt der letzte Stand.
Neu holen: python3 werkzeug/levelbible.py"""
import concurrent.futures, functools, json, pathlib, sys, time, urllib.request
ADRESSE = 'https://levelbible.pages.dev/api/v1/'; LAGER = pathlib.Path(__file__).resolve().parent.parent / '.cache/levelbible'
def _netz(pfad):
    with urllib.request.urlopen(urllib.request.Request(ADRESSE + pfad, headers={'User-Agent': 'bibeltext/1'}), timeout=30) as r: b = r.read()
    json.loads(b); p = LAGER / pfad; p.parent.mkdir(parents=True, exist_ok=True); neu = p.with_suffix('.neu'); neu.write_bytes(b); neu.replace(p)
@functools.lru_cache(None)
def hole(pfad, frisch=False):
    p = LAGER / pfad
    if frisch or not p.exists() or time.time() - p.stat().st_mtime > 3600:
        try: _netz(pfad)
        except (OSError, ValueError) as e:
            if not p.exists(): sys.exit(f'Level Bible ist nicht erreichbar ({pfad}: {e}). Zum Bauen und Prüfen braucht es einmal das Netz.')
            print(f'Level Bible ist nicht erreichbar, es gilt der Stand vom {time.strftime("%d.%m.%Y %H:%M", time.localtime(p.stat().st_mtime))}: {pfad}', file=sys.stderr)
    return json.loads(p.read_text(encoding='utf-8'))
@functools.lru_cache(None)
def buecher(frisch=False):
    """Alle fertig übersetzten Bücher auf Hochdeutsch: {Buch: {Kapitel: {verses, versions, notes …}}}"""
    B = next(s for s in hole('index.json', frisch)['languages'] if s['id'] == 'de')['books']
    with concurrent.futures.ThreadPoolExecutor(8) as q: return dict(zip(B, q.map(lambda b: {k['chapter']: k for k in hole(f'de/{b}.json', frisch)['chapters']}, B)))
if __name__ == '__main__':
    hole('numbering.json', True); B = buecher(True)
    print(f'{sum(len(k["verses"]) for b in B.values() for k in b.values())} Verse aus {len(B)} Büchern, jüngste Fassung vom {max(f["date"] for b in B.values() for k in b.values() for f in k["versions"])}')
