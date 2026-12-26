// The trees by the Pirita-Kose lap padded for the race, as in the mid 2000s (Martin, 28 Nov 2026, with an onboard lap of
// the 2005 Pirita race: "the trees have white bags for protection up to 3m of the tree"). In the video every tree within
// a few metres of the road's edge stands in sacks of straw: two (sometimes three) white or pale cream sacks stacked round
// the trunk, each tied round its middle with string, from the ground to 1.7 to 2.6 m. On Rummu tee towards the start a
// few are in yellow sacks. Built with each square's trees (scenery.js), one instanced mesh per square: no extra build.
import * as THREE from 'three';
import { lapBeside } from './lapnear.js';
import { bagGeometry, bagWaits } from '../treebagshape.js';
import LAP from '../../race/pirita.json';

const REACH = 4.5;                    // a tree this near the road's edge (m, from the trunk) gets its sacks
const P = LAP.pts;
// Rummu tee from the corner to Kose tee: the yellow sacks (lap points 2580 to the end and 0 to 75)
const RUMMU = (() => {
  const near = (x, z) => {
    let b = Infinity, bi = 0;
    for (let i = 0; i < P.length; i += 4) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < b) { b = d; bi = i; } }
    return bi;
  };
  return (x, z) => { const i = near(x, z); return i >= 2580 || i < 75; };
})();

// the lap's box, 30 m out: most squares of the city have no tree in it, and are passed over at once
const BOX = P.reduce((b, [x, z]) => [Math.min(b[0], x - 30), Math.min(b[1], z - 30), Math.max(b[2], x + 30), Math.max(b[3], z + 30)], [Infinity, Infinity, -Infinity, -Infinity]);
const inBox = (x, z) => x > BOX[0] && x < BOX[2] && z > BOX[1] && z < BOX[3];

let geo = null, mat = null;
// a unit stack (radius 1 at the sacks' bellies, height 1) of two long sacks, one on the other, each rounded at its ends
// and tied round its middle with a string (Martin, 29 Nov 2026: "2 longer sacks set on top of each other, rather than 4
// low stacks"; the ties no longer pinch the sack in). Ten sides, so the stack can sit close round the stem.
const SIDES = 10, SEAM = 0.93;
function stackGeometry() {
  const prof = [[0.0, 0.0], [0.88, 0.0], [0.97, 0.04], [1.0, 0.1], [1.0, 0.235], [0.985, 0.25], [1.0, 0.265], [1.0, 0.4],
    [0.97, 0.47], [SEAM, 0.5], [0.97, 0.53], [1.0, 0.6], [1.0, 0.735], [0.985, 0.75], [1.0, 0.765], [1.0, 0.9], [0.96, 0.96],
    [0.8, 1.0], [0.5, 1.0]];
  const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), SIDES);
  g.computeVertexNormals();
  // the strings and the sacks' shading: a thin line at a tie, darker where one sack sits on the other
  const pos = g.attributes.position, col = new Float32Array(pos.count * 3);
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i), r = Math.hypot(pos.getX(i), pos.getZ(i));
    let v = 1;
    if (Math.abs(y - 0.25) < 0.005 || Math.abs(y - 0.75) < 0.005) v = 0.86;        // the string round each sack's middle
    else if (Math.abs(y - 0.5) < 0.005) v = 0.72;                                   // the seam between the sacks
    else if (r < 0.95) v = 0.88;
    col[i * 3] = v; col[i * 3 + 1] = v * (v < 0.875 ? 0.93 : 1); col[i * 3 + 2] = v * (v < 0.875 ? 0.85 : 1);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  return g;
}

// Where the stem stands inside a stack `tall` m high, on a tree `h` m tall and `crown` m wide turned by `turn`:
// [x, z, radius] of the stack's middle and of the smallest round that holds the stem from foot to top (m, from the
// tree's root). The close trees lean (realtrees.js: a pine's foot already stands 0.13 m off its root per 8 m of crown),
// and their stems are thicker than the old rule guessed: sacks round the root alone were swallowed by the bark on one
// side, or wholly on a broad tree (Martin, 29 Nov 2026: "the tree trunk guards disappear some times, perhaps when the
// tree is tilted").
const SAMPLES = 6, FOOT = 0.25;
function stemInStack(stem, h, crown, turn, tall) {
  const xs = [], zs = [], rs = [];
  const cs = Math.cos(turn), sn = Math.sin(turn);
  for (let k = 0; k <= SAMPLES; k++) {
    // (from a hand above the ground: the stem's flared foot may touch the sacks' bottom, where the ground hides it)
    const y = (FOOT + (k / SAMPLES) * (tall - FOOT)) / h;
    let j = 1;
    while (j < stem.length - 1 && stem[j][1] < y) j++;
    const a = stem[j - 1], b = stem[j], t = Math.min(1, Math.max(0, (y - a[1]) / ((b[1] - a[1]) || 1)));
    const lx = (a[0] + (b[0] - a[0]) * t) * crown, lz = (a[2] + (b[2] - a[2]) * t) * crown;
    // (turned as the tree's instance is: about the up axis)
    xs.push(lx * cs + lz * sn); zs.push(-lx * sn + lz * cs); rs.push((a[3] + (b[3] - a[3]) * t) * crown);
  }
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cz = (Math.min(...zs) + Math.max(...zs)) / 2;
  let reach = 0;
  for (let k = 0; k <= SAMPLES; k++) reach = Math.max(reach, Math.hypot(xs[k] - cx, zs[k] - cz) + rs[k]);
  return [cx, cz, reach];
}
// The stack's narrowest round inside (the seam between the sacks, on ten flat sides) over the stem's widest, with a
// little straw between
const INSIDE = SEAM * Math.cos(Math.PI / SIDES), STRAW = 0.025;

// rec: the square's trees [x, y, z, height, crown, kind] * n; keep(i): whether tree i is drawn; stemOf(i): the line
// of the stem tree i is drawn with (realtrees.js), or null; turn: each tree's turn. Returns a mesh or null.
export function treeBags(rec, n, keep, stemOf = () => null, turn = null) {
  const list = [];
  for (let i = 0; i < n; i++) {
    if (!inBox(rec[i * 6], rec[i * 6 + 2]) || !keep(i)) continue;
    const by = lapBeside(rec[i * 6], rec[i * 6 + 2]);
    if (by && by[0] < REACH && by[0] > -1) list.push(i);
  }
  if (!list.length) return null;
  if (!geo) { geo = stackGeometry(); mat = new THREE.MeshLambertMaterial({ vertexColors: true }); }
  const im = new THREE.InstancedMesh(bagGeometry() || geo, mat, list.length);
  bagWaits(im);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const c = new THREE.Color();
  list.forEach((i, k) => {
    const x = rec[i * 6], z = rec[i * 6 + 2], tree = rec[i * 6 + 3], crown = rec[i * 6 + 4];
    const h = Math.abs(Math.sin(x * 3.17 + z * 5.71) * 9631.7) % 1, h2 = Math.abs(Math.sin(x * 7.3 + z * 1.9) * 4177.3) % 1;
    const tall = h < 0.25 ? 2.15 + h2 * 0.15 : 1.7 + h2 * 0.4;          // (the tall ones a little lower, 29 Nov)
    // round the stem as it is drawn, or (no close tree) as a pine's is about at two metres: 0.3 x its crown / 8
    let r = Math.min(0.52, Math.max(0.3, 0.3 * crown / 8 + 0.13)), ox = 0, oz = 0;
    const stem = stemOf(i);
    if (stem && tree > 0) {
      const [cx, cz, reach] = stemInStack(stem, tree, crown, turn ? turn[i] : 0, tall);
      ox = cx; oz = cz;
      r = Math.min(1.3, Math.max(0.25, (reach + STRAW) / INSIDE));
    }
    p.set(x + ox, rec[i * 6 + 1] - 0.2, z + oz);
    q.setFromAxisAngle(up, h * 6.28);
    s.set(r, tall, r);
    im.setMatrixAt(k, m.compose(p, q, s));
    // white, pale cream or (on Rummu tee, one in three) yellow
    if (h2 < 0.33 && RUMMU(x, z)) c.setRGB(0.95, 0.78, 0.22);
    else if (h2 > 0.7) c.setRGB(0.9, 0.86, 0.74);
    else c.setRGB(0.93, 0.92, 0.9);
    im.setColorAt(k, c);
  });
  im.instanceMatrix.needsUpdate = true;
  im.computeBoundingSphere();
  im.matrixAutoUpdate = false;
  im.castShadow = false;
  return im;
}
