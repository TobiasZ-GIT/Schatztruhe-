// Spielseite Blumenbeet: Ergebnislogik, Gewinnstufen und gleiche Bausteine wie die Schatztruhe. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const beet = read('blumenbeet.html');
const truhe = read('index.html');

// Quelltext einer Funktion oder Konstante bis zur passenden schließenden Klammer (Strings werden übersprungen)
function extract(src, start) {
  const i = src.indexOf(start);
  assert.ok(i >= 0, `nicht gefunden: ${start}`);
  let depth = 0, q = null, seen = false;
  const from = start.startsWith('function') ? src.indexOf('){', i) + 1 : i;
  for (let j = from; j < src.length; j++) {
    const c = src[j];
    if (q) { if (c === '\\') j++; else if (c === q) q = null; continue; }
    if (c === "'" || c === '"' || c === '`') { q = c; continue; }
    if (c === '{') { depth++; seen = true; }
    else if (c === '}') { depth--; if (seen && depth === 0) return src.slice(i, j + 1); }
  }
  throw new Error(`kein Ende: ${start}`);
}
const line = (src, start) => { const i = src.indexOf(start); assert.ok(i >= 0, start); return src.slice(i, src.indexOf('\n', i)); };

const isObj = "const isObj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);";
const lib = new Function(`${isObj}
${extract(beet, 'function tiersOf(')}
${extract(beet, 'function drawTier(')}
${line(beet, 'const NDIST=')}
${extract(beet, 'function drawN(')}
${extract(beet, 'function revealOrder(')}
return {tiersOf,drawTier,drawN,revealOrder,NDIST};`)();

// fester Zufall, damit ein Fehler wiederholbar ist
function seeded(seed) { let s = seed >>> 0; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 2 ** 32; }; }

test('revealOrder: der Gewinner blüht genau im Schritt n zum dritten Mal, keine andere Blume dreimal', () => {
  for (let seed = 1; seed <= 400; seed++) {
    const r = seeded(seed);
    for (let tier = 0; tier < 4; tier++) for (let n = 3; n <= 9; n++) {
      const o = lib.revealOrder(tier, n, r);
      assert.equal(o.length, n);
      assert.equal(o[n - 1], tier);
      const cnt = [0, 0, 0, 0];
      o.forEach((t, k) => {
        cnt[t]++;
        if (k < n - 1) assert.ok(cnt[t] < 3, `Blume ${t} schon in Schritt ${k + 1} dreimal (${o})`);
      });
      assert.equal(cnt[tier], 3);
      assert.ok(cnt.every((c, t) => t === tier || c <= 2));
    }
  }
});

test('revealOrder: bei n = 3 sind alle drei gleich', () => {
  assert.deepEqual(lib.revealOrder(2, 3, seeded(7)), [2, 2, 2]);
});

test('drawN: Verteilung ergibt 100 %, nur 3 bis 9, unabhängig von der Stufe', () => {
  assert.equal(lib.NDIST.reduce((a, [, p]) => a + p, 0), 100);
  const seen = new Map();
  const r = seeded(3);
  for (let i = 0; i < 20000; i++) { const n = lib.drawN(r); seen.set(n, (seen.get(n) || 0) + 1); }
  for (const [n, p] of lib.NDIST) assert.ok(Math.abs(seen.get(n) / 200 - p) < 1.5, `n=${n}: ${seen.get(n) / 200} % statt ${p} %`);
  assert.deepEqual([...seen.keys()].sort(), [3, 4, 5, 6, 7, 8, 9]);
  assert.doesNotMatch(extract(beet, 'function drawN('), /tier/);
});

test('tiersOf: nur genau vier Stufen gelten, Gewicht nie negativ', () => {
  assert.equal(lib.tiersOf({}), null);
  assert.equal(lib.tiersOf({ tiers: [{}, {}, {}] }), null);
  assert.equal(lib.tiersOf({ tiers: [{}, {}, {}, 'x'] }), null);
  const t = lib.tiersOf({ tiers: [{ title: 'A', weight: -3 }, { weight: '2' }, {}, { weight: 1 }] });
  assert.deepEqual(t.map((x) => x.weight), [0, 2, 0, 1]);
  assert.equal(t[0].title, 'A');
});

test('drawTier: zieht nach Gewicht, Stufen mit Gewicht 0 nie', () => {
  const ts = lib.tiersOf({ tiers: [{ weight: 0 }, { weight: 1 }, { weight: 0 }, { weight: 3 }] });
  const cnt = [0, 0, 0, 0], r = seeded(11);
  for (let i = 0; i < 8000; i++) cnt[lib.drawTier(ts, r)]++;
  assert.equal(cnt[0], 0);
  assert.equal(cnt[2], 0);
  assert.ok(Math.abs(cnt[3] / cnt[1] - 3) < .3, `${cnt}`);
  assert.equal(lib.drawTier(ts, () => .999999), 3);
  // ohne Stufen: jede Blume gleich oft
  const all = [0, 0, 0, 0];
  for (let i = 0; i < 8000; i++) all[lib.drawTier(null, r)]++;
  assert.ok(all.every((c) => Math.abs(c - 2000) < 200), `${all}`);
});

test('der gezeigte Gutscheincode ist der der gezogenen Stufe', () => {
  assert.match(extract(beet, 'function showWin('), /\$\('rwCode'\)\.textContent=p\.code/);
  assert.match(beet, /G\.wonCode=CFG\.reward\.enabled\?prize\(\)\.code:''/);
  assert.match(extract(beet, 'function showThanks('), /G\.wonCode/);
  assert.doesNotMatch(beet.replace(extract(beet, 'function prize('), ''), /CFG\.reward\.code/);
});

// AR, Kamera, Bögen, Formular und Rechtliches sind bei beiden Vorlagen derselbe Code; nur der Name des Objekts darf abweichen
const SHARED = ['merge', 'cfgFromHash', 'safeURL', 'linkLine', 'visitInfo', 'newSid', 'renderLogo', 'loadLogo', 'updateModes', 'drawQR',
  'xrFrame', 'scanPlanes', 'placing', 'drop', 'placingManual', 'dropFree', 'holdInPlace', 'loadXR8', 'sizeXR', 'stop8w', 'w8Frame',
  'startXR', 'startCam', 'onOri', 'placeCam', 'floorPoint', 'slideXZ', 'showSheet', 'toast', 'openForm', 'shareLink', 'teardown', 'quitGame', 'checkFresh'];
for (const name of SHARED) {
  test(`gleicher Baustein: ${name}`, () => {
    const same = (s) => s.replace(/die Truhe|das Beet/g, 'OBJ').replace(/\b(chest|bed)\b/g, 'obj').replace(/am Ring unter ihr ziehen|am Ring darunter ziehen/, 'RING');
    assert.equal(same(extract(beet, `function ${name}(`)), same(extract(truhe, `function ${name}(`)));
  });
}
test('gleicher Baustein: fill', () => assert.equal(line(beet, 'const fill='), line(truhe, 'const fill=')));
test('gleicher Baustein: Boden-Erkennung', () => {
  const floor = (s) => s.slice(s.indexOf('/*FLOOR*/'), s.indexOf('/*END FLOOR*/'));
  assert.equal(floor(beet), floor(truhe));
});

test('Versionsnummer wie die Schatztruhe', () => {
  const v = JSON.parse(read('version.json')).version;
  assert.match(beet, new RegExp(`<span id="verNo">Version ${v}</span>`));
});

test('alle Modelle der Seite liegen im Repo', () => {
  const urls = [...beet.matchAll(/'(assets\/beet\/[\w.]+\.glb)(?:\?v=[0-9a-f]{8})?'/g)].map((m) => m[1]);
  assert.equal(urls.length, 5);
  for (const u of urls) assert.ok(existsSync(root + u), u);
});

test('keine Reste der Truhe', () => {
  assert.doesNotMatch(beet, /Truhe|truhe\.glb|holz\.webp|turnDial|lidPivot|runes/);
  assert.match(beet, /<title>Das Blumenbeet<\/title>/);
});

test('Studio zeigt das Blumenbeet noch als „In Arbeit“', () => {
  assert.match(read('studio.html'), /<span class="tag next">In Arbeit<\/span>/);
});

test('Marken-Seite führt das Blumenbeet als verfügbare Vorlage', () => {
  const m = read('marken.html');
  assert.match(m, /<a href="blumenbeet\.html"[^>]*><b>Das Blumenbeet<\/b><\/a><span class="tag yes">Verfügbar<\/span>/);
  assert.match(m, /<li class="next"><b>Weitere Vorlagen<\/b><span class="tag next">In Arbeit<\/span>/);
});

test('Vertrieb nennt das Blumenbeet als zweite Vorlage', () => {
  for (const f of ['vertrieb/onepager.html', 'vertrieb/angebot.html']) assert.match(read(f), /Schatztruhe oder Blumenbeet/, f);
  assert.match(read('vertrieb/index.html'), /Das Blumenbeet ist die zweite Vorlage/);
  assert.match(read('vertrieb/leitfaden.html'), /Passt eine Truhe zu uns\?“<\/td><td>[^<]*Blumenbeet[\s\S]*?blumenbeet\.html/);
});
