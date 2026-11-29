// A connection that goes silent (Sven 28 Nov 2026: the socket stayed open and the page kept sending, but nothing came
// from the server, and 20 s later the count fell from 22 to 1 ONLINE). The page has to notice and open a new one
// (src/net/multiplayer.js watch), and must not do so while the server is only quiet.
//   node tools/silent-test.mjs [port=5199]        (needs the dev server: npx vite --port 5199)
// The page's WebSocket is a fake lobby: a welcome with five drivers, their positions ten times a second, an answer to
// every clock question. Then:
//   1. it goes silent without closing (nothing, not even an answer): a new connection within 20 s (about 13 s), the drivers back;
//   2. the drivers stop (all in the garage), the clock still answered: no new connection in 40 s;
//   3. alone on the server (nobody else at all), the clock answered: no new connection in 40 s.
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = +arg('port', 5199);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 1000, height: 600 } })).newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (/multiplayer:/.test(m.text())) console.log('page:', m.text()); });
await p.addInitScript(() => {
  // (lobby.mode: 'live' drivers and answers, 'parked' answers only, 'silent' nothing; lobby.n drivers in the welcome)
  const lobby = window.__lobby = { mode: 'live', n: 5, opened: [], clocks: 0 };
  const Real = window.WebSocket;
  class FakeWS {
    constructor(url, proto) {
      if (!/\/api\/ws/.test(url)) return new Real(url, proto);      // (the dev server's own)
      this.readyState = 0;
      lobby.opened.push(performance.now());
      lobby.ws = this;
      setTimeout(() => {
        this.readyState = 1;
        this.onopen?.();
        const players = Array.from({ length: lobby.n }, (_, k) => ({ id: `bot${k}`, name: `Driver${k}`, car: 'w201', w: 'map' }));
        this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players }) });
        const c = window.__game?.car, x0 = c?.x ?? 0, z0 = c?.z ?? 0;
        this.timer = setInterval(() => {
          if (lobby.ws !== this || lobby.mode !== 'live') return;
          const b = players.map((p, k) => [p.id, [x0 + 20 + k * 6, z0 + 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.5, 0, 3000, 0, 0, 0, 0, 0, 0], 20]);
          this.onmessage?.({ data: JSON.stringify({ t: 'S', b }) });
        }, 100);
      }, 200);
    }
    send(m) {
      if (lobby.ws !== this || lobby.mode === 'silent' || typeof m !== 'string') return;
      if (m === 'ping') { this.onmessage?.({ data: 'pong' }); return; }
      let j; try { j = JSON.parse(m); } catch { return; }
      if (j.t === 'clock') { lobby.clocks++; setTimeout(() => this.onmessage?.({ data: JSON.stringify({ t: 'clock', c: j.c, s: Date.now() }) }), 30); }
    }
    close() { clearInterval(this.timer); this.readyState = 3; }
  }
  window.WebSocket = FakeWS;
});
await p.goto(`http://localhost:${port}/?trees=old`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => { __game.setCar('w201', true); __game.startDriving(); });
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
const state = () => p.evaluate(() => ({ opened: __lobby.opened.length, online: __game.mp().online, count: __game.mp().count, now: performance.now(), last: __lobby.opened.at(-1) }));
await p.waitForFunction(() => __game.mp().count === 5, null, { timeout: 20000 });
console.log('live:', await state());

// 1. silent
await p.waitForTimeout(3000);
const t0 = await p.evaluate(() => { __lobby.mode = 'silent'; return performance.now(); });
await p.waitForFunction(() => __lobby.opened.length === 2, null, { timeout: 20000 });
let s = await state();
const took = (s.last - t0) / 1000;
console.log(`1. silent: new connection after ${took.toFixed(1)} s`);
assert.ok(took > 4 && took < 20, `a new connection within 20 s of silence (${took.toFixed(1)} s)`);
await p.evaluate(() => { __lobby.mode = 'live'; });
await p.waitForFunction(() => __game.mp().count === 5, null, { timeout: 10000 });
console.log('   drivers back:', await state());

// 2. drivers parked, the clock answered
await p.evaluate(() => { __lobby.mode = 'parked'; __lobby.clocks = 0; });
await p.waitForTimeout(40000);
s = await state();
const clocks2 = await p.evaluate(() => __lobby.clocks);
console.log(`2. parked: connections ${s.opened}, clock questions in 40 s: ${clocks2}`);
assert.equal(s.opened, 2, 'no new connection while the others only stand still');
assert.ok(clocks2 <= 12, `few clock questions (${clocks2})`);

// 3. alone: a new connection with nobody in the welcome, then 40 s
await p.evaluate(() => { __lobby.n = 0; __lobby.mode = 'silent'; });
await p.waitForFunction(() => __lobby.opened.length === 3, null, { timeout: 60000 });
await p.evaluate(() => { __lobby.mode = 'parked'; __lobby.clocks = 0; });
await p.waitForTimeout(2000);
const n3 = (await state()).opened;
await p.waitForTimeout(40000);
s = await state();
const clocks3 = await p.evaluate(() => __lobby.clocks);
console.log(`3. alone: connections ${s.opened}, clock questions in 40 s: ${clocks3}, count ${s.count}`);
assert.equal(s.opened, n3, 'no new connection alone on a quiet server');
assert.ok(clocks3 <= 6, `alone: the clock's own questions only (three as it opens, then one in 20 s) (${clocks3})`);
console.log('silent-test: all good');
await b.close();
