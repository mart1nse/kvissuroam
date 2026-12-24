// What stands right beside Vantaa's kart track and is neither tyre nor building (src/world/hel/vantaa.js): the black rubber sheets
// screwed to the front of the tyre walls along the leg under the rock (torn loose where they end), the netting fence behind them, and
// the bushes at the foot of the rock and among its rubble. All as his video of September 2026 has it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { bakeMat } from '../tln/bake.js';
import { paintScale } from '../paintscale.js';
import { PLANTED, shrub } from '../plantings.js';
import { border, find } from './vantaatrack.js';
import THINGS from './vantaathings.json';
import ROCKS from './vantaarocks.json';

const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);

// ---- the sheets: [side, from, to (metres along the lap), its top over the ground, torn from here on (or not)]
const SHEETS = [[1, 289, 352, 0.63, 346], [-1, 270, 344, 0.72, 0]];
const OFF = 0.335, ROWS = 3;                              // m from a stack's middle to the sheet; points up it

// one sheet of rubber, 3 m of it: black gone grey, scuffed, a seam at its end, screws in washers
function rubber() {
  const S = Math.max(64, Math.round(128 * paintScale())), W = S * 4, cv = document.createElement('canvas');
  cv.width = W; cv.height = S;
  const g = cv.getContext('2d'), rnd = rndOf(77);
  const f = g.createLinearGradient(0, 0, 0, S);
  f.addColorStop(0, '#5d5c61'); f.addColorStop(0.4, '#4a494e'); f.addColorStop(1, '#3b393a');
  g.fillStyle = f; g.fillRect(0, 0, W, S);
  for (let k = 0; k < 90; k++) { const l = 60 + rnd() * 70, y = rnd() * S, x = rnd() * W; g.fillStyle = `rgba(${l},${l},${l + 4},${0.08 + 0.14 * rnd()})`; g.fillRect(x, y, W * (0.02 + 0.16 * rnd()), Math.max(1, S * 0.02 * rnd())); }
  for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(118,104,84,${0.1 + 0.2 * rnd()})`; g.fillRect(rnd() * W, S * (0.82 + 0.18 * rnd()), W * 0.05 * rnd(), S * 0.08); }        // (earth thrown up along its foot)
  g.fillStyle = 'rgba(16,16,18,0.8)'; g.fillRect(0, 0, Math.max(1.5, W * 0.004), S);
  for (let k = 0; k < 10; k++) { const x = (k + 0.5) * W / 10 + (rnd() - 0.5) * 6, y = S * (k % 2 ? 0.2 : 0.62), r = Math.max(1, S * 0.022); g.fillStyle = 'rgba(20,20,22,0.7)'; g.beginPath(); g.arc(x, y + r * 0.5, r * 1.5, 0, 7); g.fill(); g.fillStyle = '#c9c9cc'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; t.name = 'vantaa rubber';
  return t;
}

// a column of points at each stack, on the side towards the track; it goes with its stack when a car shoves that (vantaatyres.js `follow`)
export function* sheets(group, tyres, { phone = false } = {}) {
  const map = rubber(), mat = new THREE.MeshLambertMaterial({ map, vertexColors: true, side: THREE.DoubleSide }), rnd = rndOf(3);
  jobs.upload(map);
  yield;
  for (const [side, from, to, top, torn] of SHEETS) {
    const own = [];
    for (const T of tyres.list) { if (T.kind > 1) continue; const w = find(T.x, T.z); if (w.i >= from && w.i <= to && w.off * side > 0 && w.out < 7.5) own.push(T); }
    // (they lie in the list along their wall; a gap of more than a stack parts two sheets)
    for (let a = 0, b = 1; b <= own.length; b++) {
      if (b < own.length && (own[b].x - own[b - 1].x) ** 2 + (own[b].z - own[b - 1].z) ** 2 < 1.4) continue;
      const S = own.slice(a, b), n = S.length;
      a = b;
      if (n < 4) continue;
      const pos = new Float32Array(n * ROWS * 3), uv = new Float32Array(n * ROWS * 2), col = new Float32Array(n * ROWS * 3), idx = [];
      const loose = S.map((T) => { const i = find(T.x, T.z).i; return torn && i > torn ? Math.min(1, (i - torn) / 4) : 0; });
      const lay = S.map(() => [(rnd() - 0.5) * 0.05, (rnd() - 0.5) * 0.05]);
      const geo = new THREE.BufferGeometry(), at_ = new THREE.BufferAttribute(pos, 3);
      const column = (k, dx, dz) => {
        const T = S[k], l = loose[k], h = top * (1 - 0.45 * l) + lay[k][0];
        for (let r = 0; r < ROWS; r++) {
          // (its foot stands out a little, and where it is torn its top hangs over towards the track)
          const u = r / (ROWS - 1), out = OFF + (1 - u) * 0.05 + (r === 1 ? lay[k][1] * 0.6 : 0) + l * u * 0.34, o = (k * ROWS + r) * 3;
          pos[o] = T.x + dx - T.bx * out; pos[o + 1] = T.y - 0.04 + h * u; pos[o + 2] = T.z + dz - T.bz * out;
        }
      };
      let s = 0;
      for (let k = 0; k < n; k++) {
        if (k) s += Math.sqrt((S[k].x - S[k - 1].x) ** 2 + (S[k].z - S[k - 1].z) ** 2);
        column(k, 0, 0);
        for (let r = 0; r < ROWS; r++) { const o = k * ROWS + r, v = 0.92 + rnd() * 0.16; uv[o * 2] = s / 3; uv[o * 2 + 1] = r / (ROWS - 1); col[o * 3] = v; col[o * 3 + 1] = v; col[o * 3 + 2] = v * 1.02; }
        if (k + 1 < n) for (let r = 0; r + 1 < ROWS; r++) { const p = k * ROWS + r, q = p + ROWS; idx.push(p, q, p + 1, p + 1, q, q + 1); }
      }
      geo.setAttribute('position', at_); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
      geo.setIndex(idx); geo.computeVertexNormals(); geo.computeBoundingSphere(); geo.boundingSphere.radius += 0.6;
      const m = new THREE.Mesh(geo, mat);
      m.name = 'vantaa rubber sheet'; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = phone ? 90 : 220; m.userData.ahead = true;
      group.add(m);
      S.forEach((T, k) => { T.follow = (dx, dz) => { column(k, dx, dz); at_.needsUpdate = true; }; });
      if (jobs.late()) yield;
    }
  }
}

// ---- the netting fence between the tyres and the rock: a post every 2.4 m, a rail along the top. m along the lap, m out from its left border
const FENCE = { from: 300, to: 353, out: 2.75, high: 1.75, step: 2.4 };
export function* fence(group, h, { phone = false, shadows = true } = {}) {
  const n = Math.round((FENCE.to - FENCE.from) / FENCE.step), pos = [], uv = [], col = [], idx = [], post = new THREE.CylinderGeometry(0.028, 0.032, 1, 6, 1).translate(0, 0.5, 0);
  { const c = new Float32Array(post.attributes.position.count * 3).fill(1); post.setAttribute('color', new THREE.BufferAttribute(c, 3)); }
  const posts = new THREE.InstancedMesh(post, bakeMat('metal'), n * 2 + 1), M = new THREE.Matrix4(), q = new THREE.Quaternion(), X = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), C = new THREE.Color(0xa9adac), rnd = rndOf(8);
  let k = 0, last = null;
  for (let i = 0; i <= n; i++) {
    const [x, z] = border(FENCE.from + i * FENCE.step, 1, FENCE.out), y = h(x, z), lean = 0.05 * (rnd() - 0.5), o = pos.length / 3;
    M.compose(X.set(x, y - 0.15, z), q.setFromAxisAngle(new THREE.Vector3(1, 0, 0), lean), new THREE.Vector3(1.2, FENCE.high + 0.2, 1.2)); posts.setMatrixAt(k, M); posts.setColorAt(k++, C);
    for (const v of [0.03, FENCE.high]) { pos.push(x, y + v, z); uv.push(i * FENCE.step, v); col.push(0.42, 0.44, 0.43); }
    if (last) {
      idx.push(o - 2, o, o - 1, o - 1, o, o + 1);
      const a = new THREE.Vector3(last[0], last[1] + FENCE.high, last[2]), b = new THREE.Vector3(x, y + FENCE.high, z), d = b.clone().sub(a), l = d.length();
      M.compose(a, q.setFromUnitVectors(Y, d.normalize()), new THREE.Vector3(0.8, l, 0.8)); posts.setMatrixAt(k, M); posts.setColorAt(k++, C);
    }
    last = [x, y, z];
  }
  posts.count = k; posts.computeBoundingSphere(); posts.name = 'vantaa fence posts'; posts.castShadow = shadows; posts.receiveShadow = true;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(idx); geo.computeVertexNormals(); geo.computeBoundingSphere();
  const net = new THREE.Mesh(geo, bakeMat('twine')); net.name = 'vantaa fence net';
  for (const m of [posts, net]) { m.matrixAutoUpdate = false; m.userData.within = phone ? 60 : 110; m.userData.ahead = true; group.add(m); }
  yield;
}

// ---- the bushes (young birches, willows): along the rock's foot behind the fence, on its ledges' rubble and up the slopes. They come
// with the map squares as the map's own leafy lumps, so they are asked for before those load (main.js)
const FOOT = [[282, 6.9], [290, 5.9], [298, 5], [306, 4.2], [314, 3.6], [322, 3.3], [330, 3.5], [338, 4.1], [346, 4.6], [354, 4.9], [362, 5.5], [368, 7.5]];        // (the rock's foot: metres along the lap, metres out from the left border)
const footOut = (m) => { let k = 1; while (k < FOOT.length - 1 && m > FOOT[k][0]) k++; const a = FOOT[k - 1], b = FOOT[k]; return a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (m - a[0]) / (b[0] - a[0]))); };
export function plantVantaa() {
  const rnd = rndOf(19);
  for (let m = 284; m < 368; m += 1.5) {
    const f = footOut(m), room = f - 2.9;
    if (room < 0.75 || rnd() > 0.8) continue;
    const [x, z] = border(m, 1, f - 0.4 - rnd() * Math.min(1.2, room - 0.7));
    shrub(x, z, Math.min(1.9, 0.6 + room * 0.6) * (0.7 + 0.5 * rnd()), 0.6 + rnd() * Math.min(1.7, room));
  }
  for (let k = 0; k < ROCKS.stones.length; k += 4) { const [x, z] = ROCKS.stones[k]; if (rnd() < 0.62) shrub(x + (rnd() - 0.5) * 2.5, z + (rnd() - 0.5) * 2.5, 0.9 + rnd() * 1.5, 0.5 + rnd() * 1.3); }
  // (tufts of weeds the mower leaves at the feet of the walls, here and there)
  for (const { pts } of THINGS.walls) for (let k = 0; k + 1 < pts.length; k++) if (rnd() < 0.16) shrub(pts[k][0] + (rnd() - 0.5) * 1.1, pts[k][1] + (rnd() - 0.5) * 1.1, 0.6, 0.35 + rnd() * 0.3);
  return PLANTED.length;
}
