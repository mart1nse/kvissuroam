// Neon lamp posts round the Rapla kart track (Martin, 14 Dec 2026: "perhaps add some neony lamp posts in some places
// around the track, so it would enhance the mirroring from the car's roof. currently if i drive under the start line,
// there is just the exactly nice effect").
//
// A slim dark post with an arm reaching towards the track and a level tube of light under the arm (the tube down the
// post went on 15 Dec), with strings of bulbs from one tube to the next (kartLamps below). Pastel pink and cyan
// in turn, unlit colour that the picture's finish lets glow and the cars' paint and the damp tarmac mirror. No light
// of its own falls from them (a light each would be a cost in every surface's program). Made once with the track's
// dressing; a spot is on the inside of a bend and in turn along the straights, 3.6 m clear of the tarmac, never
// within reach of another stretch of the track or of the gravel loop.
// `?lamps=0` (or `?rich=0`) is the track without.
import * as THREE from 'three';
import { RAPLA_LAP } from '../../race/circuit.js';
import SM from '../../race/raplasm.json';
import { addRay, rayMesh } from '../lightrays.js';
import { ledMat } from '../../fogblack.js';
import { RICH_LOOK } from '../../city.js';

// rays of each tube's light down through the haze (Martin, 15 Dec 2026: "street lamps and other lamps. perhaps make the
// more directional so that light up as a gradient to more far away as a ray of light, like sun shafts?"; `?lamprays=0`)
const RAYS = RICH_LOOK && (typeof location === 'undefined' || !/[?&]lamprays=0/.test(location.search));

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

// (the wires between the lights: gone since the evening of 15 Dec, Martin: "also you can remove the wires/cables/ropes";
// `?catenary=1` hangs them again)
const CATENARY = typeof location !== 'undefined' && /[?&]catenary=1/.test(location.search);
const GAP = 2.4, REACH = 95;     // m a piece of a wire is long; no wire between lights further apart than this

// the lights, into `group`, over the ground `h` gives: a level tube of neon over the track's edge at each spot
// (Martin, 15 Dec 2026: "the current lights, remove the vertical parts and leave only the horizontal lighty parts and
// then perhaps catenary", and an hour on "actually the posts can remain, just do not add vertical lamps": the tube
// down each post is gone, the post and its arm stand), and from each to the next a
// thin wire that sags between them as a hung chain does, crossing the track where the lights change sides (it
// carried a string of small bulbs for an hour; he: "you can remove the lights on the wire"), and by the evening the wire
// went too (`?catenary=1` brings it back). Two pieces of copies for all of it (the posts and arms; the tubes). The box
// of soft light round each tube went that evening as well (he: "with this new hazy look, the led lights ... have a bit
// of a background to them"): a box drawn over the haze showed as a pale block, and the finish's glow gives the tube
// its light.
// `avoid(x, z)`: no string passes there (the gravel loop's bridge and jumps).
export function kartLamps(group, h, { shadows = true, shine = false, lamps = LAMPS, avoid = lamps === LAMPS ? (x, z) => SM.pts.some((q) => Math.hypot(q[0] - x, q[1] - z) < 7) : () => false } = {}) {
  const LAMPS = lamps;
  if (!LAMPS.length) return;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), dir = new THREE.Vector3();
  const COL = [new THREE.Color(0xff5fd2), new THREE.Color(0x5fe2ff)], WIRE = new THREE.Color(0x17131f);
  // each tube's middle, 1.5 m over the tarmac from its edge
  const at = LAMPS.map(([x, z, tx, tz]) => [x + tx * ARM * 0.56, h(x, z) + H + 0.2, z + tz * ARM * 0.56]);
  // the strings: [from, to, bulbs] between neighbours near enough, round the lap
  const strings = [];
  if (CATENARY) for (let i = 0; i < at.length; i++) {
    const a = at[i], b = at[(i + 1) % at.length], len = Math.hypot(b[0] - a[0], b[2] - a[2]);
    if (at.length < 2 || len > REACH || len < 8) continue;
    const n = Math.round(len / GAP);
    let ok = true;
    for (let k = 1; k < n && ok; k++) ok = !avoid(a[0] + (b[0] - a[0]) * k / n, a[2] + (b[2] - a[2]) * k / n);
    if (ok) strings.push([a, b, n, len]);
  }
  const hung = strings.reduce((t, st) => t + st[2], 0);
  const tube = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), ledMat(new THREE.MeshBasicMaterial({ toneMapped: false })), LAMPS.length + hung);
  let nt = 0;
  LAMPS.forEach(([, , tx, tz, c], i) => {
    dir.set(tx, 0, tz);
    q.setFromUnitVectors(up, dir);
    v.fromArray(at[i]);
    tube.setMatrixAt(nt, m.compose(v, q, s.set(0.22, ARM * 0.8, 0.14))); tube.setColorAt(nt++, COL[c]);
  });
  // the posts and their arms (painted steel that takes the sky and its own tube's colour)
  const post = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.06, 0.1, 1, 6), shine ? new THREE.MeshStandardMaterial({ color: 0x3a3346, roughness: 0.32, metalness: 0.75, envMapIntensity: 1.5 }) : new THREE.MeshLambertMaterial({ color: 0x2b2536 }), LAMPS.length * 2);
  LAMPS.forEach(([x, z, tx, tz], i) => {
    const y = h(x, z);
    post.setMatrixAt(i * 2, m.compose(v.set(x, y + H / 2, z), q.identity(), s.set(1, H, 1)));
    dir.set(tx * ARM, 0.4, tz * ARM);
    const len = dir.length();
    q.setFromUnitVectors(up, dir.clone().normalize());
    post.setMatrixAt(i * 2 + 1, m.compose(v.set(x + dir.x / 2, y + H - 0.05 + dir.y / 2, z + dir.z / 2), q, s.set(0.7, len, 0.7)));
  });
  post.instanceMatrix.needsUpdate = true; post.matrixAutoUpdate = false; post.computeBoundingSphere(); post.computeBoundingBox(); post.name = 'kart lamp posts'; post.castShadow = shadows;
  group.add(post);
  const p0 = new THREE.Vector3(), p1 = new THREE.Vector3();
  strings.forEach(([a, b, n, len]) => {
    const sag = Math.min(2.5, len * 0.05);       // (its lowest point 4.1 m up: a bus is 3.3)
    const pt = (k, o) => { const t = k / n; return o.set(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t); };
    for (let k = 0; k < n; k++) {
      pt(k, p0); pt(k + 1, p1);
      dir.subVectors(p1, p0);
      const l = dir.length();
      q.setFromUnitVectors(up, dir.normalize());
      tube.setMatrixAt(nt, m.compose(v.addVectors(p0, p1).multiplyScalar(0.5), q, s.set(0.025, l, 0.025))); tube.setColorAt(nt++, WIRE);
    }
  });
  tube.instanceMatrix.needsUpdate = true; tube.instanceColor.needsUpdate = true; tube.matrixAutoUpdate = false; tube.computeBoundingSphere(); tube.computeBoundingBox(); group.add(tube);
  tube.name = 'kart lamp tubes';
  if (RAYS) {
    const arr = [];
    LAMPS.forEach(([x, z, , , c], i) => {
      const k = COL[c];
      // (pastel: the tube's colour towards white, the ray from its underside to the ground)
      addRay(arr, at[i][0], at[i][1] - 0.1, at[i][2], at[i][1] - 0.1 - h(at[i][0], at[i][2]), { halo: false, w: 1.3, r: 0.55 + 0.45 * k.r, g: 0.55 + 0.45 * k.g, b: 0.55 + 0.45 * k.b, k: 0.6 });   // (he, 16 Dec: "you can reduce the light rays effect in the kart track": 1.2 before, and all rays halved since)
    });
    group.add(rayMesh(arr, 'kart lamp rays'));
  }
}
