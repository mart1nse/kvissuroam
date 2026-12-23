// Pärnu's garden and yard fences, and Rapla's and Tallinn's, in their previews (TOWN_GREEN; `?yards=0` without; Martin, 22 Dec 2026: "house fronts, real
// color, texture, 3d depth ... use blender in all steps if possible"): where they stand and how high they are is measured in
// the Land Board's low laser flight (tools/prn/yards.py -> public/data/prn/yards.bin), the panels and posts are Blender's
// (tools/prn/blender/fences.py), set as copies near the car (src/world/partkit.js). Its hedges are planted by greens.js.
//  - A line is laid out once: a post at each end and corner and every 2.5 m or so, a panel between, each as high as the
//    fence was there. Nothing stands on a road or in a house.
//  - A car knocks them down: a panel or a post the car's body reaches flies off the way the car goes, lies where it lands
//    and slows the car a touch, as the picket fences of breakfence.js do. None is near the Audru laps: the flight's squares
//    taken begin 370 m past them.
//  - Tallinn's come from the city's own base map, a map square's with the square (TOWN.squares, src/world/tln/greenfile.js), laid out in
//    the work queue as it comes near. Where a hand-made place has its own fence or wall already (a solid by the panel) none stands.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { DATA, TOWN_GREEN } from '../../city.js';
import { SURFACE } from '../data.js';
import { createPartCopies } from '../partkit.js';
import { onFences } from '../breakfence.js';
import { haze } from '../../still.js';
import { TOWN } from '../townfine.js';
import { feetBy, feetCame } from '../feet.js';
import { greenSquares } from '../tln/greenfile.js';

export const YARDS = TOWN_GREEN && !(typeof location !== 'undefined' && /[?&]yards=0/.test(location.search));

// by unit, in the file's order: how far it is seen (m), room for copies, the same on a phone, whether it casts
const UNITS = [
  ['picket', 95, 330, 55, 110, true], ['boards', 105, 260, 60, 90, true], ['slats', 100, 200, 60, 70, true], ['mesh', 75, 260, 45, 90, false], ['link', 75, 220, 45, 80, false], ['iron', 95, 130, 55, 50, true],
  ['sheet', 105, 100, 60, 40, true], ['post', 85, 700, 50, 240, true], ['steel', 80, 700, 45, 240, true], ['pillar', 105, 90, 60, 30, true], ['rail', 130, 90, 80, 50, true, 1.25],
];
const [PICKET, BOARDS, SLATS, MESH, LINK, IRON, SHEET, POST, STEEL, PILLAR, RAIL] = UNITS.map((_, k) => k);
const TALL = [1.2, 1.7, 1.6, 1.5, 1.5, 1.3, 1.9];              // the panels' heights in the file (m)
// tools/prn/yards.py's kinds: the panel, the post, the colours it picks among
const KINDS = [
  [PICKET, POST, [0xe6e2d8, 0x9a9187, 0x7d5d4a, 0x64786a, 0xb08a5e]],
  [BOARDS, POST, [0x80604c, 0x8f857a, 0x5f493f, 0x62735f, 0x8a5a4d]],
  [SLATS, STEEL, [0x4d4f55, 0x7e6150, 0xb18f6b]],
  [MESH, STEEL, [0x46625a, 0x4a4c52, 0xa2a6a8]],
  [IRON, PILLAR, [0x34353a, 0x3a4a43]],
  [SHEET, STEEL, [0x8d9194, 0x6f564b, 0x55685d]],
  [RAIL, -1, [0xa9adb0]],                       // (a road's guard rail: the one kind that holds a car)
];
export const HEDGE = 9;
const RUN = 8;                                   // panels a piece of a line that is filled as one
const GATE = 8;                                  // the longest gap that is a gate (m; `open` in items)

// ------------------------------------------------------------------ the file
let file = null;
// { lines: [{ kind, x: its colour or width, p: Float32Array of x, z, height }] }, asked for once
export function yardLines() {
  return file ??= fetch(`${DATA}yards.bin`).then(async (r) => {
    if (!r.ok) throw new Error(`yards.bin ${r.status}`);
    let buf = await r.arrayBuffer();
    const top = new Uint8Array(buf, 0, 2);
    if (top[0] === 0x1f && top[1] === 0x8b) buf = await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
    const dv = new DataView(buf), lines = [];
    for (let k = dv.getUint32(4, true), o = 8; k > 0; k--) {
      let x = dv.getInt32(o, true), z = dv.getInt32(o + 4, true);
      const n = dv.getUint16(o + 8, true), kind = dv.getUint8(o + 10), v = dv.getUint8(o + 11), p = new Float32Array(n * 3);
      o += 12;
      for (let i = 0; i < n; i++, o += 5) { x += dv.getInt16(o, true); z += dv.getInt16(o + 2, true); p[i * 3] = x / 100; p[i * 3 + 1] = z / 100; p[i * 3 + 2] = dv.getUint8(o + 4) / 50; }
      lines.push({ kind, x: v, p });
    }
    have = lines;
    feetCame(feetOf);
    return lines;
  });
}
// (the ground under them, src/world/feet.js: the squares made ready before the file came get theirs when it does. Each line's box first:
// the 18,000 lines' corners were walked for every square)
let have = null, boxes = null;
function boxAll(lines) {
  const B = new Float32Array(lines.length * 4);
  for (let k = 0; k < lines.length; k++) {
    const p = lines[k].p;
    let ax = 1e9, az = 1e9, bx = -1e9, bz = -1e9;
    for (let i = 0; i < p.length; i += 3) { const x = p[i], z = p[i + 1]; if (x < ax) ax = x; if (x > bx) bx = x; if (z < az) az = z; if (z > bz) bz = z; }
    B[k * 4] = ax; B[k * 4 + 1] = az; B[k * 4 + 2] = bx; B[k * 4 + 3] = bz;
  }
  return B;
}
function feetOf(s, line) {
  if (TOWN.squares) {
    for (const { p, kind } of s.green?.lines ?? []) for (let i = 3; i < p.length; i += 3) line(p[i - 3], p[i - 2], p[i], p[i + 1], kind === HEDGE ? 0.4 : 0.05);
    for (const { rows: r } of s.green?.beds ?? []) for (let i = 0; i < r.length; i += 4) line(r[i], r[i + 1], r[i + 2], r[i + 3], 0.6);
    return;
  }
  if (!have) return;
  const B = boxes ??= boxAll(have), x0 = s.x0 - 3, x1 = s.x1 + 3, z0 = s.z0 - 3, z1 = s.z1 + 3;
  for (let k = 0, o = 0; k < have.length; k++, o += 4) {
    if (B[o] > x1 || B[o + 2] < x0 || B[o + 1] > z1 || B[o + 3] < z0) continue;
    const p = have[k].p, half = have[k].kind === HEDGE ? 0.4 : 0.05;
    for (let i = 3; i < p.length; i += 3) line(p[i - 3], p[i - 2], p[i], p[i + 1], half);
  }
}
if (YARDS) feetBy(feetOf);
const hash = (a, b, k = 0) => { const s = Math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); };

// A line's posts: at its ends, at each corner and between them every 2.5 m or so -> [x, z, height, corner or end]
export function posts(p, want = 2.5) {
  const n = p.length / 3, out = [[p[0], p[1], p[2], true]];
  let a = 0;
  for (let i = 1; i < n; i++) {
    if (i < n - 1) {
      const u = Math.atan2(p[i * 3 + 1] - p[a * 3 + 1], p[i * 3] - p[a * 3]), v = Math.atan2(p[i * 3 + 4] - p[i * 3 + 1], p[i * 3 + 3] - p[i * 3]);
      if (Math.abs(Math.atan2(Math.sin(v - u), Math.cos(v - u))) < 0.35) continue;
    }
    // (the way from a to i, walked along its points)
    let L = 0;
    for (let k = a; k < i; k++) L += Math.hypot(p[k * 3 + 3] - p[k * 3], p[k * 3 + 4] - p[k * 3 + 1]);
    const m = Math.max(1, Math.round(L / want));
    let k = a, s0 = 0, l = Math.hypot(p[k * 3 + 3] - p[k * 3], p[k * 3 + 4] - p[k * 3 + 1]);
    for (let j = 1; j <= m; j++) {
      const s = L * j / m;
      while (s > s0 + l + 1e-4 && k < i - 1) { s0 += l; k++; l = Math.hypot(p[k * 3 + 3] - p[k * 3], p[k * 3 + 4] - p[k * 3 + 1]); }
      const f = Math.min(1, (s - s0) / (l || 1));
      out.push([p[k * 3] + (p[k * 3 + 3] - p[k * 3]) * f, p[k * 3 + 1] + (p[k * 3 + 4] - p[k * 3 + 1]) * f, p[k * 3 + 2] + (p[k * 3 + 5] - p[k * 3 + 2]) * f, j === m]);
    }
    a = i;
  }
  return out;
}

export function createYards(scene, world, { phone = false, shadows = true, send = null } = {}) {
  if (!YARDS) return null;
  if (TOWN.squares) greenSquares(world);
  let runs = null, asked = false;                          // map square -> the lines that touch it; laid out as the square comes near
  const S = world.meta.sector.size, laid = { x0: 0, z0: 0 };
  const cellOf = (v, o) => Math.floor((v - o) / S);
  function* sort(got) {
    while (got.l === undefined) yield 'wait';
    const at = new Map(), [o] = world.sectors.values();
    if (o) { laid.x0 = o.x0 - o.sx * S; laid.z0 = o.z0 - o.sz * S; }
    for (const L of got.l || []) {
      if (L.kind >= KINDS.length) continue;
      let ax = 1e9, az = 1e9, bx = -1e9, bz = -1e9;
      for (let i = 0; i < L.p.length; i += 3) { ax = Math.min(ax, L.p[i]); bx = Math.max(bx, L.p[i]); az = Math.min(az, L.p[i + 1]); bz = Math.max(bz, L.p[i + 1]); }
      for (let x = cellOf(ax, laid.x0); x <= cellOf(bx, laid.x0); x++) for (let z = cellOf(az, laid.z0); z <= cellOf(bz, laid.z0); z++) { const key = `${x}_${z}`; if (!at.has(key)) at.set(key, []); at.get(key).push(L); }
      if (jobs.late()) yield;
    }
    runs = at;
  }
  // a line's pieces, into l
  function pieces(L, s, l) {
    const q = posts(L.p), seed = hash(q[0][0], q[0][1]);
    for (let a = 0; a < q.length - 1; a += RUN) {
      const b = Math.min(q.length - 1, a + RUN), k = q.slice(a, b + 1), m = k[k.length >> 1];
      if (s && (cellOf(m[0], laid.x0) !== s.sx || cellOf(m[1], laid.z0) !== s.sz)) continue;
      let r = 0;
      for (const p of k) r = Math.max(r, Math.hypot(p[0] - m[0], p[1] - m[1]));
      l.push({ x: m[0], z: m[1], r: r + 0.5, q: k, kind: L.kind, col: KINDS[L.kind][2][L.x] ?? 0x8a8078, seed, first: a === 0, last: b === q.length - 1, items: null });
    }
  }
  // a map square's pieces of lines: those whose middle stands in it (let go with the square: a phone holds only what is near)
  function square(s) {
    const l = [];
    for (const L of runs.get(`${s.sx}_${s.sz}`) ?? []) pieces(L, s, l);
    return { l };
  }
  // (its own lines where they came with it, laid out in the work queue: null till then)
  function ofSquare(s) {
    const G = s.green;
    if (G === undefined) return null;
    if (G === null || !G.lines.length) return { l: [] };
    if (G.laid === undefined) {
      G.laid = null;
      jobs.add(function* () { const l = []; for (const L of G.lines) { if (L.kind < KINDS.length) pieces(L, null, l); if (jobs.late()) yield; } G.laid = { l }; }, `${TOWN.name} fences laid`);
    }
    return G.laid;
  }
  // (a hand-made place's own fence, wall or porch at a spot: a solid within 0.35 m of it)
  const there = [], taken = (x, z) => {
    world.solidsNear(x, z, 0.4, there);
    for (let i = 0; i < there.length; i++) {
      const b = there[i], c = Math.cos(b.yaw), s = Math.sin(b.yaw), dx = x - b.x, dz = z - b.z;
      if (Math.abs(dx * c - dz * s) < b.hx + 0.35 && Math.abs(dx * s + dz * c) < b.hz + 0.35) return true;
    }
    return false;
  };
  const road = (x, z, ux, uz) => world.surfaceAt(x, z) === SURFACE.PAVED && world.surfaceAt(x - uz * 1.2, z + ux * 1.2) === SURFACE.PAVED && world.surfaceAt(x + uz * 1.2, z - ux * 1.2) === SURFACE.PAVED;
  function rails(h, out) {
    const q = h.q, side = h.seed * 7 % 1 > 0.5 ? Math.PI : 0;
    for (let k = 0; k + 1 < q.length; k++) {
      const [ax, az] = q[k], [bx, bz] = q[k + 1], L = Math.hypot(bx - ax, bz - az) || 0.01, x = (ax + bx) / 2, z = (az + bz) / 2, y = world.heightAt(x, z);
      if (world.surfaceAt(x, z) === SURFACE.PAVED || world.roofAt(x, z) > y + 0.4) continue;
      out.push(RAIL, x, y, z, Math.atan2(-(bz - az) / L, (bx - ax) / L) + side, 0, L / 2.5, 1, 1, h.col, 0.2);
    }
  }
  // one piece of a line: its panels, then its posts
  function items(I, h, s, out) {
    if (KINDS[h.kind][0] === RAIL) return rails(h, out);
    const [unit, foot] = KINDS[h.kind], panel = unit === MESH && h.seed > 0.55 ? LINK : unit, q = h.q, side = h.seed * 7 % 1 > 0.5 ? Math.PI : 0, stand = new Uint8Array(q.length);
    const g = q.map(([x, z]) => world.heightAt(x, z)), wood = foot === POST;
    let mid = 0;
    for (const p of q) mid += p[2] / q.length;
    // where the ground is paved on both sides there is no panel: a road goes through, or a drive with its gate standing open. In
    // Tallinn the line is the city map's, which crosses no street: a longer stretch is the fence between two yards, and stands
    const open = new Uint8Array(q.length);
    for (let k = 0, from = 0, run = 0; k < q.length; k++) {
      const a = q[k], b = q[k + 1], L = b ? Math.hypot(b[0] - a[0], b[1] - a[1]) || 0.01 : 0;
      if (b && road((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[0] - a[0]) / L, (b[1] - a[1]) / L)) { open[k] = 1; run += L; continue; }
      if (TOWN.squares && run > GATE) open.fill(0, from, k);
      from = k + 1; run = 0;
    }
    for (let k = 0; k + 1 < q.length; k++) {
      const [ax, az, ah] = q[k], [bx, bz, bh] = q[k + 1], L = Math.hypot(bx - ax, bz - az) || 0.01, ux = (bx - ax) / L, uz = (bz - az) / L, x = (ax + bx) / 2, z = (az + bz) / 2, t = world.heightAt(x, z);
      if (open[k] || world.roofAt(x, z) > t + 0.4 || Math.abs(g[k] - t) > 1.5 || Math.abs(g[k + 1] - t) > 1.5 || (TOWN.squares && taken(x, z))) continue;
      // (a fence is built to one height: the flight's own only where it truly changes)
      const own = (ah + bh) / 2, tall = Math.max(0.55, Math.abs(own - mid) < 0.16 ? mid : own);
      out.push(panel, x, Math.min(t, (g[k] + g[k + 1]) / 2), z, Math.atan2(-uz, ux) + side, 0, L / 2.5, tall / TALL[panel], 1, h.col, 0);
      stand[k] = stand[k + 1] = Math.min(255, tall * 50);
    }
    for (let k = h.first ? 0 : 1; k < q.length; k++) {
      if (!stand[k]) continue;
      const [x, z, , corner] = q[k], end = (k === 0 && h.first) || (k === q.length - 1 && h.last), a = q[Math.max(0, k - 1)], b = q[Math.min(q.length - 1, k + 1)], yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]) + side;
      const stone = foot === PILLAR ? end || corner : end && h.seed > 0.9, kind = stone ? PILLAR : foot === PILLAR ? STEEL : foot, tall = stand[k] / 50 + (stone ? 0.14 : wood ? (end ? 0.12 : 0.05) : 0.04);
      out.push(kind, x, g[k] - (foot === PILLAR && !stone ? 0 : 0.02), z, yaw, 0, 1, tall, 1, h.col, 0);
    }
  }
  const kit = createPartCopies(scene, world, {
    units: UNITS, url: '/data/prn/bake/fences', name: `${TOWN.name} fences`, phone, shadows, weave: true, roofs: true, send,
    index: TOWN.squares ? ofSquare : (s) => (runs ? square(s) : null),
    items,
  });

  // ------------------------------------------------------------------ knocked down
  const flying = [], pools = new Map(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), P = new THREE.Vector3(), Sc = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), AX = new THREE.Vector3();
  const KEEP = 40;                                         // lying about at most, of a kind
  let t = 0, snap = -1, land = -1, moving = 0;
  // the pieces that fly: copies of the kit's own shape and material, written each frame while they do
  function pool(k) {
    let p = pools.get(k);
    if (p) return p;
    const from = kit.piece(k), g = new THREE.BufferGeometry(), inst = new THREE.InstancedBufferAttribute(new Uint8Array(KEEP * 4), 4, true);
    for (const name of ['position', 'normal', 'aCol', 'aShade']) g.setAttribute(name, from.geometry.getAttribute(name));
    g.setAttribute('aIn', inst); g.boundingSphere = from.geometry.boundingSphere;
    const m = new THREE.InstancedMesh(g, from.material, KEEP);
    m.count = 0; m.matrixAutoUpdate = false; m.boundingSphere = g.boundingSphere; m.castShadow = from.castShadow; m.receiveShadow = from.receiveShadow; m.name = `${TOWN.name} fences knocked ${UNITS[k][0]}`;
    haze.inAside(m, false);
    scene.add(m);
    pools.set(k, p = { m, inst, next: 0 });
    return p;
  }
  function write(f) {
    Q.setFromAxisAngle(UP, f.yaw); AX.set(1, 0, 0).applyQuaternion(Q); Q2.setFromAxisAngle(AX, f.ang).multiply(Q);
    f.p.m.setMatrixAt(f.at, M.compose(P.set(f.x, f.y, f.z), Q2, Sc.set(f.sx * 0.005, f.sy * 0.005, 0.005)));
    f.p.m.instanceMatrix.needsUpdate = true;
  }
  function knock(h, i, vx, vz, speed) {
    const a = h.items, k = a[i], p = pool(k), at = p.next, col = a[i + 9];
    for (let q = flying.length - 1; q >= 0; q--) if (flying[q].p === p && flying[q].at === at) { if (!flying[q].rest) moving--; flying.splice(q, 1); }
    p.next = (p.next + 1) % KEEP; p.m.count = Math.max(p.m.count, at + 1);
    p.inst.array.set([(col >> 16) & 255, (col >> 8) & 255, col & 255, 60], at * 4); p.inst.needsUpdate = true;
    const push = 0.5 + Math.random() * 0.3, f = { p, at, x: a[i + 1], y: a[i + 2], z: a[i + 3], yaw: a[i + 4], sx: a[i + 6], sy: a[i + 7], ang: 0, vx: vx * push + (Math.random() - 0.5) * 1.5, vy: 1.2 + Math.min(speed, 20) * 0.12 + Math.random(), vz: vz * push + (Math.random() - 0.5) * 1.5, spin: (Math.random() < 0.5 ? -1 : 1) * (3 + Math.random() * 4), turn: (Math.random() - 0.5) * 0.9, rest: false };
    flying.push(f); moving++;
    kit.drop(h, i);
    write(f);
  }
  function tick(car, dt, sound) {
    t += dt;
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw), vx = car.vx * fx + car.vy * rx, vz = car.vx * fz + car.vy * rz, speed = Math.hypot(vx, vz);
    let hit = 0, steel = false, landed = 0;
    if (speed > 0.8) {
      const hl = (car.halfLen || 2.2) + 0.12, hw = (car.halfWid || 0.9) + 0.12, near = kit.near;
      for (let n = 0; n < near.length; n++) {
        const h = near[n], a = h.items;
        if (!a || Math.abs(h.x - car.x) > h.r + 4 || Math.abs(h.z - car.z) > h.r + 4) continue;
        for (let i = 0; i < a.length; i += 11) {
          if (a[i] >= RAIL) continue;                      // (GONE, or a guard rail)
          const dx = a[i + 1] - car.x, dz = a[i + 3] - car.z;
          if (dx * dx + dz * dz > 16 || Math.abs((car.y ?? a[i + 2]) - a[i + 2]) > 2) continue;
          const at = dx * fx + dz * fz, off = dx * rx + dz * rz, panel = a[i] < POST, c = panel ? Math.cos(a[i + 4]) * 1.25 * a[i + 6] : 0, s = panel ? -Math.sin(a[i + 4]) * 1.25 * a[i + 6] : 0;
          let in_ = false;
          for (let e = panel ? -0.96 : 0; e <= 1 && !in_; e += 0.48) { in_ = Math.abs(at + (c * fx + s * fz) * e) < hl && Math.abs(off + (c * rx + s * rz) * e) < hw; if (!panel) break; }
          if (!in_) continue;
          steel = a[i] >= MESH && a[i] !== POST;
          knock(h, i, vx, vz, speed); hit++;
          car.hit = Math.max(car.hit || 0, Math.min(2.5, speed * (a[i] === PILLAR ? 0.12 : 0.07)));
          car.vx *= 0.988;
        }
      }
    }
    if (moving) {
      for (const f of flying) {
        if (f.rest) continue;
        f.vy -= 9.81 * dt; f.x += f.vx * dt; f.y += f.vy * dt; f.z += f.vz * dt; f.ang += f.spin * dt; f.yaw += f.turn * dt;
        const g = world.heightAt(f.x, f.z) + 0.04;
        if (f.y < g) {
          if (f.vy < -2) landed = Math.max(landed, -f.vy);
          f.y = g; f.vy *= -0.2; f.vx *= 0.5; f.vz *= 0.5; f.spin *= 0.5;
          if (Math.abs(f.vy) < 0.5 && Math.hypot(f.vx, f.vz) < 0.3) { f.rest = true; f.ang = Math.PI / 2 * Math.sign(Math.sin(f.ang) || 1); moving--; }
        }
        write(f);
      }
    }
    if (!sound) return;
    if (hit && t - snap > 0.07) { snap = t; const L = Math.min(1.3, (0.35 + speed / 22) * (1 + 0.12 * (hit - 1))); if (steel) sound.rubber?.('post', L); else sound.wood?.('snap', L); }
    if (landed && t - land > 0.05) { land = t; sound.wood?.('land', Math.min(1, landed / 6)); }
  }
  onFences(tick);

  return {
    info: () => ({ ...kit.info(), lines: runs?.size ? [...runs.values()].reduce((n, l) => n + l.length, 0) : 0, down: flying.length }),
    update(car) {
      if (TOWN.squares) { if (asked || (car && (asked = TOWN.away(car)))) kit.update(car); return; }
      if (!asked && car && TOWN.away(car) && world.sectors.size) {
        asked = true;
        const got = {};
        yardLines().then((l) => { got.l = l; }, (err) => { console.warn('yards', err); got.l = null; });
        jobs.add(function* () { yield* sort(got); }, `${TOWN.name} fences laid`);
      }
      kit.update(car);
    },
  };
}
