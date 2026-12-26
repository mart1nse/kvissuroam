// The drag race's action replay (Martin 2 Dec 2026: "in the race results add a replay button, and when clicking on it
// show an action replay of the race starting from about 2 sec before green. use 3-4 different camera angles to do it.
// 50m from the finish switch the camera to be after the finish line, higher up pointing toward the start line. so you
// see the both cars coming and cross the line").
//
// Nothing is built or loaded for it until REPLAY is pressed. While a tree and a run are on, both cars are written down
// as they are drawn on this page, 30 times a second at most: ours as it goes out to the others (multiplayer.js
// poseNow), the other driver's as their feed puts it (drag.js dragPose), into one typed array made at the first run
// (about 220 KB) and reused. REPLAY makes of that two record-lap replays (src/race/replay.js: { ms, n, frames } ten
// samples a second) on one clock from 2 s before green, played as two cars by multiplayer.js (playPair) and watched
// as a lap record's replay is (spectate.js), with its own cameras here.
//
// Each car's drive is fitted to the race's figures (the server's: R/T, the 60 ft, 330 ft, 1/8, 1000 ft, finish): the
// moment its nose passed each mark on this page's copy is moved to the moment the timeslip has for it, so the cars
// cross the line in the replay as the result says, even where the other car's feed came late.
import { COURSE, D, FINISH, SPLITS } from './dragcourse.js';
import { FIELDS, STEP, POSE_DEC, replayAt, pack, unpack, unb64 } from './replay.js';

const HZ = 30;                       // samples a second at most
const PRE_S = 2.0;                   // the replay starts this long before green
const REC_PRE_S = 2.6;               // and the writing down a little before that
const MAX_S = 45;                    // s after green: nothing written down later
const AFTER_S = 2.6;                 // the replay ends this long after the last car over the line
const ROW = 1 + 2 * FIELDS;          // a sample: time from green, our pose, theirs (NaN: none)
const ROWS = Math.ceil((REC_PRE_S + MAX_S) * HZ) + 8;
const ROLL = 0.2;                    // (drag.js: the nose's way out of the stage beam, where R/T ends)
const FINISH_CAM_M = 50;             // the finish line's camera from the first car this far from the line
const ANG = new Set([3, 4, 5, 8]);

// m from a car's place forward to its nose (drag.js noseOff)
const noseOff = (s) => { const L = s?.wheelbase || 2.6; return L * (s?.cgFront ?? 0.5) - L / 2 + (s?.halfLen ?? L / 2 + 0.85); };
const noseD = (p, spec) => D.sv(p[0], p[1])[0] + noseOff(spec);

export function createDragTape() {
  let buf = null, n = 0, on = false, lastT = -Infinity, run = '';
  return {
    get on() { return on; },
    get run() { return run; },
    get n() { return n; },
    // a new tree: what was written down before goes
    begin(id) { buf ||= new Float32Array(ROWS * ROW); n = 0; on = true; lastT = -Infinity; run = id; },
    end() { on = false; },
    drop() { on = false; n = 0; run = ''; },
    // (a practice's name as the server gave it, after the page's own: drag.js)
    rename(id) { run = id; },
    // t: s from green; mine, theirs: pose arrays (theirs null: not seen)
    frame(t, mine, theirs) {
      if (!on || t < -REC_PRE_S) return;
      if (t > MAX_S || n >= ROWS) { on = false; return; }
      if (t - lastT < 1 / HZ - 1e-4) return;
      lastT = t;
      const o = n * ROW;
      buf[o] = t;
      for (let k = 0; k < FIELDS; k++) buf[o + 1 + k] = mine[k];
      for (let k = 0; k < FIELDS; k++) buf[o + 1 + FIELDS + k] = theirs ? theirs[k] : NaN;
      n++;
    },
    // the two replays: { a, b, t0, end } (b null: no other car), or null when too little was written down
    // a: { res, spec, name } of ours, b: of theirs (res: the race's figures, null: none)
    build(a, b) {
      if (!buf || n < 10) return null;
      const ra = side(buf, n, 0, a), rb = b ? side(buf, n, 1, b) : null;
      if (!ra) return null;
      // (from 2 s before green, or where the writing down began, to the last car over the line and a little more)
      const t0 = Math.max(-PRE_S, buf[0]);
      const tots = [ra.fin, rb?.fin].filter(Number.isFinite);
      const last = buf[(n - 1) * ROW];
      const end = Math.min(last, tots.length ? Math.max(...tots) + AFTER_S : last);
      if (end - t0 < 1) return null;
      const make = (r) => r && sampled(buf, n, r, t0, end);
      return { a: make(ra), b: make(rb), t0, end };
    },
  };
}

// one car's column (0 ours, 1 theirs): its noses' moments at the marks fitted to the race's figures
function side(buf, n, c, { res, spec }) {
  const off = 1 + c * FIELDS;
  let first = -1;
  for (let i = 0; i < n; i++) if (Number.isFinite(buf[i * ROW + off])) { first = i; break; }
  if (first < 0) return null;
  // the moments this page saw the nose pass each mark
  const marks = [ROLL, ...SPLITS.map((s) => s[1]), FINISH];
  const seen = marks.map(() => null);
  let prevD = null, prevT = 0;
  const p = new Float64Array(FIELDS);
  for (let i = first; i < n; i++) {
    const o = i * ROW;
    if (!Number.isFinite(buf[o + off])) continue;
    for (let k = 0; k < FIELDS; k++) p[k] = buf[o + off + k];
    const d = noseD(p, spec), t = buf[o];
    if (prevD != null) for (let m = 0; m < marks.length; m++) if (seen[m] == null && d >= marks[m] && prevD < marks[m]) seen[m] = prevT + (t - prevT) * (marks[m] - prevD) / Math.max(1e-6, d - prevD);
    prevD = d; prevT = t;
  }
  // the timeslip's moments for the same marks (from green: R/T, then R/T plus each split)
  const rt = Number.isFinite(res?.rt) ? res.rt : null;
  const want = rt == null || res.dnf ? marks.map(() => null) : [rt, ...[...SPLITS.map((s) => s[0]), 'et'].map((k) => (Number.isFinite(res[k]) ? rt + res[k] : null))];
  // knots of replay time -> time as written down, both rising
  const kn = [[-10, -10]];
  if (!(rt != null && rt < 0)) kn.push([0, 0]);
  for (let m = 0; m < marks.length; m++) {
    if (want[m] == null || seen[m] == null) continue;
    const [lt, lr] = kn[kn.length - 1];
    if (want[m] > lt + 0.02 && seen[m] > lr + 0.02) kn.push([want[m], seen[m]]);
  }
  const z = marks.length - 1, fin = want[z] != null && seen[z] != null ? want[z] : seen[z];
  return { col: c, first, kn, fin: fin ?? null };
}
// replay time T -> written-down time, and how fast that runs
function warp(kn, T) {
  let i = kn.length - 1;
  while (i > 0 && kn[i][0] > T) i--;
  if (i === kn.length - 1) return [kn[i][1] + (T - kn[i][0]), 1];
  const [a, ra] = kn[i], [b, rb] = kn[i + 1];
  const k = (rb - ra) / (b - a);
  return [ra + (T - a) * k, k];
}
// the column's pose at written-down time t, between the two samples around it (out)
function at(buf, n, col, first, t, out) {
  const off = 1 + col * FIELDS;
  let lo = first, hi = n - 1;
  if (t <= buf[lo * ROW]) { for (let k = 0; k < FIELDS; k++) out[k] = buf[lo * ROW + off + k]; return out; }
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (buf[m * ROW] <= t) lo = m; else hi = m; }
  let A = lo * ROW, B = hi * ROW;
  // (a gap in their feed: the nearest sample there is)
  if (!Number.isFinite(buf[B + off])) B = A;
  if (!Number.isFinite(buf[A + off])) { let j = lo; while (j > first && !Number.isFinite(buf[j * ROW + off])) j--; A = j * ROW; B = A; }
  const span = buf[B] - buf[A], f = span > 1e-6 ? Math.max(0, Math.min(1, (t - buf[A]) / span)) : 0;
  for (let k = 0; k < FIELDS; k++) {
    const x = buf[A + off + k], y = buf[B + off + k];
    let d = y - x;
    if (ANG.has(k)) d = Math.atan2(Math.sin(d), Math.cos(d));
    out[k] = k === 9 || k === 10 || k === 20 ? (f < 0.5 ? x : y) : x + d * f;
  }
  return out;
}
// ten samples a second on the race's clock from t0 to end, as a record lap's replay keeps them
function sampled(buf, n, r, t0, end) {
  const frames = [], N = Math.floor((end - t0) / STEP + 1e-6) + 1;
  for (let i = 0; i < N; i++) {
    const T = t0 + i * STEP, [t, k] = warp(r.kn, T), out = new Float64Array(FIELDS);
    at(buf, n, r.col, r.first, t, out);
    out[6] *= k; out[7] *= k;                 // (the speed as the fitted clock runs: the wheels and the sound go with it)
    out[20] = (out[20] | 0) & ~(8 | 64);      // (no HOTLAP glow)
    frames.push(out);
  }
  return { n: frames.length, ms: Math.round((N - 1) * STEP * 1000), frames };
}

// ---- kept with the strip's history (Martin 3 Dec 2026: "replay button to last drag races"). Once the server has judged
// a race it gives each driver's page a key (worker/drag.js close), and the first page to send the replay with it has it
// kept beside the race (worker/index.js dragReplayTake, GET /api/dragreplay?id): the two cars as REPLAY plays them
// here, each packed as a record lap's replay (replay.js pack: about 4 to 8 KB a car), a in lane `la` (0 left, 1 right).
const flat = (x) => {
  const SC = POSE_DEC.map((d) => 10 ** d), data = new Int32Array(x.n * FIELDS);
  x.frames.forEach((f, i) => { for (let k = 0; k < FIELDS; k++) data[i * FIELDS + k] = Math.round(f[k] * SC[k]); });
  return { n: x.n, ms: x.ms, data };
};
export async function packPair(r, jobs = null) {
  return { t0: r.t0, la: r.lane === 1 ? 1 : 0, a: await pack(flat(r.a), jobs), b: r.b ? await pack(flat(r.b), jobs) : null };
}
// the server's copy back: { t0, la, a, b } with a and b as REPLAY's ({ ms, n, frames }, b null: one car)
export async function unpackPair(j) {
  if (!j || typeof j.a !== 'string') return null;
  return { t0: Number(j.t0) || 0, la: j.la === 1 ? 1 : 0, a: await unpack(unb64(j.a)), b: typeof j.b === 'string' ? await unpack(unb64(j.b)) : null };
}

// ---- the cameras (Martin 2 Dec, second round: "add more different angles and they can move around, make it
// cinematic and check that always at least one car is shown ... a combo of telephoto lenses and other focal lengths. Do
// something more catching with the start too. Keep the last part looking back at the start ... 20m closer").
// The cuts are planned once, from the whole replay (plan): each shot from where the first car is (its nose down the
// strip, `lead`) or the race's clock, so a shot knows its own length and moves through it (u: 0 to 1). Every frame the
// two cars are checked against the view (seen): a shot that would show neither is replaced, for that frame, by one
// behind the leading car (`fix`), and tools/drag-replay-test.mjs counts those over the whole replay.
const FINISH_BACK = 14;              // m past the line the last camera stands (Martin: 20 m nearer the start than the first 34)
const SHOTS = [
  // 0 low in front of the line, the tree's dark shape between the two cars, pushing in slowly
  { name: 'front', end: (T) => T >= -0.9 },
  // 1 a long lens from far behind, over both cars to the tree as the ambers run down and it goes green
  { name: 'tree', end: (T) => T >= 0.35 },
  // 2 low by the line on the left, wide: they leave past the camera
  { name: 'launch', end: (T, lead) => lead >= COURSE.shots.launch && T >= 1.4 },
  // 3 rolling alongside, low and rising
  { name: 'dolly', end: (T, lead) => lead >= COURSE.shots.dolly },
  // 4 a very long lens head on, from down the strip short of the finish: the two coming at it, squeezed together
  { name: 'tele', end: (T, lead) => lead >= COURSE.shots.tele },
  // 5 from high behind, swinging across over them
  { name: 'heli', end: (T, lead) => lead >= COURSE.shots.heli },
  // 6 low at the side before the line, a long lens turning with them
  { name: 'side', end: (T, lead) => lead >= FINISH - FINISH_CAM_M },
  // 7 past the finish line, higher up, looking back towards the start
  { name: 'finish', end: () => false },
];
// the two cars' places on the strip from their poses: { na, nb: noses (-Inf: none), ca, cb: [d, w] }
function strip(a, b, specA, specB) {
  const ca = a && D.sv(a[0], a[1]), cb = b && D.sv(b[0], b[1]);
  return { ca, cb, na: ca ? ca[0] + noseOff(specA) : -Infinity, nb: cb ? cb[0] + noseOff(specB) : -Infinity };
}
// the shots' moments from the replays (a, b: { frames, ms } on one clock from t0): [{ s, T0, T1 }]
export function plan(a, b, t0, specA, specB) {
  const pa = new Float64Array(FIELDS), pb = new Float64Array(FIELDS), out = [];
  const end = t0 + a.ms / 1000;
  let s = 0, from = t0;
  for (let T = t0; T <= end + 1e-6; T += 0.05) {
    replayAt(a, T - t0, pa);
    if (b) replayAt(b, T - t0, pb);
    const { na, nb } = strip(pa, b ? pb : null, specA, specB);
    const lead = Math.max(na, nb);
    while (s < SHOTS.length - 1 && SHOTS[s].end(T, lead)) { out.push({ s, T0: from, T1: T }); s++; from = T; }
  }
  out.push({ s, T0: from, T1: Math.max(end, from + 0.1) });
  return out.filter((c) => c.T1 - c.T0 > 0.04);
}
// the camera at T: { pos, look, fov, shot, fix }; poses a, b (b null: none) as drawn this frame; aspect of the view
const v3 = () => [0, 0, 0];
export function dragCam(cuts, a, b, specA, specB, T, heightAt, aspect, out) {
  const { ca, cb, na, nb } = strip(a, b, specA, specB);
  const lead = Math.max(na, nb);
  const cs = [ca, cb].filter(Boolean);
  const midD = cs.reduce((s, c) => s + c[0], 0) / cs.length, midW = cs.reduce((s, c) => s + c[1], 0) / cs.length;
  const first = na >= nb ? ca : cb;
  let c = cuts[0];
  for (const k of cuts) if (T >= k.T0) c = k;
  const u = Math.max(0, Math.min(1, (T - c.T0) / Math.max(0.1, c.T1 - c.T0)));
  const ease = u * u * (3 - 2 * u);
  out.pos ||= v3(); out.look ||= v3();
  const P = (o, d, w, up) => { const [x, z] = D.at(d, w); o[0] = x; o[1] = heightAt(x, z) + up; o[2] = z; return o; };
  const s = c.s;
  if (s === 0) { P(out.pos, 24 - 5 * ease, -2.6 + 1.2 * ease, 0.4); P(out.look, -2.5, 0.6, 1.1); out.fov = 30; }
  else if (s === 1) { P(out.pos, -30, -1.2 + 2.4 * ease, 1.5); P(out.look, 3.2, 0, 1.75 + 0.1 * ease); out.fov = 19; }
  else if (s === 2) { P(out.pos, ...COURSE.cam.launch, 0.4); P(out.look, Math.max(-2, midD), midW * 0.5, 0.6); out.fov = 58; }
  else if (s === 3) { P(out.pos, midD + 6 - 3 * ease, COURSE.cam.dolly[0], 0.7 + 2.6 * ease); P(out.look, midD + 1, midW, 0.7); out.fov = COURSE.cam.dolly[1]; }
  else if (s === 4) { P(out.pos, FINISH - 25, 1.5, 2.2); P(out.look, midD, midW, 0.8); out.fov = 7; }
  else if (s === 5) { P(out.pos, midD - 26 + 6 * ease, -20 + 40 * ease, 15 - 3 * ease); P(out.look, lead + 6, midW, 0); out.fov = 48; }
  else if (s === 6) { P(out.pos, FINISH + COURSE.cam.side[0], COURSE.cam.side[1], 0.55); P(out.look, midD, midW, 0.8); out.fov = 30 - 10 * ease; }
  else {
    // (it looks at the line while they come, and follows them a little as they cross it)
    P(out.pos, FINISH + FINISH_BACK, -3, 8.5);
    P(out.look, Math.max(FINISH - 30, Math.min(FINISH + 4, midD)), 0, 0.4);
    out.fov = 50;
  }
  out.shot = s; out.fix = false;
  // (neither car in the picture, the two far apart for the lens: the camera turns to the first; still none: behind the
  // first one for this frame)
  out.seen = cs.filter((q) => seen(out, P(v3(), q[0], q[1], 0.7), aspect)).length;
  if (!out.seen && first) { P(out.look, first[0], first[1], 0.7); out.seen = cs.filter((q) => seen(out, P(v3(), q[0], q[1], 0.7), aspect)).length; }
  if (!out.seen && first) {
    out.fix = true;
    P(out.pos, first[0] - 10, first[1] * 0.6, 2.4); P(out.look, first[0] + 8, first[1], 0.8); out.fov = 50;
    out.seen = cs.filter((q) => seen(out, P(v3(), q[0], q[1], 0.7), aspect)).length;
  }
  return out;
}
// a point in the camera's view (a margin in from the edges), the camera looking at `look` with the world's up
function seen(cam, q, aspect) {
  const [px, py, pz] = cam.pos, [lx, ly, lz] = cam.look;
  let fx = lx - px, fy = ly - py, fz = lz - pz;
  const fl = Math.hypot(fx, fy, fz) || 1; fx /= fl; fy /= fl; fz /= fl;
  // right = f x up(0,1,0), up' = right x f
  let rx = -fz, rz = fx; const rl = Math.hypot(rx, rz) || 1; rx /= rl; rz /= rl;
  const ux = -rz * fy, uy = rz * fx - rx * fz, uz = rx * fy;
  const dx = q[0] - px, dy = q[1] - py, dz = q[2] - pz;
  const z = dx * fx + dy * fy + dz * fz;
  if (z < 1) return false;
  const t = Math.tan((cam.fov * Math.PI / 180) / 2) * 0.92;
  const x = (dx * rx + dz * rz) / z, y = (dx * ux + dy * uy + dz * uz) / z;
  return Math.abs(y) < t && Math.abs(x) < t * aspect;
}
// every 0.05 s of the replay: how many frames showed no car before the fix, and after it (the test's check)
export function checkShots(a, b, t0, specA, specB, heightAt, aspect) {
  const cuts = plan(a, b, t0, specA, specB), pa = new Float64Array(FIELDS), pb = new Float64Array(FIELDS), o = {};
  let n = 0, fixed = 0, none = 0;
  const byShot = {};
  const shots = new Set();
  for (let t = 0; t <= a.ms / 1000; t += 0.05, n++) {
    replayAt(a, t, pa); if (b) replayAt(b, t, pb);
    dragCam(cuts, pa, b ? pb : null, specA, specB, t0 + t, heightAt, aspect, o);
    shots.add(o.shot);
    if (o.fix) { fixed++; byShot[SHOTS[o.shot].name] = (byShot[SHOTS[o.shot].name] || 0) + 1; }
    if (!o.seen) none++;
  }
  return { n, fixed, byShot, none, shots: [...shots], cuts: cuts.map((c) => [SHOTS[c.s].name, +c.T0.toFixed(2), +c.T1.toFixed(2)]) };
}
