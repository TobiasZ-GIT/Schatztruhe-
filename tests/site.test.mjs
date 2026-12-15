// Öffentliche Website (index, marken, impressum, datenschutz): ein Auftritt, gleiche Bausteine, Links stimmen. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const SITE = ['index.html', 'marken.html', 'impressum.html', 'datenschutz.html'];
const part = (html, re) => (html.match(re) || [''])[0];
const BAR = /<header class="bar">[\s\S]*?<\/header>/;
const FOOT = /<footer>[\s\S]*?<\/footer>/;
const MENUE = /<dialog class="menue" id="menue"[\s\S]*?<\/dialog>/;
const labels = (nav) => [...nav.matchAll(/>([^<]+)<\/a>/g)].map((m) => m[1]);
const ohneZiel = (html) => html.replace(/ href="[^"]*"/g, '').replace(/ aria-current="page"/g, '');

test('jede Seite nutzt dasselbe Stylesheet, Skript und Icon-Sprite', () => {
  for (const f of SITE) {
    const h = read(f);
    assert.match(h, /<link rel="stylesheet" href="assets\/site\.css\?v=/, f);
    assert.match(h, /<script src="assets\/site\.js\?v=/, f);
    assert.doesNotMatch(h, /<symbol /, `${f}: Icons gehören nach assets/icons.svg`);
    const style = part(h, /<style>[\s\S]*?<\/style>/).replace(/<\/?style>/g, '').trim();
    assert.match(style, /^(@font-face\{[^\n]*\}\n?)+$/, `${f}: im Kopf nur Schriften, der Rest steht in site.css`);
  }
});

test('Kopfleiste und Footer sind auf allen Seiten gleich', () => {
  const [bar, foot] = [BAR, FOOT].map((re) => part(read('index.html'), re));
  assert.ok(bar && foot);
  for (const f of SITE) {
    assert.equal(ohneZiel(part(read(f), BAR)), ohneZiel(bar), `${f}: Kopfleiste`);
    assert.equal(part(read(f), FOOT), foot, `${f}: Footer`);
  }
  assert.match(foot, /Werbung, die im Raum steht\./);
  for (const h of ['index.html', 'marken.html', 'impressum.html', 'datenschutz.html']) assert.match(foot, new RegExp(`href="${h}"`));
});

test('eine Navigation: Menü-Knopf oben rechts, Menü mit vier Wörtern ohne Icons, auf jeder Seite gleich', () => {
  const menue = part(read('index.html'), MENUE);
  for (const f of SITE) {
    const h = read(f), m = part(h, MENUE);
    assert.match(part(h, BAR), /<button class="btn papier klein menue-knopf" type="button" aria-haspopup="dialog" aria-controls="menue" aria-expanded="false">Menü<\/button>/, f);
    assert.deepEqual(labels(part(m, /<ul class="menue-liste">[\s\S]*?<\/ul>/)), ['Leistungen', 'Demos', 'Über uns', 'Kontakt'], f);
    assert.equal(ohneZiel(m), ohneZiel(menue), `${f}: Menü wie auf der Startseite`);
    assert.doesNotMatch(m, /<use /, `${f}: keine Icons im Menü`);
    assert.doesNotMatch(h, /class="(seite|dock|nav)"|id="zug"/, `${f}: keine Seitenleiste mit Push, keine Bottom-Bar`);
  }
  assert.match(part(read('marken.html'), MENUE), /<a href="marken\.html" aria-current="page">Leistungen/);
  const js = read('assets/site.js');
  assert.match(js, /menue\.showModal\(\)/);
  assert.match(js, /querySelectorAll\('main section\[data-titel\]'\)/, 'Abschnitte der Seite stehen unter ihrem Eintrag');
});

test('Kontakt: ein Band, eine Adresse, auf Start- und Marken-Seite gleich', () => {
  const band = /<section class="band b-gelb kontakt" id="kontakt"[\s\S]*?<\/section>/;
  assert.equal(part(read('marken.html'), band), part(read('index.html'), band));
  assert.match(part(read('index.html'), band), /data-kontakt hidden/);
  const js = read('assets/site.js');
  assert.equal((js.match(/const CONTACT = '/g) || []).length, 1);
  for (const f of SITE) assert.doesNotMatch(read(f), /CONTACT|mailto:/, `${f}: Adresse nur in site.js`);
});

test('alle Links zwischen den Seiten führen zu einer Datei und einem Abschnitt', () => {
  const quellen = [...SITE, 'studio.html', 'vertrieb/index.html', 'vertrieb/onepager.html', 'vertrieb/leitfaden.html', 'vertrieb/angebot.html'];
  const ids = (f) => new Set([...read(f).matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
  const tot = [];
  for (const q of quellen) {
    const dir = q.includes('/') ? q.slice(0, q.lastIndexOf('/') + 1) : '';
    for (const m of read(q).matchAll(/href="([^"#:?]*\.html)?(?:\?[^"#]*)?(?:#([^"]*))?"/g)) {
      const [, datei, anker] = m;
      if (!datei && !anker) continue;
      const ziel = datei ? new URL(dir + datei, 'file:///').pathname.slice(1) : q;
      if (!existsSync(root + ziel)) { tot.push(`${q}: ${m[0]}`); continue; }
      if (anker && SITE.includes(ziel) && !ids(ziel).has(anker)) tot.push(`${q}: ${m[0]}`);
    }
  }
  assert.deepEqual(tot, []);
});

test('der Baukasten bleibt intern', () => {
  for (const f of SITE) assert.doesNotMatch(read(f), /studio\.html/, f);
});

// Regeln für die Bedienung (siehe DESIGN.md): wenig Auswahl, große Ziele, schnelle Antwort
test('Bedienung: große Ziele, kurze Übergänge, Navigation ohne Gleiten', () => {
  const css = read('assets/site.css');
  for (const sel of ['.menue-liste>li>a{', '.menue .unter a{', '.mark{', 'footer .links a{', '.kopieren{', '.vorlagen li{']) {
    const regel = css.slice(css.indexOf(sel), css.indexOf('}', css.indexOf(sel)));
    const h = Number((regel.match(/min-height:(\d+)px/) || [])[1]);
    assert.ok(h >= 44, `${sel} braucht mindestens 44px Höhe`);
  }
  for (const [wert] of css.matchAll(/transition:[^;}]*/g)) {
    for (const [, dauer] of wert.matchAll(/(\d*\.?\d+)s\b/g)) assert.ok(Number(dauer) <= 0.4, `${wert}: zu lang`);
  }
  assert.doesNotMatch(css, /scroll-behavior:\s*smooth/);
  assert.match(css, /prefers-reduced-motion:reduce/);
});
