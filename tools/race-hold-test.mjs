// A racer is held on the race grid until their own lights go out, whatever happens meanwhile (Martin 29 Dec 2026, in the Rocket with one
// other voter who left: "i was put to th start line but i was able to drive away wiht th eligths still on"). Two pages race; the second keeps
// the gas down from the countdown on, and every frame of its grid is written down: where its car is, and whether it is held.
//   npm run build, then node --import ./tools/draw-nothing.mjs tools/race-hold-test.mjs [port=8793] [q=city=tallinn] [only=plain,leaves,...]
// (wrangler dev is started by itself where none answers on the port; half a minute a scene. Cities are rooms of their own: several at once on one
// server that runs already)
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return [a.slice(0, i), a.slice(i + 1)]; }));
const PORT = Number(arg.port || 8793), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const LOG = `/tmp/race-hold-${process.pid}.log`;
const up = await fetch(`${base}/api/online`).then((r) => r.ok, () => false);
const dev = up ? null : spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/race-hold-${process.pid}`],
  { cwd: new URL('..', import.meta.url).pathname, stdio: ['ignore', fs.openSync(LOG, 'w'), fs.openSync(LOG, 'a')], detached: true });
if (dev) process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(cars) {
  const p = await (await b.newContext({ viewport: { width: 900, height: 500 } })).newPage();
  p.errs = [];
  p.on('pageerror', (e) => p.errs.push(e.message));
  // (a clock of the page's own that the test can put back, as a clock answer of the server's or the computer's own setting does)
  await p.addInitScript(() => { const now = Date.now.bind(Date); window.__late = 0; Date.now = () => now() - window.__late; });
  await p.goto(`${base}/?q=low&trees=old&hidden=1&${arg.q || ''}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
  await p.evaluate((c) => { for (const id of c) __game.setCar(id, true); __game.startDriving(); }, cars);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.raceMode()?.view(), null, { timeout: 120000 });
  return p;
}
const [A, B] = await Promise.all([open(['w201']), open(['impreza'])]);
const act = (p) => p.evaluate(() => __game.raceMode().act());
const car = (id) => B.evaluate((c) => __game.setCar(c, true), id);
const untilGrid = (more) => B.evaluate((ms) => new Promise((ok) => { const f = () => (__game.mp().serverNow() >= __game.raceMode().view().tGrid + ms ? ok() : requestAnimationFrame(f)); f(); }), more);
const SCENES = {
  plain: {},
  leaves: { count: () => act(A) },                                   // the other voter goes while the countdown runs
  leavesgrid: { grid: () => act(A) },                                // and from the grid
  rocket: { rocket: true },                                          // into the car it races in, on the grid
  rocketleaves: { rocket: true, count: () => act(A) },
  clock: { back: 700 },                                              // the clock steps back as the car is put there
  clockleaves: { rocket: true, count: () => act(A), back: 1500 },
  forth: { back: 700, forth: true },                                 // back, and right again half a second later
  leave: { grid: () => act(B), gone: true },                         // by its own press: free, and off the list
  late: { late: true },                                              // joined during the grid
};
let bad = 0;
const check = (name, ok, note) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}  (${note})`); if (!ok) bad++; };
for (const [name, s] of Object.entries(SCENES)) {
  if (arg.only && !arg.only.split(',').includes(name)) continue;
  await car('impreza');
  if (s.rocket) await car('rocket');
  await sleep(500);
  await act(A); await sleep(400); await act(B);
  await B.waitForFunction(() => __game.raceMode().view().on, null, { timeout: 15000 });
  if (s.late) { await act(B); await untilGrid(1500); await act(B); }
  await B.evaluate((back) => {
    window.__own = [];
    let put = 0;
    const f = () => {
      if (!window.__own) return;
      requestAnimationFrame(f);
      const rm = __game.raceMode(), v = rm.view(), m = v?.racers?.find((x) => x.id === __game.mp().id), t = __game.mp().serverNow(), c = __game.car;
      if (rm.pin && !put && back) { put = 1; window.__late = back; }
      if (v?.on && m) window.__own.push([Math.round(t - (m.go ?? v.tGreen)), Math.round(t - (m.g ?? v.tGrid)), rm.pin ? 1 : 0, c.x, c.z, c.spec.id]);
    };
    requestAnimationFrame(f);
  }, s.back || 0);
  await B.keyboard.down('ArrowUp');
  if (s.count) { await sleep(1500); await s.count(); }
  if (s.forth) { await untilGrid(1200); await B.evaluate(() => { window.__late = 0; }); }
  if (s.grid) { await untilGrid(2500); await s.grid(); }
  await B.waitForFunction(() => { const v = __game.raceMode().view(), o = window.__own; return !v.on || (o.length && !v.racers.some((x) => x.id === __game.mp().id)) || (o.length && o[o.length - 1][0] > 1500); }, null, { timeout: 40000 });
  const own = await B.evaluate(() => { const o = window.__own; window.__own = null; window.__late = 0; return o; });
  await B.keyboard.up('ArrowUp');
  const held = own.filter((o) => o[0] < -30 && o[1] > 300), free = held.filter((o) => !o[2]), first = own.find((o) => o[2]);
  const off = first ? Math.max(...held.map((o) => Math.hypot(o[3] - held[held.length - 1][3], o[4] - held[held.length - 1][4]))) : NaN, last = own[own.length - 1];
  if (s.gone) check(name, own.length && own[own.length - 1][1] < 4000 && !(await B.evaluate(() => __game.raceMode().pin)), `off the list ${((own[own.length - 1]?.[1] || 0) / 1000).toFixed(1)} s onto the grid`);
  const list = await B.evaluate(() => __game.raceMode().view().racers.length);
  if (!s.gone) check(name, held.length > 5 && !free.length && off < 3, `${held.length} frames on the grid, ${free.length} not held${free.length ? ` from ${(free[0][1] / 1000).toFixed(1)} s on` : ''}, ${off.toFixed(1)} m gone before the lights, ${last?.[5]}, ${list} on the list`);
  if (!s.gone) check(`${name}: away at the lights`, last && !last[2] && last[0] > 0, `${last?.[0]} ms after them`);
  // (out of the race, both, for the next one)
  for (const p of [A, B]) await p.evaluate(() => { const m = __game.mp(); m.raceSend({ t: 'rd', why: 'quit' }); });
  await B.waitForFunction(() => !__game.raceMode().view().on, null, { timeout: 15000 }).catch(() => {});
}
console.log('page errors', [...A.errs, ...B.errs].slice(0, 4));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all held');
process.exit(bad ? 1 : 0);
