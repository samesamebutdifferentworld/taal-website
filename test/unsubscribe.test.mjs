import test from 'node:test';
import assert from 'node:assert/strict';
import { unsubscribe, unsubscribeLink, sendEmail, frame } from '../src/mail.js';

function kv() { const m = new Map(); return { get: async (k) => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); }, m }; }
const env = () => ({ ADMIN_KEY: 'a-long-admin-key-for-tests', PUBLIC_URL: 'https://taal.solutions', ENQUIRIES: kv(), RESEND_API_KEY: 'k', EMAIL_FROM: 'taal <hi@taal.solutions>', CONTACT_EMAIL: 'hello@taal.solutions', BUSINESS_ADDRESS: '1 Test Street, London' });

test('follow-ups carry an unsubscribe link and headers, and stop once unsubscribed', async () => {
  const e = env();
  const sent = [];
  const orig = globalThis.fetch;
  globalThis.fetch = async (_u, init) => { sent.push(JSON.parse(init.body)); return new Response('{}'); };
  try {
    assert.equal(await sendEmail(e, { to: 'Sam@Studio.com', subject: 'Hi', html: frame(e, '<p>hi</p>'), text: 'hi', marketing: true }), true);
    assert.match(sent[0].html, /Unsubscribe from follow-ups/);
    assert.match(sent[0].html, /1 Test Street, London/);
    assert.equal(sent[0].headers['List-Unsubscribe-Post'], 'List-Unsubscribe=One-Click');
    const link = new URL(await unsubscribeLink(e, 'sam@studio.com'));
    const page = await unsubscribe(new Request(link), e, link);
    assert.match(await page.text(), /Unsubscribe<\/button>/);
    await unsubscribe(new Request(link, { method: 'POST' }), e, link);
    assert.equal(await sendEmail(e, { to: 'sam@studio.com', subject: 'Hi', html: '', text: '', marketing: true }), false);
    // Agreement and invoice emails still go.
    assert.equal(await sendEmail(e, { to: 'sam@studio.com', subject: 'Agreement', html: '', text: '' }), true);
    const bad = new URL(link); bad.searchParams.set('s', '0'.repeat(32));
    assert.match(await (await unsubscribe(new Request(bad, { method: 'POST' }), e, bad)).text(), /expired/);
  } finally { globalThis.fetch = orig; }
});
