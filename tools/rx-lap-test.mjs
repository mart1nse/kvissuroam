// The Audru rallycross in the real game (Pärnu, ?audru=1): the spawn on the start corridor's line, the gravel between
// Martin's lines and its blends (look: the ground's paint; feel: world.gravelAt and the car's surface), the tyre walls
// (src/world/prn/rallycross.js), no circuit cones on the course, and laps driven by a bot round the course's middle
// line through the lap clock and rules (src/race/rxlap.js, rxrules.js).
//   node tools/rx-lap-test.mjs [car] [shots dir]        (vite dev server on :5173, Playwright; Q='&off=100': as a stealth page)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const carId = process.argv[2] || 'focus';
const shots = process.argv[3] || '';
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 960, height: 540 } });
// (a made-up server: the drives the page logs, src/race/laplines.js LINE_RX, are caught here)
const lines = [];
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', async (r) => {
  const u = new URL(r.request().url()), q = u.pathname;
  if (q === '/api/ticket') return r.fulfill({ json: { key: `${Date.now().toString(36)}.0123456789abcdef.${'a'.repeat(27)}` } });
  if (q === '/api/line') { lines.push(r.request().postDataJSON()); return r.fulfill({ json: { ok: true } }); }
  return r.fulfill({ json: {} });
});
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5173}/?drive&nointro&audru=1&city=parnu&linelog=1${process.env.Q || ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
await p.evaluate(async (id) => { if (__game.car.spec.id !== id) await __game.setCar?.(id); }, carId).catch(() => {});
await p.waitForTimeout(3000);

// the RALLYCROSS button: onto the corridor's line
await p.click('[data-act="track-rx"]');
await p.waitForTimeout(500);
const sp = await p.evaluate(async () => { const R = await import('/src/race/rxrules.js'); const s = R.spawnPose(), c = __game.car; return { s, x: c.x, z: c.z, yaw: c.yaw }; });
check(Math.hypot(sp.x - sp.s.x, sp.z - sp.s.z) < 0.5 && Math.abs(sp.yaw - sp.s.yaw) < 0.05, 'RALLYCROSS button: on the gravel before the line, facing it', `${sp.x.toFixed(1)}, ${sp.z.toFixed(1)} yaw ${sp.yaw.toFixed(2)}`);
// (gravel tyres on there, Martin 8 Dec 2026)
{ await p.waitForTimeout(1500); const ty = await p.evaluate(() => __game.car.tyres); check(ty === 'gravel', 'RALLYCROSS button: gravel tyres on', ty); }
await p.waitForFunction(() => __game.rxPlace()?.info().done, null, { timeout: 120000 }).catch(() => {});
const info = await p.evaluate(() => __game.rxPlace().info());
check(info.done && info.stacks > 120, 'tyre walls and finish line built', JSON.stringify(info));
{
  await p.waitForTimeout(1500);
  const pn = await p.evaluate(() => ({ rx: !document.querySelector('#rxlap').classList.contains('hidden'), lap: getComputedStyle(document.querySelector('#lap')).display }));
  check(pn.rx && pn.lap === 'none', 'at the spawn: the RALLYCROSS panel, not the circuit\'s', JSON.stringify(pn));
}
// the circuit's mouth cones (79 before the rallycross): none inside the course or the corridor
await p.waitForFunction(() => __game.audru()?.info?.().cones > 0, null, { timeout: 120000 }).catch(() => {});
const cones = await p.evaluate(() => __game.audru()?.info?.());
check(cones && cones.cones > 50 && cones.cones < 79, 'circuit mouth cones: those on the rallycross left out', `${cones?.cones} of 79`);

// the gravel: along the middle and across, and the car's surface on it
const g = await p.evaluate(async () => {
  const RX = (await import('/src/race/audrurx.json')).default, w = __game.world;
  const [G0, G1] = RX.gravel, at = (s) => RX.pts[Math.round(s)];
  const mid = []; for (let s = G0 + 6; s < G1 - 6; s += 3) mid.push(w.gravelAt(...at(s)));
  const tar = []; for (let s = 0; s < RX.pts.length; s += 3) if (s < G0 - 6 || s > G1 + 6) tar.push(w.gravelAt(...at(s)));
  const blend = [-5, -2.5, 0, 2.5, 5].map((d) => [w.gravelAt(...at(G0 + d)), w.gravelAt(...at(G1 - d))].map((v) => +v.toFixed(2)));
  // past a border on the gravel (Martin 9 Dec 2026: the grip follows the patches thrown out onto the grass): on a bend's
  // inside 1.5 m out none (its edge clear cut), anywhere 4.5 m out none, and a patch's middle gravel; (9 Dec 09:04) on a
  // bend's inside the gravel fades out over about 1 m (09:30 "wider"): some at 0.2 m out
  const RC = await import('/src/world/prn/rallycross.js');
  let inside = 0, far = 0, n = 0, ni = 0, fade = 0;
  for (let s = G0 + 6; s < G1 - 6; s += 3) {
    const i = Math.round(s);
    for (const [side, B] of [['L', RX.L], ['R', RX.R]]) {
      const dx = B[i][0] - RX.pts[i][0], dz = B[i][1] - RX.pts[i][1], l = Math.hypot(dx, dz);
      if (RC.insideAt(side, i) > 0.95) { inside = Math.max(inside, w.gravelAt(B[i][0] + dx / l * 1.5, B[i][1] + dz / l * 1.5)); fade += w.gravelAt(B[i][0] + dx / l * 0.2, B[i][1] + dz / l * 0.2); ni++; }
      far = Math.max(far, w.gravelAt(B[i][0] + dx / l * 4.5, B[i][1] + dz / l * 4.5)); n++;
    }
  }
  const pt = RC.EDGE_PATCHES, onPatch = pt.filter((q) => w.gravelAt(q.x, q.z) > 0.5).length;
  return { midMin: Math.min(...mid), tarMax: Math.max(...tar), blend, inside, ni, fade: fade / Math.max(1, ni), far, n, patches: pt.length, onPatch };
});
check(g.midMin > 0.99, 'gravel all along between the lines', `least ${g.midMin.toFixed(2)}`);
check(g.tarMax < 0.01, 'no gravel on the tarmac parts', `most ${g.tarMax.toFixed(2)}`);
check(g.inside < 0.01, 'a bend\'s inside, 1.5 m past the line: no gravel', `most ${g.inside.toFixed(2)} over ${g.ni}`);
check(g.fade > 0.3 && g.fade < 0.9, 'a bend\'s inside, 0.2 m past the line: the gravel fading out', `mean ${g.fade.toFixed(2)}`);
check(g.far < 0.01, '4.5 m past the lines: no gravel', `most ${g.far.toFixed(2)} over ${g.n}`);
check(g.patches > 500 && g.onPatch > g.patches * 0.95, 'the patches thrown out onto the grass are gravel under the wheels', `${g.onPatch} of ${g.patches}`);
// the tarmac parts: paved all across (the link road after the gravel is grass in the map's own classes)
const tar = await p.evaluate(async () => {
  const RX = (await import('/src/race/audrurx.json')).default, w = __game.world, [G0, G1] = RX.gravel;
  const bad = [];
  for (let i = 0; i < RX.pts.length; i += 3) {
    if (i > G0 - 12 && i < G1 + 12) continue;
    for (let k = 1; k < 8; k++) { const x = RX.L[i][0] + (RX.R[i][0] - RX.L[i][0]) * k / 8, z = RX.L[i][1] + (RX.R[i][1] - RX.L[i][1]) * k / 8, sc = w.surfaceAt(x, z); if (sc !== 1) bad.push(`${i}:${sc}`); }
  }
  return bad;
});
check(tar.length === 0, 'tarmac parts paved across', tar.slice(0, 12).join(' '));
console.log('     blends (in -5, -2.5, 0, +2.5, +5 m from each end):', JSON.stringify(g.blend));

// a bot round the middle line, at a speed for the bend ahead, flying laps from the corridor
const lap = await p.evaluate(async ({ secs }) => {
  const R = await import('/src/race/rxrules.js');
  const g = __game, car = g.car, rx = g.rx, dt = 1 / 60, P = R.P, N = R.N;
  const curv = (i) => { const a = P[(i - 6 + N) % N], b = P[i % N], c = P[(i + 6) % N]; const h1 = Math.atan2(b[1] - a[1], b[0] - a[0]), h2 = Math.atan2(c[1] - b[1], c[0] - b[0]); let d = h2 - h1; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / 12; };
  const start = N - 60;
  g.place({ x: P[start][0], z: P[start][1], yaw: Math.atan2(P[start + 3][0] - P[start][0], -(P[start + 3][1] - P[start][1])) });
  const laps0 = rx.laps.length, out = { cancels: [], surf: {}, hit: 0, pens: 0 };
  let i = start, prevSp = 0, sawRun = false;
  const msgs = new Set();
  // (gravel tyres since 8 Dec 2026: they squirm on the tarmac, so the bot takes the bends a little slower and steers softer)
  const bend = car.tyres === 'gravel' ? 1.8 : 2.2, gain = car.tyres === 'gravel' ? 1.6 : 2.4;
  for (let k = 0; k < secs / dt; k++) {
    i = R.where(car.x, car.z, i).i;
    // (each point ahead: the speed its bend allows on gravel's grip, and what braking at 3 m/s2 from here leaves)
    let sp = 24; for (let j = 0; j < 60; j += 2) sp = Math.min(sp, Math.sqrt(bend / Math.max(curv(i + j), 1e-3) + 2 * 3 * j));
    sp = Math.max(5, sp);
    const t = P[(i + 5 + Math.round(Math.abs(car.vx) * 0.3)) % N], want = Math.atan2(t[0] - car.x, -(t[1] - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.5)), down: car.vx > sp + 1.5 ? 0.9 : 0, steer: Math.max(-1, Math.min(1, d * gain)) });
    rx.update(car, car.spec.id, car.spec.short, 'kb');
    out.surf[car.surface] = (out.surf[car.surface] || 0) + 1;
    if (Math.abs(car.vx) < prevSp - 4) out.hit++;
    prevSp = Math.abs(car.vx);
    if (rx.running) sawRun = true;
    const m = document.querySelector('#rxlap .msg')?.textContent; if (m) msgs.add(m);
  }
  out.laps = rx.laps.slice(laps0).map((l) => (l.ms / 1000).toFixed(2) + (l.splits ? ` (cp ${l.splits.map((v) => (v / 1000).toFixed(2)).join(' / ')})` : ''));
  out.sawRun = sawRun; out.msgs = [...msgs].slice(0, 8);
  out.panel = !document.querySelector('#rxlap').classList.contains('hidden');
  out.lapHidden = getComputedStyle(document.querySelector('#lap')).display === 'none';
  return out;
}, { secs: 200 });
check(lap.laps.length >= 2, 'bot laps timed from the red line', lap.laps.join(', '));
check(lap.panel && lap.lapHidden, 'RALLYCROSS panel shows, the circuit panel hides', `panel ${lap.panel}, circuit hidden ${lap.lapHidden}`);
check(lap.hit === 0, 'no wall or tyre met along the middle', `${lap.hit}`);
console.log('     surfaces (frames):', JSON.stringify(lap.surf), ' messages:', lap.msgs.join(' | '));

// a short cut: from the gravel straight past the finish line to the top bend across the grass
const cut = await p.evaluate(async () => {
  const R = await import('/src/race/rxrules.js');
  const st = R.newLap(), a = R.P[160], c = R.P[400]; st.i = 160; st.sec = R.where(a[0], a[1]).sec; st.secs = 1;
  let ev = null;
  for (let s = 0; s <= 1; s += 0.002) { ev = R.judgeStep(st, a[0] + (c[0] - a[0]) * s, a[1] + (c[1] - a[1]) * s, 0.02); if (ev?.cancel) break; }
  return ev;
});
check(!!cut?.cancel, 'straight across the infield: lap cancelled', cut?.cancel);

// a tyre wall: into it at 30 km/h square on (more of the walls: tools/rx-tyre-wall-test.mjs)
const ty = await p.evaluate(async () => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car;
  const row = RX.walls[2].pts, m = row[row.length >> 1], a = row[0], c = row[row.length - 1];
  const tx = c[0] - a[0], tz = c[1] - a[1], l = Math.hypot(tx, tz), nx = -tz / l, nz = tx / l;
  // from the side the course is on (the middle line's nearer side)
  let best = Infinity, bi = 0; for (let i = 0; i < RX.pts.length; i++) { const d = Math.hypot(RX.pts[i][0] - m[0], RX.pts[i][1] - m[1]); if (d < best) { best = d; bi = i; } }
  const s = (RX.pts[bi][0] - m[0]) * nx + (RX.pts[bi][1] - m[1]) * nz > 0 ? 1 : -1;
  const x0 = m[0] + nx * s * 8, z0 = m[1] + nz * s * 8;
  g.place({ x: x0, z: z0, yaw: Math.atan2(-nx * s, nz * s) });
  // (the stacks as the game has them each frame: rallycross.js tick)
  g.rxPlace().mend();
  car.vx = 30 / 3.6;
  let minD = Infinity, roll = 0, top = car.y;
  for (let k = 0; k < 120; k++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); minD = Math.min(minD, Math.hypot(car.x - m[0], car.z - m[1])); roll = Math.max(roll, Math.abs(car.roll), Math.abs(car.pitch)); top = Math.max(top, car.y); }
  return { minD, roll: roll * 57.3, v: Math.abs(car.vx) * 3.6 };
});
check(ty.minD > 1.2, 'tyre wall stops a car driven into it at 30 km/h', `nearest ${ty.minD.toFixed(2)} m to the row's middle, rocked ${ty.roll.toFixed(1)} deg, ${ty.v.toFixed(0)} km/h after`);

// the drives logged: each timed lap's, track 'rx', its own length; the lap running when the car was put at the tyres, given up
await p.waitForTimeout(3000);
{
  const { unpack, unb64 } = await import(new URL('../src/race/replay.js', import.meta.url).href);
  const rx = lines.filter((l) => l.track === 'rx'), full = rx.filter((l) => !l.part), part = rx.filter((l) => l.part);
  for (const l of full) l.d = await unpack(unb64(l.z));
  const lens = full.map((l) => `${(l.ms / 1000).toFixed(2)} s, drive ${(l.d.ms / 1000).toFixed(2)} s, ${l.d.n} samples`);
  check(full.length >= 2 && full.every((l) => Math.abs(l.d.ms - (l.ms - (l.pen || 0) * 1000)) < 1000 && l.d.n > 400), 'each lap\'s drive logged as track rx', lens.join(' · '));
  check(part.length >= 1 && part.every((l) => l.ms >= 5000), 'the lap given up logged with why', part.map((l) => `${l.part} ${(l.ms / 1000).toFixed(1)} s`).join(', '));
  check(lines.every((l) => l.track === 'rx'), 'nothing else sent', lines.map((l) => l.track || 'lap').join(','));
}

// pictures
if (shots) {
  const fs = await import('fs');
  fs.mkdirSync(shots, { recursive: true });
  const views = [
    ['spawn', null],
    ['blend-in', 70], ['gravel-straight', 160], ['top-bend', 330], ['blend-out', 515], ['hook', 40],
  ];
  for (const [name, s] of views) {
    await p.evaluate(async (s) => {
      const R = await import('/src/race/rxrules.js');
      if (s == null) { __game.goRx(); return; }
      const P = R.P, a = P[s], c = P[s + 4];
      __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
    }, s);
    await p.waitForTimeout(4500);
    await p.screenshot({ path: `${shots}/${name}.png` });
  }
}
console.log(fails ? `${fails} FAILED` : 'all ok');
await b.close();
process.exit(fails ? 1 : 0);
