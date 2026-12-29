// Nimmt Rückmeldungen von eingeladenen Mitlesenden an (docs/MITLESEN.md). Nur /api/* kommt hier vorbei, alle Seiten liefert Cloudflare direkt aus dist/.
const ARTEN = new Set(['', 'falsch', 'stoert', 'fehlt', 'gut']);
const MAX = { koerper: 24_000, text: 4000, zitat: 1500, titel: 200, seite: 200, proTag: 150 };
const antwort = (daten, status = 200) => Response.json(daten, { status, headers: { 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' } });
const fehler = (status, meldung) => antwort({ fehler: meldung }, status);

/** Gleich wie in werkzeug/mitlesen.py: Grossbuchstaben und Ziffern, ohne Trennstriche */
const glatt = code => String(code || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
async function fingerabdruck(code) {
  const b = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode('clslife:' + code)));
  return [...b].map(x => x.toString(16).padStart(2, '0')).join('');
}
async function wer(request, env) {
  const code = glatt((request.headers.get('authorization') || '').replace(/^Bearer\s+/i, ''));
  if (code.length !== 8) return null;
  return env.DB.prepare('SELECT id, rolle, nummer FROM einladung WHERE code_hash = ? AND gesperrt = 0').bind(await fingerabdruck(code)).first();
}
/** Liest den Körper nur bis zur Obergrenze, egal was in Content-Length steht */
async function lies(request) {
  const teile = []; let n = 0;
  for await (const t of request.body || []) { n += t.byteLength; if (n > MAX.koerper) return { zuGross: true }; teile.push(t); }
  try { const d = JSON.parse(await new Blob(teile).text()); return d && typeof d === 'object' ? { d } : {}; } catch { return {}; }
}
const feld = (x, max) => (typeof x === 'string' ? x : '').replace(/[\u0000-\u0008\u000b-\u001f\u007f]/g, '').trim().slice(0, max);

async function api(request, env) {
  const url = new URL(request.url), pfad = url.pathname.replace(/\/$/, ''), m = pfad.match(/^\/api\/rueckmeldungen(?:\/(\d{1,12}))?$/);
  if (pfad !== '/api/ich' && !m) return fehler(404, 'Das gibt es hier nicht.');
  const herkunft = request.headers.get('origin');
  if (herkunft && herkunft !== url.origin) return fehler(403, 'Nur von dieser Website aus.');
  const { success } = await env.BREMSE.limit({ key: request.headers.get('cf-connecting-ip') || 'lokal' });
  if (!success) return fehler(429, 'Das ging etwas schnell. Versuch es in einer Minute nochmals.');
  const ich = await wer(request, env);
  if (!ich) return fehler(401, 'Diesen Code kennen wir nicht.');

  if (pfad === '/api/ich' && request.method === 'GET') return antwort({ rolle: ich.rolle, nummer: ich.nummer });
  if (m && !m[1] && request.method === 'GET') {
    const { results } = await env.DB.prepare('SELECT id, seite, titel, zitat, art, text, erstellt, stand, antwort FROM rueckmeldung WHERE einladung = ? ORDER BY id DESC LIMIT 300').bind(ich.id).all();
    return antwort({ rueckmeldungen: results });
  }
  if (m && !m[1] && request.method === 'POST') {
    const { d, zuGross } = await lies(request);
    if (zuGross) return fehler(413, 'Das ist zu lang. Teil es bitte auf.');
    if (!d) return fehler(400, 'Das konnten wir nicht lesen.');
    const r = { text: feld(d.text, MAX.text), zitat: feld(d.zitat, MAX.zitat), titel: feld(d.titel, MAX.titel), seite: feld(d.seite, MAX.seite), art: feld(d.art, 10), kennung: feld(d.kennung, 40) };
    if (!ARTEN.has(r.art) || !/^\/[a-z0-9/-]*$/.test(r.seite) || !/^[a-z0-9-]{8,40}$/i.test(r.kennung)) return fehler(400, 'Das konnten wir nicht lesen.');
    if (!r.text && r.art !== 'gut') return fehler(400, 'Schreib bitte ein paar Worte dazu.');
    const { n } = await env.DB.prepare("SELECT count(*) AS n FROM rueckmeldung WHERE einladung = ? AND erstellt > strftime('%Y-%m-%dT%H:%M:%SZ','now','-1 day')").bind(ich.id).first();
    if (n >= MAX.proTag) return fehler(429, 'Für heute ist das sehr viel. Morgen geht es weiter, danke!');
    await env.DB.prepare('INSERT INTO rueckmeldung (einladung, kennung, seite, titel, zitat, art, text) VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT (einladung, kennung) DO NOTHING')
      .bind(ich.id, r.kennung, r.seite, r.titel, r.zitat, r.art, r.text).run();
    return antwort({ ok: true }, 201);
  }
  if (m && m[1] && request.method === 'DELETE') {
    const { meta } = await env.DB.prepare('DELETE FROM rueckmeldung WHERE id = ? AND einladung = ?').bind(Number(m[1]), ich.id).run();
    return meta.changes ? antwort({ ok: true }) : fehler(404, 'Diese Rückmeldung gibt es nicht mehr.');
  }
  return fehler(405, 'Das geht hier nicht.');
}

export default {
  async fetch(request, env) {
    if (!new URL(request.url).pathname.startsWith('/api/')) return env.ASSETS.fetch(request);
    try { return await api(request, env); }
    catch (e) { console.error(JSON.stringify({ wo: 'api', meldung: String(e && e.message || e) })); return fehler(500, 'Bei uns ist etwas schiefgegangen. Dein Text bleibt auf deinem Gerät, versuch es später nochmals.'); }
  }
};
