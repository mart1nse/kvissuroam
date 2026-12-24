// The Helsinki Thunder street circuit behind ?fin=1 (Martin, 23 Dec 2026: "use the same streets and barriers and logos etc and buidl them on
// the current houses/facades"; src/world/hel/thunder.js, tools/hel/thunder). On a dev server:
//  - the key: ?city=helsinki without ?fin=1 is Tartu; with it Helsinki, its own map and room;
//  - the road: each station's ground within 12 cm of thunder-shape.json, tarmac from edge to edge, no kerb of today's streets left on it; and
//    the walls and the paint on the ground also where the map's squares come later than they do
//    and nothing solid of the map's between the walls;
//  - the walls: a car driven at them every 20 m on both sides stays inside; where the wall has an opening for the city's streets it is let out;
//  - a robot's two laps in the 190E through the lap's own clock: both timed, both checkpoints, no penalty, never stopped.
// Ends with exit code 1 when one does not hold.
//   node tools/thunder-test.mjs [port=5198] [secs=420] [only=road|walls|laps] [from= to=: walls between two stations]        (vite dev server; Playwright; about 3 minutes)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const here = (p) => new URL(p, import.meta.url);
const LAP = JSON.parse(readFileSync(here('../src/race/thunder.json'))), SHAPE = JSON.parse(readFileSync(here('../src/world/hel/thunder-shape.json')));
const PORT = arg('port', '5198'), ONLY = arg('only', '');
const doing = (k) => !ONLY || ONLY === k;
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
if (!ONLY) {
  const p = await open('city=helsinki');
  check('without ?fin=1 the page is Tartu', await p.evaluate(async () => (await import('/src/city.js')).CITY) === 'tartu');
  await p.close();
}
const p = await open('fin=1&city=helsinki');
{
  const r = await p.evaluate(async () => { const c = await import('/src/city.js'); return { city: c.CITY, data: c.DATA, api: c.api('/api/laps') }; });
  check('with ?fin=1 it is Helsinki, its own map and its own room', r.city === 'helsinki' && /hel\/$/.test(r.data) && /city=helsinki/.test(r.api), JSON.stringify(r));
}
// the whole course's squares, and what stands beside it
await p.evaluate(async (P) => { for (let i = 0; i < P.length; i += 75) await __game.world.loadAround(P[i][0], P[i][1], 120); }, LAP.pts);
await p.waitForFunction(() => __game.thunder?.()?.done, null, { timeout: 180000 });

if (doing('road')) {
  const g = await p.evaluate(({ P, HW, S }) => {
    const w = __game.world, N = P.length, o = { surf: [], kerb: [], solid: [] };
    let worst = 0, at = -1, sum = 0;
    for (let i = 0; i < N; i++) { const d = Math.abs(w.heightAt(P[i][0], P[i][1]) - S.y[i]); sum += d; if (d > worst) { worst = d; at = i; } }
    o.height = { worst: +worst.toFixed(3), at, mean: +(sum / N).toFixed(3) };
    for (let i = 0; i < N; i++) for (let k = 0; k <= 12; k++) {
      const t = 0.02 + 0.96 * k / 12, x = S.L[i][0] + (S.R[i][0] - S.L[i][0]) * t, z = S.L[i][1] + (S.R[i][1] - S.L[i][1]) * t, h = w.heightAt(x, z);
      if (w.surfaceAt(x, z, h + 0.2) !== 1) o.surf.push([i, k]);
      if (Math.abs(w.floorAt(x, z, h + 0.4) - h) > 0.02) o.kerb.push([i, k, +(w.floorAt(x, z, h + 0.4) - h).toFixed(2)]);
      if (k > 1 && k < 11 && w.sdfAt(x, z) < 0.3) o.solid.push([i, k, +w.sdfAt(x, z).toFixed(2)]);
    }
    return o;
  }, { P: LAP.pts, HW: LAP.hw, S: SHAPE });
  check('every station\'s ground within 12 cm of the shape\'s', g.height.worst < 0.12, JSON.stringify(g.height));
  check('tarmac from edge to edge', !g.surf.length, `${g.surf.length} places, ${JSON.stringify(g.surf.slice(0, 6))}`);
  check('no kerb of today\'s streets on it', !g.kerb.length, `${g.kerb.length} places, ${JSON.stringify(g.kerb.slice(0, 8))}`);
  check('nothing solid of the map\'s on it', !g.solid.length, `${g.solid.length} places, ${JSON.stringify(g.solid.slice(0, 8))}`);
  // built once more as a page has it whose far squares are not in yet: with none of them (the heights then come from bake/thunder-ground.bin)
  const low = await p.evaluate(async () => {
    const m = await import('/src/world/hel/thunder.js'), g = __game, w = g.world, bare = Object.create(w), group = [], o = { n: 0, off: [], none: 0 };
    let going = false;
    bare.ready = () => !going;
    const t = m.createThunder({ add: (q) => group.push(q) }, bare, { shadows: false });
    t.update({ x: 1080, z: 8396 }); going = true;
    while (!t.info().done) await new Promise((ok) => setTimeout(ok, 200));
    const see = (name, x, y, z) => { o.n++; const d = y - w.heightAt(x, z); if (d !== d) o.none++; else if (Math.abs(d) > 0.08) o.off.push([name, Math.round(x), Math.round(z), +d.toFixed(2)]); };
    const walk = (q) => {
      if (/^thunder (slab|tyres|fence|hoard|cone)/.test(q.name) && q.instanceMatrix) { const a = q.instanceMatrix.array; for (let i = 0; i < a.length; i += 16) see(q.name, a[i + 12] + q.position.x, a[i + 13] + q.position.y, a[i + 14] + q.position.z); }
      if (/^(thunder paint|thin lines)$/.test(q.name)) { const a = q.geometry.attributes.position; for (let i = 0; i < a.count; i++) see(q.name, a.getX(i), a.getY(i), a.getZ(i)); }
      for (const c of q.children) walk(c);
    };
    for (const q of group) walk(q);
    return o;
  });
  check('built before its map squares are in, its walls and lines stand on the ground', low.n > 9000 && !low.none && !low.off.length, `${low.n} looked at, ${low.none} with no height, ${low.off.length} over 8 cm off, ${JSON.stringify(low.off.slice(0, 5))}`);
}

if (doing('walls')) {
  const [from, to] = [+arg('from', 0), +arg('to', LAP.pts.length)];
  const r = await p.evaluate(async ({ P, S, from, to }) => {
    const plan = await import('/src/world/hel/thunderplan.js'), g = __game, car = g.car, N = P.length, o = { held: 0, open: 0, out: [], most: 0 };
    for (let i = Math.ceil(from / 10) * 10; i < to; i += 10) for (const side of [1, -1]) {
      // from the middle, 25 degrees across the course towards the wall, 15 m/s
      const q = P[i], n = P[(i + 3) % N], a = Math.atan2(n[0] - q[0], -(n[1] - q[1])) - side * 0.44;
      g.place({ x: q[0], z: q[1], yaw: a }); car.y = S.y[i] + 0.3; car.vx = 15;
      let past = -9, at = i;
      for (let k = 0; k < 130; k++) { g.sim(1 / 60, { up: 0.5 }); const f = plan.find(car.x, car.z); if (f.out > past) { past = f.out; at = Math.round(f.i); } }
      o.most = Math.max(o.most, past < 1 ? past : 0);
      if (past < 0.6) o.held++; else o.out.push([i, side, at, +past.toFixed(1)]);
    }
    return o;
  }, { P: LAP.pts, S: SHAPE, from, to });
  const gaps = await p.evaluate(async () => { const plan = await import('/src/world/hel/thunderplan.js'); return plan.GAPS; });
  console.log('walls', JSON.stringify(r), 'openings', JSON.stringify(gaps));
  const inGap = ([, side, at]) => (gaps || []).some((q) => q[0] === side && ((at >= q[1] - 6 && at <= q[2] + 6)));
  const lost = r.out.filter((q) => !inGap(q));
  check('the walls hold a car all the way round, both sides', !lost.length, `${r.held} held, ${r.out.length - lost.length} let out at openings, lost ${JSON.stringify(lost.slice(0, 10))}`);
}

if (doing('laps')) {
  const lap = await p.evaluate(({ secs, P, HW, S }) => {
    const g = __game, car = g.car, race = g.race(), dt = 1 / 60, N = P.length;
    { const k = N - 22, q = P[k], n = P[k + 1]; g.place({ x: q[0], z: q[1], yaw: Math.atan2(n[0] - q[0], -(n[1] - q[1])) }); g.sim(1, {}); }
    const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
    const curv = (i) => { const a = P[(i - 4 + N) % N], b = P[i % N], c = P[(i + 4) % N]; return Math.abs(wrap(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]))) / 8; };
    const laps0 = race.laps.length, o = { surf: {}, off: 0, offAt: -1, slow: 0, hits: [], steps: 0, msgs: [] };
    let i = N - 22, moving = false, was = 0;
    const t0 = performance.now();
    for (let k = 0; k < secs / dt && race.laps.length < laps0 + 2; k++) {
      let d = 1e9, j = i;
      for (let m = i - 2; m <= i + 6; m++) { const q = P[((m % N) + N) % N], e = Math.hypot(car.x - q[0], car.z - q[1]); if (e < d) { d = e; j = ((m % N) + N) % N; } }
      i = j;
      let sp = 48; for (let a = 0; a < 90; a += 2) sp = Math.min(sp, Math.sqrt(4 / Math.max(curv(i + a), 1e-4) + 2 * 3 * Math.max(0, a - 2) * 2));
      sp = Math.max(6, sp);
      const t = P[(i + 3 + Math.round(Math.abs(car.vx) * 0.22)) % N], e = wrap(Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw);
      g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: Math.max(0, Math.min(0.9, (car.vx - sp - 0.5) * 0.45)), steer: Math.max(-1, Math.min(1, e * 2)) });
      race.update(car, car.spec.id, car.spec.short, 'kb');
      o.steps++;
      if (car.vx > 10) moving = true;
      if (moving && car.vx < 2) o.slow++;
      if (was - car.vx > 1.2) o.hits.push([i, +was.toFixed(1), +car.vx.toFixed(1), +car.x.toFixed(1), +car.z.toFixed(1)]);
      was = car.vx;
      const over = d - HW[i]; if (over > o.off) { o.off = +over.toFixed(2); o.offAt = i; }
      o.surf[car.surface] = (o.surf[car.surface] || 0) + 1;
      const m = document.querySelector('#lapmsg')?.textContent; if (m && !o.msgs.includes(m)) o.msgs.push(m);
    }
    o.stepMs = +((performance.now() - t0) / o.steps).toFixed(3); o.end = i;
    o.laps = race.laps.slice(laps0).map((l) => ({ ms: l.ms, pen: l.pen || 0, splits: l.splits || null }));
    return o;
  }, { secs: +arg('secs', '420'), P: LAP.pts, HW: LAP.hw, S: SHAPE });
  console.log(JSON.stringify(lap));
  check('two laps timed by the lap\'s own clock, no penalty', lap.laps.length >= 2 && lap.laps.every((l) => l.ms > 80000 && l.ms < 220000 && !l.pen), lap.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
  check('both checkpoints timed on each', lap.laps.length > 0 && lap.laps.every((l) => l.splits?.length === 2), JSON.stringify(lap.laps.map((l) => l.splits)));
  check('the robot hit nothing and never stopped', !lap.hits.length && lap.slow === 0, `${JSON.stringify(lap.hits.slice(0, 6))}, ${lap.slow} steps under 2 m/s`);
  check('tarmac under the car all the way', (lap.surf[1] || 0) === lap.steps, JSON.stringify(lap.surf));
}
check('no page errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
