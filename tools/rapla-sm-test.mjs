// Rapla's SUPERMOTO lap in the real game (?rapla=1; Martin, 14 Dec 2026: "create a bridge - the part in pink - to make it
// as a logical lap. the surface of the bridge is then gravel. the bridge should just about clear the bus on the ideal
// line"; src/world/rpl/supermoto.js, src/race/smrules.js, the course src/race/raplasm.json):
//  - the two track buttons KART and SUPERMOTO; SUPERMOTO puts the car on the bridge's top with gravel tyres, H there too,
//    KART on the kart track (Rapla's one spot since 19 Dec);
//  - what a wheel is on: gravel on the bridge and on the loop, tarmac on the kart track under the bridge and where the
//    course leaves it, and the kart track's exact edge as it was;
//  - the bridge's underside over the pit lane and the track's right-hand half: a bus (3.3 m) and a hand's breadth;
//  - a car down the start straight under the bridge: not lifted, not slowed, no SUPERMOTO panel;
//  - its railing holds a car, its closed ends keep a car on the ground beside them out, its trestles stop one;
//  - a bot's flying laps round the course through the lap's clock and rules, the lap judged again as the server does
//    (worker/rxcheck.js), and a kart lap's drive refused by it.
// Ends with exit code 1 when one does not hold.
//   node tools/rapla-sm-test.mjs [port=5198] [fin]  (fin: the page with ?fin=1)        (vite dev server; Playwright)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const SM = JSON.parse(readFileSync(new URL('../src/race/raplasm.json', import.meta.url)));
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 844, height: 390 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => (new URL(r.request().url()).pathname === '/api/ticket' ? r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } }) : r.fulfill({ json: {} })));
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&q=low&rapla=1&city=rapla${process.argv.includes('fin') ? '&fin=1' : ''}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 300000 });
await p.waitForFunction(() => { const w = __game.world; return typeof w.surfaceAt.map === 'function' && w.surfaceAt.map(__game.car.x, __game.car.z) === 1; }, null, { timeout: 120000 });
await p.waitForTimeout(6000);

// ---- the buttons
// (on the screen once the start has settled: later on a busy machine and on the ?fin=1 page, which has more to set up)
await p.waitForFunction(() => [...document.querySelectorAll('[data-act^="track-"]')].some((e) => e.getBoundingClientRect().width > 0), null, { timeout: 90000 }).catch(() => {});
const btn = await p.evaluate(() => [...document.querySelectorAll('[data-act^="track-"]')].map((e) => [e.dataset.act, e.textContent.trim(), e.getBoundingClientRect().width > 0]));
check('two track buttons, KART and SUPERMOTO', btn.length === 2 && btn[0][1] === 'KART' && /^SUPERMOTO/.test(btn[1][1]) && btn.every((q) => q[2]), JSON.stringify(btn));
await p.click('[data-act="track-rx"]');
await p.waitForTimeout(5000);
// (since 17 Dec 2026 the SUPERMOTO button starts at Rapla's one start spot, RAPLA_HOME in src/world/rpl/home.js, on gravel tyres)
const st = await p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, tyres: __game.tyres }));
check('SUPERMOTO puts the car on Rapla\'s start spot, on gravel tyres', Math.hypot(st.x - 17.85, st.z - 30.9) < 1 && st.tyres === 'gravel', `(${st.x.toFixed(1)}, ${st.z.toFixed(1)}), tyres ${st.tyres}`);
await p.evaluate(async () => { const { SM_RULES: R } = await import('/src/race/smrules.js'); __game.place(R.spawnPose()); });
await p.waitForTimeout(5000);
const sp = await p.evaluate(() => { const c = __game.car, w = __game.world; return { x: c.x, z: c.z, y: c.y, g: w.heightAt(c.x, c.z), surf: w.surfaceAt(c.x, c.z, c.y), tyres: __game.tyres, on: __game.rx.on, panel: !document.querySelector('#rxlap').classList.contains('hidden') && document.querySelector('#rxlap .lg').textContent }; });
check('on the bridge: its panel up', Math.abs(sp.y - SM.spawnY) < 0.15 && sp.y - sp.g > 3 && sp.on && sp.panel === 'SUPERMOTO', `${(sp.y - sp.g).toFixed(2)} m over the ground, panel ${sp.panel}`);
check('the bridge is gravel under the wheels', sp.surf === 2, `class ${sp.surf}`);

// ---- surfaces and clearance
const geo = await p.evaluate(async (SM) => {
  const w = __game.world, D = SM.deck, o = {};
  await w.loadAround(-40, 20, 200);
  const cls = (q, y) => w.surfaceAt(q[0], q[1], y);
  o.loop = [60, 100, 150, 200, 250, 280].map((i) => cls(SM.pts[i]));
  o.tarmac = [2, 6, 10, 14].map((i) => cls(SM.pts[i]));
  o.under = [];
  o.clear = [];
  const dc = [0];
  for (let k = 1; k < D.pts.length; k++) dc.push(dc[k - 1] + Math.hypot(D.pts[k][0] - D.pts[k - 1][0], D.pts[k][1] - D.pts[k - 1][1]));
  for (let k = 0; k < D.pts.length; k++) {
    // (the ground a bus drives on: a kerb's 13 cm ramp by the pit lane, a bump the place adds, is no lane, and whether a
    // point of the deck's line falls on it changes with centimetres of the line)
    const [x, z, y] = D.pts[k], gh = w.heightAt(x, z), g = gh - D.ground[k] > 0.05 && gh - D.ground[k] < 0.2 ? D.ground[k] : gh;
    if (dc[k] >= D.track[0] && dc[k] <= D.track[1] + 0.05) { o.under.push(w.surfaceAt(x, z, g)); o.clear.push([+(dc[k] - D.track[0]).toFixed(1), +(y - D.slab - g).toFixed(2)]); }
    if (dc[k] >= D.track[0] - 9 && dc[k] < D.track[0]) o.clear.push([+(dc[k] - D.track[0]).toFixed(1), +(y - D.slab - g).toFixed(2)]);
  }
  o.width = D.track[1] - D.track[0];
  return o;
}, SM);
check('gravel round the loop', geo.loop.every((c) => c === 2), geo.loop.join(' '));
check('tarmac where the course shares the kart track', geo.tarmac.every((c) => c === 1), geo.tarmac.join(' '));
check('tarmac on the track under the bridge', geo.under.length > 5 && geo.under.every((c) => c === 1), geo.under.join(''));
// (since the bridge starts later, Martin's red line from the paddock's ground: it is still climbing over the pit lane,
// where a car and a van pass under it and a bus does not; over the track's right-hand half the bus does)
const right = geo.clear.filter(([s]) => s >= 0 && s <= geo.width / 2 + 0.5), least = Math.min(...right.map((q) => q[1]));
check('a bus (3.3 m) clears the bridge over the track\'s right-hand half', least >= 3.38, `least ${least.toFixed(2)} m; at the track's far edge ${geo.clear[geo.clear.length - 1][1]} m`);
const pit = Math.min(...geo.clear.filter(([s]) => s < 0).map((q) => q[1]));
check('...and a car (2.2 m) the pit lane under its climb', pit >= 2.2, `least ${pit.toFixed(2)} m`);

// ---- under the bridge down the start straight, as a kart lap goes
const under = await p.evaluate(async () => {
  const g = __game, car = g.car, w = g.world, L = (await import('/src/race/circuit.js')).RAPLA_LAP.pts, N = L.length;
  const i0 = N - 38, a = L[i0], c = L[i0 + 4];
  g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
  let i = i0, lift = 0, slow = 0, panel = false, v0 = 0, top = 0;
  for (let k = 0; k < 60 * 7; k++) {
    let best = 1e9; for (let j = i; j < i + 12; j++) { const q = L[j % N], d = Math.hypot(q[0] - car.x, q[1] - car.z); if (d < best) { best = d; i = j; } }
    const t = L[(i + 6) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z)); let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(1 / 60, { up: car.vx < 22 ? 1 : 0, steer: Math.max(-1, Math.min(1, d * 2)) });
    g.rx.update(car, car.spec.id, car.spec.short, 'kb');
    lift = Math.max(lift, car.y - w.heightAt(car.x, car.z)); if (car.vx < v0 - 2) slow++; v0 = car.vx; top = Math.max(top, car.vx);
    panel ||= g.rx.on;
  }
  return { lift, slow, panel, top, end: i % N };
});
check('a car down the start straight passes under the bridge', under.lift < 0.3 && under.slow === 0 && under.top > 20 && !under.panel, `at most ${under.lift.toFixed(2)} m over the ground, ${(under.top * 3.6).toFixed(0)} km/h, SUPERMOTO panel ${under.panel}`);

// ---- the railing, the closed ends, a trestle
const hold = await p.evaluate(async (SM) => {
  const g = __game, car = g.car, w = g.world, D = SM.deck, o = {};
  const run = (pose, secs, steer = 0, up = 0.6) => { g.place(pose); let slow = 0; for (let k = 0; k < secs * 60; k++) g.sim(1 / 60, { up, steer }); return { x: car.x, z: car.z, y: car.y, v: car.vx }; };
  // across the deck into its railing, half way along
  const k = 40, q = D.pts[k], t = [D.pts[k + 1][0] - D.pts[k - 1][0], D.pts[k + 1][1] - D.pts[k - 1][1]], l = Math.hypot(...t);
  const yawAlong = Math.atan2(t[0], -t[1]);
  const r = run({ x: q[0], z: q[1], yaw: yawAlong + 0.9, y: q[2] }, 3);
  o.rail = { up: r.y - w.heightAt(r.x, r.z), off: Math.hypot(r.x - q[0], r.z - q[1]) };
  // the glass holds a car only below its 1.05 m top (Martin, 20 Dec 2026: "make the rapla bridge barrier as high as it
  // seems ... going over it is desired"): from the crest's way up at an angle, launched 3 m over the deck, a car flies
  // over the side; set down on the deck the same way, the glass holds it
  const over = (lift) => { const k2 = 44, q2 = D.pts[k2], t2 = [D.pts[k2 + 1][0] - D.pts[k2 - 1][0], D.pts[k2 + 1][1] - D.pts[k2 - 1][1]];
    g.place({ x: q2[0], z: q2[1], y: q2[2] + lift, yaw: Math.atan2(t2[0], -t2[1]) + 0.35 }); car.vx = 25;
    let most = 0; for (let k2 = 0; k2 < 90; k2++) { g.sim(1 / 60, { up: 0.6 }); const lt = Math.abs((car.x - q2[0]) * t2[1] - (car.z - q2[1]) * t2[0]) / Math.hypot(...t2); most = Math.max(most, lt); }
    return most; };
  o.overAir = over(3); o.overLow = over(0);
  // at the closed side of the far end, from the grass beside it, 0.9 m of deck over the ground there
  let e = D.pts.length - 1; while (D.pts[e][2] - D.ground[e] < 0.9) e--;
  const p0 = D.pts[e], te = [(D.pts[e + 1][0] - D.pts[e - 1][0]), (D.pts[e + 1][1] - D.pts[e - 1][1])], le = Math.hypot(...te), n = [te[1] / le, -te[0] / le];
  const from = { x: p0[0] + n[0] * 9, z: p0[1] + n[1] * 9 };
  const s = run({ ...from, yaw: Math.atan2(-n[0], n[1]) }, 4, 0, 0.5);
  o.side = { lift: s.y - w.heightAt(s.x, s.z), across: (s.x - p0[0]) * n[0] + (s.z - p0[1]) * n[1], hw: D.hw };
  // into a pylon's leg (the fourth, on the kart track, clear of the others), from 8 m before it along the bridge's line, on the ground; and between
  // its two legs, where nothing is drawn (Martin, 20 Dec 2026: "make the rapla bridge barriers actually be the size they
  // looklike": the pylon was a wall across the whole deck)
  const [px, pz, ax, az, half] = D.piers[3], cx = -az, cz = ax, leg = half - 1.3 + 0.25;
  const u = run({ x: px - ax * 8 + cx * leg, z: pz - az * 8 + cz * leg, yaw: Math.atan2(ax, -az) }, 4, 0, 0.5);
  o.pier = { along: (u.x - px) * ax + (u.z - pz) * az, lift: u.y - w.heightAt(u.x, u.z) };
  o.pier.nose = -(o.pier.along + car.halfLen) - 0.12;        // (the bonnet's front to the leg's near face)
  const m = run({ x: px - ax * 8, z: pz - az * 8, yaw: Math.atan2(ax, -az) }, 4, 0, 0.5);
  o.gap = { along: (m.x - px) * ax + (m.z - pz) * az, lift: m.y - w.heightAt(m.x, m.z) };
  // and where a car's side first meets the leg, coming at it across the bridge (the physics' own question, a car's middle
  // 0.3 m over the ground)
  const tmp = [0, 0, 0, 0], y0 = w.heightAt(px, pz) + 0.3;
  let d = leg + 4; while (d > 0 && !w.railPush(px + cx * d, pz + cz * d, y0, car.halfWid, tmp)) d -= 0.01;
  o.legSide = d - car.halfWid;
  return o;
}, SM);
check('the railing holds a car on the deck', hold.rail.up > 2.5 && hold.rail.off < 12, `${hold.rail.up.toFixed(2)} m up after 3 s into it`);
check('a car over the glass\'s top flies off the side, one on the deck is held', hold.overAir > 5 && hold.overLow < 3.3, `furthest from the middle ${hold.overAir.toFixed(1)} m launched 3 m up, ${hold.overLow.toFixed(1)} m on the deck`);
check('a car on the grass beside a low end is kept out and not lifted', hold.side.lift < 0.25 && hold.side.across > hold.side.hw - 0.2, `${hold.side.across.toFixed(2)} m from the middle (deck ${hold.side.hw} m), ${hold.side.lift.toFixed(2)} m up`);
check('a pylon\'s leg stops a car under the bridge at its bonnet', hold.pier.along < -0.5 && hold.pier.lift < 0.25 && Math.abs(hold.pier.nose) < 0.35, `its middle ${(-hold.pier.along).toFixed(2)} m before the leg, the bonnet's front ${hold.pier.nose.toFixed(2)} m from its face`);
check('a car drives between a pylon\'s two legs', hold.gap.along > 2 && hold.gap.lift < 0.25, `${hold.gap.along.toFixed(2)} m past it after 4 s`);
console.log(`     a car's side meets the leg ${hold.legSide.toFixed(2)} m from the bridge's middle line`);

// ---- the whole deck 2 m to each side of its middle and along it, slowly: nothing under the bridge stops a car on it
// (Martin 14 Dec 2026: "bridge has some invisible wall in the middle": two parked karts under the deck's edge)
const deck = await p.evaluate(async (SM) => {
  const g = __game, car = g.car, D = SM.deck.pts, out = [];
  for (const off of [-2, 0, 2]) {
    const a = D[3], c = D[5], l = Math.hypot(c[0] - a[0], c[1] - a[1]), tx = (c[0] - a[0]) / l, tz = (c[1] - a[1]) / l;
    g.place({ x: a[0] + tz * off, z: a[1] - tx * off, yaw: Math.atan2(tx, -tz), y: a[2] + 0.1 });
    let i = 3, k = 0, drop = 0;
    for (; k < 60 * 30 && i < D.length - 6; k++) {
      while (i < D.length - 2 && Math.hypot(D[i][0] - car.x, D[i][1] - car.z) > Math.hypot(D[i + 1][0] - car.x, D[i + 1][1] - car.z)) i++;
      const q = D[Math.min(D.length - 1, i + 4)], p0 = D[i], p1 = D[i + 1], ll = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
      const want = Math.atan2(q[0] + (p1[1] - p0[1]) / ll * off - car.x, -(q[1] - (p1[0] - p0[0]) / ll * off - car.z));
      let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      const v0 = car.vx;
      g.sim(1 / 60, { up: car.vx < 6 ? 0.8 : 0, steer: Math.max(-1, Math.min(1, d * 2)) });
      if (k > 90) drop = Math.max(drop, v0 - car.vx);
    }
    out.push({ off, reached: i, of: D.length - 6, secs: +(k / 60).toFixed(1), drop: +drop.toFixed(2) });
  }
  return out;
}, SM);
check('a car drives the whole bridge in its middle and 2 m to each side without being stopped', deck.every((d) => d.reached >= d.of && d.drop < 0.5), deck.map((d) => `${d.off} m: point ${d.reached} of ${d.of} in ${d.secs} s, most speed lost in a step ${d.drop} m/s`).join(' | '));

// ---- flying laps by a bot, and the server's check of the drive
const lap = await p.evaluate(async ({ secs }) => {
  const { SM_RULES: R } = await import('/src/race/smrules.js');
  const g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = R.P, N = R.N;
  document.querySelector('[data-act="track-rx"]').click();
  g.place(R.spawnPose());
  const curv = (i) => { const a = P[(i - 5 + N) % N], b = P[i % N], c = P[(i + 5) % N]; const h1 = Math.atan2(b[1] - a[1], b[0] - a[0]), h2 = Math.atan2(c[1] - b[1], c[0] - b[0]); let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / 10; };
  let i = R.where(car.x, car.z).i;
  const laps0 = rx.laps.length, msgs = new Set(), o = { surf: {}, trace: [], kartPanel: 0 };
  let rec = null;
  for (let k = 0; k < secs / dt; k++) {
    i = R.where(car.x, car.z, i).i;
    let sp = 30; for (let j = 0; j < 50; j += 2) sp = Math.min(sp, Math.sqrt(2.3 / Math.max(curv(i + j), 1e-3) + 2 * 3.5 * j));
    // (the hump before the last hairpin is 1.5 m of earth with a face of one in two: a driver lifts for it, or flies into the wood)
    { const j = (191 - i + N) % N; if (j < 40) sp = Math.min(sp, Math.sqrt(6.5 * 6.5 + 2 * 3.5 * j)); }
    sp = Math.max(5, sp);
    const t = P[(i + 4 + Math.round(Math.abs(car.vx) * 0.3)) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.9 : 0, steer: Math.max(-1, Math.min(1, d * 1.8)) });
    const n0 = rx.laps.length;
    rx.update(car, car.spec.id, car.spec.short, 'kb');
    // (the lap's places ten a second from the line to the line, as its replay has them)
    if (rx.running && !rec) rec = { xs: [], zs: [], k };
    if (rec && !rec.done && (k - rec.k) % 6 === 0) { rec.xs.push(car.x); rec.zs.push(car.z); }
    if (rec && !rec.done && rx.laps.length > n0) { rec.xs.push(car.x); rec.zs.push(car.z); rec.done = true; }
    o.surf[car.surface] = (o.surf[car.surface] || 0) + 1;
    const m = document.querySelector('#rxlap .msg')?.textContent; if (m && !/^OFF THE TRACK \d/.test(m)) msgs.add(m);
  }
  o.laps = rx.laps.slice(laps0).map((l) => ({ ms: l.ms, pen: l.pen || 0, splits: l.splits || null, ty: l.ty, track: l.track }));
  o.msgs = [...msgs];
  o.rec = rec && rec.done ? { xs: rec.xs, zs: rec.zs } : null;
  await new Promise((r) => setTimeout(r, 300));
  o.kartHidden = getComputedStyle(document.querySelector('#lap')).display === 'none';
  o.state = { on: rx.on, running: rx.running, cls: document.body.className, lap: document.querySelector('#lap').className, i };
  o.key = !!localStorage.getItem('kvissuroam.rxLaps.rapla') && !localStorage.getItem('kvissuroam.rxLaps.parnu');
  return o;
}, { secs: 115 });
check('bot laps timed from the line on the gravel', lap.laps.length >= 2 && lap.laps.every((l) => l.ms > 20000 && l.ms < 60000 && l.track === 'rx'), lap.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
check('both checkpoints timed, no penalty on the middle line, gravel tyres noted', lap.laps.every((l) => l.splits?.length === 2 && !l.pen && l.ty === 'gravel'), JSON.stringify(lap.laps));
check('the laps are kept under Rapla\'s own key, the kart lap\'s panel hidden meanwhile', lap.key && lap.kartHidden, JSON.stringify(lap.state));
console.log('     surfaces (frames):', JSON.stringify(lap.surf), ' messages:', lap.msgs.join(' | '));

// the server's judge (worker/rxcheck.js) over that drive, and over a drive round the kart track instead
{
  const { build } = createRequire(import.meta.url)('esbuild');
  const out = await build({ entryPoints: [new URL('../worker/rxcheck.js', import.meta.url).pathname], bundle: true, format: 'esm', write: false, logLevel: 'silent' });
  const mod = await import(`data:text/javascript;base64,${Buffer.from(out.outputFiles[0].text).toString('base64')}`);
  const v = lap.rec ? mod.SM_CHECK.rxCheck(lap.rec.xs, lap.rec.zs, 0) : 'no drive recorded';
  check('the server\'s check takes the bot\'s lap', v === '', v || `${lap.rec.xs.length} places`);
  const loose = lap.rec ? mod.SM_CHECK.rxLoose(lap.rec.xs, lap.rec.zs) : [];
  const share = loose.length ? loose.reduce((a, c) => a + c, 0) / loose.length : 0;
  check('...and judges most of it as loose ground', share > 0.8 && share < 0.99, `${(share * 100).toFixed(0)} % of its places`);
  const KP = JSON.parse(readFileSync(new URL('../src/race/rapla.json', import.meta.url))).pts;
  const kx = [], kz = []; for (let i = 0; i < KP.length; i += 2) { kx.push(KP[i][0]); kz.push(KP[i][1]); }
  const kv = mod.SM_CHECK.rxCheck(kx, kz, 0);
  check('...and refuses a drive round the kart track', kv !== '', kv);
  check('...and the Audru rallycross\'s check still refuses it as its own', mod.rxCheck(lap.rec?.xs || kx, lap.rec?.zs || kz, 0) !== '');
}

// ---- H on the gravel: Rapla's one reset spot for both laps (Martin 17 Dec 2026, src/world/rpl/home.js RAPLA_HOME); KART: the grid
const back = await p.evaluate(async (SM) => {
  const g = __game, car = g.car, q = SM.pts[150], q2 = SM.pts[154];
  g.place({ x: q[0], z: q[1], yaw: Math.atan2(q2[0] - q[0], -(q2[1] - q[1])) });
  for (let k = 0; k < 90; k++) { g.sim(1 / 60, { up: 0.5 }); g.rx.update(car, car.spec.id, car.spec.short, 'kb'); }
  await new Promise((r) => setTimeout(r, 600));
  dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyH', key: 'h', bubbles: true })); dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyH', key: 'h', bubbles: true }));
  await new Promise((r) => setTimeout(r, 1500));
  const h = { x: car.x, z: car.z, y: car.y };
  document.querySelector('[data-act="track-toome"]').click();
  await new Promise((r) => setTimeout(r, 1500));
  const L = (await import('/src/race/circuit.js')).RAPLA_LAP.pts;
  return { h, kart: Math.min(...L.map((t) => Math.hypot(t[0] - car.x, t[1] - car.z))), ky: car.y - g.world.heightAt(car.x, car.z), tyres: g.tyres };
}, SM);
check('H on the gravel puts the car on Rapla\'s reset spot by the bridge\'s far foot', Math.hypot(back.h.x - 17.85, back.h.z - 30.9) < 1, `${back.h.x.toFixed(1)}, ${back.h.z.toFixed(1)}, ${back.h.y.toFixed(2)}`);
check('KART puts it on the kart track, on the ground', back.kart < 6 && back.ky < 0.3, `${back.kart.toFixed(1)} m from its middle line`);
check('no page errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `\n${bad} FAILED` : '\nall hold');
process.exit(bad ? 1 : 0);
