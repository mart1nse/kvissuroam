// The gate at Biķernieki's start (Martin, 1 Jan 2027: speedway left, rallycross right, the Old Town through a portal of its own on the right, "keep the speed you are driving through the portal in the next spawn"; src/world/riga/bikgate.js).
// On a dev server, a minute or two; the game's own frames, whole cars driven through each part:
//   node --import ./tools/draw-nothing.mjs tools/bik-gate-test.mjs [port=5198] [touch] [only=sides|lap|city]       (the three side by side: under a minute)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const json = (f) => JSON.parse(readFileSync(new URL('../src/race/' + f, import.meta.url)));
const LAP = json('bikernieki.json'), P = LAP.pts;
const ONLY = arg('only', ''), doing = (k) => !ONLY || ONLY === k;
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const at = (m, q) => { const i = Math.floor(m / 2), a = P[i], b = P[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l, k = m / 2 - i; return { x: a[0] + (b[0] - a[0]) * k - tz * q, z: a[1] + (b[1] - a[1]) * k + tx * q, yaw: Math.atan2(tx, -tz) }; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(process.argv.includes('touch') ? { ...devices['Pixel 7 landscape'] } : { viewport: { width: 640, height: 360 } });
const p = await ctx.newPage(), errs = new Set();
p.on('pageerror', (e) => errs.add(e.message));
await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&q=low&riga=1&city=riga`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.speedLap?.(), null, { timeout: 300000 });
const home = async () => {
  await p.evaluate(() => document.querySelector('[data-act="track-toome"]').click());
  await p.waitForFunction(() => __game.bikGate()?.shown && !document.querySelector('#getready').classList.contains('show'), null, { timeout: 120000 });
  await p.waitForTimeout(500);
};
await p.waitForFunction(() => __game.bikGate()?.done, null, { timeout: 180000 });
await home();
const car = () => p.evaluate(() => { const c = __game.car; return { x: c.x, z: c.z, yaw: c.yaw, v: c.vx, gear: c.gear, id: c.spec.id }; });
const s = { x: 7783.4, z: -2090.5, yaw: 2.4086 }, c0 = await car();
check('a car is put where his stood in the picture', LAP.spawn === 1476 && Math.abs(c0.yaw - s.yaw) < 0.03 && Math.hypot(c0.x - s.x, c0.z - s.z) < 0.3, `${Math.hypot(c0.x - s.x, c0.z - s.z).toFixed(2)} m off`);

// (under DRIVE's loading bar a car takes no gas: asked until it does)
for (let k = 0, on = false; k < 60 && !on; k++) { await p.keyboard.down('ArrowUp'); await p.waitForTimeout(400); on = await p.evaluate(() => __game.car.throttle > 0.5); await p.keyboard.up('ArrowUp'); await p.waitForTimeout(400); }
// driven from m metres along at q, v metres a second, the gas held; what the car was as it left the gate and first moved again
const through = async (q, v, from = at(2952, q)) => {
  await home();
  await p.evaluate(({ a, v }) => {
    const g = __game, c = g.car; c.x = a.x; c.z = a.z; c.yaw = a.yaw; c.y = g.world.heightAt(a.x, a.z); c.vx = v; c.gear = v > 30 ? 4 : 2;
    const T = window.__T = { far: null, still: 0, last: v, lastGear: c.gear, t0: performance.now() };
    let px = c.x, pz = c.z;
    const look = () => {
      const d = Math.hypot(c.x - px, c.z - pz); px = c.x; pz = c.z;
      if (!T.at && d > 60) { T.at = { x: c.x, z: c.z, yaw: c.yaw }; T.t = performance.now(); } else if (!T.at) { T.last = c.vx; T.lastGear = c.gear; }
      if (T.at && !T.far && d > 0.02 && d < 20) T.far = { v: c.vx, gear: c.gear, wait: T.still };
      if (T.at && !T.far && d <= 0.02) T.still++;
      T.run = requestAnimationFrame(look);
    };
    look();
  }, { a: from, v });
  await p.keyboard.down('ArrowUp');
  await p.waitForFunction(() => __T.far || performance.now() - __T.t0 > 9000, null, { timeout: 60000 });
  await p.keyboard.up('ArrowUp');
  return p.evaluate(() => { cancelAnimationFrame(__T.run); return __T; });
};
if (doing('sides')) for (const [name, q, f, i] of [['speedway', -5.5, 'speedway.json', 212], ['rallycross', 4.9, 'bikrx.json', 1020]]) for (const v of [8, 40]) {
  const t = await through(q, v), E = json(f).pts[i];
  check(`${name}: out on its straight at ${Math.round(v * 3.6)} km/h`, !!t.at && Math.hypot(t.at.x - E[0], t.at.z - E[1]) < 5, JSON.stringify(t.at));
  check(`${name}: the speed and the gear kept, driving from the first frame on`, !!t.far && Math.abs(t.far.v - t.last) < 2.5 && Math.abs(t.far.gear - t.lastGear) <= 1 && t.far.wait <= 1, t.far ? `${t.last.toFixed(1)} in, ${t.far.v.toFixed(1)} m/s out, ${t.far.wait} frames standing` : 'never');
  const track = name === 'speedway' ? 'speed' : 'rx';
  await p.waitForTimeout(200);
  await p.keyboard.press('h'); await p.waitForTimeout(2500);
  const h = await car();
  check(`${name}: H goes to its own start`, Math.hypot(h.x - E[0], h.z - E[1]) > 60 && Math.hypot(h.x - E[0], h.z - E[1]) < 180 && Math.abs(h.v) < 1, track);
}
if (doing('lap')) {
  const t = await through(0, 20);
  check('straight on stays on the circuit', !t.at);
}
// a timed lap: the gate is not there, and a car goes through its sides as if there were none
if (doing('lap')) {
  await home();
  const go = (a, v) => p.evaluate(({ a, v }) => { const c = __game.car; c.x = a.x; c.z = a.z; c.yaw = a.yaw; c.vx = v; c.gear = 3; }, { a, v });
  await go(at(P.length * 2 - 20, 0), 25);
  await p.keyboard.down('ArrowUp');
  const timed = await p.waitForFunction(() => __game.race().running, null, { timeout: 8000 }).then(() => true, () => false);
  await p.waitForTimeout(200);
  const gone = await p.evaluate(() => !__game.bikGate().shown);
  await go(at(2954, -5.5), 30);
  await p.waitForTimeout(1200);
  await p.keyboard.up('ArrowUp');
  const c = await car();
  check('on a timed lap and just after one it is not there', timed && gone && Math.hypot(c.x - s.x, c.z - s.z) < 90, `timed ${timed}, gone ${gone}, ${Math.round(Math.hypot(c.x - s.x, c.z - s.z))} m from the start`);
}
// through the portal on the right: from the start, steeply, along the road, slow and fast; it stands in the Old Town then, still
if (doing('city')) for (const [id, from, to, v] of [['w201', s, at(2960.3, 9.35), 6], ['w201', at(2943, 2), at(2960.3, 9.35), 30], ['w201', at(2951, 1), at(2960, 9.5), 7], ['w201', at(2948, 6), at(2961, 8.9), 15], ['bus', at(2942, 1), at(2960.3, 9.35), 6]]) {
  if (id !== (await car()).id) await p.evaluate((i) => __game.setCar(i), id);
  const t = await through(0, v, { x: from.x, z: from.z, yaw: Math.atan2(to.x - from.x, -(to.z - from.z)) });
  await p.waitForTimeout(1500);
  const c = await car();
  check(`${id} at ${Math.round(v * 3.6)} km/h: through to the Old Town, standing there`, !!t.at && Math.hypot(t.at.x - 472, t.at.z - 450) < 90 && Math.abs(c.v) < 3, `${JSON.stringify(t.at)}, ${c.v.toFixed(1)} m/s`);
}
check('no page errors', errs.size === 0, [...errs].slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
