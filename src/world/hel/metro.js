// The metro between Sörnäinen and Kalasatama, over the Helsinki Thunder course: out of its tunnel, along the cutting, on a viaduct beside and
// over the course, and through Kalasatama's glass station, which stands across the road (?fin=1). The shapes are Blender's
// (tools/hel/thunder/blender/metro.py -> public/data/hel/bake/metro.bin), the line and its heights the National Land Survey's laser flight of 2008. A car
// meets the pillars alone, and none stands on the course; nobody drives up here. An orange train goes over now and then, 88 m of it, by the
// clock the players share: METRO says where, src/world/hel/lines.js draws it with the city's trams and trains.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { askBake, bakedModels, bakedCopies } from '../tln/bake.js';

// the line's middle: x, z and the height of the track's bed (m)
const LINE = [[1257, 7784, 2.95], [1281.4, 7790, 3.75], [1305.8, 7798.6, 4.85], [1330.7, 7806, 5.65], [1355.9, 7812.1, 6.25], [1380.7, 7821.6, 7.25], [1405.5, 7831.6, 8.45], [1431, 7843.5, 9.3], [1443, 7847.6, 9.6], [1454, 7852, 9.77],
  [1476, 7860.8, 10.05], [1498, 7870, 10.22], [1520, 7879.6, 10.28], [1553, 7894.6, 10.36], [1586, 7909.4, 10.43], [1608, 7919, 10.48], [1630, 7928.6, 10.57], [1652, 7937.9, 10.75], [1674, 7947, 11.03], [1696.5, 7955.9, 11.38], [1719, 7964.4, 11.7],
  [1741.6, 7972.2, 12], [1764, 7979.4, 12.15], [1812, 7991.8, 12.15], [1858, 8003.7, 12.15]];
const S = [0];
for (let i = 1; i < LINE.length; i++) { const a = LINE[i - 1], b = LINE[i]; S.push(S[i - 1] + Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)); }
const END = S[S.length - 1], BAY = 10;
const sAt = (x) => { let i = 1; while (i < LINE.length - 1 && LINE[i][0] < x) i++; return S[i - 1] + ((x - LINE[i - 1][0]) / (LINE[i][0] - LINE[i - 1][0])) * (S[i] - S[i - 1]); };
const HILL = sAt(1433), HALL = END - 10 * BAY;                   // where the viaduct leaves the hill, and where the station begins
// the line `s` metres from the tunnel's mouth, into out: x, z, height (straight on past both ends)
const ON = [0, 0, 0];
let hint = 1;
function on(s, out) {
  while (hint < S.length - 1 && S[hint] < s) hint++;
  while (hint > 1 && S[hint - 1] > s) hint--;
  const a = LINE[hint - 1], b = LINE[hint], t = (s - S[hint - 1]) / (S[hint] - S[hint - 1]);
  out[0] = a[0] + (b[0] - a[0]) * t; out[1] = a[1] + (b[1] - a[1]) * t; out[2] = a[2] + (b[2] - a[2]) * t;
  return out;
}
// a thing `len` metres long whose middle is at s, `v` metres to the line's right hand (seen going to Kalasatama): x, y, z, turn, climb a metre
function place(s, len, v = 0) {
  const a = [...on(s - len / 2, ON)], b = on(s + len / 2, ON), dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz);
  return [(a[0] + b[0]) / 2 - (dz / l) * v, (a[2] + b[2]) / 2, (a[1] + b[1]) / 2 + (dx / l) * v, Math.atan2(-dz, dx), (b[2] - a[2]) / l];
}
// the pillars: under the viaduct every 25.6 m from the two that street photographs show, under the station in pairs. [m along the line, m to
// the side], none within 1.5 m of the course (tools/thunder-test.mjs drives past them)
const PILLARS = [], COLUMNS = [];
for (let s = sAt(1448); s < HALL - 4; s += 25.6) PILLARS.push([s, 0]);
for (let i = 0; i <= 10; i += 1) for (const v of [-6.4, 6.4]) COLUMNS.push([HALL + 1 + i * 9.8, v]);
const R = { pillar: 0.95, column: 0.55 };

/** The pillars a car meets, before the first square is in. `keep(x, z, r)`: whether a pillar of r metres stands clear of the course. */
export function metroWorld(world, keep) {
  const stand = (list, r, under, step) => {
    // (`spot`, not `at`: a list has an `at` of its own, so a pillar with no room beside the course stood at NaN and no pier after it stopped a car)
    for (const p of list) {
      for (let k = 0; k < 12; k++) { const d = (k % 2 ? 1 : -1) * Math.ceil(k / 2) * step, q = place(p[0] + d, 1, p[1]); if (keep(q[0], q[2], r + 1.5)) { p[0] += d; p.spot = q; break; } }
      if (p.spot) world.addPiers([[p.spot[0], p.spot[2], Math.cos(p.spot[3]), -Math.sin(p.spot[3]), r, p.spot[1] - under, r]]);
    }
  };
  stand(PILLARS, R.pillar, 1.5, 1.6); stand(COLUMNS, R.column, 1.55, 0.8);
}

const NEAR = 700, MX = 1560, MZ = 7900;                           // m from the viaduct's middle at which it is built
const PERIOD = 96, RUN = 34, LONG = 22.2;                         // s between two trains a way, s a train takes from the tunnel to the station, a carriage and its coupling
const FROM = -4 * LONG, TO = HALL + 4 * LONG + 4;                  // where a train's middle is before it comes out of the tunnel, and behind the station's front
// (a train eases off to stop in the station and gathers speed out of it: a share 0..1 of the way at a share of its time)
const eased = (t) => t * (1.45 - 0.45 * t);
// The trains' two ways as lines of src/world/lines.js, which draws them (src/world/hel/lines.js): one train a way every PERIOD s of the clock the players share, half a
// period after one another. (What stands past the station's front or in the tunnel is behind their dark: the carriages go through it.)
const OLD = typeof location !== 'undefined' && /[?&]lines=0/.test(location.search), P0 = [0, 0, 0], P1 = [0, 0, 0];
export const METRO = [1, -1].map((way) => ({
  closed: true,
  along(k, now) {
    const t = (((now + (way < 0 ? PERIOD / 2 : 0)) % PERIOD) + PERIOD) % PERIOD / RUN;
    return t < 1 ? 4 * LONG + (TO - FROM) * (way > 0 ? eased(t) : 1 - eased(1 - t)) : -1;
  },
  // s metres along its way: on the right hand of two tracks, on the rails' heads
  place(s, out, o) {
    const q = way > 0 ? FROM - 2 * LONG + s : TO + 2 * LONG - s;
    on(q - 3 * way, P0); on(q + 3 * way, P1);
    const dx = P1[0] - P0[0], dz = P1[1] - P0[1], l = Math.sqrt(dx * dx + dz * dz);
    out[o] = (P0[0] + P1[0]) / 2 - (dz / l) * 2.05; out[o + 1] = (P0[2] + P1[2]) / 2 + 0.16; out[o + 2] = (P0[1] + P1[1]) / 2 + (dx / l) * 2.05;
  },
}));

export function createMetro(scene, world, { shadows = true, phone = false } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'helsinki metro';
  scene.add(group);
  let built = false, done = false, train = null, last = 0;
  function* build() {
    askBake('metro');
    const M = yield* bakedModels('metro');
    if (!M) { done = true; return; }
    const lay = (name, list, o) => { for (const m of bakedCopies(M[name], list, { shadows, name: `metro ${name}`, ...o })) group.add(m); };
    const put = (s, len, v = 0, k = 1) => { const [x, y, z, yaw, climb] = place(s, len, v); return [x, y, z, yaw, undefined, k, climb]; };
    // the bed in the cutting, then the viaduct in stretches of four bays: the fine form near, a plain one past it, in one ball
    const cut = [], bays = [], nCut = Math.round(HILL / BAY), nBay = Math.round((HALL - HILL) / BAY);
    for (let i = 0; i < nCut; i++) cut.push(put((i + 0.5) * HILL / nCut, BAY, 0, [HILL / nCut / BAY, 1, 1]));
    for (let i = 0; i < nBay; i++) bays.push(put(HILL + (i + 0.5) * (HALL - HILL) / nBay, BAY, 0, [(HALL - HILL) / nBay / BAY + 0.003, 1, 1]));
    for (let i = 0; i < cut.length; i += 5) lay('metrotrack', cut.slice(i, i + 5), { within: phone ? 110 : 220, shadows: false });
    const near = phone ? 45 : 90;
    for (let i = 0; i < bays.length; i += 4) {
      const l = bays.slice(i, i + 4), far = bakedCopies(M.metrobayfar, l, { shadows, within: 900, beyond: near, name: 'metro far' }), fine = bakedCopies(M.metrobay, l, { within: near, name: 'metro bay' }), ball = far[0].boundingSphere.clone();
      for (const m of [...far, ...fine]) ball.union(m.boundingSphere);
      for (const m of [...far, ...fine]) { m.boundingSphere = ball; group.add(m); }
      for (const m of far) m.userData.casts = true;
      if (jobs.late()) yield;
    }
    lay('metroabut', [put(HILL, 2)], { within: 500 });
    { const [x, y, z, yaw] = place(1, 2); lay('metroportal', [[x, y, z, yaw]], { within: 400 }); }
    lay('metropier', PILLARS.filter((p) => p.spot).map((p) => [p.spot[0], p.spot[1], p.spot[2], p.spot[3]]), { within: 700 });
    yield;
    const halls = []; for (let i = 0; i < 10; i++) halls.push(put(HALL + (i + 0.5) * BAY, BAY));
    for (let i = 0; i < 10; i += 5) lay('metrohall', halls.slice(i, i + 5), { within: 900 });
    { const [x, y, z, yaw] = place(HALL, 2); lay('metrohallend', [[x, y, z, yaw]], { within: 700 }); }
    lay('metrocolumn', COLUMNS.filter((p) => p.spot).map((p) => [p.spot[0], p.spot[1], p.spot[2], p.spot[3]]), { within: 500 });
    yield;
    // the trains as they were (`&lines=0`): one each way, four carriages of copies; they stand in the tunnel until their time
    if (!OLD) { done = true; return; }
    const away = []; for (let i = 0; i < 8; i++) away.push([LINE[0][0] - 60, LINE[0][2] - 30, LINE[0][1] - 20, 0]);
    train = bakedCopies(M.metrocar, away, { within: phone ? 400 : 700, name: 'metro train' });
    const ball = new THREE.Sphere(new THREE.Vector3(1545, 8, 7895), 330);
    for (const m of train) { m.boundingSphere = ball; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(m); }
    done = true;
  }
  // a carriage's place written straight into the copies' list (all three parts share the numbers)
  const F = new Float32Array(16 * 8), A = [0, 0, 0], B = [0, 0, 0];
  function carriage(i, s, v) {
    on(s - 7, A); on(s + 7, B);
    const dx = (B[0] - A[0]) / 14, dz = (B[1] - A[1]) / 14, l = Math.sqrt(dx * dx + dz * dz), c = dx / l, n = dz / l, o = i * 16;
    F[o] = c; F[o + 1] = (B[2] - A[2]) / 14; F[o + 2] = n; F[o + 3] = 0; F[o + 4] = 0; F[o + 5] = 1; F[o + 6] = 0; F[o + 7] = 0; F[o + 8] = -n; F[o + 9] = 0; F[o + 10] = c; F[o + 11] = 0;
    F[o + 12] = (A[0] + B[0]) / 2 - n * v; F[o + 13] = (A[2] + B[2]) / 2 + 0.16; F[o + 14] = (A[1] + B[1]) / 2 + c * v; F[o + 15] = 1;
  }
  let parked = false;
  function run() {
    const t = (performance.now() / 1000) % PERIOD, east = t < RUN, west = t > PERIOD / 2 && t < PERIOD / 2 + RUN;
    if (!east && !west) { if (parked) return; parked = true; } else parked = false;
    // (what stands past the station's front or in the tunnel is behind their dark: the carriages go through it)
    for (let i = 0; i < 4; i++) {
      carriage(i, (east ? FROM + (TO - FROM) * eased(t / RUN) : FROM) - (i - 1.5) * LONG, 2.05);
      carriage(i + 4, (west ? FROM + (TO - FROM) * eased(1 - (t - PERIOD / 2) / RUN) : FROM) - (i - 1.5) * LONG, -2.05);
    }
    for (const m of train) { m.instanceMatrix.array.set(F); m.instanceMatrix.needsUpdate = true; }
  }
  return {
    group,
    info: () => ({ built, done, pieces: group.children.length, pillars: PILLARS.filter((p) => p.spot).length, columns: COLUMNS.filter((p) => p.spot).length }),
    update(car) {
      if (!car) return;
      const dx = car.x - MX, dz = car.z - MZ, d = Math.sqrt(dx * dx + dz * dz);
      if (built) { if (train && d < 900) run(); return; }
      if (d > NEAR || !world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'helsinki metro');
    },
  };
}
