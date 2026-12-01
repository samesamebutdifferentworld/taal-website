import test from 'node:test';
import assert from 'node:assert/strict';
import { quote, cleanOrder, payLine } from '../src/prices.js';

test('studio prices are unchanged', () => {
  const q = quote({ apps: true, site: true, plan: '12' });
  assert.equal(q.start, 800); assert.equal(q.monthly, 300); assert.equal(q.total, 4400); assert.equal(q.care, 40);
});

test('a trainer or therapist pays the one-person prices, with no website item', () => {
  assert.equal(quote({ tier: 'solo' }).total, 950);
  const q = quote({ tier: 'solo', apps: true, site: true, plan: '24' });
  assert.deepEqual(q.keys, ['base', 'apps']);
  assert.equal(q.start, 200); assert.equal(q.monthly, 70); assert.equal(q.total, 1880); assert.equal(q.care, 20);
});

test('quoted brand extras are paid once: split with setup, or in full with the start payment', () => {
  const extras = [{ label: 'Brand identity', amount: 450 }, { label: 'Website', amount: 600 }];
  const once = quote({ tier: 'solo', extras });
  assert.equal(once.total, 2000); assert.equal(once.first, 1000); assert.equal(once.last, 1000);
  const monthly = quote({ tier: 'solo', plan: '12', extras, founding: true });
  assert.equal(monthly.start, 140 + 1050); // founding offer off setup only
  assert.match(payLine(monthly), /^£1,190 when you sign, then £53 a month for 12 months/);
});

test('orders from the admin page are cleaned', () => {
  const o = cleanOrder({ tier: 'solo', site: true, plan: '6', extras: [{ label: 'Website', amount: '600' }, { label: '', amount: 5 }, { label: 'Photos', amount: -1 }] });
  assert.deepEqual(o, { tier: 'solo', apps: false, site: false, plan: 'once', founding: false, care: false, extras: [{ label: 'Website', amount: 600 }] });
  assert.equal(cleanOrder({}).tier, 'studio');
});
