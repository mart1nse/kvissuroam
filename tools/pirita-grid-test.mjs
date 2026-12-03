// NOTE (3 Dec 2026): Tallinn races are on the velodrome now (tools/velo-race-live-test.mjs); this test of the old
// Pirita-Kose race grid no longer applies while that holds.
// Pirita-Kose's race grid stands where the hotlap starts (Martin 30 Nov 2026: "move the race start to the same place
// where the hotlap starts"; src/race/grid.js gridOf). Two Tallinn pages vote a race: both are held on the grid, the
// front row level with the spot H / START puts a car on (the lap's spawn point on Rummu tee, 610 m before the line),
// three abreast on the tarmac; at the lights the racer drives off up Rummu tee and is still in the race.
//   npm run build, then node tools/pirita-grid-test.mjs   (starts wrangler dev on 8796 itself; about 3 minutes)
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const PORT = 8796, base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/pirita.json', import.meta.url))), SP = LAP.pts[LAP.spawn];

const LOG = `/tmp/pirita-grid-${process.pid}.log`;
const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', `/tmp/pirita-grid-${process.pid}`],
  { cwd: new URL('..', import.meta.url).pathname, stdio: ['ignore', fs.openSync(LOG, 'w'), fs.openSync(LOG, 'a')], detached: true });
const stop = () => { try { process.kill(-dev.pid); } catch { /* gone */ } };
process.on('exit', stop);
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online?city=tallinn`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(car, name) {
  const ctx = await b.newContext({ viewport: { width: 900, height: 500 } });
  const p = await ctx.newPage();
  p.errs = [];
  p.on('pageerror', (e) => p.errs.push(e.message));
  await p.addInitScript((n) => localStorage.setItem('kvissuroam.name', n), name);
  await p.goto(`${base}/?tln=1&city=tallinn&q=low&trees=old`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'menu', null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 180000 });
  await p.evaluate(() => { __game.renderer.render = () => {}; });   // (frames at a playable pace in a software browser)
  return p;
}
const a = await open('w201', 'GridA'), c = await open('m3', 'GridB');
const r = {};
// where H puts the car
await a.evaluate(() => __game.goHome?.());
await sleep(500);
r.home = await a.evaluate(() => [__game.car.x, __game.car.z]);
for (const p of [a, c]) await p.evaluate(() => __game.raceMode().act());
await a.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 60000 });
await c.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 60000 });
await sleep(1500);
r.pins = await Promise.all([a, c].map((p) => p.evaluate(() => { const q = __game.raceMode().pin; return [q.x, q.z, q.yaw, __game.car.x, __game.car.z]; })));
const d = (p) => Math.hypot(p[0] - SP[0], p[1] - SP[1]);
r.fromSpawn = r.pins.map((p) => +d(p).toFixed(2));
r.apart = +Math.hypot(r.pins[0][0] - r.pins[1][0], r.pins[0][1] - r.pins[1][1]).toFixed(2);
r.ground = await a.evaluate((pins) => pins.map(([x, z]) => __game.world.surfaceAt(x, z)), r.pins);
// the lights, then the racer drives off up Rummu tee
await c.waitForFunction(() => !__game.raceMode().pin, null, { timeout: 60000 });
await c.keyboard.down('ArrowUp');
await sleep(4000);
await c.keyboard.up('ArrowUp');
r.after = await c.evaluate(() => ({ x: __game.car.x, z: __game.car.z, v: Math.hypot(__game.car.vx, __game.car.vz), inRace: __game.raceMode().ghost }));
r.moved = +Math.hypot(r.after.x - r.pins[1][3], r.after.z - r.pins[1][4]).toFixed(1);
r.errors = [...a.errs, ...c.errs].slice(0, 4);
console.log(JSON.stringify(r, null, 1));
const bad = [];
if (Math.min(...r.fromSpawn) > 1) bad.push(`no racer on the front row's middle spot at the hotlap start (${r.fromSpawn})`);
if (Math.max(...r.fromSpawn) > 9) bad.push('a racer far from the hotlap start');
// (H: the hotlap start, or the nearest free start spot by it: the other page's car stands on the start itself)
if (Math.hypot(r.home[0] - SP[0], r.home[1] - SP[1]) > 8) bad.push('H did not put the car at the hotlap start');
if (r.apart < 2.5) bad.push('two racers on one spot');
if (r.ground.some((g) => g !== 1)) bad.push('a grid spot off the tarmac');
if (r.moved < 15) bad.push('the racer did not drive off the grid');
if (!r.after.inRace) bad.push('the racer is out of the race');
if (r.errors.length) bad.push('page errors');
console.log(bad.length ? `FAIL ${bad.join(', ')}` : 'Pirita grid at the hotlap start: ok');
await b.close(); stop();
process.exit(bad.length ? 1 : 0);
