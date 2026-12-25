// Ahvenisto's drift layout, driven beside the circuit in its stadium (Martin, 23 Dec 2026: "perhaps open the barrier to allow
// for the drift layout too be driven in parallel as well ... can you teach the track layout and details for it"): the course
// of the Drift Masters' round of July 2026, read off the National Land Survey's air photo of that summer
// (tools/fin/ahvenisto-drift.py says from what and how, and writes ahvenisto-drift.json). Up to the foot of the hill it is
// the circuit's own road; from there it goes round the paddock's loop, along the wall on its west side, and back over the
// link to the main straight. Here is what the rest of the circuit has no kind for:
//  - the course's paint, laid with the circuit's own lines by ahvenisto.js's `strip`: both side lines round the loop, the
//    outside zones' outlines, the inside zones' white squares with their number left dark, the finish line, the start boxes;
//  - the course's own newer, darker tarmac over the paddock's old apron, in the ground's tone (`driftTone`);
//  - the red and white barrier outside the loop's left bend: 64 plastic blocks filled with water, 0.88 m a piece and half a metre
//    high, after his four pictures (25 Dec 2026: "the ahvenisto drift white red barrier is more like a plastic one and a bit smaller").
//    `driftBlocks` is the one list of them, for what is drawn and what a car meets alike;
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
// the barrier's blocks from its free end to the concrete wall's: their order as it stood there, how long one is drawn, and a plain
// one across: half its width at a height, foot to top (tools/fin/blender/driftday.py's `waterblock` is the real one)
const ORDER = 'RRRRRWRWRRW' + 'RW'.repeat(23) + 'RWWWRWR';
const LONG = 0.864, FORM = [[0.2, 0], [0.2, 0.09], [0.125, 0.42], [0.142, 0.44], [0.125, 0.51]];
const REDS = [0xee5d55, 0xe85550, 0xf0685f], WHITES = [0xf0eeea, 0xe8e7e4, 0xf3f1ee];
// the inside zones' numbers in cells, five across and seven down over the 2 m square; the ones left dark
const DIGIT = { 2: ['111', '001', '111', '100', '111'], 4: ['101', '101', '111', '001', '001'], 7: ['111', '001', '010', '010', '010'], 9: ['111', '101', '111', '001', '111'] };

// { x, z, yaw, hx, hz, c }: each block's middle, the way it lies, half its length and thickness, its colour. The barrier has a hole for
// good where the rallycross comes through it (rxground.js)
export function driftBlocks() {
  const q = DRIFT.fence, n = ORDER.length, run = [0], out = [];
  for (let k = 1; k < q.length; k++) run.push(run[k - 1] + Math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]));
  const all = run[run.length - 1];
  const at = (d) => { let k = 0; while (k + 2 < q.length && run[k + 1] < d) k++; const f = (d - run[k]) / (run[k + 1] - run[k]); return [q[k][0] + (q[k + 1][0] - q[k][0]) * f, q[k][1] + (q[k + 1][1] - q[k][1]) * f]; };
  for (let k = 0; k < n; k++) {
    const a = at(all * k / n), b = at(all * (k + 1) / n), list = ORDER[k] === 'R' ? REDS : WHITES;
    out.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), hx: all / n / 2, hz: 0.17, c: list[(k * 7) % 3] });
  }
  return out.filter((b) => !boxBlocks(b));
}
export const driftSolids = () => driftBlocks().map(({ x, z, yaw, hx, hz }) => ({ x, z, yaw, hx, hz }));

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

// the barrier's plain form in one piece, on the ground's own heights (`material`: the circuit's concrete, colours at the corners), for a
// page without Blender's blocks (`layBlocks`: with the drift day's things, driftday.js)
export function driftFence(world, material) {
  const pos = [], col = [], idx = [], K = new THREE.Color();
  const quad = (a, b, c, d, f) => { const o = pos.length / 3; pos.push(...a, ...b, ...c, ...d); for (let j = 0; j < 4; j++) col.push(K.r * f, K.g * f, K.b * f); idx.push(o, o + 1, o + 2, o, o + 2, o + 3); };
  for (const { x, z, yaw, c } of driftBlocks()) {
    const tx = Math.cos(yaw), tz = -Math.sin(yaw), l = LONG / 2, A = [x - tx * l, z - tz * l], B = [x + tx * l, z + tz * l], ya = world.heightAt(A[0], A[1]) - 0.01, yb = world.heightAt(B[0], B[1]) - 0.01;
    const at = (p, y, o, h) => [p[0] - tz * o, y + h, p[1] + tx * o];
    K.set(c);
    for (let j = 0; j + 1 < FORM.length; j++) {
      const [w0, h0] = FORM[j], [w1, h1] = FORM[j + 1], s = [0.72, 0.94, 0.8, 1][j];
      quad(at(A, ya, w0, h0), at(B, yb, w0, h0), at(B, yb, w1, h1), at(A, ya, w1, h1), s);
      quad(at(B, yb, -w0, h0), at(A, ya, -w0, h0), at(A, ya, -w1, h1), at(B, yb, -w1, h1), s);
      quad(at(A, ya, -w0, h0), at(A, ya, w0, h0), at(A, ya, w1, h1), at(A, ya, -w1, h1), s * 0.85);
      quad(at(B, yb, w0, h0), at(B, yb, -w0, h0), at(B, yb, -w1, h1), at(B, yb, w1, h1), s * 0.85);
    }
    const [w, h] = FORM[FORM.length - 1];
    quad(at(A, ya, w, h), at(B, yb, w, h), at(B, yb, -w, h), at(A, ya, -w, h), 1);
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
// Blender's blocks (put: life.js's), each a finger's breadth out of line and a degree askew, as they are set down by hand
export function layBlocks(world, put) {
  const H = (x, z) => world.heightAt(x, z), off = (k, s) => { const f = Math.sin(k * 12.9898 + s * 78.233) * 43758.5453; return f - Math.floor(f) - 0.5; };
  driftBlocks().forEach(({ x, z, yaw, c }, k) => {
    const o = off(k, 1) * 0.03, px = x + Math.sin(yaw) * o, pz = z + Math.cos(yaw) * o;
    put('waterblock', px, pz, yaw + off(k, 2) * 0.03, c, 0, H(px, pz) - 0.008, { tip: [(H(px + 0.6, pz) - H(px - 0.6, pz)) / 1.2, (H(px, pz + 0.6) - H(px, pz - 0.6)) / 1.2] });
  });
}

export const nearCone = (car) => Math.abs(car.x - DRIFT.cone[0]) < 150 && Math.abs(car.z - DRIFT.cone[1]) < 150;
export const driftCone = (group, world, sound) => createCones({ group, sound, spots: [[DRIFT.cone[0], DRIFT.cone[1], 0.4]], groundY: (x, z) => world.heightAt(x, z), mid: DRIFT.cone, near: 60, size: 0.8, color: 0xf0875a, footColor: 0xd9703f });
