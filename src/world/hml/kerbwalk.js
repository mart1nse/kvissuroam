// Raised sidewalks in Hämeenlinna, the pilot block (Martin, 21 Dec 2026: "Do you have info on kerbs and sidewalks? All
// the area between houses is flat"; ChatGPT's plan of 22 Dec, agents/from-chatgpt.md: real visible height between the
// street and the walk, look only, a Palokunnankatu block with a zebra, a driveway and a corner first, then compare).
// One block of Palokunnankatu (house numbers 7 to 14, between the two cross streets): on each side a granite kerb some
// 9 cm over the carriageway's edge and the walk behind it at that height, falling 1.5 % towards the gutter, its back
// edge going down into the ground (no floating slab). It comes down to the street's own level at the corner's crossings
// (the zebras across the cross streets) and to a 3 cm lip at a courtyard's driveway, each over a smooth run.
// LOOK ONLY: nothing of it reaches the ground's heights, the surfaces or the car (`?kerbwalk=0` without).
import * as THREE from 'three';
import { grainy, metreUV } from '../grain.js';
import { still } from '../../still.js';

export const KERBWALK = !(typeof location !== 'undefined' && /[?&]kerbwalk=0/.test(location.search));

const H = 0.12;          // the kerb's exposed granite (12 cm: Martin's street pictures of 22 Dec 2026 show it about so)
const CAP = 0.15;        // the kerb stone's top, then the walk
const BEVEL = 0.012;
// the carriageway's middle line (Digiroad's link, as the bake drew the street, 6 m wide) and the walks along it
const BLOCKS = [{
  name: 'Palokunnankatu 7-14',
  line: [[2662.9, 1004.4], [2732.9, 977.1], [2785.9, 957.9]],
  hw: 3.0,
  // [side (+1 to the line's right in the map's x and z: south here, -1 north), from, to (m along the line), walk width]
  walks: [[1, 9.5, 124.0, 3.4], [-1, 9.5, 124.0, 3.4]],
  // where the walk comes down: [side, from, to, lip (m over the street), run (m of the smooth fall each side)]
  cuts: [
    [1, -50, 9.5, 0, 1.8], [-1, -50, 9.5, 0, 1.8],            // the corner by the zebras (west)
    [1, 124.0, 200, 0, 1.8], [-1, 124.0, 200, 0, 1.8],        // the corner at the east end
    [-1, 75.0, 79.0, 0.03, 1.5],                              // the courtyard's driveway on the north side
  ],
}];

function lipAt(s, side, cuts) {
  let h = H;
  for (const [cs, a, b, lip, run] of cuts) {
    if (cs !== side) continue;
    const d = Math.max(a - s, s - b, 0), t = Math.min(1, d / Math.max(run, 0.01));
    h = Math.min(h, lip + (H - lip) * t * t * (3 - 2 * t));
  }
  return h;
}

// points along a polyline every `step` m (and at its corners): [x, z, tx, tz, s]
function along(line, from, to, step, extra = []) {
  const out = [], segs = [];
  let L = 0;
  for (let i = 1; i < line.length; i++) {
    const [ax, az] = line[i - 1], [bx, bz] = line[i], l = Math.hypot(bx - ax, bz - az);
    segs.push([ax, az, (bx - ax) / l, (bz - az) / l, L, l]); L += l;
  }
  const at = (s) => {
    let g = segs[segs.length - 1];
    for (const q of segs) if (s <= q[4] + q[5]) { g = q; break; }
    const u = s - g[4];
    return [g[0] + g[2] * u, g[1] + g[3] * u, g[2], g[3], s];
  };
  const ss = new Set();
  for (let s = from; s < to; s += step) ss.add(+s.toFixed(3));
  ss.add(to);
  for (const q of segs) if (q[4] > from && q[4] < to) ss.add(q[4]);
  for (const s of extra) if (s > from && s < to) ss.add(+s.toFixed(3));
  for (const s of [...ss].sort((a, b) => a - b)) out.push(at(s));
  return out;
}

function walkGeometry(world, B, [side, from, to, W]) {
  // the cut points each get rows of their own so the falls are smooth
  const pos = [], col = [], idx = [];
  const stone = [0.66, 0.66, 0.69], walk = [0.44, 0.435, 0.44], dark = [0.3, 0.3, 0.31];
  // (rows of their own at each cut's ends and where its falls end, so a lip is reached and flat where it should be)
  const keys = B.cuts.filter((c) => c[0] === side).flatMap(([, a, b, , run]) => [a - run, a, b, b + run]);
  const rows = along(B.line, from, to, 0.75, keys);
  // a cross-section: [offset from the line, height over the kerb's datum or 'g' for under the ground there, colour]
  const NC = 7;
  for (const [x, z, tx, tz, s] of rows) {
    const nx = -tz * side, nz = tx * side;            // out from the carriageway
    const h = lipAt(s, side, B.cuts), y0 = world.heightAt(x + nx * B.hw, z + nz * B.hw);
    const top = h, back = h + 0.015 * W;
    const yb = world.heightAt(x + nx * (B.hw + W), z + nz * (B.hw + W));
    const sec = [
      [B.hw, -0.06, dark],
      [B.hw, Math.max(0, top - BEVEL), stone],
      [B.hw + Math.min(BEVEL, top), top, stone],
      [B.hw + CAP, top + 0.0015 * CAP, stone],
      [B.hw + CAP, top + 0.0015 * CAP, walk],
      [B.hw + W, back, walk],
      [B.hw + W + 0.35, Math.min(back - 0.25, yb - y0 - 0.12), walk],
    ];
    for (const [o, dy, c] of sec) {
      pos.push(x + nx * o, y0 + dy, z + nz * o);
      col.push(...c);
    }
  }
  for (let r = 0; r + 1 < rows.length; r++) {
    for (let k = 0; k + 1 < NC; k++) {
      if (k === 3) continue;                           // (the stone's and the walk's colours meet at one place)
      const a = r * NC + k, b = a + 1, c = a + NC, d = c + 1;
      // (wound so the tops face up and the kerb's face looks at the street, on both sides: ChatGPT's replay of #2285, 22 Dec
      // 2026, found every top facing down, so the walk was drawn from below only)
      if (side < 0) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
    }
  }
  let g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g = g.toNonIndexed();                                // hard edges: the kerb's face, its bevel and the top apart
  g.computeVertexNormals();
  return g;
}

// The pilot's walks, built once when the car comes within 450 m of the block and its ground is in.
export function createKerbWalks(scene, world, { shadows = true } = {}) {
  const done = new Set();
  let mat = null;
  return {
    update(car) {
      if (!KERBWALK || !car) return;
      for (const B of BLOCKS) {
        const [x, z] = B.line[1];
        if (done.has(B.name) || Math.hypot(car.x - x, car.z - z) > 450 || !B.line.every(([px, pz]) => world.ready(px, pz))) continue;
        done.add(B.name);
        mat ||= grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete');
        const group = still(new THREE.Group());
        group.name = `hml kerb walks ${B.name}`;
        for (const w of B.walks) {
          const geo = metreUV(walkGeometry(world, B, w), 'concrete');
          const m = new THREE.Mesh(geo, mat);
          m.name = 'hml raised walk';
          m.castShadow = shadows; m.receiveShadow = shadows;
          group.add(m);
        }
        scene.add(group);
      }
    },
  };
}
