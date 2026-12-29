import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { project } from '../tools/lib.mjs';

const root = new URL('../', import.meta.url);

test('Las seis cámaras de la puerta conservan la posición y apuntan al distrito del ejemplo', () => {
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
    [8.33, 1.32, 4.12], [14.89, 2.92, 3.88]]) {
    for (const side of [-1, 0, 1]) {
      const u = x + side * (width/2 - 0.01);
      for (const y of [0.1, 1.7, height-0.01]) assert.equal(hits(u, y), false);
    }
    assert.equal(hits(x, height+0.02), true);
  }
});

test('Los dos distritos incluyen los modelos y las cuatro cámaras del recorrido', async () => {
  const { parse } = await import('smol-toml');
  const { exportCamera } = await import('../open-city.mjs');
  const read = file => readFileSync(new URL('examples/feria/' + file, root));
  const city = parse(read('city.toml').toString());
  const anchor = JSON.parse(read('anclaje.json'));
  const models = city.district.flatMap(({at: [x,z]}) => {
    const name = `d${x}_${z}.toml`;
    assert.ok(parse(read('streets/' + name).toString()).street.length);
    return parse(read('scenery/' + name).toString()).group.flatMap(g => g.pieces).filter(p => p.kind === 'model');
  });
  assert.equal(models.filter(p => p.file === 'portal-feria.glb').length, 7);
  assert.deepEqual(models.find(p => p.file === 'templete-feria.glb').at, [-52.1, 102.8]);
  for (const file of new Set(models.map(p => p.file))) {
    const glb = read('models/' + file);
    assert.equal(glb.toString('ascii', 0, 4), 'glTF');
    assert.equal(glb.readUInt32LE(8), glb.length);
    const json = JSON.parse(glb.toString('utf8', 20, 20 + glb.readUInt32LE(12)));
    for (const image of json.images ?? []) assert.equal(image.mimeType, 'image/png');
    if (file === 'suelo.glb') assert.ok(json.materials.some(m => m.name === 'paseo'));
  }
  for (const view of ['recinto', 'redondeles', 'paseo', 'templete']) {
    const camera = JSON.parse(read(view + '.json'));
    const {OC_CAM} = exportCamera(camera, anchor, city, null);
    const [eye, target] = OC_CAM.split(';').map(v => v.split(',').map(Number));
    if (view === 'recinto' || view === 'redondeles') assert.ok(eye[1] > 80 && target[1] < eye[1]);
    else assert.equal(eye[1], 1.7);
  }
  // Cruza el límite entre distritos dentro de la Capilla. Margen de 35 cm por lado.
  const solids = models.flatMap(m => (m.solid ?? []).filter(b => b.center[1]-b.size[1]/2 < 1.8).map(b => ({m,b})));
  const local = (x,z,deg) => {
    const a = (deg ?? 0)*Math.PI/180;
    return [x*Math.cos(a)-z*Math.sin(a), x*Math.sin(a)+z*Math.cos(a)];
  };
  const path = [[159,132.105], [128,128], [3.7,110.6], [-35,105.1]];
  for (let i=1; i<path.length; i++) {
    const [x0,z0] = path[i-1], [x1,z1] = path[i];
    const steps = Math.ceil(Math.hypot(x1-x0,z1-z0)/0.2);
    for (let j=0; j<=steps; j++) {
      const x = x0+(x1-x0)*j/steps, z = z0+(z1-z0)*j/steps;
      for (const {m,b} of solids) {
        const [u,v] = local(x-m.at[0],z-m.at[1],m.yaw_deg);
        const [dx,dz] = local(u-b.center[0],v-b.center[2],b.yaw_deg);
        assert.ok(Math.abs(dx)>b.size[0]/2+0.35 || Math.abs(dz)>b.size[2]/2+0.35,
          'Paso cortado en ' + x + ', ' + z);
      }
    }
  }
});
