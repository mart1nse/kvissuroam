// What stands on a track for one of its laps alone is there round the lap that is watched (Martin, 31 Dec 2026: "so if i watch the RX replay there are RX props
// shown. it is ok if the players tires etc had moved but in replay he drives thourgh them"): Ahvenisto's and Biķernieki's rows of tyres on the circuit's road, the gravel's
// front, and every track's glowing edges. Made-up replays round the courses' middles, played by the page's own way in, our own car parked elsewhere or right where a row comes up:
//  there from a replay's first frames, wound on, paused and at its end; none of them solid; gone round the circuit's replay, also with our own car on the rallycross's
//  way; one replay straight after another; and with the watching over all is our own car's again, which has not been moved, thrown or stopped by any of it.
//   node --import ./tools/draw-nothing.mjs tools/replay-props-test.mjs [city=hameenlinna|riga|parnu|rapla] [port=5198] [touch]     (dev server, a minute a city; side by side)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const [k, v = '1'] = a.split('='); return [k, v]; })), city = arg.city || 'hameenlinna';
const J = (n) => JSON.parse(readFileSync(new URL(`../src/race/${n}.json`, import.meta.url)));
const C = { hameenlinna: { q: '', main: 'ahvenisto', rx: 'ahvrx', rows: 1, row: 240 }, riga: { q: '&riga=1', main: 'bikernieki', rx: 'bikrx', rows: 1, speed: 'speedway' }, parnu: { q: '', main: 'audru', rx: 'audrurx' }, rapla: { q: '', main: 'rapla', rx: 'raplasm' } }[city];
let bad = 0;
const check = (ok, name, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note !== '' ? `  (${typeof note === 'string' ? note : JSON.stringify(note)})` : ''}`); if (!ok) bad++; };
// a drive round a course's middle at some 20 m/s, a sample each 0.1 s, as the recorder writes them down
const drive = (name) => {
  const P = J(name).pts, at = [0]; for (let i = 1; i <= P.length; i++) { const a = P[i - 1], c = P[i % P.length]; at.push(at[i - 1] + Math.hypot(c[0] - a[0], c[1] - a[1])); }
  const out = []; let i = 0;
  for (let m = 0; m < at[at.length - 1] - 1; m += 2) { while (at[i + 1] < m) i++; const f = (m - at[i]) / (at[i + 1] - at[i] || 1), a = P[i], c = P[(i + 1) % P.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; out.push([a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f, (c[0] - a[0]) / l, (c[1] - a[1]) / l]); }
  return out;
};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(arg.touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 } }), p = await ctx.newPage(), errs = [], packed = {};
p.on('pageerror', (e) => errs.push(e.message));
await p.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await p.route('**/api/**', (r) => {
  const u = new URL(r.request().url()), t = u.searchParams.get('track') || (u.pathname.includes('drift') ? 'drift' : '');
  if (u.pathname === '/api/replay' && packed[t]) return r.fulfill({ status: 200, contentType: 'application/octet-stream', headers: { 'x-ms': String(packed[t].ms), 'x-name': 'Robot', 'x-car': 'w201' }, body: Buffer.from(packed[t].b64, 'base64') });
  return r.fulfill({ json: { ok: true, laps: [], top: [] } });
});
await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&linelog=0&q=low&city=${city}${C.q}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && __game.watchReplay && __game.mode === 'drive' && __game.world.ready(__game.car.x, __game.car.z) && !document.body.classList.contains('drivego'), null, { timeout: 200000 });
for (const [t, n] of [['toomemagi', C.main], ['rx', C.rx], ...(C.speed ? [['speed', C.speed]] : [])]) packed[t] = await p.evaluate(async (line) => {
  const { pack, FIELDS, POSE_DEC } = await import('/src/race/replay.js'), n = line.length, data = new Int32Array(n * FIELDS);
  line.forEach(([x, z, dx, dz], i) => { const v = [x, z, 0, Math.atan2(dx, -dz), 0, 0, dx * 20, dz * 20]; v.forEach((a, k) => { data[i * FIELDS + k] = Math.round(a * 10 ** POSE_DEC[k]); }); data[i * FIELDS + 2] = Math.round((__game.world.heightAt(x, z) || 0) * 100); });
  return { ms: (n - 1) * 100, b64: await pack({ n, ms: (n - 1) * 100, data }) };
}, drive(n));
await p.evaluate(async (city) => {
  const M = city === 'hameenlinna' ? await import('/src/world/hml/rallycross.js') : city === 'riga' ? await import('/src/world/riga/bikrxrise.js') : null, g = __game, up = () => (M ? (M.RX_THERE || M.RX_RISE).up : null);
  // (which walls are the rows: those whose being there goes with the rows' own height)
  const free = city === 'riga' ? M.risingRows().length : 0;
  window.S = () => {
    /* (but for what stands for everybody else and goes for a rallycross) */ const w = g.watch(), rx = g.rxPlace?.()?.halo || g.rplSm?.()?.halo || g.rxHalo?.() || g.ahv?.()?.halo, norx = g.world.bikSets?.norx?.walls || [], off = (g.world.tyreWalls || []).filter((W) => W.off && !norx.includes(W)).length, e = g.scene.getObjectByName('track edges');
    return { on: !!w?.active, lap: g.mp().replay?.rp.track || '', t: +(g.mp().replay?.rp.t || 0).toFixed(1), up: up(), off, halo: rx?.info?.().mode, speed: g.speedHalo?.()?.info?.().mode, edges: !!e?.visible, x: +g.car.x.toFixed(2), z: +g.car.z.toFixed(2), v: +Math.hypot(g.car.vx, g.car.vy).toFixed(2), free };
  };
}, city);
const S = () => p.evaluate(() => window.S()), wait = (ms) => p.waitForTimeout(ms);
const watch = async (t) => { await p.evaluate((t) => { __game.watchReplay(t, 'w201'); }, t); await p.waitForFunction((t) => __game.watch().active && __game.mp().replay?.rp.track === t && __game.mp().replay.rp.run, t, { timeout: 60000 }); };
const back = async () => { await p.evaluate(() => __game.watch().stop()); await wait(1500); };
const place = async (n, i) => { const P = J(n).pts, a = P[i % P.length], c = P[(i + 1) % P.length]; await p.evaluate(([x, z, yaw]) => { __game.place({ x, z, yaw }); __game.car.vx = 0; }, [a[0], a[1], Math.atan2(c[0] - a[0], -(c[1] - a[1]))]); await p.waitForFunction(([x, z]) => __game.world.ready(x, z), a, { timeout: 60000 }); await wait(2500); };
// (all built round the start first)
await p.waitForFunction((c) => (c === 'hameenlinna' ? __game.ahv()?.info().done : c === 'riga' ? __game.bik()?.done : true), city, { timeout: 120000 });
await wait(2000);
const own = await S();
if (C.rows) check(own.up === 0 && own.off > 0, 'our own car at the start: no rows on the road', own);

await watch('rx');
await wait(300);
let s = await S();
if (C.rows) check(s.up === 1, 'a rallycross replay: the rows stand from its first frames', s);
await wait(1500);
s = await S();
check(s.halo === 'all' && !s.edges, 'its own glowing edges all round, the circuit\'s none', s);
// (at least as many walls let a car through as before: Biķernieki's soft walls that stand for whoever just comes by are not met while one watches either, bikswitch.js)
if (C.rows) check(s.off >= own.off, 'and none of the rows is solid', [s.off, own.off]);
const least = await p.evaluate(async () => { let m = 1, n = 0; const o = __game.mp().replay; for (const f of [0.1, 0.35, 0.6, 0.85, 0.2]) { o.rp.t = o.rp.ms / 1000 * f; for (let k = 0; k < 12; k++) { await new Promise((r) => requestAnimationFrame(r)); m = Math.min(m, S().up ?? 1); n++; } } return { m, n }; });
if (C.rows) check(least.m === 1, 'wound along the lap: they stay', least);
await p.keyboard.press('Space'); await wait(700);
s = await S();
check(s.halo === 'all' && (s.up ?? 1) === 1, 'paused: they stay', s);
await p.keyboard.press('Space');

await watch('toomemagi');
await wait(1700);
s = await S();
check(s.lap === 'toomemagi' && !(s.up > 0) && s.halo === 'off' && s.edges, 'the circuit\'s replay straight after it: no rows, its own edges alone', s);
if (C.speed) { await watch('speed'); await wait(1700); s = await S(); check(s.speed === 'all' && s.up === 0 && !s.edges, 'the speedway\'s: its edges', s); }
await back();
s = await S();
check(!s.on && Math.hypot(s.x - own.x, s.z - own.z) < 1 && s.off === own.off && s.halo === own.halo && s.edges === own.edges, 'back: all our own car\'s again, where it stood', [own, s]);

// our own car where a row comes up (the circuit's side of the shared road, its nose the circuit's way: one put there the rallycross's way is on it at once), then on the rallycross's way itself
if (C.rows) {
  const spot = await p.evaluate(() => { const g = __game, W = g.world.tyreWalls.find((w) => w.off); const i = W.n >> 1; return [W.rx[i], W.rz[i]]; });
  if (Number.isFinite(spot?.[0])) {
    await p.evaluate(([x, z]) => { __game.place({ x, z, yaw: Math.PI }); __game.car.vx = 0; }, spot); await wait(2500);
    const a = await S();
    await watch('rx'); await wait(2500);
    s = await S(); check(s.up === 1 && Math.hypot(s.x - a.x, s.z - a.z) < 0.05 && s.v < 0.05, 'our car parked in the middle of a row: not moved by it', [a, s]);
    await back(); s = await S();
    check(s.up === 0 && Math.hypot(s.x - a.x, s.z - a.z) < 0.05 && s.v < 0.05, 'nor as the watching ends', s);
  } else check(false, 'a row\'s place', spot);
}
// driving the rallycross ourselves: along its line by hand, so its rows are up for us, then away to a circuit replay and back
if (C.rows) {
  const L = drive(C.rx);
  await place(C.rx, 60);
  await p.evaluate(async (L) => { const g = __game; let k = L.reduce((a, q, i) => (Math.hypot(q[0] - g.car.x, q[1] - g.car.z) < Math.hypot(L[a][0] - g.car.x, L[a][1] - g.car.z) ? i : a), 0); for (let n = 0; n < 70; n++) { const q = L[(k + n) % L.length]; g.car.x = q[0]; g.car.z = q[1]; g.car.y = g.world.heightAt(q[0], q[1]); g.car.yaw = Math.atan2(q[2], -q[3]); g.car.vx = 0; g.car.vy = 0; await new Promise((r) => requestAnimationFrame(r)); } }, L);
  await wait(900);
  const a = await S();
  check(a.up === 1 && a.off < own.off, 'our own car on the rallycross: rows up and solid, as before', a);
  await watch('toomemagi'); await wait(900); s = await S();
  check(s.up === 0, 'the circuit\'s replay meanwhile: gone', s);
  await back(); s = await S();
  check(s.up === 1 && s.off === a.off, 'back on ours: up and solid again', s);
}
// (away from the tracks altogether)
await p.evaluate(() => { const g = __game; g.place({ x: g.car.x + 900, z: g.car.z + 500, yaw: 0 }); }); await wait(2500);
await watch('toomemagi'); await wait(4000); s = await S();
check(s.edges, 'our car far off: the watched lap has its edges', s);
await watch('rx'); await wait(2500); s = await S();
check(s.halo === 'all' && (s.up ?? 1) === 1, 'and the rallycross its own', s);
await back(); s = await S();
check(!s.edges && !(s.up > 0), 'back far off: nothing left on', s);
// a player who is watched live, whose track nobody tells us: by its drive, as our own car's is
if (city === 'riga') {
  const L = drive(C.rx), r = await p.evaluate(async (L) => { const { rxLook, RX_RISE, rxWay } = await import('/src/world/riga/bikrxrise.js'), at = { who: 'p7', lap: '' }, go = (from, step) => { at.who += 'x'; for (let k = 0; k < 40; k++) { const q = L[(from + k * step + L.length) % L.length]; at.x = q[0]; at.z = q[1]; rxLook(at, 0.1); } return RX_RISE.up; }; const out = [go(20, 1), go(60, -1)]; rxWay(__game.car.x, __game.car.z, __game.car.yaw, 0.1); return [...out, RX_RISE.up]; }, L);
  check(r.join() === '1,0,0', 'a player watched live: up on the rallycross, down the other way round, and down for us after', r);
}
check(!errs.length, 'no errors on the page', errs.slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok'); process.exit(bad ? 1 : 0);
