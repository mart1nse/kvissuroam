// The Pirita velodrome's spot on its back straight (Tallinn, src/main.js veloSpawn / veloBack / goVelo):
//   node tools/velo-spawn-test.mjs            (vite dev server on :5173, Playwright)
// Checks: the VELODROME button is there and puts the car on the back straight, on the bank once the velodrome has
// built itself; H after leaving it under 10 s ago puts the car back there, so does H later within 30 m of its outer
// edge, and H later and further off goes to the Pirita-Kose start as before; H from a drive that never was on it too.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 844, height: 390 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.mode === 'drive', null, { timeout: 240000 });
await sleep(3000);

// where the car is, by the velodrome's own measure
const at = () => p.evaluate(async () => {
  const R = await import('/src/race/velorules.js');
  const c = __game.car, w = R.where(c.x, c.z);
  return { u: w.u, v: w.v, dout: w.dout, x: c.x, z: c.z, y: c.y, ground: __game.world.heightAt(c.x, c.z) };
});
const onSpot = (a) => Math.abs(a.u) < 3 && a.v < -30 && a.v > -42;
// the car moved there by hand (no `place`: as if it had driven), to stand
const moveTo = (u, v) => p.evaluate(async ([u, v]) => {
  const R = await import('/src/race/velorules.js');
  const [x, z] = R.toXZ(u, v), c = __game.car;
  c.x = x; c.z = z; c.y = __game.world.heightAt(x, z) + 0.6; c.vx = 0; c.vy = 0; c.vz = 0;
}, [u, v]);

const btn = await p.$('#trackpills [data-act="track-velo"]');
check(!!btn && await btn.isVisible(), 'the VELODROME button is on the driving screen');
const box = await p.evaluate(() => { const r = document.querySelector('#trackpills').getBoundingClientRect(); return [r.left, r.right, innerWidth]; });
check(box[0] >= 0 && box[1] <= box[2], 'the track buttons fit on a phone\'s screen (844 wide)', box.map((n) => n.toFixed(0)).join(' '));

// from far off (Kadriorg), the button: the back straight
await p.evaluate(() => __game.place({ x: 0, z: 0, yaw: 0 }));
await sleep(2000);
await p.click('#trackpills [data-act="track-velo"]');
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 180000 }).catch(() => {});
await sleep(4000);
let a = await at();
check(onSpot(a), 'VELODROME: on the back straight', `u ${a.u.toFixed(1)} v ${a.v.toFixed(1)}`);
check(Math.abs(a.y - a.ground) < 1.2, 'VELODROME: on the bank, not under it', `car ${a.y.toFixed(2)}, surface ${a.ground.toFixed(2)}`);

// off the velodrome over the edge, H 3 s later from 60 m off: back on the spot
await moveTo(-100, -40);
await sleep(3000);
await p.keyboard.press('KeyH'); await sleep(1500);
a = await at();
check(onSpot(a), 'H under 10 s after leaving: back on the back straight', `u ${a.u.toFixed(1)} v ${a.v.toFixed(1)}`);

// 12 s later within 30 m of the edge: back on the spot
await sleep(1500);
await moveTo(-90, -10);
await sleep(12000);
a = await at();
const d20 = a.dout;
await p.keyboard.press('KeyH'); await sleep(1500);
a = await at();
check(onSpot(a), 'H 12 s after leaving, within 30 m of the edge: back on the back straight', `${d20.toFixed(1)} m out; u ${a.u.toFixed(1)} v ${a.v.toFixed(1)}`);

// 12 s later 60 m off: the usual start (Pirita-Kose)
await sleep(1500);
await moveTo(-130, -40);
await sleep(12000);
a = await at();
const d60 = a.dout;
await p.keyboard.press('KeyH'); await sleep(1500);
a = await at();
check(!onSpot(a), 'H 12 s after leaving, 60 m off: the usual start', `${d60.toFixed(1)} m out; u ${a.u.toFixed(1)} v ${a.v.toFixed(1)}`);

// a drive that never was on the velodrome, near it: H is the usual start
await p.evaluate(async () => { const R = await import('/src/race/velorules.js'); const [x, z] = R.toXZ(-90, -10); __game.place({ x, z, yaw: 0 }); });
await sleep(2000);
await p.keyboard.press('KeyH'); await sleep(1500);
a = await at();
check(!onSpot(a), 'H near it from a drive that was never on it: the usual start', `u ${a.u.toFixed(1)} v ${a.v.toFixed(1)}`);

await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
