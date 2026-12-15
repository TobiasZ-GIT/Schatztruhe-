// Startseite (index.html): Unternehmensseite, alte Spiel-Links leiten weiter. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const html = read('index.html');

// the redirect script from the page head, run against a fake location
function ziel(search, hash) {
  const src = html.match(/<script>\n\/\/ old campaign links[\s\S]*?<\/script>/)[0].replace(/<\/?script>/g, '');
  let went = null;
  new Function('location', src)({ search, hash, replace: (u) => { went = u; } });
  return went;
}

test('alte Spiel-Links leiten zum Spiel weiter, die Startseite bleibt', () => {
  assert.equal(ziel('?c=roestwerk', ''), 'schatztruhe.html?c=roestwerk');
  assert.equal(ziel('?c=roestwerk&utm_source=packung', ''), 'schatztruhe.html?c=roestwerk&utm_source=packung');
  assert.equal(ziel('?preview=1', ''), 'schatztruhe.html?preview=1');
  assert.equal(ziel('', '#cfg=abc'), 'schatztruhe.html#cfg=abc');
  assert.equal(ziel('', ''), null);
  assert.equal(ziel('', '#demos'), null);
});

test('Startseite: Abschnitte über Bottom-Bar oder Seitenleiste erreichbar', () => {
  const ids = [...html.matchAll(/<section[^>]*id="([^"]+)"[^>]*data-titel=/g)].map((m) => m[1]);
  assert.deepEqual(ids, ['leistungen', 'demos', 'ueber', 'kontakt']);
  const seite = html.match(/<nav class="seite"[\s\S]*?<\/nav>/)[0];
  const dock = html.match(/<nav class="dock"[\s\S]*?<\/nav>/)[0];
  for (const id of ids) assert.ok(seite.includes(`href="#${id}"`), `Seitenleiste ohne #${id}`);
  for (const id of ids) assert.ok(dock.includes(`href="#${id}"`), `Bottom-Bar ohne #${id}`);
  assert.match(html.match(/<header class="bar">[\s\S]*?<\/header>/)[0], /href="schatztruhe\.html"/);
});

test('Startseite: jede Demo zeigt auf eine Spielseite mit vorhandener Kampagne und Bild', () => {
  const demos = [...html.matchAll(/<a href="((?:schatztruhe|blumenbeet)\.html)(?:\?c=([\w-]+))?" target="_blank" rel="noopener"><span class="bild"><img src="([^"?]+)/g)];
  assert.ok(demos.length >= 5);
  for (const [, seite, c, bild] of demos) {
    assert.ok(existsSync(root + seite), seite);
    if (c) assert.ok(existsSync(root + `campaigns/${c}.json`), c);
    assert.ok(existsSync(root + bild), bild);
  }
});

test('Startseite: der Name steht groß, der Claim darunter', () => {
  assert.match(html, /<h1 class="name" data-text="Ad·mer·sive" aria-label="Admersive">Ad·mer·sive<\/h1>/);
  assert.match(html, /<p class="claim">Werbung, die im Raum steht\.<\/p>/);
});

test('Startseite verlinkt Marken-Seite, Impressum und Datenschutz', () => {
  for (const h of ['marken.html', 'impressum.html', 'datenschutz.html']) assert.match(html, new RegExp(`href="${h}"`));
  assert.match(read('marken.html'), /<a class="mark" href="index\.html"/);
});
