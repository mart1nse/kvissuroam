// Kopli liinid's playground, the beach steps, the lamp masts and the board, with the wear real ones have (Martin, 17 Dec
// 2026: "kopli spawn could use a bit of character and reallifness aswell for the added elements. like palyfround and
// its elements, wooden path etc"). They were plain boxes and rods of one colour each in the place's merged piece.
//
// Light: three merged pieces for all of it (wood, steel, sand), each a Lambert with vertex colours and the game's shared
// grain picture of its kind (src/world/grain.js: no canvas of the place's own, one program for the three); the nuance
// is in the vertex colours (each plank its own shade, worn hollows in the sand under the seats and at the slide's foot,
// rust where steel meets the ground) and in the grain. Built in the place's work-queue job, a step each.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { Parts } from '../../race/landmarks.js';
import { grainy, metreUV } from '../grain.js';

const UP = new THREE.Vector3(0, 1, 0);
const QT = new THREE.Quaternion(), DV = new THREE.Vector3();
// a rod from p to q (3D) of radius r
function rod(p, q, r, sides = 8) {
  DV.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]);
  const len = DV.length(), g = new THREE.CylinderGeometry(r, r, len, sides, 1, true);
  g.applyQuaternion(QT.setFromUnitVectors(UP, DV.normalize()));
  g.translate((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2);
  return g;
}
const BALL = new THREE.SphereGeometry(1, 8, 6);
const ball = (r) => BALL.clone().scale(r, r, r);
// a steady pseudo-random 0..1 from a number
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// colour hex scaled by k and nudged warm (w > 0) or cool
function tint(hex, k, w = 0) {
  const r = ((hex >> 16) & 255) * k * (1 + w), g = ((hex >> 8) & 255) * k, b = (hex & 255) * k * (1 - w);
  const c = (v) => Math.max(0, Math.min(255, Math.round(v)));
  return (c(r) << 16) | (c(g) << 8) | c(b);
}
// smooth noise round 0 (-1..1) in metres, broad
const swell = (s, v) => 0.5 * Math.sin(s * 0.41 + v * 0.17 + 1.3) * Math.cos(v * 0.33 - s * 0.12) + 0.3 * Math.sin(s * 1.37 - v * 0.91) + 0.2 * Math.sin(v * 2.3 + s * 0.7);

// ctx: { group, shadows, F (frame), L, YAW, h (ground with the mound), hb (ground without it), SAND, SAND_GRASS, EDGE, MOUND, SWING, PYRAMID, STEPS, MASTS, BOARD: [s, v] }
export function* kopliPlay(ctx) {
  const { group, shadows, F, L, YAW, h, hb, SAND, SAND_GRASS, EDGE, MOUND, SWING, PYRAMID, STEPS, MASTS, BOARD } = ctx;
  const pw = new Parts(), pm = new Parts();

  // ---- the sand: one grid, its colour from where it lies (worn hollows, the damp foot of the edge, trodden rings)
  const seats = [[SWING[0], SWING[1] - 0.85], [SWING[0], SWING[1] + 0.85]];
  const slideFoot = [MOUND[0] - 0.4, MOUND[1] + 3.3];
  const [es0, ev0] = EDGE[0], [es1, ev1] = EDGE[1], eL = Math.hypot(es1 - es0, ev1 - ev0);
  const lin = (hex) => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };   // (vertex colours are linear)
  const BASE = lin(0xd8c79c), GRASS = lin(0x6d9150), WORN = lin(0x9a8d62);
  // how far inside a grass triangle (m; under 0 outside), its edge frayed
  const tris = SAND_GRASS.map((t) => t.map(([s, v]) => [s, v]));
  const inside = (s, v) => {
    let best = -9;
    for (const t of tris) {
      let d = 9, sign = 0;
      for (let i = 0; i < 3; i++) {
        const a = t[i], b = t[(i + 1) % 3], ex = b[0] - a[0], ev = b[1] - a[1], l = Math.hypot(ex, ev);
        const c = ((s - a[0]) * ev - (v - a[1]) * ex) / l;                     // across the edge, one side +
        sign += c > 0 ? 1 : -1; d = Math.min(d, Math.abs(c));
      }
      best = Math.max(best, Math.abs(sign) === 3 ? d : -d);
    }
    return best;
  };
  const sandRGB = (s, v, out) => {
    let k = 1 + 0.05 * swell(s, v), warm = 0;
    // hollows dug by feet under the seats and at the slide's foot: darker, browner, the sand turned over
    for (const q of seats) { const d = Math.hypot((s - q[0]) / 0.75, (v - q[1]) / 1.15); if (d < 1) { const t = (1 - d * d); k -= 0.2 * t; warm += 0.05 * t; } }
    { const d = Math.hypot(s - slideFoot[0], v - slideFoot[1]) / 1.2; if (d < 1) { const t = 1 - d * d; k -= 0.16 * t; warm += 0.04 * t; } }
    // a trodden ring round the rope pyramid's foot
    { const d = Math.hypot(s - PYRAMID[0], v - PYRAMID[1]); const t = Math.max(0, 1 - Math.abs(d - 2.5) / 0.8); k -= 0.07 * t; }
    // damp and darker along the foot of the steel edge (the path's run-off)
    { const ts = ((s - es0) * (es1 - es0) + (v - ev0) * (ev1 - ev0)) / (eL * eL);
      if (ts > -0.05 && ts < 1.05) { const d = Math.abs(((s - es0) * (ev1 - ev0) - (v - ev0) * (es1 - es0)) / eL); if (d < 1.1) k -= 0.1 * (1 - d / 1.1); } }
    // a few drifts of paler, dry, wind-sorted sand
    k += 0.05 * Math.max(0, Math.sin(s * 0.53 - v * 0.29) * Math.sin(v * 0.47 + s * 0.11) - 0.4);
    let r = BASE[0] * k * (1 + warm), g = BASE[1] * k, b = BASE[2] * k * (1 - warm * 2);
    // the grass triangles: frayed at the edge, worn yellow-brown where feet cut the corner, patchy inside
    const din = inside(s, v) + 0.35 * swell(s * 1.7, v * 1.7);
    if (din > -0.4) {
      const w = Math.min(1, (din + 0.4) / 1.1), worn = Math.max(0, 1 - din / 1.6) * 0.6, gk = 1 + 0.1 * swell(s * 0.9 + 3, v * 0.9);
      const gr = (GRASS[0] + (WORN[0] - GRASS[0]) * worn) * gk, gg = (GRASS[1] + (WORN[1] - GRASS[1]) * worn) * gk, gb = (GRASS[2] + (WORN[2] - GRASS[2]) * worn) * gk;
      r += (gr - r) * w; g += (gg - g) * w; b += (gb - b) * w;
    }
    out[0] = r; out[1] = g; out[2] = b;
  };
  const sandMat = grainy(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), 'stone');
  const rgb = [0, 0, 0];
  {
    const q = SAND, NU = 50, NV = 38, pos = [], col = [], idx = [];
    for (let j = 0; j <= NV; j++) {
      const tv = j / NV, a = [q[0][0] + (q[3][0] - q[0][0]) * tv, q[0][1] + (q[3][1] - q[0][1]) * tv], b = [q[1][0] + (q[2][0] - q[1][0]) * tv, q[1][1] + (q[2][1] - q[1][1]) * tv];
      for (let i = 0; i <= NU; i++) {
        const tu = i / NU, s = a[0] + (b[0] - a[0]) * tu, v = a[1] + (b[1] - a[1]) * tu, [x, z] = L(s, v);
        pos.push(x, hb(x, z) + 0.064, z);
        sandRGB(s, v, rgb); col.push(rgb[0], rgb[1], rgb[2]);
        if (i < NU && j < NV) { const o = j * (NU + 1) + i; idx.push(o, o + NU + 1, o + 1, o + 1, o + NU + 1, o + NU + 2); }
      }
      if (jobs.late()) yield;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals();
    // (the grid's winding: face up whatever the frame's handedness)
    if (g.attributes.normal.getY(0) < 0) { for (let k = 0; k < idx.length; k += 3) { const t = idx[k + 1]; idx[k + 1] = idx[k + 2]; idx[k + 2] = t; } g.setIndex(idx); g.computeVertexNormals(); }
    metreUV(g, 'stone', 0.55);
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, sandMat);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    group.add(m);
  }
  yield;
  // the mound: the dome the wheels feel, drawn on the ground's own heights, in the same sand
  {
    const [mx, mz] = L(MOUND[0], MOUND[1]), MR = MOUND[2];
    const pts = [];
    for (let k = 9; k >= 0; k--) pts.push(new THREE.Vector2(MR * k / 8, 0));   // (one ring past the foot)
    const g = new THREE.LatheGeometry(pts, 20), a = g.attributes.position, col = new Float32Array(a.count * 3);
    for (let k = 0; k < a.count; k++) {
      const x = mx + a.getX(k), z = mz + a.getZ(k);
      a.setXYZ(k, x, h(x, z) + 0.06, z);
      const [s, v] = F.sv(x, z);
      sandRGB(s, v, rgb);
      // the top scuffed pale by climbing feet, the slide's side worn darker
      const r = Math.hypot(x - mx, z - mz) / MR, lift = 1 + 0.06 * Math.max(0, 0.6 - r);
      col[k * 3] = rgb[0] * lift; col[k * 3 + 1] = rgb[1] * lift; col[k * 3 + 2] = rgb[2] * lift;
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.computeVertexNormals();
    metreUV(g, 'stone', 0.55);
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, sandMat);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    group.add(m);
    // a rubber pad on its top, its edge a ring of darker rubber
    const pad = (rMax, lift, hex) => {
      const pp = [];
      for (let k = 4; k >= 0; k--) pp.push(new THREE.Vector2(rMax * k / 4, 0));
      const gg = new THREE.LatheGeometry(pp, 16), aa = gg.attributes.position;
      for (let k = 0; k < aa.count; k++) { const x = mx + aa.getX(k), z = mz + aa.getZ(k); aa.setXYZ(k, x, h(x, z) + lift, z); }
      gg.computeVertexNormals();
      pm.add(gg, hex, 0, 0, 0);
      gg.dispose();
    };
    pad(0.78, 0.085, 0x7a2522);
    pad(0.7, 0.095, 0xb33028);
  }
  yield;

  // ---- the slide: a stainless bed down the mound's east side with rolled lips, a start bar at the top, a run-out
  {
    const ss = MOUND[0] - 0.4, on = (v, up = 0.05) => { const [x, z] = L(ss, v); return [x, h(x, z) + up, z]; };
    const N = 6, v0 = MOUND[1] + 0.5, step = 0.48;
    for (let k = 0; k < N; k++) {
      const a = on(v0 + k * step), b = on(v0 + (k + 1) * step);
      const len = Math.hypot(b[0] - a[0], b[2] - a[2]), pitch = Math.atan2(a[1] - b[1], len), L3 = Math.hypot(len, a[1] - b[1]) + 0.02;
      const cx = (a[0] + b[0]) / 2, cy = (a[1] + b[1]) / 2, cz = (a[2] + b[2]) / 2;
      // (the bed polished in the middle where it is sat on, duller at its sides)
      pm.add(new THREE.BoxGeometry(0.36, 0.03, L3).rotateX(-pitch), 0xd4d9de, cx, cy, cz, YAW - Math.PI / 2);
      for (const sgn of [-1, 1]) {
        pm.add(new THREE.BoxGeometry(0.13, 0.03, L3).rotateX(-pitch).translate(sgn * 0.245, 0.005, 0), 0xb3b9bf, cx, cy, cz, YAW - Math.PI / 2);
        pm.add(new THREE.BoxGeometry(0.04, 0.2, L3).rotateX(-pitch).translate(sgn * 0.33, 0.08, 0), 0xa9afb6, cx, cy, cz, YAW - Math.PI / 2);
      }
      // the lips: a rod along each side's top
      for (const sgn of [-1, 1]) {
        const off = (p) => { const q = L(sgn * 0.33, 0), o = L(0, 0); return [p[0] + q[0] - o[0], p[1] + 0.19, p[2] + q[1] - o[1]]; };
        pm.add(rod(off(a), off(b), 0.03, 6), 0xc2c8ce, 0, 0, 0);
      }
    }
    // the run-out on the sand and its two feet in concrete
    const e = on(v0 + N * step, 0.08), f = on(v0 + N * step + 0.6, 0.08);
    pm.box(0.66, 0.04, 0.6, 0xb3b9bf, (e[0] + f[0]) / 2, (e[1] + f[1]) / 2, (e[2] + f[2]) / 2, YAW);
    // the top: two posts and a bar to hold before letting go
    const t = on(v0 - 0.05);
    for (const sgn of [-1, 1]) {
      const [x, z] = L(ss + sgn * 0.36, v0 - 0.05), y = h(x, z);
      pm.add(rod([x, y - 0.1, z], [x, y + 0.75, z], 0.03), 0xb12d27, 0, 0, 0);
      pm.add(ball(0.045), 0xa02823, x, y + 0.76, z);
    }
    { const [xa, za] = L(ss - 0.36, v0 - 0.05), [xb, zb] = L(ss + 0.36, v0 - 0.05); pm.add(rod([xa, t[1] + 0.6, za], [xb, t[1] + 0.6, zb], 0.025), 0xb12d27, 0, 0, 0); }
  }
  yield;

  // ---- the swings: two A-frames of painted steel tube on concrete feet, the beam clamped on top, braces, hangers,
  // chains of short links, rubber seats that sag, the rubber tiles under them
  {
    const [x, z] = L(...SWING), y = h(x, z), Hs = 2.6;
    const RED = 0xb8362e;
    for (const e of [-2.1, 2.1]) {
      const top = L(SWING[0], SWING[1] + e), feet = [];
      for (const d of [-0.85, 0.85]) {
        const f = L(SWING[0] + d, SWING[1] + e), gy = h(f[0], f[1]);
        feet.push([f[0], gy, f[1]]);
        // the leg, its paint a touch faded towards the top, rust and dirt at the foot
        pm.add(rod([f[0], gy + 0.35, f[1]], [top[0], y + Hs - 0.05, top[1]], 0.045), tint(RED, 1.0 - 0.04 * hash(d + e)), 0, 0, 0);
        pm.add(rod([f[0], gy - 0.05, f[1]], [f[0] + (top[0] - f[0]) * 0.13, gy + 0.36, f[1] + (top[1] - f[1]) * 0.13], 0.046), 0x6e3a26, 0, 0, 0);
        pm.box(0.28, 0.1, 0.28, 0xa9a69e, f[0], gy + 0.02, f[1], YAW + 0.3 * hash(e * d));                      // the concrete foot
      }
      // the brace between the legs at a third of the height
      const k = 0.33, bp = feet.map((ft) => [ft[0] + (top[0] - ft[0]) * k, ft[1] + (y + Hs - ft[1]) * k, ft[2] + (top[1] - ft[2]) * k]);
      pm.add(rod(bp[0], bp[1], 0.03), RED, 0, 0, 0);
      // the clamp where the legs meet the beam, and its bolts
      pm.box(0.3, 0.2, 0.18, 0x8f2a24, top[0], y + Hs - 0.02, top[1], YAW);
      for (const b of [-0.09, 0.09]) { const q = L(SWING[0] + b, SWING[1] + e); pm.add(ball(0.025), 0x9ba0a6, q[0] - F.V[0] * 0.09, y + Hs - 0.02, q[1] - F.V[1] * 0.09); }
    }
    const b0 = L(SWING[0], SWING[1] - 2.25), b1 = L(SWING[0], SWING[1] + 2.25);
    pm.add(rod([b0[0], y + Hs, b0[1]], [b1[0], y + Hs, b1[1]], 0.06), 0xb23129, 0, 0, 0);
    for (const q of [b0, b1]) pm.add(ball(0.062), 0x8f2a24, q[0], y + Hs, q[1]);                        // the beam's caps
    // the tiles under the seats: rubber, each its own grey, a hair apart, one curling at a corner
    for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) {
      const ts = SWING[0] - 0.6 + j * 1.2, tv = SWING[1] - 2.0 + i * 1.0, [tx, tz] = L(ts, tv), k = 0.86 + 0.16 * hash(i * 7 + j);
      pm.box(1.17, 0.04, 0.97, tint(0x62686a, k, 0.02 * (hash(i + j * 3) - 0.5)), tx, h(tx, tz) + 0.06 + (i === 3 && j === 1 ? 0.012 : 0), tz, YAW);
    }
    for (const e of [-0.85, 0.85]) {
      const q = L(SWING[0], SWING[1] + e);
      // the hangers on the beam, the chains as links, the seat
      for (const d of [-0.2, 0.2]) {
        const top = L(SWING[0] + d * 0.4, SWING[1] + e), bot = L(SWING[0] + d, SWING[1] + e);
        pm.box(0.07, 0.09, 0.05, 0x3c3f44, top[0], y + Hs - 0.1, top[1], YAW);
        const ya = y + Hs - 0.15, yb = y + 0.56, n = 16;
        for (let l = 0; l < n; l++) {
          const t0 = l / n, t1 = (l + 1) / n, link = (t) => [top[0] + (bot[0] - top[0]) * t, ya + (yb - ya) * t, top[1] + (bot[1] - top[1]) * t];
          const a = link(t0), b = link(t1);
          pm.add(rod(a, b, l % 2 ? 0.009 : 0.014, 4), l % 2 ? 0x5a5e63 : 0x6e7378, 0, 0, 0);
        }
      }
      // the seat: a rubber strap sagging in the middle, its two steel ends
      const sy = y + 0.48;
      pm.box(0.16, 0.035, 0.19, 0x202225, ...pos3(L, SWING[0] - 0.16, SWING[1] + e, sy + 0.015), YAW);
      pm.box(0.16, 0.035, 0.19, 0x202225, ...pos3(L, SWING[0] + 0.16, SWING[1] + e, sy + 0.015), YAW);
      pm.box(0.18, 0.035, 0.19, 0x1c1d20, q[0], sy, q[1], YAW);
      for (const d of [-0.21, 0.21]) pm.box(0.04, 0.09, 0.21, 0x8d9298, ...pos3(L, SWING[0] + d, SWING[1] + e, sy + 0.04), YAW);
    }
  }
  yield;

  // ---- the rope pyramid: the mast with its cap, four ropes from the anchors to the top, rings of rope round it, a
  // knot where a ring crosses a rope, the anchor plates
  {
    const [x, z] = L(...PYRAMID), y = h(x, z), Hp = 4.2, R = 2.0;
    pm.add(new THREE.CylinderGeometry(0.07, 0.09, Hp + 0.3, 10), 0xb8bec4, x, y + (Hp + 0.3) / 2, z);
    pm.add(ball(0.12), 0xa82e28, x, y + Hp + 0.33, z);
    pm.add(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 10), 0x7a7f85, x, y + Hp - 0.02, z);            // the rope head
    pm.add(new THREE.CylinderGeometry(0.2, 0.24, 0.12, 10), 0xa6a39b, x, y + 0.04, z);                   // the mast's collar in the sand
    const cs = [[-R, -R], [R, -R], [R, R], [-R, R]].map(([ds, dv]) => L(PYRAMID[0] + ds, PYRAMID[1] + dv));
    const ROPE = 0xae3a33;
    for (const c of cs) pm.add(rod([c[0], y + 0.12, c[1]], [x, y + Hp, z], 0.035, 6), ROPE, 0, 0, 0);
    for (const k of [0.22, 0.44, 0.66, 0.84]) {
      const rr = cs.map((c) => [x + (c[0] - x) * (1 - k), y + 0.12 + (Hp - 0.12) * k, z + (c[1] - z) * (1 - k)]);
      for (let i = 0; i < 4; i++) {
        // (each side of a ring sags a little between the ropes)
        const a = rr[i], b = rr[(i + 1) % 4], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.06 * (1 - k), (a[2] + b[2]) / 2];
        pm.add(rod(a, m, 0.022, 5), ROPE, 0, 0, 0); pm.add(rod(m, b, 0.022, 5), ROPE, 0, 0, 0);
        pm.add(ball(0.05), 0x8c8f94, a[0], a[1], a[2]);                                                   // the clamp at the crossing
      }
    }
    for (const c of cs) {
      const gy = h(c[0], c[1]);
      pm.box(0.32, 0.16, 0.32, 0x8a8c8e, c[0], gy + 0.06, c[1], YAW);
      pm.add(new THREE.TorusGeometry(0.07, 0.018, 4, 8), 0x6f7378, c[0], gy + 0.12, c[1], YAW);
    }
  }
  yield;

  // ---- the long edge along the path: weathering steel in plates, each its own rust, a darker cap and streaks at the foot
  {
    const n = 8, a = L(...EDGE[0]), b = L(...EDGE[1]), dx = (b[0] - a[0]) / n, dz = (b[1] - a[1]) / n, yaw = Math.atan2(-dz, dx), len = Math.hypot(dx, dz);
    for (let i = 0; i < n; i++) {
      const x = a[0] + dx * (i + 0.5), z = a[1] + dz * (i + 0.5), g = (h(a[0] + dx * i, a[1] + dz * i) + h(a[0] + dx * (i + 1), a[1] + dz * (i + 1))) / 2;
      const k = 0.88 + 0.2 * hash(i * 3.1), c = tint(0x7b4a2c, k, 0.05 * (hash(i) - 0.5));
      pm.box(len - 0.012, 0.7, 0.22, c, x, g + 0.15, z, yaw);
      pm.box(len - 0.012, 0.025, 0.24, tint(c, 0.72), x, g + 0.51, z, yaw);
      pm.box(len - 0.012, 0.1, 0.235, tint(c, 0.78, 0.04), x, g - 0.13, z, yaw);                          // rust run at the foot
    }
  }
  yield;

  // ---- the wooden steps to the beach: a frame under each tread, planks across it each of its own weathered shade,
  // a nosing board at the front, stringers at the sides, the nails' dark rows
  const WOOD = [0xa59b8b, 0x9a8b77, 0x8e816e, 0xb1a690, 0x968a7c, 0xa39079];
  for (const [[s, v], [ds, dv], n] of STEPS) {
    const yaw = Math.atan2(-(F.U[1] * ds + F.V[1] * dv), F.U[0] * ds + F.V[0] * dv);
    const ax = Math.cos(yaw), az = -Math.sin(yaw);                                                         // local x: down the steps
    for (let k = 0; k < n; k++) {
      const c = [s + ds * 1.45 * k, v + dv * 1.45 * k], [x, z] = L(...c);
      let gMax = -Infinity, gMin = Infinity;
      for (const a of [-0.75, 0, 0.75]) for (const b of [-1.05, 0, 1.05]) {
        const q = L(c[0] + ds * a - dv * b, c[1] + dv * a + ds * b), g = h(q[0], q[1]);
        gMax = Math.max(gMax, g); gMin = Math.min(gMin, g);
      }
      const y = gMax + 0.14, y0 = gMin - 0.15, top = y - 0.045;
      pw.box(1.42, top - y0, 2.0, 0x6d6152, x, (top + y0) / 2, z, yaw);                                  // the frame, dark in its shade
      for (const sg of [-1, 1]) pw.box(1.5, top - y0 + 0.02, 0.05, tint(0x857865, 0.95 + 0.1 * hash(k + sg)), x - az * sg * 1.03, (top + y0) / 2 + 0.01, z + ax * sg * 1.03, yaw);
      for (let i = 0; i < 6; i++) {
        const e = -0.625 + i * 0.25, sh = WOOD[Math.floor(hash(k * 13 + i * 7 + s) * WOOD.length)], cup = (i === 0 ? 0.008 : 0) + 0.004 * hash(i + k * 5);
        pw.box(0.22, 0.045, 2.1, tint(sh, 0.94 + 0.12 * hash(i * 3 + k)), x + ax * e, top + 0.0225 + cup, z + az * e, yaw);
      }
      // the nosing: the front edge worn paler, the board under it darker
      pw.box(0.05, 0.03, 2.1, 0xb9ae98, x + ax * 0.73, top + 0.03, z + az * 0.73, yaw);
      pw.box(0.03, Math.min(0.3, top - y0), 2.06, 0x5f5547, x + ax * 0.74, top - Math.min(0.3, top - y0) / 2, z + az * 0.74, yaw);
    }
    if (jobs.late()) yield;
  }
  yield;

  // ---- lamp masts: black, slim, a flat round head; a flange on bolts at the foot, its door, a ring of dirt
  for (const [s, v] of MASTS) {
    const [x, z] = L(s, v), y = h(x, z);
    pm.add(new THREE.CylinderGeometry(0.06, 0.09, 6.6, 10), 0x1d1e21, x, y + 3.3, z);
    pm.add(new THREE.CylinderGeometry(0.42, 0.42, 0.07, 16), 0x1d1e21, x, y + 6.62, z);
    pm.add(new THREE.CylinderGeometry(0.34, 0.34, 0.02, 16), 0xe8e6dc, x, y + 6.575, z);
    pm.add(new THREE.CylinderGeometry(0.43, 0.42, 0.015, 16), 0x2c2d31, x, y + 6.66, z);                 // the head's lid
    pm.box(0.24, 0.24, 0.24, 0xc9c6bd, x, y + 0.12, z);                                                    // the plinth
    pm.box(0.2, 0.02, 0.2, 0x26272a, x, y + 0.25, z);                                                      // the flange
    for (const [a, b] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) pm.box(0.025, 0.03, 0.025, 0x4a4b4f, x + a * 0.075, y + 0.27, z + b * 0.075);
    pm.box(0.05, 0.28, 0.025, 0x2a2b2f, x - F.V[0] * 0.085, y + 0.7, z - F.V[1] * 0.085, YAW);          // the door
    pm.box(0.26, 0.02, 0.26, 0x8d877a, x, y + 0.245, z);                                                   // dirt on the plinth's top
  }
  yield;

  // ---- the information board by the square: posts, a frame, a pale map behind a plate, the dirt splashed up the posts
  {
    const [bs, bv] = BOARD, [x, z] = L(bs, bv), y = h(x, z);
    for (const e of [-0.6, 0.6]) {
      const q = L(bs + e, bv);
      pm.box(0.08, 1.7, 0.08, 0x2a2c30, q[0], y + 0.85, q[1], YAW);
      pm.box(0.085, 0.18, 0.085, 0x4a4540, q[0], y + 0.09, q[1], YAW);
      pm.add(ball(0.05), 0x2a2c30, q[0], y + 1.72, q[1]);
    }
    pm.box(1.4, 0.9, 0.06, 0x2a2c30, x, y + 1.45, z, YAW);
    pm.box(1.3, 0.8, 0.02, 0xe7e2d2, x - F.V[0] * 0.04, y + 1.45, z - F.V[1] * 0.04, YAW);
    // the map on it: the sea, the shore, the paths
    pm.box(1.24, 0.3, 0.004, 0x9cb7c4, x - F.V[0] * 0.052, y + 1.66, z - F.V[1] * 0.052, YAW);
    pm.box(1.24, 0.05, 0.004, 0xd9c99a, x - F.V[0] * 0.053, y + 1.5, z - F.V[1] * 0.053, YAW);
    pm.box(0.5, 0.03, 0.004, 0xb9564a, ...pos3(L, bs - 0.3, bv - 0.053, y + 1.3), YAW);
    pm.box(0.03, 0.3, 0.004, 0xb9564a, ...pos3(L, bs + 0.15, bv - 0.053, y + 1.27), YAW);
    pm.box(1.44, 0.06, 0.1, 0x2a2c30, x, y + 1.93, z, YAW);                                              // the little roof
  }
  yield;

  // ---- the pieces
  const put = (P, kind, metres) => {
    const m = P.mesh(grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), kind));
    if (!m) return;
    metreUV(m.geometry, kind, metres);
    m.geometry.computeBoundingSphere();
    m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false;
    group.add(still(m));
  };
  put(pw, 'wood', 1.1);
  yield;
  put(pm, 'metal', 0.9);
}
// [x, y, z] of (s, v) at height y
function pos3(L, s, v, y) { const [x, z] = L(s, v); return [x, y, z]; }
