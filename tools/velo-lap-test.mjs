// The Pirita velodrome's lap in the real game (Tallinn): a driver held on a line round the oval by the game's own
// physics (__game.sim), the lap clock and rules on the page (src/race/velolap.js) and the server's check of its drive
// (worker/velocheck.js, and the car check of src/race/plausible.js with the banking's grip).
//   node tools/velo-lap-test.mjs [car]        (vite dev server on :5173, Playwright)
// Checks: laps at the middle of the track at 70 and 110 km/h are timed and pass the server's checks; a car over the
// top of the banking in a bend comes down the bank behind it and back up without meeting a wall; a car over the
// outside line on a straight is charged; the surface along the lines has no steps (lumps).
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const carId = process.argv[2] || 'e30';
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async (id) => { if (__game.car.spec.id !== id) __game.setCar?.(id); }, carId).catch(() => {});
// to the velodrome, and wait for it to build
await p.evaluate(async () => { const g = __game; await g.world.loadAround(-849, -10, 300); g.place({ x: -849.67 + 13 * 0.6917 + 35 * 0.7222, z: -9.96 + 13 * -0.7222 + 35 * 0.6917, yaw: 0 }); });
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 180000 }).catch(() => console.log('velodrome not built'));
await p.waitForTimeout(8000);

// drive: s(t) across the track (0 inside .. 1 outside, past 1 over the top), speed km/h, for `secs` of game time
const drive = (spec) => p.evaluate(async ({ line, kmh, secs, t0 }) => {
  const R = await import('/src/race/velorules.js');
  const g = __game, car = g.car, velo = g.velo, dt = 1 / 60;
  const sOf = new Function('t', `return ${line};`), kOf = new Function('t', `return ${kmh};`);
  const at = (t) => { const s = sOf(t), ri = R.se(t, R.IN), ro = R.se(t, R.OUT), d = s <= 1 ? ri + (ro - ri) * s : ro + (s - 1); return R.toXZ(d * Math.cos(t), d * Math.sin(t)); };
  // put the car on the line at angle t0 facing the way round (t falling)
  const [x0, z0] = at(t0), [x1, z1] = at(t0 - 0.02);
  g.place({ x: x0, z: z0, yaw: Math.atan2(x1 - x0, -(z1 - z0)) });
  car.vx = kOf(t0) / 3.6 * 0.8;
  const out = { xs: [], zs: [], ys: [], laps: [], pens: 0, cancel: '', maxStep: 0, hit: 0 };
  const laps0 = velo.laps.length;
  let next = 0, prevY = car.y, prevSp = Math.abs(car.vx);
  for (let k = 0; k < secs / dt; k++) {
    const [u, v] = R.toUV(car.x, car.z), t = Math.atan2(v, u);
    const [tx, tz] = at(t - 12 / Math.max(20, R.se(t, R.OUT)));
    const want = Math.atan2(tx - car.x, -(tz - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    const sp = Math.min(kOf(t), kOf(t - 0.35)) / 3.6;          // (slowing ahead of a bend)
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - car.vx) * 0.6)), down: car.vx > sp + 1.5 ? 0.8 : 0, steer: Math.max(-1, Math.min(1, d * 2.2)) });
    velo.update(car, car.spec.id, car.spec.short, 'kb');
    if (Math.abs(car.vx) < prevSp - 4) out.hit++;               // (a sudden loss of speed: a wall)
    prevSp = Math.abs(car.vx);
    if (Math.abs(car.y - prevY) > out.maxStep) { out.maxStep = Math.abs(car.y - prevY); const w = R.where(car.x, car.z); out.stepAt = `u ${w.u.toFixed(1)} v ${w.v.toFixed(1)} out ${w.dout.toFixed(1)} m, ${(Math.abs(car.vx) * 3.6).toFixed(0)} km/h`; }
    prevY = car.y;
    { const w = R.where(car.x, car.z); if (w.straight) out.outMax = Math.max(out.outMax ?? -99, w.dout); }
    if (car.time >= next) { next = car.time + 0.1; out.xs.push(car.x); out.zs.push(car.z); out.ys.push(car.y); }
  }
  out.laps = velo.laps.slice(laps0);
  out.running = velo.running;
  return out;
}, spec);

// a lap's drive as the server would get it (from the line to the line, 0.1 s apart) and its check
const serverCheck = (lap) => p.evaluate(async ({ lap }) => {
  const g = __game, rec = g.velo._lastTrace;
  if (!rec) return 'no trace';
  const { veloCheck } = await import('/worker/velocheck.js');
  const P = await import('/src/race/plausible.js');
  const n = rec.n, F = 21, xs = [], zs = [], ys = [];
  for (let i = 0; i < n; i++) { xs.push(rec.data[i * F] / 100); zs.push(rec.data[i * F + 1] / 100); ys.push(rec.data[i * F + 2] / 100); }
  const v = veloCheck(xs, zs, lap.pen || 0);
  const it = P.carLimitsSteps(g.car.spec); let r; do r = it.next(); while (!r.done);
  const j = P.judgeDrive(xs, zs, ys, r.value, { noGas: true, grip: 2.4 });
  const flat = P.judgeDrive(xs, zs, ys, r.value, { noGas: true });
  return `${v || 'velo ok'} · car ${j.why || 'ok'} (grip over ${j.grip} s; on the flat's grip: ${flat.grip} s)`;
}, { lap });

// (the speed the bot holds: on the straights and, slower, through the bends, |cos t| over 0.55; the car's grip, not a
// wall, keeps it on the track now)
for (const [kmh, bend] of [[60, 60], [100, 62]]) {
  const r = await drive({ line: '0.45', kmh: `Math.abs(Math.cos(t)) > 0.55 ? ${bend} : ${kmh}`, secs: 45, t0: 1.3 });
  check(r.laps.length >= 1, `${kmh} km/h round the middle: laps timed`, r.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', '));
  check(r.laps.every((l) => !l.pen), `${kmh} km/h: no penalties`);
  // (at the finish the time with its gaps to your best (ME) and the record (BEST), as a Pirita-Kose lap's)
  { const fin = await p.evaluate(() => document.querySelector('#velosplit')?.textContent || ''); check(/^FINISH\d:\d\d\.\d{3}/.test(fin) && /ME[^\d]*\d\.\d{3}/.test(fin), `${kmh} km/h: the finish shows its time and gaps, to the thousandth`, fin); }
  // (the split at half the lap: its line is the finish line's mirror, so at an even pace it comes at half the time)
  check(r.laps.length && r.laps.every((l) => l.cp === '50' && l.splits?.length === 1 && Math.abs(l.splits[0] / l.ms - 0.5) < 0.03), `${kmh} km/h: the half-lap split at half the time`, r.laps.map((l) => `${l.splits?.[0]} of ${l.ms} ms`).join(', '));
  check(r.maxStep < 0.25, `${kmh} km/h: no steps in the surface`, `largest ${r.maxStep.toFixed(2)} m in a frame`);
  check(r.hit === 0, `${kmh} km/h: nothing hit`, `${r.hit}`);
  if (r.laps.length) { const c = await serverCheck(r.laps.at(-1)); check(/^velo ok · car ok/.test(c), `${kmh} km/h: the server takes the lap`, c); }
}
{
  // the lap times board on the velodrome: its tab, the times to the thousandth (Martin 1 Dec 2026)
  const t = await p.evaluate(async () => { __game.board().show(); await new Promise((r) => setTimeout(r, 600)); const h = [...document.querySelectorAll('h2')].find((e) => /VELODROME/.test(e.textContent)); const txt = h?.parentElement?.textContent || ''; __game.board().hide(); return txt; });
  const times = t.match(/\d:\d\d\.\d+/g) || [];
  check(times.length > 0 && times.every((x) => /\.\d{3}$/.test(x)), 'the board\'s velodrome times to the thousandth', times.slice(0, 4).join(' '));
}
{
  // over the top in the east bend (t near 0), 3 m down the bank behind it, back onto the track
  const r = await drive({ line: 'Math.cos(t) > 0.9 ? 1 + 3 * (Math.cos(t) - 0.9) * 10 : 0.6', kmh: '50', secs: 60, t0: 1.3 });
  check(r.hit === 0, 'over the top in a bend and back: nothing hit', `${r.hit}`);
  check(r.maxStep < 0.3, 'over the top: a smooth edge, no step', `largest ${r.maxStep.toFixed(2)} m at ${r.stepAt}`);
  check(r.laps.length >= 1 && r.laps.every((l) => !l.pen), 'and the laps are free of penalties', `${r.running ? 'a lap running' : 'none running'}; ` + r.laps.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''}`).join(', '));
}
{
  // all the way round 2.5 m behind the top in both bends (over the covered tunnels too) and just under it along the
  // stands: the outside edge is one smooth oval with nothing to hit (Martin, 1 Dec 2026)
  const r = await drive({ line: 'Math.abs(Math.cos(t)) > 0.72 ? 1 + 2.5 : 0.9', kmh: 'Math.abs(Math.cos(t)) > 0.72 ? 35 : 50', secs: 70, t0: 1.3 });
  check(r.hit === 0, 'behind the top all round: nothing hit', `${r.hit}`);
  check(r.maxStep < 0.3, 'behind the top all round: no step', `largest ${r.maxStep.toFixed(2)} m at ${r.stepAt}`);
}
{
  // over the outside line on the far straight (t near -pi/2): just over (the stand's front no longer holds a car
  // off: #1244)
  const r = await drive({ line: 'Math.sin(t) < -0.9 ? 1.05 : 0.6', kmh: '55', secs: 30, t0: 1.3 });
  check(r.laps.some((l) => l.pen === 2), 'over the outside line on the far straight: +2 s', `${r.outMax?.toFixed(2)} m out at most; ` + r.laps.map((l) => `${(l.ms / 1000).toFixed(2)}${l.pen ? ` +${l.pen}` : ''}`).join(', '));
}
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
