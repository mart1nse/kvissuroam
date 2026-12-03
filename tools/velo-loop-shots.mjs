// Pictures of the velodrome race's penalty loop (src/race/penaltyloop.js, Martin 3 Dec 2026): a car on the home straight
// taken round the see-through loop, at a quarter, half and three quarters of the way, from the chase camera.
//   node tools/velo-loop-shots.mjs [outdir]      (vite dev server on :5173, Playwright; about 3 minutes)
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/velo-loop';
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 844, height: 390 }, deviceScaleFactor: 2 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&city=tallinn&off=100', { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.mode === 'drive', null, { timeout: 240000 });
// onto the home straight, short of the line, facing the way round
await p.evaluate(async () => {
  const g = __game, L = await import('/src/race/veloline.js');
  await g.world.loadAround(-849, -10, 300);
  const q = L.at(L.LEN - 40, 0);
  g.place({ x: q.x, z: q.z, yaw: q.yaw });
});
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 180000 }).catch(() => console.log('velodrome not built'));
await p.waitForTimeout(6000);
await p.evaluate(async () => {
  const g = __game, car = g.car, L = await import('/src/race/veloline.js'), PL = await import('/src/race/penaltyloop.js');
  const q = L.at(L.LEN - 40, 0);
  g.place({ x: q.x, z: q.z, yaw: q.yaw });
  car.vx = 20;
  const loop = PL.createPenaltyLoop({ scene: g.scene });
  loop.owe(2);
  const l = loop.start(car);
  window.__shot = { loop, l, e: 0, pose: {} };
  // (after each of the game's frames: the car where the loop has it, at the share e of the way round)
  const hold = () => { const s = window.__shot; PL.loopPose(s.l, s.e, s.pose); car.x = s.pose.x; car.z = s.pose.z; car.y = car.hy = s.pose.y; car.pitch = s.pose.pitch; car.roll = 0; car.yaw = s.l.yaw; car.vx = s.pose.fwd; car.vy = car.yawRate = car.vyUp = 0; car.airborne = true; requestAnimationFrame(hold); };
  hold();
});
for (const e of [0.18, 0.38, 0.5, 0.7]) {
  await p.evaluate((e) => { window.__shot.e = e; }, e);
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/loop-${Math.round(e * 100)}.png` });
  console.log(`${out}/loop-${Math.round(e * 100)}.png`);
}
await b.close();
