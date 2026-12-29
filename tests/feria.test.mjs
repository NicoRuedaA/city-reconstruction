import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { project } from '../tools/lib.mjs';

const root = new URL('../', import.meta.url);

test('Las seis cámaras de Feria conservan la posición y apuntan al distrito del ejemplo', () => {
  for (const [view, distance] of Object.entries({ juego: 31, frontal: 54.07, oblicua: 47.49, plaza: 70.78, detalle: 17.20, gps: 59.24 })) {
    const file = 'examples/feria/' + view + '.json';
    const camera = JSON.parse(readFileSync(new URL(file, root)));
    const [x,z] = project(camera.lon, camera.lat);
    assert.ok(Math.abs(Math.hypot(x + 1205.9, z + 263.2) - distance) < 0.015);
    const output = execFileSync(process.execPath, ['open-city.mjs', file, 'examples/feria', 'examples/feria/anclaje.json'],
      { cwd: fileURLToPath(root), encoding: 'utf8', stdio: 'pipe' });
    assert.match(output, /^OC_CIUDAD=feria /);
    if (view === 'frontal') assert.match(output, /OC_CAM='181.59821,1.7,135.1;171.80695,3.26434,133.80226'/);
  }
});

test('Las cajas de colisión dejan cinco huecos practicables y conservan sus dinteles', async () => {
  const { parse } = await import('smol-toml');
  const data = readFileSync(new URL('examples/feria/scenery/d0_0.toml', root), 'utf8');
  const model = parse(data).group.flatMap(g => g.pieces).find(p => p.kind === 'model');
  assert.equal(model.file, 'puerta.glb');
  assert.deepEqual(model.at, [128, 128]);
  assert.ok(Math.abs(model.yaw_deg * Math.PI / 180 - 1.438) < 1e-6);
  const hits = (x, y) => model.solid.some(({center: [cx, cy], size: [w, h]}) =>
    Math.abs(x-cx) < w/2 && Math.abs(y-cy) < h/2);
  for (const [x, width, height] of [[-14.615, 2.92, 3.88], [-8.165, 1.1, 4.2], [0, 4.52, 5.9],
    [8.33, 1.32, 4.2], [14.89, 2.92, 3.88]]) {
    for (const side of [-1, 0, 1]) {
      const u = x + side * (width/2 - 0.01);
      for (const y of [0.1, 1.7, height-0.01]) assert.equal(hits(u, y), false);
    }
    assert.equal(hits(x, height+0.02), true);
  }
});
