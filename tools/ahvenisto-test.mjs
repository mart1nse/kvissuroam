// The Ahvenisto circuit behind ?fin=1 (Martin, 20 Dec 2026: "start building ahvenisto and hämeenlinna ... Keep the new city
// hidden under fin=1"; src/world/hml/ahvenisto.js, tools/fin). On a dev server:
//  - the key: a page with ?city=hameenlinna and no ?fin=1 is Tartu and lists four cities; with it, Hämeenlinna and five;
//  - the ground under the lap is the measured one: every station's height within 12 cm of the scan's fit, and the car set
//    down in the most tilted bend leans by that bend's tilt;
//  - the crossing: the upper road's car stands on the deck 4.6 m over the lower road's car at the same spot of the map,
//    and a car on the lower road is stopped by the abutment and not by anything up on the deck;
//  - what each wheel feels on the wooded lap: tarmac between the edges, none from 0.2 m past an edge out to 3 m;
//  - a robot's two laps in the 190E through the lap's own clock: both timed, both checkpoints, the car never over 2 m
//    past the tarmac (it is no tidy driver), never stopped, over the bridge and under it each lap; and how long the game's own code took a step.
// Ends with exit code 1 when one does not hold.
//   node tools/ahvenisto-test.mjs [port=5198] [secs=380]        (vite dev server; Playwright; about 3 minutes)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const here = (p) => new URL(p, import.meta.url);
const LAP = JSON.parse(readFileSync(here('../src/race/ahvenisto.json'))), SHAPE = JSON.parse(readFileSync(here('../src/world/hml/ahvenisto-shape.json'))), RAILS = JSON.parse(readFileSync(here('../src/world/hml/ahvenisto-rails.json')));
const PORT = arg('port', '5198');
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errs = [];
const open = async (q) => {
  const p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${PORT}/?drive&nointro&linelog=0&q=low&${q}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
  return p;
};

// ---- the key
{
  const p = await open('city=hameenlinna');
  const r = await p.evaluate(async () => { const c = await import('/src/city.js'); return { city: c.CITY, n: c.CITIES.length }; });
  check('without ?fin=1 the page is Tartu and knows four cities', r.city === 'tartu' && r.n === 4, JSON.stringify(r));
  await p.close();
}
const p = await open('fin=1&city=hameenlinna');
{
  const r = await p.evaluate(async () => { const c = await import('/src/city.js'); return { city: c.CITY, n: c.CITIES.length, data: c.DATA, api: c.api('/api/laps') }; });
  check('with ?fin=1 it is Hämeenlinna, its own map and its own room', r.city === 'hameenlinna' && r.n === 5 && /hml\/$/.test(r.data) && /city=hameenlinna/.test(r.api), JSON.stringify(r));
}
await p.waitForFunction(() => { const w = __game.world; return typeof w.surfaceAt.map === 'function' && w.ready(__game.car.x, __game.car.z) && w.ready(-400, 300) && w.ready(-135, 120) && w.ready(100, 300); }, null, { timeout: 180000 });
await p.waitForTimeout(6000);

// ---- the ground, the crossing, the edges
const g = await p.evaluate(({ P, HW, S }) => {
  const w = __game.world, N = P.length, o = {};
  const NR = S.L.map((l, i) => { const dx = S.R[i][0] - l[0], dz = S.R[i][1] - l[1], d = Math.hypot(dx, dz); return [dx / d, dz / d]; });
  // heights: the middle of every station against the measured one (the deck's top where the lap is on it)
  let worst = 0, at = -1, sum = 0;
  for (let i = 0; i < N; i++) { const d = Math.abs(w.floorAt(P[i][0], P[i][1], S.y[i] + 0.4) - S.y[i]); sum += d; if (d > worst) { worst = d; at = i; } }
  o.height = { worst: +worst.toFixed(3), at, mean: +(sum / N).toFixed(3) };
  // the most tilted station off the stadium: the car set down there
  let ti = 0; for (let i = (S.wood || [385])[0]; i < (S.wood || [0, 1312])[1]; i++) if (Math.abs(i - S.upper) > 20 && Math.abs(i - S.lower) > 20 && Math.abs(S.tilt[i]) > Math.abs(S.tilt[ti])) ti = i;
  const a = P[ti], c = P[(ti + 1) % N];
  __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
  __game.sim(2, {});
  o.tilt = { i: ti, want: +(Math.atan(Math.abs(S.tilt[ti])) * 180 / Math.PI).toFixed(2), roll: +(Math.abs(__game.car.roll) * 180 / Math.PI).toFixed(2) };
  // the crossing: a car on each road at the same spot of the map
  const U = P[S.upper], L = P[S.lower];
  const stand = (i) => { const q = P[i], n = P[(i + 1) % N]; __game.place({ x: q[0], z: q[1], yaw: Math.atan2(n[0] - q[0], -(n[1] - q[1])), y: S.y[i] + 0.5 }); __game.car.y = S.y[i] + 0.6; __game.sim(1.5, {}); return __game.car.y; };
  const yu = stand(S.upper), yl = stand(S.lower);
  o.cross = { apart: +Math.hypot(U[0] - L[0], U[1] - L[1]).toFixed(2), upper: +yu.toFixed(2), lower: +yl.toFixed(2), wantU: S.y[S.upper], wantL: S.y[S.lower] };
  // the lower road's car driven at the abutment: 6 m before the deck, steered hard to the left wall
  { const i = S.lower - 4, q = P[i], n = P[(i + 1) % N]; __game.place({ x: q[0], z: q[1], yaw: Math.atan2(n[0] - q[0], -(n[1] - q[1])) }); __game.car.y = S.y[i] + 0.4;
    let most = 0; for (let k = 0; k < 240; k++) { __game.sim(1 / 60, { up: 0.5, steer: -0.6 }); const car = __game.car; let d = 1e9, j = i; for (let m = i - 10; m < i + 30; m++) { const e = Math.hypot(car.x - P[m][0], car.z - P[m][1]); if (e < d) { d = e; j = m; } } most = Math.max(most, d - HW[j]); }
    o.wall = { past: +most.toFixed(2), y: +(__game.car.y - S.y[i]).toFixed(2) }; }
  // the access road's tunnel under the first hairpin's entry: a car driven west along it from the east mouth comes out
  // into the paddock at the road's level (nothing stops it under the deck), and the lap's car on the deck stays up there
  { const t = (w.vectors.decks || []).find((d) => d.n === 'Ahvenisto tunnel'), U = t.under;
    const a = U[0], b = U[U.length - 1];
    __game.place({ x: a[0], z: a[1], yaw: Math.atan2(U[1][0] - a[0], -(U[1][1] - a[1])) }); __game.car.y = a[2] + 0.4;
    let low = 99, k = 0, j = 1;
    for (; k < 900; k++) {
      const car = __game.car;
      if (j < U.length - 1 && Math.hypot(car.x - U[j][0], car.z - U[j][1]) < 4) j++;
      const want = Math.atan2(U[j][0] - car.x, -(U[j][1] - car.z)); let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      __game.sim(1 / 60, { up: car.vx < 8 ? 0.45 : 0, steer: Math.max(-1, Math.min(1, d * 1.8)) });
      low = Math.min(low, __game.car.y);
      if (Math.hypot(__game.car.x - b[0], __game.car.z - b[1]) < 4) break;
    }
    const i = Math.round((t.pts.length - 1) / 2);
    o.tunnel = { through: Math.hypot(__game.car.x - b[0], __game.car.z - b[1]) < 4, steps: k, low: +low.toFixed(2), floor: U[2][2], at: [+__game.car.x.toFixed(1), +__game.car.z.toFixed(1)] };
    const q = t.pts[i];
    let best = 0, bd = 1e9; for (let m = 0; m < P.length; m++) { const e = Math.hypot(P[m][0] - q[0], P[m][1] - q[1]); if (e < bd) { bd = e; best = m; } }
    o.tunnel.deck = +stand(best).toFixed(2); o.tunnel.deckWant = S.y[best]; }
  // the edges on the wooded lap
  const now = (x, z) => w.surfaceAt(x, z);
  let inBad = 0, outBad = 0, n = 0, skipped = 0; const worstOut = [];
  // (a kerb is hard ground to its far side, 1 m past the edge: from 1.25 m there)
  const kerbed = (i, side) => (S.kerbs || []).some(([s, a, b]) => s === side && i >= a - 1 && i <= b + 1);
  for (let i = (S.wood || [385])[0]; i < (S.wood || [0, 1312])[1]; i++) {
    if (Math.abs(i - S.upper) < 30 || Math.abs(i - S.lower) < 30) continue;
    // (not where the measured width changes by over half a metre in 4 m: the edge runs at an angle to this cross line)
    if (Math.abs(HW[i + 1] - HW[i - 1]) > 0.25) { skipped++; continue; }
    n++;
    for (const side of [-1, 1]) {
      const E = side > 0 ? S.R[i] : S.L[i], at2 = (d) => [E[0] + NR[i][0] * side * d, E[1] + NR[i][1] * side * d];
      for (let d = -HW[i] * 1.6; d <= -0.1; d += 0.25) { const q = at2(d); if (now(q[0], q[1]) !== 1) { inBad++; if (!worstOut.includes(i * side * 10000)) worstOut.push(i * side * 10000); } }
      for (let d = kerbed(i, side) ? 1.25 : 0.2; d <= 3.0; d += 0.2) { const q = at2(d); if (now(q[0], q[1]) === 1) { outBad++; if (!worstOut.includes(i * side)) worstOut.push(i * side); } }
    }
  }
  o.edge = { stations: n, skipped, inBad, outBad, worstOut };
  return o;
}, { P: LAP.pts, HW: LAP.hw, S: { ...SHAPE, kerbs: RAILS.kerbs } });
check('every station\'s ground within 12 cm of the measured height', g.height.worst < 0.12, `worst ${g.height.worst} m at ${g.height.at}, mean ${g.height.mean} m`);
check('the car leans by the bend\'s measured tilt', Math.abs(g.tilt.roll - g.tilt.want) < 0.8, `station ${g.tilt.i}: ${g.tilt.want} degrees measured, the car ${g.tilt.roll}`);
check('at the crossing the upper road\'s car is on the deck, the lower road\'s under it', g.cross.apart < 3 && Math.abs(g.cross.upper - g.cross.wantU) < 0.5 && Math.abs(g.cross.lower - g.cross.wantL) < 0.5 && g.cross.upper - g.cross.lower > 4, JSON.stringify(g.cross));
check('the access road goes through the tunnel at its floor, and the lap\'s car stays on the deck over it', g.tunnel.through && Math.abs(g.tunnel.low - g.tunnel.floor) < 0.8 && Math.abs(g.tunnel.deck - g.tunnel.deckWant) < 0.5, JSON.stringify(g.tunnel));
check('the abutment stops a car on the lower road', g.wall.past < 2.4 && g.wall.y < 1, JSON.stringify(g.wall));
check('wooded lap: tarmac between the edges, none from 0.2 to 3 m past them (a kerb\'s far side past one)', g.edge.inBad === 0 && g.edge.outBad === 0, JSON.stringify(g.edge));

// ---- the robot's laps
const lap = await p.evaluate(async ({ secs, P, HW, S }) => {
  const g = __game, car = g.car, race = g.race(), dt = 1 / 60, N = P.length, w = g.world;
  // (on the main straight before the line, as the AHVENISTO button and H put it)
  { const k = N - 22, q = P[k], n = P[k + 1]; g.place({ x: q[0], z: q[1], yaw: Math.atan2(n[0] - q[0], -(n[1] - q[1])) }); g.sim(1, {}); }
  const curv = (i) => { const a = P[(i - 6 + N) % N], b = P[i % N], c = P[(i + 6) % N]; const h1 = Math.atan2(b[1] - a[1], b[0] - a[0]), h2 = Math.atan2(c[1] - b[1], c[0] - b[0]); let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / 12; };
  // (where the car is on the lap: looked for only a little behind and ahead of where it was, so the crossing is no trap)
  let i = N - 22;
  const laps0 = race.laps.length, o = { surf: {}, off: 0, offAt: -1, slow: 0, deck: 0, under: 0, stepMs: 0, steps: 0, msgs: [] };
  let moving = false;
  const t0 = performance.now();
  for (let k = 0; k < secs / dt; k++) {
    let d = 1e9, j = i;
    for (let m = i - 2; m <= i + 6; m++) { const q = P[((m % N) + N) % N], e = Math.hypot(car.x - q[0], car.z - q[1]); if (e < d) { d = e; j = ((m % N) + N) % N; } }
    i = j;
    let sp = 48; for (let a = 0; a < 90; a += 3) sp = Math.min(sp, Math.sqrt(3.6 / Math.max(curv(i + a), 1e-4) + 2 * 3 * a * 2));   // (3.6 m/s2 across: at 5 it ran 5 m wide through the bend at 2,360 m, which the first reading's too wide edges forgave)
    sp = Math.max(8, sp);
    const t = P[(i + 4 + Math.round(Math.abs(car.vx) * 0.25)) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
    let e = want - car.yaw; while (e > Math.PI) e -= 2 * Math.PI; while (e < -Math.PI) e += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.9 : 0, steer: Math.max(-1, Math.min(1, e * 1.8)) });
    race.update(car, car.spec.id, car.spec.short, 'kb');
    o.steps++;
    if (car.vx > 10) moving = true;
    if (moving && car.vx < 3) o.slow++;
    const over = d - HW[i];
    if (over > o.off) { o.off = over; o.offAt = i; }
    if (over > 2 && !o.first) o.first = { i, v: +car.vx.toFixed(1), want: +sp.toFixed(1), x: +car.x.toFixed(1), z: +car.z.toFixed(1), y: +car.y.toFixed(2), k };
    if (moving && car.vx < 3 && !o.stuck) o.stuck = { i, x: +car.x.toFixed(1), z: +car.z.toFixed(1), y: +car.y.toFixed(2), k };
    o.surf[car.surface] = (o.surf[car.surface] || 0) + 1;
    if (Math.abs(i - S.upper) < 3 && Math.abs(car.y - S.y[S.upper]) < 0.6) o.deck++;
    if (Math.abs(i - S.lower) < 3 && Math.abs(car.y - S.y[S.lower]) < 0.6) o.under++;
    const m = document.querySelector('#lapmsg')?.textContent; if (m && !/^OFF TRACK/.test(m) && !o.msgs.includes(m)) o.msgs.push(m);
  }
  o.stepMs = +((performance.now() - t0) / o.steps).toFixed(3);
  o.laps = race.laps.slice(laps0).map((l) => ({ ms: l.ms, pen: l.pen || 0, splits: l.splits || null }));
  o.off = +o.off.toFixed(2);
  return o;
}, { secs: +arg('secs', '380'), P: LAP.pts, HW: LAP.hw, S: SHAPE });
console.log(JSON.stringify(lap));
check('two laps timed by the lap\'s own clock', lap.laps.length >= 2 && lap.laps.every((l) => l.ms > 70000 && l.ms < 200000), lap.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
check('both checkpoints timed on each', lap.laps.length > 0 && lap.laps.every((l) => l.splits?.length === 2), JSON.stringify(lap.laps.map((l) => l.splits)));
check('the robot never over 2 m past the tarmac and never stopped', lap.off < 2 && lap.slow === 0, `furthest ${lap.off} m past the half width at ${lap.offAt}, ${lap.slow} steps under 3 m/s`);
check('over the bridge and under it every lap', lap.deck > 0 && lap.under > 0, `${lap.deck} steps on the deck, ${lap.under} under it`);
check('tarmac under the car for 95 % of the way', (lap.surf[1] || 0) / lap.steps > 0.95, JSON.stringify(lap.surf));
// ---- the race weekend (src/world/hml/life.js): a car driven at 9 m/s at the paddock's food stall and at a van's side stops at
// it, and drives freely down the aisle between the rows (Martin, 22 Dec 2026: "in all drivable places make sure to make the
// car interact accordingly")
const life = await p.evaluate(async () => {
  const w = __game.world, here = () => __game.scene.getObjectByName('ahvenisto swans');
  __game.place({ x: 77, z: 152, yaw: 0 });
  for (let k = 0; k < 240 && !here(); k++) await new Promise((r) => setTimeout(r, 500));
  if (!here()) return { built: false };
  const drive = (x0, z0, x1, z1, secs) => {
    const yaw = Math.atan2(x1 - x0, -(z1 - z0)), l = Math.hypot(x1 - x0, z1 - z0); __game.place({ x: x0, z: z0, yaw });
    let far = 0;
    for (let k = 0; k < secs * 60; k++) { const c = __game.car; __game.sim(1 / 60, { up: c.vx < 9 ? 0.5 : 0 }); far = Math.max(far, ((c.x - x0) * (x1 - x0) + (c.z - z0) * (z1 - z0)) / l); }
    return +(far / l).toFixed(2);
  };
  // (1 is the thing's own middle, 16 m from where the car sets off)
  const at = (x, z, a) => drive(x - 16 * Math.sin(a), z + 16 * Math.cos(a), x, z, 4);
  return { built: true, stall: at(118, 203, Math.atan2(0.83, 0.55)), aisle: drive(56, 119, 99, 185, 11) };
});
check('the race weekend is built', life.built);
check('the food stall stops a car, the aisle between the teams lets it through', life.stall > 0.5 && life.stall < 0.95 && life.aisle > 0.95, JSON.stringify(life));
check('no page errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
