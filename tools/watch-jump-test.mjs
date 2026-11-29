// JUMP TO PLAYER while watching (src/spectate.js, main.js jumpBehind; Martin 29 Nov 2026). Needs the game and its server
// on :8787 (npm run build; npx wrangler dev --port 8787) and Playwright. Usage: node tools/watch-jump-test.mjs [picture dir]
// A (desktop) watches B driving the race track; the button sits to the right of BACK TO MY CAR (also in a small 844x390
// window), J puts A's own car at a standstill a few metres behind B, facing B's way, and the watching ends. Then the
// button by a click, with B standing still. A record replay shows no such button.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const dir = process.argv[2] || '.';
const P = JSON.parse(fs.readFileSync(new URL('../src/race/track.json', import.meta.url))).pts;
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const open = async (car, name) => {
  const b = await chromium.launch({ args });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  p.on('pageerror', (e) => console.log('PAGEERR', name, e.message));
  await p.addInitScript((n) => { localStorage.setItem('kvissuroam.name', n); }, name);
  await p.goto('http://localhost:8787/?q=low&trees=old');
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  await p.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
  return [b, p];
};
const key = (p, type, code) => p.evaluate(([t, c]) => window.dispatchEvent(new KeyboardEvent(t, { code: c, bubbles: true })), [type, code]);
const place = (p, i) => p.evaluate(([x, z, a, b]) => __game.place({ x, z, yaw: Math.atan2(a - x, -(b - z)) }), [P[i][0], P[i][1], P[i + 3][0], P[i + 3][1]]);
const shot = async (p, f) => {
  await p.evaluate(() => { const r = __game.renderer; r.render = r.realRender; });
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${dir}/${f}` });
  await p.evaluate(() => { __game.renderer.render = () => {}; });
};
const ok = (cond, what) => { console.log(cond ? 'PASS' : 'FAIL', what); if (!cond) process.exitCode = 1; };
const carOf = (p) => p.evaluate(() => { const c = __game.car; return { x: c.x, z: c.z, y: c.y, yaw: c.yaw, v: Math.hypot(c.vx, c.vy) }; });
const watchOf = (p) => p.evaluate(() => ({ id: __game.watch()?.id || null, pill: !document.querySelector('#watch').classList.contains('hidden') }));
// where A stands against B: metres behind B along B's heading, metres to the side, the heading difference
const rel = (a, b) => {
  const fx = Math.sin(b.yaw), fz = -Math.cos(b.yaw), dx = a.x - b.x, dz = a.z - b.z;
  const dy = Math.atan2(Math.sin(a.yaw - b.yaw), Math.cos(a.yaw - b.yaw));
  return { back: -(dx * fx + dz * fz), side: Math.abs(dx * fz - dz * fx), turn: Math.abs(dy) * 180 / Math.PI };
};
const watchB = async () => {
  await A.waitForFunction(() => document.querySelector('#people .who li[data-id]'), null, { timeout: 30000 });
  await A.click('#people .who li[data-id]');
  await A.waitForFunction(() => __game.watch().view && !document.querySelector('#watch .jump').classList.contains('off'), null, { timeout: 120000 });
};

const [ba, A] = await open('w201', 'Watcher');
const [bb, B] = await open('m3', 'Driver');
await place(A, 100); await place(B, 1500);
await A.waitForTimeout(4000);
await key(B, 'keydown', 'ArrowUp');
await watchB();
await A.waitForTimeout(2500);
const boxes = await A.evaluate(() => {
  const r = (s) => { const b = document.querySelector(s).getBoundingClientRect(); return { l: b.left, r: b.right, t: b.top, b: b.bottom }; };
  return { back: r('#watch .back'), jump: r('#watch .jump'), w: innerWidth };
});
ok(boxes.jump.l > boxes.back.r && Math.abs(boxes.jump.t - boxes.back.t) < 3, `JUMP TO PLAYER right of BACK TO MY CAR (${JSON.stringify(boxes)})`);
await shot(A, 'watch-jump-1280.png');
await A.setViewportSize({ width: 844, height: 390 });
await A.waitForTimeout(800);
const small = await A.evaluate(() => { const b = document.querySelector('#watch').getBoundingClientRect(); return { l: b.left, r: b.right, w: innerWidth }; });
ok(small.l >= 0 && small.r <= small.w, `fits a 844x390 window (${JSON.stringify(small)})`);
await shot(A, 'watch-jump-844.png');
await A.setViewportSize({ width: 1280, height: 720 });

// J while B is moving: A behind where B was at that moment
const b0 = await carOf(B);
await key(A, 'keydown', 'KeyJ'); await key(A, 'keyup', 'KeyJ');
const b1 = await carOf(B);
await A.waitForTimeout(600);
let a = await carOf(A), w = await watchOf(A);
const r1 = rel(a, b0), r1b = rel(a, b1);
console.log('B moving', (b0.v * 3.6).toFixed(0), 'km/h; A against B then:', JSON.stringify(r1), 'against B after the key:', JSON.stringify(r1b));
ok(!w.id && !w.pill, 'J: watching ended, pill gone');
ok(a.v < 0.3, `A stands still (${a.v.toFixed(2)} m/s)`);
ok((r1.back > 3 && r1.back < 40) || (r1b.back > 3 && r1b.back < 40), 'A is behind B');
ok(Math.min(r1.turn, r1b.turn) < 25, 'A faces B\'s way');
ok(!(await A.evaluate(() => __game.race()?.running)), 'no lap running for A');
await shot(A, 'watch-jump-after.png');

// the button with B standing still
await key(B, 'keyup', 'ArrowUp');
await B.evaluate(() => { const c = __game.car; c.vx = c.vy = 0; });
await place(B, 2200);
await B.waitForTimeout(3000);
await watchB();
await A.waitForTimeout(1500);
const bs = await carOf(B);
await A.click('#watch .jump');
await A.waitForTimeout(800);
a = await carOf(A); w = await watchOf(A);
const r2 = rel(a, bs);
console.log('B still; A against B:', JSON.stringify(r2), 'gap', Math.hypot(a.x - bs.x, a.z - bs.z).toFixed(1));
ok(!w.id && r2.back > 5 && r2.back < 30 && r2.side < 6 && r2.turn < 20, 'click: just behind the standing car, same way');
ok(a.v < 0.3, 'A stands still after the click');
await A.waitForTimeout(3000);
const a2 = await carOf(A);
ok(Math.hypot(a2.x - bs.x, a2.z - bs.z) > 4.5, 'no overlap with B a few seconds later');

await ba.close(); await bb.close();
