// Alle Vorlagen aus vorlagen.json: überall eingetragen, gemeinsame Bausteine gleich. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const VORLAGEN = JSON.parse(read('vorlagen.json'));
const truhe = read('schatztruhe.html');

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
const ohneArtikel = (n) => n.replace(/^(Die|Das|Der) /, '');

test('vorlagen.json: Pflichtfelder, eindeutige Kennungen', () => {
  assert.ok(VORLAGEN.length >= 2);
  assert.equal(new Set(VORLAGEN.map((v) => v.id)).size, VORLAGEN.length);
  for (const v of VORLAGEN) {
    for (const k of ['id', 'name', 'seite', 'status', 'kurz', 'bild', 'statistik']) assert.equal(typeof v[k], 'string', `${v.id}.${k}`);
    assert.match(v.id, /^[a-z0-9-]+$/);
    assert.ok(['verfuegbar', 'in-arbeit'].includes(v.status), v.status);
    assert.equal(v.ziel.length, 2);
    assert.ok(v.beispiele.length >= 1);
  }
});

// gemeinsame Bausteine: AR, Kamera, Bögen, Formular und Rechtliches sind in jeder Spielseite derselbe Code; nur der Name des Objekts darf abweichen
const SHARED = ['merge', 'cfgFromHash', 'safeURL', 'linkLine', 'visitInfo', 'newSid', 'renderLogo', 'loadLogo', 'updateModes', 'drawQR',
  'xrFrame', 'scanPlanes', 'placing', 'drop', 'placingManual', 'dropFree', 'holdInPlace', 'loadXR8', 'sizeXR', 'stop8w', 'w8Frame',
  'startXR', 'startCam', 'onOri', 'placeCam', 'floorPoint', 'slideXZ', 'showSheet', 'toast', 'openForm', 'shareLink', 'teardown', 'quitGame', 'checkFresh'];
const same = (s) => s.replace(/die Truhe|das Beet/g, 'OBJ').replace(/\b(chest|bed)\b/g, 'obj').replace(/am Ring unter ihr ziehen|am Ring darunter ziehen/, 'RING');
const floor = (s) => s.slice(s.indexOf('/*FLOOR*/'), s.indexOf('/*END FLOOR*/'));
const weiter = (s) => s.slice(s.indexOf('  // a campaign of another template'), s.indexOf('  if(q.has(\'v\'))'));

for (const v of VORLAGEN.filter((x) => x.status === 'verfuegbar')) {
  test(`${v.name}: Seite, Bild und Beispielmarken`, () => {
    assert.ok(existsSync(root + v.seite), v.seite);
    assert.ok(existsSync(root + v.bild.replace(/\?v=.*/, '')), v.bild);
    for (const [id, name] of v.beispiele) {
      const c = JSON.parse(read(`campaigns/${id}.json`));
      if (id !== 'neutral') assert.equal(c.vorlage, v.id, `${id}.json gehört zu ${v.id}`);
      assert.ok(name.length > 0);
    }
  });

  test(`${v.name}: Kennung, Versionsnummer, Weiterleitung`, () => {
    const html = read(v.seite);
    assert.match(html, new RegExp(`const DEF=\\{id:'neutral',vorlage:'${v.id}',`));
    const ver = JSON.parse(read('version.json')).version;
    assert.match(html, new RegExp(`<span id="verNo">Version ${ver}</span>`));
    assert.equal(weiter(html), weiter(truhe));
    assert.match(weiter(html), /location\.replace\(v\.seite/);
    assert.match(html, new RegExp(`'${v.statistik}'`), 'Demo-Zähler wie in vorlagen.json');
    assert.match(html, new RegExp(`track\\('${v.ziel[0]}'`), 'Spielziel wird gemessen');
  });

  test(`${v.name}: gleiche Bausteine wie die Schatztruhe`, () => {
    const html = read(v.seite);
    for (const name of SHARED) assert.equal(same(extract(html, `function ${name}(`)), same(extract(truhe, `function ${name}(`)), name);
    assert.equal(line(html, 'const fill='), line(truhe, 'const fill='));
    assert.equal(floor(html), floor(truhe));
  });

  test(`${v.name}: auf Marken-Seite und im Vertrieb`, () => {
    const m = read('marken.html');
    assert.match(m, new RegExp(`<a href="${v.seite}"[^>]*><b>${v.name}</b></a><span class="tag yes">Verfügbar</span>`));
    for (const f of ['vertrieb/onepager.html', 'vertrieb/angebot.html', 'vertrieb/leitfaden.html']) assert.ok(read(f).includes(ohneArtikel(v.name)), `${f}: ${v.name}`);
  });
}

test('jede Kampagne gehört zu einer bekannten Vorlage', () => {
  const ids = new Set(VORLAGEN.map((v) => v.id));
  for (const f of readdirSync(root + 'campaigns').filter((x) => x.endsWith('.json'))) {
    const c = JSON.parse(read('campaigns/' + f));
    assert.equal(c.id + '.json', f);
    if (c.vorlage !== undefined) assert.ok(ids.has(c.vorlage), `${f}: ${c.vorlage}`);
  }
});

test('Baukasten baut Auswahl, Vorschau und Funnel aus vorlagen.json', () => {
  const s = read('studio.html');
  assert.match(s, /fetch\('vorlagen\.json'/);
  assert.match(s, /pv\.src=`\$\{w\.seite\}\?preview=1`/);
  assert.match(s, /new URL\(V\.seite,location\.href\)/);
  assert.doesNotMatch(s, /'truhe-stats:'|value="roestwerk"|src="index\.html/);
  // eigene Felder einer Vorlage hängen an data-vorlage
  for (const m of s.matchAll(/<details[^>]*data-vorlage="([\w-]+)"/g)) assert.ok(VORLAGEN.some((v) => v.id === m[1]), m[1]);
});

test('Marken-Seite: jede Sektion ist über Bottom-Bar und Seitenleiste erreichbar', () => {
  const html = readFileSync(new URL('../marken.html', import.meta.url), 'utf8');
  const ids = [...html.matchAll(/<section[^>]*id="([^"]+)"[^>]*data-titel=/g)].map(m => m[1]);
  assert.ok(ids.length >= 6);
  const dock = html.match(/<nav class="dock"[\s\S]*?<\/nav>/)[0];
  const seite = html.match(/<nav class="seite"[\s\S]*?<\/nav>/)[0];
  for (const id of ids) {
    assert.ok(dock.includes(`href="#${id}"`), `Bottom-Bar ohne #${id}`);
    assert.ok(seite.includes(`href="#${id}"`), `Seitenleiste ohne #${id}`);
  }
  assert.match(dock, /id="mehrB" aria-expanded="false"/);
  assert.match(seite, /id="zug" aria-expanded="false"/);
});
