/**
 * Uptime monitor for the booking app (app.taal.solutions), from outside it: every 5 minutes this
 * Worker asks the app's health check. Two failures in a row email hello@taal.solutions; so does
 * the all-clear. State lives in one KV key, written only when something changes.
 */
import { notify } from './mail.js';

const KEY = 'uptime:booking';

export async function checkUptime(env, now = Date.now()) {
  if (!env.BOOKING_URL || !env.ENQUIRIES) return;
  let ok = false;
  let why = '';
  const started = Date.now();
  try {
    const res = await fetch(`${env.BOOKING_URL.replace(/\/$/, '')}/api/health`, { signal: AbortSignal.timeout(10_000), headers: { 'user-agent': 'taal-uptime' }, cf: { cacheTtl: 0 } });
    const body = await res.json().catch(() => ({}));
    ok = res.ok && body.ok === true;
    why = ok ? '' : `answered ${res.status}${body.db === false ? ', database not answering' : ''}${body.cron === false ? ', scheduled jobs not running' : ''}`;
  } catch (e) {
    why = String(e?.message || e).includes('timed out') || String(e).includes('Timeout') ? 'no answer in 10 seconds' : `couldn't connect (${String(e?.message || e).slice(0, 80)})`;
  }
  const ms = Date.now() - started;
  const was = JSON.parse((await env.ENQUIRIES.get(KEY)) || '{"down":false,"fails":0}');
  if (ok) {
    if (was.down) {
      await notify(env, 'The booking app is back', [['Back at', new Date(now).toISOString()], ['Down since', was.since], ['Answered in', `${ms} ms`]]);
    }
    if (was.down || was.fails) await env.ENQUIRIES.put(KEY, JSON.stringify({ down: false, fails: 0 }));
    return;
  }
  const fails = (was.fails || 0) + 1;
  const since = was.since || new Date(now).toISOString();
  if (!was.down && fails >= 2) {
    await notify(env, 'The booking app is down', [['Since', since], ['What happened', why], ['Check', `${env.BOOKING_URL}/api/health`], ['Next', 'OPS.md in the booking repo: When something goes wrong']]);
    await env.ENQUIRIES.put(KEY, JSON.stringify({ down: true, fails, since }));
  } else {
    await env.ENQUIRIES.put(KEY, JSON.stringify({ ...was, fails, since }));
  }
}
