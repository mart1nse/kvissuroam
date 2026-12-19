// Rapla's kart track: its track limits (Martin, 14 Dec 2026: "is it possible to make the 2s penalty be that all four
// wheels of that specific part are over the white line? lets have like 20cm that you can beyond the white line. and then
// if more far than more seconds"; src/race/raplalimits.js). Drives made-up paths through the lap timer (race.js, as
// tools/audru-cuts-test.mjs does) and reads each lap's penalty seconds, and runs the same paths through the server's count
// (penIn with its 0.4 m leeway, at the replay's 10 a second), which may never be more than the page's.
// Needs the dev server (npx vite --port 5198) and Playwright. Usage: node tools/rapla-limits-test.mjs [port=5198]
import { createRequire } from 'module';
import fs from 'fs';
import { raplaLimits, dimsOf, FREE, STEP } from '../src/race/raplalimits.js';
import { driftScorer } from '../src/race/driftscore.js';

const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
const port = (process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/rapla.json', import.meta.url)));
const P = LAP.pts, HW = LAP.hw, N = P.length;
const SPEC = { wheelbase: 2.665, cgFront: 0.47, track: 1.428 }, H = SPEC.track / 2;       // (the 190E's)
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; };
const yawAt = (i) => { const k = ((i % N) + N) % N, a = P[(k + N - 1) % N], b = P[(k + 1) % N]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); };
// the car along the lap from a to b in 1 m steps, pointing along it, f(i) metres to the right of the lap's middle
function along(a, b, f = 0) {
  const out = [], g = typeof f === 'function' ? f : () => f;
  const at = (i) => { const k = ((i % N) + N) % N, [nx, nz] = nrm(k), m = g(i); return [P[k][0] + nx * m, P[k][1] + nz * m]; };
  for (let i = a; i < b; i++) { const p = at(i), q = at(i + 1); for (let d = 0; d < 1; d += 0.5) out.push([p[0] + (q[0] - p[0]) * d, p[1] + (q[1] - p[1]) * d, yawAt(i)]); }
  return out;
}
// the car's innermost wheel m metres past side s's white line (1 right, -1 left)
const out = (a, b, s, m) => along(a, b, (i) => s * (HW[((i % N) + N) % N] + H + m));
// the car's innermost wheel m metres past a blue line (raplarelax.js) along the lap's right from a to b: out along each
// point's right until the limits say it is past by m
const relaxOut = (a, b, m) => along(a, b, (i) => { const k = ((i % N) + N) % N, [nx, nz] = nrm(k); let d = HW[k]; while (d < 40) { const v = L.least(P[k][0] + nx * d, P[k][1] + nz * d, yawAt(k), dimsOf(SPEC)); if (v !== null && v >= m) break; d += 0.05; } return d; });
const lap = (...parts) => [...along(N - 20, N), ...parts.flat(), ...along(0, 30)];
const L = raplaLimits(LAP), part = (i) => L.part(i);
// (two lap points in the middle of two different parts)
const A = 110, B = 205;
if (part(A) === part(B) || part(A) !== part(A + 12) || part(B) !== part(B + 12)) throw new Error(`the test's places are not in two parts: ${L.starts}`);

const cases = [
  { name: 'clean lap on the middle', path: lap(along(0, N)), pen: 0 },
  { name: 'two wheels over the left line, two on the track', path: lap(along(0, A), along(A, A + 12, (i) => -HW[i]), along(A + 12, N)), pen: 0 },
  { name: 'all four 0.1 m past the left line (free to 0.2 m)', path: lap(along(0, A), out(A, A + 12, -1, 0.1), along(A + 12, N)), pen: 0 },
  { name: 'all four 0.5 m past the left line', path: lap(along(0, A), out(A, A + 12, -1, 0.5), along(A + 12, N)), pen: 2 },
  { name: 'all four 0.5 m past the right line', path: lap(along(0, A), out(A, A + 12, 1, 0.5), along(A + 12, N)), pen: 2 },
  { name: 'all four 2 m past the left line', path: lap(along(0, A), out(A, A + 12, -1, 2), along(A + 12, N)), pen: 5 },
  { name: '0.5 m, then 2 m past in the same part (+2 s, then 3 s more)', path: lap(along(0, A), out(A, A + 5, -1, 0.5), out(A + 5, A + 12, -1, 2), along(A + 12, N)), pen: 5 },
  { name: '2 m, then 0.5 m past in the same part (the bigger, once)', path: lap(along(0, A), out(A, A + 5, -1, 2), out(A + 5, A + 12, -1, 0.5), along(A + 12, N)), pen: 5 },
  { name: 'out twice in the same part (once a lap)', path: lap(along(0, A), out(A, A + 4, -1, 0.5), along(A + 4, A + 8), out(A + 8, A + 12, 1, 0.5), along(A + 12, N)), pen: 2 },
  { name: 'out in two parts', path: lap(along(0, A), out(A, A + 12, -1, 0.5), along(A + 12, B), out(B, B + 12, 1, 2), along(B + 12, N)), pen: 7 },
  { name: 'all four past the right line by the first bend (open until 18 Dec)', path: lap(along(0, 8), out(8, 25, 1, 1), along(25, N)), pen: 2 },
  // (Martin, 18 Dec 2026: "make sure i cant go over the line on the other side of the tire barrier": the pit lane beside
  // the grid, 6 to 9 m past the right line, from the pit entry to the line: two parts of the lap, the last bend's and the start's)
  { name: 'through the pit lane beside the grid, past the wrapped bundles', path: lap(along(0, N - 25), out(N - 25, N - 2, 1, 6), along(N - 2, N)), pen: 10 },
  // (Martin, 19 Dec 2026, his blue lines on the map: "relax the outer track limits based on these blue lines";
  // src/race/raplarelax.js: outside the bend after the start, lap points 20 to 60 on the right, out to some 15 m)
  { name: 'inside a blue line: 6 m past the white line outside the first bends', path: lap(along(0, 30), out(30, 50, 1, 6), along(50, N)), pen: 0 },
  { name: 'past a blue line: 0.6 m outside the one round the top left hairpin (lap points 291 to 325, the right)', path: lap(along(0, 300), relaxOut(300, 316, 0.6), along(316, N)), pen: 2 },
  { name: 'sideways across the left line: its tail out, its nose on the track', path: lap(along(0, A), along(A, A + 12, (i) => -HW[i] - 0.5).map(([x, z, y]) => [x, z, y + 1.4]), along(A + 12, N)), pen: 0 },
];

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fail = 0;
const ok = (c, msg) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}`); if (!c) fail++; };
const page = await b.newPage({ viewport: { width: 640, height: 360 } });
const errs = []; page.on('pageerror', (e) => errs.push(e.message));
await page.goto(`http://localhost:${port}/?rapla=1&city=rapla&q=low`, { timeout: 240000 });
await page.waitForFunction(() => window.__game?.race?.() && __game.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
await page.evaluate(() => { const r = __game.race(); window.__lapUpdate = r.update; r.update = () => {}; });
for (const c of cases) {
  const res = await page.evaluate(([path, spec]) => {
    const r = __game.race(), n0 = r.laps.length;
    let time = 1000;
    const toasts = [];
    r.cancel('', false);
    for (const [x, z, yaw] of path) {
      time += 0.033;
      __lapUpdate.call(r, { x, z, yaw, time, vx: 30, spec }, 'w201', '190E');
      const t = document.querySelector('#toast')?.textContent; if (t && /LIMITS/.test(t) && toasts[toasts.length - 1] !== t) toasts.push(t);
    }
    const l = r.laps.length > n0 ? r.laps[r.laps.length - 1] : null;
    return { lap: !!l, pen: l?.pen || 0, toasts, msg: document.querySelector('#lapmsg')?.textContent };
  }, [c.path, SPEC]);
  // (the server: every third of the path's 0.033 s steps is its 10 a second)
  const k3 = c.path.filter((_, k) => k % 3 === 0);
  const srv = L.penIn(k3.map((q) => q[0]), k3.map((q) => q[1]), k3.map((q) => q[2]), dimsOf(SPEC), 0.4);
  const exact = L.penIn(c.path.map((q) => q[0]), c.path.map((q) => q[1]), c.path.map((q) => q[2]), dimsOf(SPEC), 0);
  ok(res.lap && res.pen === c.pen && srv <= res.pen && exact === c.pen, `${c.name}: ${res.lap ? `lap, +${res.pen} s` : `no lap · ${res.msg}`} (the same drive counted whole ${exact} s, the server with its leeway ${srv} s)${res.toasts.length ? ' · ' + res.toasts.join(', ') : ''}`);
}
// ---- the lap's drift score stops at the same line (Martin: "perhaps the drift will stop only also then reaching this
// treshold?"): a slide at 30 degrees and 54 km/h, the car's middle m metres past the left line
const slide = (m) => {
  const sc = driftScorer(LAP), pts = along(340, 370, (i) => -HW[((i % N) + N) % N] - m).filter((_, k) => k % 3 === 0);
  for (const [x, z, yaw] of pts) sc.step(x, z, yaw + 30 * Math.PI / 180, dimsOf(SPEC));
  return sc.points;
};
const s0 = slide(0), s1 = slide(1.2), s2 = slide(2);
ok(s0 > 0 && s1 > 0 && s2 === 0, `a slide scores with a wheel still within 0.2 m of the line and not with all four past it: its middle on the line ${s0}, 1.2 m past ${s1}, 2 m past ${s2}`);
ok(FREE === 0.2 && STEP === 1, `free to ${FREE} m, +5 s from ${FREE + STEP} m`);
ok(L.starts.length >= 8 && L.starts.length <= 31, `the lap's parts: ${L.starts.length} (begin at lap points ${L.starts.join(', ')})`);
ok(!errs.length, `no page errors${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
await b.close();
console.log(fail ? `${fail} FAILED` : 'all passed');
process.exit(fail ? 1 : 0);
