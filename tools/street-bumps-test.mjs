// Is every street of a city even under the wheels: node tools/street-bumps-test.mjs [city=helsinki] [at=x,z[,r]] [list]
// (no dev server needed; the big cities a minute, four parts side by side; at= the streets by one spot; list= every place, the worst first)
//
// Every drivable street is walked in the game's own code as the wheels of its lanes go, a hand's breadth at a time, over the ground, the bridges and the quays (Martin, 26 Dec
// 2026: "some bumps/jumps in helsinki"; tools/bake/street_bumps.py is what mends them). A place counts where the road, against its own slope there,
//   hump   stands out or falls in by more than 8 cm within 3 m
//   step   jumps by more than 6 cm from one point to the next
//   kink   changes its slope by more than 12 % between the 4 m before and the 4 m after
// Pavements and tunnels are left out: a kerb is a kerb, and the hill over a tunnel is nobody's street (tools/hel/tunnels-test.mjs has the tubes).
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const arg = (k, d = '') => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const city = arg('city', 'helsinki'), folder = { helsinki: 'hel', riga: 'riga', hameenlinna: 'hml', parnu: 'prn', rapla: 'rpl', tallinn: 'tln', tartu: '' }[city], root = join(dirname(fileURLToPath(import.meta.url)), '..');
const DATA = process.env.OT_DATA || join(root, 'public/data', folder);          // (OT_DATA: another copy of the city's folder)
const HUMP = 0.08, STEP = 0.06, KINK = 12, D = 0.25, PARTS = 4;
const LEFT = { helsinki: 720, riga: 270, hameenlinna: 15, parnu: 45, rapla: 15, tartu: 130, tallinn: 300 };      // (what no tool can lay even: walls beside a street drawn too wide, two streets on two levels, ground by a bridge's side)

if (!arg('part') && !arg('at')) {
  const found = [];
  let km = 0;
  await Promise.all(Array.from({ length: PARTS }, (_, i) => new Promise((done, fail) => {
    const p = spawn(process.execPath, [fileURLToPath(import.meta.url), `city=${city}`, `part=${i + 1}`], { stdio: ['ignore', 'pipe', 'inherit'] });
    let out = '';
    p.stdout.on('data', (b) => { out += b; });
    p.on('close', (code) => { if (code) return fail(new Error(`part ${i + 1} stopped with ${code}`)); const a = JSON.parse(out.slice(out.indexOf('{"km"'))); km += a.km; found.push(...a.found); done(); });
  })));
  tell(found, km);
  process.exitCode = found.length > (LEFT[city] ?? Infinity) ? 1 : 0;
} else {
  const a = await walk();
  if (arg('at')) tell(a.found, a.km); else process.stdout.write(JSON.stringify(a));
  process.exit(0);
}

function tell(found, km) {
  found.sort((a, b) => b.hump / HUMP + b.kink / KINK - a.hump / HUMP - a.kink / KINK);
  const over = (k, v) => found.filter((f) => f[k] > v).length;
  console.log(`${city}: ${km.toFixed(0)} km of streets, ${found.length} places${LEFT[city] && !arg('at') ? ` (${LEFT[city]} at most)` : ''}; humps over 12 cm ${over('hump', 0.12)}, over 30 ${over('hump', 0.3)}, slopes that break by over 20 % ${over('kink', 20)}`);
  for (const f of process.argv.includes('list') || arg('at') ? found : found.slice(0, 5)) console.log(`  (${f.x}, ${f.z})  hump ${(f.hump * 100).toFixed(0)} cm  step ${(f.step * 100).toFixed(0)}  kink ${f.kink.toFixed(0)} %  ${f.name}, ${f.w} m wide`);
}

async function walk() {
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
  // each part its own columns of squares, or the streets by one spot
  const [ax, az, ar = 12] = arg('at').split(',').map(Number), part = Number(arg('part')) - 1, column = (r) => Math.floor((r.pts[r.pts.length >> 1][0] + 800) / 640) + 400;
  const by = (r) => r.pts.some((p, k) => { const q = r.pts[k + 1] || p, x = q[0] - p[0], z = q[1] - p[1], t = Math.max(0, Math.min(1, ((ax - p[0]) * x + (az - p[1]) * z) / (x * x + z * z || 1))); return Math.hypot(p[0] + x * t - ax, p[1] + z * t - az) < ar; });
  const mine = roads.filter((r) => (arg('at') ? by(r) : column(r) % PARTS === part)).sort((a, b) => column(a) - column(b) || a.pts[0][1] - b.pts[0][1]);

  const found = [];
  let km = 0;
  for (const r of mine) {
    const P = points(r.pts), n = P.length, mid = n >> 1, m = r.w > 50 ? [0] : r.w >= 11 ? [-r.w / 2 + 2, -r.w / 6, r.w / 6, r.w / 2 - 2] : r.w >= 5.5 ? [-r.w / 4, r.w / 4] : [0];
    if (n < 20) continue;
    for (let k = 0; k < n; k += 200) await world.loadAround(P[k][0], P[k][1], 60);
    await world.loadAround(P[n - 1][0], P[n - 1][1], 60);
    km += n * D / 1000;
    const bad = [];
    for (const o of m.flatMap((v) => [v - 0.75, v + 0.75])) {
      const at = (k) => [P[k][0] - P[k][3] * o, P[k][1] + P[k][2] * o], h = new Float64Array(n).fill(NaN);
      for (const way of [1, -1]) for (let k = mid, y = world.topAt(...at(mid), r.e || 0); k >= 0 && k < n; k += way) {
        const [x, z] = at(k);
        if (!onMap(x, z) || !world.ready(x, z) || empty(x, z)) break;
        const v = world.groundAt(x, z, y + 0.4);
        if (v === v) h[k] = y = v;
      }
      for (let k = 8; k < n - 8; k++) {
        const slope = (h[k + 8] - h[k - 8]) / (16 * D), step = Math.abs(h[k + 1] - h[k] - slope * D), hump = Math.abs(h[k] - (h[k - 6] + h[k + 6]) / 2);
        const kink = k >= 16 && k < n - 16 ? Math.abs((h[k + 16] - h[k + 1]) - (h[k - 1] - h[k - 16])) / (15 * D) * 100 : 0;
        if (step > STEP || hump > HUMP || kink > KINK) bad.push({ x: at(k)[0], z: at(k)[1], hump, step, kink: kink || 0 });
      }
    }
    // one place each 8 m of a street
    while (bad.length) {
      const a = bad.reduce((p, q) => (q.hump / HUMP + q.kink / KINK > p.hump / HUMP + p.kink / KINK ? q : p)), near = (q) => Math.hypot(q.x - a.x, q.z - a.z) < 8;
      found.push({ ...a, x: Math.round(a.x), z: Math.round(a.z), step: Math.max(...bad.filter(near).map((q) => q.step || 0)), name: r.name || r.type, w: r.w });
      bad.splice(0, bad.length, ...bad.filter((q) => !near(q)));
    }
  }
  return { km, found };
}

// points D m apart along a line, each with the way it goes there, evened over 6 m
function points(pts) {
  const o = [];
  for (let i = 1, rest = 0; i < pts.length; i++) {
    const [a, b] = [pts[i - 1], pts[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (l < 1e-6) continue;
    let s = rest;
    for (; s < l; s += D) o.push([a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l, (b[0] - a[0]) / l, (b[1] - a[1]) / l]);
    rest = s - l;
  }
  const x = [0], z = [0];
  for (const p of o) { x.push(x.at(-1) + p[2]); z.push(z.at(-1) + p[3]); }
  o.forEach((p, i) => { const a = Math.max(0, i - 12), b = Math.min(o.length, i + 13), l = Math.hypot(x[b] - x[a], z[b] - z[a]) || 1; p[2] = (x[b] - x[a]) / l; p[3] = (z[b] - z[a]) / l; });
  return o;
}
