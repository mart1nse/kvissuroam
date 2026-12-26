// Ahvenisto's tyre walls under cloth give when a car hits them, and keep the dent (Martin, 26 Dec 2026, with a picture of the covered
// wall outside the corner at 1,270 m: "make bumping into these kinds of walls soft and make them transform"). Where they stand is
// COVERS in seen.js, their cloth Blender's (tools/fin/blender/tarps.py).
//
// What the car meets is a soft wall of src/cars/tyrewall.js: a point every half metre along the cloth, each pushed back as far as the
// car goes, up to a metre less what stands behind it; the ones beside it come along. The car is held back over that whole way, so no
// hit is a stop at once, and rubs along it more than along a rail (leaning on it is no quicker way round: tools/soft-wall-test.mjs).
//
// What is seen: the pushed cloth's own corners, moved on the page (`bend`). Its front goes where the points are, flat against the car; its back
// half as far and never into a rail behind; between them the tyres are squeezed, so the top folds up in ridges and sags to the road, and creases
// run out across the dent. The rail over the sheets bows with them, the bare blue stacks go one by one. A shake of a second, then
// it comes back by a quarter and stays so until the garage. No program, picture or piece for it: each wall is a piece of its own
// in the weekend's one material, and only the sheets a car has just moved are written again (some 600 corners each), nothing otherwise.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { addTyreWall } from '../../cars/tyrewall.js';
import RAILS from './rails.js';
import { COVERS, SOFT, sheets, coverUnits } from './seen.js';

const STEP = 0.5, R = 0.42, H = 1.05;       // m: from one point to the next, how far the cloth stands out from its line, its height
const BACK = -0.47, FRONT = 0.45;           // the cloth's two faces, from its line towards the road
const SQUEEZE = 0.56, ROOM = 0.92;          // m the tyres are pressed together at most, and all the way a front may go
// the bare blue stacks where a wall ends (`bluetyres` in life.py): u past the end, v to the road
const BLUES = [[0.36, 0.2, 6], [0.3, -0.45, 6], [0.36, -1.08, 6], [0.98, -0.12, 2]], TYRE = 0.205;
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
// (a unit's corners that take the first colour: the sheet; the rest is what lies under it)
const clothOf = (g) => Uint8Array.from({ length: g.n }, (_, i) => (g.col[i * 16 + 15] === 0 ? 1 : 0));
const smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// how far behind (x, z), along (bx, bz), the next rail or wall stands (m)
function behind(x, z, bx, bz) {
  let best = 9;
  for (const { pts } of RAILS.runs) for (let k = 0; k + 1 < pts.length; k++) {
    const [ax, az] = pts[k], ex = pts[k + 1][0] - ax, ez = pts[k + 1][1] - az, det = ex * bz - ez * bx;
    if (Math.abs(det) < 1e-9) continue;
    const qx = ax - x, qz = az - z, t = (ex * qz - ez * qx) / det, f = (bx * qz - bz * qx) / det;
    if (f >= 0 && f <= 1 && t > 0 && t < best) best = t;
  }
  return best;
}

// the walls as a car meets them, made with the world: null where they are as hard as they were
export function softCovers(world) {
  if (!SOFT) return null;
  const walls = sheets.map((list, n) => {
    const { high = 1, rail, tyres, rub } = COVERS[n], S = [0];
    for (const [a, b] of list) S.push(S[S.length - 1] + Math.hypot(b[0] - a[0], b[1] - a[1]));
    const total = S[list.length], count = Math.round(total / STEP), step = total / count, points = [], rear = new Float64Array(count);
    for (let k = 0, i = 0; k < count; k++) {
      const s = (k + 0.5) * step;
      while (i + 1 < list.length && S[i + 1] < s) i++;
      const [a, b] = list[i], l = S[i + 1] - S[i], ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, x = a[0] + ux * (s - S[i]), z = a[1] + uz * (s - S[i]), bx = uz, bz = -ux;
      // (how far its back may go: to what stands behind; a rail of its own bows, from where it is bolted to the one that goes on)
      rear[k] = rail ? 0.02 + 0.3 * smooth(0, 2.4, s) : Math.max(0.02, Math.min(0.45, behind(x, z, bx, bz) + BACK - 0.06));
      points.push({ x, z, bx, bz, room: Math.min(ROOM, rear[k] + SQUEEZE), tyres: 5, link: k + 1 < count });
    }
    const [a, b] = list[list.length - 1], l = S[list.length] - S[list.length - 1], ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
    if (tyres) for (const [u, v, up] of BLUES) points.push({ x: b[0] + ux * u - uz * v, z: b[1] + uz * u + ux * v, bx: uz, bz: -ux, room: 0.9, tyres: up, ins: 0.09 });
    const W = addTyreWall(world, points, { name: 'covered wall', r: R, h: H * high / 5, most: 1, soft: { slope: 0.27 * step / STEP, rub } });
    return { n, W, S, step, count, rear, high, parts: [], mesh: null, busy: 0, nudge: 1 };
  });

  // ---- into the scene (from life.js, with its units, its material and its merged pieces)
  let FINE = true;
  const dented = still(new THREE.Group());
  function* lay({ units, piece, group, mat, shadows, reach, phone }) {
    FINE = !phone;
    for (const C of walls) {
      const list = sheets[C.n], mid = list[list.length >> 1][0], P = piece(mid[0], mid[1], world.heightAt(mid[0], mid[1]));
      for (const [name, x, z, yaw, c1, c2, y, more, i] of coverUnits(world, C.n)) {
        const v0 = P.n, i0 = P.m, k = Math.max(0, Math.min(list.length - 1, i)), [a, b] = list[k];
        P.lay(units.get(name), x, y, z, yaw, c1, c2, more);
        const l = C.S[k + 1] - C.S[k], ya = world.heightAt(a[0], a[1]), kind = name === 'tarprail' ? 1 : name === 'bluetyres' ? 2 : 0;
        // (its corners and triangles in the piece, its sheet's line in the piece's own centimetres; from: where it begins along the wall, s1: ends)
        const s0 = C.S[k] + (kind === 1 ? Math.hypot(x - a[0], z - a[1]) : 0), end = i !== k;
        C.parts.push({ v0, v1: P.n, i0, i1: P.m, kind, ax: (a[0] - P.x) * 100, az: (a[1] - P.z) * 100, ux: (b[0] - a[0]) / l, uz: (b[1] - a[1]) / l, s: C.S[k], foot: (ya - P.y) * 100, rise: (world.heightAt(b[0], b[1]) - ya) / l,
          s0: end ? (i < 0 ? 0 : C.S[k + 1]) : s0, s1: end ? (i < 0 ? 0 : C.S[k + 1]) : kind === 1 ? s0 + l / 8 : C.S[k + 1],
          // (which of its corners are cloth and which the tyres under it; dented: a finer mesh of its own)
          sheet: kind === 0 && !end, cloth: kind === 0 && !end ? units.get(name).slots ||= clothOf(units.get(name)) : null, bent: false, own: null, mesh: null, idx: null });
        if (jobs.late()) yield;
      }
      const m = P.mesh(mat, 'ahvenisto covered wall');
      m.geometry.boundingSphere.radius += 110;               // (in centimetres: as far as it may be pushed)
      m.castShadow = shadows; m.userData.within = reach; m.userData.shadowStill = 'now'; haze.inAside(m, false);
      C.mesh = m; C.W.anyDirty = true; group.add(m);
      yield;
    }
    // (a hit is no time for code to run for the first time: the browser has it ready by the third sheet)
    for (const Q of walls[0].parts) if (Q.sheet) { yield 'frame'; bend(walls[0], Q); bend(walls[0], Q); unbend(walls[0], Q); }
    yield;
    // (the dented sheets in a group of their own: a piece more in the circuit's, and all its hundreds are looked through again)
    (group.parent || group).add(dented);
  }

  // ---- a part of the wall as it stands now
  let clock = 0;
  const ROWS = 80, COLS = 9, T = new Float64Array(ROWS * COLS), CELL = 0.1;
  let at = new Float32Array(2400 * 3), n1 = new Float32Array(2400 * 3);
  const ridge = (c) => 1 - Math.abs(2 * (c - Math.floor(c)) - 1);
  // the push along wall C from s0 m on, a row every CELL m: [x, z, how much of it goes back, the way back x, z, how far the back goes, how fast it
  // changes along the wall, what bulges beside it, the shake] (m), smooth from point to point and through each
  function table(C, s0, s1) {
    const { W, count, step, rear } = C, n = Math.min(ROWS, Math.ceil((s1 - s0) / CELL) + 1);
    for (let i = 0; i < n; i++) {
      const f = Math.max(0, Math.min(count - 1, (s0 + i * CELL) / step - 0.5)), b = Math.min(count - 2, Math.floor(f)), t = f - b, a = b > 0 ? b - 1 : 0, c = b + 1, d = b + 2 < count ? b + 2 : count - 1, t2 = t * t, t3 = t2 * t;
      const ka = -0.5 * t3 + t2 - 0.5 * t, kb = 1.5 * t3 - 2.5 * t2 + 1, kc = -1.5 * t3 + 2 * t2 + 0.5 * t, kd = 0.5 * t3 - 0.5 * t2, o = i * COLS;
      const x = ka * W.dx[a] + kb * W.dx[b] + kc * W.dx[c] + kd * W.dx[d], z = ka * W.dz[a] + kb * W.dz[b] + kc * W.dz[c] + kd * W.dz[d], bx = W.bx[b] + (W.bx[c] - W.bx[b]) * t, bz = W.bz[b] + (W.bz[c] - W.bz[b]) * t, dn = x * bx + z * bz, r = rear[b] + (rear[c] - rear[b]) * t;
      T[o] = x - bx * dn; T[o + 1] = z - bz * dn; T[o + 2] = dn; T[o + 3] = bx; T[o + 4] = bz; T[o + 5] = dn > 0 ? r * (1 - Math.exp(-0.55 * dn / r)) : dn; T[o + 8] = W.wob[b] + (W.wob[c] - W.wob[b]) * t;
    }
    for (let i = 0; i < n; i++) {
      const o = i * COLS, p = Math.max(0, i - 2), q = Math.min(n - 1, i + 2);
      T[o + 6] = (T[q * COLS + 2] - T[p * COLS + 2]) / (Math.max(1, q - p) * CELL);
      T[o + 7] = Math.max(0, 0.25 * (T[Math.max(0, i - 7) * COLS + 2] + T[Math.min(n - 1, i + 7) * COLS + 2] + T[Math.max(0, i - 3) * COLS + 2] + T[Math.min(n - 1, i + 3) * COLS + 2]) - T[o + 2]);
    }
    return n;
  }
  // the triangles' normals summed at the corners, from `at`
  function normals(idx, i0, i1, v0, n, out) {
    out.fill(0, 0, n * 3);
    for (let i = i0; i < i1; i += 3) {
      const a = (idx[i] - v0) * 3, b = (idx[i + 1] - v0) * 3, c = (idx[i + 2] - v0) * 3;
      const e = at[b] - at[a], f = at[b + 1] - at[a + 1], g = at[b + 2] - at[a + 2], h = at[c] - at[a], j = at[c + 1] - at[a + 1], k = at[c + 2] - at[a + 2];
      const x = f * k - g * j, y = g * h - e * k, z = e * j - f * h;
      out[a] += x; out[a + 1] += y; out[a + 2] += z; out[b] += x; out[b + 1] += y; out[b + 2] += z; out[c] += x; out[c + 1] += y; out[c + 2] += z;
    }
    for (let i = 0; i < n * 3; i += 3) { const l = Math.sqrt(out[i] * out[i] + out[i + 1] * out[i + 1] + out[i + 2] * out[i + 2]) || 1; out[i] /= l; out[i + 1] /= l; out[i + 2] /= l; }
  }
  // a sheet's cloth from four times as many triangles, rounded between its corners: the folds of a dent are a hand wide, its own corners two apart
  function finer(C, Q) {
    const g = C.mesh.geometry, { v0, v1, i0, i1, cloth } = Q, A = g.attributes, I = g.index.array, n = v1 - v0, max = n + (i1 - i0), P = new Float32Array(max * 4), N = new Int8Array(max * 4), K = new Uint16Array(max * 4), own = new Uint8Array(max), mid = new Map(), out = [];
    P.set(A.position.array.subarray(v0 * 4, v1 * 4)); N.set(A.normal.array.subarray(v0 * 4, v1 * 4)); K.set(A.color.array.subarray(v0 * 4, v1 * 4)); own.set(cloth);
    let m = n;
    const between = (a, b) => {
      const key = a < b ? a * 65536 + b : b * 65536 + a; let k = mid.get(key);
      if (k !== undefined) return k;
      k = m++; mid.set(key, k); own[k] = 1;
      const p = a * 4, q = b * 4, o = k * 4, ex = P[q] - P[p], ey = P[q + 1] - P[p + 1], ez = P[q + 2] - P[p + 2];
      // (half way, and out by as much as the two corners' planes stand over it)
      const da = (ex * N[p] + ey * N[p + 1] + ez * N[p + 2]) / 127 * 0.15, db = -(ex * N[q] + ey * N[q + 1] + ez * N[q + 2]) / 127 * 0.15;
      for (let c = 0; c < 3; c++) { P[o + c] = (P[p + c] + P[q + c]) / 2 - (da * N[p + c] + db * N[q + c]) / 127; N[o + c] = (N[p + c] + N[q + c]) / 2; K[o + c] = (K[p + c] + K[q + c]) / 2; }
      P[o + 1] = Math.max(P[o + 1], Math.min(P[p + 1], P[q + 1])); K[o + 3] = 65535;       // (its hem never into the ground)
      return k;
    };
    for (let i = i0; i < i1; i += 3) {
      const a = I[i] - v0, b = I[i + 1] - v0, c = I[i + 2] - v0;
      if (!cloth[a]) { out.push(a, b, c); continue; }
      const d = between(a, b), e = between(b, c), f = between(c, a);
      out.push(a, d, f, d, b, e, f, e, c, d, e, f);
    }
    const G = new THREE.BufferGeometry(), four = (a, norm) => new THREE.BufferAttribute(a.slice(0, m * 4), 4, norm);
    G.setAttribute('position', four(P, false)); G.setAttribute('normal', four(N, true)); G.setAttribute('color', four(K, true)); G.attributes.color.userData = { pastel: true };
    G.setIndex(new THREE.BufferAttribute(Uint16Array.from(out), 1)); G.computeBoundingSphere(); G.boundingSphere.radius += 110;
    const M = new THREE.Mesh(G, C.mesh.material);
    M.position.copy(C.mesh.position); M.scale.copy(C.mesh.scale); M.updateMatrix(); M.matrixAutoUpdate = false; M.name = 'ahvenisto dented cover'; M.receiveShadow = true; M.castShadow = C.mesh.castShadow; M.userData.within = C.mesh.userData.within; M.userData.shadowStill = 'now'; haze.inAside(M, false);
    // (its place in the wall's own piece left empty)
    Q.idx = I.slice(i0, i1); I.fill(I[i0], i0, i1); g.index.addUpdateRange(i0, i1 - i0); g.index.needsUpdate = true;
    dented.add(M);
    Q.mesh = M; Q.cloth = own.slice(0, m);
  }
  // what a part was, taken from the piece the first time it is pushed: its corners, and for each s and v (m), its height of the wall's, its crease
  function known(C, Q) {
    if (Q.kind === 0 && FINE && Q.sheet) finer(C, Q);
    const g = (Q.mesh || C.mesh).geometry, v0 = Q.mesh ? 0 : Q.v0, n = Q.mesh ? g.attributes.position.count : Q.v1 - v0, A = g.attributes, f = () => new Float32Array(n);
    const O = { g, v0, n, i0: Q.mesh ? 0 : Q.i0, i1: Q.mesh ? g.index.count : Q.i1, at: A.position.array.slice(v0 * 4, (v0 + n) * 4), nor: A.normal.array.slice(v0 * 4, (v0 + n) * 4), col: A.color.array.slice(v0 * 4, (v0 + n) * 4), s: f(), v: f(), h: f(), fold: f(), way: f(), flat: new Float32Array(n * 3) };
    if (at.length < n * 3) { at = new Float32Array(n * 3); n1 = new Float32Array(n * 3); }
    for (let i = 0; i < n; i++) {
      const x = O.at[i * 4], y = O.at[i * 4 + 1], z = O.at[i * 4 + 2], u = ((x - Q.ax) * Q.ux + (z - Q.az) * Q.uz) / 100, v = ((z - Q.az) * Q.ux - (x - Q.ax) * Q.uz) / 100, h = (y - Q.foot) / 100 - Q.rise * u, s = Q.s + u;
      O.s[i] = s; O.v[i] = v; O.h[i] = h / (H * (Q.kind === 2 ? 1 : C.high));
      // (creases on the slant both ways, sharp in the fold and round between, no two alike: 0 out, 1 in; and what sends the long folds astray)
      const w = 0.5 * Math.sin(s * 1.7 + C.n);
      O.fold[i] = 0.55 * Math.pow(ridge(s * 1.45 + h * 1.25 + w), 1.6) + 0.45 * Math.pow(ridge(s * 1.3 - h * 1.5 - w * 0.7), 1.6);
      O.way[i] = 0.2 * Math.sin(s * 3.1 + h * 2.3 + C.n * 1.3) + 0.13 * Math.sin(h * 6.1 - s * 1.9 + v * 3);
      at[i * 3] = x; at[i * 3 + 1] = y; at[i * 3 + 2] = z;
    }
    if (Q.kind < 2) normals(g.index.array, O.i0, O.i1, v0, n, O.flat);
    return O;
  }
  // the bare stacks: each by its own point, its tyres shoved out of line, the upper ones further
  function shove(C, O) {
    const W = C.W, end = C.S[C.S.length - 1];
    for (let i = 0; i < O.n; i++) {
      const u = O.s[i] - end; let k = 0, best = 9;
      for (let j = 0; j < BLUES.length; j++) { const du = u - BLUES[j][0], dv = O.v[i] - BLUES[j][1], d = du * du + dv * dv; if (d < best) { best = d; k = j; } }
      const j = C.count + k, layer = Math.floor(O.h[i] * H / TYRE + 0.02), dx = W.dx[j], dz = W.dz[j], far = Math.min(1, Math.sqrt(dx * dx + dz * dz) * 1.6), up = 0.86 + 0.07 * layer + 0.9 * W.wob[j] * Math.sin(clock * 15 + layer * 0.5) * layer;
      at[i * 3] = O.at[i * 4] + 100 * dx * up + 12 * far * (hash(layer, k) - 0.5); at[i * 3 + 1] = O.at[i * 4 + 1]; at[i * 3 + 2] = O.at[i * 4 + 2] + 100 * dz * up + 12 * far * (hash(k, layer + 5) - 0.5);
    }
  }
  // a sheet: the cloth pressed in at the height of a bumper, over it the top hanging on and folding up, long creases drawn from the dent out to where it still hangs
  function press(C, Q, O, K) {
    const s0 = Math.max(0, Q.s0 - 0.3), rows = table(C, s0, Math.min(Q.s1 + 0.3, s0 + (ROWS - 1) * CELL)), { at: B, s: S, v: V, h: E, fold, way, col, n } = O, cloth = Q.cloth, v0 = O.v0;
    for (let i = 0; i < n; i++) {
      const f = Math.max(0, Math.min(rows - 1.001, (S[i] - s0) / CELL)), a = Math.floor(f), k = f - a, o = a * COLS, q = i * 4, e = E[i], v = V[i];
      const dn = T[o + 2] + (T[o + 11] - T[o + 2]) * k, sx = T[o] + (T[o + 9] - T[o]) * k, sz = T[o + 1] + (T[o + 10] - T[o + 1]) * k, bul = T[o + 7] + (T[o + 16] - T[o + 7]) * k, wob = T[o + 8] + (T[o + 17] - T[o + 8]) * k;
      if (dn < 1e-4 && dn > -1e-4 && bul < 1e-4 && wob < 1e-4) { at[i * 3] = B[q]; at[i * 3 + 1] = B[q + 1]; at[i * 3 + 2] = B[q + 2]; K[(v0 + i) * 4] = col[q]; K[(v0 + i) * 4 + 1] = col[q + 1]; K[(v0 + i) * 4 + 2] = col[q + 2]; continue; }
      const bx = T[o + 3], bz = T[o + 4], rear = T[o + 5] + (T[o + 14] - T[o + 5]) * k, g = T[o + 6] + (T[o + 15] - T[o + 6]) * k, d = Math.max(0, dn), q1 = Math.min(1, d * 2.2), squeezed = Math.max(0, dn - rear);
      const t = smooth(BACK, FRONT, v), top = smooth(0.7, 0.95, e), foot = 1 - smooth(0, 0.3, e), front = smooth(0.05, 0.35, v), lag = 1 - 0.2 * smooth(0.62, 1, e) - 0.12 * foot;
      let far = rear + (d * lag - Math.max(rear, 0)) * t, up = 0, shade = 1;
      if (!cloth || cloth[i]) {
        // (against the car the folds it hung in lie flat; those a push makes go in, never out)
        const pull = Math.min(1, Math.abs(g) * 1.3) * front, line = Math.pow(ridge((S[i] + Math.sign(g) * Math.abs(e * H - 0.5) * 0.95 + way[i]) / 0.42), 1.5), crease = q1 * fold[i];
        far += t * (0.06 * crease + q1 * Math.max(0, v - 0.4) * smooth(0.06, 0.2, e)) + 0.085 * pull * line - 0.3 * bul * front * smooth(0.05, 0.3, e);
        // (the tyres pressed together under it: the cloth over them rises in ridges along the wall, its front edge sinks, its hem is drawn up)
        up = top * (squeezed * (0.16 + 0.3 * Math.pow(ridge(t * 1.7 + way[i] * 0.9), 1.3)) * Math.sin(Math.PI * Math.min(1, Math.max(0, t))) * (0.5 + 0.6 * fold[i]) - 0.2 * q1 * q1 * t + 0.25 * bul) + foot * front * squeezed * (0.1 + 0.3 * Math.max(0, way[i]));
        shade = 1 - q1 * (0.4 * fold[i] * fold[i] - 0.06) - pull * (0.45 * line - 0.12);
      } else { far += 0.17 * Math.min(1, d * 4 + bul * 2) * t; up = -0.24 * q1 * top; }
      const shake = wob * Math.sin(clock * 19 + S[i] * 3.1 + e * 2.3) * (0.25 + 0.75 * e) * (0.4 + 0.6 * t), side = (0.5 + 0.45 * t) * lag;
      at[i * 3] = B[q] + 100 * (bx * (far + shake) + sx * side); at[i * 3 + 1] = B[q + 1] + 100 * C.high * up + 40 * shake * top; at[i * 3 + 2] = B[q + 2] + 100 * (bz * (far + shake) + sz * side);
      K[(v0 + i) * 4] = Math.min(65535, col[q] * shade); K[(v0 + i) * 4 + 1] = Math.min(65535, col[q + 1] * shade); K[(v0 + i) * 4 + 2] = Math.min(65535, col[q + 2] * shade);
    }
  }
  // the rail over them bows with the sheets' backs
  function bow(C, Q, O) {
    const s0 = Math.max(0, Q.s0 - 0.3), rows = table(C, s0, Q.s1 + 0.3);
    for (let i = 0; i < O.n; i++) {
      const f = Math.max(0, Math.min(rows - 1.001, (O.s[i] - s0) / CELL)), a = Math.floor(f), k = f - a, o = a * COLS, rear = T[o + 5] + (T[o + 14] - T[o + 5]) * k;
      at[i * 3] = O.at[i * 4] + 100 * T[o + 3] * rear; at[i * 3 + 1] = O.at[i * 4 + 1] - 14 * rear; at[i * 3 + 2] = O.at[i * 4 + 2] + 100 * T[o + 4] * rear;
    }
  }
  function bend(C, Q) {
    const O = (Q.own ||= known(C, Q)), A = O.g.attributes, P = A.position.array, N = A.normal.array, { v0, n } = O;
    Q.bent = true;
    if (Q.kind === 2) shove(C, O); else if (Q.kind === 1) bow(C, Q, O); else { press(C, Q, O, A.color.array); send(A.color, v0, n); }
    for (let i = 0, p = v0 * 4, q = 0; i < n; i++, p += 4, q += 3) { P[p] = at[q]; P[p + 1] = at[q + 1]; P[p + 2] = at[q + 2]; }
    send(A.position, v0, n);
    if (Q.kind === 2) return;
    // (its normals as they were, turned by as much as the cloth has turned)
    normals(O.g.index.array, O.i0, O.i1, v0, n, n1);
    for (let i = 0, p = v0 * 4, q = 0, j = 0; i < n; i++, p += 4, q += 3, j += 4) {
      const x = O.nor[j] / 127 + n1[q] - O.flat[q], y = O.nor[j + 1] / 127 + n1[q + 1] - O.flat[q + 1], z = O.nor[j + 2] / 127 + n1[q + 2] - O.flat[q + 2], l = 127 / (Math.sqrt(x * x + y * y + z * z) || 1);
      N[p] = x * l; N[p + 1] = y * l; N[p + 2] = z * l;
    }
    send(A.normal, v0, n);
  }
  function unbend(C, Q) {
    const A = C.mesh.geometry.attributes, I = C.mesh.geometry.index, O = Q.own;
    if (Q.mesh) { I.array.set(Q.idx, Q.i0); I.clearUpdateRanges(); I.needsUpdate = true; Q.mesh.removeFromParent(); Q.mesh.geometry.dispose(); Q.mesh = Q.own = Q.idx = null; Q.cloth = Q.cloth.slice(0, Q.v1 - Q.v0); }
    else { A.position.array.set(O.at, Q.v0 * 4); A.normal.array.set(O.nor, Q.v0 * 4); A.color.array.set(O.col, Q.v0 * 4); }
    Q.bent = false;
  }
  function send(a, v0, n) { if (a.updateRanges.length > 24) a.clearUpdateRanges(); a.addUpdateRange(v0 * 4, n * 4); a.needsUpdate = true; }
  // (its shadow, kept while it stands, is drawn again: src/shadowcache.js sees a thing that has moved by a hair)
  const shadow = (C) => { C.nudge = -C.nudge; C.mesh.matrixWorld.elements[13] += 2e-5 * C.nudge; };

  return {
    walls, lay,
    tick(dt) {
      clock = (clock + dt) % 3600;
      let made = false;
      for (let w = 0; w < walls.length; w++) {
        const C = walls[w], W = C.W;
        if (!C.mesh) continue;
        if (!W.anyDirty) { if (C.busy > 0) { C.busy = 0; shadow(C); } continue; }
        W.anyDirty = false;
        let lo = W.n, hi = -1;
        for (let i = 0; i < W.n; i++) if (W.dirty[i]) { W.dirty[i] = 0; if (i < lo) lo = i; hi = i; }
        if (hi < 0) continue;
        const s0 = (lo - 2) * C.step, s1 = (Math.min(hi, C.count) + 3) * C.step;
        for (let i = 0; i < C.parts.length; i++) {
          const Q = C.parts[i];
          if (Q.kind === 2 ? hi < C.count : Q.s1 < s0 || Q.s0 > s1) continue;
          // (a sheet hit for the first time is a few ms of work: one a frame, the next one in the next)
          if (Q.sheet && !Q.own) { if (made) { W.dirty[lo] = W.dirty[hi] = 1; W.anyDirty = true; continue; } made = true; }
          bend(C, Q);
        }
        // (a moving wall's shadow three times a second, and once it has come to rest)
        if (C.busy === 0 || C.busy > 0.33) { shadow(C); C.busy = 0; }
        C.busy += dt;
      }
    },
    // the garage: every sheet as it hung (the points are put back by mendTyreWalls)
    mend() {
      for (const C of walls) {
        if (!C.mesh) continue;
        const A = C.mesh.geometry.attributes;
        let any = false;
        for (const Q of C.parts) if (Q.bent) { unbend(C, Q); any = true; }
        C.W.dirty.fill(0); C.W.anyDirty = false;
        if (any) { for (const a of [A.position, A.normal, A.color]) { a.clearUpdateRanges(); a.needsUpdate = true; } shadow(C); }
        C.busy = 0;
      }
    },
    info: () => walls.map(({ n, W, count, parts }) => { let most = 0; for (let i = 0; i < W.n; i++) most = Math.max(most, Math.hypot(W.dx[i], W.dz[i])); return { n, points: count, bent: parts.filter((q) => q.bent).length, most: +most.toFixed(2), awake: W.wake.length }; }),
  };
}

// what stops a car behind them should it ever come through: thin boxes at the end of their room, short of the wall's open ends
export function backSolids() {
  const out = [];
  if (SOFT) for (const [n, list] of sheets.entries()) for (const [i, [a, b]] of list.entries()) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, u0 = i === 0 && !COVERS[n].rail ? 1.1 : -0.03, u1 = l - (i === list.length - 1 ? 1.1 : -0.03), v = R - ROOM - 0.13;
    out.push({ x: a[0] + ux * (u0 + u1) / 2 - uz * v, z: a[1] + uz * (u0 + u1) / 2 + ux * v, yaw: Math.atan2(-uz, ux), hx: (u1 - u0) / 2, hz: 0.08 });
  }
  return out;
}
