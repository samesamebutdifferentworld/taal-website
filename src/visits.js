/**
 * Visit counts for taal.solutions, without cookies, scripts or anything stored on people's devices.
 * The worker counts each page it serves: the day, the page, where the visitor came from (the other
 * site's name only), their country (from Cloudflare) and phone or computer. No IP address, no
 * identifier, nothing that links one visit to another person or another day. Kept in D1 (VISITS) as
 * daily totals; rows older than 13 months are removed.
 *
 * GET /api/admin/visits?days=30   totals for the admin Visits tab (Bearer ADMIN_KEY)
 */

const BOTS = /bot|crawl|spider|slurp|preview|fetch|monitor|lighthouse|headless|curl|wget|python|axios|node-fetch|go-http|java\/|facebookexternalhit|embedly|vercel|uptime/i;

/** Which visits count: real page loads of public pages, not bots, prefetches or private pages. */
export function countable(request, res) {
  if (request.method !== 'GET') return false;
  if (!(res.headers.get('content-type') || '').includes('text/html') || res.status !== 200) return false;
  const url = new URL(request.url);
  if (/^\/(admin|client|agreement|setup|unsubscribe|api)(\/|$|\.)/.test(url.pathname)) return false;
  const ua = request.headers.get('user-agent') || '';
  if (!ua || BOTS.test(ua)) return false;
  const purpose = (request.headers.get('sec-purpose') || request.headers.get('purpose') || '').toLowerCase();
  if (purpose.includes('prefetch') || purpose.includes('prerender')) return false;
  return true;
}

/** Where they came from: another site's name, a partner link, or direct. Never the full address. */
export function sourceOf(request) {
  const url = new URL(request.url);
  const ref = url.searchParams.get('ref');
  if (ref && /^[a-z0-9][a-z0-9-]{1,29}$/i.test(ref)) return `partner:${ref.toLowerCase()}`;
  const r = request.headers.get('referer') || '';
  if (!r) return '';
  try {
    const host = new URL(r).hostname.replace(/^www\./, '');
    if (host === url.hostname.replace(/^www\./, '')) return '';
    return host.slice(0, 80);
  } catch {
    return '';
  }
}

export function deviceOf(request) {
  const ua = request.headers.get('user-agent') || '';
  if (/ipad|tablet/i.test(ua)) return 'tablet';
  return /mobi|iphone|android/i.test(ua) ? 'phone' : 'computer';
}

export function pathOf(request) {
  const p = new URL(request.url).pathname.replace(/\/index$/, '/').replace(/\.html$/, '');
  return (p || '/').slice(0, 120);
}

export async function count(env, request, res) {
  if (!env.VISITS || !countable(request, res)) return;
  const day = new Date().toISOString().slice(0, 10);
  const country = (request.cf && request.cf.country) || '';
  try {
    await env.VISITS.prepare(
      `INSERT INTO visits (day, path, source, country, device, views) VALUES (?, ?, ?, ?, ?, 1)
       ON CONFLICT (day, path, source, country, device) DO UPDATE SET views = views + 1`,
    ).bind(day, pathOf(request), sourceOf(request), String(country).slice(0, 2), deviceOf(request)).run();
  } catch (err) {
    console.error('visits', err);
  }
}

/** Once a day: forget anything older than 13 months. */
export async function pruneVisits(env) {
  if (!env.VISITS) return;
  const cut = new Date(Date.now() - 395 * 86400000).toISOString().slice(0, 10);
  await env.VISITS.prepare('DELETE FROM visits WHERE day < ?').bind(cut).run().catch(() => {});
}

export async function visitReport(env, days = 30) {
  if (!env.VISITS) return { days, total: 0, byDay: [], pages: [], sources: [], countries: [], devices: [] };
  const n = Math.max(1, Math.min(395, Math.floor(days) || 30));
  const from = new Date(Date.now() - (n - 1) * 86400000).toISOString().slice(0, 10);
  const q = (sql) => env.VISITS.prepare(sql).bind(from).all().then((r) => r.results || []);
  const [byDay, pages, sources, countries, devices] = await Promise.all([
    q('SELECT day, SUM(views) AS views FROM visits WHERE day >= ? GROUP BY day ORDER BY day'),
    q('SELECT path, SUM(views) AS views FROM visits WHERE day >= ? GROUP BY path ORDER BY views DESC LIMIT 20'),
    q("SELECT source, SUM(views) AS views FROM visits WHERE day >= ? AND source != '' GROUP BY source ORDER BY views DESC LIMIT 20"),
    q("SELECT country, SUM(views) AS views FROM visits WHERE day >= ? AND country != '' GROUP BY country ORDER BY views DESC LIMIT 12"),
    q('SELECT device, SUM(views) AS views FROM visits WHERE day >= ? GROUP BY device ORDER BY views DESC'),
  ]);
  const total = byDay.reduce((s, r) => s + Number(r.views || 0), 0);
  return { days: n, from, total, byDay, pages, sources, countries, devices };
}

function sameText(a, b) {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

/** GET /api/admin/visits */
export async function visitsApi(request, env, url) {
  const auth = request.headers.get('authorization') || '';
  const ok = env.ADMIN_KEY && env.ADMIN_KEY.length >= 16 && sameText(auth, `Bearer ${env.ADMIN_KEY}`);
  if (!ok) return new Response(JSON.stringify({ error: 'Not signed in' }), { status: 401, headers: { 'content-type': 'application/json' } });
  const report = await visitReport(env, Number(url.searchParams.get('days')) || 30);
  return new Response(JSON.stringify(report), { headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
}
