// Pirita-Kose's out-lap glow (Martin 1 Dec 2026: "if i spawn back to kloostrimetsa start then make me halo if im on
// the way to the start finish to start a flying lap"). Two browsers in Tallinn's room (?city=tallinn): A is put on the start (H) and
// driven off the pad and along the lap to the line; B, parked beside A's way, should see the pink glow under A's car
// the whole way (OUTLAP, src/net/multiplayer.js), then the hotlap's own glow over the line, and none once A is put
// somewhere else off the lap. Needs the game served with its server on :8787 (npm run build && npx wrangler dev --port
// 8787) and Playwright. Usage: node tools/outlap-halo-test.mjs
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'fs';
const T = JSON.parse(fs.readFileSync(new URL('../src/race/pirita.json', import.meta.url)));
const P = T.pts, N = P.length;
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const open = async (car) => {
  const b = await chromium.launch({ args });
  const p = await b.newPage({ viewport: { width: 1000, height: 600 } });
  p.on('pageerror', (e) => console.log('PAGEERR', car, e.message));
  await p.goto('http://localhost:8787/?city=tallinn&q=low&trees=old');
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  return [b, p];
};
const at = (i, side = 0) => {
  const a = P[(i + N) % N], b = P[(i + 1 + N) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
  return { x: a[0] - uz * side, z: a[1] + ux * side, yaw: Math.atan2(ux, -uz) };
};
// move A's car without putting it (place() would end the out-lap and make it fresh anyway): set its pose, keep it still
const move = (p, q) => p.evaluate((q) => { const c = __game.car; c.x = q.x; c.z = q.z; c.yaw = q.yaw; c.vx = c.vy = 0; }, q);
// what B sees of A: its glow shown or not, its name's HOTLAP tag
// (polled for up to 10 s: after B is put somewhere, A is its far stand-in until its whole car is back in B's scene)
const glowNow = (p) => p.evaluate(() => { let n = 0; __game.scene.traverse((o) => { if (o.name === 'hotlap glow' && o.visible && o.parent?.visible !== false) n++; }); return n; });
const glow = async (p, want = 1) => { let n = 0; for (let k = 0; k < 20; k++) { n = await glowNow(p); if (n === want) break; await p.waitForTimeout(500); } return n; };
const tag = (p) => p.evaluate(() => [...document.querySelectorAll('.pname.hot')].length);
let fails = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) fails++; };

const [ba, A] = await open('f40');
const [bb, B] = await open('w201');
console.log('both driving', process.uptime() | 0);
const lap = (p) => p.evaluate(() => ({ on: __game.lane().on, run: __game.race().running }));

// A: H (onto the start pad); B: parked 9 m beside the lap a little way on (seeing A)
await A.evaluate(() => __game.goHome());
await B.evaluate((q) => __game.place(q), at(2660, -9));
// (B's picture of A is its far stand-in until A's whole car is built there: in software drawing that takes a while)
await B.waitForFunction(() => { let n = 0; __game.scene.traverse((o) => { if (o.name === 'hotlap glow' && o.visible) n++; }); return n > 0; }, null, { timeout: 200000, polling: 1000 }).catch(() => {});
check((await lap(A)).on, 'A on the pad after H: on its way to the line');
check(await glow(B) === 1, 'B sees the glow under A on the pad');
check(await tag(B) === 0, 'B sees no HOTLAP tag over A on the pad');
// A off the pad along the link onto the lap and on round to the line (B comes along beside, 9 m off)
const pad = await A.evaluate(() => ({ x: __game.car.x, z: __game.car.z }));
const E = at(2672), C = { x: pad.x + 17, z: pad.z + 5.6 };
for (let k = 1; k <= 10; k++) { const u = k / 10; await move(A, { x: (1 - u) ** 2 * pad.x + 2 * (1 - u) * u * C.x + u * u * E.x, z: (1 - u) ** 2 * pad.z + 2 * (1 - u) * u * C.z + u * u * E.z, yaw: E.yaw }); await A.waitForTimeout(400); }
check((await lap(A)).on, 'A off the pad onto the lap: still on its way');
for (const i of [2700, 2760, 2820, 2880, 2930]) {
  await B.evaluate((q) => __game.place(q), at(i + 4, -9));
  await move(A, at(i)); await A.waitForTimeout(2600);
  const l = await lap(A), g = await glow(B);
  check(l.on && g === 1, `lap point ${i} (${Math.round(N - i) * 2} m to the line): A on its way ${l.on}, B sees the glow ${g === 1}`);
}
// over the line: the lap runs, the hotlap's glow and tag
await move(A, at(N - 3)); await A.waitForTimeout(300);
await A.evaluate(() => { __game.car.vx = 20; });
await A.waitForFunction(() => __game.race().running, null, { timeout: 20000 }).catch(() => {});
await move(A, at(6)); await A.waitForTimeout(500);
const l2 = await lap(A);
check(!l2.on && l2.run, `over the line: out-lap over ${!l2.on}, lap running ${l2.run}`);
await B.evaluate((q) => __game.place(q), at(10, -9)); await move(A, at(8)); await A.waitForTimeout(2600);
check(await glow(B) === 1, 'B sees the hotlap glow under A on the lap');
// put somewhere else off the lap: no glow
await A.evaluate(() => __game.place({ x: -700, z: 600, yaw: 0 }));
await A.waitForTimeout(4000);
check(await glow(B, 0) === 0, 'A put off the lap: B sees no glow');
console.log(fails ? `${fails} FAILED` : 'all ok');
await ba.close(); await bb.close();
process.exit(fails ? 1 : 0);
