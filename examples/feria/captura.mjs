// Desde City Reconstruction, lanza Open City con esta ciudad externa y sin tocar las partidas.
import { spawnSync } from 'node:child_process';
import { mkdirSync, readFileSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { parse } from 'smol-toml';
import { exportCamera } from '../../open-city.mjs';

const read = file => readFileSync(join(import.meta.dirname, file), 'utf8');

function capture() {
  const args = process.argv.slice(2);
  const dev = args.includes('--dev');
  const [folder, view = 'recinto', ...extra] = args.filter(a => a !== '--dev');
  if (!folder || !/^[a-z0-9_-]+$/.test(view) || extra.length)
    throw Error('Uso: npm run feria -- ../open-city [recinto|redondeles|templete|paseo|juego|frontal|oblicua|detalle|gps|plaza] [--dev]');
  const cwd = resolve(folder);
  if (!existsSync(join(cwd, 'crates/city_app/Cargo.toml'))) throw Error('Indica la raíz de Open City.');
  const camera = JSON.parse(read(view+'.json'));
  const opts = exportCamera(camera, JSON.parse(read('anclaje.json')), parse(read('city.toml')), null);
  if (camera.fov !== 60) console.warn('OC_CAM conserva la dirección, pero la óptica de Open City puede variar.');
  const output = resolve(import.meta.dirname, '../../data/feria', view);
  mkdirSync(output, { recursive: true });
  const image = join(output, 'open-city-'+Date.now()+'.png');
  const env = Object.fromEntries(Object.entries(process.env).filter(([key]) => !key.startsWith('OC_')));
  Object.assign(env, opts, {
    OC_CIUDADES: resolve(import.meta.dirname, '..'), OC_CIUDAD: 'feria',
    OC_SCREENSHOT: image, OC_SHOT_FRAME: '480', OC_HIDE_HUD: '1',
    OC_MUTE: '1', OC_RADIO: 'no', OC_HORA: '16', OC_LLUVIA: '0',
  });
  env.RUST_MIN_STACK ??= '67108864';
  const binary = process.env.OPEN_CITY_BIN;
  const command = binary ? resolve(binary) : 'cargo';
  const params = binary ? [] : ['run', '--locked', ...(dev ? [] : ['--release']), '-p', 'city_app'];
  const result = spawnSync(command, params,
    { cwd, env, stdio: 'inherit' });
  if (result.error) throw result.error;
  if (result.status !== 0 || !existsSync(image)) throw Error('Fallo al capturar. Revisa el registro de Open City.');
  console.log('Imagen guardada en', image);
}

try { capture(); }
catch (error) { console.error(error.message); process.exitCode = 1; }
