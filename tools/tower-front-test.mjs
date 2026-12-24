// The TV tower's front (src/world/tln/teletornfront.js, Martin 30 Nov 2026): the gateway's walk drives up to the
// podium's balcony, the glass wall lets a hard hit into the hall (since 1 Dec), the glazed west side stops a car, the lawn roof
// can be driven up from the east, and nothing of it is built or drawn from the Pirita lap or while hotlapping.
//   node tools/tower-front-test.mjs [--old]        (vite dev server on :5173)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
// (--old: the tower and its garden as they were before Blender's, ?blender=0; PORT another server's)
const OLD = process.argv.includes('--old') ? '&blender=0' : '';
await p.goto(`http://127.0.0.1:${process.env.PORT || 5173}/?drive&nointro&tln=1&city=tallinn&q=low${OLD}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
// first on the lap's nearest point to the tower: nothing of the front is built or drawn there
await p.evaluate(async () => { await __game.world.loadAround(1274, -472, 400); __game.place({ x: 1274, z: -472, yaw: 0 }); });
await p.waitForTimeout(8000);
const lap = await p.evaluate(() => __game.teletorn().info());
await p.evaluate(async () => { await __game.world.loadAround(2290, -1000, 400); __game.place({ x: 2281, z: -1062, yaw: Math.PI }); });
await p.waitForFunction(() => __game.teletorn()?.info().front && __game.teletorn().info().top, null, { timeout: 300000 });
await p.waitForTimeout(1500);
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const g = __game, car = g.car, w = g.world, dt = 1 / 60, out = [];
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp) => stepCar(car, inp, w, dt);
  const hold = (n, inp) => { for (let k = 0; k < n; k++) step(inp); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6;
  const cruise = (v) => ({ up: kmh() < v ? 1 : 0 });
  // 1: up the walk from past the kiosk at 40 km/h, aimed at the doors, until it stops at the podium
  g.place({ x: 2286.6, z: -1045, yaw: Math.PI - 0.036 }); hold(30, {});
  let top = -Infinity, zMax = -Infinity;
  for (let k = 0; k < 60 * 14; k++) { step(cruise(40)); top = Math.max(top, car.y); zMax = Math.max(zMax, car.z); }
  check(top > 28.3 && top < 29.6, 'up the walk to the balcony\'s height', `highest ${top.toFixed(2)} m (walk's top 28.9)`);
  check(zMax < -958 && zMax > -975, 'held at the podium', `furthest z ${zMax.toFixed(1)}`);
  // 2: into the glass wall from the walk, hard
  g.place({ x: 2284, z: -1000, y: 27.1, yaw: Math.PI / 2 + 0.2 }); hold(30, {});
  let xMax = -Infinity, y0 = car.y;
  for (let k = 0; k < 60 * 4; k++) { step({ up: 1 }); xMax = Math.max(xMax, car.x); }
  // (since 1 Dec 2026 a hard hit breaks the glass, tools/tower-glass-test.mjs: the car ends up in the hall, held by its back wall)
  check(y0 > 26.5 && xMax > 2293 && xMax < 2299 && car.y < y0 - 0.3, 'through the glass wall into the hall, held there', `furthest x ${xMax.toFixed(2)}, in the hall ${car.y.toFixed(2)}`);
  // 3: into the glazed west side from the lawn
  g.place({ x: 2266, z: -985, yaw: Math.PI / 2 }); hold(30, {});
  xMax = -Infinity;
  for (let k = 0; k < 60 * 4; k++) { step({ up: 1 }); xMax = Math.max(xMax, car.x); }
  check(xMax < 2282.5 && car.y < 26, 'the glazed west side stops a car on the lawn', `furthest x ${xMax.toFixed(2)}, y ${car.y.toFixed(2)}`);
  // 4: off the walk's west edge a car drops to the lawn
  g.place({ x: 2286, z: -990, y: 27.6, yaw: -Math.PI / 2 }); hold(30, {});
  const yWalk = car.y;
  for (let k = 0; k < 60 * 3; k++) step(cruise(25));
  check(yWalk > 27 && car.y < 25.5 && car.x < 2280, 'off the walk\'s west edge onto the lawn', `from ${yWalk.toFixed(2)} to ${car.y.toFixed(2)} at x ${car.x.toFixed(1)}`);
  // 5: up the lawn roof from the east
  g.place({ x: 2318, z: -1040, yaw: -Math.PI / 2 }); hold(30, {});
  top = -Infinity;
  for (let k = 0; k < 60 * 4; k++) { step(cruise(30)); top = Math.max(top, car.y); }
  check(top > 26.5, 'up the lawn roof from the east', `highest ${top.toFixed(2)}`);
  // 6: the hall's north wall stops a car on the plaza
  g.place({ x: 2300, z: -1064, yaw: Math.PI }); hold(30, {});
  zMax = -Infinity;
  for (let k = 0; k < 60 * 4; k++) { step({ up: 1 }); zMax = Math.max(zMax, car.z); }
  check(zMax < -1050.2, 'the hall\'s north wall (and the exhibits) stop a car on the plaza', `furthest z ${zMax.toFixed(2)}`);
  // 7: from the lawn roof west over the glass roof's top, down onto the walk
  g.place({ x: 2300.5, z: -1030, y: 29.9, yaw: -Math.PI / 2 }); hold(30, {});
  const yRoof = car.y;
  for (let k = 0; k < 60 * 5; k++) step(cruise(20));
  check(yRoof > 28.5 && car.x < 2291.5 && car.y < 26.5, 'off the glass roof\'s edge down onto the walk', `from ${yRoof.toFixed(2)} to ${car.y.toFixed(2)} at x ${car.x.toFixed(1)}`);
  return out;
});
const all = [[!lap.front && !lap.near && !lap.top && !lap.topShown, 'nothing of it built or drawn from the Pirita lap\'s nearest point', JSON.stringify(lap)], ...res];
let bad = 0;
for (const [ok, what, detail] of all) { console.log(`${ok ? 'PASS' : 'FAIL'}  ${what}  ${detail}`); if (!ok) bad++; }
console.log(bad ? `${bad} FAILED` : 'ALL PASS');
await b.close();
process.exit(bad ? 1 : 0);
