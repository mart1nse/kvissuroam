// A real car along every street of a city, both ways, each in its own lane: node tools/street-drive-test.mjs [city=riga] [only=named|ways] [at=x,z[,r]] [list]
// (no dev server; four parts side by side; Riga's 1,100 km of named streets some ten minutes, its yards' ways three times that; at= the streets by one spot;
// list: every place, the worst first)
//
// tools/street-bumps-test.mjs measures the ground a street lies on; this one says what of it a driver meets (Martin, 27 Dec 2026: "do extensive testing on all latvia").
// The game's own physics, a 190E at 50 km/h at most and as slowly as the bends ask. A place counts where the car
//   stops   gets no further, or is held under half of its pace for over a second: something solid, a step or a hole
//   air     has no wheel on the ground for over 0.3 s
//   jolt    is thrown up or down by over 4 m/s in a tenth of a second (a step of a hand's height at that pace)
//   off     is pushed over 3 m off its lane
// A street narrower than its lanes say (an old town's) is driven once more along its middle where the lane stopped the car: only what stops it there too counts.
// What hand-made places set down is not in it: tools/hel/marks-test.mjs drives at those.
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { cityStreets } from './city-streets.mjs';

const arg = (k, d = '') => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), city = arg('city', 'riga'), PARTS = 4;
const MAX = 50 / 3.6, DT = 1 / 60, UP = 0.4, AIR = 0.3, JOLT = 4, WAY = /^(Muu tee|Rada|Kergliiklustee)?$/;    // (a yard's or a path's way has no name of its own)

if (arg('part') || arg('at')) {
  const a = await drives();
  if (arg('at')) tell(a); else await new Promise((r) => process.stdout.write(JSON.stringify(a), r));
  process.exit(0);
}
const all = { km: 0, found: [] };
await Promise.all(Array.from({ length: PARTS }, (_, i) => new Promise((done, fail) => {
  const p = spawn(process.execPath, ['--max-old-space-size=3500', fileURLToPath(import.meta.url), `city=${city}`, `only=${arg('only')}`, `part=${i + 1}`], { stdio: ['ignore', 'pipe', 'inherit'] });
  let out = '';
  p.stdout.on('data', (b) => { out += b; });
  p.on('close', (code) => { if (code) return fail(new Error(`part ${i + 1} stopped with ${code}`)); const a = JSON.parse(out.slice(out.indexOf('{"km"'))); all.km += a.km; all.found.push(...a.found); done(); });
})));
tell(all);

function tell({ km, found }) {
  // one line a place, however many streets and ways met it
  const places = [];
  for (const f of found.sort((a, b) => b.v - a.v)) if (!places.some((q) => q.kind === f.kind && Math.hypot(q.x - f.x, q.z - f.z) < 10)) places.push(f);
  const of = (k) => places.filter((p) => p.kind === k);
  console.log(`${city}: ${km.toFixed(0)} km driven; the car stops at ${of('stops').length} places, is in the air at ${of('air').length}, jolted at ${of('jolt').length}, pushed off its lane at ${of('off').length}`);
  for (const k of ['stops', 'air', 'jolt', 'off']) for (const f of process.argv.includes('list') || arg('at') ? of(k) : of(k).slice(0, 8)) console.log(`  ${k.padEnd(5)} (${f.x}, ${f.z})  ${f.v.toFixed(1)} ${{ stops: 's', air: 's', jolt: 'm/s', off: 'm' }[k]}  ${f.name}, ${f.w} m wide${f.by ? `, by ${f.by}` : ''}`);
}

async function drives() {
  const { world, roads, onMap, empty, load } = await cityStreets(city);
  const { createCar, stepCar } = await load('/src/cars/physics.js'), { CARS } = await load('/src/cars/specs.js'), spec = CARS.w201;
  const [ax, az, ar = 12] = arg('at').split(',').map(Number), part = Number(arg('part')) - 1, column = (r) => Math.floor((r.pts[r.pts.length >> 1][0] + 800) / 640) + 400;
  const mine = roads.filter((r) => (arg('at') ? r.pts.some((p, k) => { const q = r.pts[k + 1] || p, x = q[0] - p[0], z = q[1] - p[1], t = Math.max(0, Math.min(1, ((ax - p[0]) * x + (az - p[1]) * z) / (x * x + z * z || 1))); return Math.hypot(p[0] + x * t - ax, p[1] + z * t - az) < ar; }) : column(r) % PARTS === part) && (!arg('only') || (arg('only') === 'named') === !WAY.test(r.name || 'Muu tee')))
    .sort((a, b) => column(a) - column(b) || a.pts[0][1] - b.pts[0][1]);
  const found = [], out = [0, 0, 0, 0];
  let km = 0, said = 0;
  for (const r of mine) for (const back of [false, true]) {
    const lane = r.w >= 5.5 ? Math.min(r.w / 4, r.w / 2 - 1.3) : 0, line = metres(back ? r.pts.slice().reverse() : r.pts, lane), n = line.length;
    if (n < 25) continue;
    for (let k = 0; k < n; k += 50) if (!world.ready(line[k][0], line[k][1])) await world.loadAround(line[k][0], line[k][1], 60);
    if (!world.ready(line[n - 1][0], line[n - 1][1])) await world.loadAround(line[n - 1][0], line[n - 1][1], 60);
    // (the part of it that is on the map, its longest: past where one may go the map is solid, deeper than any house a street comes near)
    let a = 0, b = 0; for (let i = 0, s = 0; i <= n; i++) if (i === n || !onMap(line[i][0], line[i][1]) || !world.ready(line[i][0], line[i][1]) || empty(line[i][0], line[i][1]) || world.sdfAt(line[i][0], line[i][1]) < -3) { if (i - s > b - a) { a = s; b = i; } s = i + 1; }
    if (b - a < 25) continue;
    km += (b - a) / 1000;
    const met = go(r, line.slice(a, b));
    if (lane && met.some((f) => f.kind === 'stops')) {
      const mid = go(r, metres(back ? r.pts.slice().reverse() : r.pts, 0).slice(a, b)).filter((f) => f.kind === 'stops');
      for (const f of met) if (f.kind === 'air' || f.kind === 'off') found.push(f); else if (f.kind === 'jolt' && !met.some((g) => g.kind === 'stops' && Math.hypot(g.x - f.x, g.z - f.z) < 20)) found.push(f);
      found.push(...mid);
    } else found.push(...met);
    if (process.env.SAY && km > said + 100) { said = km; console.error(`part ${part + 1}: ${km.toFixed(0)} km, ${found.length} notes`); }
  }
  return { km, found };

  // what stands round a car that got no further
  function met(car) {
    const got = new Set(), u = [Math.sin(car.yaw), -Math.cos(car.yaw)];
    for (const s of [-2.4, 0, 1.2, 2.4, 3.2]) for (const e of [-0.9, 0, 0.9]) {
      const x = car.x + u[0] * s - u[1] * e, z = car.z + u[1] * s + u[0] * e;
      if (world.sdfAt(x, z) < 0.3 && world.wallTop(x, z, car.y + UP) > car.y + 0.3) got.add('a wall or a house');
      if (world.railPush(x, z, car.y + UP, 0.4, out)) got.add('a railing');
      if (world.pierAt?.(x, z, car.y + UP, 0.4, out)) got.add('a pier');
      if (world.ledgePush(x, z, car.y + UP, 0.4, out)) got.add('a ledge');
      if (s > 0 && world.groundAt(x, z, car.y + UP) - car.y > 0.5) got.add('a step up');
      world.treesNear(x, z, 1, () => got.add('a tree'));
    }
    return [...got].join(', ');
  }
  // where a car may be set down from this place on: not where the ground of a street is still under the bridge it goes on to, nor under a second bridge
  function sure(r, line, i) {
    for (; i < line.length; i++) {
      const [x, z] = line[i], y = world.topAt(x, z, r.e || 0), q = line[Math.min(line.length - 1, i + 4)];
      if (r.e > 0 ? world.groundAt(x, z, y - 2) < world.heightAt(x, z) + 0.5 : Math.abs(world.topAt(q[0], q[1], 0) - y) < 1) return i;
    }
    return -1;
  }
  function go(r, whole) {
    const found = [], from = sure(r, whole, 0), line = from < 0 ? [] : whole.slice(from);
    if (line.length < 25) return found;
    const n = line.length, V = pace(line), note = (kind, x, z, v, by) => found.push({ kind, x: Math.round(x), z: Math.round(z), v, by, name: r.name || r.type, w: r.w });
    const car = createCar(spec, { x: line[0][0], z: line[0][1], yaw: Math.atan2(line[0][2], -line[0][3]), y: world.topAt(line[0][0], line[0][1], r.e || 0) + 0.02 });
    car.vx = V[0];
    let k = 0, t = 0, slow = 0, air = 0, off = 0, where = null, y0 = car.y, up0 = 0, jolt = 0, at = null, offAt = null;
    for (const lift = []; k < n - 5 && t < n; t += DT) {
      let bd = Infinity;
      for (let i = k, e = Math.min(n, k + 14); i < e; i++) { const d = (line[i][0] - car.x) ** 2 + (line[i][1] - car.z) ** 2; if (d < bd) { bd = d; k = i; } }
      bd = Math.sqrt(bd);
      const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy), aim = line[Math.min(n - 1, k + Math.round(4 + v * 0.35))];
      let e = Math.atan2(aim[0] - car.x, -(aim[1] - car.z)) - car.yaw; e = Math.atan2(Math.sin(e), Math.cos(e));
      const turn = e * 2.5 - car.yawRate * 0.3, calm = Math.abs(e) < 0.2 && Math.abs(car.vy) < 0.8;
      stepCar(car, { up: v < V[k] - 0.2 ? (calm ? 0.6 : 0.25) : 0, down: v > V[k] + 1 ? 0.5 : 0, right: Math.max(0, Math.min(1, turn)), left: Math.max(0, Math.min(1, -turn)) }, world, DT);
      const up = (car.y - y0) / DT; y0 = car.y;
      lift.push(up); if (lift.length > 6) lift.shift();
      if (t < 0.7) continue;
      const j = Math.abs(up - lift[0]);
      if (j > JOLT) { if (j > jolt) { jolt = j; at = [car.x, car.z]; } } else if (jolt && Math.hypot(car.x - at[0], car.z - at[1]) > 8) { note('jolt', at[0], at[1], jolt); jolt = 0; }
      if (car.airborne) { where ||= [car.x, car.z]; air += DT; } else if (where) { if (air > AIR) note('air', where[0], where[1], air); air = 0; where = null; }
      if (bd > 3) { if (bd > off) { off = bd; offAt = [car.x, car.z]; } } else if (off) { note('off', offAt[0], offAt[1], off); off = 0; }
      slow = v < V[k] * 0.4 ? slow + DT : 0;
      if (slow > 1.5 || bd > 12) { note(slow > 1.5 ? 'stops' : 'off', car.x, car.z, slow > 1.5 ? slow : bd, met(car)); off = 0;
        // (set down again 12 m on: the rest of the street is driven too)
        k = sure(r, line, Math.min(n - 1, k + 12)); if (k < 0 || k >= n - 8) return found; const p = line[k];
        car.x = p[0]; car.z = p[1]; car.yaw = Math.atan2(p[2], -p[3]); y0 = car.y = world.topAt(p[0], p[1], r.e || 0) + 0.02; car.vx = Math.min(V[k], 6); car.vy = car.yawRate = car.vyw = 0; slow = 0; lift.length = 0; }
    }
    if (jolt) note('jolt', at[0], at[1], jolt);
    return found;
  }
}

// how fast each metre may be driven: its bend, and the brakes before the next
function pace(line) {
  const n = line.length, v = new Float64Array(n);
  for (let i = 0; i < n; i++) { const a = line[Math.max(0, i - 4)], b = line[Math.min(n - 1, i + 4)], turn = Math.abs(Math.atan2(a[2] * b[3] - a[3] * b[2], a[2] * b[2] + a[3] * b[3])); v[i] = Math.max(3, Math.min(MAX, Math.sqrt(3 * 8 / Math.max(turn, 1e-4)))); }
  for (let i = n - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] * v[i + 1] + 2 * 3));
  for (let i = 1; i < n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] * v[i - 1] + 2 * 1.2));
  return v;
}
// places a metre apart along a street's lane (`lane` metres to the right of its middle), with the way it goes there evened over 5 m
function metres(pts, lane) {
  const o = [];
  for (let i = 1, rest = 0; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 1e-6) continue; let s = rest; for (; s < l; s += 1) o.push([a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l, 0, 0]); rest = s - l; }
  const n = o.length;
  for (let i = 0; i < n; i++) { const a = o[Math.max(0, i - 2)], b = o[Math.min(n - 1, i + 2)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; o[i][2] = (b[0] - a[0]) / l; o[i][3] = (b[1] - a[1]) / l; }
  return o.map(([x, z, ux, uz]) => [x - uz * lane, z + ux * lane, ux, uz]);
}
