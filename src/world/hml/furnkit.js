// The circuit's furniture as Blender units laid along its runs (stage three of the film-like pass; Martin, 22 Dec 2026:
// "go all in with blender in all the track details"). A unit (tools/fin/blender/build.py FURNITURE: a 2 m piece of the
// three-beam rail with its post, a 2 m concrete block of the wall) is made once with its contact shade baked, and a run
// is copies of it, one a section, each from its run's point at the section's start to the one at its end (stretched to
// fit, pitched with the ground). The unit's PAINT faces take each section's colour (blue, white, galvanised) as the
// copy's own; the rest (posts, the blocks' tops, the holes) keep theirs. Two pieces of copies a run: memory is a matrix
// and a colour a section.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { grainy, metreUV } from '../grain.js';
import { bakedBuilding } from './paddock.js';

// split a unit's pieces into what takes the section's colour (the build's PAINT, #ff00ff) and what keeps its own
function split(pieces) {
  const paint = { pos: [], nor: [], uv: [] }, own = { pos: [], nor: [], col: [], uv: [] };
  for (const g of pieces) {
    const P = g.attributes.position.array, N = g.attributes.normal.array, C = g.attributes.color.array, U = g.attributes.uv1.array;
    for (let t = 0; t < P.length; t += 9) {
      const key = C[t] > 0.99 && C[t + 1] < 0.01 && C[t + 2] > 0.99, to = key ? paint : own;
      for (let k = 0; k < 9; k++) { to.pos.push(P[t + k]); to.nor.push(N[t + k]); if (!key) to.col.push(C[t + k]); }
      for (let k = 0; k < 6; k++) to.uv.push(U[(t / 3) * 2 + k]);
    }
  }
  const geo = (a) => {
    if (!a.pos.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(a.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(a.nor, 3));
    if (a.col) g.setAttribute('color', new THREE.Float32BufferAttribute(a.col, 3));
    g.setAttribute('uv1', new THREE.Float32BufferAttribute(a.uv, 2));
    return g;
  };
  return { paint: geo(paint), own: geo(own) };
}

// a unit, ready to lay: null when its files cannot be had (the run's plain shapes are built then)
export function* furnitureUnit(name, grain) {
  const b = yield* bakedBuilding(name, false);
  if (!b) return null;
  const { paint, own } = split(b.pieces);
  for (const g of [paint, own]) if (g) metreUV(g, grain);
  const shade = b.tex ? { aoMap: b.tex, aoMapIntensity: 0.7 } : {};      // (whole, a rail's folds read as black stripes far off)
  return {
    paint, own, unit: 2,
    paintMat: grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, ...shade }), grain),
    ownMat: grainy(new THREE.MeshLambertMaterial({ vertexColors: true, ...shade }), grain),
  };
}

// the sections of a run: q its points, hs the ground under them; colourAt(j) the colour of its j-th section. Both
// pieces of copies get one bounding sphere, so whatever goes by it (`within`, a far form's `beyond`) takes them together
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler(0, 0, 0, 'YZX');
export function* layRun(kit, q, hs, colourAt, { shadows = false, within = 420, name = 'run' } = {}) {
  const cum = [0];
  for (let k = 1; k < q.length; k++) cum.push(cum[k - 1] + Math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]));
  const L = cum[cum.length - 1];
  if (L < 0.5) return [];
  const n = Math.max(1, Math.round(L / kit.unit)), step = L / n;
  let seg = 0;
  const at = (t) => {
    while (seg < q.length - 2 && cum[seg + 1] < t) seg++;
    const l = cum[seg + 1] - cum[seg] || 1, f = Math.min(1, Math.max(0, (t - cum[seg]) / l));
    return [q[seg][0] + (q[seg + 1][0] - q[seg][0]) * f, hs[seg] + (hs[seg + 1] - hs[seg]) * f, q[seg][1] + (q[seg + 1][1] - q[seg][1]) * f];
  };
  const out = [];
  const pm = kit.paint ? new THREE.InstancedMesh(kit.paint, kit.paintMat, n) : null, om = kit.own ? new THREE.InstancedMesh(kit.own, kit.ownMat, n) : null;
  let a = at(0);
  for (let j = 0; j < n; j++) {
    const b = at((j + 1) * step), dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], h = Math.hypot(dx, dz) || 1e-6;
    // (u along a -> b on the level, pitched up the slope; v across; y up: posts lean by the slope's angle, under 6 degrees here)
    _e.set(0, Math.atan2(-dz, dx), Math.atan2(dy, h));
    _m.compose(_p.set(a[0], a[1], a[2]), _q.setFromEuler(_e), _s.set(Math.hypot(h, dy) / kit.unit, 1, 1));
    if (pm) { pm.setMatrixAt(j, _m); pm.setColorAt(j, colourAt(j)); }
    if (om) om.setMatrixAt(j, _m);
    a = b;
    if (jobs.late()) yield;
  }
  const sphere = new THREE.Sphere();
  for (const m of [pm, om]) if (m) { m.computeBoundingSphere(); if (sphere.isEmpty()) sphere.copy(m.boundingSphere); else sphere.union(m.boundingSphere); }
  for (const m of [pm, om]) {
    if (!m) continue;
    m.boundingSphere = sphere.clone();
    m.name = `ahvenisto ${name}${m === pm ? ' paint' : ''}`;
    m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false;
    m.userData.within = within;
    out.push(m);
  }
  return out;
}
