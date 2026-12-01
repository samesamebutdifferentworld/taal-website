import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkUptime } from '../src/uptime.js';

function kv() { const m = new Map(); return { get: async (k) => m.get(k) ?? null, put: async (k, v) => void m.set(k, v), m }; }
const sent = [];
globalThis.fetch = async (url, init) => {
  if (String(url).includes('api.resend.com')) { sent.push(JSON.parse(init.body).subject); return new Response('{"id":"x"}'); }
  return globalThis.__health();
};

test('emails once after two failures, and once when it is back', async () => {
  const env = { BOOKING_URL: 'https://app.example', ENQUIRIES: kv(), CONTACT_EMAIL: 'hello@taal.solutions', RESEND_API_KEY: 'k', EMAIL_FROM: 'a <a@b.c>' };
  globalThis.__health = async () => new Response('{"ok":false,"db":false}', { status: 503 });
  await checkUptime(env); assert.equal(sent.length, 0);
  await checkUptime(env); assert.deepEqual(sent, ['The booking app is down']);
  await checkUptime(env); assert.equal(sent.length, 1);
  globalThis.__health = async () => new Response('{"ok":true}');
  await checkUptime(env); assert.deepEqual(sent, ['The booking app is down', 'The booking app is back']);
  await checkUptime(env); assert.equal(sent.length, 2);
});
