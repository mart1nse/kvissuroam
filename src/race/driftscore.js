// A timed lap's drift score on Rapla's kart track (Martin, 14 Dec 2026: "rapla is fairly good for drifting. in case of
// any timed lap in KART track, start logging also drift score. no clipping points etc are needed").
//
// The score is read off the lap's drive, the samples every timed lap already keeps for its replay (src/race/replay.js:
// the car's place and heading ten times a second of the lap clock, as whole numbers). The page counts it as the
// samples are written and the server counts it again from the drive it is sent (worker/index.js takeDrift), with this
// same file, so the number on the board is the server's own and a page cannot send one.
//
// What counts: each metre of the lap driven sideways, once.
//   - the angle between where the car points and where it goes (from one sample's place to the next, not from what
//     the page says of its speed): nothing under DRIFT_MIN degrees, full marks from DRIFT_FULL, nothing past
//     DRIFT_SPIN (going backwards; held SPIN_HOLD s that is a spin), and nothing in a tenth of a second the car turned more than
//     SPIN_STEP in
//   - the speed: more for a faster slide (x 1 at V_REF, between V_LO and V_HI times), nothing under V_MIN
//   - on the track, by the lap's own track limits (src/race/raplalimits.js; Martin 14 Dec 2026, of that rule: "perhaps the
//     drift will stop only also then reaching this treshold?"): until all four wheels are more than 0.2 m past a white
//     line (every line since 18 Dec 2026, the start straight's by the pit lane too, and Martin's blue lines further out where he drew them, 19 Dec: DRIFT_V 4). Until then it was the car's middle
//     within the track's width and 1 m past it
//   - forwards along the lap: a metre of the lap counts the first time the car gets that far, so circles on the spot,
//     a second go at a corner after R and driving back and forth add nothing
//   - the combo, as the Audru drift run of 7 Dec 2026 had it (Martin 14 Dec: "use the same drift scoring metrics
//     displaay/view that was used then"): x 1 at the start of a slide, COMBO_RATE more for each second it goes on, to
//     COMBO_MAX. A change of side keeps it: up to GRACE seconds (1.5; 2 for a rear-wheel drive car, holdOf) without a
//     slide lose nothing. Straightening for longer,
//     a spin, leaving the tarmac, R, or sliding on without getting further along the lap puts it back to 1.
//   - a spin (the car over DRIFT_SPIN to its way for SPIN_HOLD seconds; Martin 19 Dec 2026: "move to 110 and add also the
//     hold and make the hold 0,5s", DRIFT_V 8: a moment past it that is caught is no spin) while a slide's combo is still going throws away that slide's points
//     (SPIN_KEEP 0; Martin 19 Dec 2026, after 0.5 was weighed: "perhaps then we should throw away?"; DRIFT_V 7): what
//     was banked before the slide stays, so a spin never takes the lap below what it had when the slide began.
// Ten points a metre at full marks and combo 1; the most a lap can score is its own length at twice that and the top
// combo (about 100 000 for Rapla's 1027 m, which no drive gets near: the combo takes 33 s of one slide to fill).

export const DRIFT_MIN = 12, DRIFT_FULL = 45, DRIFT_SPIN = 110;     // degrees
export const COMBO_RATE = 0.12, COMBO_MAX = 5;                      // (src/race/driftrules.js of the Audru run)
// How long the combo lives without a slide, by the car: GRACE 1 s until 19 Dec 2026, Martin: "ye 1.5", a slow car's flick
// to the other side; 20 Dec, "make rwd car drift transition hold from 1.5 to 2s" went to every car (DRIFT_V 10), and he, 22
// Dec: "i asked indeed 2 sec only for rwd", then "can you recalculate top 20 4wd cars?" (DRIFT_V 11: every kept lap counted
// again, the rear-wheel drive cars' to what they had).
export const GRACE = 1.5, GRACE_RWD = 2;                            // s
export const holdOf = (spec) => (spec?.drive === 'rwd' ? GRACE_RWD : GRACE);
// (on the wider ground of Martin's blue lines a slide counts only within DRIFT_REACH m of the white line: 19 Dec 2026, "a
// little bit is ok, but not to the full extent of the new borders, perhaps 12 meters or so for drift", then "sorry meant
// 1-2m. perhaps 2m?", DRIFT_V 9)
export const DRIFT_REACH = 2;
export const DRIFT_V = 11;                                          // the rules' number: the server counts its kept laps again when it changes
export const DRIFT_K = 10;                                          // points a metre at full marks
import { raplaLimits, DIMS, FREE } from './raplalimits.js';

const V_MIN = 6, V_REF = 15, V_LO = 0.5, V_HI = 2;                  // m/s (21.6 and 54 km/h), and the speed's share
export const SPIN_HOLD = 0.5;                                      // s past DRIFT_SPIN that make a spin
export const SPIN_KEEP = 0;                                        // share of a slide's points kept when it ends in a spin
const SPIN_STEP = 0.5;                                              // rad of heading in one sample
const JITTER = 0.06;                                                // rad: a heading that turns back past this a sample after turning so far
const HOP = 12;                                                     // m between two samples: R back to an earlier spot
const STEP = 0.1;                                                   // seconds between samples (replay.js)
const RAD = Math.PI / 180;
export const DRIFT_TOP = 20;                                        // the board's lines (worker/index.js driftTop)
export const DRIFT_LEAST = 100;                                     // a lap under this is not sent for the board

// LAP: the lap's json (pts, hw, length); limits(), another track's than KART's (vantaalap.js)
export function driftScorer(LAP) {
  const limits = LAP.limits ? LAP.limits() : raplaLimits(LAP);
  let lhint = -1;
  const P = LAP.pts, N = P.length;
  const S = new Float64Array(N + 1);
  for (let i = 1; i <= N; i++) S[i] = S[i - 1] + Math.hypot(P[i % N][0] - P[i - 1][0], P[i % N][1] - P[i - 1][1]);
  const L = S[N];
  let px = 0, pz = 0, pyaw = 0, has = false, hint = -1, prog = 0, cum = 0, far = 0, sum = 0, ang = 0, live = false;
  let combo = 1, slideT = 0, gap = 0, bestCombo = 1, bestAng = 0, lost = false, chain = 0, spun = 0, overT = 0;
  let nd2 = 0, ni = 0, nt = 0, pturn = 0, keep = GRACE;
  const seg = (i, x, z) => {
    const a = P[i], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
    const ex = x - a[0] - dx * t, ez = z - a[1] - dz * t, d2 = ex * ex + ez * ez;
    if (d2 < nd2) { nd2 = d2; ni = i; nt = t; }
  };
  // the lap's nearest point: round the last one while the car moves on, else all of it
  const near = (x, z) => {
    nd2 = Infinity;
    if (hint >= 0) for (let k = -10; k <= 10; k++) seg((hint + k + N) % N, x, z);
    if (!(nd2 < 400)) { nd2 = Infinity; for (let i = 0; i < N; i++) seg(i, x, z); }
    hint = ni;
  };
  return {
    reset() { has = false; hint = -1; lhint = -1; cum = far = sum = ang = pturn = 0; live = false; combo = bestCombo = 1; slideT = gap = bestAng = chain = 0; lost = false; spun = 0; overT = 0; },
    // one sample: the car's place (m) and heading (rad); the points it added
    // (dims: the car's wheels, raplalimits.js dimsOf; hold: the seconds its combo lives without a slide, holdOf)
    step(x, z, yaw, dims = DIMS, hold = GRACE) {
      keep = hold;
      near(x, z);
      const out = limits.least(x, z, yaw, dims, has && Math.hypot(x - px, z - pz) <= HOP ? lhint : -1, DRIFT_REACH);
      lhint = limits.last;
      const p = S[ni] + (S[ni + 1] - S[ni]) * nt, on = out <= FREE;
      let add = 0, drop = !on;
      ang = 0; live = false; lost = false; spun = 0;
      let spin = false, over = false;
      if (has) {
        const dx = x - px, dz = z - pz, d = Math.hypot(dx, dz);
        // (how far along the lap the car is now; R back to an earlier spot takes it back there, and what was counted
        // on the way stays counted)
        let ds = p - prog;
        if (ds > L / 2) ds -= L; else if (ds < -L / 2) ds += L;
        cum += ds;
        const gain = Math.max(0, cum - far);
        if (cum > far) far = cum;
        if (d <= HOP) {
          const v = d / STEP;
          if (v >= V_MIN) {
            // (the heading the car has: sin(yaw), -cos(yaw), as multiplayer.js poseNow)
            let b = yaw - Math.atan2(dx, -dz);
            b = Math.atan2(Math.sin(b), Math.cos(b));
            let turn = yaw - pyaw;
            turn = Math.atan2(Math.sin(turn), Math.cos(turn));
            const deg = Math.abs(b) / RAD;
            ang = b / RAD;
            if (deg > DRIFT_SPIN) { over = true; overT += STEP; if (overT >= SPIN_HOLD - 1e-9) drop = spin = true; }
            // (a heading that swings back and forth sample by sample is no car's: the drift board's live laps turn back
            // by 0.02 rad at most from one sample to the next. A drive whose every other heading was swung scores
            // nothing in those samples, 19 Dec 2026, DRIFT_V 5)
            const zig = turn * pturn < 0 && Math.min(Math.abs(turn), Math.abs(pturn)) > JITTER;
            pturn = turn;
            // (a slide that counts gets the car further along the lap: one that does not, circles or a stretch
            // driven again, neither scores nor keeps the combo)
            if (on && gain > 0 && deg >= DRIFT_MIN && deg <= DRIFT_SPIN && Math.abs(turn) <= SPIN_STEP && !zig) {
              live = true;
              gap = 0; slideT += STEP;
              combo = Math.min(COMBO_MAX, 1 + slideT * COMBO_RATE);
              if (combo > bestCombo) bestCombo = combo;
              if (deg > bestAng) bestAng = deg;
              add = gain * Math.min(1, (deg - DRIFT_MIN) / (DRIFT_FULL - DRIFT_MIN)) * Math.max(V_LO, Math.min(V_HI, v / V_REF)) * DRIFT_K * combo;
            }
          }
        } else drop = true;
        if (!live) {
          gap += STEP;
          // (while the car is past the line and not yet for SPIN_HOLD, the slide waits on it: caught, it goes on)
          if (drop || (gap > hold + 1e-9 && !over)) {
            // (a slide that ends in a spin: its points go, SPIN_KEEP of them kept)
            if (spin && chain > 0) { spun = chain * (1 - SPIN_KEEP); sum -= spun; }
            lost = combo > 1; combo = 1; slideT = 0; chain = 0;
          }
        }
      }
      if (!over) overT = 0;
      px = x; pz = z; pyaw = yaw; prog = p; has = true;
      sum += add; chain += add;
      return add;
    },
    get points() { return Math.floor(sum); },
    get angle() { return ang; },            // degrees between heading and travel at the last sample (signed)
    get live() { return live; },            // the last sample was a slide that counts
    get combo() { return combo; },          // the slide's multiplier now, 1 to COMBO_MAX
    get chain() { return Math.floor(chain); },
    get grace() { return combo > 1 && !live ? Math.max(0, 1 - gap / keep) : 1; },   // (the share of the hold left to catch a slide in; the pill only)  // the points of the slide going on (its combo's), 0 once the combo goes; for the pill only
    get lost() { return lost; },            // the combo went with the last sample
    get spun() { return Math.floor(spun); }, // the points a spin took with the last sample (0 none)
    get bestCombo() { return bestCombo; },
    get bestAngle() { return bestAng; },
  };
}

// a replay's score as it goes, once when it is first watched (spectate.js): the points, the combo (x10), whether a slide
// counted, the points of the slide going on (its chain, as the live pill's +n) and what a spin took, at each sample of
// its frames (replay.js unpack: place in m, heading in radians)
export function driftTrail(LAP, frames, dims = DIMS, hold = GRACE) {
  const sc = driftScorer(LAP), n = frames.length;
  const pts = new Int32Array(n), combo = new Uint8Array(n), live = new Uint8Array(n), chain = new Int32Array(n), spun = new Int32Array(n);
  for (let i = 0; i < n; i++) {
    const f = frames[i];
    sc.step(f[0], f[1], f[3], dims, hold);
    pts[i] = sc.points; combo[i] = Math.round(sc.combo * 10); live[i] = sc.live ? 1 : 0; chain[i] = sc.chain; spun[i] = sc.spun;
  }
  return { n, pts, combo, live, chain, spun, step: 0.1 };
}

// a whole drive's score. data: its samples as replay.js keeps them (whole numbers, f values a sample: place in cm,
// heading in thousandths of a radian), n of them
export function driftOf(LAP, data, n, f = 21, dims = DIMS, hold = GRACE) {
  const sc = driftScorer(LAP);
  for (let i = 0; i < n; i++) sc.step(data[i * f] / 100, data[i * f + 1] / 100, data[i * f + 3] / 1000, dims, hold);
  return sc.points;
}
