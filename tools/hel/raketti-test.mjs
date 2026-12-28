// Raketti, Linnanmäki's tower that shoots a car up (src/world/hel/raketti.js; Martin, 28 Dec 2026): up its two ramps, the count, steering the disc, brake to get off, the
// shot, clear of the mast, its head and the rides whichever way the car points, the landing, and put elsewhere on the way. With the game's own physics in the page.
//   node --import ./tools/draw-nothing.mjs tools/hel/raketti-test.mjs [touch] [only=ramps,ride,round,cars] [part=0 parts=2] [--verbose]       (dev server, PORT 5198; about a minute)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const verbose = process.argv.includes('--verbose'), touch = process.argv.includes('touch');
const only = (process.argv.find((a) => a.startsWith('only=')) || 'only=ramps,ride,round,cars').slice(5).split(',');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 480, height: 270 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&city=helsinki&here=-211,7800,0`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => __game.world.loadAround(-211, 7774, 520));
await p.waitForFunction(() => __game.raketti()?.info().ready && __game.jobs.pending < 1, null, { timeout: 240000, polling: 300 });
const res = await p.evaluate(async ([only, part, parts]) => {
  const { stepCar } = await import('/src/cars/physics.js');
  const { carry } = await import('/src/cars/tops.js');
  const g = __game, w = g.world, R = g.raketti(), I = R.info(), [X, Z] = I.at, dt = 1 / 60, out = [];
  let car = g.car;
  const check = (ok, what, detail = '') => out.push([!!ok, what, detail]);
  const step = (inp = {}) => { const on = R.before(car, inp, dt, false); stepCar(car, on ? {} : inp, w, dt); carry(car); R.after(car, dt); };
  const kmh = () => Math.hypot(car.vx, car.vy) * 3.6, st = () => R.info().st;
  const till = (f, inp, n) => { let k = 0; for (; k < n && !f(); k++) step(typeof inp === 'function' ? inp() : inp); return k * dt; };
  const fresh = (dx, dz, yaw) => { g.place({ x: X + dx, z: Z + dz, yaw }); for (let k = 0; k < 12; k++) step(); till(() => R.info().h === 0 && st() === 'idle', {}, 1500); g.place({ x: X + dx, z: Z + dz, yaw }); for (let k = 0; k < 12; k++) step(); };
  // (it keeps to the ramp's middle, as a driver does: the park's ground falls to the side)
  const go = (v) => () => {
    const f = Math.sin(car.yaw), c = -Math.cos(car.yaw), ns = Math.abs(c) > 0.5;
    const tx = ns ? X - car.x : 6 * Math.sign(f), tz = ns ? 6 * Math.sign(c) : Z - car.z, r = tz * f - tx * c;
    return { up: kmh() < v ? 1 : 0, right: r > 0.15 ? 1 : 0, left: r < -0.15 ? 1 : 0 };
  };
  const FROM = [[0, 13, 0, 'south'], [0, -13, Math.PI, 'north']];
  if (only.includes('ramps')) for (const [dx, dz, yaw, name] of FROM) for (const v of [12, 30]) {
    fresh(dx, dz, yaw);
    let jolt = 0, y0 = car.y;
    const t = till(() => st() !== 'idle', () => { jolt = Math.max(jolt, Math.abs(car.y - y0)); y0 = car.y; return go(v)(); }, 600);
    check(st() !== 'idle', `up the ${name} ramp at ${v} km/h it takes the car`, `${t.toFixed(1)} s, at ${(car.x - X).toFixed(1)} ${(car.z - Z).toFixed(1)}, largest step ${jolt.toFixed(2)}`);
  }
  // one whole ride: aimed to `aim`, `gas` in the air
  const ride = (aim, gas) => {
    fresh(0, 13, 0); till(() => st() !== 'idle', go(15), 600);
    const d = () => Math.atan2(Math.sin(aim - car.yaw), Math.cos(aim - car.yaw));
    const o = { count: 0, gap: 0, near: 99, peak: 0, crash: false };
    o.count = till(() => st() === 'shoot' || st() === 'idle', () => ({ left: d() < -0.04 ? 1 : 0, right: d() > 0.04 ? 1 : 0 }), 600);
    till(() => st() !== 'shoot', () => { o.gap = Math.max(o.gap, Math.abs(car.y - I.rest - R.info().h)); return {}; }, 300);
    o.yaw = car.yaw; o.let = car.y - I.rest;
    let air = 0, vy = 0;
    for (; air < 20 && (car.airborne || air < 0.2); air += dt) {
      vy = car.vyUp; step(gas ? { up: 1 } : {});
      const m = Math.hypot(car.x - (X + 4.85), car.z - Z);
      if (car.y < I.rest + 63) o.near = Math.min(o.near, m);
      o.peak = Math.max(o.peak, car.y - I.rest);
    }
    o.air = air; o.vy = vy; o.far = Math.hypot(car.x - X, car.z - Z); o.at = [car.x, car.z];
    const v1 = kmh(); let tip = false;
    for (let k = 0; k < 240; k++) { step(); tip ||= !!car.tipped; if (car.crash) o.crash = true; }
    o.v1 = v1; o.tip = tip; o.under = car.y - w.heightAt(car.x, car.z); o.surf = w.surfaceAt?.(car.x, car.z); o.rest = [car.x, car.z];
    return o;
  };
  const say = (o) => `released ${o.let.toFixed(0)} m, peak ${o.peak.toFixed(0)} m, ${o.air.toFixed(1)} s in the air, ${o.far.toFixed(0)} m off, landed ${o.v1.toFixed(0)} km/h, mast ${o.near.toFixed(1)}, crash ${o.crash} tip ${o.tip}, over ground ${o.under.toFixed(1)}`;
  const good = (o) => o.near > 4 && o.peak > 100 && o.air > 6 && o.far > 60 && !o.crash;
  if (only.includes('ride')) {
    const o = ride(0, false);
    check(good(o), 'straight up and off to the north', say(o));
    check(o.count > 3 && o.count < 4.2 && o.gap < 0.3, 'three counted, the car on the deck all the way', `${o.count.toFixed(1)} s, most ${o.gap.toFixed(2)} m off it`);
    const t = till(() => R.info().h === 0, {}, 1500);
    check(R.info().h === 0, 'the carriage is back down', `${t.toFixed(1)} s after the landing`);
    // brake gets off, and it does not take the car again until it has left
    fresh(0, 13, 0); till(() => st() === 'count', go(15), 600); till(() => false, {}, 30);
    till(() => st() === 'idle', { down: 1 }, 30);
    check(st() === 'idle' && R.info().h === 0, 'brake in the count lets the car off');
    till(() => false, {}, 60); check(st() === 'idle', 'and it stays off');
    till(() => car.z < Z - 9, go(20), 600);
    check(car.z < Z - 9 && Math.abs(car.x - X) < 2, 'driven off by the north ramp', `${(car.x - X).toFixed(1)} ${(car.z - Z).toFixed(1)}`);
    till(() => st() !== 'idle', () => ({ down: 1 }), 900); check(st() !== 'idle', 'backed on again it takes it');
    // put elsewhere in the count, on the way up, in the air
    for (const [name, f] of [['in the count', () => st() === 'count'], ['on the way up', () => R.info().h > 20], ['in the air', () => st() === 'fly' && car.y > I.rest + 80]]) {
      fresh(0, 13, 0); till(() => st() !== 'idle', go(15), 600); till(f, {}, 900); const was = st();
      g.place({ x: X + 6, z: Z + 40, yaw: 1 }); let m = 0; for (let k = 0; k < 200; k++) { step(); m = Math.max(m, kmh()); }
      check(was !== 'idle' && st() === 'idle' && m < 12 && Math.hypot(car.x - X - 6, car.z - Z - 40) < 10, `put elsewhere ${name} it is let go`, `was ${was}, now ${st()}, ${(car.x - X).toFixed(1)} ${(car.z - Z).toFixed(1)}, ${m.toFixed(0)} km/h, ${(car.y - w.heightAt(car.x, car.z)).toFixed(1)} m up`);
    }
    // the pit under it, with the carriage away: driven through, and it waits over a car that stands there
    fresh(0, 13, 0); till(() => st() !== 'idle', go(15), 600); till(() => st() === 'fly', {}, 900); till(() => car.y > I.rest + 70, {}, 300);
    g.place({ x: X, z: Z, yaw: 0 }); let low = 99;
    for (let k = 0; k < 900; k++) { step(); low = Math.min(low, R.info().h); }
    check(low > 1.6 && Math.abs(car.y - I.rest) < 0.5, 'a car standing in the pit is not sat upon', `carriage ${low.toFixed(1)} m over it at the lowest`);
    till(() => car.z < Z - 12, go(20), 600); check(car.z < Z - 12, 'and drives out');
    // others' cars
    const o2 = { x: X, z: Z, y: I.rest + 30, yaw: 1 };
    g.place({ x: X + 6, z: Z + 30, yaw: 0 }); till(() => R.info().h === 0, {}, 1500);
    R.show([o2], car); check(R.info().h === 0, 'a car that flies past far up leaves the carriage at rest');
    let off = 0; for (let y = 2; y < 45; y += 4) { o2.y = I.rest + y; R.show([o2], car); off = Math.max(off, Math.abs(R.info().h - y)); step(); }
    check(off < 0.01 && R.info().guest, "another's car on its way up has it under its wheels");
    o2.y = I.rest + 70; R.show([o2], car); till(() => R.info().h === 0, {}, 1500); check(R.info().h === 0, 'and it comes down once that car is off');
  }
  // the low wall on the west side holds a car, and nothing stops one that drives past it
  if (only.includes('ramps')) {
    fresh(0, 13, 0); g.place({ x: X, z: Z + 4.5, yaw: -0.9 }); let west = 9; for (let k = 0; k < 200; k++) { step({ up: 1 }); if (st() !== 'idle') break; west = Math.min(west, car.x - X); }
    check(west > -3.2, 'the low wall holds on the west side', `furthest ${west.toFixed(2)}`);
    fresh(-6, 20, 0); const t = till(() => car.z < Z - 12, () => ({ up: kmh() < 25 ? 1 : 0, left: car.x > X - 5.6 ? 1 : 0, right: car.x < X - 6.4 ? 1 : 0 }), 900);
    check(car.z < Z - 12, 'past it on the west side', `${t.toFixed(1)} s, ${(car.x - X).toFixed(1)} ${(car.z - Z).toFixed(1)}`);
  }
  // (what is drawn stands where the car does)
  if (only.includes('ride')) {
    fresh(0, 13, 0); till(() => st() !== 'idle', go(15), 600); till(() => R.info().h > 20, {}, 900);
    const box = [Infinity, -Infinity]; let n = 0; g.scene.updateMatrixWorld(true);
    g.scene.traverse((m) => { if (m.isMesh && /^raketti deck/.test(m.name)) { const s = m.geometry.boundingSphere, y = m.matrixWorld.elements[13] + s.center.y; n++; box[0] = Math.min(box[0], y); box[1] = Math.max(box[1], y); } });
    check(n > 0 && box[0] > car.y - 6 && box[1] < car.y + 6, 'the deck is drawn under the car on the way up', `${n} pieces, ${(box[0] - car.y).toFixed(1)} to ${(box[1] - car.y).toFixed(1)} m from it`);
  }
  if (only.includes('round')) {
    for (let k = part; k < 16; k += parts) { const a = k / 16 * Math.PI * 2 - Math.PI; for (const gas of [false, true]) { const o = ride(a, gas); check(good(o), `aimed ${Math.round(a * 57.3)}${gas ? ' with gas' : ''}`, say(o) + ` rest ${o.rest.map(Math.round)}`); } }
  }
  if (only.includes('cars')) {
    for (const kind of ['focus', 'enyaq', 'rocket', 'lfa']) { try { g.setCar(kind, true); car = g.car; if (car.spec.id !== kind) throw new Error(car.spec.id); for (const gas of [false, true]) { const o = ride(0.6, gas); check(good(o), `${kind}${gas ? ' with gas' : ''}`, say(o)); } } catch (e) { check(false, kind, String(e).slice(0, 200)); } }
  }
  return out;
}, [only, +(process.argv.find((a) => a.startsWith('part=')) || 'part=0').slice(5), +(process.argv.find((a) => a.startsWith('parts=')) || 'parts=1').slice(6)]);
let bad = 0;
for (const [ok, what, d] of res) { if (!ok) bad++; if (!ok || verbose) console.log(ok ? 'ok  ' : 'FAIL', what, d); }
console.log(`${res.length - bad} of ${res.length} right`);
await b.close();
process.exit(bad ? 1 : 0);
