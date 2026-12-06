// Is a record's drive this car's drive? (src/race/plausible.js, 26 Nov 2026: two Audi 200 records driven with the
// car's figures changed in the browser.) The check must never refuse an honest drive, and must refuse a car made
// much stronger.
//   node tools/plausible-test.mjs
// 1) The records of 26 Nov as they came from players' browsers (tools/fixtures/replays, one a car): none over a
//    limit for more than a second, and the tuned Audi 200 record refused.
// 2) Every car driven hard by the game's own physics on a flat road, on road and on gravel tyres: flat out from a
//    standstill, full stops, held full lock at speed, a slalom, into a wall, and over steep hills with crests
//    it leaves the ground on: nothing over.
// 3) The same drive with twice the grip, with twice the engine on top of it, and under another, slower car's
//    name: refused each time.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar, FAN_LOOSE } from '../src/cars/physics.js';
import { carLimits, carLimitsSteps, judgeDrive, STEP, OVER_MAX } from '../src/race/plausible.js';

const show = (j) => `pull ${j.pull} grip ${j.grip} stop ${j.stop} top ${j.top}${j.spent || j.gas ? ` gas ${j.gas}` : ''}`;

// ---- 1) real drives
const dir = new URL('./fixtures/replays/', import.meta.url);
for (const file of readdirSync(dir).sort()) {
  const car = file.replace(/(-tuned)?\.gz$/, ''), tuned = file.includes('-tuned');
  const a = gunzipSync(readFileSync(new URL(file, dir))).toString().split(',').map(Number);
  const [, f, , n] = a;
  const xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n);
  let x = 0, z = 0, y = 0;
  for (let i = 0; i < n; i++) { x += a[4 + i * f]; z += a[5 + i * f]; y += a[6 + i * f]; xs[i] = x / 100; zs[i] = z / 100; ys[i] = y / 100; }
  const j = judgeDrive(xs, zs, ys, carLimits(CARS[car]));
  console.log(`${file.padEnd(18)} ${show(j)}${j.why ? `  REFUSED (${j.why})` : ''}`);
  if (tuned) assert.equal(j.why, 'pull', `${file}: the tuned record must be refused`);
  else assert.ok(Math.max(j.pull, j.grip, j.stop, j.top) <= 1, `${file}: an honest record reads ${show(j)}`);
}

// ---- 1b) Majoraadi runs, their gravel judged against gravel's grip (27 Nov 2026: Savage's Impreza record, 1:35.15,
// 12 s ahead of anyone in any car, about 1.6 times the car's grip on gravel; it stood against 1.35 times that grip)
{
  const { register } = await import('node:module');
  register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
    if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
    return n(u, c);
  }`));
  const { stageCheck } = await import('../worker/stagecheck.js');
  for (const [folder, tuned] of [['replays-raadi', false], ['replays-raadi-tuned', true]]) {
    const d = new URL(`./fixtures/${folder}/`, import.meta.url);
    for (const file of readdirSync(d).sort()) {
      const car = file.replace('.gz', ''), a = gunzipSync(readFileSync(new URL(file, d))).toString().split(',').map(Number);
      const [, f, , n] = a;
      const xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n), roll = new Float64Array(n);
      let x = 0, z = 0, y = 0, ro = 0;
      for (let i = 0; i < n; i++) { x += a[4 + i * f]; z += a[5 + i * f]; y += a[6 + i * f]; ro += a[9 + i * f]; xs[i] = x / 100; zs[i] = z / 100; ys[i] = y / 100; roll[i] = ro / 1000; }
      const where = {};
      stageCheck(xs, zs, 0, undefined, where);
      const j = judgeDrive(xs, zs, ys, carLimits(CARS[car]), { roll, loose: where.loose });
      console.log(`raadi ${car.padEnd(8)}${tuned ? ' tuned' : '      '} ${show(j)}${j.why ? `  REFUSED (${j.why})` : ''}`);
      if (tuned) assert.equal(j.why, 'grip', `${folder}/${file}: the tuned stage record must be refused for its grip`);
      else assert.ok(Math.max(j.pull, j.grip, j.stop, j.top) <= 1, `${folder}/${file}: an honest stage record reads ${show(j)}`);
      // The Focus WRC holds a tenth more on gravel (spec.looseGrip, 27 Nov 2026): the 22B's honest record driven 5 %
      // quicker all the way (a tenth more in its bends, the gap tools/car-pace.mjs gives the two cars and a little
      // over) must stand as a Focus record.
      if (!tuned && car === 'impreza') {
        const quick = (k) => {
          const m = Math.floor((n - 1) / k), o = [xs, zs, ys, roll].map(() => new Float64Array(m));
          for (let i = 0; i < m; i++) { const t = i * k, a = Math.floor(t), f = t - a; [xs, zs, ys, roll].forEach((s, q) => { o[q][i] = s[a] + (s[Math.min(n - 1, a + 1)] - s[a]) * f; }); }
          return o;
        };
        const [qx, qz, qy, qr] = quick(1.05), w5 = {};
        stageCheck(qx, qz, 0, undefined, w5);
        const asFocus = judgeDrive(qx, qz, qy, carLimits(CARS.focus), { roll: qr, loose: w5.loose });
        console.log(`raadi impreza 5 % quicker, as the Focus: ${show(asFocus)}`);
        assert.equal(asFocus.why, '', `the 22B's record 5 % quicker must stand as a Focus record (${show(asFocus)})`);
      }
    }
  }
}

// ---- 2) and 3) drives on the physics
// a flat dry road with a wall across it at z = -WALL (the car starts at 0 heading for it, yaw 0 looks down -z)
const WALL = 2600;
const road = { meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: (x, z) => z + WALL, sdfGrad: (x, z, o) => { o.x = 0; o.z = 1; return o; }, gravelAt: () => 0 };
// the same road over hills: 12 m up and down every 250 m, as steep as 15 in 100, with crests a fast car leaves the ground on
const hills = { ...road, heightAt: (x, z) => 6 * Math.sin(z / 40) + 1.5 * Math.sin(z / 9) };
function drive(spec, tyres, plan, world = road) {
  const road = world;
  const car = createCar(spec, { x: 0, z: 0, yaw: 0, y: world.heightAt(0, 0) });
  car.tyres = tyres;
  const xs = [], zs = [], ys = [], dt = 1 / 60;
  let t = 0, next = 0;
  for (const [secs, inp] of plan) {
    for (const end = t + secs; t < end; t += dt) {
      stepCar(car, typeof inp === 'function' ? inp(t, car) : inp, road, dt);
      if (t >= next) { xs.push(car.x); zs.push(car.z); ys.push(car.y); next += STEP; }
    }
  }
  return [Float64Array.from(xs), Float64Array.from(zs), Float64Array.from(ys)];
}
const PLAN = [
  [14, { up: 1 }], [4, { down: 1 }],                              // flat out from a standstill, a full stop
  [9, { up: 1 }], [9, { up: 1, right: 1 }], [9, { up: 1, left: 1 }],   // up to speed, full lock held each way
  [8, (t) => ({ up: 1, steer: Math.sin(t * 2.2) })],              // a slalom
  [3, { down: 1, left: 1 }],                                      // braking into a bend
  [10, (t, car) => ({ up: 1, steer: Math.max(-1, Math.min(1, -car.yaw * 2)) })],   // straighten up, flat out
  [3, { down: 1 }], [12, (t, car) => ({ up: 1, steer: Math.max(-1, Math.min(1, -car.yaw * 2)) })],
];
// (and one straight into the wall at speed, then on: a knock is not tuning)
const CRASH = [[60, (t, car) => ({ up: 1, steer: Math.max(-1, Math.min(1, -car.yaw * 2)) })], [6, { up: 1, right: 1 }], [6, { up: 1 }]];
// (over the hills: flat out, stops on the way down, a weave)
const HILLS = [[25, { up: 1 }], [3, { down: 1 }], [20, (t) => ({ up: 1, steer: 0.25 * Math.sin(t * 1.3) })], [3, { down: 1 }], [15, (t, car) => ({ up: 1, steer: Math.max(-1, Math.min(1, -car.yaw * 2)) })]];
const copy = (spec, change) => { const s = structuredClone(spec); change(s); return s; };
let worst = 0;
for (const spec of Object.values(CARS)) {
  const lim = carLimits(spec);
  for (const tyres of ['road', 'gravel']) {
    for (const [name, plan, world] of [['hard', PLAN], ['wall', CRASH], ['hills', HILLS, hills]]) {
      const j = judgeDrive(...drive(spec, tyres, plan, world), lim);
      worst = Math.max(worst, j.pull, j.grip, j.stop, j.top);
      assert.equal(j.why, '', `${spec.id} on ${tyres} tyres, ${name}: an honest drive refused (${show(j)})`);
      assert.ok(Math.max(j.pull, j.grip, j.stop, j.top) <= 1, `${spec.id} on ${tyres} tyres, ${name}: ${show(j)}`);
    }
  }
  // grip as suction fans give it, the car's own weight again pressing on the tyres: bends and stops at 2 g, and
  // the keyboard's steering follows it (the tuned record of 26 Nov read 2 to 2.3 g in both)
  // (a car that has fans already, the Rocket: twice the weight on its tyres that it has with them)
  // (a car with a wing, the GT3 RS: its downforce twice as well, so that the grip is twice at every speed; the fans'
  // weight alone is only 1.8 times its grip at 200 km/h, where this drive holds full lock, and its wing is in its limits)
  const sticky = copy(spec, (s) => { s.fanDown = 2 * (s.fanDown || 0) + s.mass * 9.81; if (s.aeroDown) s.aeroDown *= 2; });
  // and with that grip twice the engine or the motors (alone it only spins the wheels of the strong cars)
  const strong = copy(sticky, (s) => {
    for (const e of [s.engine, s.engine.turbo]) for (const k of ['torque', 'torqueOff']) if (e?.[k]) e[k] = e[k].map(([r, t]) => [r, t * 2]);
    for (const k of ['maxPowerKw', 'maxWheelForce']) if (s.engine[k]) s.engine[k] *= 2;
  });
  const a = judgeDrive(...drive(strong, 'road', PLAN), lim), b = judgeDrive(...drive(sticky, 'road', PLAN), lim);
  console.log(`${spec.id.padEnd(8)} honest ok | twice the pull: ${show(a)} | twice the grip: ${show(b)}`);
  // (a car with thrusters, the Rocket: what its motors do not explain is counted as gas, which a tank holds a
  // minute's worth of: twice the motors on this short drive is no more than its BOOST gives it. Its own drives with
  // BOOST and its own cheats, twice the motors round and round among them, are in tools/rocket-judge-test.mjs)
  if (!lim.gas) assert.ok(a.pull > OVER_MAX, `${spec.id} with twice the pull must be refused for it (${show(a)})`);
  // (the Rocket at full lock on the keyboard turns no harder with twice the grip than its limit allows, the car at its
  // lightest and a third over: that drive is refused for its stops, 2.9 g of them; three times the grip shows in
  // the bends too, tools/rocket-judge-test.mjs)
  if (lim.gas) assert.ok(b.why, `${spec.id} with twice the grip must be refused (${show(b)})`);
  else assert.ok(b.grip > OVER_MAX, `${spec.id} with twice the grip must be refused for it (${show(b)})`);
}
// 4) on gravel (a Raadi run past its tarmac start: judged against gravel's grip, k.loose): every car honest on
// both kinds of tyre, and twice the grip on gravel tyres refused there far more often than the tarmac limits did
// (26 Nov: 11 of 13 cars against 5; the 190E and the bus at full lock on the keyboard do not use it)
{
  const gravel = { ...road, surfaceAt: () => 2, gravelAt: () => 1 }, STICKY = 2;
  let worstG = 0, caught = 0, before = 0, n = 0;
  for (const spec of Object.values(CARS)) {
    const lim = carLimits(spec);
    if (lim.gas) continue;                           // (the Rocket: its gas, tools/rocket-judge-test.mjs)
    for (const tyres of ['road', 'gravel']) {
      const d = drive(spec, tyres, PLAN, gravel), loose = new Uint8Array(d[0].length).fill(1);
      const j = judgeDrive(...d, lim, { loose });
      worstG = Math.max(worstG, j.pull, j.grip, j.stop, j.top);
      assert.equal(j.why, '', `${spec.id} on ${tyres} tyres on gravel: an honest drive refused (${show(j)})`);
    }
    // (as fans: they hold FAN_LOOSE of their suction on gravel, physics.js, so as much more again as that leaves out)
    const sticky = copy(spec, (s) => { s.fanDown = (s.fanDown || 0) + ((STICKY - 1) * s.mass * 9.81) / FAN_LOOSE; });
    const d = drive(sticky, 'gravel', PLAN, gravel), loose = new Uint8Array(d[0].length).fill(1);
    const g = judgeDrive(...d, lim, { loose }), t = judgeDrive(...d, lim);
    n++; if (g.why) caught++; if (t.why) before++;
    console.log(`${spec.id.padEnd(8)} on gravel: honest ok | twice the grip: gravel limits ${show(g)}${g.why ? ' REFUSED' : ''} | tarmac limits ${show(t)}${t.why ? ' REFUSED' : ''}`);
  }
  console.log(`on gravel: honest drives at most ${worstG} s over; twice the grip refused ${caught} of ${n} (with the tarmac limits ${before})`);
  assert.ok(worstG <= 1, `an honest drive on gravel reads ${worstG} s over`);
  assert.ok(caught >= 10 && caught > before, `twice the grip on gravel must be refused for most cars (${caught} of ${n})`);
}
// a fast car's drive under a slow car's name
for (const [drove, said] of [['f40', 'audi200'], ['cgt', 'm3'], ['impreza', 'passat'], ['m3', 'bus']]) {
  const j = judgeDrive(...drive(CARS[drove], 'road', PLAN), carLimits(CARS[said]));
  assert.ok(j.why, `${drove} driven as ${said} must be refused (${show(j)})`);
}
// the limits worked out in slices (the server) are the same as all at once
{
  const it = carLimitsSteps({ ...structuredClone(CARS.w201), id: 'w201 again' }, 150), whole = carLimits(CARS.w201);
  let r, stops = 0;
  do { r = it.next(); stops++; } while (!r.done);
  assert.ok(stops > 10, 'in slices');
  assert.deepEqual([...r.value.pull], [...whole.pull]);
}
console.log(`ok: honest drives at most ${worst} s over a limit (refused past ${OVER_MAX} s)`);
