// Ahvenisto's tarmac as one that has been driven on since 1967 (Martin, 22 Dec 2026: "list the 10 things that would make the
// whole track experience more life-like ... tackle any part of the surface (tarmac grass, everything)"; his photos: a dark
// rubbered groove against pale tarmac, long curved marks across it, resurfaced stretches with a sealed joint round them,
// white lines worn through where the cars run over them). Three things, called by ahvenisto.js while it builds:
//  createAhvenistoLine: the worn line, the tyre marks to the bent rails and the doughnuts (public/data/hml/
//    ahvenisto-line.json, tools/fin/ahvenisto-line.py), drawn as every lap's line is (src/race/lapline.js);
//  tarmacHistory: into the wear's one mesh, resurfaced stretches with their joints, oil and the grit thrown over it, the
//    crumbs of rubber beside the line, the grid's own oil spots and launch marks, old painted lines gone grey;
//  oldPaint: the white lines worn by the wheels, each point's own age (a place's own program, made with the rest).
// All of it only looks: nothing here is asked by the physics. ?finline=0 leaves the three out, ?pline=0 the line alone.
import * as THREE from 'three';
import { DATA } from '../../city.js';
import { createLapLine } from '../../race/lapline.js';
import { SURFACE } from '../data.js';
import RAILS from './rails.js';
import { RX_FRONT, RX_FRONT_GLSL } from '../rxfront.js';

export const LINE_ON = !/[?&]finline=0/.test(location.search);

// lap: src/race/ahvenisto.json; floor(x, z, i): the road's top near lap point i, on the bridge's deck where the lap is on it
export function createAhvenistoLine(group, world, lap, HW, floor) {
  const P = lap.pts, N = P.length;
  // the lap point nearest (x, z) within 45 points of i, its distance kept in `away` (the lap crosses itself, so never farther)
  // (asked for every corner of every mark, 91 lists of two each time: the points stand in one plain list now, and every
  // fifth is looked at first, then the four to each side of the best. Two metres apart, they cannot hide a nearer one)
  let away = 0;
  const XZ = new Float64Array(N * 2);
  for (let i = 0; i < N; i++) { XZ[i * 2] = P[i][0]; XZ[i * 2 + 1] = P[i][1]; }
  const near = (x, z, i) => {
    let b = 0, bd = 1e18;
    for (let k = -45; k <= 45; k += 5) { const j = (i + k + N) % N * 2, dx = XZ[j] - x, dz = XZ[j + 1] - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; b = k; } }
    const lo = Math.max(-45, b - 4), hi = Math.min(45, b + 4); let c = b;
    for (let k = lo; k <= hi; k++) { const j = (i + k + N) % N * 2, dx = XZ[j] - x, dz = XZ[j + 1] - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; c = k; } }
    away = Math.sqrt(bd);
    return (i + c + N) % N;
  };
  // how much hard ground, and how much grass, gravel or earth, round a point: four reads half a metre apart, so an edge is soft
  let lx = NaN, lz = NaN, hard = 0, loose = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; hard = 0; loose = 0;
    for (let k = 0; k < 4; k++) {
      const s = world.surfaceAt(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (s === SURFACE.PAVED) hard += 0.25; else if (s === SURFACE.GRASS || s === SURFACE.GRAVEL || s === SURFACE.DIRT) loose += 0.25;
    }
  };
  return createLapLine(group, {
    lap, url: `${DATA}ahvenisto-line.json`, label: 'ahvenisto line',
    // (a mark may run 30 m on from the point it starts at, off the road to a rail or round the drift loop: on the road its
    // own level, past it the ground's)
    y: (x, z, i) => { const j = near(x, z, i); return away < HW[j] + 5 ? floor(x, z, j) : world.heightAt(x, z); },
    share: (x, z) => { read(x, z); return hard; }, soil: (x, z) => { read(x, z); return loose; },
    ready: (x, z) => world.ready(x, z),
    rubber: [0.58, 0.58, 0.6], tyre: [0.5, 0.5, 0.52], core: 1.3, drop: Infinity,
  });
}

// how sharply the road turns at each lap point, signed: + to the right of the way driven (rad over the 10 m either side)
export function bends(P) {
  const N = P.length, out = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i + N - 5) % N], b = P[i], c = P[(i + 5) % N];
    out[i] = Math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]));
  }
  return out;
}
// the bends' middles, sharpest first, none within 24 points of a sharper one
export function apexes(turn) {
  const N = turn.length, out = [];
  for (let i = 0; i < N; i++) {
    const t = Math.abs(turn[i]);
    if (t < 0.1) continue;
    let top = true;
    for (let k = 1; k <= 24 && top; k++) if (Math.abs(turn[(i + k) % N]) > t || Math.abs(turn[(i + N - k) % N]) >= t) top = false;
    if (top) out.push(i);
  }
  return out.sort((a, b) => Math.abs(turn[b]) - Math.abs(turn[a]));
}

// d: { P, HW, rnd, at(s, o) -> [x, z, i], along(sa, sb, o, step), ribbon(pts, w, F, kind, taper), grid: [[t, lat] boxes -> at] }
// (NORM points to the lap's +1 side; `right` is that side's sign for a point's own right hand)
export function* tarmacHistory({ P, HW, NORM, rnd, at, along, ribbon, boxes, late }) {
  const N = P.length, turn = bends(P), tops = apexes(turn);
  // which sign of the offset o lies to the right of the way driven
  const right = (() => { const a = P[0], b = P[1], n = NORM[0]; return (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0] > 0 ? 1 : -1; })();
  const JOINT = [0.55, 0.55, 0.58], NEW = [0.8, 0.8, 0.83], OLD = [1.13, 1.12, 1.09], OIL = [0.7, 0.7, 0.73], GRIT = [1.16, 1.13, 1.06];
  // a stretch laid anew from offset o0 to o1: in strips 2 m wide at most, so it lies on the road's own tilt, and its joints
  const carpet = (sa, sb, o0, o1, F) => {
    const n = Math.max(1, Math.ceil((o1 - o0) / 2.2)), w = (o1 - o0) / n;
    for (let k = 0; k < n; k++) ribbon(along(sa, sb, o0 + w * (k + 0.5), 1), w, F, 9);
    for (const o of [o0, o1]) if (Math.abs(o) < HW[Math.floor(sa) % N] - 0.4) ribbon(along(sa, sb, (q) => o + 0.03 * Math.sin(q * 2.1), 1), 0.13, JOINT, 1);
    for (const s of [sa, sb]) { const pts = []; for (let k = 0; k <= 6; k++) pts.push(at(s, o0 + (o1 - o0) * k / 6)); ribbon(pts, 0.15, JOINT, 1); }
  };
  // before the three sharpest bends the braking zone laid anew across the whole road, where it breaks up first
  for (const i of tops.slice(0, 3)) { const s1 = i - 6 - rnd() * 4, s0 = s1 - 13 - rnd() * 9; if (s0 > 1) { const h = HW[i] - 0.12; carpet(s0, s1, -h, h, NEW); } }
  yield;
  // and half the road here and there, newer or older than the rest
  for (let k = 0; k < 9; k++) {
    const s0 = (k + 0.2 + rnd() * 0.5) * (N - 60) / 9, s1 = s0 + 8 + rnd() * 24, side = rnd() < 0.5 ? 1 : -1, h = Math.min(HW[Math.floor(s0) % N], HW[Math.floor(s1) % N]) - 0.12;
    if (s0 > 78 && s0 < 96) continue;                                       // (the tunnel's deck)
    if (side > 0) carpet(s0, s1, 0.05 + rnd() * 0.4, h, rnd() < 0.45 ? OLD : NEW); else carpet(s0, s1, -h, -0.05 - rnd() * 0.4, rnd() < 0.45 ? OLD : NEW);
    if (late()) yield;
  }
  // a round stain: a ribbon whose width swells and closes again
  const stain = (s, o, len, w, F, wob = 0) => {
    const pts = [], n = Math.max(5, Math.round(len / 0.35));
    for (let k = 0; k <= n; k++) pts.push(at(s + (len / 2) * k / n, o + wob * Math.sin(k * 0.9 + s)));
    ribbon(pts, w, F, 1, true);
  };
  // oil: where an engine let go, a trail that begins thin, a pool where the car was pushed off, and the pale grit swept over it
  for (const [s, side] of [[172, 1], [417, -1], [686, 1], [905, -1], [1188, 1], [1342, -1]]) {
    const h = HW[s % N], o = side * h * (0.25 + rnd() * 0.3), wob = rnd() * 6;
    ribbon(along(s, s + 14 + rnd() * 10, (q) => o + 0.16 * Math.sin((q - s) * 0.8 + wob) + (q - s) * 0.045 * side, 0.5), 0.3, [0.74, 0.74, 0.77], 1);
    const e = s + 16, oe = o + 0.75 * side;
    for (let k = 0; k < 4; k++) stain(e + rnd() * 5 - 1, oe + (rnd() - 0.5) * 2.2, 3 + rnd() * 5, 1.2 + rnd() * 1.6, GRIT, 0.12);
    for (let k = 0; k < 3; k++) stain(e + rnd() * 3, oe + (rnd() - 0.5) * 1.2, 0.7 + rnd() * 1.3, 0.5 + rnd() * 0.6, OIL, 0.05);
    if (late()) yield;
  }
  // crumbs of rubber thrown off the line: from the middle of each bend out along its outside, thinner the farther it goes
  for (const i of tops) {
    const out = -Math.sign(turn[i]) * right, sharp = Math.min(1, Math.abs(turn[i]) * 2.2);
    const s0 = i - 6, s1 = i + 16 + rnd() * 10;
    ribbon(along(s0, s1, (q) => out * (HW[(Math.floor(q) + N) % N] * 0.72), 1), 2.2, [0.52 + 0.18 * (1 - sharp), 0.52 + 0.18 * (1 - sharp), 0.55 + 0.18 * (1 - sharp)], 7);
    if (late()) yield;
  }
  // moss where water stands and nobody drives: along the foot of the walls, and green-dark seams a little out from it
  const near = (x, z) => { let bi = 0, bd = 1e9; for (let i = 0; i < N; i++) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  for (const run of RAILS.runs) {
    if (run.kind !== 'wall') continue;
    const q = run.pts;
    for (let k = 0; k + 1 < q.length; k++) {
      const [ax, az] = q[k], l = Math.hypot(q[k + 1][0] - ax, q[k + 1][1] - az) || 1, ux = (q[k + 1][0] - ax) / l, uz = (q[k + 1][1] - az) / l;
      for (let u = rnd() * 5; u < l; u += 2 + rnd() * 7) for (const off of [-1, 1]) {
        if (rnd() < 0.45) continue;
        const len = 1 + rnd() * 3.4, o = off * (0.24 + rnd() * 0.12), pts = [], deep = 0.62 + rnd() * 0.2, i = near(ax + ux * u, az + uz * u);
        for (let j = 0; j <= 7; j++) { const x = ax + ux * (u + len * j / 7) - uz * o, z = az + uz * (u + len * j / 7) + ux * o; pts.push([x, z, i]); }
        ribbon(pts, 0.2 + rnd() * 0.3, [deep, deep + 0.13, deep - 0.1], 1, true);
      }
      if (late()) yield;
    }
  }
  // the grid: each box its oil spots under the nose and two short black marks where a car left it
  for (let k = 0; k < boxes.length; k++) {
    const at2 = boxes[k];
    for (let n = 0; n < 2; n++) { const t = -0.5 - rnd() * 1.6, o = (rnd() - 0.5) * 1.1, len = 0.25 + rnd() * 0.5, pts = []; for (let q = 0; q <= 5; q++) pts.push(at2(t - len * q / 5, o)); ribbon(pts, 0.2 + rnd() * 0.25, [0.66, 0.66, 0.69], 1, true); }
    if (rnd() < 0.7) {
      const len = 3 + rnd() * 9, dark = 0.62 + rnd() * 0.22, drift = (rnd() - 0.5) * 0.5;
      for (const sg of [-1, 1]) { const pts = []; for (let q = 0; q <= 8; q++) pts.push(at2(-3.2 + len * q / 8, sg * 0.72 + drift * (q / 8) ** 2)); ribbon(pts, 0.23, [dark, dark, dark + 0.02], 2); }
    }
    // (and last year's box, painted over in grey a little beside this one)
    if (rnd() < 0.5) { const pts = []; for (let q = 0; q <= 6; q++) pts.push(at2(0.55, -1.1 + 2.2 * q / 6)); ribbon(pts, 0.16, [0.84, 0.84, 0.86], 1); }
    if (late()) yield;
  }
}

// How worn the white line is at lap point s on the side given (+1, -1), 0 new to 1 gone: over the inside of each bend and
// out where the cars run wide after it, and everywhere a little, in stretches of its own.
export function paintAge(P, NORM) {
  const N = P.length, turn = bends(P), age = { 1: new Float32Array(N), '-1': new Float32Array(N) };
  const right = (() => { const a = P[0], b = P[1], n = NORM[0]; return (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0] > 0 ? 1 : -1; })();
  let seed = 90210;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (const side of [1, -1]) {
    let a = rnd(), b = rnd(), n = 9, k = 0;
    for (let i = 0; i < N; i++) { if (k >= n) { a = b; b = rnd(); n = 6 + Math.floor(rnd() * 16); k = 0; } const f = k++ / n; age[side][i] = 0.18 + 0.3 * (a + (b - a) * f * f * (3 - 2 * f)); }
  }
  for (const i of apexes(turn)) {
    const inn = Math.sign(turn[i]) * right, sharp = Math.min(1, Math.abs(turn[i]) * 2.4);
    for (let k = -9; k <= 9; k++) { const j = (i + k + N) % N; age[inn][j] = Math.max(age[inn][j], (0.5 + 0.34 * sharp) * (1 - (k / 11) ** 2)); }
    for (let k = 8; k <= 30; k++) { const j = (i + k) % N, f = 1 - Math.abs(k - 18) / 13; if (f > 0) age[-inn][j] = Math.max(age[-inn][j], (0.42 + 0.34 * sharp) * f + 0.1); }
  }
  return age;
}

// a painted line's material (already thinFade's) that flakes by its own age (attribute aAge): chips and scratches near the
// camera, thinner paint farther off, where a chip would only blink
// (an age of 2 and more: paint of the drift course by the rallycross's gravel, gone under that while it lies there: 2 for each eighth of a metre it lies further in than 4 m outside, `underGravel`)
export const underGravel = (m) => 2 * Math.round(8 * Math.max(0, Math.min(8, m + 4)));
export function oldPaint(m) {
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uRxF = RX_FRONT;
    s.vertexShader = 'attribute float aAge;\nvarying vec4 vAge;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  vAge = vec4(position.xz, mod(aAge, 2.0), floor(aAge * 0.5) * 0.125 - 4.0);');
    s.fragmentShader = `varying vec4 vAge;
${RX_FRONT_GLSL}float agh(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float agn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(agh(i), agh(i + vec2(1.0, 0.0)), f.x), mix(agh(i + vec2(0.0, 1.0)), agh(i + 1.0), f.x), f.y); }
` + s.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
  {
    float n = 0.5 * agn(vAge.xy * 7.0) + 0.3 * agn(vAge.xy * 23.0) + 0.2 * agn(vAge.xy * 61.0);
    float far = smoothstep(10.0, 34.0, vThinD);
    float left = mix(smoothstep(vAge.z * 0.72, vAge.z * 0.72 + 0.16, n), 1.0 - 0.85 * vAge.z, far);
    gl_FragColor.a *= left * (1.0 - smoothstep(-0.5, 0.4, vAge.w + 1.2 * (n - 0.5)) * rxFront(vAge.xy, 6.0 * (n - 0.5)));
    gl_FragColor.rgb *= 0.94 - 0.12 * vAge.z * agn(vAge.xy * 3.0);
  }`);
  };
  m.customProgramCacheKey = function () { return key.call(this) + '|age'; };
  return m;
}
