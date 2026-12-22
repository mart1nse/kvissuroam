// The Audru circuit's trackside in the Pärnu preview (PRN_PREVIEW): the units of tools/prn/blender/audru.py laid where
// src/world/prn/audru.js has its plain boxes, on the same points and heights, so the banners lie on them as before and
// what stops a car (its solids, known from the start) is not asked here. Real things looked at: Martin's onboard video
// (the pit wall raw concrete along the straight and white by the garages, its fence's posts bent to the track, steel
// rails on the grass side, a white box gantry) and his photos of the belts and tyres.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { createLay, copies } from './blend.js';

const NEAR = 130, NEAR_PHONE = 55;
// the pit wall's points (of its 228) along the garages, where it is painted white: src/world/prn/audrupits.js's rows,
// 20 m before the tower to the far end of the garages
const WHITE = [16, 133];
const dirs = (pts, side) => pts.map((_, j) => {
  const a = pts[Math.max(0, j - 1)], b = pts[Math.min(pts.length - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [-(b[1] - a[1]) / l * side, (b[0] - a[0]) / l * side];
});

// o: { walls, wallY(w), side(pts), secTone(k, n), secLen(k, n), feet, gantryY, flags: [[x, y, z, yaw]], boards, boardY(b), boardLo, boardHi(b) }
// gives back the pieces to add (all lie on the ground: src/world/prn/audru.js settles them)
export function* layTrackside(page, mat, tyreMat, o, { phone = false, shadows = true } = {}) {
  const near = phone ? NEAR_PHONE : NEAR, lay = createLay(page, { cell: 64, near, name: 'audru' });
  const fence = { pos: [], uv: [], idx: [] };
  let wi = 0;
  for (const w of o.walls) {
    wi++;
    if (w.k === 't') continue;
    const Y = o.wallY(w), n = w.pts.length, side = w.k === 'b' ? 1 : o.side(w.pts), D = dirs(w.pts, side);
    let wd = 0, sec = 0, secEnd = o.secLen(wi, 0), run = 0;
    for (let j = 0; j + 1 < n; j++) {
      const a = w.pts[j], b = w.pts[j + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      while (wd >= secEnd) secEnd += o.secLen(wi, ++sec);
      wd += len;
      if (len > 6 || len < 0.01) continue;
      // (a unit's front is on its own left as it runs: a wall whose right looks at the track is laid from its end back)
      const put = (u, t) => (side > 0 ? lay.stretch(u, a, b, Y[j], Y[j + 1], D[j], D[j + 1], t) : lay.stretch(u, b, a, Y[j + 1], Y[j], D[j + 1], D[j], t));
      const r = ((wi * 7919 + (j >> 1) * 104729) >>> 3) & 1;
      if (w.k === 'g') put(j % 2 ? 'rail1' : 'rail0', 0.9 + ((j * 7919) % 9) / 90);                                 // (panels a shade apart)
      else if (w.k === 'r') put(j >= n - 3 || j < 2 ? 'triend' : j % 2 ? 'tri1' : 'tri0', 0.92 + ((j * 7919) % 9) / 120);
      else if (w.k === 'b') {
        // (the belts' lengths a shade apart, and full black behind the Anderson's banners, as the plain ones)
        const t = w.ad && j >= w.adJ[0] && j < w.adJ[1] ? 0.13 : 0.92 * o.secTone(wi, sec);
        put(w.h > 1.4 ? `tall${j % 2}` : `belt${(j % 2) + r * 2}`, t);
      } else {
        const white = j >= WHITE[0] && j < WHITE[1], half = side > 0 ? j % 2 : 1 - (j % 2);
        put(`${white ? 'white' : 'raw'}${half + r * 2}`, 0.93 + r * 0.05);
        if (j % 2 === 0) lay.put('fpost', a[0], Y[j], a[1], Math.atan2(D[j][0], D[j][1]));
        // the fence's wire, on the posts' track side: up to 3.52 m, then bent over with the posts' tops
        const q = fence.pos.length / 3;
        for (const [p, y, d, u] of [[a, Y[j], D[j], run], [b, Y[j + 1], D[j + 1], run + len]]) for (const [h, z, v] of [[1.0, -0.158, 0], [3.52, -0.158, 0.7875], [3.97, 0.30, 0.988]]) {
          fence.pos.push(p[0] + d[0] * z, y + h, p[1] + d[1] * z); fence.uv.push(u, v);
        }
        fence.idx.push(q, q + 3, q + 1, q + 1, q + 3, q + 4, q + 1, q + 4, q + 2, q + 2, q + 4, q + 5);
        run += len;
      }
    }
    if (jobs.late()) yield;
  }
  // the tall boards: a white face for the banner, planks behind, steel frames every 3 m or so
  for (const b of o.boards) {
    const side = o.side(b.pts), Y = o.boardY(b), hi = o.boardHi(b), kind = hi > 3 ? '375' : '275', D = dirs(b.pts, side), n = b.pts.length;
    const step = Math.max(1, Math.round(2 / Math.hypot(b.pts[1][0] - b.pts[0][0], b.pts[1][1] - b.pts[0][1])));
    let since = 9;
    for (let j = 0; j + 1 < n; j += step) {
      const k = Math.min(n - 1, j + step), a = b.pts[j], c = b.pts[k], len = Math.hypot(c[0] - a[0], c[1] - a[1]);
      if (side > 0) lay.stretch(`board${kind}`, a, c, Y[j], Y[k], D[j], D[k]); else lay.stretch(`board${kind}`, c, a, Y[k], Y[j], D[k], D[j]);
      if (since > 2.4 || k === n - 1) { const e = since > 2.4 ? j : k; lay.put(`prop${kind}`, b.pts[e][0], Y[e], b.pts[e][1], Math.atan2(D[e][0], D[e][1])); since = 0; }
      since += len;
    }
  }
  for (const [x, y, z, yaw] of o.flags) lay.put('flag', x, y, z, yaw);
  // the gantry: from the grass foot to the pit's, its lamps to the drivers (its back in its own frame)
  {
    const [L, R] = o.feet;
    lay.put('gantry', L[0], o.gantryY, L[1], Math.atan2(-(R[1] - L[1]), R[0] - L[0]));
  }
  yield;
  const out = yield* lay.meshes(mat, { shadows, moves: true });
  // ---- the tyre walls: stacks a tyre apart, each turned its own way
  let seed = 11;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296), lists = [[], [], []], tones = [0.72, 0.86, 1].map((t) => new THREE.Color(t, t, t));
  for (const w of o.walls) {
    if (w.k !== 't') continue;
    let carry = 0;
    for (let j = 0; j + 1 < w.pts.length; j++) {
      const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
      if (len > 6 || len < 0.01) { carry = 0; continue; }
      for (let d = carry; d < len; d += o.tyreD) { const x = a[0] + dx * d / len, z = a[1] + dz * d / len; lists[(rnd() * 3) | 0].push([x, o.h(x, z) - 0.02, z, rnd() * 6.283, w.h / 1.05, tones[(rnd() * 3) | 0]]); }
      carry = (carry - len) % o.tyreD; if (carry < 0) carry += o.tyreD;
    }
    if (jobs.late()) yield;
  }
  const tyres = [];
  for (let k = 0; k < 3; k++) { tyres.push(...copies(page, `tyres${k}`, tyreMat, lists[k], { per: 40, near: phone ? 40 : 90, shadows, name: 'audru tyres' })); yield; }
  return { pieces: out, tyres, fence: fence.idx.length ? fence : null };
}

// the fences' wire: woven mesh with its cables, a small see-through picture (tools/prn/blender/audru.py mesh_picture)
let wire = null;
export function fenceMaterial(url) {
  if (wire) return wire;
  const t = new THREE.TextureLoader().load(url);
  t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.name = 'fence mesh';
  wire = new THREE.MeshLambertMaterial({ map: t, transparent: true, side: THREE.DoubleSide, depthWrite: false });
  return wire;
}
