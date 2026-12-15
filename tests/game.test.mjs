// Spiellogik aus index.html: reine Funktionen herausgelöst und geprüft, dazu statische Checks. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const html = read('index.html');
const studio = read('studio.html');

// Quelltext einer Funktion oder Konstante bis zur passenden schließenden Klammer (Strings werden übersprungen)
function extract(src, start) {
  const i = src.indexOf(start);
  assert.ok(i >= 0, `nicht gefunden: ${start}`);
  let depth = 0, q = null, seen = false;
  // bei Funktionen erst ab dem Rumpf zählen, Vorgabewerte wie props={} sind keine Klammer des Rumpfs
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
const fn = (name, ...deps) => new Function(`${deps.join('\n')}\n${extract(html, `function ${name}(`)}\nreturn ${name};`)();

const isObj = "const isObj=o=>!!o&&typeof o==='object'&&!Array.isArray(o);const MAXLOGO=600000;";
const merge = extract(html, 'function merge(');
const DEF = new Function(`return ${extract(html, 'const DEF=').replace(/^const DEF=/, '')}`)();
const mergeFn = new Function(`${isObj}${merge}return merge;`)();
const cfgFromHash = fn('cfgFromHash', isObj, merge);

test('#cfg= wirkt nur in der Demo und schaltet sie nie ab', () => {
  const live = mergeFn(DEF, { id: 'marke', demo: false, draw: { endpoint: 'https://crm.example/lead' }, reward: { code: 'ECHT' } });
  const evil = { demo: true, draw: { endpoint: 'https://boese.example/' }, reward: { code: 'FALSCH' }, legal: { terms: 'https://boese.example/agb' } };
  assert.deepEqual(cfgFromHash(live, evil), live);
  const demo = cfgFromHash(mergeFn(DEF, {}), { brand: { name: 'Röstwerk' }, demo: false, draw: { endpoint: 'https://boese.example/' } });
  assert.equal(demo.brand.name, 'Röstwerk');
  assert.equal(demo.demo, true);
  assert.equal(demo.draw.endpoint, 'https://boese.example/');
  assert.deepEqual(cfgFromHash(mergeFn(DEF, {}), {}), { ...mergeFn(DEF, {}), demo: true });
});

test('boot nutzt cfgFromHash statt eines direkten Merges', () => {
  assert.match(html, /CFG=cfgFromHash\(merge\(DEF,file\),hash\)/);
  assert.doesNotMatch(html, /CFG=merge\(merge\(DEF,file\),hash\)/);
});

const visitInfo = fn('visitInfo');
const newSid = fn('newSid');

test('Link-Parameter und Sitzungs-ID', () => {
  assert.deepEqual(visitInfo('?c=lunea&utm_source=packung&utm_medium=print&utm_campaign=sommer&utm_content=qr-a', 'abc'),
    { utm_source: 'packung', utm_medium: 'print', utm_campaign: 'sommer', utm_content: 'qr-a', session: 'abc' });
  assert.deepEqual(visitInfo('?src=plakat', 'x'), { utm_source: 'plakat', utm_medium: '', utm_campaign: '', utm_content: '', session: 'x' });
  assert.equal(visitInfo('?utm_source=a&src=b', 'x').utm_source, 'a');
  assert.equal(visitInfo('?utm_source=' + 'x'.repeat(500), 's').utm_source.length, 100);
  assert.equal(newSid({ randomUUID: () => 'uuid-1' }), 'uuid-1');
  assert.match(newSid({ getRandomValues: (a) => a.fill(171) }), /^(ab){16}$/);
  assert.match(newSid({}), /^[a-z0-9]{6,}$/);
});

test('Ereignisse und Teilnahme tragen Herkunft und Sitzung, Demo sendet nichts', () => {
  assert.match(html, /const data=\{event:'truhe_'\+ev,campaign:CFG\.id,\.\.\.VISIT,\.\.\.props\}/);
  assert.match(html, /page:location\.origin\+location\.pathname,\.\.\.VISIT\}/);
  assert.match(extract(html, 'function track('), /if\(!CFG\.demo\)\{/);
  assert.doesNotMatch(html, /localStorage\.setItem\([^)]*session/i);
});

test('ar_fail wird bei jedem Ausfall gemeldet', () => {
  assert.match(html, /track\('ar_fail',\{mode,reason/);
  for (const m of ["arFail('8w','load')", "arFail('8w',e&&e.type==='permission'", "arFail('8w','camera')", "arFail('xr',", "arFail('cam',"]) {
    assert.ok(html.includes(m), m);
  }
});

const isMobile = fn('isMobile');
const UA = {
  iphone: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 Safari/604.1',
  android: 'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36',
  ipad: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/18.0 Safari/605.1.15',
  win: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36',
};

test('Handy oder Laptop', () => {
  assert.equal(isMobile({ userAgent: UA.iphone, maxTouchPoints: 5 }, true), true);
  assert.equal(isMobile({ userAgent: UA.android, maxTouchPoints: 5 }, true), true);
  assert.equal(isMobile({ userAgent: UA.ipad, maxTouchPoints: 5 }, false), true);
  assert.equal(isMobile({ userAgent: UA.ipad, maxTouchPoints: 0 }, false), false);
  assert.equal(isMobile({ userAgent: UA.win, maxTouchPoints: 0 }, false), false);
  assert.equal(isMobile({ userAgent: UA.win, maxTouchPoints: 10 }, false), false);
  assert.equal(isMobile({ userAgent: UA.win, maxTouchPoints: 10 }, true), true);
  assert.equal(isMobile({ userAgent: UA.win, maxTouchPoints: 0, userAgentData: { mobile: true } }, false), true);
});

test('Laptop: QR-Code statt Kamera-Knopf, nur lokal geladen', () => {
  assert.match(html, /camMode=framed\|\|!MOBILE\?'':/);
  assert.match(html, /id="qrBox"[^>]*hidden/);
  assert.ok(html.includes('Mit Kamera: auf dem Handy öffnen'));
  assert.match(html, /sc\.src='external\/qrcode\/qrcode\.js\?v=[0-9a-f]{8}'/);
  assert.doesNotMatch(html, /<script[^>]+src="https?:/);
});

test('White Label: Option in DEF und im Baukasten, Lizenzhinweis bleibt', () => {
  assert.equal(DEF.whiteLabel, false);
  assert.match(studio, /<input type="checkbox" id="whiteLabel">Ohne Admersive-Hinweis \(White Label\)/);
  assert.match(html, /\$\('credit'\)\.hidden=CFG\.whiteLabel/);
  const ver = html.match(/<p class="ver">[\s\S]*?<\/p>/)[0];
  assert.match(ver, /<span id="credit">Admersive · Immersive Ad Experience<br><\/span>/);
  const rest = ver.replace(/<span id="credit">[\s\S]*?<\/span>/, '');
  assert.match(rest, /8th Wall Engine, © 2026 Niantic Spatial/);
  assert.match(rest, /XR Engine License Agreement/);
  assert.match(rest, /id="verNo"/);
});

test('Tastatur im 3D-Modus', () => {
  for (const k of ["e.key==='Escape'", "e.key==='ArrowLeft'", '/^[123]$/.test(e.key)', "e.key===' '"]) assert.ok(html.includes(k), k);
  assert.match(html, /<p id="keys" hidden><\/p>/);
  assert.match(html, /<span class="sr" id="say"><\/span>/);
  const card = html.match(/<div class="card grain" id="card"[^>]*>[\s\S]*?<\/div>\n<\/div>/)[0];
  assert.match(card, /aria-live="polite"/);
  assert.match(card, /id="say"/);
  assert.match(html, /#gl:focus-visible\{outline:3px solid var\(--focus\)/);
});

test('Versionsnummer', () => {
  assert.match(html, /<span id="verNo">Version 22<\/span>/);
});

test('HUD: Ton und Beenden als Icons mit Namen, kein Verschieben-Knopf', () => {
  const tools = html.match(/<div class="tools">[\s\S]*?<\/div>/)[0];
  assert.match(tools, /<button id="mute" type="button" aria-pressed="true" aria-label="Ton"><svg/);
  assert.match(tools, /<button id="quit" type="button" aria-label="Beenden"><svg/);
  assert.doesNotMatch(tools, />\s*(Ton|Beenden)\s*</);
  assert.doesNotMatch(html, /moveB|toggleMove|Verschieben“/);
});

test('Verschieben über den Ring am Boden, in allen Kamera-Modi', () => {
  const canDrag = new Function('G', `return (${html.match(/const canDrag=(\(\)=>[^;]+);/)[1]})();`);
  const g = (o) => ({ mode: 'cam', moving: false, opened: false, phase: 'seek', ...o });
  for (const mode of ['cam', '8w', 'xr']) assert.equal(canDrag(g({ mode })), true, mode);
  assert.equal(canDrag(g({ mode: '3d' })), false);
  assert.equal(canDrag(g({ moving: true })), false, 'beim ersten Abstellen nicht');
  assert.equal(canDrag(g({ opened: true })), false, 'nach dem Öffnen nicht');
  const slideXZ = new Function('camera', 'chest', `${extract(html, 'function slideXZ(')}
return slideXZ;`);
  const chest = { position: { x: 0, z: -1 } }, f = slideXZ({ position: { x: 0, z: 0 } }, chest);
  assert.equal(f(0, -2), true); assert.equal(chest.position.z, -2);
  assert.equal(f(0, -.3), false, 'zu nah'); assert.equal(f(0, -6), false, 'zu weit'); assert.equal(chest.position.z, -2);
  assert.match(html, /if\(xrDrag\)xrDragStep\(\);holdInPlace/);
  assert.match(html, /anchorOff\.x\+=chest\.position\.x-x0/);
});

test('Zwei Finger drehen die Truhe, auch in WebXR', () => {
  const wrapPI = new Function(`return ${html.match(/const wrapPI=([^;]+);/)[1]}`)();
  assert.ok(Math.abs(wrapPI(2 * Math.PI - 0.1) + 0.1) < 1e-9, 'über die Naht von ±180° ohne Sprung');
  assert.match(html, /if\(pts\.size===2&&!G\.moving\)/);
  assert.match(html, /G\.userYaw-=wrapPI\(a-twist\.a\)/);
  assert.match(html, /const ctrl1=renderer\.xr\.getController\(1\)/);
  assert.match(html, /if\(xrTwist\)xrTwistStep\(\);else if\(xrDrag\)xrDragStep\(\)/);
});

test('Gewinn-Fenster: kein Foto, Knöpfe nebeneinander, HUD bleibt frei', () => {
  assert.doesNotMatch(html, /snapB|id="photo"|Foto mit Truhe|CanvasScreenshot/);
  const win = html.slice(html.indexOf('<div class="sheet" id="win"'), html.indexOf('<div class="sheet" id="form"'));
  assert.match(win, /<div class="duo"><button class="link" id="againB"[^>]*>Noch mal spielen<\/button><button class="link" id="endB"/);
  assert.match(html, /#win,#thanks\{max-height:calc\(100% - 150px/);
});

test('Start: Links in einer Zeile, der Rest hinter „Mehr Infos“', () => {
  assert.match(html, /<button class="link more" id="moreB"[^>]*aria-controls="moreT">Mehr Infos<\/button>/);
  assert.match(html, /<div id="moreT" hidden><p class="legal" id="legalMore"><\/p>\s*<p class="ver">/);
  assert.match(html, /linkLine\(\$\('legal'\),legal\.filter\(p=>typeof p!=='string'\)\)/);
});

test('Kein Aufblitzen des alten Looks oder der einfachen Truhe', () => {
  assert.match(html, /<html lang="de" class="boot" data-hand="0">/, 'vor der Marke: ruhiges Druckbild');
  assert.match(html, /html\.boot body>\*\{visibility:hidden;animation:unboot 0s 10s forwards\}/, 'ohne JS nach 10 s sichtbar');
  const root = html.match(/:root\{[^}]*\}/)[0];
  assert.match(root, /--paper:#f4f4f2;/, 'Grundwerte = Vorlage ohne Marke');
  assert.match(root, /--font:Inter,/);
  assert.doesNotMatch(root, /Archivo|#eeede7|#ff48b0|#ffe800/, 'kein Admersive-Look als Grundwert');
  assert.match(html, /applyCfg\(\);track\('view'\);[\s\S]{0,400}Promise\.race\(\[Promise\.all\(\[modelReady,/);
  assert.match(html, /if\(!leaving\)requestAnimationFrame\(\(\)=>document\.documentElement\.classList\.remove\('boot'\)\)/);
  assert.doesNotMatch(html, /showRig/, 'die einfache Truhe erscheint nicht mehr nach Zeit');
});

test('Vorlage ohne Marke: ruhiges Druckbild, neutrale Farben', () => {
  assert.equal(DEF.brand.hand, 0);
  assert.equal(DEF.brand.font, 'Inter');
  for (const k of ['color', 'color2', 'bg', 'ink']) assert.doesNotMatch(DEF.brand[k], /ff48b0|3255a4|ffe800/i, k);
  assert.match(html, /\[data-hand="0"\]\{--versatz:0px;--korn:0;--r:18px;--rb:12px\}/);
  assert.match(html, /'--on-spot-3':hand\?'#1f1d1b':ink/, 'Preisfeld: Text in der Tintenfarbe, auch auf dunklem Grund');
  for (const id of ['roestwerk', 'sprintwerk', 'lunea']) {
    const c = JSON.parse(read(`campaigns/${id}.json`));
    assert.equal(c.brand.hand, 0, `${id}: ruhiges Druckbild`);
    assert.notEqual(c.brand.font, 'Archivo', `${id}: nicht die Hausschrift von Admersive`);
    assert.notEqual(c.brand.display, 'Archivo', `${id}: nicht die Hausschrift von Admersive`);
  }
  assert.match(html, /\[data-hand="0"\] \.passer,\[data-hand="0"\] #handNote\{display:none\}/);
});
