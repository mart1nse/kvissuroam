// The views from the car itself under C (Martin, 14 Dec 2026: "more camera angles to be toggled under C. first is the
// current one, then a closer follow angle than the current one, then bonnet? and then front of car without other things
// visible"): BONNET, an eye just over the bonnet in front of the windscreen, the bonnet in the bottom of the picture; and
// BUMPER, an eye low in front of the nose, nothing of the car seen.
//
// Where those eyes are comes from the car's own shape, so every car has them without a line in its spec: the model's
// triangles cut by three planes down its middle give the height of the body every 5 cm from nose to tail (the profile;
// a box's top has vertices only at its corners, so the vertices alone would not do), and the foot of the windscreen is
// where the body first climbs a third of the way from the bonnet to the roof. A car with no bonnet to speak of (the
// bus: a flat front) looks out from high in front of its windscreen instead. The profile is read once a model (a
// scanned body arriving changes it, and it is read again then) in the work queue, a few milliseconds a step; until it
// is there the chase camera stands in. Nothing is worked out per frame but the pose.

import * as THREE from 'three';
import { jobs } from './jobs.js';

const BIN = 0.05, PLANES = [-0.25, 0, 0.25];
const inv = new THREE.Matrix4(), mm = new THREE.Matrix4(), v = new THREE.Vector3();

// what the model holds now: meshes and vertices; a change means the body changed (a scan arrived, a part was added)
function shapeKey(group) {
  let n = 0, verts = 0;
  group.traverse((o) => { if (o.isMesh && o.geometry?.attributes?.position) { n++; verts += o.geometry.attributes.position.count; } });
  return `${n}:${verts}`;
}

function shown(o, group) {
  for (let p = o; p && p !== group; p = p.parent) if (!p.visible) return false;
  return true;
}

// the body's height along its length, in the model's own frame (x right, y up from the ground, -z forward)
function* readProfile(group) {
  group.updateMatrixWorld(true);
  inv.copy(group.matrixWorld).invert();
  const meshes = [];
  group.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && o.geometry?.attributes?.position && shown(o, group)) meshes.push(o); });
  const top = new Map();
  let zMin = Infinity, zMax = -Infinity;
  const put = (z, y) => {
    const b = Math.round(z / BIN), h = top.get(b);
    if (h === undefined || y > h) top.set(b, y);
  };
  const cut = [0, 0, 0, 0];
  for (const o of meshes) {
    mm.multiplyMatrices(inv, o.matrixWorld);
    const pos = o.geometry.attributes.position, idx = o.geometry.index, n = pos.count;
    const L = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mm);
      L[i * 3] = v.x; L[i * 3 + 1] = v.y; L[i * 3 + 2] = v.z;
      if (v.y > 0.05) { if (v.z < zMin) zMin = v.z; if (v.z > zMax) zMax = v.z; }
    }
    if (jobs.late()) yield;
    const tris = idx ? idx.count / 3 : n / 3;
    for (let t = 0; t < tris; t++) {
      const a = (idx ? idx.getX(t * 3) : t * 3) * 3, b = (idx ? idx.getX(t * 3 + 1) : t * 3 + 1) * 3, c = (idx ? idx.getX(t * 3 + 2) : t * 3 + 2) * 3;
      const xa = L[a], xb = L[b], xc = L[c];
      const lo = Math.min(xa, xb, xc), hi = Math.max(xa, xb, xc);
      for (const px of PLANES) {
        if (px < lo || px > hi) continue;
        // where this plane cuts the triangle: a segment (z, y) from its edges
        let k = 0;
        for (const [p, q] of [[a, b], [b, c], [c, a]]) {
          const dp = L[p] - px, dq = L[q] - px;
          if ((dp <= 0 && dq >= 0) || (dp >= 0 && dq <= 0)) {
            const f = dp === dq ? 0 : dp / (dp - dq);
            if (k < 4) { cut[k] = L[p + 2] + (L[q + 2] - L[p + 2]) * f; cut[k + 1] = L[p + 1] + (L[q + 1] - L[p + 1]) * f; k += 2; }
          }
        }
        if (k < 4) { if (k === 2) put(cut[0], cut[1]); continue; }
        const z0 = cut[0], y0 = cut[1], z1 = cut[2], y1 = cut[3], dz = z1 - z0, steps = Math.ceil(Math.abs(dz) / BIN);
        for (let s = 0; s <= steps; s++) { const f = steps ? s / steps : 0; put(z0 + dz * f, y0 + (y1 - y0) * f); }
      }
      if ((t & 1023) === 1023 && jobs.late()) yield;
    }
  }
  return { top, zMin, zMax };
}

// the two eyes from a profile, in the model's frame
function eyesOf({ top, zMin, zMax }) {
  const len = zMax - zMin;
  if (!(len > 1)) return null;
  const at = (z) => top.get(Math.round(z / BIN));
  const span = (a, b) => {
    const out = [];
    for (let z = a; z <= b; z += BIN) { const h = at(z); if (h !== undefined) out.push(h); }
    return out.sort((p, q) => p - q);
  };
  const mid = span(zMin + 0.3 * len, zMin + 0.75 * len);
  const roof = mid.length ? mid[Math.floor(mid.length * 0.9)] : 1.4;
  const nose = span(zMin + 0.08 * len, zMin + 0.22 * len);
  const front = nose.length ? nose[nose.length >> 1] : roof * 0.6;
  // the foot of the windscreen: the first place past the nose where the body climbs a third of the way to the roof
  let cowl = null;
  if (roof - front > 0.25) {
    const rise = front + 0.33 * (roof - front);
    for (let z = zMin + 0.1 * len; z < zMin + 0.7 * len; z += BIN) { const h = at(z); if (h !== undefined && h > rise) { cowl = z; break; } }
  }
  const bumperY = Math.min(1, Math.max(0.46, 0.36 * roof));   // (a touch higher than first: Martin, 14 Dec)
  // (the bumper eye 20 cm higher again, Martin 17 Dec: "increase the heigth of the bumper cam, like 20cm perhaps?";
  // the bonnet's flat-front fallback keeps its height from the old figure)
  const bumper = { x: 0, y: bumperY + 0.2, z: zMin - 0.12, dip: 0.02 };
  let bonnet;
  if (cowl !== null && cowl - zMin > 0.45) {
    const z = cowl - 0.12;
    let h = 0;
    for (let q = z - 0.3; q <= z; q += BIN) { const t = at(q); if (t !== undefined && t > h) h = t; }
    bonnet = { x: 0, y: (h || front) + 0.18, z, dip: 0.08 };
  } else bonnet = { x: 0, y: Math.max(bumperY + 0.4, roof - 0.6), z: zMin - 0.08, dip: 0.04 };   // (a flat front)
  return { bonnet, bumper, roof, front, cowl, zMin, zMax };
}

export function createCarCams() {
  let model = null, key = '', eyes = null, checked = -1e9, job = null;
  const local = new THREE.Vector3(), fwd = new THREE.Vector3(), m = new THREE.Matrix4();
  const read = (mdl, k) => {
    job?.cancel();
    model = mdl; key = k; eyes = null;
    const it = function* () { const prof = yield* readProfile(mdl.group); if (model === mdl && key === k) eyes = eyesOf(prof); };
    job = jobs.add(it, 'car eyes');
  };
  return {
    // the eye for `which` ('bonnet' | 'bumper') of this model, placed in the world into pos, the point it looks at into
    // look; false while the car's shape is still being read
    pose(which, mdl, now, pos, look) {
      if (mdl !== model) { checked = now; read(mdl, shapeKey(mdl.group)); }
      else if (now - checked > 1) { checked = now; const k = shapeKey(mdl.group); if (k !== key) read(mdl, k); }
      if (!eyes) return false;
      const e = eyes[which], g = model.group;
      m.compose(g.position, g.quaternion, g.scale);
      pos.copy(local.set(e.x, e.y, e.z)).applyMatrix4(m);
      fwd.set(0, -e.dip, -1).normalize().applyQuaternion(g.quaternion);
      look.copy(pos).addScaledVector(fwd, 20);
      return true;
    },
    get eyes() { return eyes; },
  };
}
