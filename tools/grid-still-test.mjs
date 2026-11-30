// A racer held on the race grid as another page draws it (Martin 30 Nov 2026: "on the start line it seemed like he
// was moving forward and back a bit"). Two pages race; on the grid the second one revs, spins its wheels, holds the
// brake, tries reverse and steers, while the first one watches where its car is drawn every frame.
// Wanted: the held car's own place never leaves its grid spot, and the watcher draws it standing (its middle moves
// under 3 cm, its body tips under half a degree, no reverse lights), whatever its driver does. (It went into reverse
// on the brake and sat 2.6 degrees nose up on the gas, 1.3 down in reverse: that was the creeping.)
//   npm run build, then node tools/grid-still-test.mjs [car=m3]   (wrangler dev on 8791; about 2 minutes)
import { createRequire } from 'module';
import fs from 'fs';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const PORT = 8791, base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const CARS = [arg.car || 'm3'];

const LOG = `/tmp/grid-still-${process.pid}.log`;
const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', `/tmp/grid-still-${process.pid}`],
  { cwd: new URL('..', import.meta.url).pathname, stdio: ['ignore', fs.openSync(LOG, 'w'), fs.openSync(LOG, 'a')], detached: true });
const stop = () => { try { process.kill(-dev.pid); } catch { /* gone */ } };
process.on('exit', stop);
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(car) {
  const ctx = await b.newContext({ viewport: { width: 900, height: 500 } });
  const p = await ctx.newPage();
  p.errs = [];
  p.on('pageerror', (e) => p.errs.push(e.message));
  await p.goto(`${base}/?q=low&trees=old`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  await p.evaluate(() => { __game.renderer.render = () => {}; });   // (frames at a playable pace in a software browser)
  return p;
}
const watcher = await open('w201');
const racer = await open(CARS[0]);
const key = (p, code, down) => (down ? p.keyboard.down(code) : p.keyboard.up(code));
const SCENES = [
  ['standing', []], ['revving', ['ArrowUp']], ['burnout (brake + gas)', ['ArrowUp', 'ArrowDown']], ['held brake', ['ArrowDown']],
  ['reverse (brake held long)', ['ArrowDown']], ['gas + steer', ['ArrowUp', 'ArrowLeft']], ['handbrake + gas', ['ArrowUp', 'Space']], ['lift off', []],
];
const bad = [];
for (const car of CARS) {
  for (const p of [watcher, racer]) await p.evaluate(() => __game.raceMode().act());
  await racer.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 30000 });
  await watcher.waitForFunction(() => !!__game.raceMode().pin, null, { timeout: 30000 });
  await sleep(300);
  const rid = await racer.evaluate(() => __game.mp().id);
  // the watcher: where the racer's car is drawn each frame; the racer: where its own car stands
  await watcher.evaluate((id) => {
    window.__seen = []; window.__mark = '';
    const tick = () => {
      if (!window.__seen) return;
      requestAnimationFrame(tick);
      const r = __game.mp().remotes().find((x) => x.id === id);
      if (r) window.__seen.push([window.__mark, r.x, r.z, r.pitch, r.y, performance.now() | 0, r.reversing ? 1 : 0, r.roll]);
    };
    requestAnimationFrame(tick);
  }, rid);
  await racer.evaluate(() => {
    window.__own = []; window.__mark = '';
    const tick = () => { if (!window.__own) return; requestAnimationFrame(tick); const c = __game.car, pin = __game.raceMode().pin; if (pin) window.__own.push([window.__mark, c.x - pin.x, c.z - pin.z, c.gear, c.rpm | 0, c.throttle, c.brake, c.slipV, c.pitch, performance.now() | 0, c.vx]); };
    requestAnimationFrame(tick);
  });
  const left = null;
  for (const [name, keys] of SCENES) {
    await Promise.all([watcher, racer].map((p) => p.evaluate((n) => { window.__mark = n; }, name)));
    for (const k of keys) await key(racer, k, true);
    await sleep(name.startsWith('reverse') ? 1900 : 950);
    for (const k of keys) await key(racer, k, false);
  }
  const seen = await watcher.evaluate(() => { const s = window.__seen; window.__seen = null; return s; });
  const own = await racer.evaluate(() => { const s = window.__own; window.__own = null; return s; });
  if (arg.dump) fs.writeFileSync(arg.dump, JSON.stringify({ seen, own }));
  const pinned = await racer.evaluate(() => !!__game.raceMode().pin);
  console.log(`\n${car}: ${seen.length} frames seen, ${own.length} own, still on the grid at the end: ${pinned} (lights in ${left})`);
  for (const [name] of SCENES) {
    const s = seen.filter((x) => x[0] === name), o = own.filter((x) => x[0] === name);
    if (!s.length) { console.log(`  ${name}: not seen`); continue; }
    const mx = s.reduce((a, x) => a + x[1], 0) / s.length, mz = s.reduce((a, x) => a + x[2], 0) / s.length;
    const dev_ = Math.max(...s.map((x) => Math.hypot(x[1] - mx, x[2] - mz)));
    const pit = s.map((x) => x[3]), pr = (Math.max(...pit) - Math.min(...pit)) * 180 / Math.PI;
    const ys = s.map((x) => x[4]), yr = Math.max(...ys) - Math.min(...ys);
    const ownOff = o.length ? Math.max(...o.map((x) => Math.hypot(x[1], x[2]))) : NaN;
    const gears = [...new Set(o.map((x) => x[3]))].join('/');
    console.log(`  ${name.padEnd(26)} drawn moves ${(dev_ * 100).toFixed(1).padStart(5)} cm, pitch range ${pr.toFixed(2)} deg, height range ${(yr * 100).toFixed(1)} cm | own off pin ${(ownOff * 100).toFixed(1)} cm, gears ${gears}, rpm ${o.length ? Math.max(...o.map((x) => x[4])) : '-'}, gas ${o.length ? Math.max(...o.map((x) => x[5])).toFixed(2) : '-'}, brake ${o.length ? Math.max(...o.map((x) => x[6])).toFixed(2) : '-'}, slip ${o.length ? Math.max(...o.map((x) => x[7] || 0)).toFixed(1) : '-'}`);
    const rr = s.map((x) => x[7]), rollR = (Math.max(...rr) - Math.min(...rr)) * 180 / Math.PI, rev = s.some((x) => x[6]);
    console.log(`  ${''.padEnd(26)} roll range ${rollR.toFixed(2)} deg, reverse lights ${rev ? 'ON' : 'off'}`);
    if (dev_ > 0.03 && name !== 'standing') bad.push(`${car} ${name}: drawn ${(dev_ * 100).toFixed(1)} cm`);
    // (the body tipping as if it pulled away or backed up: what read as creeping back and forth)
    if (name !== 'standing' && (pr > 0.5 || rollR > 0.5)) bad.push(`${car} ${name}: body tips ${pr.toFixed(2)} deg nose, ${rollR.toFixed(2)} deg side`);
    if (rev) bad.push(`${car} ${name}: reverse lights on, held on the grid`);
    if (ownOff > 0.03) bad.push(`${car} ${name}: own car ${(ownOff * 100).toFixed(1)} cm off its spot`);
  }
}
console.log(bad.length ? `\nFAIL\n  ${bad.join('\n  ')}` : '\nOK: held cars stand still as the others draw them');
console.log('errors', watcher.errs.slice(0, 3), racer.errs.slice(0, 3));
await b.close();
stop();
process.exit(bad.length ? 1 : 0);
