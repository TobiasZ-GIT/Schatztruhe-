import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { ROOT, PAGES, stamp, hash } from '../tools/stempel.mjs';

const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const html = read('schatztruhe.html');

test('Jeder Datei-Link trägt die Kennung seines Inhalts (tools/stempel.mjs)', () => {
  for (const p of PAGES) {
    const t = read(p);
    assert.equal(stamp(t), t, `${p}: veraltete oder fehlende ?v= – node tools/stempel.mjs ausführen`);
    const bare = t.match(/(?:assets|external)\/[\w/.-]+\.(?:webp|jpe?g|png|svg|gif|glb|woff2|js|css)(?!\?v=)/g);
    assert.equal(bare, null, `${p}: Link ohne Kennung`);
  }
  assert.ok(html.includes(`'assets/truhe/truhe.glb?v=${hash('assets/truhe/truhe.glb')}'`), 'Modell mit Kennung geladen');
});

test('stamp ersetzt alte Kennungen und lässt fremde Links stehen', () => {
  const h = hash('assets/truhe/holz.webp');
  assert.equal(stamp('src="assets/truhe/holz.webp?v=00000000"'), `src="assets/truhe/holz.webp?v=${h}"`);
  assert.equal(stamp('url(../assets/truhe/holz.webp)'), `url(../assets/truhe/holz.webp?v=${h})`);
  assert.equal(stamp('href="https://example.com/a.png"'), 'href="https://example.com/a.png"');
});

test('version.json passt zur Versionsnummer im Spiel', () => {
  const v = JSON.parse(read('version.json')).version;
  assert.match(html, new RegExp(`<span id="verNo">Version ${v}</span>`));
});

// runs checkFresh from the page against a fake server and address bar
async function fresh(pageVer, serverVer, url) {
  const src = html.match(/let leaving=false;\nfunction checkFresh\(\)\{[\s\S]*?\.catch\(\(\)=>\{\}\)\}/)[0];
  let went = null;
  const location = { href: url, replace: (u) => { went = u; } };
  const fetch = async (u, o) => {
    assert.equal(u, 'version.json'); assert.equal(o.cache, 'no-store');
    return serverVer == null ? { ok: false } : { ok: true, json: async () => ({ version: serverVer }) };
  };
  const $ = () => ({ textContent: `Version ${pageVer}` });
  const run = new Function('$', 'fetch', 'location', 'URL', `${src}; return checkFresh().then(()=>({leaving,went:null}))`);
  const r = await run($, fetch, location, URL);
  return { leaving: r.leaving, went };
}

test('Alte Seite aus dem Cache lädt die neue, bevor etwas sichtbar wird', async () => {
  const B = 'https://x.github.io/S/schatztruhe.html?c=roestwerk';
  assert.deepEqual(await fresh(19, 20, B), { leaving: true, went: B + '&v=20' });
  assert.deepEqual(await fresh(20, 20, B), { leaving: false, went: null }, 'aktuell: nichts tun');
  assert.deepEqual(await fresh(20, 19, B), { leaving: false, went: null }, 'Server älter (CDN): nicht zurückspringen');
  assert.deepEqual(await fresh(19, 20, B + '&v=20'), { leaving: false, went: null }, 'nie zweimal hintereinander');
  assert.deepEqual(await fresh(19, null, B), { leaving: false, went: null }, 'ohne version.json: normal weiter');
});
