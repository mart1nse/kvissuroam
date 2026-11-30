// A wall of tyre stacks on the outside of the way into Merivälja tee (Martin, 29 Nov 2026, a blue line on the air photo
// along the median between Merivälja's two carriageways, from its nose by the Kloostrimetsa crossing to about level
// with Pääsukese Pagar: "add a tire wall to the outside of the entrance to merivälja and make being on the outside
// line illegal"; that evening "extend the tire barrier by 100m", to the median's end at the Jõesuu tee crossing).
// The lap comes out of the left turn onto the inner carriageway and runs wide towards the median; the stacks stand on
// the median's edge, 0.45 m past the road's right edge (the glowing edge), so the carriageway stays whole, from 30 m
// past the median's nose; before that they lean out into the median and their start swings out across it into the
// outer carriageway (START, WIDER: Martin 30 Nov 2026). Solid: a car stops on them as on the Rummu and Raiduri
// walls. The rule for the outer carriageway (5 seconds, all the way to the Rummu corner) is in src/race/piritacuts.js,
// shared with the server.
//
// Built as the car comes near, in one step of the work queue: one instanced mesh of the Rummu wall's stack.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyreStack, paintStacks } from './rummukurv.js';

const I0 = 2203.5, I1 = 2270.5;        // lap points: the median's nose, and its other end at the Jõesuu tee crossing
const OUT = 0.45;                      // metres past the road's right edge: the stacks' middles (a stack is 0.62 m across)
const GAP = 0.66;                      // between stacks
// the start (Martin 30 Nov 2026, a yellow line on a picture from above): no stacks on the median's nose any more; the
// wall begins 9 m past it, 6.5 m out (over the median and well into the outer carriageway's first lane), comes back
// across in a straight diagonal to 1.6 m out 2 m further on, and bends onto the median's edge 14.5 m past the nose
const START = [[9, 6.5], [11, 1.6]], JOIN = [12, 14.5];    // [d, o] of the start and the bend; the bend's corner d and where it joins
// (a second line that evening, cyan: the start, the bend and the first 15 m after it further out into the median, back
// on the edge 30 m past the nose; metres added to o at d metres past the nose)
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const WIDER = (d) => (d <= 11 ? 1.6 + (11 - d) * 0.15 : d <= 14.5 ? 1.6 - ((d - 11) / 3.5) * 0.4 : 1.2 * (1 - smooth((d - 14.5) / 15.5)));

// lap: { at(s, o), SS } of pirita.js; L: its lay() (road widths)
export function createMerivaljaTyres(scene, world, lap, L) {
  const { at, SS } = lap;
  const sAt = (i) => SS[Math.floor(i)] + (SS[Math.floor(i) + 1] - SS[Math.floor(i)]) * (i - Math.floor(i));
  const s0 = sAt(I0), s1 = sAt(I1);
  // the wall's line as [metres past the nose, metres out past OUT]: the start across the median and into the outer
  // carriageway's first lane, a rounded bend onto the median's edge, then along it to the far end
  const line = [], [[d0, o0], [d1, o1]] = START, [dc, dj] = JOIN;
  line.push([d0, o0], [d1, o1]);
  for (let t = 0.1; t < 1; t += 0.1) { const u = 1 - t; line.push([u * u * d1 + 2 * u * t * dc + t * t * dj, u * u * o1]); }
  for (let d = dj; d <= s1 - s0 + 0.01; d += 0.5) line.push([d, 0]);
  const pts = line.map(([d, o]) => { const s = s0 + d, p = at(s, L.W[at(s)[4]] / 2 + OUT + o + WIDER(d)); return [p[0], p[1]]; });
  // a stack every GAP metres along that line (its start crosses the median, so not along the lap's)
  const wall = [pts[0]];
  for (let j = 1, need = GAP; j < pts.length; j++) {
    const a = pts[j - 1], b = pts[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    while (need <= l) { const f = need / (l || 1); wall.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]); need += GAP; }
    need -= l;
  }
  // what stops the car: boxes half a metre thick, their faces at the tyres' and the rest behind them in the median
  // (a wall as thin as the tyres lets a car through: rummukurv.js)
  const solids = [];
  for (let k = 0; k + 1 < wall.length; k += 6) {
    const a = wall[k], b = wall[Math.min(wall.length - 1, k + 6)], len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
    solids.push({ x: (a[0] + b[0]) / 2 - uz * 0.2, z: (a[1] + b[1]) / 2 + ux * 0.2, yaw: Math.atan2(-uz, ux), hx: len / 2 + 0.3, hz: 0.52 });
  }
  world.addSolids(solids);

  const group = still(new THREE.Group());
  scene.add(group);
  const mid = wall[wall.length >> 1];
  let built = false, mesh = null;
  return {
    wall,
    info: () => ({ stacks: wall.length, built: !!mesh }),
    update(car) {
      if (built || !car || Math.hypot(car.x - mid[0], car.z - mid[1]) > 330 || !world.ready(mid[0], mid[1])) return;
      built = true;
      jobs.add(function* merivaljaTyres() {
        const im = new THREE.InstancedMesh(tyreStack(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), wall.length);
        const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
        let seed = 29;
        const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
        wall.forEach(([x, z], k) => {
          p.set(x + (rnd() - 0.5) * 0.05, world.heightAt(x, z) - 0.02, z + (rnd() - 0.5) * 0.05);
          q.setFromAxisAngle(up, rnd() * 6.283);
          s.set(1, rnd() < 0.1 ? 0.8 : 1, 1);
          im.setMatrixAt(k, m.compose(p, q, s));
        });
        im.instanceMatrix.needsUpdate = true;
        paintStacks(im);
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
