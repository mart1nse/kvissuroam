// The runs beside Biķernieki's tracks as bays from end to end, and those of the rallycross track that give under a car (bikgive.js draws them): numbers
// alone, no page needed (tools/bik-gives-test.mjs).
import { addTyreWall } from '../../cars/tyrewall.js';
import { at } from './biktrack.js';
import PLAN from './bikplan.js';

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
// its bays from end to end: [x, z, yaw, half its length, how drawn out, its number]
export function* baysOf([, side, flat, , laid], long) {
  const l = lineOf(flat, laid), n = Math.max(1, Math.round(l.far / long)), rising = laid || flat[flat.length - 2] >= flat[0] ? side : -side;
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
const CLOTH = { room: 0.42, keep: 0.5, r: 0.42, deep: 0.64, thin: 0.35, rise: 0.10, slope: 0.21, rub: 2.6, near: 55, reach: 420, high: 0.95 };
const KIND = {
  rxbank: { room: 0.28, keep: 0.12, r: 0.5, deep: 1.05, thin: 1, rise: 0.30, slope: 0.17, rub: 1.3, near: 36, reach: 360, high: 0.6, names: ['rxbank1', 'rxbank2'], far: 'rxbankfar', back: 'rxbankback' },
  belttyres: { ...CLOTH, near: 36, names: ['belttyres1', 'belttyres2'], far: 'belttyresfar' },
  ...Object.fromEntries(['pink', 'yellow', 'blue', 'violet', 'white', 'teal', 'coral', 'night'].map((c) => [`rx${c}`, CLOTH])),
};
// (the circuit's own belts stand firm: its laps were driven along them)
export const gives = (run) => !!run[4] && !!KIND[run[0]];

// every such run: its bays and, ten a bay, the points of its line in order from end to end
export function bikGives(world) {
  world.bikGives = PLAN.runs.filter(gives).map((run) => {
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
    const W = addTyreWall(world, points, { name: 'soft wall', r: K.r, h: K.high / 5, most: 1, soft: { slope: K.slope, keep: K.keep, rub: K.rub } });
    return { kind: run[0], K, bays, W };
  });
}
