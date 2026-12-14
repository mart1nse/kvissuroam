// What each wheel feels at the edge of Rapla's kart track (Martin, 14 Dec 2026: "if you couod make it exact indeed on the
// edge of the track"; src/race/trackedge.js, wrapped round the map's answer in src/world/rpl/kart.js). The map's grid of
// surfaces is 1 m squares and kept a margin past each white line: a wheel found grass anywhere from the line to 1.3 m past
// it. On a Rapla page, across the track at every point of the lap and on both sides:
//  - between the lines nothing but tarmac;
//  - where there is no kerb, grass from the painted line's outer side (0.15 m past the lap's edge), within 3 cm;
//  - where there is a kerb, tarmac to the kerb's far side and grass from there, within 5 cm;
//  - no tarmac left behind that grass out to 3.5 m;
//  - not judged: the right side where the pit lane and the paddock join (lap points 475 to 36, the map's own answer
//    there) and the two lap points at each end of a kerb;
// (grass, or the SUPERMOTO lap's gravel where it leaves the hairpin's outside and comes back to its inside, 14 Dec 2026:
// src/world/rpl/supermoto.js; the tarmac's edge is the same there)
// and what a read of the ground costs now. The grid's own figures (as it was) are printed beside.
// Ends with exit code 1 when one does not hold.
//   node tools/rapla-edge-test.mjs [port=5198]        (vite dev server; Playwright)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const here = (p) => new URL(p, import.meta.url);
const LAP = JSON.parse(readFileSync(here('../src/race/rapla.json'))), KERBS = JSON.parse(readFileSync(here('../src/world/rpl/kerbs.json')));
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
const errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&q=low&rapla=1&city=rapla`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
// (the track's map squares are in once the ground under the car is the map's own)
await p.waitForFunction(() => { const w = __game.world; return typeof w.surfaceAt.map === 'function' && w.surfaceAt.map(__game.car.x, __game.car.z) === 1; }, null, { timeout: 120000 });
await p.waitForTimeout(8000);
const r = await p.evaluate(({ P, HW, runs, KEEP }) => {
  const w = __game.world, N = P.length, wrap = (i) => ((i % N) + N) % N;
  const NR = P.map((q, i) => { const a = P[wrap(i - 1)], c = P[wrap(i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [-(c[1] - a[1]) / l, (c[0] - a[0]) / l]; });
  const at = (i, lat) => [P[i][0] + NR[i][0] * lat, P[i][1] + NR[i][1] * lat];
  // each side's kerb at each lap point: how far past the line it ends, 0 for none, -1 at a kerb's ends
  const kerb = { 1: new Float32Array(N), '-1': new Float32Array(N) };
  for (const [s, ...kn] of runs) {
    const from = kn[0][0], to = kn[kn.length - 1][0];
    for (let i = Math.floor(from) - 1; i <= Math.ceil(to) + 1; i++) {
      if (i < from + 0.5 || i > to - 0.5) { kerb[s][wrap(i)] = -1; continue; }
      let k = 0;
      while (k + 2 < kn.length && i > kn[k + 1][0]) k++;
      const f = Math.min(1, Math.max(0, (i - kn[k][0]) / (kn[k + 1][0] - kn[k][0])));
      kerb[s][wrap(i)] = kn[k][2] + (kn[k + 1][2] - kn[k][2]) * f;
    }
  }
  const now = (x, z) => w.surfaceAt(x, z), map = w.surfaceAt.map;
  const first = (fn, i, s) => { for (let e = -1; e <= 5.001; e += 0.01) { const [x, z] = at(i, s * (HW[i] + e)), c = fn(x, z); if (c === 0 || c === 2) return +e.toFixed(2); } return 9; };
  const rows = [];
  let inside = 0, behind = 0;
  for (const s of [1, -1]) for (let i = 0; i < N; i++) {
    const keep = s === 1 && (i >= KEEP[0] || i < KEEP[1]), g = first(now, i, s);
    rows.push([s, i, g, first(map, i, s), kerb[s][i], keep ? 1 : 0]);
    for (let e = -HW[i] * 2 + 0.2; e < 0; e += 0.1) { const [x, z] = at(i, s * (HW[i] + e)); if (now(x, z) !== 1) inside++; }
    if (!keep && kerb[s][i] >= 0) for (let e = Math.max(g, 0.2) + 0.05; e < 3.5; e += 0.05) { const [x, z] = at(i, s * (HW[i] + e)); if (now(x, z) === 1) { behind++; break; } }
  }
  const time = (fn, pts) => { const t0 = performance.now(); let a = 0; for (let k = 0; k < 40; k++) for (const q of pts) a += fn(q[0], q[1], 0.5); return (performance.now() - t0) / (40 * pts.length) * 1000 + a * 0; };
  const mid = P.map((q, i) => at(i, 0.5)), rim = P.map((q, i) => at(i, HW[i] + 0.4));
  const full = (x, z, y) => w.surfaceAt(x, z, y);
  return { rows, inside, behind, us: { mid: time(full, mid), rim: time(full, rim), midMap: time(map, mid), rimMap: time(map, rim) }, wheelGround: w.wheelGround };
}, { P: LAP.pts, HW: LAP.hw, runs: KERBS.runs, KEEP: [475, 36] });
await b.close();

const span = (a) => { const v = a.slice().sort((x, y) => x - y); return v.length ? `${v[0].toFixed(2)} to ${v[v.length - 1].toFixed(2)} m, half of them under ${v[Math.floor(v.length / 2)].toFixed(2)}` : 'none'; };
const plain = r.rows.filter((q) => q[4] === 0 && !q[5]), kerbed = r.rows.filter((q) => q[4] > 0 && !q[5]);
console.log(`no kerb (${plain.length} places): grass begins ${span(plain.map((q) => q[2]))} past the line; by the grid ${span(plain.map((q) => q[3]))}`);
console.log(`kerb (${kerbed.length} places): grass begins ${span(kerbed.map((q) => q[2] - q[4]))} past the kerb's far side; by the grid ${span(kerbed.map((q) => q[3] - q[4]))}`);
console.log(`a read of the ground: ${r.us.mid.toFixed(2)} microseconds in the track's middle, ${r.us.rim.toFixed(2)} at its edge (the grid alone ${r.us.midMap.toFixed(2)} and ${r.us.rimMap.toFixed(2)})`);
check('each wheel reads its own ground in Rapla', r.wheelGround === true);
check('between the lines nothing but tarmac', r.inside === 0, `${r.inside} places`);
// (the hairpin's inside at lap points 448 to 452 is the tarmac apron at the supermoto bridge's foot: tarmac runs on there)
const offPlain = plain.filter((q) => Math.abs(q[2] - 0.15) > 0.03 && !(q[0] < 0 && q[1] >= 448 && q[1] <= 452));
check('no kerb: grass from 0.15 m past the line, within 3 cm', offPlain.length === 0, offPlain.slice(0, 6).map((q) => `${q[0] > 0 ? 'R' : 'L'} ${q[1]}: ${q[2]}`).join(', '));
const offKerb = kerbed.filter((q) => Math.abs(q[2] - q[4]) > 0.05);
check('kerb: grass from its far side, within 5 cm', offKerb.length === 0, offKerb.slice(0, 6).map((q) => `${q[0] > 0 ? 'R' : 'L'} ${q[1]}: ${q[2]} for ${q[4].toFixed(2)}`).join(', '));
check('no tarmac left behind the grass out to 3.5 m', r.behind === 0, `${r.behind} places`);
check('a read at the edge under 3 microseconds', r.us.rim < 3, r.us.rim.toFixed(2));
check('no page errors', errs.length === 0, errs.slice(0, 2).join(' | '));
if (bad) { console.error(`\n${bad} not as it should be`); process.exit(1); }
console.log('\nall as it should be');
