// Neon lamp posts round the Rapla kart track (Martin, 14 Dec 2026: "perhaps add some neony lamp posts in some places
// around the track, so it would enhance the mirroring from the car's roof. currently if i drive under the start line,
// there is just the exactly nice effect").
//
// A slim dark post with an arm reaching towards the track, a tube of light along the arm and one down the post's top:
// pastel pink and cyan in turn, unlit colour that the picture's finish lets glow and the cars' paint and the damp
// tarmac mirror. No light of its own falls from them (a light a post would be a cost in every surface's program).
// Light by these choices: two shapes for all the posts, drawn as copies (three pieces, 72 triangles a post: the post and arm, the tubes, and a soft halo round each tube), made once
// with the track's dressing; the posts stand on the inside of the bends and alternate along the straights, 4 m clear
// of the tarmac, never within reach of another stretch of the track or of the gravel loop.
// `?lamps=0` (or `?rich=0`) is the track without.
import * as THREE from 'three';
import { RAPLA_LAP } from '../../race/circuit.js';
import SM from '../../race/raplasm.json';

const ON = typeof location === 'undefined' || !/[?&](lamps|rich)=0/.test(location.search);
const P = RAPLA_LAP.pts, N = P.length;
const HW = Array.isArray(RAPLA_LAP.hw) ? RAPLA_LAP.hw : P.map(() => RAPLA_LAP.hw);
const OUT = 3.6, H = 6.4, ARM = 5;       // (the arm's end hangs a metre and a half over the tarmac, 6.9 m up: twice a bus)
const STEP = 30;                // lap points between posts (about 60 m)
// (lap points whose post would stand in the pit lane, the paddock or on a run-off: looked at from above, by hand)
const SKIP = new Set([]);

// [x, z, the way to the track (x, z), 0 pink / 1 cyan] along a lap of points P and half widths HW: every `step` lap
// points, inside the bend or in turn along a straight, `out` m clear of the tarmac, where `clear(x, z, i)` lets it stand
// (the Audru circuit's trial of the richer look takes the same posts round its own lap, src/world/prn/audru.js)
export function lampSpots(P, HW, { step = STEP, out = OUT, from = STEP, to = P.length - 20, clear = () => true } = {}) {
  const N = P.length, spots = [];
  let k = 0;
  for (let i = from; i < to; i += step) {
    if (SKIP.has(i) && P === RAPLA_LAP.pts) continue;
    const a = P[(i - 6 + N) % N], b = P[i], c = P[(i + 6) % N];
    const dx = c[0] - a[0], dz = c[1] - a[1], l = Math.hypot(dx, dz) || 1;
    const nx = -dz / l, nz = dx / l;                                    // the lap's right
    const bend = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);   // over 0: the lap turns right
    const first = Math.abs(bend) > 1.5 ? Math.sign(bend) : (k % 2 ? 1 : -1);
    for (const s of [first, -first]) {
      const x = b[0] + nx * s * (HW[i] + out), z = b[1] + nz * s * (HW[i] + out);
      if (!clear(x, z, i)) continue;
      spots.push([x, z, -nx * s, -nz * s, k++ % 2]);
      break;
    }
  }
  return spots;
}
// (never within reach of another stretch of the lap)
export const clearOfLap = (P, HW, x, z, own, reach = 5) => {
  const N = P.length;
  for (let j = 0; j < N; j++) {
    const d = Math.abs(((j - own + N + N / 2) % N) - N / 2);
    if (d > 12 && Math.hypot(P[j][0] - x, P[j][1] - z) < HW[j] + reach) return false;
  }
  return true;
};
export const LAMPS = ON ? lampSpots(P, HW, { clear: (x, z, i) => clearOfLap(P, HW, x, z, i) && !SM.pts.some((q) => Math.hypot(q[0] - x, q[1] - z) < 8) }) : [];

export const lampSolids = (lamps = LAMPS) => lamps.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.09, hz: 0.09 }));

// the posts, into `group`, standing on the ground `h` gives
export function kartLamps(group, h, { shadows = true, shine = false, lamps = LAMPS } = {}) {
  const LAMPS = lamps;
  if (!LAMPS.length) return;
  const post = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.06, 0.1, 1, 6), shine ? new THREE.MeshStandardMaterial({ color: 0x3a3346, roughness: 0.32, metalness: 0.75, envMapIntensity: 1.5 }) : new THREE.MeshLambertMaterial({ color: 0x2b2536 }), LAMPS.length * 2);   // (painted steel that takes the sky and its own tube's colour)
  const tube = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ toneMapped: false }), LAMPS.length * 2);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3();
  const halo = new THREE.InstancedMesh(tube.geometry, new THREE.MeshBasicMaterial({ toneMapped: false, transparent: true, opacity: 0.22, depthWrite: false, blending: THREE.AdditiveBlending }), LAMPS.length * 2);
  const COL = [new THREE.Color(0xff5fd2), new THREE.Color(0x5fe2ff)];
  LAMPS.forEach(([x, z, tx, tz, c], i) => {
    const y = h(x, z);
    // the post, and its arm rising a little towards the track
    post.setMatrixAt(i * 2, m.compose(v.set(x, y + H / 2, z), q.identity(), s.set(1, H, 1)));
    dir.set(tx * ARM, 0.45, tz * ARM);
    const len = dir.length();
    q.setFromUnitVectors(up, dir.clone().normalize());
    post.setMatrixAt(i * 2 + 1, m.compose(v.set(x + dir.x / 2, y + H - 0.05 + dir.y / 2, z + dir.z / 2), q, s.set(0.7, len, 0.7)));
    // the tube under the arm, and one down the top of the post on the track's side
    v.set(x + dir.x * 0.56, y + H - 0.21 + dir.y * 0.56, z + dir.z * 0.56);
    tube.setMatrixAt(i * 2, m.compose(v, q, s.set(0.22, len * 0.8, 0.14)));
    halo.setMatrixAt(i * 2, m.compose(v, q, s.set(0.6, len * 0.86, 0.5)));
    v.set(x + tx * 0.14, y + H - 1.8, z + tz * 0.14);
    tube.setMatrixAt(i * 2 + 1, m.compose(v, q.identity(), s.set(0.14, 2.6, 0.14)));
    halo.setMatrixAt(i * 2 + 1, m.compose(v, q, s.set(0.45, 2.8, 0.45)));
    for (const im of [tube, halo]) { im.setColorAt(i * 2, COL[c]); im.setColorAt(i * 2 + 1, COL[c]); }
  });
  for (const im of [post, tube, halo]) { im.instanceMatrix.needsUpdate = true; im.matrixAutoUpdate = false; im.computeBoundingSphere(); im.computeBoundingBox(); group.add(im); }
  tube.instanceColor.needsUpdate = true; halo.instanceColor.needsUpdate = true; halo.renderOrder = 2; halo.name = 'kart lamp halos';
  post.name = 'kart lamp posts'; tube.name = 'kart lamp tubes';
  post.castShadow = shadows;
}
