// The Audru rallycross's cut markers (Pärnu, ?audru=1; Martin 9 Dec 2026: the long charcoal LINNARING ridges along each
// bend's +2 s line, fewer away from the apex; "if i brush them, then are pushed to the side. perhaps in some occasions
// (some higgher angles or some random less than 50%) also i could drive over them with a small felt bump"), in the real
// game (src/race/rxridges.js):
//  - where they stand: on the +2 s line, none on the course, the start corridor or near the circuit's road, closer
//    together at a bend's apex than at its ends;
//  - a car crossing them: driven over less than half the time, more often the squarer it crosses, with a small bump
//    felt (the body rocked up) and little speed lost; otherwise pushed aside, coming to rest near by;
//  - put somewhere, they all stand again.
//   PORT=5198 node tools/rx-ridges-test.mjs        (vite dev server, Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5173}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
await p.evaluate(async () => { if (__game.car.spec.id !== 'focus') await __game.setCar?.('focus'); }).catch(() => {});
await p.click('[data-act="track-rx"]');
await p.waitForFunction(() => __game.rxPlace()?.info().done, null, { timeout: 120000 }).catch(() => {});
const info = await p.evaluate(() => __game.rxPlace().info());
check(info.done && info.ridges > 80, 'ridges built', `${info.ridges}`);

// where they stand
const where = await p.evaluate(async () => {
  const R = await import('/src/race/rxrules.js'), L = __game.rxPlace().ridgeList;
  const { HOME } = await import('/src/world/prn/audruhome.js');
  let onCourse = 0, corridor = 0, offLine = 0, home = 0;
  for (const c of L.spots) {
    const w = R.where(c.x, c.z);
    if (w.out < 1) onCourse++;
    if (R.inCorridor(c.x, c.z)) corridor++;
    if (Math.hypot(c.x - HOME.x, c.z - HOME.z) < 20) home++;
    // (its middle on its bend's +2 s line: the border + CUT_FREE + SHIFT, within 0.3 m)
    const want = R.CUT_FREE + R.SHIFT[w.i];
    if (R.BEND[w.i] && Math.abs(w.out - want) > 0.3) offLine++;
  }
  // gaps along each bend's row: the smallest and the largest (next ridges within 7 m)
  let lo = 99, hi = 0;
  for (const c of L.spots) { let d = 99; for (const o of L.spots) if (o !== c) d = Math.min(d, Math.hypot(o.x - c.x, o.z - c.z)); if (d < 7) { lo = Math.min(lo, d); hi = Math.max(hi, d); } }
  return { onCourse, corridor, offLine, home, lo, hi, n: L.spots.length };
});
check(where.onCourse === 0 && where.corridor === 0, 'none on the course or the start corridor', JSON.stringify(where));
check(where.home === 0, 'none by the spawn (Martin 9 Dec: the ones on its apron and the bend over point 0 drawn straight across the island)', `${where.home}`);
check(where.offLine <= where.n * 0.1, 'on the +2 s line', `${where.offLine} of ${where.n} off it`);
check(where.lo > 1.9 && where.lo < 2.6 && where.hi > 4.5, 'closer at the apex than at the ends', `${where.lo.toFixed(2)} to ${where.hi.toFixed(2)} m apart`);

// crossings: coasting at 50 km/h across a ridge, ang degrees from along it
const cross = (k, ang, kmh = 50, none = false) => p.evaluate(async ([k, ang, kmh, none]) => {
  const g = __game, car = g.car, P = g.rxPlace(), L = P.ridgeList, c = L.spots[k];
  const a = c.yaw + (ang * Math.PI) / 180, dx = Math.sin(a), dz = Math.cos(a);
  // (from the side the course is on, so it runs out over the grass)
  const x0 = c.x - dx * 7, z0 = c.z - dz * 7;
  g.place({ x: x0, z: z0, yaw: Math.atan2(dx, -dz) });
  for (let t = 0; t < 20; t++) { g.sim(1 / 60, {}); P.ridges(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  const b0 = car.ridgeBump || 0, v0 = car.vx;
  let up = 0, vMin = 99, i0 = -1;
  for (let t = 0; t < 240; t++) {
    g.sim(1 / 60, {}); if (!none || t > 60) P.ridges(car, 1 / 60);
    if (i0 < 0 && (car.ridgeBump || 0) > b0) i0 = t;
    if (t < 50) vMin = Math.min(vMin, Math.hypot(car.vx, car.vy));
    up = Math.max(up, car.vyUp || 0);
  }
  const moved = Math.hypot(c.p.x - c.x, c.p.z - c.z);
  return { over: (car.ridgeBump || 0) - b0, down: c.down, sleep: c.sleep, moved, up, keep: vMin / v0, knocked: L.knocked };
}, [k, ang, kmh, none]);
const n = where.n, res = { square: [], slant: [] };
for (let t = 0; t < 48; t++) {
  const k = (t * 37) % n, square = t % 2 === 0;
  const r = await cross(k, square ? 80 + (t % 5) * 2 : 25 + (t % 5) * 3);
  res[square ? 'square' : 'slant'].push(r);
  if (process.env.DEBUG && (r.keep < 0.95 || !r.sleep)) console.log('  ', k, square, JSON.stringify(r));
}
const share = (a) => a.filter((r) => r.over > 0 && !r.down).length / a.length;
const all = [...res.square, ...res.slant], met = all.filter((r) => r.over > 0 || r.down);
check(met.length >= all.length * 0.9, 'a car crossing one meets it', `${met.length} of ${all.length}`);
check(share(all) > 0.1 && share(all) < 0.5, 'driven over less than half the time', `${(share(all) * 100).toFixed(0)} %`);
check(share(res.square) > share(res.slant), 'driven over more often crossing square than at a slant', `${(share(res.square) * 100).toFixed(0)} % / ${(share(res.slant) * 100).toFixed(0)} %`);
const overs = all.filter((r) => r.over > 0 && !r.down), pushed = all.filter((r) => r.down);
check(overs.every((r) => r.over >= 2 && r.up > 0.2), 'driven over: a bump front and rear, the body thrown up a little', overs.map((r) => `${r.over}/${r.up.toFixed(2)}`).join(' '));
check(overs.every((r) => r.moved < 0.6), 'driven over: the ridge stays, only nudged', `most ${Math.max(0, ...overs.map((r) => r.moved)).toFixed(2)} m`);
check(pushed.every((r) => r.moved > 0.5 && r.moved < 25), 'pushed aside: moved, lands near by', pushed.map((r) => r.moved.toFixed(1)).join(' '));
check(pushed.every((r) => r.sleep), 'pushed aside: comes to rest', `${pushed.filter((r) => !r.sleep).length} still moving`);
// (the speed the car has 50 frames on beside the same drive with nothing in the way: grass slows a coasting car anyway)
const loss = [];
for (const t of [0, 2, 4, 6, 8, 10]) { const k = (t * 37) % n, ang = 80 + (t % 5) * 2, a = await cross(k, ang), z = await cross(k, ang, 50, true); loss.push(a.keep / z.keep); }
check(loss.every((r) => r > 0.96), 'little speed lost', loss.map((r) => r.toFixed(3)).join(' '));
// put somewhere: all stand again
for (let t = 0; t < 6 && !(await p.evaluate(() => __game.rxPlace().info().knocked)); t++) await cross(t * 11, 30);
const after = await p.evaluate(async () => { const g = __game, R = await import('/src/race/rxrules.js'); const before = g.rxPlace().info().knocked; g.place(R.spawnPose()); return { before, after: g.rxPlace().info().knocked, moved: g.rxPlace().ridgeList.spots.filter((c) => Math.hypot(c.p.x - c.x, c.p.z - c.z) > 0.01).length }; });
check(after.before > 0 && after.after === 0 && after.moved === 0, 'put somewhere: all stand again', JSON.stringify(after));
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
