// Ahvenisto's drift layout, driven beside the circuit in its stadium (Martin, 23 Dec 2026: "perhaps open the barrier to allow
// for the drift layout too be driven in parallel as well ... can you teach the track layout and details for it"): the course
// of the Drift Masters' round of July 2026, read off the National Land Survey's air photo of that summer
// (tools/fin/ahvenisto-drift.py says from what and how, and writes ahvenisto-drift.json). Up to the foot of the hill it is
// the circuit's own road; from there it goes round the paddock's loop, along the wall on its west side, and back over the
// link to the main straight. Here is what the rest of the circuit has no kind for:
//  - the course's paint, laid with the circuit's own lines by ahvenisto.js's `strip`: both side lines round the loop, the
//    outside zones' outlines, the inside zones' white squares with their number left dark, the finish line, the start boxes;
//  - the course's own newer, darker tarmac over the paddock's old apron, in the ground's tone (`driftTone`);
//  - the red and white plastic barrier outside the loop's left bend, 1.4 m a piece;
//  - the cone the slide begins past, which a car knocks over.
// Its concrete walls are runs like the circuit's own (`DRIFT.runs`), built and met with them. The timed lap is as it was:
// nothing of this stands within 3 m of it, and its limits, gates and ground do not know of it (src/race/ahvdrift.js only
// ends a lap quietly when the car has gone off round the loop).
import * as THREE from 'three';
import { metreUV } from '../grain.js';
import { createCones } from '../../race/dragcones.js';
import DRIFT from './ahvenisto-drift.json';
import { boxBlocks } from './rxground.js';

export const DRIFT_RUNS = DRIFT.runs;
const RED = [0.85, 0.45, 0.42], WHITE = [0.93, 0.92, 0.9];
// a piece of the barrier across: half its width at a height, foot to top
const FORM = [[0.24, 0], [0.24, 0.2], [0.12, 0.42], [0.1, 0.8]];
const GAP = 0.03;
// the inside zones' numbers in cells, five across and seven down over the 2 m square; the ones left dark
const DIGIT = { 2: ['111', '001', '111', '100', '111'], 4: ['101', '101', '111', '001', '001'], 7: ['111', '001', '010', '010', '010'], 9: ['111', '101', '111', '001', '111'] };

const piece = (a, b) => ({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: Math.hypot(b[0] - a[0], b[1] - a[1]) / 2, hz: 0.2 });
// (the barrier has a hole for good where the rallycross comes through it: rxground.js)
const standing = (k) => !boxBlocks(piece(DRIFT.fence[k], DRIFT.fence[k + 1]));
export function driftSolids() {
  const q = DRIFT.fence, out = [];
  for (let k = 0; k + 1 < q.length; k++) if (standing(k)) out.push(piece(q[k], q[k + 1]));
  return out;
}

// the course's own newer tarmac, a shade darker and bluer than the paddock's old apron, smooth (the tone's blue: terrain.js `own`)
export const driftTone = (world) => { if (world.vectors) (world.vectors.toneOver ||= []).push({ outer: DRIFT.fresh, tone: 'rgb(148,120,70)' }); };

// strip(points [x, z, the lap's station near it], width): the circuit's painted lines
export function* driftPaint(strip, P) {
  const near = (x, z) => { let bi = 0, bd = 1e9; for (let i = 0; i < P.length; i += 2) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  // (a point at least every metre, so the paint lies on the ground between them; `over`: longer by that at both ends)
  const lay = (pts, w, over = 0) => {
    const out = [];
    for (let k = 0; k + 1 < pts.length; k++) {
      const [ax, az] = pts[k], [bx, bz] = pts[k + 1], l = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(l)), i = near(ax, az);
      const f0 = k ? 0 : -over / l, f1 = k + 2 < pts.length ? 1 : 1 + over / l;
      for (let j = k ? 1 : 0; j <= n; j++) { const f = f0 + (f1 - f0) * j / n; out.push([ax + (bx - ax) * f, az + (bz - az) * f, i]); }
    }
    strip(out, w);
  };
  for (const [w, pts] of DRIFT.lines) lay(pts, w);
  yield;
  // (an outline cut at its corners, each side to the corner's far edge)
  const W = 0.2;
  for (const ring of DRIFT.boxes) {
    const n = ring.length, turn = (k) => { const a = ring[(k + n - 1) % n], b = ring[k], c = ring[(k + 1) % n]; return Math.abs(Math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]))); };
    const corners = ring.map((_, k) => k).filter((k) => turn(k) > 0.7);
    corners.forEach((k, j) => { const e = corners[(j + 1) % corners.length], side = []; for (let q = k; ; q = (q + 1) % n) { side.push(ring[q]); if (q === e) break; } lay(side, W, W / 2); });
  }
  yield;
  for (const [x, z, yaw, num] of DRIFT.squares) {
    const fx = Math.sin(yaw), fz = -Math.cos(yaw), cw = 0.4, ch = 2 / 7, i = near(x, z);
    for (let r = 0; r < 7; r++) {
      const up = 1 - ch * (r + 0.5), dark = (c) => r > 0 && r < 6 && c > 0 && c < 4 && DIGIT[num][r - 1][c - 1] === '1';
      for (let c = 0; c < 5; c++) {
        if (dark(c)) continue;
        const c0 = c;
        while (c < 4 && !dark(c + 1)) c++;
        const at = (u) => [x + fx * up - fz * (u * cw - 1), z + fz * up + fx * (u * cw - 1), i];
        strip([at(c0), at((c0 + c + 1) / 2), at(c + 1)], ch);
      }
    }
  }
  const [a, b] = DRIFT.dashes, l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
  for (let t = 0; t < l; t += 3.4) lay([[a[0] + ux * t, a[1] + uz * t], [a[0] + ux * (t + 2), a[1] + uz * (t + 2)]], 0.15);
}

// the red and white barrier in one piece, on the ground's own heights; `material`: the circuit's concrete (colours at the corners)
export function driftFence(world, material) {
  const q = DRIFT.fence, pos = [], col = [], idx = [];
  const quad = (a, b, c, d, k) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); for (let j = 0; j < 4; j++) col.push(k[0], k[1], k[2]); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  const down = (c, f) => [c[0] * f, c[1] * f, c[2] * f];
  for (let k = 0; k + 1 < q.length; k++) {
    if (!standing(k)) continue;
    const l = Math.hypot(q[k + 1][0] - q[k][0], q[k + 1][1] - q[k][1]), tx = (q[k + 1][0] - q[k][0]) / l, tz = (q[k + 1][1] - q[k][1]) / l, c = k % 2 ? WHITE : RED;
    const A = [q[k][0] + tx * GAP, q[k][1] + tz * GAP], B = [q[k + 1][0] - tx * GAP, q[k + 1][1] - tz * GAP], ya = world.heightAt(A[0], A[1]) - 0.02, yb = world.heightAt(B[0], B[1]) - 0.02;
    const at = (p, y, o, h) => [p[0] - tz * o, y + h, p[1] + tx * o];
    for (let j = 0; j + 1 < FORM.length; j++) {
      const [w0, h0] = FORM[j], [w1, h1] = FORM[j + 1], s = down(c, [0.78, 0.9, 1][j]);      // (dirtier at its foot)
      quad(at(A, ya, w0, h0), at(B, yb, w0, h0), at(B, yb, w1, h1), at(A, ya, w1, h1), s);
      quad(at(B, yb, -w0, h0), at(A, ya, -w0, h0), at(A, ya, -w1, h1), at(B, yb, -w1, h1), s);
      quad(at(A, ya, -w0, h0), at(A, ya, w0, h0), at(A, ya, w1, h1), at(A, ya, -w1, h1), down(s, 0.85));
      quad(at(B, yb, w0, h0), at(B, yb, -w0, h0), at(B, yb, -w1, h1), at(B, yb, w1, h1), down(s, 0.85));
    }
    const [w, h] = FORM[FORM.length - 1];
    quad(at(A, ya, w, h), at(B, yb, w, h), at(B, yb, -w, h), at(A, ya, -w, h), c);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  metreUV(g, 'concrete');
  const m = new THREE.Mesh(g, material);
  m.name = 'ahvenisto drift barrier'; m.matrixAutoUpdate = false;
  return m;
}

export const nearCone = (car) => Math.abs(car.x - DRIFT.cone[0]) < 150 && Math.abs(car.z - DRIFT.cone[1]) < 150;
export const driftCone = (group, world, sound) => createCones({ group, sound, spots: [[DRIFT.cone[0], DRIFT.cone[1], 0.4]], groundY: (x, z) => world.heightAt(x, z), mid: DRIFT.cone, near: 60, size: 0.8, color: 0xf0875a, footColor: 0xd9703f });
