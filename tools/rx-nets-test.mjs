// The Audru rallycross's orange barrier nets on wooden stakes (Pärnu, ?audru=1; Martin 9 Dec 2026: "find a few very
// logcial places where to add a few strips of this orange rollabel "fencing" net. wooden sticks (do not have to be
// perfectly veritcal and on same heightds) and the net in between"), in the real game (src/world/prn/rxnets.js):
//  - where they stand: off the course, away from the circuit's road, the tyre walls and the spawn;
//  - the stakes leaning a few degrees each, the net tied at uneven heights;
//  - a car running square into a span pushes it over (its stakes most of the way down, the net lying), losing little
//    speed; a car driving along beside it touches nothing;
//  - put somewhere, all stand again.
//   PORT=5198 node tools/rx-nets-test.mjs        (vite dev server, Playwright)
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
await p.click('[data-act="track-rx"]');
await p.waitForFunction(() => __game.rxPlace()?.info().done, null, { timeout: 120000 }).catch(() => {});
const info = await p.evaluate(() => __game.rxPlace().info());
check(info.done && info.nets >= 30 && info.nets <= 70, 'nets built', `${info.nets} spans`);

// where they stand, and how
const where = await p.evaluate(async () => {
  const R = await import('/src/race/rxrules.js'), N = __game.rxPlace().netList, RX = (await import('/src/race/audrurx.json')).default;
  const LAP = (await import('/src/race/audru.json')).default, { HOME } = await import('/src/world/prn/audruhome.js');
  let course = 99, circuit = 99, wall = 99, home = 999, tilt = 0;
  const tops = [], lens = [];
  for (const s of N.stakeList) {
    course = Math.min(course, R.where(s.x, s.z).out);
    for (let i = 0; i < LAP.pts.length; i++) circuit = Math.min(circuit, Math.hypot(LAP.pts[i][0] - s.x, LAP.pts[i][1] - s.z) - LAP.hw[i]);
    for (const w of RX.walls) for (const q of w.pts) wall = Math.min(wall, Math.hypot(q[0] - s.x, q[1] - s.z));
    home = Math.min(home, Math.hypot(s.x - HOME.x, s.z - HOME.z));
    tilt = Math.max(tilt, (Math.acos(s.up.y) * 180) / Math.PI);
    tops.push(s.top); lens.push(s.len);
  }
  const spread = (a) => Math.max(...a) - Math.min(...a);
  return { course, circuit, wall, home, tilt, tops: spread(tops), lens: spread(lens) };
});
check(where.course > 3, 'off the course', `${where.course.toFixed(1)} m past a border at the nearest`);
check(where.circuit > 5, "away from the circuit's road", `${where.circuit.toFixed(1)} m`);
check(where.wall > 5 && where.home > 30, 'away from the tyre walls and the spawn', `${where.wall.toFixed(1)} m, ${where.home.toFixed(0)} m`);
check(where.tilt > 4 && where.tilt < 12, 'stakes leaning a few degrees each', `up to ${where.tilt.toFixed(1)}°`);
check(where.tops > 0.04 && where.lens > 0.15, 'not all the same height', `net ties ${where.tops.toFixed(2)} m apart, stakes ${where.lens.toFixed(2)} m`);

// a drive: from 12 m out, square into span k (along: 4 m beside it, parallel), at kmh
const drive = (k, along = false, kmh = 40, none = false) => p.evaluate(([k, along, kmh, none]) => {
  const g = __game, car = g.car, P = g.rxPlace(), N = P.netList, sp = N.spanList[k], a = N.stakeList[sp.a];
  const mx = a.x + sp.tx * sp.l / 2, mz = a.z + sp.tz * sp.l / 2;
  let x0, z0, dx, dz;
  if (along) { x0 = mx - sp.tx * 12 + sp.nx * 4; z0 = mz - sp.tz * 12 + sp.nz * 4; dx = sp.tx; dz = sp.tz; }
  else { x0 = mx - sp.nx * 12; z0 = mz - sp.nz * 12; dx = sp.nx; dz = sp.nz; }
  g.place({ x: x0, z: z0, yaw: Math.atan2(dx, -dz) });
  for (let t = 0; t < 20; t++) { g.sim(1 / 60, {}); P.ridges(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  const v0 = car.vx, h0 = car.netHit || 0;
  let keep = 0;
  for (let t = 0; t < 120; t++) {
    g.sim(1 / 60, {}); if (!none) P.ridges(car, 1 / 60);
    if (t === 100) keep = Math.hypot(car.vx, car.vy) / v0;
  }
  // (the fallen span: its stakes' lean, its net's middle above the ground)
  const pos = N.net.geometry.attributes.position, o = k * 7 * 2 + 3 * 2 + 1;
  const mid = pos.getY(o) - g.world.heightAt(pos.getX(o), pos.getZ(o));
  const lean = Math.min(...[sp.a, sp.b].map((i) => (Math.acos(N.stakeList[i].up.y) * 180) / Math.PI));
  return { hit: (car.netHit || 0) - h0, down: sp.down, knocked: N.knocked, lean, mid, keep };
}, [k, along, kmh, none]);

const n = info.nets, hits = [];
for (const k of [1, Math.floor(n * 0.3), Math.floor(n * 0.55), n - 3]) {
  const r = await drive(k), z = await drive(k, false, 40, true);
  hits.push({ k, ...r, keep: r.keep / (z.keep || 1) });
  await p.evaluate(async () => { const R = await import('/src/race/rxrules.js'); __game.place(R.spawnPose()); });
}
check(hits.every((r) => r.down && r.hit >= 1 && r.knocked <= 3), 'run into: pushed over (that span, a neighbour at most)', hits.map((r) => `${r.k}:${r.hit}/${r.knocked}`).join(' '));
check(hits.every((r) => r.lean > 50), 'its stakes most of the way down', hits.map((r) => `${r.lean.toFixed(0)}°`).join(' '));
check(hits.every((r) => r.mid < 0.5), 'its net lying low', hits.map((r) => `${r.mid.toFixed(2)} m`).join(' '));
check(hits.every((r) => r.keep > 0.95), 'little speed lost', hits.map((r) => r.keep.toFixed(3)).join(' '));
const by = await drive(Math.floor(n * 0.55), true);
check(by.knocked === 0 && by.hit === 0, 'driving along beside it: touches nothing', JSON.stringify(by));

// put somewhere: all stand again
await drive(2);
const after = await p.evaluate(async () => {
  const g = __game, R = await import('/src/race/rxrules.js'), N = g.rxPlace().netList;
  const before = N.knocked; g.place(R.spawnPose());
  return { before, after: N.knocked, leaning: N.stakeList.filter((s) => s.up.y < 0.97).length };
});
check(after.before > 0 && after.after === 0 && after.leaning === 0, 'put somewhere: all stand again', JSON.stringify(after));
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
