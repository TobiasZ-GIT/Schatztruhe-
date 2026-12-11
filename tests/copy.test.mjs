// Prüft Benennung, Ton und Slop-Muster aus DESIGN.md. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');

const PAGES = [
  'index.html', 'marken.html', 'studio.html',
  'vertrieb/index.html', 'vertrieb/onepager.html', 'vertrieb/leitfaden.html', 'vertrieb/angebot.html',
];
const STYLES = [...PAGES, 'vertrieb/vertrieb.css'];
const CAMPAIGNS = ['campaigns/lunea.json', 'campaigns/neutral.json', 'campaigns/roestwerk.json', 'campaigns/sprintwerk.json'];
const DOCS = ['README.md', 'MARKETING.md', 'GAME_DESIGN.md'];

function findAll(files, re) {
  const hits = [];
  for (const f of files) {
    read(f).split('\n').forEach((line, i) => {
      if (re.test(line)) hits.push(`${f}:${i + 1}: ${line.trim().slice(0, 120)}`);
    });
  }
  return hits;
}

const rules = [
  ['verbotene Wörter', [...PAGES, ...CAMPAIGNS, ...DOCS],
    /Erlebnis|eintauch|Tauche ein|magisch|nahtlos|next level|ganz einfach|revolution|erprobt|Niemand fällt heraus/i],
  ['alte Produktnamen', [...PAGES, ...CAMPAIGNS, ...DOCS],
    /Schatztruhe AR|Arbeitstitel|Immersive Ad Experiences|Pitch-Seite/],
  ['Knöpfe mit „Jetzt“', [...PAGES, ...CAMPAIGNS], /["'>]\s*Jetzt /],
  ['Lautmalerei', [...PAGES, ...CAMPAIGNS], /Klick!|Wow|Klack/],
  ['Versalien mit Sperrung', STYLES, /text-transform\s*:\s*uppercase/],
  ['Augenbrauen-Zeilen', STYLES, /class="[^"]*\b(kicker|eyebrow)\b/],
];

for (const [name, files, re] of rules) {
  test(name, () => {
    assert.deepEqual(findAll(files, re), []);
  });
}

test('Marken-Seite verlinkt den internen Baukasten nicht', () => {
  assert.deepEqual(findAll(['marken.html', 'vertrieb/onepager.html', 'vertrieb/angebot.html'], /href="[^"]*studio\.html/), []);
});

test('Baukasten ist für Suchmaschinen gesperrt', () => {
  assert.match(read('studio.html'), /<meta name="robots" content="noindex/);
});

test('ein Claim überall', () => {
  for (const f of ['marken.html', 'vertrieb/onepager.html']) {
    assert.match(read(f).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' '), /Werbung, die im Raum steht/, f);
  }
});

test('Kampagnen-JSON ist gültig', () => {
  for (const f of CAMPAIGNS) JSON.parse(read(f));
});
