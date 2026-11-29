// A thumbs up by pointing at a player's car (src/carlike.js, Martin 2026-11-29). B's car stands ahead of A's (a
// desktop) and of C's (a phone, 844 x 390, touch). Checked: A's mouse moved onto B's car shows the half see-through
// thumb over it (and nothing once the mouse rests for a while); a click gives B a thumbs up (B's count and the sign
// on B's car), then the thumb reads CLICK TO TAKE BACK and a second click takes it back (B's count back to 0, A no
// longer has B as liked); on the phone a tap on B's car, made while another finger holds GAS, gives one and the GAS
// stays held, a second tap takes it back; a tap on the empty road gives nothing. Also how long the pointing costs a
// frame with a crowd of cars near (pointCars + the box test, timed around carLike.frame).
// Needs the game with its server on :8787 (npm run build, then npx wrangler dev --port 8787) and Playwright. ~4 min.
// Usage: node tools/carlike-test.mjs [folder for pictures]
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const P = JSON.parse(fs.readFileSync(new URL('../src/race/track.json', import.meta.url))).pts;
const out = process.argv[2] || '.';
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
let fails = 0;
const ok = (what, v) => { console.log(`${v ? 'ok  ' : 'FAIL'} ${what}`); if (!v) fails++; };
const open = async (car, name, phone = false) => {
  const b = await chromium.launch({ args });
  const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 } : { viewport: { width: 1000, height: 600 } });
  p.on('pageerror', (e) => console.log('PAGEERR', name, e.message));
  await p.addInitScript((n) => { try { localStorage.setItem('kvissuroam.name', n); } catch {} }, name);
  await p.goto('http://localhost:8787/?q=low&trees=old');
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  return [b, p];
};
const place = (p, i) => p.evaluate(([x, z, yaw]) => __game.place({ x, z, yaw }), [P[i][0], P[i][1], 2.7085]);
// where B's car is on a page's screen (its middle, half way up), from the same boxes carlike.js tests
const carAt = (p) => p.evaluate(() => {
  const mp = __game.mp(), c = mp.pointCars([], 150).find((x) => mp.nameOf(x.id) === 'TESTB');
  if (!c) return null;
  const V = __game.camera.position.clone().set(c.x, c.y + c.h * 0.5, c.z).project(__game.camera), cv = __game.renderer.domElement.getBoundingClientRect();
  return { id: c.id, x: cv.left + (V.x + 1) / 2 * cv.width, y: cv.top + (1 - V.y) / 2 * cv.height };
});
const thumb = (p) => p.evaluate(() => { const e = document.querySelector('#carlike'); return e ? { cls: e.className, say: e.querySelector('span').textContent } : null; });
const bKn = () => B.evaluate(() => __game.mp().myKudos.kn);

const [ba, A] = await open('impreza', 'TESTA');
const [bb, B] = await open('m3', 'TESTB');
const [bc, C] = await open('crv', 'TESTC', true);
await place(B, 1708); await place(A, 1700); await place(C, 1692);
for (const p of [A, C]) await p.waitForFunction(() => __game.mp().pointCars([], 150).some((x) => __game.mp().nameOf(x.id) === 'TESTB'), null, { timeout: 60000 });
await A.waitForTimeout(4000);

// ---- desktop
let at = await carAt(A);
ok(`A sees B's car on the screen (${at && `${at.x | 0}, ${at.y | 0}`})`, !!at);
await A.mouse.move(at.x - 60, at.y - 120); await A.mouse.move(at.x, at.y, { steps: 4 });
await A.waitForTimeout(300);
let t = await thumb(A);
ok(`hover: half see-through thumb over B (${t?.cls})`, /\bon\b/.test(t?.cls) && /\bcan\b/.test(t?.cls));
await A.screenshot({ path: `${out}/carlike-hover.png` });
await A.mouse.move(20, 20); await A.waitForTimeout(200);
ok('mouse off the car: no thumb', !/\bon\b/.test((await thumb(A))?.cls));
at = await carAt(A);
await A.mouse.click(at.x, at.y);
await B.waitForFunction(() => __game.mp().myKudos.kn === 1, null, { timeout: 8000 }).catch(() => {});
ok(`click: B got a thumbs up (kn ${await bKn()})`, (await bKn()) === 1);
await B.waitForFunction(() => __game.kudos().showing > 0, null, { timeout: 8000 }).catch(() => {});
ok('B\'s car shows the sign', (await B.evaluate(() => __game.kudos().showing)) > 0);
await A.waitForTimeout(1600);
at = await carAt(A); await A.mouse.move(at.x + 2, at.y + 1);
await A.waitForTimeout(200);
t = await thumb(A);
ok(`hover after: solid, "${t?.say}"`, /\bgiven\b/.test(t?.cls) && t?.say === 'CLICK TO TAKE BACK');
await A.screenshot({ path: `${out}/carlike-given.png` });
ok('A has B as liked', await A.evaluate((id) => __game.mp().liked(id), at.id));
await A.mouse.click(at.x, at.y);
await B.waitForFunction(() => __game.mp().myKudos.kn === 0, null, { timeout: 8000 }).catch(() => {});
ok(`second click took it back (B kn ${await bKn()})`, (await bKn()) === 0);
await B.waitForFunction(() => __game.kudos().showing === 0, null, { timeout: 8000 }).catch(() => {});
ok('A no longer has B as liked', !(await A.evaluate((id) => __game.mp().liked(id), at.id)));
ok('B\'s sign went', (await B.evaluate(() => __game.kudos().showing)) === 0);
// (a mouse left resting: after its few seconds the thumb goes, even over the car)
await A.waitForTimeout(6500);
ok('mouse resting 6.5 s: no thumb', !/\bon\b/.test((await thumb(A))?.cls));

// ---- the cost of pointing, with a crowd of cars near (the box test over each car, every frame while pointing)
const cost = await A.evaluate(async () => {
  const mp = __game.mp(), cars = mp.pointCars([], 150), c0 = cars[0];
  // (60 cars: the one there, copied around it as pointCars would give them)
  const real = mp.pointCars, crowd = Array.from({ length: 60 }, (_, i) => ({ ...c0, id: c0.id + i, x: c0.x + (i % 10) * 6 - 27, z: c0.z + Math.floor(i / 10) * 8 - 20 }));
  mp.pointCars = (o) => { o.length = 0; o.push(...crowd); return o; };
  const cv = __game.renderer.domElement, r = cv.getBoundingClientRect();
  cv.dispatchEvent(new PointerEvent('pointermove', { pointerType: 'mouse', clientX: r.left + r.width / 2, clientY: r.top + r.height / 2, bubbles: true }));
  const cl = __game.carLike(), t = [];
  for (let i = 0; i < 400; i++) { const a = performance.now(); cl.frame(true); t.push(performance.now() - a); }
  mp.pointCars = real;
  t.sort((x, y) => x - y);
  return { median: t[200], p99: t[396], max: t[399] };
});
console.log(`pointing, 60 cars near (ms a frame): median ${cost.median.toFixed(3)}, p99 ${cost.p99.toFixed(3)}, max ${cost.max.toFixed(3)}`);
ok('pointing costs well under a millisecond a frame', cost.p99 < 0.5);

// ---- phone: a tap with another finger on GAS (CDP touch points: the pedal's finger stays down)
await place(A, 1500);               // (A out of the way: its car stood between C's and B's)
await C.waitForTimeout(5000);
const cdp = await C.context().newCDPSession(C);
const gas = await C.evaluate(() => { const r = document.querySelector('[data-ctl="up"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
let ct = await carAt(C);
ok(`C sees B's car (${ct && `${ct.x | 0}, ${ct.y | 0}`})`, !!ct);
const touch = (type, pts) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: pts.map((q, i) => ({ x: q.x, y: q.y, id: q.id ?? i })) });
// (drawing off for the taps: on this machine's software graphics a frame takes ~300 ms, and a finger held that long is no tap)
await C.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
await touch('touchStart', [{ ...gas, id: 1 }]);
await C.waitForTimeout(300);
await touch('touchStart', [{ ...gas, id: 1 }, { ...ct, id: 2 }]);
await C.waitForTimeout(80);
await touch('touchEnd', [{ ...ct, id: 2 }]);            // (CDP: the points that end)
await C.waitForTimeout(200);
const held = await C.evaluate(() => !!__game.ctl?.up);
await B.waitForFunction(() => __game.mp().myKudos.kn === 1, null, { timeout: 8000 }).catch(() => {});
ok(`phone tap on B with GAS held: B got one (kn ${await bKn()})`, (await bKn()) === 1);
ok('GAS still held', held);
t = await thumb(C);
ok(`phone: "${t?.say}"`, t?.say === 'TAP AGAIN TO TAKE BACK');
await C.evaluate(() => { const r = __game.renderer; r.render = r.realRender; });
await C.waitForTimeout(400);
await C.screenshot({ path: `${out}/carlike-phone.png` });
await C.evaluate(() => { __game.renderer.render = () => {}; });
await touch('touchEnd', [{ ...gas, id: 1 }]);
await C.waitForTimeout(400);
ct = await carAt(C);
await C.touchscreen.tap(ct.x, ct.y);
await B.waitForFunction(() => __game.mp().myKudos.kn === 0, null, { timeout: 8000 }).catch(() => {});
ok(`phone second tap took it back (B kn ${await bKn()})`, (await bKn()) === 0);
await C.waitForTimeout(500);
await C.touchscreen.tap(422, 40);
await C.waitForTimeout(1500);
ok(`tap on the sky: nothing (B kn ${await bKn()})`, (await bKn()) === 0);

console.log(fails ? `${fails} FAILED` : 'all passed');
for (const b of [ba, bb, bc]) await b.close();
process.exit(fails ? 1 : 0);
