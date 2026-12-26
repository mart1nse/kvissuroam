// A drag race of two through a real restart of the room (Martin 3 Dec 2026: a deploy restarted the Tartu room while he
// raced TurboHedgehog; the other car vanished before the finish and the slip said WAITING FOR TURBOHEDGEHOG… for ever).
// Two pages race; a few seconds after green the server is stopped and started again (every socket closed, the room
// forgets everything, as a deploy does). Both pages must end with both runs on their slip (no WAITING FOR), and the race
// must be in the strip's history (worker/drag.js resume, src/race/drag.js 'welcome').
//   npm run build && node tools/drag-restart-e2e.mjs        (starts and restarts its own `wrangler dev` on port 8797)
import { createRequire } from 'module';
import { spawn, execSync } from 'node:child_process';
import { mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const PORT = 8797, base = `http://localhost:${PORT}/?drag=1`;
const persist = mkdtempSync(join(tmpdir(), 'dragrestart-'));

let srv = null;
async function up() {
  srv = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', persist], { stdio: 'ignore', detached: true });
  for (let k = 0; k < 120; k++) {
    try { if ((await fetch(`http://localhost:${PORT}/api/online`)).ok) return; } catch { /* not yet */ }
    await new Promise((r) => setTimeout(r, 500));
  }
  throw new Error('server did not start');
}
function down() { try { process.kill(-srv.pid, 'SIGKILL'); } catch { /* gone */ } try { execSync(`pkill -f "wrangler dev --port ${PORT}"`); } catch { /* none */ } }
process.on('exit', down);

await up();
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name) {
  const ctx = await browser.newContext({ viewport: { width: 800, height: 450 } });
  await ctx.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log(name, 'PAGEERR', e.message));
  await page.goto(base);
  await page.waitForFunction(() => window.__game?.drag?.(), null, { timeout: 240000 });
  await page.evaluate(() => __game.startDriving());
  await page.waitForFunction(() => __game.mode === 'drive' && !!document.querySelector('#menu.hidden'), null, { timeout: 120000 });
  return page;
}
async function toLine(page) {
  await page.evaluate(() => document.querySelector('[data-act="track-drag"]').click());
  await page.waitForFunction(() => ['line', 'tree'].includes(__game.drag().phase) && __game.drag().strip.built && !document.querySelector('#getready.show'), null, { timeout: 180000, polling: 250 });
  await page.waitForFunction(() => __game.drag().lanes.some((l) => l?.id === __game.mp().id), null, { timeout: 20000 });
}
// full throttle, A on green and at each shift light, until the run is done (run in the page: both pages at once)
function drive(page) {
  return page.evaluate(() => new Promise((done) => {
    const g = __game, key = (k, t) => window.dispatchEvent(new KeyboardEvent(t, { key: k, code: k === 'a' ? 'KeyA' : 'ArrowUp', bubbles: true }));
    key('ArrowUp', 'keydown');
    let launched = false, shiftAt = 0;
    const tick = () => {
      const d = g.drag(), c = g.car, now = performance.now();
      if (d.phase === 'done') { key('ArrowUp', 'keyup'); return done(); }
      if (!launched && d.go && now >= d.go - 30) { key('a', 'keydown'); key('a', 'keyup'); launched = true; }
      if (launched && d.phase === 'run' && !c.neutral && c.rpm > c.spec.engine.shiftRpm * 0.97 && c.shiftTimer <= 0 && now - shiftAt > 400) { shiftAt = now; key('a', 'keydown'); key('a', 'keyup'); }
      requestAnimationFrame(tick);
    };
    tick();
  }));
}

const A = await open('Ann');
await toLine(A);
const B = await open('Bob');
await toLine(B);
await A.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 30000 });
await B.waitForFunction(() => __game.drag().phase === 'tree' && __game.drag().duel, null, { timeout: 30000 });
const runs = [drive(A), drive(B)];
// a few seconds down the strip: the room restarts
await A.waitForFunction(() => __game.drag().phase === 'run' && performance.now() > __game.drag().go + 3000, null, { timeout: 60000, polling: 100 });
console.log('restart', await A.evaluate(() => ((performance.now() - __game.drag().go) / 1000).toFixed(1)), 's after green');
down();
await up();
await Promise.all(runs);
console.log('both over the line');
for (const [p, them] of [[A, 'BOB'], [B, 'ANN']]) {
  await p.waitForFunction(() => __game.drag().duel?.res, null, { timeout: 30000 }).catch(() => {});
  const s = await p.evaluate(() => ({ slip: document.querySelector('#dragslip').innerText, res: __game.drag().duel?.res }));
  console.log(s.slip.replace(/\s+/g, ' ').slice(0, 200));
  assert.ok(s.res && !s.res.lost, `the other run's figures came (${JSON.stringify(s.res)})`);
  assert.ok(!s.slip.includes(`WAITING FOR ${them}`), 'not waiting');
}
let h = null;
for (let k = 0; k < 20 && !h; k++) {
  const list = (await (await fetch(`http://localhost:${PORT}/api/draghist`)).json()).list;
  h = list.find((e) => e.k === 'd' && e.l.every((x) => x && ['Ann', 'Bob'].includes(x.name)));
  if (!h) await new Promise((r) => setTimeout(r, 500));
}
assert.ok(h, 'the race in the history');
console.log('history:', JSON.stringify(h.l.map((x) => [x.name, x.et, x.dnf, x.nc, x.win])));
assert.ok(h.l.every((x) => !x.nc), 'neither NOT COUNTED');
await browser.close();
down();
console.log('drag restart e2e: OK');
process.exit(0);
