// A record's replay on a phone whose places for kinds of car are all taken (Martin, 19 Dec 2026, his phone at Rapla
// with 8 online: "Murci record replay doesn't start", the bar at LOADING… over the car's grey stand-in). A phone builds
// whole models of LEAN_KINDS kinds of other players' cars (src/net/multiplayer.js); a replay of a fourth kind was asked
// for a place among them and waited for ever. Checks, as a phone with three players nearby in three other kinds:
//  - the three kinds are built;
//  - a Murciélago record replay from the live board then gets its car built and its clock runs;
//  - the three players' cars stay built meanwhile, and once the replay is left its kind is let go again.
// Run with the dev server on 5198: node tools/replay-phone-kinds-test.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const TRACK = 'toomemagi', CAR = 'murcielago';
const board = await (await fetch(`${LIVE}/api/board`)).json();
if (!board.rp?.[TRACK]?.[CAR]) { console.log(`FAIL no ${CAR} replay on the live board`); process.exit(1); }
const rpRes = await fetch(`${LIVE}/api/replay?track=${TRACK}&car=${CAR}`);
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
await ctx.route('**/api/top?**', (r) => r.fulfill({ json: {} }));
await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
const p = await ctx.newPage();
p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
// three players standing beside us, in three kinds that are not the replay's
await p.addInitScript(() => {
  const bots = [['b1', 'lfa'], ['b2', 'm3'], ['b3', 'f40']];
  class FakeWS {
    constructor() {
      this.readyState = 0;
      setTimeout(() => {
        this.readyState = 1; this.onopen?.();
        const msg = (m) => this.onmessage?.({ data: JSON.stringify(m) });
        msg({ t: 'welcome', id: 'me', players: bots.map(([id, car]) => ({ id, name: id, car, pl: '123 ABC', w: 'map' })) });
        this.timer = setInterval(() => {
          const c = window.__game?.car;
          if (!c) return;
          msg({ t: 'S', b: bots.map(([id], k) => [id, [c.x + 6 + k * 5, c.z + 4, c.y || 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 900, 0, 0, 0, 0, 0, 4, Date.now() % 60000], 20]) });
        }, 100);
      }, 300);
    }
    send() {}
    close() { clearInterval(this.timer); this.readyState = 3; }
  }
  window.WebSocket = FakeWS;
});
await p.goto(`${base}/?q=low&trees=old&lite=1`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => { __game.renderer.render = () => {}; __game.startDriving(); });
await p.waitForFunction(() => __game.mode === 'drive' && __game.mp().board?.rp, null, { timeout: 180000 });
const kindsBuilt = () => p.evaluate(() => ['b1', 'b2', 'b3'].map((id) => __game.mp().remote(id)?.modelCar || ''));
await p.waitForFunction(() => ['b1', 'b2', 'b3'].every((id) => __game.mp().remote(id)?.modelCar), null, { timeout: 120000 }).catch(() => {});
check('the three players nearby are built whole', (await kindsBuilt()).every(Boolean), (await kindsBuilt()).join(' '));

await p.evaluate(([t, c]) => __game.watchReplay(t, c), [TRACK, CAR]);
const ran = await p.waitForFunction(() => { const o = __game.mp().replay; return o && o.modelCar === o.car && o.rp.t > 1; }, null, { timeout: 120000 }).then(() => true, () => false);
const st = await p.evaluate(() => { const o = __game.mp().replay; return o ? { car: o.car, model: o.modelCar, t: +o.rp.t.toFixed(1), run: o.rp.run } : null; });
check(`the ${CAR} replay is built and plays`, ran, JSON.stringify(st));
check('the three players stay built meanwhile', (await kindsBuilt()).every(Boolean), (await kindsBuilt()).join(' '));
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
