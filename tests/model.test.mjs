// Die modellierte Truhe: das GLB aus modelle/ muss zu den Maßen und Teilen passen, die das Spiel erwartet.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const html = readFileSync(root + 'schatztruhe.html', 'utf8');
const glb = readFileSync(root + 'assets/truhe/truhe.glb');

// gerade so viel three.js, wie readGLB braucht
class Obj {
  constructor() { this.children = []; this.userData = {}; this.name = ''; const v = { fromArray(a) { this.v = a; } }; this.position = { ...v }; this.quaternion = { ...v }; this.scale = { ...v }; }
  add(c) { this.children.push(c); }
  traverse(f) { f(this); this.children.forEach((c) => c.traverse(f)); }
}
const THREE = {
  Group: Obj,
  Mesh: class extends Obj { constructor(g) { super(); this.geometry = g; this.isMesh = true; } },
  BufferGeometry: class { constructor() { this.attributes = {}; } setAttribute(n, a) { this.attributes[n] = a; } setIndex(i) { this.index = i; } },
  BufferAttribute: class { constructor(a, s) { this.array = a; this.itemSize = s; } },
};
const src = html.slice(html.indexOf('function readGLB('), html.indexOf('// wood finishes from the baked oak'));
const readGLB = new Function('THREE', `${src}\nreturn readGLB;`)(THREE);
const model = readGLB(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.byteLength));
const byName = (n) => { let f = null; model.traverse((o) => { if (o.name === n) f = o; }); return f; };
const near = (a, b, msg) => a.forEach((x, i) => assert.ok(Math.abs(x - b[i]) < 1e-4, `${msg}: ${a} statt ${b}`));

test('Deckel dreht an der hinteren Oberkante wie im Spiel', () => {
  const p = byName('DeckelDrehpunkt');
  assert.ok(p && p.children.length > 3, 'Drehpunkt mit Deckelteilen');
  near(p.position.v, [0, 0.22, -0.15], 'Drehpunkt');
});

test('Drei Würfel an den Stellen der Spiel-Würfel', () => {
  for (const r of [0, 1, 2]) {
    const d = byName(`Wuerfel_${r}`);
    assert.ok(d && d.isMesh, `Wuerfel_${r}`);
    near(d.position.v, [(r - 1) * 0.058, 0.112, 0.182], `Wuerfel_${r}`);
  }
});

test('Logoschild hat UVs für das Markenlogo, Rahmen lässt sich ausblenden', () => {
  const l = byName('Logoschild');
  assert.ok(l.geometry.attributes.uv, 'UV');
  assert.equal(l.userData.mat, 'Logo');
  assert.ok(byName('Logo_Rahmen'));
});

test('Jedes Material im Modell hat ein Gegenstück im Spiel', () => {
  const block = html.slice(html.indexOf('const MODEL_MAT={'), html.indexOf('let model=null;'));
  const known = [...block.matchAll(/[{,\s]([A-Z][a-z_]+):/g)].map((m) => m[1]);
  const used = new Set();
  model.traverse((o) => { if (o.isMesh) used.add(o.userData.mat); });
  for (const m of used) assert.ok(known.includes(m), `Material ${m} fehlt in MODEL_MAT`);
  for (const o of ['Korpus_Holz', 'Deckel_Holz']) assert.ok(byName(o).geometry.attributes.uv, `${o} braucht UVs für die Holztextur`);
});

test('Handyfreundlich: Dateigrößen und Dreiecke', () => {
  assert.ok(statSync(root + 'assets/truhe/truhe.glb').size < 900e3);
  assert.ok(statSync(root + 'assets/truhe/holz.webp').size < 250e3);
  let tris = 0;
  model.traverse((o) => { if (o.isMesh) tris += o.geometry.index.array.length / 3; });
  assert.ok(tris < 30000, `${tris} Dreiecke`);
});

test('Fällt das Modell aus, bleibt die einfache Truhe', () => {
  assert.match(html, /\.then\(\(\[buf,img\]\)=>installModel\(readGLB\(buf\),img\)\)\.catch\(\(\)=>\{rig\.visible=true\}\)/);
  assert.match(html, /^rig\.visible=false;/m, 'bis dahin keine Truhe, auch nicht die einfache');
});
