// The SkyWheel's ride (src/world/hel/skywheel.js; Martin, 28 Dec 2026): up either ramp and onto the gondola, once round with nothing pressed, off at the street side, the
// brake holds it, a leap every way from every height, the walls round the deck, put elsewhere on the way, a bus too long for it, another player's car on it.
// The game's own physics in the page, the wheel's before / after round each step as main.js has them.
//   node --import ./tools/draw-nothing.mjs tools/hel/skywheel-test.mjs [port=5198] [touch] [only=ride|leaps]      (a minute each)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).split('=')[1], touch = process.argv.includes('touch');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 640, height: 360 } })).newPage();
p.on('pageerror', (e) => { console.log('PAGEERR', e.message); process.exitCode = 1; });
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=helsinki&here=800,10275.8,-1.571`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.skywheel?.()?.info().ready, null, { timeout: 240000 });
const out = await p.evaluate(async (only) => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const g = __game, car = g.car, w = g.world, S = g.skywheel(), dt = 1 / 60, X = 769.6, Z = 10275.8, WEST = -Math.PI / 2, EAST = Math.PI / 2, out = [];
  const check = (ok, what, detail = '') => out.push(`${ok ? 'ok  ' : 'FAIL'} ${what}${detail ? `: ${detail}` : ''}`);
  let peers = [];
  const place = () => ({ x: car.x, z: car.z });
  const step = (inp = {}) => { S.update(place()); const on = S.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); S.after(car); S.show(peers, car, dt, true); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6, st = () => S.info().st;
  const hold = (s, inp) => { for (let k = 0; k < s * 60; k++) step(inp); };
  const until = (f, s, inp) => { let k = 0; for (; k < s * 60 && !f(); k++) step(typeof inp === 'function' ? inp() : inp); return k / 60; };
  const slow = (v) => () => ({ up: kmh() < v ? 0.7 : 0, down: kmh() > v + 4 ? 0.5 : 0 });
  const put = (x, z, yaw, y) => { g.place({ x, z, yaw, y }); hold(0.1, {}); };
  const board = (side = 1, off = 0) => { put(X + side * 26, Z + off, side > 0 ? WEST : EAST); hold(4, { handbrake: 1 }); return until(() => st() !== 'idle', 9, slow(18)); };
  hold(1, {});

  const lands = [], v3 = { lerp() {} };
  if (only !== 'leaps') {
  // up either ramp, also off its middle, and once round with nothing pressed
  for (const [side, off] of [[1, 0], [-1, 0], [1, 1], [-1, -1]]) {
    const t = board(side, off);
    check(st() !== 'idle', `onto it from the ${side > 0 ? 'street' : 'quay'}${off ? ', a metre to the side' : ''}`, `${t.toFixed(1)} s, at ${(car.x - X).toFixed(1)}, ${(car.z - Z).toFixed(1)}, ${car.y.toFixed(2)}`);
    if (off || st() === 'idle') { put(X + 40, Z, EAST); continue; }
    let gap = 0, high = 0, lean = 0, dz = 0;
    const r = until(() => { const i = S.info(); if (i.st !== 'board') { gap = Math.max(gap, Math.abs(car.y - i.at[1])); dz = Math.max(dz, Math.abs(car.z - i.at[2])); } high = Math.max(high, car.y); lean = Math.max(lean, Math.abs(car.pitch || 0), Math.abs(car.roll || 0)); return i.st === 'idle'; }, 90, {});
    check(r > 30 && r < 62, 'once round with nothing pressed', `${r.toFixed(1)} s, up to ${high.toFixed(1)} m`);
    check(gap < 0.35 && dz < 0.01, 'it stands on the gondola all the way', `most ${gap.toFixed(2)} m off its floor, leans ${lean.toFixed(3)}`);
    check(Math.abs(Math.sin(car.yaw) - 1) < 0.01, 'turned to the street');
    hold(1, {}); check(st() === 'idle', 'not taken again by itself');
    const o = until(() => car.x > X + 19, 9, slow(15)); check(car.x > X + 18 && Math.abs(car.z - Z) < 3, 'driven off down the ramp', `${o.toFixed(1)} s, x ${(car.x - X).toFixed(1)}`);
  }
  // the brake holds it, let go it goes on
  board(); hold(12, {}); hold(3, { down: 1 }); { const y = car.y; hold(3, { down: 1 }); check(Math.abs(car.y - y) < 0.02 && car.y > 8, 'BRAKE holds it', `at ${y.toFixed(1)} m`); hold(4, {}); check(Math.abs(car.y - y) > 1, 'and it goes on'); }
  // gas held since the ramp is no leap; pressed anew it is
  put(X + 12, Z, WEST); hold(1, { handbrake: 1 }); until(() => st() !== 'idle', 6, { up: 0.5 }); hold(6, { up: 0.5 }); check(st() === 'ride', 'GAS held on from the ramp is no leap');
  // leaps: from many places, looking many ways
  }
  if (only !== 'ride') {
  for (const at of [1, 4, 10, 16, 21, 26, 32, 38, 41]) for (const look of [-1.57, 0, 1.57, 3.1]) {
    put(X + 60, Z, EAST); if (st() !== 'idle') { check(false, 'still on it after being put elsewhere'); }
    if (board() > 8.9) { check(false, `not taken before the leap at ${at} s`); continue; }
    until(() => st() === 'ride', 3, {});
    // (the view turned by the arrows, as main.js does it)
    S.view({ x: car.x, y: car.y, z: car.z }, v3, v3, 60, 0.02, 0, false, (k) => k);
    for (let k = 0; k < at * 60; k++) { step({}); const a = S.info().cam.a, d = Math.atan2(Math.sin(look - a), Math.cos(look - a)); S.view({ x: car.x, y: car.y, z: car.z }, v3, v3, 60, dt, Math.abs(d) > 0.03 ? Math.max(-1, Math.min(1, d * 3)) : 0, false, (q) => q); }
    const h = car.y; hold(0.3, { up: 1 });
    const y0 = car.yaw, up = car.airborne; let top = car.y;
    const t = until(() => { top = Math.max(top, car.y); return !car.airborne && car.airTime === 0; }, 8, {});
    hold(3, {});
    const d = Math.hypot(car.x - X, car.z - Z), gnd = w.groundAt(car.x, car.z, car.y);
    lands.push([at, look, h.toFixed(0), up, t.toFixed(1), d.toFixed(0), (car.y - gnd).toFixed(1), !!car.tipped]);
    if (!(d > 2) || !Number.isFinite(car.y) || st() !== 'idle') check(false, 'a leap', JSON.stringify(lands.at(-1)));
  }
  check(lands.length > 30, `${lands.length} leaps`, `the air up to ${Math.max(...lands.map((l) => +l[4]))} s, landed ${Math.min(...lands.map((l) => +l[5]))} to ${Math.max(...lands.map((l) => +l[5]))} m away`);
  }
  if (only !== 'leaps') {
  // too fast, over the deck and down the other side
  put(X + 45, Z, WEST); hold(4, { handbrake: 1 }); { const t = until(() => car.x < X - 20, 8, { up: 1 }); check(car.x < X - 18 || st() !== 'idle', 'run at flat out', `${t.toFixed(1)} s, x ${(car.x - X).toFixed(1)}, ${kmh().toFixed(0)} km/h, ${st()}`); }
  // put elsewhere on the way
  put(X + 60, Z, EAST); board(); hold(8, {}); g.place({ x: X + 60, z: Z, yaw: EAST }); hold(0.2, {}); check(st() === 'idle' && car.y < 6, 'put elsewhere on the way: let go');
  // the gondola comes down for a car that comes, and another player's car on it
  put(X + 200, Z, EAST); hold(20, {}); const off = Math.abs(S.info().th); put(X + 60, Z, WEST); const wait = until(() => S.info().home, 12, { handbrake: 1 }); check(wait < 8, 'the gondola comes down for a car that is near', `${wait.toFixed(1)} s from ${off.toFixed(2)} rad`);
  put(X + 200, Z, EAST); peers = [{ x: X, y: 24.3 - 2.61, z: Z + 17.9 }]; hold(4, {}); check(Math.abs(S.info().th - Math.PI / 2) < 0.05, "it goes with another player's ride", S.info().th.toFixed(2));
  board(); hold(2, {}); check(S.info().others === 1 && st() !== 'idle', 'and that one has a gondola of its own while we ride'); peers = [];
  // the deck's edges hold
  for (const [x, z, yaw, what] of [[772, 10280, Math.PI, 'south'], [772, 10271, 0, 'north']]) { put(X + 60, Z, EAST); hold(1, {}); put(x, z, yaw, 3.65); hold(0.5, {}); hold(2, { up: 1 }); check(Math.abs(car.z - Z) < 12 && car.y > 3.2, `the deck's ${what} edge holds`, `z ${(car.z - Z).toFixed(1)}, y ${car.y.toFixed(2)}`); }
  }
  return { out, lands };
}, arg('only', ''));
for (const l of out.out) console.log(l);
if (process.argv.includes('leaps')) for (const l of out.lands) console.log(l.join('  '));
if (out.out.some((l) => l.startsWith('FAIL'))) process.exitCode = 1;
await b.close();
