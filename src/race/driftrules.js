// The Audru drift run and how it is scored (Martin, 7 Dec 2026: the NEZ Summer Bash 2026 STREET course at the Audru
// circuit, entered his pink way: west along the pit straight as the lap goes, left at the gantry into the infield link,
// down its S, along the west side, round the infield loop and left onto the diagonal road. "slide points based on
// angle, speed and time at slide", the event's eight OUTER CLIP zones, no tandems; the cars' own physics, nothing helps
// a slide along).
//
// The score is a sum over the run's replay: the car's place and turn ten times a second (src/race/replay.js), as whole
// numbers. The page counts it from those samples as they are written down and the server counts it again from the
// replay sent (worker/index.js takeDrift), with this same file, so the board's figure is the server's own: nothing a
// page says of its score is taken. Plain sums, no imports.
//
//   slide    the angle between where the car points and where it goes is SLIDE_MIN degrees or more at SPEED_MIN km/h
//            or more, with the car's middle on the tarmac
//   points   each tenth of a second of slide: RATE x angle / ANGLE_CAP (the angle counts to ANGLE_CAP) x km/h / 100
//            (to SPEED_CAP) x the combo
//   combo    1 at the start of a slide, COMBO_RATE more for each second it goes on, to COMBO_MAX. A change of side
//            keeps it: up to GRACE seconds under the angle or the speed lose nothing. Straightening for longer, a spin
//            (pointing more than SPIN degrees off the way it goes), leaving the tarmac or a knock that stops the car
//            puts it back to 1
//   clips    the eight zones on the outside of the bends: the car's rear within CLIP_BAND metres of the tarmac's edge
//            there while it slides, once each: CLIP_PTS x the combo
// The run starts by itself as a car crosses the line under the gantry going west, and ends at the line on the diagonal
// road. It is no run when the car turns back, is put somewhere else, or takes over RUN_MAX seconds.

export const DRIFT_TRACK = 'drift';
export const STEP = 0.1;                 // s between a replay's samples
export const SLIDE_MIN = 15, ANGLE_CAP = 60, SPIN = 100;     // degrees
export const SPEED_MIN = 30, SPEED_CAP = 150;                // km/h
export const RATE = 300;                 // points a second at ANGLE_CAP and 100 km/h, combo 1
export const COMBO_RATE = 0.12, COMBO_MAX = 5;
export const GRACE = 1.0;                // s without a slide that keep the combo (a change of side)
export const CLIP_PTS = 250, CLIP_BAND = 2.6, CLIP_OUT = 1.0;   // m inside the edge, and past it (the rear may hang over the grass)
export const OFF = 1.0;                  // m the car's middle may be past the tarmac's edge
export const KNOCK = 22;                 // km/h lost in a tenth of a second: a wall, not brakes
export const REAR = 1.6;                 // m from the car's middle back to its rear wheels
export const RUN_MAX = 150;              // s
export const RUN_SAMPLES = Math.ceil(RUN_MAX / STEP) + 6;
export const DRIFT_TOP = 20;             // names on the board (one line each, their best)
const HOP = 14;                          // m between two samples: more is no driving
const BACK = 30;                         // m back along the course: turned round
const SEARCH = 14;                       // course points either side of the last one looked at

const DEG = 180 / Math.PI;
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// course: src/race/audrudrift.json { pts, wl, wr, step, start, finish, clips }. Returns where(x, z, hint): the car
// against the course's line: [i, s, d]: the piece it is beside, metres along the line, metres to its left (the lap's
// own way of counting sides: (tz, -tx))
export function driftCourse(course) {
  const P = course.pts, n = P.length, st = course.step;
  const out = [0, 0, 0];
  function where(x, z, hint = -1) {
    const from = hint >= 0 ? Math.max(0, hint - SEARCH) : 0, to = hint >= 0 ? Math.min(n - 2, hint + SEARCH) : n - 2;
    let bi = from, bd = Infinity, bf = 0, bs = 0;
    for (let i = from; i <= to; i++) {
      const ax = P[i][0], az = P[i][1], ux = P[i + 1][0] - ax, uz = P[i + 1][1] - az, l2 = ux * ux + uz * uz || 1;
      const f = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / l2));
      const qx = x - ax - ux * f, qz = z - az - uz * f, d = qx * qx + qz * qz;
      if (d < bd) { bd = d; bi = i; bf = f; bs = qx * uz - qz * ux; }
    }
    out[0] = bi; out[1] = (bi + bf) * st; out[2] = Math.sign(bs) * Math.sqrt(bd);
    return out;
  }
  // the tarmac's width at s metres along, to the side (1 left, -1 right)
  function width(s, side) {
    const W = side > 0 ? course.wl : course.wr, q = Math.max(0, Math.min(n - 1.001, s / st)), i = Math.floor(q), f = q - i;
    return W[i] + (W[i + 1] - W[i]) * f;
  }
  return { where, width, n, S0: course.start * st, S1: course.finish * st, clips: course.clips, step: st };
}

// The count of one run. push(x, z, yaw) with each sample in turn (metres and radians as the replay holds them, after
// its rounding); the state is read off it: on (a run is being counted), done (it crossed the finish), dead (why it is
// no run), score, combo, angle (degrees, now), kmh, sliding, clips (a bit for each zone taken), got (the zone just
// taken, 1-8, for one sample), lost (the combo just went, for one sample: 'spin', 'off', 'knock', 'straight')
export function driftCount(course) {
  const C = course.where ? course : driftCourse(course);
  const s = { on: false, done: false, dead: '', score: 0, pts: 0, combo: 1, angle: 0, kmh: 0, sliding: false, off: false, clips: 0, got: 0, lost: '', i: 0, n: 0, t: 0, far: 0, slideT: 0, gap: 0, best: 0, bestCombo: 1,
    reset() { s.on = s.done = s.sliding = s.off = false; s.dead = s.lost = ''; s.score = s.pts = s.angle = s.kmh = s.clips = s.got = s.n = s.t = s.far = s.slideT = s.gap = s.best = 0; s.combo = s.bestCombo = 1; hint = -1; have = false; },
    push };
  let px = 0, pz = 0, ps = 0, pk = 0, hint = -1, have = false;
  function drop(why) { if (s.combo > 1 || s.slideT > 0) s.lost = why; s.combo = 1; s.slideT = 0; s.gap = 0; }
  function push(x, z, yaw) {
    s.got = 0; s.lost = '';
    if (s.done || s.dead) return s;
    const w = C.where(x, z, hint);
    const i = w[0], at = w[1], d = w[2];
    if (!have) { have = true; px = x; pz = z; ps = at; pk = 0; hint = i; return s; }
    const dx = x - px, dz = z - pz, step = Math.hypot(dx, dz), kmh = step / STEP * 3.6;
    const side = d >= 0 ? 1 : -1, over = Math.abs(d) - C.width(at, side);
    const prevS = ps, prevK = pk;
    px = x; pz = z; ps = at; pk = kmh; hint = i; s.i = i;
    if (!s.on) {
      // the line under the gantry, crossed going the course's way on its tarmac
      if (prevS < C.S0 && at >= C.S0 && at - prevS < HOP && over < OFF && step < HOP) { s.on = true; s.far = at; s.n = 0; s.t = 0; }
      else { hint = -1; return s; }
    }
    s.n++; s.t = s.n * STEP;
    if (step > HOP) { s.dead = 'jump'; s.on = false; return s; }
    if (Math.abs(at - prevS) > HOP * 1.5) { s.dead = 'left'; s.on = false; return s; }      // (far off in the hollow of a bend, nearer another part of the line)
    if (at > s.far) s.far = at;
    if (at < s.far - BACK) { s.dead = 'back'; s.on = false; return s; }
    if (over > 25) { s.dead = 'left'; s.on = false; return s; }
    if (s.n > RUN_MAX / STEP) { s.dead = 'time'; s.on = false; return s; }
    // the angle between where it points (sin yaw, -cos yaw) and where it goes
    const ang = step > 0.25 ? Math.abs(wrap(Math.atan2(dx, -dz) - yaw)) * DEG : 0;
    s.angle = ang; s.kmh = kmh; s.off = over > OFF;
    const spin = ang > SPIN && kmh >= SPEED_MIN * 0.5, knock = prevK - kmh > KNOCK;
    s.sliding = !s.off && !spin && !knock && ang >= SLIDE_MIN && kmh >= SPEED_MIN;
    if (spin) drop('spin');
    else if (s.off) drop('off');
    else if (knock) drop('knock');
    else if (s.sliding) {
      s.gap = 0; s.slideT += STEP;
      s.combo = Math.min(COMBO_MAX, 1 + s.slideT * COMBO_RATE);
      if (s.combo > s.bestCombo) s.bestCombo = s.combo;
      if (ang > s.best) s.best = ang;
      s.pts += RATE * STEP * (Math.min(ang, ANGLE_CAP) / ANGLE_CAP) * (Math.min(kmh, SPEED_CAP) / 100) * s.combo;
      // a clip: the rear wheels' middle near the tarmac's edge on the zone's side
      const rx = x - Math.sin(yaw) * REAR, rz = z + Math.cos(yaw) * REAR;
      const r = C.where(rx, rz, i), ri = r[0], rs = r[1], rd = r[2];
      for (let k = 0; k < C.clips.length; k++) {
        const c = C.clips[k];
        if (s.clips & (1 << k) || ri < c[0] || ri > c[1]) continue;
        const past = rd * c[2] - C.width(rs, c[2]);
        if (past >= -CLIP_BAND && past <= CLIP_OUT) { s.clips |= 1 << k; s.got = k + 1; s.pts += CLIP_PTS * s.combo; }
      }
    } else {
      s.gap += STEP;
      if (s.gap > GRACE + 1e-9) drop('straight');
    }
    s.score = Math.round(s.pts);
    if (at >= C.S1) { s.done = true; s.on = false; }
    return s;
  }
  return s;
}

// A whole replay's count: xs, zs (m), yaws (rad). { score, clips, t, why }: why '' when it is a run from the sample
// before the gantry's line to the first past the finish, as the page sends it
export function driftJudge(course, xs, zs, yaws) {
  const n = xs.length, c = driftCount(course);
  if (!(n >= 20 && n <= RUN_SAMPLES && zs.length === n && yaws.length === n)) return { score: 0, clips: 0, t: 0, why: 'samples' };
  let started = -1;
  for (let i = 0; i < n; i++) {
    c.push(xs[i], zs[i], yaws[i]);
    if (c.on && started < 0) started = i;
    if (c.dead) return { score: 0, clips: 0, t: 0, why: `run: ${c.dead}` };
    if (c.done) return i === n - 1 && started >= 1 && started <= 2 ? { score: c.score, clips: c.clips, t: c.t, combo: c.bestCombo, angle: c.best, why: '' } : { score: 0, clips: 0, t: 0, why: started > 2 ? 'start' : 'end' };
  }
  return { score: 0, clips: 0, t: 0, why: started < 0 ? 'start' : 'finish' };
}
