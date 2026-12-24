// The TV tower's glass that breaks (src/world/tln/teletornfront.js, Martin 1 Dec 2026): the gateway's glass wall holds a
// car that leans on it and breaks under one that hits it, which then drops into the hall under the glass roof; the hall
// holds it on every side and lets it out again through the glass where the walk is low; the hall's glass under the
// walk's west edge breaks and still holds the car; the storey's glass up on the terrace breaks against its wall; all of
// it is whole again once the car has gone away.
//   node tools/tower-glass-test.mjs [--verbose] [--old]        (vite dev server on :5173)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
// (--old: the tower and its garden as they were before Blender's, ?blender=0; PORT another server's)
const OLD = process.argv.includes('--old') ? '&blender=0' : '';
await p.goto(`http://127.0.0.1:${process.env.PORT || 5173}/?drive&nointro&tln=1&city=tallinn&q=low${OLD}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(2295, -990, 300); __game.place({ x: 2310, z: -1070, yaw: 0 }); });
await p.waitForFunction(() => { const i = __game.teletorn()?.info(); return i?.front && i?.top && __game.teletorn().lift.info().ready; }, null, { timeout: 300000 });
const res = await p.evaluate(async () => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const g = __game, car = g.car, w = g.world, TT = g.teletorn(), L = TT.lift, dt = 1 / 60;
  const T = [2307.2, -940.2], XE = 2292.4, XR = 2299, ZN = -1050;
  const deck = (z) => 24.72 + (28.9 - 24.72) * Math.min(1, Math.max(0, (z - ZN) / 92));
  const xw = (z) => 2270.5 + ((z - ZN) * 17) / 92;
  const out = [];
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp) => { const on = L.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); L.after(car, dt); TT.update(car); TT.tick(car, dt, null); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6;
  const run = (n, v, extra = {}) => { for (let k = 0; k < n; k++) step({ up: kmh() < v ? 1 : 0, ...extra }); };
  const E = Math.PI / 2, W = -Math.PI / 2, N = 0, S = Math.PI;
  const fresh = () => { g.place({ x: 2310, z: -2100, yaw: 0 }); TT.update(car); };   // (away, past 1050 m: the glass whole again)

  // 1: leaning on the glass wall from the walk: it holds
  fresh();
  g.place({ x: XE - 4, z: -1000, y: deck(-1000), yaw: E });
  run(240, 6);
  let x0 = car.x;
  check(car.x < XE && TT.front.glass().rows === 0, 'the glass wall holds a car that drives into it slowly', `x ${(car.x - XE).toFixed(2)} m from the glass, ${TT.front.glass().rows} rows out`);
  // 2: hit at a run where the walk is high: the row breaks, the car drops into the hall
  g.place({ x: xw(-976) + 1.5, z: -976, y: deck(-976), yaw: E });
  for (let k = 0; k < 20; k++) step({});
  let vHit = 0;
  for (let k = 0; k < 240 && car.x < XE + 2; k++) { step({ up: 1 }); if (car.x < XE - 1.5) vHit = kmh(); }
  for (let k = 0; k < 120; k++) step({});
  const gl = TT.front.glass(), floor = w.heightAt(car.x, car.z);
  check(gl.rows > 0 && gl.front > 0 && car.x > XE + 0.5 && car.x < XR && Math.abs(car.y - floor) < 0.5 && deck(car.z) - car.y > 1.5,
    'hit at a run, the glass wall breaks and the car drops into the hall', `${vHit.toFixed(0)} km/h, ${gl.rows} rows out, at x ${(car.x - XE).toFixed(1)} past the glass, ${(deck(car.z) - car.y).toFixed(1)} m under the walk`);
  // 3: the hall holds it: its back wall, its end at the podium, its end at the plaza, the walk's side
  const inHall = () => car.x > XE && car.x < XR + 0.1;
  car.yaw = E; car.vx = car.vy = 0;
  run(150, 30);
  check(inHall() && car.x < XR - 0.3, 'its back wall under the lawn roof holds', `x ${(car.x - XR).toFixed(2)} from the back wall`);
  g.place({ x: (XE + XR) / 2 + 0.3, z: -990, yaw: S });
  run(300, 35);
  const zEnd = -940.2 - Math.sqrt(26.6 ** 2 - ((XE + XR) / 2 - 2307.2) ** 2);
  check(inHall() && car.z < zEnd - 0.5, 'its end at the podium holds', `${(zEnd - car.z).toFixed(2)} m short of it`);
  g.place({ x: (XE + XR) / 2 + 0.3, z: -1035, yaw: N });
  run(300, 35);
  check(inHall() && car.z > ZN, 'its end at the plaza holds', `${(car.z - ZN).toFixed(2)} m inside it`);
  g.place({ x: XE + 3.5, z: -975, yaw: W });
  run(150, 25);
  check(inHall() && car.y < deck(car.z) - 1, 'the walk\'s side holds it where the walk stands high', `x ${(car.x - XE).toFixed(2)}, ${(deck(car.z) - car.y).toFixed(1)} m under the walk`);
  // 4: out again through the glass where the walk is low
  const rows0 = TT.front.glass().rows;
  g.place({ x: XE + 5.2, z: -1043, yaw: W });
  for (let k = 0; k < 20; k++) step({});
  const dbg4 = []; for (let k = 0; k < 200; k++) { step({ up: kmh() < 30 ? 1 : 0 }); if (k % 10 === 0) dbg4.push([+(car.x - XE).toFixed(2), +kmh().toFixed(1), +car.y.toFixed(2)]); }
  out.push([true, 'dbg4', JSON.stringify(dbg4) + ' hl ' + car.halfLen + ' hw ' + car.halfWid + ' floor ' + w.heightAt(XE + 1, -1043)]);
  check(car.x < XE - 1 && TT.front.glass().rows > rows0 && Math.abs(car.y - deck(car.z)) < 0.5, 'out through the glass onto the walk where it is low', `x ${(car.x - XE).toFixed(1)}, ${TT.front.glass().rows - rows0} more rows out`);
  // 5: the hall's glass under the walk's west edge: breaks, holds
  fresh();
  const zw = -982;
  g.place({ x: xw(zw) - 9, z: zw, yaw: E });
  for (let k = 0; k < 20; k++) step({});
  let maxX = -1e9;
  for (let k = 0; k < 300; k++) { step({ up: kmh() < 35 ? 1 : 0 }); maxX = Math.max(maxX, car.x - xw(car.z)); }
  check(TT.front.glass().front > 0 && maxX < -0.5, 'the hall\'s glass under the walk\'s west edge breaks and holds the car', `${TT.front.glass().front} panes out, nearest ${(-maxX).toFixed(2)} m from the edge`);
  // 6: the storey's glass up on the terrace
  const top = L.info().top;
  g.place({ x: T[0] + 19.5, z: T[1], y: top, yaw: W });   // (east of the middle, heading for it)
  for (let k = 0; k < 20; k++) step({});
  let rMin = 99;
  const dbg6 = []; for (let k = 0; k < 200; k++) { step({ up: kmh() < 30 ? 1 : 0 }); if (k % 10 === 0) dbg6.push([+Math.hypot(car.x - T[0], car.z - T[1]).toFixed(2), +kmh().toFixed(1), +(car.y - top).toFixed(2)]); rMin = Math.min(rMin, Math.hypot(car.x - T[0], car.z - T[1])); }
  out.push([true, 'dbg6', JSON.stringify(dbg6)]);
  check(TT.front.glass().top > 0 && rMin > 13.05, 'the storey\'s glass breaks against its wall', `${TT.front.glass().top} panes out, the car's middle down to r ${rMin.toFixed(2)}`);
  // and slowly: it holds whole
  const top0 = TT.front.glass().top;
  g.place({ x: T[0], z: T[1] - 19.5, y: top, yaw: S });
  run(400, 6);
  check(TT.front.glass().top === top0, 'a slow nudge leaves it whole', `${TT.front.glass().top - top0} more out`);
  // 7: away and back: whole again
  fresh();
  const gz = TT.front.glass();
  check(gz.front === 0 && gz.top === 0 && gz.rows === 0, 'whole again once the car is away', JSON.stringify(gz));
  g.place({ x: XE - 4, z: -1000, y: deck(-1000), yaw: E }); TT.update(car);
  run(240, 6);
  check(car.x < XE, 'and the glass wall holds again', `x ${(car.x - XE).toFixed(2)}`);
  void x0;
  return out;
});
let pass = 0;
for (const [ok, what, detail] of res) { if (ok) pass++; if (verbose || !ok) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}  (${detail})`); }
console.log(`${pass}/${res.length} checks passed`);
await b.close();
process.exit(pass === res.length ? 0 : 1);
