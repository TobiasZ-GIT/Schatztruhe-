// Die Blumenbeet-Modelle: jede GLB muss zu den Grenzen aus BLUMENBEET.md und assets/beet/ASSET_SPEC.md passen.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const dir = fileURLToPath(new URL('../assets/beet/', import.meta.url));
const FLOWERS = ['Sunflower', 'Tulip', 'Bellflower', 'Daisy'];
const IDLE_FRAMES = { Sunflower: 90, Tulip: 102, Bellflower: 111, Daisy: 120 };

function readGltf(file) {
  const buf = readFileSync(dir + file);
  assert.equal(buf.readUInt32LE(0), 0x46546c67, `${file}: kein glTF`);
  assert.equal(buf.readUInt32LE(4), 2, `${file}: nicht glTF 2.0`);
  const len = buf.readUInt32LE(12);
  assert.equal(buf.readUInt32LE(16), 0x4e4f534a, `${file}: erster Block ist kein JSON`);
  return JSON.parse(buf.subarray(20, 20 + len).toString('utf8'));
}

const triangles = (g) => g.meshes.flatMap((m) => m.primitives)
  .reduce((n, p) => n + g.accessors[p.indices].count / 3, 0);

// Länge eines Clips: größter Zeitwert aller Eingangs-Accessoren
const duration = (g, a) => Math.max(...a.samplers.map((s) => g.accessors[s.input].max[0]));

for (const name of FLOWERS) {
  const file = `FLW_${name}.glb`;
  test(`${file}: Budget eingehalten`, () => {
    const g = readGltf(file);
    assert.ok(statSync(dir + file).size <= 2 * 1024 * 1024, 'höchstens 2 MB');
    assert.ok(triangles(g) <= 8000, `höchstens 8.000 Dreiecke, sind ${triangles(g)}`);
    assert.equal(g.meshes.length, 1, 'genau ein Mesh');
    assert.ok(g.materials.length <= 2, 'höchstens 2 Materialien');
    assert.equal(g.images.length, 1, 'genau eine Textur');
    assert.equal(g.skins.length, 1, 'genau ein Skelett');
    assert.ok(g.skins[0].joints.length <= 50, 'höchstens 50 Knochen');
  });

  test(`${file}: Clips Grow, Idle, Win mit richtiger Länge`, () => {
    const g = readGltf(file);
    const names = g.animations.map((a) => a.name).sort();
    assert.deepEqual(names, ['Grow', 'Idle', 'Win']);
    const clip = Object.fromEntries(g.animations.map((a) => [a.name, duration(g, a)]));
    assert.ok(Math.abs(clip.Grow - 2) < 0.02, `Grow 2,0 s, ist ${clip.Grow}`);
    assert.ok(Math.abs(clip.Idle - IDLE_FRAMES[name] / 30) < 0.02, `Idle ${IDLE_FRAMES[name]} Frames, ist ${clip.Idle} s`);
    assert.ok(clip.Win >= 1.5 - 0.02 && clip.Win <= 2 + 0.02, `Win 1,5 bis 2 s, ist ${clip.Win}`);
  });

  test(`${file}: exportierbares Material (deckend, ohne Leuchten)`, () => {
    const g = readGltf(file);
    for (const m of g.materials) {
      assert.ok(!m.alphaMode || m.alphaMode === 'OPAQUE', `${m.name} deckend`);
      assert.ok(!m.emissiveTexture && !(m.emissiveFactor || []).some((v) => v > 0), `${m.name} ohne Emission`);
      assert.equal(m.pbrMetallicRoughness.metallicFactor ?? 1, 0, `${m.name} nicht metallisch`);
      assert.ok(m.pbrMetallicRoughness.baseColorTexture, `${m.name} mit Bildtextur`);
    }
    assert.ok(!g.extensionsUsed || g.extensionsUsed.length === 0, 'keine Erweiterungen, unser Leser kennt keine');
    assert.ok(!g.cameras && !g.extensions?.KHR_lights_punctual, 'keine Kameras oder Lichter');
  });
}

test('SOIL_Cell.glb: Erdfeld ohne Skelett und Animation', () => {
  const g = readGltf('SOIL_Cell.glb');
  assert.ok(triangles(g) <= 1500, `höchstens 1.500 Dreiecke, sind ${triangles(g)}`);
  assert.equal(g.materials.length, 1);
  assert.ok(!g.skins && !g.animations, 'starr');
  const pos = g.accessors[g.meshes[0].primitives[0].attributes.POSITION];
  // 0,20 x 0,20 m, Oberfläche in der Mitte bei 0 (glTF: Y oben)
  assert.ok(Math.abs(pos.max[0] - pos.min[0] - 0.2) < 0.002 && Math.abs(pos.max[2] - pos.min[2] - 0.2) < 0.002, 'Feld 20 x 20 cm');
  assert.ok(Math.abs(pos.max[1]) < 0.001, 'höchster Punkt bei 0');
});
