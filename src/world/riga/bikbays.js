// The runs beside Biķernieki's tracks as bays from end to end, and those that give under a car (bikgive.js draws them): the rallycross track's here, the drift course's strapped
// walls in bikpacks.js. Numbers alone, no page needed (tools/bik-gives-test.mjs).
import { addTyreWall } from '../../cars/tyrewall.js';
import { addSnags } from '../../cars/snag.js';
import { at } from './biktrack.js';
import PLAN, { SETS } from './bikplan.js';
import { packed, packsOf } from './bikpacks.js';

// a run's line as places 0.5 m apart or so, and how far along each is
// (a circuit's run is metres along it and metres to the right of its middle, `flat` of the rallycross track's places on the map)
export function lineOf(flat, laid = false) {
  const X = [], Z = [], S = [];
  let far = 0;
  for (let i = 0; i + 3 < flat.length; i += 2) {
    const m0 = flat[i], q0 = flat[i + 1], m1 = flat[i + 2], q1 = flat[i + 3], n = Math.max(1, Math.ceil(Math.sqrt((m1 - m0) ** 2 + (q1 - q0) ** 2) * 1.5));
    for (let k = i ? 1 : 0; k <= n; k++) {
      const m = m0 + ((m1 - m0) * k) / n, q = q0 + ((q1 - q0) * k) / n, [x, z] = laid ? [m, q] : at(m, q), j = X.length;
      if (j) far += Math.sqrt((x - X[j - 1]) ** 2 + (z - Z[j - 1]) ** 2);
      X.push(x); Z.push(z); S.push(far);
    }
  }
  return { X, Z, S, far, w: 0 };
}
function onLine(l, s) {
  while (l.w && l.S[l.w] > s) l.w--;
  while (l.w < l.S.length - 2 && l.S[l.w + 1] < s) l.w++;
  const a = l.S[l.w], b = l.S[l.w + 1], t = b > a ? (s - a) / (b - a) : 0;
  return [l.X[l.w] + (l.X[l.w + 1] - l.X[l.w]) * t, l.Z[l.w] + (l.Z[l.w + 1] - l.Z[l.w]) * t];
}
// its bays from end to end: [x, z, yaw, half its length, how drawn out, its number]; pairs: always an even number of them, as a print goes over two
export function* baysOf([, side, flat, , laid], long, pairs = false) {
  const l = lineOf(flat, laid), n = pairs ? 2 * Math.max(1, Math.round(l.far / (2 * long))) : Math.max(1, Math.round(l.far / long)), rising = laid || flat[flat.length - 2] >= flat[0] ? side : -side;
  let a = onLine(l, 0);
  for (let i = 0; i < n; i++) {
    const b = onLine(l, (l.far * (i + 1)) / n), dx = b[0] - a[0], dz = b[1] - a[1], w = Math.sqrt(dx * dx + dz * dz);
    if (w > 0.05) yield [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, Math.atan2((-dz / w) * rising, (dx / w) * rising), w / 2, w / long, i];
    a = b;
  }
}

export const L = 5, PER = 10;
// room: how far it goes back, m; keep: how much of that stays; r: a point's reach, its middle that far behind the face; deep: how thick what is pressed;
// thin: how much of a push its back does not feel; rise: how it swells upwards; rub: how it holds a
// car that leans along it (with less, a bend taken flat out along a wall was quicker than on the road: tools/bik-gives-test.mjs); near, reach: the fine form, any form, m
// 2.6 and 1.3 of rub until 30 Dec 2026: a car that touched one at 60 km/h and 30 degrees stood still (Martin: "riga rallycorss had some very sticky prts"). Little now, and whoever rides one
// round a bend meets its poles (POLE: src/cars/snag.js), as at the other tracks' walls.
// 0.6 for an evening; a third of the old 2.6 since ("bring back a third of the friction they had earlier").
const RUB = 0.87, WIDE_RUB = 1.1;           // (more only along the two wide bends' walls, where the poles alone would not do: a GT3 RS)
const CLOTH = { room: 0.42, keep: 0.5, r: 0.42, deep: 0.64, thin: 0.35, rise: 0.10, slope: 0.21, rub: RUB, near: 55, reach: 420, high: 0.95 };
const KIND = {
  rxbank: { room: 0.28, keep: 0.12, r: 0.5, deep: 1.05, thin: 1, rise: 0.30, slope: 0.17, rub: 0.4, near: 36, reach: 360, high: 0.6, names: ['rxbank1', 'rxbank2'], far: 'rxbankfar', back: 'rxbankback' },
  belttyres: { ...CLOTH, near: 36, names: ['belttyres1', 'belttyres2'], far: 'belttyresfar' },
  ...Object.fromEntries(['pink', 'yellow', 'blue', 'violet', 'white', 'teal', 'coral', 'night'].map((c) => [`rx${c}`, CLOTH])),
};
// (the circuit's own belts stand firm: its laps were driven along them)
const own = (run) => !!run[4] && !!KIND[run[0]];
export const gives = (run) => own(run) || packed(run[0]);

// Where a run ends against something firm: a car pressed into it runs into that thing's end and stops dead (at 90 km/h, 30 Dec 2026: "some parts which there was a softer wall before
// the tires"). So behind the cloth of its last metres stands a slanting board, from as far back as the run goes out to that thing's own corner, and the car slides off along it.
// `e` a face's end, (ux, uz) on out of the run, (bx, bz) into it: { x, z, yaw, hx, hz, tall } as world.addSolids has them, or null
const RAMP = 2.6, AFTER = 2.6, PROUD = 0.3;
const MET = [...PLAN.solids, ...SETS.rx];              // (what comes and goes stands when its neighbours count: bikswitch.js)
function rampAt(ex, ez, ux, uz, bx, bz, room, met = MET) {
  let cu = 9, cw = -9;
  for (const [X, Z, yaw, hx, hz] of met) {
    if ((X - ex) ** 2 + (Z - ez) ** 2 > 140) continue;
    const c = Math.cos(yaw), s = Math.sin(yaw), K = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => { const x = X + i * hx * c + j * hz * s - ex, z = Z - i * hx * s + j * hz * c - ez; return [x * ux + z * uz, -(x * bx + z * bz)]; }).sort((p, q) => p[0] - q[0]);
    if (K[0][0] < -0.8 || K[0][0] > AFTER) continue;                                               // (its own firm back, or too far on)
    const near = K[0][1] > K[1][1] || K[1][0] - K[0][0] > 1 ? K[0] : K[1];
    if (near[1] > PROUD || near[1] < -room) continue;                                              // (what stands out before the wall is met as ever)
    if (near[1] > cw) { cw = near[1]; cu = near[0]; }
  }
  if (cu > 8) return null;
  const u0 = -RAMP, w0 = -room - 0.2, u1 = cu, w1 = cw + 0.02, l = Math.sqrt((u1 - u0) ** 2 + (w1 - w0) ** 2), hz = 0.12, tu = (u1 - u0) / l, tw = (w1 - w0) / l;
  const u = (u0 + u1) / 2 + tw * hz, w = (w0 + w1) / 2 - tu * hz, dx = ux * tu - bx * tw, dz = uz * tu - bz * tw;
  return { x: ex + ux * u - bx * w, z: ez + uz * u - bz * w, yaw: Math.atan2(-dz, dx), hx: l / 2, hz, tall: 0.9 };
}
// the places of its poles, 10 cm out of its face, where a run goes round the outside of a bend: [{ x, z, nx, nz }], as addSnags has them
// (posts of black rubber, which bend and take the speed out: more of it than a steel edge does, the car turned about as far)
const TURN = 0.6, POLE = 2, POST_TAKE = 0.17, POST_SPIN = 1.1;
function polesOf(bays) {
  if (bays.length < 5) return [];
  let turn = 0;
  for (let i = 1; i < bays.length; i++) { const d = bays[i].yaw - bays[i - 1].yaw; turn += Math.atan2(Math.sin(d), Math.cos(d)); }
  return (bays[0].back ? -turn : turn) < TURN ? [] : bays.filter((_, i) => i % POLE === 1).map((b) => ({ x: b.x, z: b.z, nx: -Math.sin(b.yaw), nz: -Math.cos(b.yaw), yaw: b.yaw, take: POST_TAKE, spin: POST_SPIN }));
}

// every such run: its bays and, ten a bay, the points of its line in order from end to end
export function bikGives(world) {
  const made = PLAN.runs.filter(own).map((run) => {
    const K = KIND[run[0]], bays = [], points = [];
    for (const [x, z, yaw, half, k] of baysOf(run, L)) bays.push({ x, z, yaw, half, k, back: false });
    bays.forEach((b, i) => {
      const c = Math.cos(b.yaw), s = Math.sin(b.yaw), o = bays[i + 1] || bays[i - 1];
      b.back = o ? ((o.x - b.x) * c - (o.z - b.z) * s) * (bays[i + 1] ? 1 : -1) < 0 : false;        // (whether the line runs from its right to its left)
      for (let j = 0; j < PER; j++) {
        const u = ((j + 0.5) / PER - 0.5) * 2 * b.half * (b.back ? -1 : 1);
        points.push({ x: b.x + u * c + K.r * s, z: b.z - u * s + K.r * c, bx: s, bz: c, room: K.room, tyres: 5, link: i * PER + j + 1 < bays.length * PER });
      }
    });
    const ramps = [0, bays.length - 1].map((i) => {
      const b = bays[i], c = Math.cos(b.yaw), s = Math.sin(b.yaw), way = (i ? 1 : -1) * (b.back ? -1 : 1);
      return bays.length > 1 ? rampAt(b.x + way * b.half * c, b.z - way * b.half * s, way * c, -way * s, s, c, K.room) : null;
    }).filter(Boolean);
    if (ramps.length && world.addSolids && !run[5]) world.addSolids(ramps);
    const poles = polesOf(bays);
    if (poles.length) addSnags(world, poles);
    const W = addTyreWall(world, points, { name: 'soft wall', r: K.r, h: K.high / 5, most: 1, soft: { slope: K.slope, keep: K.keep, rub: poles.length && K.names === undefined ? WIDE_RUB : K.rub } });
    return { kind: run[0], set: run[5], K, bays, W, poles, ramps };
  });
  world.bikGives = [...made, ...packsOf(world, { baysOf, rampAt })];
}
