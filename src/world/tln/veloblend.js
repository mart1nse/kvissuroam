// The Pirita velodrome's Blender models set down (Martin, 22 Dec 2026: "first up - focus on the velodrome and its
// elements"; with TLN_PREVIEW): the main building with its covered stand, the open stand across, every seat, the goals with
// nets, the benches, the floodlight masts, the lamp posts behind the open stand. Made by tools/tln/blender/velodrome.py in
// the oval's own frame; only what is seen: the slopes and posts a car meets are velodroom.js's own, the same as before.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { grainy, metreUV } from '../grain.js';
import { flatPaint } from './culture.js';
import { bakedCopies, bakedMesh } from './bake.js';

// the blocks of seats: [side of v, rows, [from u, to u, colour]...] (the air photos of 2023 and 2024)
const BLOCKS = [
  [-1, 9, [[-37.5, -24, 'w'], [-22.8, -6, 'b'], [-4.8, 12, 'b'], [13.2, 28, 'b'], [29.2, 40.5, 'w']]],
  [1, 8, [[-24.4, -20.4, 'e'], [-19.4, -11.8, 'w'], [-10.8, -0.1, 'w'], [3.7, 13.7, 'w'], [14.7, 22.6, 'w'], [23.6, 28.4, 'w']]],
];
const SEAT_NEAR = 34;                        // m: nearer than this a seat is the moulded one, further two flat faces

export function* veloModels(M, { group, near, C, toXZ, yawU, y0, rimAt, OUT, fieldAt, gy, PITCH, MASTS, shadows, phone, far }) {
  const add = (to, ms) => { for (const m of ms) to.add(m); };
  // the building and the two stands, standing in the oval's frame
  for (const name of ['grandstand', 'west']) {
    for (const { part, geo } of M[name]) {
      group.add(bakedMesh(part, geo, { x: C[0], y: y0, z: C[1], yaw: yawU, shadows, within: part === 'metal' ? 380 : 0, name: `velodrome ${name}` }));
      yield;
    }
  }
  // the tunnels' limestone walls, mouths and rails (the game's plain ones are left out: velodroom.js tunnel, `stone`)
  for (const name of ['tunnel', 'tunnel2']) {
    for (const { part, geo } of M[name]) group.add(bakedMesh(part, geo, { x: C[0], y: y0, z: C[1], yaw: yawU, shadows: shadows && part !== 'pavers', within: part === 'metal' ? 160 : 420, name: `velodrome ${name}` }));
  }
  yield;
  // ---- the seats: a block of them a piece (its plain form beyond SEAT_NEAR; a phone has the plain form alone)
  const edge = (u, sv) => sv * OUT[1] * Math.max(0, 1 - Math.abs(u / OUT[0]) ** OUT[2]) ** (1 / OUT[2]);
  const nrm = (u, sv) => {
    const [a, b, n] = OUT, v = edge(u, sv), gu = (n * Math.abs(u) ** (n - 1) / a ** n) * Math.sign(u), gv = (n * Math.abs(v) ** (n - 1) / b ** n) * sv, l = Math.hypot(gu, gv) || 1;
    return [gu / l, gv / l];
  };
  const cos = Math.cos(yawU), sin = Math.sin(yawU);
  const WHITE = [0xe7e8e4, 0xdcdedd, 0xeceae3].map((c) => new THREE.Color(c)), BLUE = [0x86a3c6, 0x93aecd, 0x7d9cc2].map((c) => new THREE.Color(c));
  const plain = far(), plainMat = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  const mtx = new THREE.Matrix4(), pos = new THREE.Vector3(), quat = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
  for (const [sv, rows, blocks] of BLOCKS) {
    for (const [u0, u1, kind] of blocks) {
      const list = [], n = Math.round((u1 - u0) / 0.5);
      for (let k = 0; k < rows; k++) {
        for (let i = 0; i < n; i++) {
          const u = u0 + ((i + 0.5) / n) * (u1 - u0), e = nrm(u, sv), d = 1.3 + k * 0.8 + 0.42, v = edge(u, sv), q = toXZ(u + e[0] * d, v + e[1] * d);
          // (looking in, towards the track; a seat is a little newer or older than its neighbour)
          const fx = -(e[0] * cos + e[1] * sin), fz = -(-e[0] * sin + e[1] * cos), h = (i * 7 + k * 13 + Math.round(u0)) % 11;
          const blue = kind === 'b' ? !(h === 5 && i % 4 === 0) : kind === 'e' ? i === 0 || i === n - 1 : false;
          list.push([q[0], rimAt(u, v) - 0.7 + 0.42 * k, q[1], Math.atan2(fx, fz), (blue ? BLUE : WHITE)[h < 6 ? 0 : h < 9 ? 1 : 2]]);
        }
      }
      const im = new THREE.InstancedMesh(plain, plainMat, list.length);
      list.forEach(([x, y, z, yaw, c], i) => { im.setMatrixAt(i, mtx.compose(pos.set(x, y, z), quat.setFromAxisAngle(up, yaw), one)); im.setColorAt(i, c); });
      im.computeBoundingSphere(); im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = 'velodrome seats far';
      near.add(im);
      if (!phone) {
        const fine = bakedCopies(M.seat, list, { within: SEAT_NEAR, name: 'velodrome seats' });
        im.boundingSphere = fine[0].boundingSphere.clone(); im.userData.beyond = SEAT_NEAR;
        add(near, fine);
      }
      if (jobs.late()) yield;
    }
    yield;
  }
  // ---- the field's things and the lights
  const way = (fu, fv) => { const x = fu * cos + fv * sin, z = -fu * sin + fv * cos; return Math.atan2(x, z); };      // (the yaw that turns a model's front to fu, fv)
  const goals = [-1, 1].map((s) => { const q = toXZ(PITCH.u + s * PITCH.hl, PITCH.v); return [q[0], fieldAt(q[0], q[1]), q[1], way(-s, 0)]; });
  add(near, bakedCopies(M.goal, goals, { shadows, within: 260, name: 'velodrome goals' }));
  const benches = [[-30, -28.3], [8, -28.3], [-12, 28.0], [26, 28.0], [-27.2, -28.3], [15, 28.0], [28.5, 28.0], [-33, 28.0]].map(([u, v]) => { const q = toXZ(u, v); return [q[0], fieldAt(q[0], q[1]), q[1], way(0, -Math.sign(v))]; });
  add(near, bakedCopies(M.bench, benches, { shadows, within: 160, name: 'velodrome benches' }));
  add(group, bakedCopies(M.mast, MASTS.map(([u, v]) => { const q = toXZ(u, v); return [q[0], gy(q[0], q[1]), q[1], way(-u, -v)]; }), { shadows, name: 'velodrome masts' }));
  const posts = [-36, -13, 12, 37].map((u) => { const e = nrm(u, -1), q = toXZ(u + e[0] * 9.6, edge(u, -1) + e[1] * 9.6); return [q[0], gy(q[0], q[1]), q[1], way(-e[0], -e[1])]; });
  add(group, bakedCopies(M.lamp, posts, { shadows, name: 'velodrome lamps' }));
}

// ---------------------------------------------------------------- the area by the start (Martin, 22 Dec 2026: "then the spawn area")
// The kiosk shelter with its tall curved wall (tools/tln/blender/start.py, as street photos of 2025 show them), and what
// the air photos show beside it that the game had not: the basketball court with its two baskets, the table-tennis table
// and the old concrete lamp posts. What stands there anew has a small solid of its own, all of it over 10 m from either lap.
// (a corner, the ways across and along, off the photo at 16 px a metre; 3.1 m nearer the shelter than it is, clear of the foot
// of the game's own bank round the oval, which reaches further out than the real one)
const COURT = { o: [-946.57, 30.34], e: [0.8276, -0.5613], f: [0.5661, 0.8243], w: 13.9, l: 27.9 };
const court = (s, t) => [COURT.o[0] + COURT.e[0] * s + COURT.f[0] * t, COURT.o[1] + COURT.e[1] * s + COURT.f[1] * t];
export const START_NEW = {
  hoops: [[...court(COURT.w / 2, -0.1), Math.atan2(COURT.f[0], COURT.f[1])], [...court(COURT.w / 2, COURT.l + 0.1), Math.atan2(-COURT.f[0], -COURT.f[1])]],
  poles: [[-946.1, 32.6, 2.1], [-939.0, 51.0, 2.4]],         // (x, z, the way the lamp hangs)
  table: [-913.2, 54.4, 0.28],
};
export function* startModels(S, T, { group, near, sh, yaw, g0, gy, STONES, BOARD, clear, solids, shadows }) {
  const at = sh(0, 0);
  for (const name of ['shelter', 'curved']) for (const { part, geo } of S[name]) group.add(bakedMesh(part, geo, { x: at[0], y: g0, z: at[1], yaw, shadows, within: part === 'drystone' || part === 'concrete' || part === 'metal' ? 0 : 200, name: `start ${name}` }));
  yield;
  const put = ([x, z], w, c, k) => [x, gy(x, z), z, w, c, k];
  near.add(...bakedCopies(T.picnic, [put(sh(5.8, -3.7), yaw), put(sh(14.6, 0.2), yaw + 0.12)], { shadows, within: 160, name: 'start tables' }));
  near.add(...bakedCopies(T.bench, [put(sh(18.4, 0.1), yaw)], { shadows, within: 160, name: 'start bench' }));
  near.add(...bakedCopies(T.bin, [put(sh(8.7, -2.1), yaw)], { shadows, within: 160, name: 'start bin' }));
  near.add(...bakedCopies(T.board, [put(BOARD, BOARD[2])], { shadows, within: 220, name: 'start notice board' }));
  yield;
  const rocks = STONES.filter(([x, z]) => clear(x, z));
  for (const [i, name] of ['rock1', 'rock2'].entries()) {
    const list = rocks.filter((q, k) => k % 2 === i).map(([x, z, s]) => { const p = put([x, z], (x * 7.1 + z) % 6.28, null, s * 1.7); p[1] -= 0.05; return p; });
    if (list.length) near.add(...bakedCopies(T[name], list, { shadows, within: 200, name: 'start stones' }));
  }
  const { hoops, poles, table } = START_NEW;
  near.add(...bakedCopies(T.hoop, hoops.map((q) => put(q, q[2])), { shadows, within: 260, name: 'start baskets' }));
  near.add(...bakedCopies(T.pingpong, [put(table, table[2])], { shadows, within: 200, name: 'start table tennis' }));
  group.add(...bakedCopies(T.pole, poles.map((q) => put(q, q[2])), { shadows, within: 500, name: 'start lamp posts' }));
  for (const [x, z] of hoops) solids.push({ x, z, yaw: 0, hx: 0.15, hz: 0.15, tall: 3 });
  for (const [x, z] of poles) solids.push({ x, z, yaw: 0, hx: 0.2, hz: 0.2, tall: 8 });
  solids.push({ x: table[0], z: table[1], yaw: table[2], hx: 1.4, hz: 0.8, tall: 0.8 });
  yield;
  // (the ground as it is drawn: over a hollow's chord, where the bank's foot is drawn in longer pieces than it is felt)
  const over = (x, z) => { let h = gy(x, z); for (const [a, b] of [[1.4, 0], [0, 1.4], [1, 1], [1, -1]]) h = Math.max(h, (gy(x + a, z + b) + gy(x - a, z - b)) / 2); return h; };
  // the court's own pale paving (its edge a straight line two thirds across, as laid), then its lines
  const LEFT = [[0, -0.7], [18.5, -5.0], [25.9, 0.2], [27.9, 0.6]], edge = (t) => { let i = 0; while (i < LEFT.length - 2 && LEFT[i + 1][0] < t) i++; const [a, b] = [LEFT[i], LEFT[i + 1]]; return a[1] + ((b[1] - a[1]) * (t - a[0])) / (b[0] - a[0]); };
  const pos = [], col = [], idx = [], c = new THREE.Color(), M = 28;
  const lay = (from, to, N, hex, up) => {
    for (let j = 0; j <= M; j++) {
      const t = (j / M) * COURT.l, s0 = from(t);
      for (let i = 0; i <= N; i++) {
        const [x, z] = court(s0 + ((to - s0) * i) / N, t), k = 0.93 + 0.09 * Math.sin(x * 0.9 + z * 0.37) * Math.sin(z * 0.61 - x * 0.23 + 1);
        pos.push(x, over(x, z) + up, z); c.setHex(hex).multiplyScalar(k); col.push(c.r, c.g, c.b);
        if (i && j) { const a = pos.length / 3 - 1; idx.push(a, a - 1, a - N - 2, a, a - N - 2, a - N - 1); }
      }
    }
  };
  lay(edge, 11.2, 9, 0xbdb6ab, 0.03);
  lay(() => 11.2, COURT.w + 1.1, 4, 0x918b88, 0.03);        // (and the tarmac past it to the court's far line, grass in the game's own ground)
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere(); metreUV(g, 'concrete');
  const slab = new THREE.Mesh(g, grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 'concrete'));
  slab.receiveShadow = true; slab.matrixAutoUpdate = false; slab.userData.pastel = true; slab.name = 'start court'; near.add(slab);
  yield;
  const paint = flatPaint(over, 0.045), W = 0xeeece4, w = 0.035;
  const line = (a, b, n = 1) => {                              // (a, b in the court's own metres; 7 cm wide)
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = (-dz / l) * w, nz = (dx / l) * w;
    paint.quad(court(a[0] + nx, a[1] + nz), court(b[0] + nx, b[1] + nz), court(b[0] - nx, b[1] - nz), court(a[0] - nx, a[1] - nz), W, n);
  };
  const arc = (cs, ct, r, a0, a1) => { const n = Math.ceil((Math.abs(a1 - a0) * r) / 0.7); let p = null; for (let i = 0; i <= n; i++) { const a = a0 + ((a1 - a0) * i) / n, q = [cs + r * Math.cos(a), ct + r * Math.sin(a)]; if (p) line(p, q); p = q; } };
  const { w: CW, l: CL } = COURT, m = CW / 2;
  line([0, 0], [CW, 0], 7); line([0, CL], [CW, CL], 7); line([0, 0], [0, CL], 14); line([CW, 0], [CW, CL], 14); line([0, CL / 2], [CW, CL / 2], 7); arc(m, CL / 2, 1.8, 0, Math.PI * 2);
  for (const e of [0, 1]) {
    const T_ = (t) => (e ? CL - t : t), sg = e ? -1 : 1, x3 = 0.9, r3 = m - x3, y3 = 1.6;
    line([m - 2.45, T_(0)], [m - 2.45, T_(5.8)], 3); line([m + 2.45, T_(0)], [m + 2.45, T_(5.8)], 3); line([m - 2.45, T_(5.8)], [m + 2.45, T_(5.8)], 3);
    arc(m, T_(5.8), 1.8, 0, Math.PI * sg); arc(m, T_(1.46), 1.25, 0, Math.PI * sg);
    line([x3, T_(0)], [x3, T_(y3)]); line([CW - x3, T_(0)], [CW - x3, T_(y3)]); arc(m, T_(y3), r3, 0, Math.PI * sg);
  }
  const lines = paint.mesh(); lines.castShadow = false; lines.name = 'start court lines'; near.add(lines);
}
