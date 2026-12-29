import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {audit, parseGlbBounds} from '../tools/zones/audit.mjs';

const example = name => resolve(import.meta.dirname,'../examples',name);
test('Cabot reduce los triángulos en LOD1 y conserva el apoyo',()=>{
  const {placements:[row],warnings}=audit(example('calle-ancha/zona.json'));
  assert.equal(row.triangles,11981);
  assert.equal(row.lod1.triangles,2200);
  assert.deepEqual(warnings,[]);
});

test('El auditor señala la variación de caja de la Catedral y su encuentro con los escalones',()=>{
  const {placements,warnings,overlaps}=audit(example('catedral/zona.json'));
  assert.equal(placements[0].materials,6);
  assert.equal(placements[1].lod1.triangles,2140);
  assert.equal(warnings[0].i,0);
  assert.equal(overlaps.length,1);
});

test('Feria comparte 13 archivos entre 19 colocaciones de los dos distritos',()=>{
  const report=audit(example('feria/city.toml'));
  assert.equal(report.placements.length,19);
  assert.equal(report.uniqueFiles,13);
  const gate = report.placements.find(p => p.name === 'models/puerta.glb');
  assert.equal(gate.triangles, 52679, 'El distrito debe incluir la Puerta R6');
  assert.equal(gate.materials, 6);
  assert.throws(()=>parseGlbBounds(Buffer.alloc(50)),/inválida/);
});

test('El visor incluye la nube completa del recinto con altura y clase', () => {
  const ply = readFileSync(example('feria/lidar/feria.ply'));
  const marker = 'end_header\n';
  const end = ply.indexOf(marker);
  assert.ok(end > 0);
  const header = ply.toString('ascii', 0, end);
  assert.match(header, /element vertex 416359\n/);
  assert.match(header, /property uchar classification/);
  assert.equal(ply.length - end - marker.length, 416359 * 16);
});
