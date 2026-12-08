// Rääma sild's white tied arch (Martin, 8 Dec 2026: "there is a nice arc over the bridge"), from his Street View shots of
// July 2026, his photo from above and the Land Board's orthophoto (measured, never pasted): two white box ribs leaning in
// towards each other over the river span (z 1385 to 1527), from the deck's edges 10.5 m off its middle to 7 m at the
// crown, 21 m over the deck; X bracing between them over the road, the network of crossing hangers down to the white
// tie girders along the deck's edges, a small block at each foot.
// The map's deck lay 1.7 m east of the photo's bridge: moved onto it, and the car is held inside the tie girders
// (raamaDeck). Both ramps onto it were graded in the map data (tools/prn/raama-sild.py).
// One plain-colour mesh for the ribs and girders (seen from far, kept to 1.4 km), one for the hangers and bracing (600 m);
// built in the work queue when the car comes within 900 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { shapes } from '../tln/piritasild.js';

const X = 3475.6, Z0 = 1385, Z1 = 1527, RISE = 21, OFF0 = 10.5, OFF1 = 7.0, SHIFT = -1.7, HOLD = 10.0;
const WHITE = 0xf2f2ee, SHADE = 0xdcdcd8;
const AT = [X, (Z0 + Z1) / 2];
const find = (decks) => decks.find((d) => d.pts && Math.hypot(d.pts[0][0] - 3475.6, d.pts[0][1] - 1635.1) < 3 && d.pts.length > 100);

// the deck moved onto the photo's bridge, the car held inside the arch's tie girders
export function raamaDeck(decks) {
  const d = find(decks);
  if (!d) return null;
  d.pts = d.pts.map((q) => [q[0] + SHIFT, ...q.slice(1)]);
  d.x0 += SHIFT; d.x1 += SHIFT;
  d.ri = Math.max(0.25, d.hw - HOLD);
  return d;
}

// a point of one rib (side -1 west, +1 east) at s in 0..1 along the span, on the deck at height y0(z)
function rib(s, side, top) {
  const b = 4 * s * (1 - s), z = Z0 + (Z1 - Z0) * s;
  return [X + side * (OFF0 - (OFF0 - OFF1) * b), top(X, z) + RISE * b, z];
}

function* build(world, group, shadows) {
  const top = (x, z) => world.topAt(x, z, 1);
  const big = shapes(), small = shapes(), N = 40;
  for (const side of [-1, 1]) {
    // the rib, a white box section, a little deeper at its feet
    for (let k = 0; k < N; k++) {
      const s0 = k / N, s1 = (k + 1) / N, t = 1.15 + 0.35 * Math.abs(0.5 - (s0 + s1) / 2) * 2;
      big.bar(rib(s0, side, top), rib(s1, side, top), t, WHITE);
    }
    // the tie girder along the deck's edge and the foot blocks
    const gx = X + side * OFF0;
    for (let z = Z0 - 3; z < Z1 + 3; z += 6) {
      const z1 = Math.min(z + 6, Z1 + 3);
      big.bar([gx, top(gx, z) + 0.6, z], [gx, top(gx, z1) + 0.6, z1], 0.7, SHADE);
    }
    for (const z of [Z0, Z1]) big.box(gx, z, top(gx, z) - 0.2, top(gx, z) + 1.6, 3.2, 1.6, Math.PI / 2, WHITE);
    yield;
    // the network of hangers: from points along the rib down to the girder, leaning both ways
    for (let k = 1; k < 18; k++) {
      const s = k / 18, p = rib(s, side, top);
      if (p[1] - top(p[0], p[2]) < 2.5) continue;
      for (const lean of [-1, 1]) {
        const z = p[2] + lean * 9.5;
        if (z < Z0 + 2 || z > Z1 - 2) continue;
        small.bar(p, [gx, top(gx, z) + 1.0, z], 0.09, WHITE);
      }
    }
  }
  yield;
  // bracing between the ribs where they are well over the road: cross beams and X diagonals
  const S = [];
  for (let k = 0; k <= N; k++) { const s = k / N, a = rib(s, -1, top); if (a[1] - top(X, a[2]) > 11) S.push(s); }
  for (let i = 0; i + 3 < S.length; i += 3) {
    const a0 = rib(S[i], -1, top), b0 = rib(S[i], 1, top), a1 = rib(S[i + 3], -1, top), b1 = rib(S[i + 3], 1, top);
    small.bar(a0, b0, 0.55, WHITE);
    small.bar(a0, b1, 0.4, SHADE);
    small.bar(b0, a1, 0.4, SHADE);
    if (i + 6 >= S.length) small.bar(a1, b1, 0.55, WHITE);
  }
  yield 'frame';
  const add = (m, within) => { if (m) { m.userData.within = within; group.add(m); } };
  add(big.mesh(shadows), 1400);
  add(small.mesh(shadows), 600);
}

export function createRaamaSild(scene, world, { shadows = true } = {}) {
  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - AT[0], car.z - AT[1]) > 900) return;
      if (!world.ready(...AT) || !world.ready(X, Z0) || !world.ready(X, Z1)) return;
      built = true;
      const group = still(new THREE.Group());
      scene.add(group);
      jobs.add(function* () { yield* build(world, group, shadows); }, 'prn raama sild');
    },
  };
}
