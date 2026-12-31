// The drone flown from the car (src/drone.js; Martin, 29 Dec 2026). In a desktop browser, on the real page:
//  - 7 sends it up behind the car, which stays in the picture; the car brakes and stands;
//  - the arrows fly and turn it, 1 and 2 are its height, and none of them moves the car or votes for a race;
//  - the mouse's wheel is its lens, from wide to long, and the car's view has its own again;
//  - 7, D, C and Esc bring the view back, from far off too; with WASD to drive D is the car's; RESET puts it where it began, by a click, from near and far;
//  - 8 fixes its shot: the car is driven and stays in the picture where it was, nothing between them; 8 again flies on, 7 is the car's view, 8 from there the shot again;
//  - 9 leaves its camera standing: it does not move or turn by a hair while the car drives in and out of its picture, 400 m off too, the map there round both; 9 again flies on, 8 has it follow,
//    7 is the car's view, 9 from there the same picture again;
//  - it goes into no house and not under the ground, keeps its reach and its height, and the map is there wherever it is;
//  - none on a moving lap, under a race's hold, with the map open; put somewhere (H) or in the garage the view is the car's again;
//  - a phone has none.
// node --import ./tools/draw-nothing.mjs tools/drone-test.mjs [only=fly|walls|ways|fix|spot|scene|reset|phone, a minute each] [q=city=tallinn] [at=x,z,yaw] [shots=<dir>: pictures, without draw-nothing]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d = '') => { const a = process.argv.find((s) => s.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const base = `http://localhost:${arg('port', '5198')}`, q = arg('q'), dir = arg('shots'), at = arg('at') ? arg('at').split(',').map(Number) : null;
const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const only = arg('only'), part = (n) => !only || only.split(',').includes(n);
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note !== '' ? `  (${note})` : ''}`); if (!ok) bad++; };
const open = async (ctx, more = '') => {
  const p = await (await browser.newContext(ctx)).newPage();
  if (process.env.LOG) p.on('console', (m) => console.log('     ', m.text().slice(0, 200)));
  p.on('pageerror', (e) => check(`no page error: ${e.message} ${(e.stack || '').split('\n')[1] || ''}`, false));
  await p.goto(`${base}/?off=100&hidden=1${dir ? '' : '&q=low&lite=1'}${q ? '&' + q : ''}${more}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  return p;
};
if (part('phone')) {
  const ph = await open({ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true });
  check('a phone has none', await ph.evaluate(() => __game.drone() === null));
  if (only === 'phone') { await browser.close(); process.exit(bad ? 1 : 0); }
  await ph.close();
}
const p = await open({ viewport: { width: 1280, height: 720 } });
const key = (code, type) => p.evaluate(([c, t]) => { for (const k of t ? [t] : ['keydown', 'keyup']) document.body.dispatchEvent(new KeyboardEvent(k, { code: c, bubbles: true, cancelable: true })); }, [code, type]);
const pose = () => p.evaluate(() => { const g = __game, d = g.drone(), c = g.car, V = g.camera.position.constructor, v = new V(c.x, c.y + 0.6, c.z).project(g.camera), w = g.world;
  return { on: d.on, ...d.pose, cx: c.x, cz: c.z, kmh: Math.hypot(c.vx, c.vy) * 3.6, sx: v.x, sy: v.y, sz: v.z, cam: g.camera.position.toArray(), away: d.away, ready: w.ready(d.pose.x, d.pose.z), over: g.camera.position.y - w.heightAt(g.camera.position.x, g.camera.position.z), note: document.querySelector('#toast')?.textContent }; });
const until = (fn, a, ms = 60000) => p.waitForFunction(fn, a, { timeout: ms }).then(() => true, () => false);
const hold = async (code, test, a, ms = 120000) => { await key(code, 'keydown'); const ok = await until(test, a, ms); await key(code, 'keyup'); return ok; };
const flying = () => until(() => __game.drone().pose.state === 'fly', null, 15000);
const down = () => until(() => !__game.drone().on);
const shot = async (n) => { if (dir) { await p.waitForTimeout(6000); await p.screenshot({ path: `${dir}/${n}.png` }); console.log('     picture', n); } };
if (at) await p.evaluate(([x, z, yaw]) => __game.place({ x, z, yaw }), at);
await until(() => __game.world.ready(__game.car.x, __game.car.z) && __game.jobs.pending === 0 && document.querySelector('#ready')?.classList.contains('hidden') !== false, null, 90000);
await until(() => __game.input.enabled !== false, null, 30000); await p.waitForTimeout(7000);

let a, b, c;
if (part('fly')) {
await key('Digit7'); check('7 sends it up', await flying());
a = await pose();
check('about half the overhead view\'s height', a.y - a.ground > 9 && a.y - a.ground < 26, (a.y - a.ground).toFixed(1));
check('the car is in the picture', a.sz < 1 && Math.abs(a.sx) < 0.9 && a.sy > -0.95 && a.sy < 0.3, `${a.sx.toFixed(2)}, ${a.sy.toFixed(2)}`);
await shot('up');
const car0 = [a.cx, a.cz];
await hold('ArrowRight', (y) => { let d = __game.drone().pose.yaw - y; d = Math.atan2(Math.sin(d), Math.cos(d)); return d > 0.6; }, a.yaw);
b = await pose(); check('right turns it right', Math.sin(b.yaw - a.yaw) > 0.5, (b.yaw - a.yaw).toFixed(2));
check('1 is up', await hold('Digit1', (h) => __game.drone().pose.y > h + 15, b.y));
await shot('higher');
b = await pose(); check('2 is down', await hold('Digit2', (h) => __game.drone().pose.y < h - 10, b.y));
check('1 did not vote for a race', await p.evaluate(() => !document.body.classList.contains('voted') && !__game.raceMode?.()?.voted));
b = await pose();
await hold('ArrowUp', ([x, z]) => Math.hypot(__game.drone().pose.x - x, __game.drone().pose.z - z) > 25, [b.x, b.z]);
c = await pose(); check('up arrow flies the way it looks', ((c.x - b.x) * Math.sin(b.yaw) - (c.z - b.z) * Math.cos(b.yaw)) > 15);
for (const [k, side, n] of [['Digit4', 1, '4 is right'], ['Digit3', -1, '3 is left']]) {
  b = await pose(); await hold(k, ([x, z]) => Math.hypot(__game.drone().pose.x - x, __game.drone().pose.z - z) > 12, [b.x, b.z]);
  c = await pose(); const dx = c.x - b.x, dz = c.z - b.z, q = (dx * Math.cos(b.yaw) + dz * Math.sin(b.yaw)) * side, s = dx * Math.sin(b.yaw) - dz * Math.cos(b.yaw);
  check(`${n}, without turning`, q > 9 && Math.abs(c.yaw - b.yaw) < 0.02, `${q.toFixed(1)} m aside, ${s.toFixed(1)} on, ${(c.yaw - b.yaw).toFixed(3)} rad`);
}
check('its line of keys fits the screen', await p.evaluate(() => { const r = document.querySelector('#drone .hint').getBoundingClientRect(); return r.left > 0 && r.right < innerWidth; }));
c = await pose(); check('the car stood still meanwhile', Math.hypot(c.cx - car0[0], c.cz - car0[1]) < 0.5 && c.kmh < 1);
const wheel = (d, n) => p.evaluate(([d, n]) => { for (let i = 0; i < n; i++) document.querySelector('canvas').dispatchEvent(new WheelEvent('wheel', { deltaY: d, bubbles: true, cancelable: true })); }, [d, n]);
await wheel(-100, 40); check('scrolling in is a long lens, 50 times', await until(() => __game.camera.fov < 1.25 && __game.drone().pose.lens > 49, null, 15000), await p.evaluate(() => __game.camera.fov.toFixed(2)));
check('with a little blur, sharp where it looks', await until(() => __game.drone().tele > 0.8 && __game.drone().sight > 3 && __game.drone().sight < 400, null, 10000), await p.evaluate(() => `${__game.drone().tele.toFixed(2)}, ${__game.drone().sight.toFixed(0)} m`));
await shot('tele');
await wheel(100, 60); check('scrolling out a wide one', await until(() => __game.camera.fov > 82 && __game.camera.fov < 86, null, 15000), await p.evaluate(() => __game.camera.fov.toFixed(1)));
check('and none in a wide one', await p.evaluate(() => __game.drone().tele === 0));
await shot('wide');
for (const back of ['Digit7', 'KeyC', 'Escape']) {
  if (!(await pose()).on) { await key('Digit7'); await flying(); }
  await key(back); check(`${back} brings the view back`, await down());
}
check('Esc from the drone did not open the garage', await p.evaluate(() => __game.mode === 'drive'));
await p.waitForTimeout(1500);
a = await pose(); check('and with the car\'s own lens', await p.evaluate(() => __game.camera.fov > 40 && __game.camera.fov < 75), await p.evaluate(() => __game.camera.fov.toFixed(1)));
check('the camera is behind the car again', Math.hypot(a.cam[0] - a.cx, a.cam[2] - a.cz) < 14);
}

if (part('walls')) {
// low, straight on, many ways: never in a house, never under the ground, the map always there
await key('Digit7'); await flying();
await p.evaluate(() => {
  const g = __game, d = g.drone(), w = g.world, W = window.__seen = { n: 0, inside: 0, under: 9, far: 0, high: 0, notReady: 0, step: 0, long: 0, n25: 0 };
  let l = null, t = performance.now();
  const tick = () => { if (!d.on) return requestAnimationFrame(tick); const s = d.pose, cam = g.camera.position, now = performance.now(); W.n++;
    if (w.sdfAt(s.x, s.z) < -0.3) { const r = w.roofSoon(s.x, s.z); if (r !== undefined && s.y < r) { W.inside++; W.at = [s.x, s.y, s.z, r]; } }
    W.under = Math.min(W.under, cam.y - w.heightAt(cam.x, cam.z)); W.far = Math.max(W.far, d.away); W.high = Math.max(W.high, s.y - w.heightAt(s.x, s.z)); if (!w.ready(s.x, s.z)) W.notReady++;
    if (l) W.step = Math.max(W.step, Math.hypot(s.x - l.x, s.y - l.y, s.z - l.z)); l = s; W.long = Math.max(W.long, now - t); if (now - t > 25) W.n25++; t = now; requestAnimationFrame(tick); }; tick();
});
await hold('Digit2', () => __game.drone().pose.y - __game.drone().pose.ground < 2.2);
c = await pose(); check('2 stops over the ground', c.over > 0.9 && c.over < 3, c.over.toFixed(2));
await key('ArrowUp', 'keydown');
for (let i = 0; i < 6; i++) { await p.waitForTimeout(4000); await key('ArrowRight', 'keydown'); await p.waitForTimeout(900); await key('ArrowRight', 'keyup'); }
await key('ArrowUp', 'keyup');
await shot('low');
await hold('Digit1', () => __game.drone().pose.vy > 3 && __game.drone().pose.y - __game.world.heightAt(__game.drone().pose.x, __game.drone().pose.z) > 78, null, 40000);
await key('Digit1', 'keydown'); await p.waitForTimeout(3000); await key('Digit1', 'keyup');
await shot('high');
await key('ArrowUp', 'keydown'); await until(() => __game.drone().away > 470, null, 60000); await p.waitForTimeout(3000); await key('ArrowUp', 'keyup');
await shot('far');
const W = await p.evaluate(() => window.__seen);
check('never inside a house', W.inside === 0, JSON.stringify(W.at || W.n));
check('never under the ground', W.under > 0.4, W.under.toFixed(2));
check('its reach', W.far > 440 && W.far < 502, W.far.toFixed(0));
check('its height', W.high > 70 && W.high < 84, W.high.toFixed(0));
check('the map is there all the way', W.notReady === 0, `${W.notReady} of ${W.n} frames`);
console.log(`     longest step between frames ${W.long.toFixed(0)} ms, ${W.n25} of ${W.n} over 25 ms, furthest move in one ${W.step.toFixed(1)} m`);
await key('KeyC'); check('C from far off', await down());
// (the first moment the car is seen again: nothing of what stands near it is still to be built; Martin, the same evening: "no regression with this with loading objects etc")
{ const at = await p.evaluate(() => ({ jobs: __game.jobs.pending, ready: __game.world.ready(__game.car.x, __game.car.z) })); check('what stands near the car is there as the view opens', at.jobs <= 1 && at.ready, `${at.jobs} jobs`); }
a = await pose(); check('at the car at once', Math.hypot(a.cam[0] - a.cx, a.cam[2] - a.cz) < 14);
check('the map round the car is there', await p.evaluate(() => __game.world.ready(__game.car.x, __game.car.z)));
}

if (part('fix')) {
await key('Digit7'); check('up', await flying());
await hold('Digit4', () => __game.drone().away > 21); await p.waitForTimeout(1200);
a = await pose(); await key('Digit8'); await until(() => __game.drone().pose.state === 'fix'); await p.waitForTimeout(600); b = await pose();
check('8 leaves the picture as it is', Math.abs(b.sx - a.sx) < 0.03 && Math.abs(b.sy - a.sy) < 0.03, `${a.sx.toFixed(3)},${a.sy.toFixed(3)} ${b.sx.toFixed(3)},${b.sy.toFixed(3)}`);
check('the car\'s gauges are back, the drone\'s keys gone', await p.evaluate(() => !document.body.classList.contains('droning') && document.querySelector('#drone').classList.contains('hidden')));
await p.evaluate(() => { const g = __game, d = g.drone(), w = g.world, W = window.__fix = { n: 0, out: 0, under: 9, step: 0, near: 1e9, far: 0, inside: 0, moved: 0 }, V = g.camera.position.constructor, v = new V(); let l = null, la = null; const x0 = g.car.x, z0 = g.car.z;
  const tick = () => { if (d.pose.state !== 'fix') return; const c = g.car, cam = g.camera.position; W.n++; W.moved = Math.max(W.moved, Math.hypot(c.x - x0, c.z - z0)); v.set(c.x, c.y + 0.6, c.z).project(g.camera); if (v.z > 1 || Math.abs(v.x) > 1 || Math.abs(v.y) > 1) W.out++;
    W.under = Math.min(W.under, cam.y - w.heightAt(cam.x, cam.z)); const D = Math.hypot(cam.x - c.x, cam.z - c.z); W.near = Math.min(W.near, D); W.far = Math.max(W.far, D);
    if (w.sdfAt(cam.x, cam.z) < -0.2 && cam.y < w.wallTop(cam.x, cam.z, cam.y)) W.inside++; requestAnimationFrame(tick); }; tick(); });
await key('ArrowUp', 'keydown'); await until(() => window.__fix.moved > 60, null, 60000);
for (let i = 0; i < 4; i++) { await key(i % 2 ? 'ArrowLeft' : 'ArrowRight', 'keydown'); await p.waitForTimeout(1200); await key(i % 2 ? 'ArrowLeft' : 'ArrowRight', 'keyup'); await p.waitForTimeout(1500); }
await key('ArrowUp', 'keyup');
const F = await p.evaluate(() => window.__fix); console.log('     ', JSON.stringify(F));
check('the car is driven', F.moved > 60, F.moved.toFixed(0) + ' m'); check('and never leaves the picture', F.out < F.n * 0.02, `${F.out} of ${F.n}`);
check('never under the ground', F.under > 0.3, F.under.toFixed(2)); check('hardly ever in a house', F.inside < F.n * 0.03, `${F.inside} of ${F.n}`);
await shot('fixed');
await key('Digit8'); await until(() => __game.drone().pose.state === 'fly', null, 15000); c = await pose();
check('8 again: the drone flies', c.state === 'fly' && await until(() => Math.hypot(__game.car.vx, __game.car.vy) < 0.5, null, 20000));
await key('Digit8'); await until(() => __game.drone().pose.state === 'fix'); await key('Digit7'); check('7 from the fixed shot: the car\'s view', await down());
await p.waitForTimeout(500); a = await pose(); check('behind the car', Math.hypot(a.cam[0] - a.cx, a.cam[2] - a.cz) < 14);
await key('Digit8'); check('8 from the car: the shot again', await until(() => __game.drone().pose.state === 'fix' && __game.drone().mix === 1, null, 10000)); b = await pose(); check('with the car in it', Math.abs(b.sx) < 1 && Math.abs(b.sy) < 1, `${b.sx.toFixed(2)},${b.sy.toFixed(2)}`);
await key('KeyC'); check('C: the car\'s view', await down());
await key('KeyO'); await p.waitForTimeout(400); check('O opens the options', await p.evaluate(() => !document.querySelector('#options').classList.contains('hidden')));
}

if (part('spot')) {
await key('KeyD'); check('D sends it up', await flying());
await hold('Digit3', () => __game.drone().away > 20); await p.waitForTimeout(1200);
a = await pose(); await key('Digit9'); check('9: the camera stands', await until(() => __game.drone().pose.state === 'spot', null, 5000)); b = await pose();
check('where it hung', Math.hypot(b.cam[0] - a.cam[0], b.cam[1] - a.cam[1], b.cam[2] - a.cam[2]) < 0.3);
check('the drone\'s keys gone', await p.evaluate(() => !document.body.classList.contains('droning') && document.querySelector('#drone').classList.contains('hidden')));
await p.evaluate(() => { const g = __game, c0 = g.camera.position.clone(), q0 = g.camera.quaternion.clone(), W = window.__spot = { n: 0, off: 0, turn: 0, unready: 0, carUnready: 0, moved: 0, far: 0 }, x0 = g.car.x, z0 = g.car.z;
  const tick = () => { if (g.drone().pose.state !== 'spot') return; W.n++; W.off = Math.max(W.off, g.camera.position.distanceTo(c0)); W.turn = Math.max(W.turn, g.camera.quaternion.angleTo(q0)); if (!g.world.ready(c0.x, c0.z)) W.unready++; if (!g.world.ready(g.car.x, g.car.z)) W.carUnready++; W.moved = Math.max(W.moved, Math.hypot(g.car.x - x0, g.car.z - z0)); requestAnimationFrame(tick); }; tick(); });
await key('ArrowUp', 'keydown'); await until(() => window.__spot.moved > 60, null, 60000); await key('ArrowUp', 'keyup');
let S = await p.evaluate(() => window.__spot); console.log('     ', JSON.stringify(S));
check('the car is driven', S.moved > 60, S.moved.toFixed(0) + ' m'); check('the camera never moved or turned', S.off < 0.01 && S.turn < 0.001, `${S.off.toFixed(4)} m, ${S.turn.toFixed(5)} rad`);
await shot('spot');
// (far off: put along by hand, 40 m at a time, as a drive would take it)
await p.evaluate(async () => { const g = __game, c = g.car; for (let i = 0; i < 24 && Math.hypot(c.x - g.drone().pose.x, c.z - g.drone().pose.z) < 900; i++) { c.x += 40 * Math.sin(c.yaw); c.z -= 40 * Math.cos(c.yaw); c.y = g.world.heightAt(c.x, c.z); await new Promise((r) => setTimeout(r, 700)); } });
S = await p.evaluate(() => ({ ...window.__spot, st: __game.drone().pose.state })); console.log('     ', JSON.stringify(S));
check('the car 700 m off, the camera as it was', S.st === 'spot' && S.moved > 700 && S.off < 0.01, S.moved.toFixed(0) + ' m'); check('the map stayed round the camera', S.unready === 0, S.unready);
const ear = () => p.evaluate(() => ({ k: __game.drone().ears, ...__game.audio.space?.ear }));      // (what is heard goes by the camera: src/audio-ear.js; how it sounds: tools/drone-sound-test.mjs)
a = await ear(); check('the car is heard from the camera, as far off as it is', a.on && a.k === 1 && a.d > 450 && a.level < 0.06, JSON.stringify(a));
check('and is there round the car', await until(() => __game.world.ready(__game.car.x, __game.car.z), null, 15000), `${S.carUnready} of ${S.n} frames without`);
await key('Digit7'); check('7 from far off: the car\'s view', await down(), await p.evaluate(() => __game.drone().pose.state)); await p.waitForTimeout(500); a = await pose(); check('behind the car', Math.hypot(a.cam[0] - a.cx, a.cam[2] - a.cz) < 14);
await key('Digit9'); await p.waitForTimeout(1500); check('9 from too far off: not', !(await pose()).on); a = await ear(); check('and the car as ever', !a.on && a.k === 0, JSON.stringify(a));
await p.evaluate(([x, z]) => { const c = __game.car, w = __game.world; const d = 150; c.x = x + d * Math.sin(c.yaw); c.z = z - d * Math.cos(c.yaw); c.vx = c.vy = 0; c.y = w.heightAt(c.x, c.z); }, [b.x, b.z]); await until(() => __game.world.ready(__game.car.x, __game.car.z)); await p.waitForTimeout(1500);
await key('Digit9'); check('9 from the car: the same place again', await until(() => __game.drone().pose.state === 'spot' && __game.drone().mix === 1, null, 20000)); await p.waitForTimeout(800); c = await pose();
check('to the centimetre', Math.hypot(c.cam[0] - b.cam[0], c.cam[1] - b.cam[1], c.cam[2] - b.cam[2]) < 0.02 && Math.abs(c.yaw - b.yaw) < 0.001);
await key('Digit8'); check('8 from there: it follows', await until(() => __game.drone().pose.state === 'fix', null, 5000)); await key('Digit9'); check('and 9: it stands again', await until(() => __game.drone().pose.state === 'spot', null, 5000));
await p.waitForTimeout(500); await key('Digit9'); check('9 once more: it flies', await until(() => __game.drone().pose.state === 'fly', null, 5000)); await key('KeyD'); check('D: the car\'s view', await down());
}
// 0: a shot found by itself, the camera standing, the car driven in it, another one at the next press
if (part('scene')) {
  const found = () => until(() => __game.drone().pose.state === 'spot', null, 60000), stands = [];
  await key('Digit0'); check('0 from the car: a shot', await found()); await p.waitForTimeout(1500);
  for (let i = 0; i < 4; i++) {
    a = await pose(); const s = await p.evaluate(() => ({ ...__game.drone().scene }));
    stands.push([a.x, a.z]);
    check(`shot ${i + 1}: the car in the picture, the camera over the ground`, a.sz < 1 && Math.abs(a.sx) < 0.5 && Math.abs(a.sy) < 0.5 && a.over > 1.5, `${s.dist.toFixed(0)} m off, ${s.lens.toFixed(1)} times, ${a.sx.toFixed(2)} ${a.sy.toFixed(2)}`);
    if (i < 3) { await key('Digit0'); await until(() => __game.drone().pose.state === 'cut', null, 5000); await found(); await p.waitForTimeout(1200); }
  }
  check('each from another place', stands.every((s, i) => stands.every((r, j) => i === j || Math.hypot(s[0] - r[0], s[1] - r[1]) > 5)));
  b = await pose(); await key('ArrowUp', 'keydown'); check('the car drives', await until(([x, z]) => Math.hypot(__game.car.x - x, __game.car.z - z) > 15, [b.cx, b.cz], 60000)); await key('ArrowUp', 'keyup');
  c = await pose(); check('the camera stands', Math.hypot(c.cam[0] - b.cam[0], c.cam[1] - b.cam[1], c.cam[2] - b.cam[2]) < 0.01);
  await key('Digit9'); check('9 flies on from there', await flying()); await key('Digit0'); check('0 while it flies: a shot', await until(() => __game.drone().pose.state === 'cut', null, 5000) && await found());
  await key('Digit7'); check('7: back to the car', await down());
}

if (part('reset')) {
await key('Digit7'); await flying(); await p.waitForTimeout(500); a = await pose();
const click = () => p.click('#drone .re', { timeout: 60000 });
const font = await p.evaluate(() => { const s = (q) => { const c = getComputedStyle(document.querySelector(q)); return [c.fontFamily, c.fontSize, c.fontWeight, c.letterSpacing, c.color].join(); }; return [s('#drone .who .re'), s('#drone .who span')]; });
check('RESET in the line\'s own font', font[0] === font[1], font[0] === font[1] ? '' : font.join(' | '));
check('at its right end', await p.evaluate(() => { const r = document.querySelector('#drone .re').getBoundingClientRect(), z = document.querySelector('#drone .z').getBoundingClientRect(), w = document.querySelector('#drone .who').getBoundingClientRect(); return r.left > z.right - 8 && r.right <= w.right + 1; }));
for (const [far, n] of [[45, 'near'], [130, 'far off']]) {
  await hold('ArrowRight', (y) => Math.abs(__game.drone().pose.yaw - y) > 0.7, a.yaw); await hold('ArrowUp', (d) => __game.drone().away > d, far); await hold('Digit1', (h) => __game.drone().pose.y > h + 8, a.y);
  await p.evaluate(() => { for (let i = 0; i < 6; i++) document.querySelector('canvas').dispatchEvent(new WheelEvent('wheel', { deltaY: -100, bubbles: true, cancelable: true })); });
  await p.waitForTimeout(600); await click();
  check(`RESET from ${n}: where it began`, await until(([x, y, z]) => { const c = __game.camera.position, g = __game.car, d = __game.drone().pose; return d.state === 'fly' && Math.hypot(c.x - g.x - x, c.y - y, c.z - g.z - z) < 1 && Math.abs(d.lens - 1) < 0.02; }, [a.cam[0] - a.cx, a.cam[1], a.cam[2] - a.cz], 25000), JSON.stringify(await pose()));
  b = await pose(); check('looking as it did', Math.abs(Math.atan2(Math.sin(b.yaw - a.yaw), Math.cos(b.yaw - a.yaw))) < 0.05 && Math.abs(b.tilt - a.tilt) < 0.05);
}
await p.waitForTimeout(500); b = await pose(); await hold('ArrowUp', ([x, z]) => Math.hypot(__game.drone().pose.x - x, __game.drone().pose.z - z) > 8, [b.x, b.z]); check('the keys fly it on', true);
await key('Digit7'); await down();
}
if (part('ways')) {
{ // a lap on the move and a race's grid refuse it; a lap that stands ends; a race that takes the car while it flies has the view back
  const say = (o, k, v) => p.evaluate(([o, k, v]) => Object.defineProperty(__game[o](), k, { configurable: true, get: () => v }), [o, k, v]);
  const speed = (v) => p.evaluate((v) => { __game.car.vx = v; }, v);
  await say('race', 'running', true); await speed(20); await key('Digit7');
  check('a lap on the move is not lost to it', !(await pose()).on);
  await until(() => Math.abs(__game.car.vx) < 0.5, null, 20000); await p.waitForTimeout(500); await key('Digit7'); check('from a standstill it goes up', await flying(), await p.evaluate(() => JSON.stringify([__game.car.vx, __game.car.crash, __game.drone().pose.state, [...document.querySelectorAll('#hud *')].filter((e) => !e.children.length && /DRONE/.test(e.textContent)).map((e) => e.textContent)])));
  await say('race', 'running', false);
  await say('raceMode', 'holding', true); check('a race takes the car: the car\'s view', await down());
  await key('Digit7'); await p.waitForTimeout(300); check('none on a race\'s grid', !(await pose()).on);
  await say('raceMode', 'holding', false);
}
await key('KeyM'); await p.waitForTimeout(600); await key('Digit7'); await p.waitForTimeout(300);
check('none with the map open', !(await pose()).on); await key('KeyM'); await p.waitForTimeout(600);
await key('Digit7'); await flying(); await key('KeyH'); check('H: the car\'s view again', await down()); await p.waitForTimeout(4000);
await until(() => { const r = document.querySelector('#ready'); return !r || r.classList.contains('hidden') || getComputedStyle(r).opacity === '0'; }, null, 30000);
await p.waitForTimeout(3000);
await key('Digit7'); await flying(); await key('KeyG'); check('G: the garage', await down() && await p.evaluate(() => __game.mode === 'menu' && !document.body.classList.contains('droning')));
await p.evaluate(() => { __game.startDriving(true); __game.input?.setWasd?.(true); }); await until(() => __game.mode === 'drive' && !__game.flying); await p.waitForTimeout(3000);
if (await p.evaluate(() => !!__game.input?.wasd)) { await key('KeyD'); await p.waitForTimeout(400); check('WASD: D does not', !(await pose()).on); await key('Digit7'); check('WASD: 7 does', await flying()); await key('Digit7'); await down(); } else console.log('     (no input in the test hook: WASD not tried)');
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
