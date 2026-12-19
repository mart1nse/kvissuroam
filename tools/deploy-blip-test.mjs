// A deploy or a network blip (Martin 3 Dec 2026: "quite often the online list goes blank and it shows offline", 3 or 4
// times on a day of 30 merges: every deploy restarts the lobby and closes every socket). The page must keep the others
// listed while it connects again (src/net/multiplayer.js lose/found), not tell them as joined again when they come back,
// drop as left only one who does not come back, and say OFFLINE only after a long outage (LOST_MS).
//   node tools/deploy-blip-test.mjs [port=5199]        (needs the dev server: npx vite --port 5199)
// The page's WebSocket is a fake lobby (as tools/silent-test.mjs): a welcome with five drivers, their positions ten
// times a second. Then:
//   1. a deploy: the socket closes (1006) and the server refuses new ones for 3 s; it then welcomes the page with two
//      of the five, three more join over 2 s, and Driver4 never comes back. Every 100 ms the count must read 6 ONLINE
//      (5 then, after Driver4 is dropped, at REJOIN_MS) and never OFFLINE, no "joined" notes, one "Driver4 left";
//   2. a long outage (server down 26 s): OFFLINE after LOST_MS (20 s), everybody back once it returns.
import { createRequire } from 'module';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((s) => s.startsWith(`${k}=`)); return a ? a.slice(k.length + 1) : d; };
const port = +arg('port', 5199);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 1000, height: 600 } })).newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.addInitScript(() => {
  // lobby.down: new sockets fail until then (performance.now ms); lobby.ids: who the next welcome names; lobby.later:
  // who joins after it, one every 500 ms
  const all = Array.from({ length: 5 }, (_, k) => ({ id: `bot${k}`, name: `Driver${k}`, car: 'w201', w: 'map' }));
  const lobby = window.__lobby = { all, ids: all.map((x) => x.id), later: [], down: 0, opened: 0, ws: null };
  const Real = window.WebSocket;
  class FakeWS {
    constructor(url, proto) {
      if (!/\/api\/ws/.test(url)) return new Real(url, proto);      // (the dev server's own)
      this.readyState = 0;
      lobby.opened++;
      setTimeout(() => {
        if (performance.now() < lobby.down) { this.readyState = 3; this.onclose?.({ code: 1006 }); return; }
        lobby.ws = this;
        this.readyState = 1;
        this.onopen?.();
        let here = all.filter((x) => lobby.ids.includes(x.id));
        this.onmessage?.({ data: JSON.stringify({ t: 'welcome', id: 'me', players: here }) });
        lobby.later.forEach((id, k) => setTimeout(() => {
          if (lobby.ws !== this) return;
          const x = all.find((q) => q.id === id);
          here = [...here, x];
          this.onmessage?.({ data: JSON.stringify({ t: 'join', ...x }) });
        }, 500 * (k + 1)));
        const c = window.__game?.car, x0 = c?.x ?? 0, z0 = c?.z ?? 0;
        this.timer = setInterval(() => {
          if (lobby.ws !== this) return;
          const bb = here.map((q) => [q.id, [x0 + 20 + +q.id.slice(3) * 6, z0 + 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.5, 0, 3000, 0, 0, 0, 0, 0, 0], 20]);
          this.onmessage?.({ data: JSON.stringify({ t: 'S', b: bb }) });
        }, 100);
      }, 150);
    }
    send(m) {
      if (lobby.ws !== this || typeof m !== 'string') return;
      if (m === 'ping') { this.onmessage?.({ data: 'pong' }); return; }
      let j; try { j = JSON.parse(m); } catch { return; }
      if (j.t === 'clock') setTimeout(() => this.onmessage?.({ data: JSON.stringify({ t: 'clock', c: j.c, s: Date.now() }) }), 30);
    }
    close() { clearInterval(this.timer); this.readyState = 3; }
    // the server going away (a deploy): the socket closes from its side
    cut(down) { lobby.down = performance.now() + down; lobby.ws = null; clearInterval(this.timer); this.readyState = 3; this.onclose?.({ code: 1006 }); }
  }
  window.WebSocket = FakeWS;
  // what the count says, every 100 ms, and every note in the feed
  window.__seen = { heads: new Set(), notes: [] };
  setInterval(() => {
    const t = document.querySelector('#people .count');
    if (!t) return;
    window.__seen.heads.add(t.classList.contains('hidden') ? '(hidden)' : t.querySelector('span').textContent);
    for (const li of document.querySelectorAll('#people .feed li')) if (!li.dataset.seen) { li.dataset.seen = 1; window.__seen.notes.push(li.textContent); }
  }, 100);
});
await p.goto(`http://localhost:${port}/?trees=old`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => { __game.setCar('w201', true); __game.startDriving(); });
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
await p.waitForFunction(() => __game.mp().count === 5 && document.querySelector('#people .count span')?.textContent === '6 ONLINE', null, { timeout: 20000 });
await p.waitForTimeout(1500);
const seen = () => p.evaluate(() => ({ heads: [...__seen.heads], notes: __seen.notes, count: __game.mp().count, online: __game.mp().online, shown: __game.mp().shown, opened: __lobby.opened }));
const reset = () => p.evaluate(() => { __seen.heads.clear(); __seen.notes.length = 0; });

// 1. a deploy
await reset();
const models = await p.evaluate(() => { const t0 = performance.now(); __lobby.ids = ['bot0', 'bot1']; __lobby.later = ['bot2', 'bot3']; __lobby.ws.cut(3000); return t0; });
await p.waitForTimeout(1000);
let s = await seen();
console.log('1. a second into the deploy:', s);
assert.equal(s.online, false); assert.equal(s.shown, true, 'listed while connecting again');
assert.equal(s.count, 5, 'the others kept');
await p.waitForFunction(() => __game.mp().online, null, { timeout: 20000 });
const back = await p.evaluate((t0) => (performance.now() - t0) / 1000, models);
await p.waitForTimeout(3000);
s = await seen();
console.log(`   back online after ${back.toFixed(1)} s (${s.opened} sockets opened so far):`, s);
assert.ok(back < 8, `back within 8 s (${back.toFixed(1)})`);
assert.deepEqual(s.heads, ['6 ONLINE'], 'the count never blank, never OFFLINE');
assert.equal(s.notes.filter((n) => /joined/.test(n)).length, 0, 'nobody told as joined again');
assert.equal(s.count, 5, 'Driver4 still kept while the others come back');
await p.waitForFunction(() => __game.mp().count === 4 && __seen.heads.has('5 ONLINE') && __seen.notes.length, null, { timeout: 20000 });
s = await seen();
console.log('   after REJOIN_MS:', s);
assert.deepEqual(s.notes, ['Driver4 left'], 'the one who did not come back: left, once');
assert.deepEqual(s.heads.sort(), ['5 ONLINE', '6 ONLINE']);

// 2. a long outage
await reset();
const t2 = await p.evaluate(() => { __lobby.ids = __lobby.all.map((x) => x.id); __lobby.later = []; const t = performance.now(); __lobby.ws.cut(26000); return t; });
await p.waitForFunction(() => !__game.mp().shown, null, { timeout: 30000 });
const off = await p.evaluate((t) => (performance.now() - t) / 1000, t2);
s = await seen();
console.log(`2. long outage: OFFLINE after ${off.toFixed(1)} s:`, s);
assert.ok(off > 19 && off < 23, `offline shown at LOST_MS (${off.toFixed(1)})`);
assert.equal(s.count, 0);
await p.waitForFunction(() => __game.mp().online && __game.mp().count === 5, null, { timeout: 60000 });
s = await seen();
console.log('   back:', s);
// 3. another player's own connection blips (Martin 19 Dec 2026: players shown left and joined every half second): back
// within BLIP_MS, nothing is said and they stay listed; one who does not come back is told as left after it
await p.waitForTimeout(1500);
await reset();
const say = (m) => p.evaluate((m) => __lobby.ws.onmessage({ data: JSON.stringify(m) }), m);
const b1 = await p.evaluate(() => __lobby.all[1]);
await say({ t: 'leave', id: b1.id });
await p.waitForTimeout(1200);
await say({ t: 'join', ...b1 });
await p.waitForTimeout(5000);
s = await seen();
console.log('3. a blip of another player:', s);
assert.deepEqual(s.notes, [], 'no left, no joined');
assert.equal(s.count, 5, 'still listed');
const b2 = await p.evaluate(() => __lobby.all[2]);
await say({ t: 'leave', id: b2.id });
await p.waitForTimeout(1500);
s = await seen();
assert.deepEqual(s.notes, [], 'not told as left in the first seconds');
await p.waitForFunction(() => __game.mp().count === 4 && __seen.notes.length, null, { timeout: 8000 });
s = await seen();
console.log('   one who does not come back:', s);
assert.deepEqual(s.notes, [`${b2.name} left`], 'told as left once, after BLIP_MS');
console.log('deploy-blip-test: all good');
await b.close();
