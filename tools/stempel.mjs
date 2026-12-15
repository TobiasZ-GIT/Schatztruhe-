// Puts a content hash behind every file link in the pages (?v=…). GitHub Pages lets browsers keep every
// file for 10 minutes; with the hash a new page never meets an old cached picture, model or font.
// usage: node tools/stempel.mjs   (after changing a file under assets/ or external/)
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
export const PAGES = [
  ...readdirSync(ROOT).filter((f) => f.endsWith('.html')),
  ...readdirSync(join(ROOT, 'vertrieb')).filter((f) => f.endsWith('.html')).map((f) => 'vertrieb/' + f),
  'vorlagen.json', // the studio shows the template pictures from here
];
const LINK = /((?:\.\.\/)?)((?:assets|external)\/[\w/.-]+\.(?:webp|jpe?g|png|svg|gif|glb|woff2|js|css))(?:\?v=[0-9a-f]{8})?/g;

export const hash = (rel) => createHash('sha256').update(readFileSync(join(ROOT, rel))).digest('hex').slice(0, 8);
export const stamp = (text) => text.replace(LINK, (m, up, rel) => `${up}${rel}?v=${hash(rel)}`);

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  for (const p of PAGES) {
    const file = join(ROOT, p), old = readFileSync(file, 'utf8'), neu = stamp(old);
    if (neu !== old) { writeFileSync(file, neu); console.log('gestempelt', p); }
  }
}
