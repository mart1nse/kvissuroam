// A wall of tyre stacks on the outside of the way into Merivälja tee (Martin, 29 Nov 2026, a blue line on the air photo
// along the median between Merivälja's two carriageways, from its nose by the Kloostrimetsa crossing to about level
// with Pääsukese Pagar: "add a tire wall to the outside of the entrance to merivälja and make being on the outside
// line illegal"; that evening "extend the tire barrier by 100m", to the median's end at the Jõesuu tee crossing).
// The lap comes out of the left turn onto the inner carriageway and runs wide towards the median; the stacks stand on
// the median's edge, 0.45 m past the road's right edge (the glowing edge), so the carriageway stays whole, from 31 m
// past the median's nose; before that the wall curves out across the median and the outer carriageway to its far kerb
// (YELLOW). Two rows deep, red and white (Martin 30 Nov 2026). Solid: a car stops on them as on the Rummu and Raiduri
// walls. The rule for the outer carriageway (5 seconds, all the way to the Rummu corner, and not on the near side of the
// wall's start) is in src/race/piritacuts.js, shared with the server.
//
// Built as the car comes near, in one step of the work queue: one instanced mesh of the Rummu wall's stack.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyreStack } from './rummukurv.js';

const I0 = 2203.5, I1 = 2270.5;        // lap points: the median's nose, and its other end at the Jõesuu tee crossing
const OUT = 0.45;                      // metres past the road's right edge: the stacks' middles (a stack is 0.62 m across)
const GAP = 0.66;                      // between stacks
// The start (Martin 30 Nov 2026, three lines on pictures from above that day, the last one yellow: "move it to the
// yellow line ... make the tyre wall two deep and lets this time try white and red tires"): no stacks on the median's
// nose; the wall begins 11 m past it at the outer carriageway's far kerb and comes back across that carriageway and the
// median in a long curve onto the median's edge 31 m past the nose. [metres past the nose, metres past the road's right
// edge] (piritacuts.js MERI_WALL is this line in the map's metres: the outer carriageway is free on the near side of it)
const YELLOW = [[11, 12.6], [12.5, 9.6], [14, 7.2], [15.5, 5.5], [16.8, 4.3], [18.5, 3.0], [20.7, 1.9], [23, 1.15], [25.5, 0.75], [28, 0.55], [31, OUT]];
const offAt = (d) => {
  if (d >= YELLOW[YELLOW.length - 1][0]) return OUT;
  let j = 0;
  while (j < YELLOW.length - 2 && YELLOW[j + 1][0] < d) j++;
  const [da, oa] = YELLOW[j], [db, ob] = YELLOW[j + 1];
  return oa + ((ob - oa) * (d - da)) / (db - da);
};
const RED = new THREE.Color(0.95, 0.07, 0.06), WHITE = new THREE.Color(1, 1, 1);
const ROW = 0.6;                       // the second row: this far behind the first (to the right of the wall's way)

// lap: { at(s, o), SS } of pirita.js; L: its lay() (road widths)
export function createMerivaljaTyres(scene, world, lap, L) {
  const { at, SS } = lap;
  const sAt = (i) => SS[Math.floor(i)] + (SS[Math.floor(i) + 1] - SS[Math.floor(i)]) * (i - Math.floor(i));
  const s0 = sAt(I0), s1 = sAt(I1);
  const pts = [];
  for (let d = YELLOW[0][0]; d <= s1 - s0 + 0.01; d += 0.25) { const q = at(s0 + d, L.W[at(s0 + d)[4]] / 2 + offAt(d)); pts.push([q[0], q[1]]); }
  // a stack every GAP metres along that line (its start crosses the road, so not along the lap's)
  const wall = [pts[0]];
  for (let j = 1, need = GAP; j < pts.length; j++) {
    const a = pts[j - 1], b = pts[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    while (need <= l) { const f = need / (l || 1); wall.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); need += GAP; }
    need -= l;
  }
  // and the second row behind it, each stack in the gap between two of the first's
  const back = [];
  for (let k = 0; k + 1 < wall.length; k++) {
    const a = wall[k], b = wall[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    back.push([(a[0] + b[0]) / 2 - ((b[1] - a[1]) / l) * ROW, (a[1] + b[1]) / 2 + ((b[0] - a[0]) / l) * ROW]);
  }
  // what stops the car: boxes 1.3 m thick, their faces at the first row's and the rest behind both rows
  // (a wall as thin as the tyres lets a car through: rummukurv.js)
  const solids = [];
  for (let k = 0; k + 1 < wall.length; k += 6) {
    const a = wall[k], b = wall[Math.min(wall.length - 1, k + 6)], len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
    solids.push({ x: (a[0] + b[0]) / 2 - uz * 0.33, z: (a[1] + b[1]) / 2 + ux * 0.33, yaw: Math.atan2(-uz, ux), hx: len / 2 + 0.3, hz: 0.65 });
  }
  world.addSolids(solids);

  const group = still(new THREE.Group());
  scene.add(group);
  const mid = wall[wall.length >> 1];
  let built = false, mesh = null;
  return {
    wall,
    back,
    info: () => ({ stacks: wall.length + back.length, built: !!mesh }),
    update(car) {
      if (built || !car || Math.hypot(car.x - mid[0], car.z - mid[1]) > 330 || !world.ready(mid[0], mid[1])) return;
      built = true;
      jobs.add(function* merivaljaTyres() {
        const all = [...wall, ...back];
        const im = new THREE.InstancedMesh(tyreStack(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), all.length);
        const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
        let seed = 29;
        const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
        all.forEach(([x, z], k) => {
          p.set(x + (rnd() - 0.5) * 0.05, world.heightAt(x, z) - 0.02, z + (rnd() - 0.5) * 0.05);
          q.setFromAxisAngle(up, rnd() * 6.283);
          s.set(1, rnd() < 0.1 ? 0.8 : 1, 1);
          im.setMatrixAt(k, m.compose(p, q, s));
        });
        im.instanceMatrix.needsUpdate = true;
        // red and white in turn along each row, the rows out of step
        all.forEach((_, k) => im.setColorAt(k, (k < wall.length ? k : k - wall.length + 1) % 2 ? RED : WHITE));
        im.instanceColor.needsUpdate = true;
        im.computeBoundingSphere();
        im.castShadow = true;
        im.matrixAutoUpdate = false;
        yield;
        group.add(im);
        mesh = im;
      }, 'merivalja tyres');
    },
  };
}
