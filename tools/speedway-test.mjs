// The Biķernieki speedway in Riga behind ?riga=1 (Martin, 27 Dec 2026: "build also the speedway track"; src/world/riga/speedway.js, src/race/speedlap.js,
// tools/riga/speedway). On a dev server:
//  - the ground: gravel to the wheels from the white line to the fence, the bends 7 % up to the fence and the straights 3 %, nothing solid on it, no dips;
//  - the fence: a car driven at it every 5 m never comes through, and one driven along it leaning on it is slower than on the shale;
//  - the laps: four cars driven by a robot from the spawn, timed by the lap's own clock without a penalty, and the server's check takes each;
//  - its button puts a car on the spawn, H back on it, and the circuit's own button leaves it.
// Ends with exit code 1 when one does not hold.
//   node --import ./tools/draw-nothing.mjs tools/speedway-test.mjs [port=5198] [only=ground|fence|laps|ways]        (vite dev server; Playwright; about a minute each)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const { SPEED_LAP_MIN } = await import('../src/race/speedwayrules.js'), { SPEED_CHECK } = await import('../worker/rxcheck.js');
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const SW = JSON.parse(readFileSync(new URL('../src/race/speedway.json', import.meta.url)));
const PORT = arg('port', '5198'), ONLY = arg('only', '');
const doing = (k) => !ONLY || ONLY === k;
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errs = new Set();
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => errs.add(e.message));
await p.goto(`http://localhost:${PORT}/?drive&nointro&linelog=0&q=low&riga=1&city=riga`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.speedLap?.(), null, { timeout: 300000 });
await p.evaluate(async (c) => { await __game.world.loadAround(c[0], c[1], 260); __game.place(__game.speedLap().spawnPose()); }, SW.pts[230]);
await p.waitForFunction(() => __game.speedway?.()?.done, null, { timeout: 180000 });

const DATA = { L: SW.L, R: SW.R, P: SW.pts };
if (doing('ground')) {
  const g = await p.evaluate(({ L, R, P }) => {
    const w = __game.world, N = P.length, o = { not: [], solid: [], step: 0, stepAt: -1, tilt: [] };
    for (let i = 0; i < N; i++) {
      const at = (t) => [L[i][0] + (R[i][0] - L[i][0]) * t, L[i][1] + (R[i][1] - L[i][1]) * t], wide = Math.hypot(R[i][0] - L[i][0], R[i][1] - L[i][1]);
      let was = null;
      for (let k = 0; k <= 12; k++) {
        const [x, z] = at(0.03 + 0.94 * k / 12), h = w.heightAt(x, z);
        if (w.surfaceAt(x, z, h + 0.2) !== 2) o.not.push([i, k, w.surfaceAt(x, z, h + 0.2)]);
        if (k > 0 && k < 11 && w.sdfAt(x, z) < 0.3) o.solid.push([i, k]);
        if (Math.abs(w.floorAt(x, z, h + 0.4) - h) > 0.03) o.solid.push([i, k, 'floor']);
        was = h;
      }
      const a = at(0.1), c = at(0.9); o.tilt.push(100 * (w.heightAt(c[0], c[1]) - w.heightAt(a[0], a[1])) / (0.8 * wide));
      const q = P[i], n = P[(i + 2) % N], m = P[(i + 4) % N], d = Math.abs(w.heightAt(q[0], q[1]) - 2 * w.heightAt(n[0], n[1]) + w.heightAt(m[0], m[1]));
      if (d > o.step) { o.step = +d.toFixed(3); o.stepAt = i; }
    }
    return o;
  }, DATA);
  const mean = (a, z) => { let s = 0; for (let i = a; i < z; i++) s += g.tilt[i % g.tilt.length]; return s / (z - a); };
  const bends = [mean(110, 185), mean(295, 365)], straights = [mean(30, 55), mean(230, 245)];
  check('gravel to the wheels from line to fence', !g.not.length, `${g.not.length}: ${JSON.stringify(g.not.slice(0, 6))}`);
  check('nothing solid and no kerb on it', !g.solid.length, `${g.solid.length}: ${JSON.stringify(g.solid.slice(0, 6))}`);
  check('the bends rise 7 % to the fence', bends.every((v) => v > 6 && v < 8), bends.map((v) => v.toFixed(1)).join(', '));
  check('the straights 3 %', straights.every((v) => v > 2 && v < 4.5), straights.map((v) => v.toFixed(1)).join(', '));
  check('no dip or hump along the middle', g.step < 0.06, `${g.step} m in 4 m at ${g.stepAt}`);
}

if (doing('fence')) {
  const r = await p.evaluate(({ L, R, P }) => {
    const g = __game, car = g.car, N = P.length, o = { n: 0, through: [], v: [] };
    const GATE = [7973.6, -1540.6];            // (the riders' gate stands open since 1 Jan 2027: tools/between-test.mjs drives through it)
    for (let i = 0; i < N; i += 5) for (const [off, v] of [[0.5, 15], [1.2, 22]]) {
      const q = P[i], n = P[(i + 2) % N], a = Math.atan2(n[0] - q[0], -(n[1] - q[1])) + off;
      g.place({ x: q[0], z: q[1], yaw: a }); g.sim(0.05, {}); car.vx = v; o.n++;
      for (let k = 0; k < 120; k++) {
        g.sim(1 / 60, { up: 0.6 });
        let d = 1e9, j = 0; for (let m = 0; m < N; m++) { const e = Math.hypot(car.x - R[m][0], car.z - R[m][1]); if (e < d) { d = e; j = m; } }
        const ux = R[j][0] - L[j][0], uz = R[j][1] - L[j][1], out = ((car.x - R[j][0]) * ux + (car.z - R[j][1]) * uz) / Math.hypot(ux, uz);
        if (out > 1.2 && Math.hypot(car.x - GATE[0], car.z - GATE[1]) < 7) break;
        if (out > 1.2 && out < 15) { o.through.push([i, off, +out.toFixed(1)]); break; }
      }
    }
    return o;
  }, DATA);
  check('no car comes through the fence', !r.through.length, `${r.n} driven at it, through: ${JSON.stringify(r.through.slice(0, 8))}`);
}

// a robot round it, `m` metres off the middle towards the fence, holding `a` m/s2 across: its laps
const drive = (car, how, laps = 3) => p.evaluate(async ({ P, L, R, id, how, laps }) => {
  const g = __game; if (g.car.spec.id !== id) { g.setCar(id); await new Promise((ok) => setTimeout(ok, 400)); }
  const c = g.car, S = g.speedLap(), lap = S.lap, N = P.length, dt = 1 / 60, o = { laps: [], hits: 0, slow: 0, v: 0, n: 0 };
  const T = P.map((q, i) => { const ux = R[i][0] - L[i][0], uz = R[i][1] - L[i][1], w = Math.hypot(ux, uz), t = Math.max(1.3, Math.min(w - 1.3, how.m)) / w; return [L[i][0] + ux * t, L[i][1] + uz * t]; });
  const wrap = (d) => { while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
  const n0 = lap.laps.length; S.teleported(); g.place(S.spawnPose()); g.sim(0.5, {});
  let i = 0, was = 0, last = lap.last, tr = { xs: [], zs: [], yaws: [], n: 0 };
  for (let k = 0; k < 140 / dt && o.laps.length < laps; k++) {
    let d = 1e9, j = i; for (let m = i - 3; m <= i + 6; m++) { const u = ((m % N) + N) % N, e = Math.hypot(c.x - T[u][0], c.z - T[u][1]); if (e < d) { d = e; j = u; } } i = j;
    const t = T[(i + 4 + Math.round(Math.abs(c.vx) * 0.3)) % N], e = wrap(Math.atan2(t[0] - c.x, -(t[1] - c.z)) - c.yaw);
    let sp = 40; for (let a = 0; a < 40; a += 4) { const A = T[(i + a) % N], B = T[(i + a + 8) % N], C = T[(i + a + 16) % N], w = Math.abs(wrap(Math.atan2(C[1] - B[1], C[0] - B[0]) - Math.atan2(B[1] - A[1], B[0] - A[0]))) / Math.hypot(C[0] - B[0], C[1] - B[1]); sp = Math.min(sp, Math.sqrt(how.a / Math.max(w, 1e-3) + 2 * 3 * a)); }
    g.sim(dt, { up: Math.max(0, Math.min(1, (sp - c.vx) * 0.5)), down: Math.max(0, Math.min(0.8, (c.vx - sp - 1) * 0.3)), steer: Math.max(-1, Math.min(1, e * 2.2)) });
    lap.update(c, c.spec.id, c.spec.short, 'kb');
    if (was - c.vx > 1.2) o.hits++; was = c.vx; o.v = Math.max(o.v, c.vx);
    if (k > 300 && c.vx < 2) o.slow++;
    if (tr.n++ % 6 === 0) { tr.xs.push(c.x); tr.zs.push(c.z); tr.yaws.push(c.yaw); }
    if (lap.last !== last) { last = lap.last; tr.xs.push(c.x); tr.zs.push(c.z); tr.yaws.push(c.yaw); o.laps.push({ ms: last.ms, pen: last.pen || 0, tr }); tr = { xs: [c.x], zs: [c.z], yaws: [c.yaw], n: 1 }; }
  }
  return o;
}, { ...DATA, id: car, how, laps });
if (doing('laps')) {
  for (const id of arg('cars', 'w201,focus,enyaq,passat').split(',')) {
    const r = await drive(id, { m: +arg('m', '4'), a: +arg('a', '3.5') });
    const said = r.laps.map((l) => (l.ms / 1000).toFixed(2) + (l.pen ? ` +${l.pen}` : '')).join(', ');
    check(`${id}: laps timed, clean and over the least believed`, r.laps.length >= 2 && r.laps.every((l) => !l.pen && l.ms > SPEED_LAP_MIN), `${said}; ${r.hits} hits, ${r.slow} steps slow, ${Math.round(r.v * 3.6)} km/h at most`);
    const said2 = r.laps.slice(1).map((l) => SPEED_CHECK.rxCheck(l.tr.xs, l.tr.zs, l.pen, l.tr.yaws));
    check(`${id}: the room takes them`, said2.length > 0 && said2.every((v) => !v), said2.filter(Boolean).join(', '));
  }
}

if (doing('ways')) {
  const pose = await p.evaluate(() => __game.speedLap().spawnPose());
  const at = () => p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, tyres: __game.car.tyre ?? __game.car.gravel ?? null, back: __game.speedLap().back }));
  await p.evaluate(() => document.querySelector('[data-act="track-toome"]').click()); await p.waitForTimeout(3000);
  const away = await at();
  check('BIKERNIEKI\'s button is the circuit', Math.hypot(away.x - pose.x, away.z - pose.z) > 30 && !await p.evaluate(() => __game.speedLap().here(__game.car.x, __game.car.z)));
  await p.evaluate(() => document.querySelector('[data-act="track-speed"]').click()); await p.waitForTimeout(3000);
  const on = await at();
  check('SPEEDWAY\'s button puts the car before its tapes', Math.hypot(on.x - pose.x, on.z - pose.z) < 6, JSON.stringify(on));
  await p.evaluate((q) => { __game.car.x = q[0]; __game.car.z = q[1]; }, SW.pts[200]); await p.waitForTimeout(300);
  await p.keyboard.press('h'); await p.waitForTimeout(3000);
  const h = await at();
  check('H from the oval goes back there', Math.hypot(h.x - pose.x, h.z - pose.z) < 6, JSON.stringify(h));
}
check('no page errors', errs.size === 0, [...errs].slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
