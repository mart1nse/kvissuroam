// A replay's car in the picture built up over several frames (src/temporal.js; Martin, 25 Dec 2026, of a Focus's drift lap at
// Rapla: "rapla focus replay looking like this", its paint in blotches, its edges torn, its number plate doubled). That
// picture lays each frame over the ones before, moved to where every point stands now, and has to be told which cars move by
// themselves (moversPut in src/main.js); a replay's was left out, since the players' list does not hold it. Checks, with a
// record's replay from the live board and every frame a 60th of a second by a clock of the test's own:
//  - playing: the replay's car is one of the cars told, its box round it, and has gone as far as it drives in a frame;
//  - paused: it is told still, standing, and its shade is on the road under it;
//  - a drag race's replay (two cars, src/race/dragreplay.js; the same lap twice, one 0.8 s behind): both are told.
// Run with the dev server on 5198 (a minute): node tools/replay-mover-test.mjs [city=rapla] [car=focus] [q=<extra query>]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const CITY = arg('city', 'rapla'), CAR = arg('car', 'focus'), Q = arg('q', ''), LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const at = (path) => LIVE + (CITY === 'tartu' ? path : `${path}${path.includes('?') ? '&' : '?'}city=${CITY}`);
const board = await (await fetch(at('/api/board'))).json();
if (!board.rp?.toomemagi?.[CAR]) { console.log(`FAIL no ${CAR} replay on ${CITY}'s live board`); process.exit(1); }
const rpRes = await fetch(at(`/api/replay?track=toomemagi&car=${CAR}`));
const rpBody = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await browser.newContext({ viewport: { width: 480, height: 270 } });
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
await ctx.route('**/api/board**', (r) => r.fulfill({ json: board }));
await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body: rpBody }));
await ctx.addInitScript(() => {
  // (`__go(n)`: from now on the page's clock stands but for n frames of a 60th of a second)
  const raf = window.requestAnimationFrame.bind(window), real = performance.now.bind(performance);
  let at = 0, held = [];
  window.__left = -1;
  performance.now = () => at || real();
  window.requestAnimationFrame = (f) => raf(() => {
    if (window.__left < 0 || f.name !== 'frame') return f(performance.now());
    if (!window.__left) { held.push(f); return; }
    window.__left--; at += 1000 / 60;
    f(at);
  });
  window.__go = (n) => { at ||= real(); window.__left = n; const h = held; held = []; for (const f of h) window.requestAnimationFrame(f); };
});
const p = await ctx.newPage();
p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
await p.goto(`http://127.0.0.1:5198/?drive&nointro&city=${CITY}${Q ? '&' + Q : ''}`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive' && __game.mp().board?.rp, null, { timeout: 180000 });
const ready = () => p.waitForFunction(() => { const m = __game.mp(), o = m.replay, b = m.remote('~replay2'); return o && __game.watch().active && [o, b].every((x) => !x || (x.modelCar === x.car && x.model.warmed !== false)); }, null, { timeout: 180000 });
const run = async (n) => { await p.evaluate((n) => __go(n), n); await p.waitForFunction(() => !window.__left, null, { timeout: 180000, polling: 100 }); };
// how each of the replay's cars is told: how far the middle of its box stands from the car (m), and how far it went in the last frame
const told = () => p.evaluate(() => {
  const g = __game, u = g.look.temporal.mat.uniforms, v = new (g.camera.position.constructor)();
  return ['~replay', '~replay2'].map((id) => g.mp().remote(id)).filter(Boolean).map((o) => {
    let best = { off: Infinity, go: 0 };
    for (let i = 0; i < u.uCars.value; i++) {
      v.copy(o.model.group.position).applyMatrix4(g.camera.matrixWorldInverse).applyMatrix4(u.uCarIn.value[i]);
      if (v.length() < best.off) best = { off: v.length(), go: u.uCarGo.value[i] };
    }
    return { ...best, v: Math.hypot(o.pose[6], o.pose[7]), near: o.near, cars: u.uCars.value };
  });
});
const say = (l) => l.map((a) => `box ${a.off === Infinity ? 'none' : `${a.off.toFixed(2)} m off`}, ${(a.go * 100).toFixed(1)} cm a frame at ${(a.v * 3.6).toFixed(0)} km/h`).join('; ');

if (!(await p.evaluate(() => !!__game.look?.temporal && __game.look.taa))) { console.log('FAIL this page does not build its picture up over several frames'); process.exit(1); }
await p.evaluate((c) => __game.watchReplay('toomemagi', c), CAR);
await ready();
await p.evaluate(() => { __game.mp().replay.rp.t = 8; });
await run(12);
let a = await told();
const right = (l, n) => l.length === n && l.every((x) => x.near && x.off < 0.05 && x.v > 3 && Math.abs(x.go - x.v / 60) < 0.25 * x.v / 60 + 0.01);
check('playing: the replay\'s car is known to move', right(a, 1), say(a));
await p.evaluate(() => document.querySelector('#watch .pp').click());
await run(4);
a = await told();
check('paused: known still, and standing', a.length === 1 && a[0].off < 0.05 && a[0].go < 0.001, say(a));
const shade = await p.evaluate(() => { const o = __game.mp().replay.pose; return !!__game.mp().bodies?.().some((b) => b.id === '~replay' && Math.hypot(b.x - o[0], b.z - o[1]) < 0.01) && !__game.mp().remotes().some((b) => b.id === '~replay'); });
check('paused: its shade stays on the road, its sound and smoke do not', shade);
// (two cars, as a drag race's replay shows them)
await p.evaluate(async (c) => {
  const g = __game, m = g.mp(), rp = await m.loadReplay('toomemagi', c), late = { ...rp, name: 'B' };
  g.watch().stop();
  g.watch().start(m.playPair({ ...rp, drag: true }, { ...late, drag: true, colour: '#2ff3ff' }));
  m.replay.rp.t = 8;
  const b = m.remote('~replay2'); b.rp.follow = { get t() { return m.replay ? m.replay.rp.t - 0.8 : 0; }, get ended() { return 0; }, get hold() { return m.replay?.rp.hold; } };
}, CAR);
await p.evaluate(() => { window.__left = -1; });
await p.evaluate(() => __go(1));
for (let k = 0; k < 40; k++) { await run(3); if (await p.evaluate(() => { const m = __game.mp(), l = [m.replay, m.remote('~replay2')]; return l.every((x) => x && x.near && x.modelCar === x.car); })) break; }
await run(8);
a = await told();
check('a drag race\'s replay: both cars are known to move', right(a, 2), say(a));
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
