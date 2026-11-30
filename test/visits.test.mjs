import test from 'node:test';
import assert from 'node:assert/strict';
import { countable, sourceOf, deviceOf, pathOf } from '../src/visits.js';

const html = new Response('<p>', { headers: { 'content-type': 'text/html' } });
const req = (u, h = {}) => new Request(u, { headers: { 'user-agent': 'Mozilla/5.0 (iPhone) Mobile', ...h } });

test('counts real page views, not bots, private pages or prefetches', () => {
  assert.equal(countable(req('https://taal.solutions/gyms'), html), true);
  assert.equal(countable(req('https://taal.solutions/gyms', { 'user-agent': 'Googlebot/2.1' }), html), false);
  assert.equal(countable(req('https://taal.solutions/admin'), html), false);
  assert.equal(countable(req('https://taal.solutions/client/abc'), html), false);
  assert.equal(countable(req('https://taal.solutions/', { 'sec-purpose': 'prefetch' }), html), false);
  assert.equal(countable(req('https://taal.solutions/x.css'), new Response('', { headers: { 'content-type': 'text/css' } })), false);
});

test('keeps only a site name or partner code as the source', () => {
  assert.equal(sourceOf(req('https://taal.solutions/', { referer: 'https://www.google.com/search?q=gym+app' })), 'google.com');
  assert.equal(sourceOf(req('https://taal.solutions/?ref=Sam')), 'partner:sam');
  assert.equal(sourceOf(req('https://taal.solutions/', { referer: 'https://taal.solutions/gyms' })), '');
  assert.equal(deviceOf(req('https://taal.solutions/')), 'phone');
  assert.equal(pathOf(req('https://taal.solutions/compare.html')), '/compare');
});
