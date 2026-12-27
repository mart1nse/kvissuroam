// A wall of tyre stacks on the outside of the way into Merivälja tee (Martin, 29 Nov 2026, a blue line on the air photo
// along the median between Merivälja's two carriageways, from its nose by the Kloostrimetsa crossing to about level
// with Pääsukese Pagar: "add a tire wall to the outside of the entrance to merivälja and make being on the outside
// line illegal"; that evening "extend the tire barrier by 100m", to the median's end at the Jõesuu tee crossing).
// The lap comes out of the left turn onto the inner carriageway and runs wide towards the median; the stacks stand on
// the median's edge, 0.45 m past the road's right edge (the glowing edge), so the carriageway stays whole, from 31 m
// past the median's nose; before that the wall curves out across the median and the outer carriageway to its far kerb
// (YELLOW). Red and white (Martin 30 Nov 2026). Deeper at the start (Martin 1 Dec 2026: "Add 4 deep in first 50 m, then
// 3 deep upto first 100m which allows also for more deforming play"), two rows after that. The stacks give when a car
// goes in (src/cars/tyrewall.js, tyredraw.js) and a hard back behind the last row stops it. The rule for the outer
// carriageway (5 seconds, all the way to the Rummu corner, and not on the near side of the wall's start) is in
// src/race/piritacuts.js, shared with the server: along the wall's deep part its line is the wall's hard back
// (MERI_WALL), so a car in the tyres pays nothing and one round the wall's end does.
//
// Built as the car comes near, in one step of the work queue: one instanced mesh of the Rummu wall's stack.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { roadSideOf, RED, WHITE } from './tyrewear.js';
import { wallRows, wallBack, givingWall, looseTyres, fineStacks, backBoards } from './tyredraw.js';
import { FINE_NEAR, FINE_STACKS, lapShapes } from './lapshapes.js';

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
// how many rows deep, by metres along the wall from its start
export const MERI_DEEP_AT = (m) => (m < 50 ? 4 : m < 100 ? 3 : 2);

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
  // the rows behind it, and its hard back
  const along = [0];
  for (let k = 1; k < wall.length; k++) along.push(along[k - 1] + Math.hypot(wall[k][0] - wall[k - 1][0], wall[k][1] - wall[k - 1][1]));
  const backOf = (k) => { const [x, z] = roadSideOf(wall, k, 1); return [-x, -z]; };
  const { stacks, depth } = wallRows(wall, backOf, (k) => MERI_DEEP_AT(along[k]));
  world.addSolids(wallBack(wall, backOf, depth));
  // which stacks are of four tyres (one in ten), the same every time
  let seed0 = 29;
  for (const st of stacks) st.short = ((seed0 = (seed0 * 1103515245 + 12345) >>> 0) / 4294967296) < 0.1;
  const giving = givingWall(world, stacks, 'merivalja tyres');
  const back = stacks.filter((st) => st.row > 0).map((st) => [st.x, st.z]);

  const group = still(new THREE.Group());
  scene.add(group);
  const mid = wall[wall.length >> 1];
  let built = false, mesh = null;
  return {
    wall,
    back,
    info: () => ({ stacks: stacks.length, built: !!mesh }),
    W: giving.W, depth, along,
    update(car) {
      if (built || !car || Math.hypot(car.x - mid[0], car.z - mid[1]) > 330 || !world.ready(mid[0], mid[1])) return;
      built = true;
      jobs.add(function* merivaljaTyres() {
        const shapes = yield* lapShapes();
        let seed = 31;
        const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
        // red and white in turn along each row, the rows out of step; the rows behind are hit far less (the first takes it)
        const im = giving.mesh(stacks.map((st) => ({
          x: st.x + (rnd() - 0.5) * 0.05, z: st.z + (rnd() - 0.5) * 0.05, y: world.heightAt(st.x, st.z) - 0.02, yaw: rnd() * 6.283, short: st.short,
          road: roadSideOf(wall, st.k, 1), colour: (st.k + st.row) % 2 ? RED : WHITE, hit: st.row ? 0.25 / st.row : 1,
        })), 29);
        looseTyres(scene); fineStacks(scene, shapes?.tyres, FINE_STACKS, FINE_NEAR);
        yield;
        group.add(im);
        // the boarding behind it, where the car stops (Martin 1 Dec 2026)
        const boards = backBoards(wall, backOf, depth, (x, z) => world.heightAt(x, z));
        if (boards) group.add(boards);
        mesh = im;
      }, 'merivalja tyres');
    },
  };
}
