// The Audru circuit's corner cuts and cones (Martin, 6 Dec 2026: "let the cones on the track fly away. add cutting penalty
// when going more than 2m inside the apex with center of car" (1 m since that morning: "reduce the inside apex cutting by 1m"). "also check for cutting options and make sure not possible").
// Drives made-up paths through the lap timer (race.js, as tools/shortcut-test.mjs does) and reads each lap's penalty
// seconds (src/race/audrucuts.js), runs the same paths through the server's count (cutPenIn with its 0.4 m leeway, at the
// replay's 10 a second), and drives a car through a row of cones at a link road's mouth to see them fly.
// The full search for short cuts is tools/race/audru-cut-audit.mjs (no page needed).
// Needs the dev server (npx vite --port 5198) and Playwright. Usage: node tools/audru-cuts-test.mjs [port=5198]
import { createRequire } from 'module';
import fs from 'fs';
import { audruCuts } from '../src/race/audrucuts.js';

const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
const port = (process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/audru.json', import.meta.url)));
const DRESS = JSON.parse(fs.readFileSync(new URL('../src/world/prn/audru-dress.json', import.meta.url)));
const P = LAP.pts, HW = LAP.hw, N = P.length;
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };
// a spot at lap point i, m metres to the side (positive: the lap's left, as audru.js counts it)
const side = (i, m) => { const k = ((i % N) + N) % N, [nx, nz] = nrm(k); return [P[k][0] + nx * m, P[k][1] + nz * m]; };
// along the lap from a to b, 3 m steps, f(i) metres to the side (a number: that many everywhere)
function along(a, b, f = 0) {
  const out = [], g = typeof f === 'function' ? f : () => f;
  for (let i = a; i < b; i++) {
    const p = side(i, g(i)), q = side(i + 1, g(i + 1));
    for (let d = 0; d < 1; d += 0.67) out.push([p[0] + (q[0] - p[0]) * d, p[1] + (q[1] - p[1]) * d]);
  }
  return out;
}
function straight(from, to) {
  const out = [], l = Math.hypot(to[0] - from[0], to[1] - from[1]);
  for (let d = 0; d < l; d += 3) out.push([from[0] + (to[0] - from[0]) * d / l, from[1] + (to[1] - from[1]) * d / l]);
  return out;
}
const lap = (...parts) => [...along(N - 30, N), ...parts.flat(), ...along(0, 40)];
// inside the hairpin (a left: +), the long left (+), the right hander before the spawn (-), m metres past the white line
const inside = (a, b, s, m) => along(a, b, (i) => s * (HW[((i % N) + N) % N] + m));

const cases = [
  { name: 'clean lap on the line', path: lap(along(0, N)), expect: 'lap', pen: 0 },
  { name: 'hugging the hairpin 0.8 m inside its line', path: lap(along(0, 150), inside(150, 180, 1, 0.8), along(180, N)), expect: 'lap', pen: 0 },
  { name: 'hairpin 1.3 m inside (free to 1.5 m since 6 Dec 11:44)', path: lap(along(0, 150), inside(150, 180, 1, 1.3), along(180, N)), expect: 'lap', pen: 0 },
  { name: 'hairpin 2 m inside (the +2 s metre)', path: lap(along(0, 150), inside(150, 180, 1, 2), along(180, N)), expect: 'lap', pen: 2 },
  { name: 'hairpin 2 m, then 3 m inside (+2 s, then 3 s more)', path: lap(along(0, 150), inside(150, 165, 1, 2), inside(165, 185, 1, 3), along(185, N)), expect: 'lap', pen: 5 },
  { name: 'hairpin 3 m, then 2 m inside (the bigger, once)', path: lap(along(0, 150), inside(150, 165, 1, 3), inside(165, 185, 1, 2), along(185, N)), expect: 'lap', pen: 5 },
  { name: 'hairpin apex 3 m inside', path: lap(along(0, 150), inside(150, 180, 1, 3), along(180, N)), expect: 'lap', pen: 5 },
  { name: 'hairpin cut twice (once a lap)', path: lap(along(0, 150), inside(150, 165, 1, 3), along(165, 172), inside(172, 185, 1, 3), along(185, N)), expect: 'lap', pen: 5 },
  { name: 'hairpin and long left both 3 m inside', path: lap(along(0, 150), inside(150, 180, 1, 3), along(180, 560), inside(560, 600, 1, 3), along(600, N)), expect: 'lap', pen: 10 },
  { name: 'right hander 3 m inside', path: lap(along(0, 1330), inside(1330, 1350, -1, 3), along(1350, N)), expect: 'lap', pen: 5 },
  { name: 'right hander 2 m inside', path: lap(along(0, 1330), inside(1330, 1350, -1, 2), along(1350, N)), expect: 'lap', pen: 2 },
  { name: 'wide on the outside of the long left, 6 m', path: lap(along(0, 560), inside(560, 600, -1, 6), along(600, N)), expect: 'lap', pen: 0 },
  { name: 'the long west side straight across the grass (lap 252 to 488)', path: lap(along(0, 252), straight(side(252, HW[252] + 0.9), P[488]), along(488, N)), expect: 'cut or pen' },
  { name: 'infield road from the start to the west side (lap 20 to 430)', path: lap(along(0, 20), straight(P[20], side(20, -40)), straight(side(20, -40), P[430]), along(430, N)), expect: 'cut' },
  { name: 'link road across from the south loop to the last corner (lap 730 to 1450)', path: lap(along(0, 730), straight(P[730], P[1450]), along(1450, N)), expect: 'cut' },
  // Martin's red line between the circuit and the old road on its right (lap ~1106-1154, 13.6 m out; audruredline.js, 9 Dec
  // 2026: "2s penalty for crossing this line from either side"): +2 s once a lap
  { name: 'out over the red line onto the old road and back', path: lap(along(0, 1115), along(1115, 1130, -16), along(1130, N)), expect: 'lap', pen: 2 },
  { name: 'out over the red line and back twice (once a lap)', path: lap(along(0, 1112), along(1112, 1118, -16), along(1118, 1135), along(1135, 1140, -16), along(1140, N)), expect: 'lap', pen: 2 },
  { name: 'wide to 12.5 m, short of the red line', path: lap(along(0, 1115), along(1115, 1130, -12.5), along(1130, N)), expect: 'lap', pen: 0 },
  { name: 'from the old road over the red line onto the circuit (came in from its far end)', path: lap(along(0, 1100), along(1100, 1150, -17), along(1150, N)), expect: 'lap', pen: 2 },
  { name: 'hairpin skipped through the pit exit (lap 100 to 250)', path: lap(along(0, 100), straight(P[100], P[250]), along(250, N)), expect: 'cut or pen' },
];

const server = audruCuts(LAP);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let fail = 0;
const ok = (c, msg) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}`); if (!c) fail++; };
const page = await b.newPage({ viewport: { width: 640, height: 360 } });
const errs = []; page.on('pageerror', (e) => errs.push(e.message));
await page.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); });
await page.goto(`http://localhost:${port}/?audru=1&city=parnu&q=low`, { timeout: 240000 });
await page.waitForFunction(() => window.__game?.race?.() && __game.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });

// ---- the cuts, through the lap timer
await page.evaluate(() => { const r = __game.race(); window.__lapUpdate = r.update; r.update = () => {}; });
for (const c of cases) {
  const res = await page.evaluate((path) => {
    const r = __game.race(), n0 = r.laps.length;
    let time = 1000, cut = false;
    r.cancel('', false);
    for (const [x, z] of path) {
      time += 0.1;
      __lapUpdate.call(r, { x, z, time, vx: 30 }, 'm3', 'M3');
      if (document.querySelector('#lapsplit')?.className === 'cut') { cut = true; document.querySelector('#lapsplit').className = 'hidden'; }
    }
    const l = r.laps.length > n0 ? r.laps[r.laps.length - 1] : null;
    return { lap: !!l, pen: l?.pen || 0, cut, msg: document.querySelector('#lapmsg')?.textContent };
  }, c.path);
  // (the server's count: the replay's places 10 a second, here every third of the path's 3 m steps)
  const xs = c.path.filter((_, k) => k % 3 === 0).map((q) => q[0]), zs = c.path.filter((_, k) => k % 3 === 0).map((q) => q[1]);
  const srv = server.cutPenIn(xs, zs, 0.4);
  const got = res.lap ? 'lap' : res.cut ? 'cut' : 'nothing';
  let good;
  if (c.expect === 'lap') good = res.lap && res.pen === c.pen && srv <= res.pen;
  else if (c.expect === 'cut') good = !res.lap;
  else good = !res.lap || res.pen > 0;
  ok(good, `${c.name}: ${got}${res.lap ? `, +${res.pen} s` : ''} (server counts ${srv} s)${res.lap ? '' : ` · ${res.msg}`}`);
}
await page.evaluate(() => { const r = __game.race(); r.update = __lapUpdate; r.cancel('', false); });

// ---- the cones: a car through the first row at a link road's mouth, at 20 m/s, flies them
const row = [];
for (let i = 200; i < N && !row.length; i += 2) if (DRESS.openL[i]) { let j = i; while (DRESS.openL[j + 2]) j += 2; row.push(i, j); }
const [i0, i1] = row, mid = (i0 + i1) >> 1, [cx, cz] = side(mid, HW[mid] + 0.35);
await page.evaluate(([x, z]) => __game.place({ x, z, yaw: 0 }), side(mid - 20, HW[mid] + 0.35));
await page.evaluate(() => __game.startDriving?.());
await page.waitForFunction(() => __game.audru()?.info().done, null, { timeout: 120000 });
const info0 = await page.evaluate(() => __game.audru().info());
ok(info0.cones > 50, `cones built: ${info0.cones} (row at lap ${i0}-${i1})`);
const knock = await page.evaluate(async ([line]) => {
  const c = __game.car;
  for (let j = 0; j + 1 < line.length; j++) {
    const a = line[j], b = line[j + 1];
    c.x = a[0]; c.z = a[1]; c.yaw = Math.atan2(b[0] - a[0], -(b[1] - a[1])); c.vx = 20; c.vy = 0; c.yawRate = 0; c.y = __game.world.heightAt(a[0], a[1]) + 0.4;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  }
  const k = __game.audru().info().knocked;
  // (and they come to rest, then stand again when the car is put somewhere)
  await new Promise((r) => setTimeout(r, 3000));
  const m = __game.audru().info().knocked;
  __game.place({ x: line[0][0], z: line[0][1], yaw: 0 });
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  return { k, m, after: __game.audru().info().knocked };
}, [along(mid - 12, mid + 12, (i) => HW[((i % N) + N) % N] + 0.35)]);
ok(knock.k >= 3, `driving down the row knocks cones: ${knock.k} flew`);
ok(knock.after === 0, `put back on the track: all stand again (${knock.after} down)`);
ok(!errs.length, `no page errors${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
await b.close();
console.log(fail ? `${fail} FAILED` : 'all ok');
process.exit(fail ? 1 : 0);
