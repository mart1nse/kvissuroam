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
import { worn, withWear } from './wear.js';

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
// wear: { kind, tex }, its painted faces worn (wear.js): `layRun`'s `wear` says how much
// plain: without its baked shade's picture (a phone's)
export function* furnitureUnit(name, grain, unit = 2, wear = null, plain = false) {
  const b = yield* bakedBuilding(name, plain);
  if (!b) return null;
  const { paint, own } = split(b.pieces);
  for (const g of [paint, own]) if (g) metreUV(g, grain);
  const shade = b.tex ? { aoMap: b.tex, aoMapIntensity: 0.7 } : {};      // (whole, a rail's folds read as black stripes far off)
  return {
    paint, own, unit, worn: !!wear?.tex,
    paintMat: worn(grainy(new THREE.MeshLambertMaterial({ color: 0xffffff, ...shade }), grain), wear?.kind, wear?.tex),
    ownMat: grainy(new THREE.MeshLambertMaterial({ vertexColors: true, ...shade }), grain),
  };
}

// copies of a unit standing on their own: list of [x, y, z, yaw, colour, how it goes with the slope (rad)], the unit's +v turned to yaw's way
// (yaw = atan2(fx, fz) for a thing facing f); in clumps of at most `per`, each with one sphere for both its pieces
export function placeUnits(kit, list, { shadows = false, within = 420, name = 'unit', per = 60 } = {}) {
  const out = [], up = new THREE.Vector3(0, 1, 0);
  for (let o = 0; o < list.length; o += per) {
    const part = list.slice(o, o + per), ms = [];
    if (kit.paint) ms.push(new THREE.InstancedMesh(kit.paint, kit.paintMat, part.length));
    if (kit.own) ms.push(new THREE.InstancedMesh(kit.own, kit.ownMat, part.length));
    part.forEach(([x, y, z, yaw, c, climb = 0], k) => {
      _m.compose(_p.set(x, y, z), climb ? _q.setFromEuler(_e.set(0, yaw, climb)) : _q.setFromAxisAngle(up, yaw), _s.set(1, 1, 1));
      ms.forEach((m) => m.setMatrixAt(k, _m));
      if (kit.paint) ms[0].setColorAt(k, c);
    });
    finish(ms, { shadows, within, name });
    out.push(...ms);
  }
  return out;
}

function finish(ms, { shadows, within, name }) {
  const sphere = new THREE.Sphere();
  ms.forEach((m, k) => { m.computeBoundingSphere(); if (k) sphere.union(m.boundingSphere); else sphere.copy(m.boundingSphere); });
  for (const m of ms) {
    m.boundingSphere = sphere.clone();
    m.name = `ahvenisto ${name}`;
    m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false;
    m.userData.within = within;
  }
}

// the sections of a run: q its points, hs the ground under them; colourAt(j) the colour of its j-th section;
// wear(j): how worn the j-th is (wear.js, four figures); bend(t): metres the run is pushed aside t metres along it (a dent
// where cars hit it); loose: metres each section stands out of line by its own chance (a wall's blocks). Both
// pieces of copies get one bounding sphere, so whatever goes by it (`within`, a far form's `beyond`) takes them together
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), _e = new THREE.Euler(0, 0, 0, 'YZX');
export function* layRun(kit, q, hs, colourAt, { shadows = false, within = 420, name = 'run', wear = null, bend = null, loose = 0, gaps = null } = {}) {
  const cum = [0];
  for (let k = 1; k < q.length; k++) cum.push(cum[k - 1] + Math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]));
  const L = cum[cum.length - 1];
  if (L < 0.5) return [];
  // where its sections begin and end: even ones, or (`gaps`: [from, to] m along it, in order) even ones between the gaps
  const ends = [];
  let g0 = 0;
  for (const [a, b] of [...(gaps || []), [L, L]]) { const l = a - g0, k = l > 0.02 ? Math.max(1, Math.round(l / kit.unit)) : 0; for (let i = 0; i < k; i++) ends.push([g0 + l * i / k, g0 + l * (i + 1) / k]); g0 = b; }
  const n = ends.length, step = L / Math.max(1, Math.round(L / kit.unit)), nth = (j) => Math.floor((ends[j][0] + ends[j][1]) / 2 / step);
  let seg = 0;
  const at = (t) => {
    while (seg < q.length - 2 && cum[seg + 1] < t) seg++;
    const l = cum[seg + 1] - cum[seg] || 1, f = Math.min(1, Math.max(0, (t - cum[seg]) / l));
    const o = bend ? bend(t) : 0, ex = (q[seg + 1][0] - q[seg][0]) / l * o, ez = (q[seg + 1][1] - q[seg][1]) / l * o;      // (aside: across the run)
    return [q[seg][0] + (q[seg + 1][0] - q[seg][0]) * f - ez, hs[seg] + (hs[seg + 1] - hs[seg]) * f, q[seg][1] + (q[seg + 1][1] - q[seg][1]) * f + ex];
  };
  const out = [];
  const list = kit.paint && kit.worn ? new Float32Array(n * 4) : null;
  if (list && wear) for (let j = 0; j < n; j++) list.set(wear(gaps ? nth(j) : j), j * 4);
  const pm = kit.paint ? new THREE.InstancedMesh(list ? withWear(kit.paint, list) : kit.paint, kit.paintMat, n) : null, om = kit.own ? new THREE.InstancedMesh(kit.own, kit.ownMat, n) : null;
  let a = at(0);
  for (let j = 0; j < n; j++) {
    if (gaps && j && ends[j][0] > ends[j - 1][1] + 1e-6) a = at(ends[j][0]);
    const b = at(gaps ? ends[j][1] : (j + 1) * step), dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], h = Math.hypot(dx, dz) || 1e-6;
    // (u along a -> b on the level, pitched up the slope; v across; y up: posts lean by the slope's angle, under 6 degrees here)
    _e.set(0, Math.atan2(-dz, dx), Math.atan2(dy, h));
    if (loose) { const k = Math.sin(a[0] * 12.99 + a[2] * 78.2) * 43758.55, r = (k - Math.floor(k) - 0.5) * 2 * loose; _e.y += r * 0.35; _p.set(a[0] - dz / h * r, a[1], a[2] + dx / h * r); } else _p.set(a[0], a[1], a[2]);
    _m.compose(_p, _q.setFromEuler(_e), _s.set(Math.hypot(h, dy) / kit.unit, 1, 1));
    if (pm) { pm.setMatrixAt(j, _m); pm.setColorAt(j, colourAt(gaps ? nth(j) : j)); }
    if (om) om.setMatrixAt(j, _m);
    a = b;
    if (jobs.late()) yield;
  }
  out.push(...[pm, om].filter(Boolean));
  finish(out, { shadows, within, name });
  return out;
}
