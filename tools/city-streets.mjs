// A city's streets and its ground in Node, by the game's own modules, for tests that walk or drive all of them (street-bumps-test.mjs,
// street-drive-test.mjs): no page and no dev server. What hand-made places set down is not in it (tools/hel/marks-test.mjs has those).
//   const { world, roads, onMap, empty, load } = await cityStreets('riga');
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

export const FOLDERS = { helsinki: 'hel', riga: 'riga', hameenlinna: 'hml', parnu: 'prn', rapla: 'rpl', tallinn: 'tln', tartu: '' };

export async function cityStreets(city) {
  const folder = FOLDERS[city], root = join(dirname(fileURLToPath(import.meta.url)), '..');
  const DATA = process.env.OT_DATA || join(root, 'public/data', folder);          // (OT_DATA: another copy of the city's folder)
  // the game's own modules, as a page of this city would have them
  const search = `?city=${city}&${city === 'riga' ? 'riga' : 'fin'}=1&vecpack=0`, nothing = () => {};
  Object.assign(globalThis, {
    window: globalThis, location: { search, href: `http://x/${search}`, hostname: 'localhost', pathname: '/', hash: '', origin: 'http://x' }, addEventListener: nothing,
    localStorage: { getItem: () => null, setItem: nothing, removeItem: nothing }, sessionStorage: { getItem: () => null, setItem: nothing, removeItem: nothing },
    matchMedia: () => ({ matches: false, addEventListener: nothing }), Image: class { decode() { return new Promise(nothing); } addEventListener() {} },
    document: { createElement: () => ({ getContext: () => null, style: {} }), addEventListener: nothing, querySelector: () => null, getElementById: () => null, documentElement: { style: {} }, body: { classList: { add: nothing, remove: nothing, toggle: nothing } } },
    fetch: async (name) => {
      const n = String(name).replace(/^http:\/\/x/, '').replace(/^\//, '').replace(/\?.*$/, ''), own = `data/${folder ? `${folder}/` : ''}`, f = n.startsWith(own) ? join(DATA, n.slice(own.length)) : join(root, 'public', n);
      if (!existsSync(f)) return { ok: false, status: 404 };
      const raw = readFileSync(f), b = raw[0] === 0x1f && raw[1] === 0x8b && !/\/quays\//.test(f) ? gunzipSync(raw) : raw, ab = b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength);
      return { ok: true, status: 200, arrayBuffer: async () => ab, json: async () => JSON.parse(b.toString('utf8')), blob: async () => new Blob([ab]) };
    },
  });
  const vite = await createServer({ root, configFile: false, logLevel: 'error', server: { middlewareMode: true, hmr: false, ws: false, watch: null }, optimizeDeps: { noDiscovery: true }, appType: 'custom', cacheDir: join(tmpdir(), `street-bumps-${process.pid}`) });
  const world = await (await vite.ssrLoadModule('/src/world/data.js')).loadWorldData();
  if (['hel', 'riga'].includes(folder)) (await vite.ssrLoadModule('/src/world/hel/quays.js')).quaysWorld(world);

  const sv = join(DATA, 'sv'), once = new Set();
  const roads = world.vectors.roads.concat(existsSync(sv) ? readdirSync(sv).filter((f) => f.endsWith('.json')).flatMap((f) => JSON.parse(readFileSync(join(sv, f), 'utf8')).roads || []) : [])
    .filter((r) => r.pts.length > 1 && r.w >= 3 && !(r.e < 0) && !['Rada', 'Kergliiklustee', 'Raudtee'].includes(r.type))
    .filter((r) => { const k = [r.w, ...r.pts[0], ...r.pts.at(-1)].join(); return !once.has(k) && once.add(k); });              // (a street of two squares stands in both their lists)
  const known = new Map(), square = (x, z) => { const k = `${Math.floor((x + 800) / 640)}_${Math.floor((z + 800) / 640)}`; if (!known.has(k)) known.set(k, existsSync(join(DATA, `sec/${k}.kvs`))); return known.get(k); };
  // (the map's last two metres have nothing to go on to: no square there, or an empty one, its heights all nought)
  const corners = [[-2, -2], [2, -2], [-2, 2], [2, 2]], onMap = (x, z) => corners.every(([a, b]) => square(x + a, z + b)), empty = (x, z) => corners.some(([a, b]) => world.rawAt(x + a, z + b) === 0);
  return { world, roads, onMap, empty, load: (f) => vite.ssrLoadModule(f) };
}
