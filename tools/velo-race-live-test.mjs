// A velodrome race in the real game (Martin 3 Dec 2026, Tallinn behind ?vrace=1): two Tallinn pages, one with ?vrace=1,
// vote a race; it is on the velodrome, both are held on its grid behind the finish line, on the track, apart. After the
// lights each is driven round the course's middle line (a bot that sets the car's place each frame, the game's own
// frames and positions to the server): A cuts the inside line on its second lap's far straight, owes 2 s, goes round
// the penalty loop on the next straight (up in the air, and down where it went in), B laps clean and slower. Both
// finish five laps; the server takes both, adds nothing to A (served), and places them by time.
//   npm run build, then node tools/velo-race-live-test.mjs   (starts wrangler dev on 8797 itself; about 4 minutes)
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const PORT = 8797, base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// the course's own maths in the test page (src/race/velorules.js and veloline.js as one plain script: the built game
// does not serve its sources)
const src = (f) => fs.readFileSync(new URL(`../src/race/${f}`, import.meta.url), 'utf8').replace(/^import .*$/gm, '').replace(/^export /gm, '');
const LIB = `window.VL = (() => {
  const R = (() => { ${src('velorules.js')}\n return { C, CS, SN, IN, OUT, se, toUV, FIN_U, FIN_V0, FIN_V1, where }; })();
  const L = (() => { const { C, CS, SN, IN, OUT, se, toUV, FIN_U, FIN_V0, FIN_V1 } = R; ${src('veloline.js')}\n return { at, nearest, LEN }; })();
  return { ...L, where: R.where };
})();`;

const LOG = `/tmp/velo-race-${process.pid}.log`;
const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', `/tmp/velo-race-${process.pid}`],
  { cwd: new URL('..', import.meta.url).pathname, stdio: ['ignore', fs.openSync(LOG, 'w'), fs.openSync(LOG, 'a')], detached: true });
const stop = () => { try { process.kill(-dev.pid); } catch { /* gone */ } };
process.on('exit', stop);
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online?city=tallinn`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(car, name, q = '', phone = false) {
  const ctx = await b.newContext(phone ? { viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true } : { viewport: { width: 900, height: 500 } });
  const p = await ctx.newPage();
  p.errs = [];
  p.on('pageerror', (e) => p.errs.push(e.message));
  p.on('console', (m) => { if (/velodrome races/.test(m.text())) p.flag = true; });
  await p.addInitScript((n) => localStorage.setItem('kvissuroam.name', n), name);
  await p.goto(`${base}/?city=tallinn&q=low&trees=old${q}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'menu', null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 180000 });
  await p.evaluate(() => { __game.renderer.render = () => {}; });   // (frames at a playable pace in a software browser)
  await p.addScriptTag({ content: LIB });
  return p;
}
// (A as a phone: the lap counter and the lap timer where a phone has them; AD=1: A on a desktop, ahead of B, with the
// gap to B under its car)
const AD = process.env.AD === '1';
const a = await open('w201', 'VeloA', '&vrace=1', !AD), c = await open('m3', 'VeloB');
const r = { flagA: !!a.flag, flagB: !!c.flag };
// (A's vote starts it alone; B joins in the countdown)
await a.evaluate(() => __game.raceMode().act());
await c.waitForFunction(() => __game.raceMode().view().on, null, { timeout: 60000 });
await c.evaluate(() => __game.raceMode().act());
await c.waitForFunction(() => __game.raceMode().view().racers?.some((x) => x.name === 'VeloB'), null, { timeout: 30000 });
await a.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 90000 });
await c.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 90000 });
await sleep(1500);
r.trk = await a.evaluate(() => __game.raceMode().view().trk);
r.label = await c.evaluate(() => document.querySelector('#rbtn .rtrack')?.textContent);
r.grid = await Promise.all([a, c].map((p) => p.evaluate(() => {
  const q = __game.raceMode().pin, n = VL.nearest(q.x, q.z), w = VL.where(q.x, q.z);
  return { back: +(n.s > VL.LEN / 2 ? n.s - VL.LEN : n.s).toFixed(1), lat: +n.lat.toFixed(2), din: +w.din.toFixed(1), dout: +w.dout.toFixed(1), held: Math.hypot(__game.car.x - q.x, __game.car.z - q.z) < 0.3, y: +__game.car.y.toFixed(2) };
})));
// the bots: round the course's middle line from where the car stands, on at 6 m/s2 to v m/s; cut(s, lap) a lat instead
const bot = (p, v, cut) => p.evaluate(({ v, cut }) => {
  const cutF = new Function('s', 'lap', 'hw', `return ${cut};`);
  const g = __game, car = g.car;
  const st = window.__botSt = { s: null, sp: 0, last: performance.now(), loops: 0, maxY: 0, done: false, laps: 0, lat0: 0, owedMax: 0 };
  function tick() {
    if (st.done) return;
    requestAnimationFrame(tick);
    const rm = g.raceMode(), info = rm.velo, now = performance.now(), dt = Math.min(0.1, (now - st.last) / 1000);
    st.last = now;
    if (rm.pin || !info) return;
    if (info.owed > st.owedMax) st.owedMax = info.owed;
    if (info.looping) { st.maxY = Math.max(st.maxY, car.y); st.inLoop = true; return; }
    // (out of the loop the car is where it went in, which is where the bot left it)
    if (st.inLoop) { st.inLoop = false; st.loops++; }
    if (st.s == null) { const n = VL.nearest(car.x, car.z); st.s = n.s > VL.LEN / 2 ? n.s - VL.LEN : n.s; st.lat0 = n.lat; }
    st.sp = Math.min(v, st.sp + 6 * dt);
    st.s += st.sp * dt;
    const lap = Math.floor(st.s / VL.LEN), sm = ((st.s % VL.LEN) + VL.LEN) % VL.LEN, q0 = VL.at(sm);
    const lat = cutF(sm, lap, q0.hw) ?? st.lat0 * Math.max(0, 1 - Math.max(0, st.s) / 60);
    const q = VL.at(st.s, lat);
    car.x = q.x; car.z = q.z; car.yaw = q.yaw; car.vx = st.sp; car.vy = 0; car.yawRate = 0;
    if (!rm.ghost) st.done = true;
  }
  tick();
}, { v, cut });
await c.waitForFunction(() => !__game.raceMode().pin, null, { timeout: 60000 });
await bot(a, 21, '(lap === 1 && s > 150 && s < 157) ? -(hw + 0.2) : null');
await bot(c, 17, 'null');
// (the counter and the lap timer up during the race; pictures of both pages a lap in)
await sleep(22000);
r.hud = await Promise.all([a, c].map((p) => p.evaluate(() => {
  const el = (q) => { const e = document.querySelector(q); return !!e && !e.classList.contains('hidden') && getComputedStyle(e).visibility !== 'hidden' && e.getBoundingClientRect().width > 0; };
  return { counter: el('#vlapc') ? document.querySelector('#vlapc').textContent : null, timer: el('#velo'), behind: el('#rbehind') ? document.querySelector('#rbehind b').textContent : null, behindWho: document.querySelector('#rbehind span')?.textContent };
})));
const shots = process.env.SHOTS || '/tmp';
await a.screenshot({ path: `${shots}/velo-race-${AD ? 'desktop-a' : 'phone'}.png` });
await c.screenshot({ path: `${shots}/velo-race-desktop.png` });
// until both are through (five laps of ~345 m: 85 s and 105 s), or 160 s
await c.waitForFunction(() => { const v = __game.raceMode().view(); return !v.on || v.racers.every((x) => x.ms != null || x.out); }, null, { timeout: 170000, polling: 1000 }).catch(() => {});
await sleep(3000);
r.botA = await a.evaluate(() => window.__botSt);
r.results = await a.evaluate(() => { const v = __game.raceMode().view(), rs = v.on ? v.racers : v.last?.racers; return (rs || []).map((x) => ({ name: x.name, ms: x.ms, out: x.out, pa: x.pa ?? null })); });
r.lastTrk = await a.evaluate(() => __game.raceMode().view().last?.trk);
r.errors = [...a.errs, ...c.errs].slice(0, 4);
console.log(JSON.stringify(r, null, 1));
const bad = [];
if (!r.flagA || r.flagB) bad.push('the ?vrace=1 flag is not on page A alone');
if (r.trk !== 'velo') bad.push('the race is not on the velodrome');
if (r.label !== 'VELODROME') bad.push(`the race button says ${r.label}`);
for (const g of r.grid) {
  if (!(g.back < -1 && g.back > -30)) bad.push(`grid spot ${g.back} m from the line`);
  if (!(g.din < -1 && g.dout < -1)) bad.push('grid spot off the track');
  if (!g.held) bad.push('a car not held on its grid spot');
}
if (Math.abs(r.grid[0].back - r.grid[1].back) < 0.5 && Math.abs(r.grid[0].lat - r.grid[1].lat) < 2) bad.push('two racers on one spot');
for (const h of r.hud) {
  if (!/^LAP[12]\/5/.test(h.counter || '')) bad.push(`lap counter ${h.counter}`);
  if (!h.timer) bad.push('the lap timer hidden in the race');
}
// (the gap behind: A, ahead, on a desktop shows B's a few seconds back; B, last, and a phone show none)
if (AD) { const g = parseFloat(r.hud[0].behind); if (!(g > 1 && g < 15) || r.hud[0].behindWho !== 'VELOB') bad.push(`A's gap behind ${r.hud[0].behind} ${r.hud[0].behindWho}`); } else if (r.hud[0].behind != null) bad.push('a gap behind on a phone');
if (r.hud[1].behind != null) bad.push(`a gap behind for the last car (${r.hud[1].behind})`);
if (r.botA.owedMax !== 2) bad.push(`A owed ${r.botA.owedMax} s (2 expected)`);
if (r.botA.loops !== 1) bad.push(`A went round ${r.botA.loops} loops (1 expected)`);
if (!(r.botA.maxY > 5)) bad.push(`the loop did not go up (${r.botA.maxY} m)`);
const A = r.results.find((x) => x.name === 'VeloA'), B = r.results.find((x) => x.name === 'VeloB');
if (!A || A.ms == null) bad.push(`A not finished (${A?.out})`);
if (!B || B.ms == null) bad.push(`B not finished (${B?.out})`);
if (A?.pa) bad.push(`A had ${A.pa} s added though the loop was driven`);
if (A?.ms && B?.ms && !(A.ms < B.ms)) bad.push('A (faster, loop and all) not ahead of B');
if (A?.ms && !(A.ms > 75000 && A.ms < 100000)) bad.push(`A's time ${A.ms}`);
if (r.lastTrk !== 'velo') bad.push('the last race is not marked as the velodrome\'s');
if (r.errors.length) bad.push('page errors');
console.log(bad.length ? `FAIL ${bad.join(', ')}` : 'velodrome race live: ok');
await b.close(); stop();
process.exit(bad.length ? 1 : 0);
