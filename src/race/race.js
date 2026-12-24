// The Toomemägi race track: a timed lap on real streets around the hill.
//
// The track centre line (src/race/track.json, made by tools/race/build-track.py) starts on the
// start/finish line on Küüni. Crossing it forwards starts a lap; crossing it again with every
// checkpoint passed finishes the lap and starts the next one. Driving more than 300 m off the
// track during a lap (a wrong turn or a shortcut through the city) cancels it; overshooting a
// corner and coming back is fine. A checkpoint reached while an earlier one is missing (the Jakobi
// short cut past the Emajõe loop: the lap crosses itself there) cancels the lap at that checkpoint.
// Between the checkpoints hidden gates about every 50 m must be passed in order too (src/race/lapgates.js:
// up Kroonuaia and back, the river loop backwards, Lai from the hill). On Pirita-Kose about every 10 m on its bends, so
// more than about 14 m over a corner's inside cancels the lap (29 Nov 2026).
// Near the track its edges glow faintly so the way is clear.
import { splitTop } from './splitspot.js';
import { setText } from '../settext.js';
import { edgeLevel, pad } from './edgelevel.js';
import * as THREE from 'three';
import { TRACK } from './circuit.js';
import { TARTU, TALLINN, PARNU, RAPLA, HML, HEL, CITY, LAPS_KEY } from '../city.js';
import { ahvLimits } from './ahvlimits.js';
import { thunderLimits } from './thunderlimits.js';
import { parts } from '../cities/parts.js';
import { createDecor } from './decor.js';
import { createLandmarks } from './landmarks.js';
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { lapGates, lapGatesSteps, throughGate } from './lapgates.js';
import { CRASH_PEN } from '../cars/crash.js';
import { CUT_PENS, CUT_NAMES, cutsAt } from './piritacuts.js';
import { audruCuts, CUT_PEN as AUDRU_PEN, CUT_LIGHT as AUDRU_LIGHT } from './audrucuts.js';
import { raplaLimits, dimsOf, FREE as LIM_FREE, STEP as LIM_STEP, LIGHT as LIM_LIGHT, PEN as LIM_PEN } from './raplalimits.js';
import { redStep, RED_PEN } from './audruredline.js';
const AUDRU_STRAIGHT = [86, 110];        // (lap points; src/world/prn/audru.js STRAIGHT_R draws the white line the same)
import { MERI_IN, meriIn, HALO_SMOOTH, haloCurve, RUMMU_IN, rummuBend, KOSE_IN, roundTwice, PT_HALO, lapEdgeLine } from './piritaedge.js';
import { createNiceCut } from './nicecut.js';
import { partS } from './laplines.js';
import { fader } from './fade.js';
import { fogBlack } from '../fogblack.js';
import { driftScorer, holdOf, COMBO_MAX, DRIFT_SPIN } from './driftscore.js';

const OFF_MARGIN = 9;          // metres beyond the kerb before the car counts as off the track
const OFF_LIMIT = 300;         // metres off the track before the lap is cancelled
const NEAR = 45;               // within this of the track the edges and the lap panel show
const MIN_LAP = 30;            // seconds; anything faster is a glitch (a reset onto the line)
// The game runs slower than real time whenever a frame takes over 50 ms (main.js), and the lap clock is the game's:
// under 20 frames a second a lap was driven in slow motion, at a lap time that did not show it (26 Nov 2026, the
// review of ways to cheat: a browser's developer tools can hold a page there). A lap is forgiven this many seconds
// of that (a freeze is not the driver's doing); past them its clock keeps real time. The server times a lap that
// would be a record by its own clock and holds this against it (worker/index.js lapMark).
const SLOW_FREE = 2;
const CUT_TEXT = 'SHORT CUT · LAP CANCELLED';
const BACK_LIMIT = 100;        // metres driven the wrong way along the lap before it is cancelled (Martin, 24 Nov)
const BACK_WARN = 25;          // ... and from this far on the panel says WRONG WAY
const LOCAL_KEY = LAPS_KEY[CITY];     // (each city's circuit its own)
const CP_KEY = TRACK.checkpoints.join(',');      // which checkpoints a lap's split times belong to

// dp: decimals, 2; the Pirita velodrome's laps 3 (Martin 1 Dec 2026: "the times will be logged 3 places ater the
// comma, so in thousands. Only show it for this lap": fmtVelo)
export function fmtTime(sec, dp = 2) {
  if (sec == null || !isFinite(sec)) return dp === 3 ? '–:––.–––' : '–:––.––';
  // (rounded to the shown place first: 59.999 at 2 places is 1:00.00, not 0:60.00)
  const f = 10 ** dp, t = Math.round(sec * f) / f, m = Math.floor(t / 60), s = t - m * 60;
  return `${m}:${s < 10 ? '0' : ''}${s.toFixed(dp)}`;
}
export const fmtVelo = (sec) => fmtTime(sec, 3);

// a grid cell (column c, row r) as one number
export const cellKey = (c, r) => (c + 8192) * 16384 + r + 8192;     // (a small integer for cells within 80 km)

let GATES = null;
export function createTrack() {
  const P = TRACK.pts, HW = TRACK.hw, N = P.length;
  const tan = [], s = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i + N - 1) % N], b = P[(i + 1) % N];
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
    tan.push([dx / l, dz / l]);
    if (i) s[i] = s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
  }
  // spatial hash of the segments
  // (cells keyed by a number: nearest() runs for every ground height looked up near the kerbs, and a
  // text key per cell threw away about 100 MB in the two seconds after DRIVE)
  const CELL = 40, grid = new Map();
  for (let i = 0; i < N; i++) {
    const a = P[i], b = P[(i + 1) % N];
    const keys = new Set([cellKey(Math.floor(a[0] / CELL), Math.floor(a[1] / CELL)), cellKey(Math.floor(b[0] / CELL), Math.floor(b[1] / CELL))]);
    for (const k of keys) { let l = grid.get(k); if (!l) grid.set(k, (l = [])); l.push(i); }
  }
  // (squared distances while comparing: this runs for every ground height looked up near the kerbs)
  let SEG = 0;                                  // the longest segment
  for (let i = 0; i < N; i++) SEG = Math.max(SEG, Math.hypot(P[(i + 1) % N][0] - P[i][0], P[(i + 1) % N][1] - P[i][1]));
  const segDist = (i, x, z, out) => {
    const a = P[i], b = P[(i + 1) % N];
    const dx = b[0] - a[0], dz = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
    const ex = x - a[0] - dx * t, ez = z - a[1] - dz * t, d2 = ex * ex + ez * ez;
    if (d2 < out.d2) { out.d2 = d2; out.i = i; out.t = t; }
  };
  // nearest point on the track; with a hint, only near the hint (the track crosses itself at Jakobi).
  // maxD: the caller has no use for anything further than that, so the cells further away are not looked at
  // (the answer is the same whenever it is within maxD; beyond it, it may be any point or none)
  // out: an answer of the caller's own to write into (the kerbs, asked for every wheel and every patch of mist)
  function nearest(x, z, hint = -1, maxD = Infinity, out = { d: Infinity, d2: Infinity, i: -1, t: 0 }) {
    out.d = out.d2 = Infinity; out.i = -1; out.t = 0;
    if (hint >= 0) {
      for (let k = -50; k <= 50; k++) segDist((hint + k + N) % N, x, z, out);
      if (out.d2 < 900) { out.d = Math.sqrt(out.d2); return out; }
      out.d2 = Infinity;
    }
    const c = Math.floor(x / CELL), r = Math.floor(z / CELL), reach = maxD + SEG;
    for (let dc = -2; dc <= 2; dc++) {
      // how far the cell column is from x, and the row from z
      const gx = dc < 0 ? x - (c + dc + 1) * CELL : dc > 0 ? (c + dc) * CELL - x : 0;
      if (gx > reach) continue;
      for (let dr = -2; dr <= 2; dr++) {
        const gz = dr < 0 ? z - (r + dr + 1) * CELL : dr > 0 ? (r + dr) * CELL - z : 0;
        if (gz > reach) continue;
        const l = grid.get(cellKey(c + dc, r + dr));
        if (l) for (let k = 0; k < l.length; k++) segDist(l[k], x, z, out);
      }
    }
    out.d = Math.sqrt(out.d2);
    return out;
  }
  const sp = TRACK.spawn;
  return {
    P, HW, N, tan, s, length: TRACK.length, nearest, spawnI: sp,
    checkpoints: TRACK.checkpoints.map((i) => ({ i, x: P[i][0], z: P[i][1] })),
    // (worked out once, in the work queue as the race is made (createRace): about 40 ms in all; here only if a lap
    // comes before that is done)
    get gates() { return (GATES ||= lapGates(TRACK)); },
    spawn: { x: P[sp][0], z: P[sp][1], yaw: Math.atan2(tan[sp][0], -tan[sp][1]) },
  };
}

// inside kerbs drawn as a curve: [apex index, points either side, side of the turn (1 right, -1 left)]
export const ROUND = TARTU ? [[628, 9, 1], [1035, 8, -1]] : [];

// translucent glowing bands along both kerbs, built piece by piece as the ground under them loads
function createEdges(track, world) {
  const group = new THREE.Group();
  group.visible = false;
  group.name = 'track edges';
  // (drawn in one go from the start, as src/still.js makes every flat see-through sheet: until its turn came there, the
  // bands' shaders were made ready for two goes and then built again, mid-drive, for one. 27 Nov, the iPhone check)
  // (and a polygon offset over the laid paving's: Uueturu's diamond tiles lie 7 cm up with an offset of -4, which seen
  // along the street outweighed the half metre further on, and the glow came and went tile by tile; Martin 18 Dec 2026,
  // the first stretch after the Toomemägi start: "the right hand side track edge half disappears". State, no program.)
  const mat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true, forceSinglePass: true, polygonOffset: true, polygonOffsetFactor: -8, polygonOffsetUnits: -8 });
  // The bands are straight, but the ground under them is a grid of triangles that steps up at the
  // kerb, and wherever a triangle pokes through a band it bites a notch out of it: seen along the
  // street the glow zigzags. Pull the bands' depth (not their place on screen) half a metre towards
  // the camera, so the ground never covers them while cars, walls and houses still do.
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      mvPosition.xyz *= max(0.05, 1.0 - 0.5 / max(length(mvPosition.xyz), 0.6));
      gl_Position = projectionMatrix * mvPosition;`);
  };
  const { P, HW, N, tan } = track;
  // offset each kerb, holding the inner side of a tight corner instead of letting it fold back
  const side = (sgn) => {
    const out = [];
    let prev = null;
    for (let i = 0; i < N; i++) {
      const nx = -tan[i][1] * sgn, nz = tan[i][0] * sgn;          // sgn 1: right of the direction of travel
      let p = [P[i][0] + nx * HW[i], P[i][1] + nz * HW[i]];
      if (prev && (p[0] - prev[0]) * tan[i][0] + (p[1] - prev[1]) * tan[i][1] < 0.05) p = prev;
      out.push(p); prev = p;
    }
    return out;
  };
  const kerbs = [side(-1), side(1)];
  // round the inside kerb of these corners (apex index: points either side) like the real kerb stones
  for (const [apex, W, sgn] of ROUND) {
    const k = sgn > 0 ? 1 : 0, L = kerbs[k];
    const a = L[(apex - W + N) % N], c = L[apex], b = L[(apex + W) % N];
    for (let j = -W + 1; j < W; j++) {
      const t = (j + W) / (2 * W), u = 1 - t;
      L[(apex + j + N) % N] = [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]];
    }
  }
  // the Pirita-Kose lap's inside of the turn onto Merivälja tee: its round kerb, not the lap line's sharp corner
  if (TALLINN) for (let i = MERI_IN.i0; i <= MERI_IN.i1; i++) kerbs[0][i] = meriIn((i - MERI_IN.i0) / (MERI_IN.i1 - MERI_IN.i0), 0.3).slice(0, 2);
  // the left edge's points i0 to i1 spread evenly along a line (in the lap's direction), each `off` metres out into the road
  const leftAlong = (i0, i1, line, off) => {
    const at = [0];
    for (let j = 1; j < line.length; j++) at.push(at[j - 1] + Math.hypot(line[j][0] - line[j - 1][0], line[j][1] - line[j - 1][1]));
    for (let i = i0, j = 0; i <= i1; i++) {
      const d = ((i - i0) / (i1 - i0)) * at[at.length - 1];
      while (j < line.length - 2 && at[j + 1] < d) j++;
      const a = line[j], b = line[j + 1], l = at[j + 1] - at[j] || 1, f = Math.min(1, Math.max(0, (d - at[j]) / l));
      const tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l;
      kerbs[0][i] = [a[0] + (b[0] - a[0]) * f - tz * off, a[1] + (b[1] - a[1]) * f + tx * off];
    }
  };
  // a point `out` metres beyond the lap's left edge at lap point i
  const leftEdge = (i, out = 0) => [P[i][0] + tan[i][1] * (HW[i] + out), P[i][1] - tan[i][0] * (HW[i] + out)];
  // ... and of the corner onto Rummu tee: the kerb round the slip road's inner edge (rummukurv.js), not the lap line's
  // corner (the kerb stands where the road's paint ends, 0.3 m further out than the lap's own width)
  if (TALLINN) {
    const { from, rummu, end } = RUMMU_IN, after = [];
    for (let i = rummu; i <= end; i++) after.push(leftEdge(i, 0.3));
    leftAlong(from - 2, end, rummuBend([leftEdge(from - 2, 0.3), leftEdge(from, 0.3)], after), 0.3);
  }
  // ... and of Kose kurv: the asphalt's real inside edge (kosekurv.js), joined smoothly to the lap's edge either side
  if (TALLINN) {
    const { edge, i0, i1 } = KOSE_IN;
    leftAlong(i0, i1, roundTwice([leftEdge(i0, 0.3), leftEdge(i0 + 2, 0.3), ...edge.slice().reverse(), leftEdge(i1 - 2, 0.3), leftEdge(i1, 0.3)]), 0.3);
  }
  // ... and where the lap line jogs at the Lükati link's end: both edges one smooth curve over the jog (piritaedge.js)
  if (TALLINN) for (const [a, b] of HALO_SMOOTH) {
    // (along the lap's own length, so the uneven spacing of the points over the jog does not bunch the curve)
    let len = 0;
    const at = [0];
    for (let i = a + 1; i <= b; i++) at.push((len += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])));
    for (const L of kerbs) {
      const A = L[a], B = L[b];
      for (let i = a + 1; i < b; i++) L[i] = haloCurve(A, tan[a], B, tan[b], at[i - a] / len);
    }
  }
  // ... and along Pirita tee: the right edge just inside the white edge line, straight past the tyre wall that stands
  // on that line (piritaedge.js); these points are never slid aside (`fit`)
  const fixed = new Set();
  if (TALLINN && lapEdgeLine.at) {
    const { i1, ease, inset } = PT_HALO, i0 = Math.max(PT_HALO.i0, lapEdgeLine.from);
    for (let i = i0; i <= i1; i++) {
      const f = Math.min(1, (i - i0) / ease, (i1 - i) / ease), e = f * f * (3 - 2 * f);
      const o = HW[i] + (lapEdgeLine.at(i) - inset - HW[i]) * e;
      kerbs[1][i] = [P[i][0] - tan[i][1] * o, P[i][1] + tan[i][0] * o];
      fixed.add(i);
    }
  }
  // ... and on the Audru circuit, the right edge's glow beside the pit wall's straight end (tools/race/audru-pitend.py):
  // one straight line from lap point 86 to 110 (AUDRU_STRAIGHT), as the wall (Martin 6 Dec 2026: "align the halo too"; the lap's edge
  // wobbles 0.44 m either side of it there); never slid aside (`fit`)
  if (PARNU) {
    const [a, b] = AUDRU_STRAIGHT, A = kerbs[1][a], B = kerbs[1][b];
    let len = 0;
    const at = [0];
    for (let i = a + 1; i <= b; i++) at.push((len += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])));
    for (let i = a; i <= b; i++) {
      const f = at[i - a] / len;
      kerbs[1][i] = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f];
      fixed.add(i);
    }
  }
  // where the lap passes the same junction twice, a kerb band of one pass would run across the road of
  // the other: fade it out there, so the two passes share one outline
  const grid = new Map(), GC = 20;
  for (let i = 0; i < N; i++) {
    const key = `${Math.floor(P[i][0] / GC)},${Math.floor(P[i][1] / GC)}`;
    if (!grid.has(key)) grid.set(key, []);
    grid.get(key).push(i);
  }
  const otherRoad = (x, z, own) => {
    let v = 1;
    const cx = Math.floor(x / GC), cz = Math.floor(z / GC);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      for (const j of grid.get(`${cx + dx},${cz + dz}`) || []) {
        const gap = Math.abs(j - own);
        if (Math.min(gap, N - gap) < 60) continue;
        const d = Math.hypot(P[j][0] - x, P[j][1] - z) - (HW[j] - 0.6);
        if (d < 1.5) v = Math.min(v, Math.max(0, d / 1.5));
      }
    }
    return v;
  };
  const colours = [new THREE.Color(0xff2bd6), new THREE.Color(0x2ff3ff)];
  const CH = 40, H = 0.6;
  const chunks = [];
  const shifts = new Map();          // track point -> how far its two kerbs were moved (fit), once that stretch is built
  for (let i0 = 0; i0 < N; i0 += CH) chunks.push({ i0, i1: Math.min(N, i0 + CH), mesh: null, cx: P[i0][0], cz: P[i0][1] });

  // The street centre lines are not always where the street is drawn: on Vallikraavi the line runs
  // close to the houses. Where a kerb would stand in a building or wall, slide the band sideways
  // onto the open paving on the other side (and narrow it if there is none), smoothed along the lap.
  const PAVED = 1;
  function fit(i0, i1) {
    // the shift each point needs, then a smooth envelope over it: never less than needed, with long
    // eased ramps (R points either side) so the glow bends gently round a building instead of zigzagging
    const R = 22, raw = new Map(), out = new Map();
    for (let i = i0 - R; i <= i1 + R; i++) {
      const k = (i + N) % N, [px, pz] = P[k], nx = -tan[k][1], nz = tan[k][0], hw = HW[k];
      if (fixed.has(k)) { raw.set(i, [0, 0, 0, 0]); continue; }
      const free = (sg) => { let d = 0; while (d < hw + 1 && world.sdfAt(px + nx * sg * d, pz + nz * sg * d) > 0.6) d += 0.25; return d; };
      const paved = (sg) => { let d = 0; while (d < hw + 8 && world.surfaceAt(px + nx * sg * d, pz + nz * sg * d) === PAVED) d += 0.5; return d; };
      const fr = free(1), fl = free(-1);
      let off = 0;
      if (fr < hw) off = -Math.min(hw - fr, Math.max(0, Math.min(paved(-1), fl) - hw));       // room on the left
      else if (fl < hw) off = Math.min(hw - fl, Math.max(0, Math.min(paved(1), fr) - hw));
      raw.set(i, [Math.max(0, off), Math.max(0, -off), Math.max(0, -Math.min(0, fr - (hw + off))), Math.max(0, -Math.min(0, fl - (hw - off)))]);
    }
    const ease = (k) => { const t = 1 - Math.abs(k) / R; return t * t * (3 - 2 * t); };
    for (let i = i0; i <= i1; i++) {
      const e = [0, 0, 0, 0];
      for (let k = -R; k <= R; k++) { const r = raw.get(i + k), g = ease(k); for (let j = 0; j < 4; j++) e[j] = Math.max(e[j], r[j] * g); }
      const off = e[0] - e[1], cutR = -e[2], cutL = -e[3];
      out.set((i + N) % N, fixed.has((i + N) % N) ? [0, 0] : [off - cutL, off + cutR]);          // shift of the left and right kerbs along the right-hand normal
    }
    return out;
  }

  // Does the lap at point i run on a bridge's deck? A deck over its middle that runs the lap's own way (a span that
  // crosses over the lap, an underpass, runs across it)
  const spanAt = new Map();
  function onSpan(i) {
    let v = spanAt.get(i);
    if (v !== undefined) return v;
    v = false;
    const [x, z] = P[i], d = world.deckUnder ? world.deckUnder(x, z, 1e4) : null;
    if (d && d.pts && d.pts.length > 1) {
      let best = Infinity, dx = 0, dz = 0;
      for (let k = 0; k < d.pts.length - 1; k++) {
        const a = d.pts[k], b = d.pts[k + 1], ex = b[0] - a[0], ez = b[1] - a[1], l2 = ex * ex + ez * ez || 1;
        const t = Math.max(0, Math.min(1, ((x - a[0]) * ex + (z - a[1]) * ez) / l2)), q = Math.hypot(a[0] + ex * t - x, a[1] + ez * t - z);
        if (q < best) { best = q; const l = Math.sqrt(l2); dx = ex / l; dz = ez / l; }
      }
      v = Math.abs(dx * tan[i][0] + dz * tan[i][1]) > 0.85;
    }
    spanAt.set(i, v);
    return v;
  }

  // per kerb: a flat band on the road just inside the kerb and a low see-through fence on it
  // (heights read PAD points past each end of a stretch and smoothed by edgeLevel, src/race/edgelevel.js: lap points ~2 m apart)
  const SM = 3, PAD = pad(SM);
  function build(ch) {
    const n = ch.i1 - ch.i0 + 1;                 // one past, to close the gap to the next piece
    const pos = [], col = [], idx = [];
    const shift = fit(ch.i0 - PAD, ch.i0 + n - 1 + PAD);
    for (const [i, v] of shift) if (((i - ch.i0 + N) % N) < n) shifts.set(i, v);
    // the ground is a 1 m grid with kerb steps: float the band just over the highest ground about it,
    // so that the ground does not poke through it in a zigzag
    // (on a bridge the lap runs over, on its deck: level 1; a span crossing over the lap is not one, Martin 29 Nov 2026:
    // "make the halo borders show on both bridges", the Pirita lap's, where the bands lay under the decks)
    const topNear = (x, z, i) => {
      const [tx, tz] = tan[i], lv = onSpan(i) ? 1 : 0;
      let y = -1e9;
      for (const [a, b] of [[0, 0], [0.8, 0], [-0.8, 0]]) y = Math.max(y, world.topAt(x + tx * a - tz * b, z + tz * a + tx * b, lv));
      return y + 0.09;
    };
    const level = (pts) => edgeLevel(pts.map(([x, z, i]) => topNear(x, z, i)), SM);
    const strip = (k, inner, h, a0, a1) => {
      const base = pos.length / 3, c = colours[k];
      const outer = [], inn = [];
      for (let j = -PAD; j < n + PAD; j++) {
        const i = (ch.i0 + j + N) % N;
        const sh = shift.get(i)[k];
        const x = kerbs[k][i][0] - tan[i][1] * sh, z = kerbs[k][i][1] + tan[i][0] * sh;
        // inner edge: towards the centre line by `inner` metres
        const dx = P[i][0] - kerbs[k][i][0], dz = P[i][1] - kerbs[k][i][1], l = Math.hypot(dx, dz) || 1;
        outer.push([x, z, i]);
        inn.push([x + (dx / l) * inner, z + (dz / l) * inner, i]);
      }
      const yo = level(outer), yi = inner ? level(inn) : null;
      for (let j = 0; j < n; j++) {
        const [x, z, i] = outer[j + PAD], [ix, iz] = inn[j + PAD];
        const y = yo[j], iy = inner ? yi[j] : y + h;
        pos.push(x, y, z, ix, iy, iz);
        const vis = otherRoad(x, z, i);
        col.push(c.r, c.g, c.b, a0 * vis, c.r, c.g, c.b, a1 * vis);
        if (j) { const a = base + (j - 1) * 2; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
      }
    };
    for (let k = 0; k < 2; k++) { strip(k, 1.1, 0, 0.42, 0.0); strip(k, 0, H, 0.5, 0); }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
    geo.setIndex(idx);
    const m = new THREE.Mesh(geo, mat);
    m.renderOrder = 2;
    ch.mesh = m;
    group.add(m);
  }

  // (shown and hidden by what the player does, faded over a second: src/race/fade.js)
  const fadeK = fader();
  return {
    group,
    fade(on) { const k = fadeK(on); mat.opacity = k; group.visible = k > 0; },
    // how far the kerbs at track point i stand from the track's own width, [left, right] along the right-hand
    // normal; nothing before that stretch is built (the start lane, startlane.js)
    shift: (i) => shifts.get(i),
    update(x, z) {
      for (const ch of chunks) {
        if (ch.mesh || ch.queued || Math.hypot(ch.cx - x, ch.cz - z) > 700) continue;
        let ok = true;
        // (PAD points past each end too: their heights are smoothed into this stretch's)
        for (let j = ch.i0 - PAD; j <= ch.i1 + PAD && ok; j += 4) { const i = (j + N) % N; ok = world.ready(P[i][0], P[i][1]) && world.ready(...kerbs[0][i]) && world.ready(...kerbs[1][i]); }
        // (queued: a stretch is 4 to 7 ms on a fast processor, 20 to 36 on an old one, and came on top of whatever else that frame built)
        if (ok) { ch.queued = true; jobs.add(() => build(ch), 'track edge'); }
      }
    },
  };
}

function loadLocal() {
  try { return JSON.parse(localStorage.getItem(LOCAL_KEY)) || []; } catch { return []; }
}

// rec: the lap's replay recorder (src/race/replay.js), or none
// onPart(trace, kind, car): a lap given up after the city's partS seconds of it, its drive so far (src/race/laplines.js:
// 15 s, 5 on Rapla's kart track)
// edgesOff(): the glowing edges hidden even near the lap (Pärnu: during a rallycross lap, which shows its own,
// src/world/prn/rxhalo.js)
export function createRace({ world, scene, toast, onLap, onEvent, onPart = null, onSplit = null, bestFor, refFor, rec = null, racing = null, edgesOff = () => false, screenAt = null, sound = null }) {
  const track = createTrack();
  const nice = createNiceCut();                // the tree gap at the start of Baeri (nicecut.js)
  // Rapla's kart track, the Ahvenisto and the Thunder circuit: all four wheels past a white line (raplalimits.js, ahvlimits.js, thunderlimits.js)
  const limits = RAPLA ? raplaLimits(TRACK) : HML ? ahvLimits(TRACK) : HEL ? thunderLimits(TRACK) : null;
  // (the drift layout's own ground beside the Ahvenisto lap: a car gone off round it has left the lap, src/race/ahvdrift.js)
  const lane = HML ? parts.hameenlinna : null;
  const audru = PARNU ? audruCuts(TRACK) : null; // the Audru circuit's bends (audrucuts.js; a few thousand steps, once)
  if (!GATES) {
    const out = [];
    jobs.add(function* () { yield* lapGatesSteps(TRACK, out); GATES ||= out; }, 'lap gates');
  }
  const edges = createEdges(track, world);
  scene.add(edges.group);
  const decor = createDecor(track, world);
  scene.add(decor.group, decor.fixed);
  // (the kiosks, parked cars and café terrace round Toomemägi's start: Tartu's only)
  const landmarks = TARTU ? createLandmarks(world, track) : { group: new THREE.Group(), update() {} };
  scene.add(landmarks.group);
  const laps = loadLocal();                    // this browser's laps, newest last

  const panel = document.createElement('div');
  panel.id = 'lap';
  panel.className = 'hidden';
  panel.innerHTML = `<div class="lt"><span class="lbl">LAP</span><b id="laptime">0:00.00</b></div>
    <div class="lb"><span class="lbl">BEST <span id="lapcar"></span></span><b id="lapbest"></b></div>
    ${RAPLA && rec ? '<div class="ld hidden"><div class="l1"><b class="s" id="lapdrift">0</b><span class="x">×1.0</span></div><div class="sub"><span class="t">DRIFT</span><span class="a"><svg class="arc" viewBox="0 0 40 22" aria-hidden="true"><path class="bg" d="M4 20A16 16 0 0 1 36 20"/><path class="band" d="M4.93 14.62A16 16 0 0 1 15.49 4.65"/><line class="nd" x1="20" y1="20" x2="20" y2="6"/></svg><em>0°</em></span><span class="cw"><span class="c">+0</span></span></div><div class="m"><i></i></div></div>' : ''}<ol id="laplast"></ol>${RAPLA && rec ? '<div class="ldr hidden"></div>' : ''}<div id="lapmsg"></div>`;
  // Rapla's kart track: the lap's drift score, counted from the samples its replay keeps as they are written down
  // (src/race/driftscore.js; Martin 14 Dec 2026: "create small drift score counter somwehre and if a lap is completed,
  // then yu see also you r drift score"). Shown as the Audru drift run's pill was (7 Dec; Martin, 14 Dec: "use the same
  // drift scoring metrics displaay/view that was used then? i thik there is room on the right of the time area above"):
  // DRIFT, the score, the combo and the angle, beside the lap's box on a computer and under its best on a phone.
  const drift = RAPLA && rec ? driftScorer(TRACK) : null;
  let driftDims, driftHold;    // (the car's wheels, for the track's limits, and how long its combo holds: set each frame of a lap below)
  if (drift) rec.tap((buf, at) => drift.step(buf[at] / 100, buf[at + 1] / 100, buf[at + 3] / 1000, driftDims, driftHold));
  const elDriftRow = panel.querySelector('.ld'), elDrift = panel.querySelector('#lapdrift');
  const elDriftX = panel.querySelector('.ld .x');
  const elDriftM = panel.querySelector('.ld .m i'), elDriftC = panel.querySelector('.ld .c');
  let driftShown = -1, driftLive = false, driftX = '', driftA = '', driftMax = false, driftLost = 0, driftFade = false;
  const elDriftAt = panel.querySelector('.ld .a em'), elArc = panel.querySelector('.ld .arc'), elNeedle = panel.querySelector('.ld .arc .nd');
  let driftM = -1, driftC = -1, driftHeld = 0, driftDrain = false, driftB = '', driftArc = '', driftNd = -1;
  // How a slide that is being scored shows (Martin 19 Dec 2026, of seven ideas: "lets to 1-4 and 6-7 ... 1: put the
  // slide counter where you usually see the trialing players distance under you perhaps? and 7 sound, very slight
  // only"). 1: the slide's own points counting at the bottom's middle (where a race's gap to the car behind stands,
  // #rbehind), flying up into the score as the slide ends; 2: the pill breathing cyan while it scores, quicker with each
  // whole combo, grey glass while nothing scores; 3: the combo's line drains pink over the grace second a slide can be
  // caught in; 4: the angle on an arc with the band of full marks; 6: a neon pool of light on the ground under the car;
  // 7: a soft pip each 500 points of a slide and two soft notes a whole combo (src/audio.js drift). Text written only
  // when it changes; the pill's breath and the flight are the browser's own animations.
  const SLIDE_MIN = 200;
  const slideEl = drift ? document.createElement('div') : null;
  let slideShown = -1, slideX = '', slideOn = false, slideGrace = false, slideTick = 0, slideFly = null;
  if (slideEl) {
    slideEl.id = 'dslide'; slideEl.className = 'hidden';
    slideEl.innerHTML = '<b>+0</b><span class="x">×1.0</span><i>SLIDE</i>';
    document.querySelector('#hud').appendChild(slideEl);
  }
  const slideB = slideEl?.firstChild, slideXe = slideEl?.children[1];
  // (a slide that ended in a spin says what it lost and fades on its way, Martin 19 Dec 2026: "throw away"; and it no
  // longer flies up into the score but falls off to the side, tumbling, Martin 20 Dec 2026: "the score counter under
  // the car should not throw the number up, but perhaps throw it down or to the side with some animation short")
  const slideHome = (pts, spin = false, side = 1) => {
    if (slideFly || document.hidden || typeof Element.prototype.animate !== 'function') return;
    const from = slideB.getBoundingClientRect(), to = elDrift.getBoundingClientRect();
    if (!(from.width > 0) || (!spin && !(to.width > 0))) return;
    const el = document.createElement('i');
    el.className = spin ? 'dfly dhome spin' : 'dfly dhome'; el.textContent = spin ? `SPIN −${fmtDrift(spin)}` : '+' + fmtDrift(pts);
    el.style.left = `${from.left + from.width / 2}px`; el.style.top = `${from.top + from.height / 2}px`;
    document.body.appendChild(el);
    if (spin) {
      // (a short throw: a hop, then down and away to the side it spun out to, turning and shrinking as it fades)
      const dx = side * Math.min(170, innerWidth * 0.16), r = side * 34;
      slideFly = el.animate([
        { transform: 'translate(-50%, -50%) rotate(0deg) scale(1.1)', opacity: 1 },
        { transform: `translate(calc(-50% + ${dx * 0.25}px), calc(-50% - 16px)) rotate(${r * 0.2}deg) scale(1)`, opacity: 1, offset: 0.22 },
        { transform: `translate(calc(-50% + ${dx * 0.7}px), calc(-50% + 22px)) rotate(${r * 0.7}deg) scale(.85)`, opacity: 0.7, offset: 0.65 },
        { transform: `translate(calc(-50% + ${dx}px), calc(-50% + 64px)) rotate(${r}deg) scale(.7)`, opacity: 0 },
      ], { duration: 620, easing: 'cubic-bezier(.3, 0, .7, 1)' });
      slideFly.onfinish = slideFly.oncancel = () => { el.remove(); slideFly = null; };
      return;
    }
    const dx = to.left + to.width / 2 - from.left - from.width / 2, dy = to.top + to.height / 2 - from.top - from.height / 2;
    slideFly = el.animate([
      { transform: 'translate(-50%, -50%) scale(1)', opacity: 1 },
      { transform: `translate(calc(-50% + ${dx * 0.5}px), calc(-50% + ${dy * 0.5}px)) scale(.8)`, opacity: 0.9, offset: 0.5 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(.45)`, opacity: 0 },
    ], { duration: 650, easing: 'cubic-bezier(.5, 0, .3, 1)' });
    slideFly.onfinish = slideFly.oncancel = () => {
      el.remove(); slideFly = null;
      elDrift.classList.remove('pop'); void elDrift.offsetWidth; elDrift.classList.add('pop');
    };
  };
  // 6: the pool of light, one flat quad under the car with a small painted fall-off, cyan to hot pink by the combo,
  // faded in and out (the colour and the opacity: no program changes)
  let pool = null, poolFade = null, poolCol = null;
  if (drift) {
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 128;
    const g = cv.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.setTransform(1, 0, 0, 2, 0, 0); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const mat = fogBlack(new THREE.MeshBasicMaterial({ color: 0x2ff3ff, map: tex, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    const geo = new THREE.PlaneGeometry(3.6, 6.6); geo.rotateX(-Math.PI / 2);
    pool = new THREE.Mesh(geo, mat); pool.visible = false; pool.renderOrder = 2; pool.name = 'drift pool';
    poolCol = [new THREE.Color(0x158fa8), new THREE.Color(0xa0187f)];
    scene.add(pool);
    poolFade = fader(0.35);
  }
  const poolPut = (car, on, c) => {
    const k = poolFade(on);
    pool.visible = k > 0;
    if (!pool.visible) return;
    pool.material.opacity = 0.45 * k;
    pool.material.color.copy(poolCol[0]).lerp(poolCol[1], Math.max(0, Math.min(1, (c - 1) / (COMBO_MAX - 1))));
    pool.position.set(car.x, (car.y || 0) + 0.05, car.z);
    pool.rotation.y = -car.yaw;
  };
  // (what changes in the pill, the counter and the pool each frame of a lap; off: no lap running)
  function driftShow(car, live, c, x, fade, off = false) {
    if (off) {
      if (slideOn) { slideOn = false; slideEl.classList.add('hidden'); }
      slideShown = -1; slideTick = 0;
      if (pool.visible) poolPut(car, false, 1);
      return;
    }
    // (3: the combo's line, drained over the grace second while no slide counts)
    const gr = drift.grace, m = Math.round((c - 1) / (COMBO_MAX - 1) * gr * 100) / 100;
    if (m !== driftM) { driftM = m; elDriftM.style.transform = `scaleX(${m})`; }
    const drain = !live && c > 1;
    if (drain !== driftDrain) { driftDrain = drain; elDriftRow.classList.toggle('drain', drain); }
    // (2: the breath's pace by the whole combo)
    const b = live ? String(Math.min(5, Math.floor(c + 1e-9))) : '';
    if (b !== driftB) { driftB = b; if (b) elDriftRow.dataset.b = b; else delete elDriftRow.dataset.b; }
    // (4: the needle over 0 to DRIFT_SPIN (110) degrees: cyan in the band that scores, white over full marks, red past a spin's)
    const raw = Math.abs(drift.angle), nd = Math.round(Math.min(raw, DRIFT_SPIN) * 180 / DRIFT_SPIN) - 90;
    if (nd !== driftNd) { driftNd = nd; elNeedle.style.transform = `rotate(${nd}deg)`; }
    const arc = raw > DRIFT_SPIN ? 'arc over' : raw >= 45 ? 'arc full' : raw >= 12 ? 'arc in' : 'arc';
    if (arc !== driftArc) { driftArc = arc; elArc.setAttribute('class', arc); }
    const ch = drift.chain;
    if (ch > 0) driftHeld = ch; else if (!fade || drift.spun) driftHeld = 0;
    if (driftHeld !== driftC) { driftC = driftHeld; elDriftC.textContent = '+' + fmtDrift(driftHeld); }
    // (1: the slide's counter at the bottom; a slide that ended flies home to the score. 7: a pip each 500 points)
    if (ch !== slideShown) {
      if (ch === 0 && slideShown >= SLIDE_MIN) { const cut = drift.spun; slideHome(slideShown - cut, cut > 0 && cut, drift.angle < 0 ? -1 : 1); }
      slideShown = ch;
      if (ch > 0) slideB.textContent = '+' + fmtDrift(ch);
      const t = Math.floor(ch / 500);
      if (t > slideTick && ch > 0) sound?.('tick', c);
      slideTick = t;
    }
    if (x !== slideX) { slideX = x; slideXe.textContent = x; slideEl.classList.toggle('max', c >= COMBO_MAX); }
    // (shown from SLIDE_MIN points of a slide on, Martin 19 Dec 2026: "start the counter from a drift over 200 points")
    const sOn = ch >= SLIDE_MIN;
    if (sOn !== slideOn) { slideOn = sOn; slideEl.classList.toggle('hidden', !sOn); }
    if (drain !== slideGrace) { slideGrace = drain; slideEl.classList.toggle('grace', drain); }
    // (6)
    poolPut(car, live, c);
  }
  // (the drift board says the lap's tyres: the kind on for at least 60 % of it, else both, the more used first; Martin
  // 19 Dec 2026: "for drift records list the tire type that was used at least for 60% of the lap")
  const driftTyres = (tyT, now) => {
    const r = tyT.road || 0, g = tyT.gravel || 0, t = r + g;
    if (!(t > 0)) return now === 'gravel' ? 'gravel' : 'road';
    return r >= 0.6 * t ? 'road' : g >= 0.6 * t ? 'gravel' : g > r ? 'gravel+road' : 'road+gravel';
  };
  const fmtDrift = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u2009');
  // The standout moments of a slide fly up to the pill as a small mark (Martin 14 Dec 2026: "when a successful
  // transition or some nice multiplier was reache,d then let it come from the center of the car to the top where the
  // scoring is ... very subtle and non inrusive that will nto be triggered with shorter regular drifts"): a change of
  // side inside a slide whose combo has passed SWITCH_AT (four seconds of sliding), and each whole multiplier from x2
  // (eight seconds of one slide). One mark at a time, one element moved by the browser's own animation (no work in
  // the frame), gone after FLY_MS; nothing while the pill is not on the screen.
  const SWITCH_AT = 1.48, FLY_MS = 750;
  let flySide = 0, flyStep = 1, flying = null;
  const flyUp = (text, car) => {
    if (flying || !screenAt || document.hidden || typeof Element.prototype.animate !== 'function') return;
    const at = screenAt(car.x, (car.y || 0) + 0.8, car.z), to = elDriftX.getBoundingClientRect();
    if (!at || !(to.width > 0)) return;
    const el = document.createElement('i');
    el.className = 'dfly'; el.textContent = text;
    el.style.left = `${at.x}px`; el.style.top = `${at.y}px`;
    document.body.appendChild(el);
    const dx = to.left + to.width / 2 - at.x, dy = to.top + to.height / 2 - at.y;
    flying = el.animate([
      { transform: 'translate(-50%, -50%) scale(.7)', opacity: 0 },
      { transform: 'translate(-50%, -80%) scale(1)', opacity: 0.9, offset: 0.18 },
      { transform: `translate(calc(-50% + ${dx * 0.7}px), calc(-50% + ${dy * 0.7}px)) scale(.8)`, opacity: 0.9, offset: 0.7 },
      { transform: `translate(calc(-50% + ${dx}px), calc(-50% + ${dy}px)) scale(.6)`, opacity: 0.2 },
    ], { duration: FLY_MS, easing: 'cubic-bezier(.45, 0, .3, 1)' });
    flying.onfinish = flying.oncancel = () => {
      el.remove(); flying = null;
      elDriftX.classList.remove('pop'); void elDriftX.offsetWidth; elDriftX.classList.add('pop');
    };
  };
  // checkpoint split: time at the checkpoint and, side by side, +/- against this browser's best lap
  // in this car (ME) and against the car's lap record (BEST, as the board's BEST EVER) (Martin 24 Nov).
  // When the record is your own best, one figure shows as ME · BEST.
  const split = document.createElement('div');
  split.id = 'lapsplit';
  split.className = 'hidden';
  document.querySelector('#hud').appendChild(split);
  let splitTimer = 0;
  const delta = (t, ref, lbl, tag) => {
    if (ref == null) return '';
    const d = t - ref, c = d <= 0 ? 'ahead' : 'behind';
    return `<${tag} class="${c}"><em>${lbl}</em>${d <= 0 ? '−' : '+'}${Math.abs(d).toFixed(2)}</${tag}>`;
  };
  // ref: { own, rec } times in seconds (null where there is nothing to compare with)
  function showSplit(label, t, ref) {
    const same = ref?.own != null && ref.own === ref.rec;
    const ds = (tag) => same ? delta(t, ref.own, 'ME · BEST', tag)
      : delta(t, ref?.own, 'ME', tag) + delta(t, ref?.rec, 'BEST', tag);
    // (a computer: clear of the lap box's foot, which grows a line for checkpoints and the drift record; a phone:
    // right under the timer's row, over the rows below it, src/race/splitspot.js. Read before the write.)
    const box = document.querySelector('#lap:not(.hidden)');
    if (!document.body.classList.contains('touch')) {
      const foot = box ? box.getBoundingClientRect().bottom + 10 : 0;
      split.style.top = foot > 178 ? `${Math.round(foot)}px` : '';
    } else split.style.top = box ? `${splitTop(box)}px` : '';
    split.className = '';
    split.innerHTML = `<span>${label}</span><b>${fmtTime(t)}</b>${ds('i')}`;
    st.lastSplit = `${label} · ${fmtTime(t)} ${ds('i')}`;
    // (the time and the car's record there, for those watching this car: main.js mp.lapTell)
    onSplit?.(t, ref?.rec ?? null, label === 'LAP');
    clearTimeout(splitTimer);
    splitTimer = setTimeout(() => split.classList.add('hidden'), 3200);
  }
  // the laps to compare with, picked at the first checkpoint and kept for the lap.
  // own: your best lap in this car (the YOUR BEST time); its checkpoint times when it has them for the
  // current checkpoints, else only its finish time. rec: the car's lap record. Its checkpoint times
  // come from the fastest lap anyone drove in the car with split times (the server's refs); its finish
  // time is the record itself (bestFor, which counts your own laps too). When your best is no slower
  // than that, the record is yours and both are the same lap.
  const refLaps = (carId) => {
    let b = null;
    for (const l of laps) if (l.car === carId && (!b || l.ms < b.ms)) b = l;
    const own = b ? (b.splits && b.cp === CP_KEY && b.splits.length === TRACK.checkpoints.length ? b : { ms: b.ms }) : null;
    const top = bestFor(carId);
    const r = refFor?.(carId, CP_KEY);
    if (own && (!top || own.ms <= top.ms) && (!r || own.ms <= r.ms)) return { own, rec: own };
    let rec = null;
    if (r && r.splits.length === TRACK.checkpoints.length) rec = { ms: Math.min(r.ms, top?.ms ?? r.ms), splits: r.splits };
    else if (top) rec = { ms: top.ms };
    return { own, rec };
  };
  const at = (ref, k) => {
    const v = k == null ? ref?.ms : ref?.splits?.[k];
    return v == null ? null : v / 1000;
  };
  const refAt = (ref, k) => (ref ? { own: at(ref.own, k), rec: ref.rec === ref.own ? at(ref.own, k) : at(ref.rec, k) } : null);
  document.querySelector('#hud').appendChild(panel);
  const elTime = panel.querySelector('#laptime'), elBest = panel.querySelector('#lapbest'), elCar = panel.querySelector('#lapcar');
  const elLast = panel.querySelector('#laplast'), elMsg = panel.querySelector('#lapmsg'), elDrec = panel.querySelector('.ldr');
  // (Rapla: the drift board's record and your best drift under the times, Martin 19 Dec 2026: "show perhaps my best,
  // record best lap drift score too. there seems to be more room in the main timer area"; the board from the room,
  // driftBoard, your best the higher of the board's row and this browser's laps)
  let driftTop = null, driftMe = '', drecKey = '';
  function renderDrec() {
    if (!elDrec) return;
    let mine = 0;
    for (const l of laps) if (l.drift > mine) mine = l.drift;
    const top = driftTop?.[0] || null, me = driftMe.toLowerCase();
    const row = me && driftTop ? driftTop.find((r) => (r.name || '').toLowerCase() === me) : null;
    if (row && row.pts > mine) mine = row.pts;
    const key = `${top?.pts}|${top?.name}|${mine}`;
    if (key === drecKey) return;
    drecKey = key;
    const esc = (t) => String(t).replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);
    const rec = top ? `<span><em>DRIFT RECORD</em><b>${fmtDrift(top.pts)}</b><small>${esc(top.name)}</small></span>` : '';
    const own = mine ? `<span><em>YOUR BEST DRIFT</em><b>${fmtDrift(mine)}</b></span>` : '';
    elDrec.innerHTML = rec + own;
    elDrec.classList.toggle('hidden', !rec && !own);
  }

  const st = {
    running: false, t0: 0, clk: 0, wall: null, carT: null, lag: 0, slow: 0, t: 0, off: 0, cps: new Set(), gate: 0, back: 0, along: null, hint: -1, onTrack: false, near: false,
    prev: null, prevTime: 0, splits: [], ref: null, inpT: {}, inpAt: null, tyT: {},
    cut: 0,           // which of the lap's penalty corners were cut in this lap (bits, piritacuts.js / audrucuts.js)
    cutDeep: 0,       // (and of Audru's, which were cut past the +2 s metre: +5 s)
    red: {},          // (Martin's red line at Audru: its crossing, audruredline.js)
    hush: 0,          // (seconds of the track's limits not called out yet: Ahvenisto's drift layout, ahvdrift.js)
    cutPen: 0,        // (the seconds of Audru's corner cuts in st.pen: an online race adds these to its finish, racemode.js)
    cutH: -1,         // (the lap point nearest the car when the Audru cuts last looked)
    pen: 0,           // penalty seconds in this lap's time: CRASH_PEN for each hard crash into a wall (cars/crash.js)
  };
  const start = { x: track.P[0][0], z: track.P[0][1], tx: track.tan[0][0], tz: track.tan[0][1], hw: track.HW[0] };

  // after an off-track cancel: a button back to the start, which after a moment flies into
  // the START button in the top bar so the player learns where to find it next time.
  // (Martin 29 Nov: it sat in the driver's eyesight too long. Now a small see-through pill tucked under the
  // lap timer, out of the road's view, gone after 2 s; the reason is the timer's own message line, no toast.)
  const back = document.createElement('button');
  back.id = 'lapback';
  back.className = 'hidden';
  back.dataset.act = 'home';
  back.innerHTML = '⌂ BACK TO START';
  document.querySelector('#hud').appendChild(back);
  let backTimer = 0, backAnim = null;
  function hideBack() {
    clearTimeout(backTimer);
    backAnim?.cancel(); backAnim = null;
    back.classList.add('hidden');
  }
  function offerBack() {
    hideBack();
    // under the lap timer, or under the checkpoint box when that shows (a short cut puts LAP CANCELLED there)
    const r = (split.classList.contains('hidden') ? panel : split).getBoundingClientRect();
    back.style.left = `${Math.round(r.left + r.width / 2)}px`;
    back.style.top = `${Math.round(r.bottom + 6)}px`;
    back.classList.remove('hidden');
    backTimer = setTimeout(() => {
      const home = document.querySelector('#topbar [data-act="home"]');
      const a = back.getBoundingClientRect(), b = home?.getBoundingClientRect();
      if (!b || !b.width) { hideBack(); return; }
      const dx = b.left + b.width / 2 - (a.left + a.width / 2), dy = b.top + b.height / 2 - (a.top + a.height / 2);
      const sc = Math.min(b.width / a.width, b.height / a.height);
      const base = getComputedStyle(back).transform;
      const from = base === 'none' ? '' : base;
      backAnim = back.animate([
        { transform: `${from} translate(0, 0) scale(1)`, opacity: 1 },
        { transform: `translate(${dx}px, ${dy}px) ${from} scale(${sc})`, opacity: 0.15 },
      ], { duration: 650, easing: 'cubic-bezier(.55,0,.35,1)', fill: 'forwards' });
      backAnim.onfinish = () => {
        hideBack();
        home.classList.remove('beckon'); void home.offsetWidth;
        home.classList.add('beckon');
        setTimeout(() => home.classList.remove('beckon'), 3200);
      };
    }, 2000);
  }
  back.addEventListener('click', () => setTimeout(hideBack, 0));

  // kind (for the game stats): 'off' the track, 'cut' (a short cut), 'jump' (a reset, a map drop or the garage), 'reset' (another car,
  // or another track's lap: Audru's rallycross). quiet: no toast either (the other lap's panel says why)
  function cancel(why, offer, kind = 'reset', quiet = false) {
    if (!st.running) return;
    onEvent?.(kind, st.cps.size);
    st.running = false;
    const part = rec?.cancel(onPart ? partS(CITY) * 10 : Infinity);     // (10 samples a second)
    if (part) onPart(part, kind, st.car);
    elMsg.textContent = why;
    // (with the offer the timer's line says why, red for a moment: no big notice over the road)
    if (!offer && !quiet) toast(why, 2600);
    if (kind === 'cut') {
      // where the checkpoint time would have shown, in red
      if (document.body.classList.contains('touch')) split.style.top = `${splitTop(panel)}px`;
      split.className = 'cut';
      split.innerHTML = '<span>SHORT CUT</span><b>LAP CANCELLED</b>';
      st.lastSplit = '';
      clearTimeout(splitTimer);
      splitTimer = setTimeout(() => split.classList.add('hidden'), 3800);
    }
    if (offer) {
      offerBack();
      elMsg.classList.remove('cancel'); void elMsg.offsetWidth;
      elMsg.classList.add('cancel');
    }
  }

  // this browser's own best lap in the car being driven (the overall best is the line above)
  let lastCar = null;
  function renderLast(carId = lastCar) {
    lastCar = carId;
    let b = null;
    for (const l of laps) if (l.car === carId && (!b || l.ms < b.ms)) b = l;
    elLast.innerHTML = b ? `<li><em>YOUR BEST</em> <b>${fmtTime(b.ms / 1000)}</b></li>` : '';
    renderDrec();
  }

  let lastBestKey = '';
  function renderBest(carId, carShort) {
    const b = bestFor(carId);
    const key = `${carId}|${b?.ms}|${b?.name}`;
    if (key === lastBestKey) return;
    lastBestKey = key;
    renderLast(carId);
    elCar.textContent = carShort;
    elBest.innerHTML = b ? `${fmtTime(b.ms / 1000)} <small>${escapeHtml(b.name)}</small>` : '<small>NO LAP YET</small>';
  }

  return {
    track,
    edgeShift: edges.shift,
    get running() { return st.running; },
    // on the lap's course or just beside it (Rapla: no BOOST or FLIP there, src/main.js)
    get near() { return !!st.near; },
    get passed() { return st.running ? st.cps.size : -1; },
    get laps() { return laps; },
    cancel,
    teleported() { st.prev = null; cancel('LAP CANCELLED', false, 'jump'); },
    // back to the last spot (R): a short hop, the lap keeps running
    hopped(x, z) { if (st.prev) st.prev = { x, z }; st.along = null; },
    // a hard crash into a wall (cars/crash.js: over 140 km/h and straight at it) in a timed lap: CRASH_PEN seconds
    // on the lap's time, however the car lands (Martin 26 Nov: a wall is no brake). The clock and the splits show
    // them from here on; the lap goes to the board with them, marked as penalty seconds (lap.pen). No notice at
    // the crash itself (Martin 27 Nov: "just dont show it"); the lap's own finish line still says INCL. +N S.
    // Majoraadi's run keeps its notice (raadi.js).
    crashed() {
      if (!st.running) return;
      st.pen += CRASH_PEN;
    },
    get pen() { return st.running ? st.pen : 0; },
    refreshBest() { lastBestKey = ''; },
    driftBoard(top, me = '') { driftTop = top || null; driftMe = me || ''; renderDrec(); },
    // the glowing frame at the finish during an online race (racemode.js)
    finishHalo(on) { decor.finishHalo(on); },
    // car: physics state; carId / carShort: which car is driving; inp: what is driving it
    // ('kb' keyboard, 'pad' gamepad, 'wheel', 'touch' phone or tablet)
    update(car, carId, carShort, inp = 'kb') {
      // (a lap is driven in one car: another car picked during it, in the garage or by any way the page has, voids
      // it; Martin 16 Dec 2026: "car change during hotlapping everywhere should void the lap")
      if (st.running && st.car && carId !== st.car) cancel('ANOTHER CAR · LAP CANCELLED', false, 'reset');
      const x = car.x, z = car.z;
      if (drift) { driftDims = dimsOf(car.spec); driftHold = holdOf(car.spec); }
      // a corner cut that costs time on the Pirita-Kose lap (piritacuts.js): its seconds, each corner's once a lap
      // (a line that counts when crossed is looked at from where the car was the frame before)
      if (st.running && TALLINN) {
        const m = cutsAt(x, z, 0, st.cutX, st.cutZ) & ~st.cut;
        for (let k = 0; m >> k; k++) if (m & (1 << k)) { st.cut |= 1 << k; st.pen += CUT_PENS[k]; toast(`${CUT_NAMES[k]} · +${CUT_PENS[k]} S`, 2600); }
      }
      // the Audru circuit's (audrucuts.js, Martin 6 Dec 2026): the car's middle over 1.5 m past a bend's inside line +2 s,
      // over 2.5 m +5 s, each bend's once a lap, the bigger (a bend first cut light and then deep: 3 s more). The nearest
      // lap point is looked for round the last one while the car moves on. The toast says PENALTY (Martin 9 Dec 2026: "in
      // the main track change the corner cut text to penalty", as the rallycross's)
      if (st.running && audru) {
        const jumped = st.cutX == null || Math.hypot(x - st.cutX, z - st.cutZ) > 40;
        const m = audru.cutsAt(x, z, 0, jumped ? -1 : st.cutH), d = audru.deep & ~st.cutDeep;
        st.cutH = audru.last;
        if (d) {
          const add = st.cut & d ? AUDRU_PEN - AUDRU_LIGHT : AUDRU_PEN;
          st.cut |= d; st.cutDeep |= d; st.pen += add; st.cutPen += add; toast(`PENALTY · +${add} S`, 2600);
        } else if (m & ~st.cut) { st.cut |= m; st.pen += AUDRU_LIGHT; st.cutPen += AUDRU_LIGHT; toast(`PENALTY · +${AUDRU_LIGHT} S`, 2600); }
        // (and Martin's red line beside the circuit, either way, once a lap: audruredline.js)
        if (jumped) st.red.x = null;
        if (redStep(st.red, x, z)) { st.pen += RED_PEN; st.cutPen += RED_PEN; toast(`PENALTY · +${RED_PEN} S`, 2600); }
      } else if (st.running && limits && car.spec && Number.isFinite(car.yaw)) {
        // Rapla's kart track (raplalimits.js, Martin 14 Dec 2026): all four wheels over 0.2 m past a white line +2 s, over
        // 1.2 m +5 s, once a lap for each bend with the straights' halves beside it, the bigger (first a little and then
        // far: 3 s more)
        const jumped = st.cutX == null || Math.hypot(x - st.cutX, z - st.cutZ) > 40;
        const o = limits.over(x, z, car.yaw, st.dims ||= dimsOf(car.spec), jumped ? -1 : st.cutH);
        st.cutH = limits.last;
        if (o && o[1] > LIM_FREE) {
          const bit = 1 << o[0], deep = o[1] > LIM_FREE + LIM_STEP;
          const add = deep && !(st.cutDeep & bit) ? (st.cut & bit ? LIM_PEN - LIM_LIGHT : LIM_PEN) : !deep && !(st.cut & bit) ? LIM_LIGHT : 0;
          if (add) { st.cut |= bit; if (deep) st.cutDeep |= bit; st.pen += add; st.cutPen += add; st.hush += add; }
        }
        if (st.hush && !lane?.inLane(x, z)) { toast(`TRACK LIMITS · +${st.hush} S`, 2600); st.hush = 0; }
      } else st.cutH = -1;
      st.cutX = x; st.cutZ = z;
      // the lap clock: the car's own clock frame by frame, but a gap in the driving (the garage, the menu, the
      // city map, another tab) counts at the wall clock's pace, so a stop on a lap costs its time (Martin,
      // 2026-11-22: the timer stood still in the garage and went on from there). A new car's clock starts at 0.
      const wall = performance.now() / 1000;
      if (st.wall != null) {
        const ds = car.time - (st.carT ?? car.time), dw = wall - st.wall;
        const add = dw > 1 ? Math.max(dw, ds) : Math.max(0, ds);
        st.clk += add;
        // (how far the game has fallen behind real time on this lap, and what of that is past SLOW_FREE: added once)
        if (st.running) {
          st.lag += dw - add;
          const over = st.lag - SLOW_FREE;
          if (over > st.slow) { st.clk += over - st.slow; st.slow = over; }
        }
      }
      st.wall = wall; st.carT = car.time;
      const time = st.clk;
      // seconds of the lap driven with each kind of control (moving only); the lap is put down to the most used
      if (st.running && st.inpAt != null && Math.abs(car.vx) > 2) {
        const dtk = Math.max(0, Math.min(0.1, time - st.inpAt)), ty = car.tyres === 'gravel' ? 'gravel' : 'road';
        st.inpT[inp] = (st.inpT[inp] || 0) + dtk;
        st.tyT[ty] = (st.tyT[ty] || 0) + dtk;        // (the tyres on for most of the lap are the lap's tyres)
      }
      st.inpAt = time;
      const near = track.nearest(x, z, st.hint);
      // the wrong way: metres along the lap since the last frame, counted only while the car follows the line
      // from frame to frame (a jump to another part of the lap, at the Jakobi crossing, says nothing about the
      // way it goes). Backwards adds up, forwards pays it back; overshooting a corner and reversing to it stays
      // well inside the limit.
      const along = near.d < 30 ? track.s[near.i] + near.t * Math.hypot(track.P[(near.i + 1) % track.N][0] - track.P[near.i][0], track.P[(near.i + 1) % track.N][1] - track.P[near.i][1]) : null;
      if (st.running && along != null && st.along != null && st.hint >= 0) {
        let ds = along - st.along;
        if (ds > track.length / 2) ds -= track.length; else if (ds < -track.length / 2) ds += track.length;
        if (Math.abs(ds) < 40) st.back = Math.max(0, st.back - ds);
      }
      st.along = along;
      st.hint = near.d < 30 ? near.i : -1;
      const hw = track.HW[near.i] ?? 6;
      const onTrack = near.d < hw + OFF_MARGIN;
      if (lane && st.running && near.d > hw + lane.LANE_OFF && lane.inLane(x, z) && !racing?.()) cancel('DRIFT LAYOUT · NO LAP', false, 'off', true);
      st.near = near.d < hw + NEAR;

      if (st.prev) {
        const moved = Math.hypot(x - st.prev.x, z - st.prev.z);
        if (moved > 40) { st.prev = null; cancel('LAP CANCELLED', false, 'jump'); }   // reset, map drop or garage
        else {
          // the start/finish line
          const a = (st.prev.x - start.x) * start.tx + (st.prev.z - start.z) * start.tz;
          const b = (x - start.x) * start.tx + (z - start.z) * start.tz;
          if (a < 0 && b >= 0) {
            const f = a / (a - b);
            const cx = st.prev.x + (x - st.prev.x) * f, cz = st.prev.z + (z - st.prev.z) * f;
            const lat = Math.abs(-(cx - start.x) * start.tz + (cz - start.z) * start.tx);
            // (a car in the air on a kickflip starts no lap: once a lap is on there are none, and its first seconds
            // are not flown either. Martin 26 Nov 2026: "before hotlap starts in spawn it is ok to flip")
            if (lat < start.hw + 6 && car.rocket?.flight && !st.running) toast('LAND FIRST · NO LAP FROM THE AIR', 2600);
            else if (lat < start.hw + 6) {
              const tc = st.prevTime + (time - st.prevTime) * f;
              if (st.running) {
                const lapT = tc - st.t0;
                const missed = track.gates.length - st.gate;
                if (missed === 0 && lapT > MIN_LAP) {
                  const ref = st.ref;
                  const used = Object.entries(st.inpT).sort((p, q) => q[1] - p[1])[0]?.[0] || inp;
                  // (the time on the board: the driving and the penalty seconds; the replay and the server's clock have the driving)
                  const total = lapT + st.pen;
                  const lap = { ms: Math.round(total * 1000), car: carId, carShort, at: new Date().toISOString(), splits: st.splits.slice(), cp: CP_KEY, inp: used };
                  // (its replay: kept apart from the lap, which goes into this browser's list of laps)
                  const trace = rec?.finish(tc, time, car);
                  if ((st.tyT.gravel || 0) > (st.tyT.road || 0)) lap.ty = 'gravel';
                  if (st.pen) lap.pen = st.pen;
                  if (st.cutPen) lap.cut = st.cutPen;      // (of them the corner cuts': an Audru race's finish has these, racemode.js)
                  // (Rapla: the lap's drift score, when its drive was kept; the server counts it again from the drive)
                  const dpts = drift && trace ? drift.points : null;
                  if (dpts != null) { lap.drift = dpts; lap.dty = driftTyres(st.tyT, car.tyres); }
                  // (LAP, not FINISH: a hotlap's end, not to be taken for a race's; Martin 3 Dec 2026)
                  showSplit('LAP', total, refAt(ref || refLaps(carId), null));
                  if (dpts != null) {
                    // (beside the lap's time where the checkpoint times show, with whether it is this browser's best)
                    let was = 0;
                    for (const l of laps) if (l.drift > was) was = l.drift;
                    // (on a row of its own under the time, so the pill stays as narrow as the lap box: Martin 19 Dec 2026,
                    // "over lapping texts at lap end", where one long row ran off a 1225 px screen's pill)
                    // (a phone: one line, and gone at the usual time, as it covers the lap box there; Martin 19 Dec 2026,
                    // "On phone make to pill disappearstil at the regular time. Also the results pill, convert itd to one line")
                    const dr = `<span class="dr">${dpts > was && was ? 'BEST DRIFT' : 'DRIFT'}</span><b class="dr">${fmtDrift(dpts)}</b>`;
                    if (document.body.classList.contains('touch')) split.insertAdjacentHTML('beforeend', dr);
                    else {
                      split.innerHTML = `<div class="r">${split.innerHTML}</div><div class="r">${dr}</div>`;
                      split.classList.add('two');
                      // (it stays 10 s, Martin 19 Dec 2026: "the last lap score, let it stay on for like 10s")
                      clearTimeout(splitTimer);
                      splitTimer = setTimeout(() => split.classList.add('hidden'), 10000);
                    }
                    st.lastSplit += ` · DRIFT ${fmtDrift(dpts)}`;
                  }
                  // the best before this lap (it counted itself once it was in the list, so no lap was ever a record)
                  const b = bestFor(carId);
                  const pb = !b || lap.ms < b.ms;
                  // your own best in the car before this lap: beating it (when it is not also the record)
                  // gets a NEW PERSONAL BEST banner (Martin 24 Nov)
                  let mine = null;
                  for (const l of laps) if (l.car === carId && (!mine || l.ms < mine.ms)) mine = l;
                  const own = !pb && mine && lap.ms < mine.ms ? { ms: mine.ms } : null;
                  laps.push(lap);
                  if (laps.length > 200) laps.splice(0, laps.length - 200);
                  try { localStorage.setItem(LOCAL_KEY, JSON.stringify(laps)); } catch { /* private mode */ }
                  renderLast();
                  // a record gets the big LAP RECORD banner (racemode.js) instead of a toast
                  if (!pb && !own) toast(`LAP · ${fmtTime(total)}${st.pen ? ` · INCL. +${st.pen} S` : ''}${dpts != null ? ` · DRIFT ${fmtDrift(dpts)}` : ''}`, 4000, dpts != null ? { jump: true } : undefined);
                  onLap?.(lap, { rec: pb, prev: b, own, trace });
                } else if (missed) { toast('CHECKPOINT MISSED · LAP NOT COUNTED', 2600); onEvent?.('missed'); }
              } else toast('GO!', 1200);
              onEvent?.('start');
              st.running = true; st.car = carId; hideBack(); st.t0 = tc; st.lag = st.slow = 0; drift?.reset(); rec?.begin(tc); st.inpT = {}; st.tyT = {}; st.cps.clear(); st.gate = 0; st.back = 0; st.splits = []; st.lastSplit = ''; st.off = 0; st.pen = 0; st.cut = 0; st.cutDeep = 0; st.cutPen = 0; st.hush = 0; st.dims = null; st.red = {}; elMsg.textContent = ''; elMsg.classList.remove('cancel');
              st.ref = null;   // picked at the first checkpoint, then kept for the whole lap
            }
          }
          // between the two trees on the lawn at the start of Baeri, on a hotlap or in a race: NICE CUT! (no rule, no penalty)
          if (TARTU && (st.running || racing?.())) nice.check(st.prev.x, st.prev.z, x, z);
          if (st.running) {
            // the gates in order (checkpoints among them): the next one counts; one further on touched first is a
            // short cut, at once where only a short cut gets there, else when the next checkpoint or the finish comes
            const G = track.gates;
            // One gate missed is forgiven when the next is passed (Martin, 24 Nov: running wide onto the grass must
            // not cost the lap); a short cut leaves out at least two.
            const pass = (g) => {
              st.gate++;
              if (g.cp < 0) return;
              const k = g.cp;
              st.cps.add(g.i);
              if (st.cps.size === 1) onEvent?.('cp1');   // (for the game stats: a lap that got going)
              const t = time - st.t0 + st.pen;
              st.splits[k] = Math.round(t * 1000);
              if (!st.ref) st.ref = refLaps(carId);
              showSplit(`CHECKPOINT ${st.cps.size}/${track.checkpoints.length}`, t, refAt(st.ref, k));
            };
            for (let j = st.gate; st.running && j < G.length; j++) {
              const g = G[j];
              if (!throughGate(g, st.prev.x, st.prev.z, x, z)) continue;
              if (j === st.gate + 1) pass(G[st.gate]);
              else if (j > st.gate) { if (g.strict) cancel(CUT_TEXT, true, 'cut'); break; }
              pass(g);
            }
            if (st.running && st.back > BACK_LIMIT) cancel('WRONG WAY · LAP CANCELLED', true, 'cut');
            if (st.running && !onTrack) {
              st.off += moved;
              if (st.off > OFF_LIMIT) cancel('OFF THE TRACK · LAP CANCELLED', true, 'off');
            }
          }
        }
      }
      st.prev = { x, z };
      st.prevTime = time;
      st.onTrack = onTrack;
      rec?.frame(time, car);

      const show = st.running || st.near;
      edges.update(x, z);
      edges.fade(show && !edgesOff());
      // (the boards, gantry and landmarks built as the car comes near: let into the picture once their shaders
      // are ready, src/warm.js; on an iPhone the start boards' first frame waited for four new shaders)
      warm.scope(() => { decor.update(x, z, performance.now() / 1000); landmarks.update(x, z); });
      decor.group.visible = show;
      panel.classList.toggle('hidden', !show);
      if (show) {
        setText(elTime, st.running ? fmtTime(time - st.t0 + st.pen) : '0:00.00');
        if (drift) {
          // (written only when it changes: ten times a second at the most)
          const on = st.running && rec.on, pts = on ? drift.points : -1, live = on && drift.live;
          if (pts !== driftShown) { driftShown = pts; elDriftRow.classList.toggle('hidden', !on); if (on) elDrift.textContent = fmtDrift(pts); }
          if (live !== driftLive) { driftLive = live; elDriftRow.classList.toggle('on', live); }
          if (on) {
            const c = drift.combo, x = '×' + c.toFixed(1), a = Math.round(Math.min(Math.abs(drift.angle), 99)) + '°', max = c >= COMBO_MAX;
            if (x !== driftX) { driftX = x; elDriftX.textContent = x; }
            if (a !== driftA) { driftA = a; elDriftAt.textContent = a; }
            if (max !== driftMax) { driftMax = max; elDriftX.classList.toggle('max', max); }
            // (a combo that went: its ×1.0 pale for a moment, as the Audru pill had it, and the slide's points kept
            // as they ended meanwhile)
            if (drift.lost) driftLost = time + 0.7;
            const fade = time < driftLost;
            if (fade !== driftFade) { driftFade = fade; elDriftRow.classList.toggle('lost', fade); }
            // (Martin 19 Dec 2026, of four drafts: "the layout and details of D" in the pill on the right: the combo
            // as a line filling to ×5 and the slide's own points under the score; a transform, no layout)
            driftShow(car, live, c, x, fade);
            // (the standout moments: a change of side in a long slide, a whole multiplier from x2)
            if (c <= 1) { flySide = 0; flyStep = 1; }
            else if (live) {
              const side = Math.sign(drift.angle), step = Math.floor(c + 1e-9);
              if (step > flyStep && step >= 2) { flyUp(`×${step}`, car); sound?.('step', step); }
              else if (flySide && side && side !== flySide && c >= SWITCH_AT) flyUp(`⇄ ×${c.toFixed(1)}`, car);
              flyStep = step; if (side) flySide = side;
            }
          } else driftShow(car, false, 1, '', false, true);
        }
        panel.classList.toggle('idle', !st.running);
        renderBest(carId, carShort);
        if (!st.running && !elMsg.textContent) elMsg.textContent = 'CROSS THE LINE TO START HOTLAP';
        if (st.running && st.back > BACK_WARN) elMsg.textContent = `WRONG WAY ${Math.round(st.back)} / ${BACK_LIMIT} M`;
        else if (st.running && st.off > 60) elMsg.textContent = `OFF TRACK ${Math.round(st.off)} / ${OFF_LIMIT} M`;
        else if (st.running && st.lastSplit) { if (elMsg.innerHTML !== st.lastSplit) elMsg.innerHTML = st.lastSplit; }
        else if (st.running) elMsg.textContent = `CHECKPOINTS ${st.cps.size}/${track.checkpoints.length}`;
      }
    },
  };
}

export function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
}

// The street centre lines of the map are hand-digitised and wander by a few tens of centimetres, and
// the ground paints each road (and its kerb line) along them, so the kerbs of the lap zigzagged next
// to the straight glow. Along the lap, pull those centre lines onto the track's smooth centre line
// (resampled every 2 m), easing back to the mapped line where a street leaves the track.
export function snapRoadsToTrack(vectors) {
  const track = createTrack();
  const { P, tan, N } = track;
  const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2) continue;
    // quick reject: no vertex anywhere near the track
    let near = false;
    for (let k = 0; k < r.pts.length - 1 && !near; k++) {
      const a = r.pts[k], b = r.pts[k + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      for (let t = 0; t <= l && !near; t += 8) {
        const n = track.nearest(a[0] + (b[0] - a[0]) * (t / (l || 1)), a[1] + (b[1] - a[1]) * (t / (l || 1)));
        near = n.i >= 0 && n.d < 4;
      }
    }
    if (!near) continue;
    const out = [];
    let hint = -1, moved = false;
    for (let k = 0; k < r.pts.length - 1; k++) {
      const a = r.pts[k], b = r.pts[k + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
      const steps = Math.max(1, Math.ceil(l / 2));
      for (let s = 0; s < steps; s++) {
        const x = a[0] + (dx * s) / steps, z = a[1] + (dz * s) / steps;
        const n = track.nearest(x, z, hint);
        let w = 0, q = null;
        if (n.i >= 0) {
          hint = n.i;
          const i = n.i, j = (i + 1) % N;
          q = [P[i][0] + (P[j][0] - P[i][0]) * n.t, P[i][1] + (P[j][1] - P[i][1]) * n.t];
          const along = Math.abs((dx * tan[i][0] + dz * tan[i][1]) / (l || 1));
          w = smooth((3 - n.d) / 1.5) * smooth((along - 0.85) / 0.1);
        }
        if (w > 0) moved = true;
        out.push(w > 0 ? [x + (q[0] - x) * w, z + (q[1] - z) * w] : [x, z]);
      }
    }
    out.push(r.pts[r.pts.length - 1]);
    if (moved) r.pts = out;
  }
}

// The ground is a 2 m height grid. Where a levelled street meets a rising bank, the crease between
// them runs in steps across the grid, and the kerb line and glow painted on it rise and fall with
// each step: seen along the street they zigzag. Along the lap, level a strip of about a metre beyond
// each kerb to the height of the street, so the crease sits back on the verge and the kerb lies flat.
// Done to the height data as each piece of the map loads, so the cars and the ground agree.
export function levelTrackShoulders(world) {
  const track = createTrack();
  const { P, HW, N } = track;
  const hm = world.meta.height, hn = hm.n, res = hm.res;
  const FULL = 1.2, FADE = 2.4;
  let REACH = 0; for (let i = 0; i < N; i++) REACH = Math.max(REACH, HW[i] + FADE + 0.1);     // further from the lap than this, nothing changes
  const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
  // 8 m squares that have any of the lap within REACH: a grid point outside them is not looked up at all.
  // (Asking for the nearest piece of the lap at every one of a map square's 66 thousand grid points was 30 ms
  // in one go as the square arrived, on the test drive of 21 Nov 2026; the answer is unchanged.)
  const SQ = 8, sqKey = (cx, cz) => (cx + 32768) * 65536 + (cz + 32768), squares = new Set();
  let seg = 0; for (let i = 0; i < N; i++) { const j = (i + 1) % N; seg = Math.max(seg, Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1])); }
  for (let i = 0; i < N; i++) {
    const R = REACH + seg;
    for (let cx = Math.floor((P[i][0] - R) / SQ); cx <= Math.floor((P[i][0] + R) / SQ); cx++) for (let cz = Math.floor((P[i][1] - R) / SQ); cz <= Math.floor((P[i][1] + R) / SQ); cz++) squares.add(sqKey(cx, cz));
  }
  world.onSectorGround((s) => {
    const H = s.H;
    if (!H) return;
    const span = (hn - 1) * res;
    // any of the lap in or near this piece of the map?
    let any = false;
    for (let i = 0; i < N && !any; i += 4) any = P[i][0] > s.x0 - 12 && P[i][0] < s.x0 + span + 12 && P[i][1] > s.z0 - 12 && P[i][1] < s.z0 + span + 12;
    if (!any) return;
    const at = (x, z) => {             // this piece's own ground, clamped to it
      let fx = Math.max(0, Math.min(hn - 1.001, (x - s.x0) / res)), fz = Math.max(0, Math.min(hn - 1.001, (z - s.z0) / res));
      const c = Math.floor(fx), r = Math.floor(fz);
      fx -= c; fz -= r;
      const i = r * hn + c;
      return ((H[i] * (1 - fx) + H[i + 1] * fx) * (1 - fz) + (H[i + hn] * (1 - fx) + H[i + hn + 1] * fx) * fz);
    };
    const edits = [];
    for (let r = 0; r < hn; r++) {
      for (let c = 0; c < hn; c++) {
        const x = s.x0 + c * res, z = s.z0 + r * res;
        if (!squares.has(sqKey(Math.floor(x / SQ), Math.floor(z / SQ)))) continue;
        const n = track.nearest(x, z, -1, REACH);
        if (n.i < 0) continue;
        const hw = HW[n.i], d = n.d - hw;
        if (d < -0.6 || d > FADE) continue;
        const j = (n.i + 1) % N;
        const cx = P[n.i][0] + (P[j][0] - P[n.i][0]) * n.t, cz = P[n.i][1] + (P[j][1] - P[n.i][1]) * n.t;
        const w = d <= FULL ? 1 : 1 - smooth((d - FULL) / (FADE - FULL));
        edits.push([r * hn + c, at(cx, cz), w]);
      }
    }
    for (const [k, road, w] of edits) H[k] = Math.round(H[k] + (road - H[k]) * w);
  });
}
