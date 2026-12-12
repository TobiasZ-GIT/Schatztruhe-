// Prüft die Vertriebsunterlagen: Preise, Pilot, Österreich, interne Links. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');
const text = (f) => read(f).replace(/<[^>]+>/g, ' ').replace(/&nbsp;| /g, ' ').replace(/\s+/g, ' ');

const VERTRIEB = ['vertrieb/index.html', 'vertrieb/onepager.html', 'vertrieb/leitfaden.html', 'vertrieb/angebot.html', 'vertrieb/vertrieb.js'];
const KUNDE = ['vertrieb/onepager.html', 'vertrieb/angebot.html'];

test('Angebot: Umsatzsteuer 20 % ist Vorgabe, 19 % und 7 % sind weg', () => {
  const html = read('vertrieb/angebot.html');
  const select = html.match(/<select id="ust"[\s\S]*?<\/select>/)[0];
  const werte = [...select.matchAll(/<option value="(\d+)"/g)].map((m) => m[1]);
  assert.deepEqual(werte, ['20', '10', '0']);
  assert.match(select, /<option value="20" selected>/);
});

test('Angebot: Hinweis auf Reverse Charge bei 0 %', () => {
  assert.match(text('vertrieb/angebot.html'), /Übergang der Steuerschuld auf den Leistungsempfänger/);
});

test('Angebot: Firmendaten von Admersive als Platzhalter', () => {
  assert.match(read('vertrieb/angebot.html'), /\[Firmendaten Admersive/);
});

test('One-Pager nennt den Basispreis und den Pilot-Nachlass', () => {
  const t = text('vertrieb/onepager.html');
  assert.match(t, /ab 500 € netto/);
  assert.match(t, /50 %/);
});

test('Basispreis und Pilot stimmen in allen Unterlagen überein', () => {
  for (const f of ['vertrieb/angebot.html', 'vertrieb/leitfaden.html', 'MARKETING.md']) {
    const t = f.endsWith('.md') ? read(f) : text(f);
    assert.match(t, /ab 500 € netto/, f);
    assert.match(t, /50 % (auf den Paketpreis|Nachlass)/, f);
  }
});

test('keine deutschen Beispiel-Domains (.de)', () => {
  const hits = [];
  for (const f of [...VERTRIEB, 'vertrieb/vertrieb.css', 'MARKETING.md']) {
    for (const m of read(f).matchAll(/[a-z0-9-]+\.de\b/gi)) hits.push(`${f}: ${m[0]}`);
  }
  assert.deepEqual(hits, []);
});

test('Seiten für Kunden verlinken keine internen Seiten', () => {
  for (const f of KUNDE) {
    const html = read(f);
    assert.doesNotMatch(html, /href="[^"]*leitfaden\.html/, f);
    assert.doesNotMatch(html, /href="(\.\/)?index\.html"/, f);
  }
});

test('One-Pager: Demo-Adresse ist als Platzhalter markiert', () => {
  assert.match(read('vertrieb/onepager.html'), /<!-- PLATZHALTER: eigene Domain eintragen/);
});

test('Angebot: jedes Paket hat ein Preisfeld, das das Skript findet', () => {
  const html = read('vertrieb/angebot.html');
  const pakete = [...html.matchAll(/name="paket" value="([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(pakete, ['Basis', 'Plus', 'Eigenes Spiel']);
  for (const v of pakete) {
    assert.match(html, new RegExp(`data-keep="preis-${v.toLowerCase().replace(/ /g, '-')}"`), v);
  }
  // the script builds the selector the same way
  assert.match(html, /\[data-keep="preis-\$\{p\.value\.toLowerCase\(\)\.replace\(\/ \/g,'-'\)\}"\]/);
});

test('Angebot: Summe rechnet mit 20 %, Pilot halbiert das Paket', () => {
  const html = read('vertrieb/angebot.html');
  const zahl = new Function(`${html.match(/const zahl=[^\n]*?;(?=\n)/)[0]};return zahl`)();
  assert.equal(zahl('1.000,50 €'), 1000.5);
  assert.equal(zahl('500'), 500);
  assert.match(html, /netto\+=pilot\(\)\?preis\(p\)\/2:preis\(p\)/);
  assert.match(html, /const st=netto\*zahl\(\$\('ust'\)\.value\)\/100/);
});

test('Lizenz der AR-Engine: Einschätzung statt offener Punkt', () => {
  const md = read('MARKETING.md');
  assert.doesNotMatch(md, /vor dem ersten bezahlten Auftrag klären/);
  assert.match(md, /Einschätzung des Inhabers/);
  assert.doesNotMatch(read('vertrieb/leitfaden.html'), /Lizenz der AR-Engine vor dem ersten bezahlten Auftrag klären/);
});

test('Rechtliche Checkliste zuerst für Österreich', () => {
  const md = read('MARKETING.md');
  const recht = md.slice(md.indexOf('## Recht und Datenschutz'), md.indexOf('## Lizenz'));
  assert.match(recht, /Österreich, keine Rechtsberatung/);
  for (const re of [/ECG/, /§ 165 Abs\. 3 TKG 2021/, /DSG/, /DSGVO/, /Glücksspielgesetz/, /DDG/, /TDDDG/]) assert.match(recht, re);
});
