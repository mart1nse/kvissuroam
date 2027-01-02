// The Biķernieki circuit in Riga behind ?riga=1 (Martin, 24 Dec 2026: "also create the bikernieki racing track"; src/world/riga/bikernieki.js,
// tools/riga/bikernieki). On a dev server:
//  - the key: ?city=riga without ?riga=1 is Tartu; with it Riga, its own map and room;
//  - the road: each station's ground within 12 cm of bikernieki-shape.json and tilted as it, tarmac from line to line, nothing solid on it, the
//    kerbs felt, grass past them; and the walls and lines on the ground also where the map's squares come later than they do;
//  - the walls: a car driven at the border every 20 m on both sides never comes through a wall or a fence that stands there;
//  - a robot's two laps in the 190E through the lap's own clock: both timed, both checkpoints, no penalty, never stopped.
// Ends with exit code 1 when one does not hold.
//   node tools/bikernieki-test.mjs [port=5198] [secs=420] [only=road|walls|laps|rx] [from= to=: walls between two stations]        (vite dev server; Playwright; about 3 minutes)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const here = (p) => new URL(p, import.meta.url);
const LAP = JSON.parse(readFileSync(here('../src/race/bikernieki.json'))), SHAPE = JSON.parse(readFileSync(here('../src/world/riga/bikernieki-shape.json')));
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
  const p = await open('city=riga');
  check('without ?riga=1 the page is Tartu', await p.evaluate(async () => (await import('/src/city.js')).CITY) === 'tartu');
  await p.close();
}
const p = await open('riga=1&city=riga');
{
  const r = await p.evaluate(async () => { const c = await import('/src/city.js'); return { city: c.CITY, data: c.DATA, api: c.api('/api/laps') }; });
  check('with ?riga=1 it is Riga, its own map and its own room', r.city === 'riga' && /riga\/$/.test(r.data) && /city=riga/.test(r.api), JSON.stringify(r));
}
// the whole course's squares, and what stands beside it
await p.evaluate(async (P) => { for (let i = 0; i < P.length; i += 75) await __game.world.loadAround(P[i][0], P[i][1], 120); }, LAP.pts);
await p.waitForFunction(() => __game.bik?.()?.done, null, { timeout: 180000 });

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
  // built once more as a page has it whose far squares are not in yet: with none of them (the heights then come from bake/bikernieki-ground.bin)
  const low = await p.evaluate(async (P0) => {
    const m = await import('/src/world/riga/bikernieki.js'), g = __game, w = g.world, bare = Object.create(w), group = [], o = { n: 0, off: [], none: 0 };
    let going = false;
    bare.ready = () => !going;
    const t = m.createBikernieki({ add: (q) => group.push(q) }, bare, { shadows: false });
    t.update({ x: P0[0], z: P0[1], yaw: 0 }); going = true;
    while (!t.info().done) await new Promise((ok) => setTimeout(ok, 200));
    const see = (name, x, y, z) => { o.n++; const d = y - w.heightAt(x, z); if (d !== d) o.none++; else if (/^(bikernieki lines|bikernieki paint|thin lines)$/.test(name) ? Math.abs(d) > 0.08 : d > 0.28 || d < -0.32) o.off.push([name, Math.round(x), Math.round(z), +d.toFixed(2)]); };
    const walk = (q) => {
      if (/^bikernieki (?!lines|kerbs|bushes)/.test(q.name) && q.instanceMatrix) { const a = q.instanceMatrix.array; for (let i = 0; i < q.count * 16; i += 16) see(q.name, a[i + 12] + q.position.x, a[i + 13] + q.position.y, a[i + 14] + q.position.z); }
      if (/^(bikernieki lines|bikernieki paint|thin lines)$/.test(q.name)) { const a = q.geometry.attributes.position; for (let i = 0; i < a.count; i++) see(q.name, a.getX(i), a.getY(i), a.getZ(i)); }
      for (const c of q.children) walk(c);
    };
    for (const q of group) walk(q);
    return o;
  }, LAP.pts[0]);
  check('built before its map squares are in, its walls and lines stand on the ground', low.n > 9000 && !low.none && !low.off.length, `${low.n} looked at, ${low.none} with no height, ${low.off.length} over 8 cm off (a bay's middle: 28 over the ground, for the fence spans a ditch at m 2456, 32 in it), ${JSON.stringify(low.off.slice(0, 5))}`);
}

if (doing('walls')) {
  const [from, to] = [+arg('from', 0), +arg('to', LAP.pts.length)];
  const r = await p.evaluate(async ({ P, S, from, to }) => {
    const { default: plan } = await import('/src/world/riga/bikernieki-plan.json'), { find } = await import('/src/world/riga/biktrack.js'), g = __game, car = g.car, N = P.length, o = { driven: 0, held: 0, through: [] };
    // (a wall's middle line, from end to end: the car's middle may never cross one)
    const { FIRM } = await import('/src/world/riga/bikloose.js'), firm = new Set(FIRM.map((b) => `${b[0]} ${b[1]}`));      // (what a car knocks over is no wall)
    const walls = plan.solids.filter((b) => b[3] > 0.9 && b[5] < 3.5 && firm.has(`${b[0]} ${b[1]}`)).map(([x, z, yaw, hx]) => { const c = Math.cos(yaw) * (hx - 0.1), s = Math.sin(yaw) * (hx - 0.1); return [x - c, z + s, x + c, z - s]; });
    const side = (a, b, c, d, x, z) => (c - a) * (z - b) - (d - b) * (x - a);
    for (let i = Math.ceil(from / 10) * 10; i < to; i += 10) for (const way of [1, -1]) {
      // from the middle, 25 degrees across the course towards the border, 15 m/s
      const q = P[i], n = P[(i + 3) % N], a = Math.atan2(n[0] - q[0], -(n[1] - q[1])) + way * 0.44;
      g.place({ x: q[0], z: q[1], yaw: a }); car.y = S.y[i] + 0.3; car.vx = 15;
      const by = walls.filter((w) => Math.abs((w[0] + w[2]) / 2 - q[0]) < 60 && Math.abs((w[1] + w[3]) / 2 - q[1]) < 60);
      let x = car.x, z = car.z, bad = null, slow = false;
      for (let k = 0; k < 130 && !bad; k++) {
        const v = car.vx; g.sim(1 / 60, { up: 0.5 });
        if (v - car.vx > 1) slow = true;
        for (const w of by) if (side(...w, x, z) * side(...w, car.x, car.z) < 0 && side(x, z, car.x, car.z, w[0], w[1]) * side(x, z, car.x, car.z, w[2], w[3]) < 0) { const f = find(car.x, car.z); bad = [i, way, Math.round(f.m), +f.q.toFixed(1)]; break; }
        x = car.x; z = car.z;
      }
      o.driven++; if (slow) o.held++; if (bad) o.through.push(bad);
    }
    return o;
  }, { P: LAP.pts, S: SHAPE, from, to });
  check('no car comes through a wall or a fence', !r.through.length, `${r.driven} driven at them, ${r.held} stopped by one, through at ${JSON.stringify(r.through.slice(0, 10))}`);
}

if (doing('laps')) {
  // what a rallycross lap left on the start straight (Martin, 29 Dec 2026): a row's loose tyre goes as the row goes down, the rest as the lap's clock starts
  const left = await p.evaluate(async ({ P }) => {
    const { flying } = await import('/src/cars/tyrewall.js'), { RX_RISE } = await import('/src/world/riga/bikrxrise.js'), w = __game.world, rows = w.bikStacks, W = rows.find((r) => !r.rise).W, rise = rows.find((r) => r.rise).W;
    const tyre = (k, wall) => flying.push({ x: P[k][0], y: w.heightAt(...P[k]) + 0.1, z: P[k][1], vx: 0, vy: 0, vz: 0, ax: 1, az: 0, ang: 0, spin: 0, yaw: 0, lying: true, wall, stack: 0, t: 0, landed: 1, slot: -1, drawn: -1 });
    flying.length = 0; RX_RISE.on = false; RX_RISE.up = 0.2;
    await new Promise((ok) => setTimeout(ok, 1500));
    RX_RISE.up = 0.3; tyre(20, rise); tyre(14, W);
    for (let k = 0; k < 100 && flying.length > 1; k++) await new Promise((ok) => setTimeout(ok, 100));
    const row = flying.length === 1 && flying[0].wall === W;
    W.dx[0] = P[12][0] - W.rx[0]; W.dz[0] = P[12][1] - W.rz[0];
    return { row, up: RX_RISE.up };
  }, { P: LAP.pts });
  check('the tyres knocked off the rallycross\'s rows go down with them', left.row && left.up === 0, JSON.stringify(left));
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
  check('the lap started on a clean road', await p.evaluate(async () => { const { flying } = await import('/src/cars/tyrewall.js'), W = __game.world.bikStacks.find((r) => !r.rise).W; return !flying.length && W.dx[0] === 0 && W.dz[0] === 0; }));
  console.log(JSON.stringify(lap));
  check('two laps timed by the lap\'s own clock, no penalty', lap.laps.length >= 2 && lap.laps.every((l) => l.ms > 80000 && l.ms < 260000 && !l.pen), lap.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
  check('both checkpoints timed on each', lap.laps.length > 0 && lap.laps.every((l) => l.splits?.length === 2), JSON.stringify(lap.laps.map((l) => l.splits)));
  check('the robot hit nothing and never stopped', !lap.hits.length && lap.slow === 0, `${JSON.stringify(lap.hits.slice(0, 6))}, ${lap.slow} steps under 2 m/s`);
  check('tarmac under the car all the way', (lap.surf[1] || 0) === lap.steps, JSON.stringify(lap.surf));
}
if (doing('rx')) {
  // the rallycross track inside it (src/race/bikrx.json): two laps by its own clock, the ground under the car, and what the circuit's laps feel of it
  const RX = JSON.parse(readFileSync(here('../src/race/bikrx.json'))), PALE = JSON.parse(readFileSync(here('../src/world/riga/bikrx-plan.json'))).pale;
  // whoever is put on it finds its own walls standing and nothing of the drift's day (Martin, 2 Jan 2027, of its spawn), whoever is put on the circuit or the drift course the other way round
  const put = await p.evaluate(async (P) => {
    const g = __game, two = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))), o = {}, { GATE_OUT, BIK_START } = await import('/src/world/riga/bikgate.js'), { BIKRX_RX } = await import('/src/race/bikrxrules.js');
    const S = BIKRX_RX.P, along = (i, back = 0) => { const a = S[i], b = S[(i + 4) % S.length]; return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) + back }; };
    const see = async (n) => { await two(); await two(); o[n] = g.bik().sets; };
    g.goRx(); await see('spawn'); g.place(BIK_START); await see('circuit'); g.place(GATE_OUT.rx()); await see('portal'); g.place(along(300, Math.PI)); await see('against');
    g.place(along(1302)); await see('grid'); g.goDrift(); await see('drift'); g.goRx(); await see('again');
    return o;
  }, RX.pts);
  const its = (s) => s.rx === 1 && s.crowd === 0 && s.loop === 0 && s.pit === 0 && s.black === 0, not = (s) => s.rx === 0 && s.crowd === 1 && s.black === 1;
  check('rallycross: put on its spawn, out of the portal or on its grid: its walls stand, the drift\'s day is gone', [put.spawn, put.portal, put.grid, put.again].every(its), JSON.stringify(put));
  check('rallycross: put on the circuit\'s start, the drift\'s or the wrong way round: as it was', [put.circuit, put.drift, put.against].every(not));
  const lap = await p.evaluate(({ secs, P, CP }) => {
    const g = __game, car = g.car, rx = g.rx, dt = 1 / 60, N = P.length;
    g.goRx(); g.sim(1, {});
    const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
    const curv = (i) => { const a = P[(i - 6 + N) % N], b = P[i % N], c = P[(i + 6) % N]; return Math.abs(wrap(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]))) / 6; };
    let i = 0, bd = 1e9; for (let k = 0; k < N; k++) { const d = Math.hypot(P[k][0] - car.x, P[k][1] - car.z); if (d < bd) { bd = d; i = k; } }
    const o = { from: i, laps: [], surf: {}, slow: 0, hits: [], msgs: [], feel: CP.filter(([x, z]) => g.world.gravelAt(x, z) > 0).length }, n0 = rx.laps.length; let moving = false, was = 0;
    for (let k = 0; k < secs / dt && rx.laps.length < n0 + 2; k++) {
      let d = 1e9, j = i;
      for (let m = i - 3; m <= i + 12; m++) { const q = P[((m % N) + N) % N], e = Math.hypot(car.x - q[0], car.z - q[1]); if (e < d) { d = e; j = ((m % N) + N) % N; } }
      i = j;
      let sp = 40; for (let a = 0; a < 90; a += 3) sp = Math.min(sp, Math.sqrt(3.6 / Math.max(curv(i + a), 1e-4) + 2 * 2.6 * Math.max(0, a - 3)));
      sp = Math.max(6, sp);
      const t = P[(i + 5 + Math.round(Math.abs(car.vx) * 0.4)) % N], e = wrap(Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw);
      g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: Math.max(0, Math.min(0.9, (car.vx - sp - 0.5) * 0.45)), steer: Math.max(-1, Math.min(1, e * 2)) });
      rx.update(car, car.spec.id, car.spec.short, 'kb');
      if (car.vx > 8) moving = true;
      if (moving && car.vx < 2) o.slow++;
      if (was - car.vx > 1.2) o.hits.push([i, +was.toFixed(1), +car.vx.toFixed(1)]);
      was = car.vx; o.surf[car.surface] = (o.surf[car.surface] || 0) + 1;
      const m = document.querySelector('#lapmsg')?.textContent; if (m && !o.msgs.includes(m)) o.msgs.push(m);
    }
    o.end = i; o.laps = rx.laps.slice(n0).map((l) => ({ ms: l.ms, pen: l.pen || 0, splits: l.splits || null }));
    return o;
  }, { secs: +arg('secs', '260'), P: RX.pts, CP: LAP.pts.flatMap((q, i) => [q, SHAPE.L[i], SHAPE.R[i]]) });
  console.log(JSON.stringify(lap));
  check('rallycross: two laps timed, no penalty', lap.laps.length >= 2 && lap.laps.every((l) => l.ms > 40000 && l.ms < 120000 && !l.pen), lap.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
  check('rallycross: the robot hit nothing and never stopped', !lap.hits.length && !lap.slow, `${JSON.stringify(lap.hits.slice(0, 6))}, ${lap.slow}`);
  const part = (lap.surf[2] || 0) / ((lap.surf[1] || 0) + (lap.surf[2] || 0)), long = PALE.reduce((s, [a, b]) => s + b - a, 0) / RX.pts.length;
  check('rallycross: its pale part is gravel to the car', part > long * 0.7 && !lap.surf[0], `${(part * 100).toFixed(0)} % of the time, ${(long * 100).toFixed(0)} % of the way`);
  check("the circuit's own road has none of that gravel", lap.feel === 0, `${lap.feel} places`);
}
check('no page errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
