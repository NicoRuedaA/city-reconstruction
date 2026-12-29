import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { exportCamera, profiles, terrain } from '../open-city.mjs';

const camera = JSON.parse(readFileSync(new URL('../examples/belluga.json', import.meta.url)));
const city = { district: [{ at: [1, 0] }, { at: [2, 0] }] };

test('Murcia y Santander reproducen los puntos de inicio de city.toml', () => {
  // Coordenadas calculadas por separado con PROJ (cs2cs).
  const a = exportCamera(camera, profiles.get('murcia'), city);
  assert.equal(a.OC_CAM.split(';')[0], '330,1.7,113');
  assert.equal(a.OC_BENCH_RES, '1200x800');
  const b = exportCamera({ ...camera, lat: 43.460870496, lon: -3.803357294 }, profiles.get('santander'), city);
  assert.equal(b.OC_CAM.split(';')[0], '572,1.7,200');
});

test('La óptica apunta al norte geográfico aun con convergencia UTM', () => {
  const { OC_CAM } = exportCamera({ ...camera, heading: 0, pitch: 0 }, profiles.get('murcia'), city);
  const [x, y, z] = OC_CAM.split(';')[1].split(',').map(Number);
  assert.ok(Math.abs(x - 329.799) < 0.002 && Math.abs(z - 103.002) < 0.002);
  assert.equal(y, 1.7);
});

test('En una ciudad local se suman el terreno y la altura de la cámara', () => {
  const anchor = { lat: camera.lat, lon: camera.lon, x: 300, z: 50, projection: 'local' };
  const relief = { at: [300, 50], cell: 2, heights: [[2, 3], [4, 8]] };
  assert.equal(exportCamera({ ...camera, heading: 90, pitch: 0 }, anchor, city, relief).OC_CAM,
    '300,3.7,50;310,3.7,50');
  assert.equal(terrain(relief, 300.5, 50.5), 2.75);
  assert.equal(terrain(relief, 301.5, 51.5), 5.75);
  assert.equal(terrain(relief, 302, 52), 8);
  assert.throws(() => terrain(relief, 303, 52), /fuera/);
});

test('Rechaza otra ciudad, una cámara vertical y un visor inválido', () => {
  assert.throws(() => exportCamera(camera, profiles.get('santander'), city), /fuera/);
  for (const other of [{ pitch: 90 }, { viewport: { width: -1, height: 800 } }, { lon: null }])
    assert.throws(() => exportCamera({ ...camera, ...other }, profiles.get('murcia'), city));
});
