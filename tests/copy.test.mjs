// Prüft Benennung, Ton und Slop-Muster aus DESIGN.md. Start: node --test tests/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const read = (f) => readFileSync(root + f, 'utf8');

const PAGES = [
  'index.html', 'schatztruhe.html', 'blumenbeet.html', 'marken.html', 'impressum.html', 'datenschutz.html', 'studio.html',
  'vertrieb/index.html', 'vertrieb/onepager.html', 'vertrieb/leitfaden.html', 'vertrieb/angebot.html',
];
const STYLES = [...PAGES, 'vertrieb/vertrieb.css', 'assets/site.css'];
const CAMPAIGNS = ['campaigns/gaertnerei.json', 'campaigns/lunea.json', 'campaigns/neutral.json', 'campaigns/roestwerk.json', 'campaigns/sprintwerk.json'];
const DOCS = ['README.md', 'MARKETING.md', 'GAME_DESIGN.md', 'LEITFADEN.md', 'BLUMENBEET.md'];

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
  ['keine Abwertung anderer Werbung', [...PAGES, ...DOCS], /statt einer Anzeige|statt Klick|vorbeizuscrollen|statt durchgeklickt/],
  ['Kampagne meint nur die Werbekampagne der Marke', [...PAGES, ...DOCS.filter((f) => f !== 'LEITFADEN.md')], /hosten die Kampagne|bauen die Kampagne|baut die Kampagnen|Paket Kampagne|Start, Kampagne|Konzept anfragen|bauen Prototyp und Kampagne/],
  ['kein Foto-Modus mehr', [...PAGES, ...DOCS], /Foto als Boden|Foto wählen/],
  ['kein Foto zum Teilen mehr', [...PAGES, ...DOCS], /Foto zum Teilen|Foto mit Truhe|Foto mit Logo|Fotostreifen|Markenrahmen/],
  // "Code" means one thing only: the way into the game is a QR-Code, the prize a Gutscheincode
  ['QR-Code heißt QR-Code', [...PAGES, ...DOCS, ...CAMPAIGNS], /(?<!QR-)\bCode (scannen|auf Plakat|steht auf|darauf|zum Spiel|hinkommt|führt)|den Code, das Spiel/],
  ['Gutscheincode heißt Gutscheincode', [...PAGES, ...DOCS, ...CAMPAIGNS], /Gutschein-Code|Einmal-Codes|Code einlösen|(?<![\w-])Codes?( für alle| je Kanal| von der| und Shop-Link)/],
  ['Augenbrauen-Zeilen', STYLES, /class="[^"]*\b(kicker|eyebrow)\b/],
];

for (const [name, files, re] of rules) {
  test(name, () => {
    assert.deepEqual(findAll(files, re), []);
  });
}

// Überschriften sind Namen von Abschnitten, keine Schlagwort-Sätze mit Punkt („Pakete.“, „Selbst spielen.“)
test('Überschriften der Website enden ohne Punkt, Frage- oder Ausrufezeichen', () => {
  const site = ['index.html', 'marken.html', 'impressum.html', 'datenschutz.html'];
  assert.deepEqual(findAll(site, /<h[1-6][^>]*>[^<]*[.?!]\s*<\/h[1-6]>|data-text="[^"]*[.?!]"/), []);
});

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

test('Sprungmarken der Marken-Seite führen zu einem Abschnitt', () => {
  const html = read('marken.html');
  const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
  const tote = [...html.matchAll(/href="#([^"]+)"/g)].map((m) => m[1]).filter((id) => !ids.has(id));
  assert.deepEqual(tote, []);
});

test('Schritt-Player: ein Bild pro Schritt, Schritt 1 ist aktiv', () => {
  const html = read('marken.html');
  const spieler = html.slice(html.indexOf('id="spieler"'), html.indexOf('id="pause"'));
  const bilder = spieler.match(/<img /g) || [];
  const schritte = spieler.match(/class="schritt"/g) || [];
  assert.equal(bilder.length, schritte.length);
  assert.match(spieler, /<button class="schritt" type="button" aria-current="step"><span class="nr">1</);
});

test('Spielstart hat genau zwei Knöpfe', () => {
  const html = read('schatztruhe.html');
  const btns = html.slice(html.indexOf('<div class="btns">'), html.indexOf('<p id="note"'));
  assert.deepEqual([...btns.matchAll(/<button[^>]*>([^<]+)</g)].map((m) => m[1]), ['Mit Kamera spielen', 'Ohne Kamera spielen']);
});

test('Marken-Seite verlinkt das Impressum', () => {
  assert.match(read('marken.html'), /href="impressum\.html"/);
  assert.match(read('impressum.html'), /§ 25 Mediengesetz/);
});

test('Angebot: jedes Paket hat ein Preisfeld, das das Skript findet', () => {
  const html = read('vertrieb/angebot.html');
  for (const [, v] of html.matchAll(/name="paket" value="([^"]+)"/g)) {
    assert.match(html, new RegExp(`data-keep="preis-${v.toLowerCase().replace(/ /g, '-')}"`), v);
  }
});

test('Datenschutzerklärung existiert und ist verlinkt', () => {
  const ds = read('datenschutz.html');
  assert.match(ds, /Datenschutzbehörde/);
  assert.match(read('marken.html'), /href="datenschutz\.html"/);
  assert.match(read('impressum.html'), /href="datenschutz\.html"/);
  assert.match(read('schatztruhe.html'), /privacy:CFG\.legal\.privacy\|\|'\.\/datenschutz\.html'/);
});

test('safeURL: Pfade mit ./ gehen, bloße Domains nicht', () => {
  const src = read('schatztruhe.html').match(/function safeURL[\s\S]*?return''\}/)[0];
  const safeURL = new Function(`${src};return safeURL`)();
  assert.equal(safeURL('./datenschutz.html'), './datenschutz.html');
  assert.equal(safeURL('legal/agb.html'), 'legal/agb.html');
  assert.equal(safeURL('https://marke.de/x'), 'https://marke.de/x');
  assert.equal(safeURL('www.marke.de'), '');
  assert.equal(safeURL('./../geheim.html'), '');
  assert.equal(safeURL('javascript:alert(1)'), '');
  assert.equal(safeURL('logo.png', true), 'logo.png');
});

test('Stockfoto in den Ablaufbildern ist im Footer nachgewiesen', () => {
  const m = read('marken.html');
  assert.match(m, /Robert Gutierrez und Max Vakhtbovych auf Pexels/);
  assert.match(m, /pexels\.com\/photo\/[^"]+15034529\//);
  assert.match(m, /pexels\.com\/photo\/[^"]+7031723\//);
});
