// A judged run of Ahvenisto's drift layout (Martin, 25 Dec 2026: "add clipping zones and test driving thorugh it and the best
// scoring system you can do. review other games etc").
//
// Two scores, both worked out from the drive alone: the samples a replay keeps (src/race/replay.js: the car's place and heading
// ten times a second). The page counts them as they are written down and the server counts them again from the drive it is sent
// (worker/index.js takeRun), with this same file.
//
// POINTS, the score of the board (Martin, the same day, told that the real event is judged out of 100: "Perhaps still keep the
// scoring of points w multipliers etc and keep top score with this approach. And add on the side the judges score as additional
// info"). As the games have it and as KART's here (driftscore.js): every metre driven sideways the right way, by its angle and
// its speed, times the combo. The combo starts at 1, grows while the slide goes on and with every zone filled, and lives through a
// change of side. A clipping zone is worth its own points by how much of it was filled, half again from PERFECT on, times the
// combo; so is a quick change of side.
// They are at stake while the combo lives (Martin, the same night: "get it more like the most popular drift games, socring and limitds and
// run over wise", then "perhaps you lose the points not banked when you crash, spin or go more than 1m over the white lines with the closest
// part of the car to the white line"): a car that goes straight for the seconds a combo lives banks them, and so does the finish. A crash (HIT),
// a spin or the whole car over OVER m past the road's painted edge loses what is not banked; two wheels over the edge cost a step of the
// combo, and a brush of a wall nothing.
//
// JUDGES, out of 100, beside it: as the real thing is judged there (Drift Masters 2026: the round's qualifying briefing and the
// judging rules; Formula Drift 2026 fills its zones by telemetry the same way).
//   LINE 60   the nine clipping zones, in the order they are driven. An outside zone (1, 3, 5, 6, 8; 8 points each) is filled
//             by the rear wheel on the slide's outside: each half metre of the zone's length counts by how near the wheel
//             came to the painted box there, all of it inside the box, nothing REACH m short of it. An inside zone (2, 4, 7, 9;
//             5 points each) by how near the front inside wheel came to the white square. Only while the car slides the zone's way.
//   ANGLE 20  the slide's angle over every metre between the zones, all of it from FULL degrees, the two changes of side left out.
//   STYLE 20  the start of the slide 5 (sideways by the cone, then quickly to an angle), the flow 10 (each change of side by how
//             quick it is, 3 and 3, and 4 for a slide held steady), the speed 5.
//   Off it    1 each time the slide goes away where there should be one, 1 each time two wheels leave the road and 1 more for the whole car, 2 for
//             a crash, 5 for a spin.
//
// The run ends at the circuit's start and finish line, under its gantry (Martin, 26 Dec 2026: "Perhaps make the drift scoring end at the start finish
// line?"), 81 m on from the event's own finish. Down that straight every metre sideways still counts, to either side, and what is at stake is safe at the
// line. The judges' marks end where the event's do, over the top of the loop: nobody is asked for a slide on a straight.
//
// Nothing of that ends the run ("run is not canceled when you go off the track or spin or stop"): it goes on to the finish, and only one
// driven to its finish is for the board. A car that has turned off onto another road (on along the circuit where the loop leaves it, or onto the
// rallycross's gravel: ahvturns.js) or left the course for good (LEFT m from it for some seconds) is on no run any more, and hears no word of
// it: what it had is worth nothing. Metres and zones count once, on the way ahead: turning back earns nothing.
//
// A car with thrusters may use them on its run (Martin, 27 Dec 2026: "open up tesla for ahvenisto drifting"), and earns nothing by it: while the
// nozzles blow (gas; THRUST in the drive's own flags) it counts as driving straight, for points, zones and judges alike. A spin, a crash
// and the road's edge are read as ever.
//
// A run begins by itself: a car that is sideways the right way at the cone by the first bend (the painted lines there are the
// event's own) is on one, and one that only comes through on a timed lap never hears of it. The lap knows nothing of a run,
// nor a run of the lap: neither touches the other's clock, limits or marks.
import DRIFT from '../world/hml/ahvenisto-drift.json';
export { RUN_TOP, RUN_LEAST, fmtRun } from './driftruns.js';
import { DIMS } from './raplalimits.js';
import { otherTurn } from './ahvturns.js';
import { DRIFT_MIN, DRIFT_FULL, DRIFT_K, COMBO_RATE, GRACE_RWD } from './driftscore.js';

export const RUN_V = 6;                                   // the rules' number: the server counts its kept runs again when it changes
export const MAX_S = 180;                                 // s: longer than this is no run (a clean one is some 35)
const RAD = Math.PI / 180, STEP = 0.1;
export const BLOWS = 128;                                 // the flag of a sample taken while the thrusters blow (BOOSTING, src/net/multiplayer.js)

// (once round, and some metres past the line, where the course begins again: a place there is its beginning's, `place` takes the first of two alike)
const PAST_LINE = 6, M = [...DRIFT.mid, ...DRIFT.mid.slice(0, PAST_LINE)], E = [...DRIFT.edge, ...DRIFT.home, ...DRIFT.edge.slice(0, PAST_LINE)], NE = E.length;
const S = new Float64Array(NE);
for (let i = 1; i < NE; i++) S[i] = S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]);
const [LINE_A, LINE_B, TOP, END] = DRIFT.marks;           // where the slide is to begin, where it must have, the event's finish: the judges' last metre, and the line
export const GATE = LINE_A - 36;                          // the clock and the drive's record begin here
export const FINISH = END;
export const HOME = 15;                                   // m before it: a car on its run there comes to its finish

// ---- the nine zones: n its number, out: an outside zone, dir: the slide's way there (+1 a right hander's), s0 to s1 along the course
const TOUCH = 0.35;                                       // a half metre so filled has been touched
const REACH = 2.6, PAST = 1.0, NEAR = 2.6;                // m short of an outside zone, past it, from an inside square: worth nothing from there
const OUT = 8, IN = 5;
const at = { s: 0, off: 0, i: 0, d: 0 };
// (the nearest place on the course's segments from .. to)
function place(x, z, from, to, out) {
  let bd = Infinity;
  for (let i = Math.max(0, from); i < Math.min(NE - 1, to); i++) {
    const ax = M[i][0], az = M[i][1], dx = M[i + 1][0] - ax, dz = M[i + 1][1] - az, l2 = dx * dx + dz * dz;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)), ex = x - ax - dx * t, ez = z - az - dz * t, d = ex * ex + ez * ez;
    // (off: to the right of the way driven)
    if (d < bd) { bd = d; out.s = S[i] + (S[i + 1] - S[i]) * t; out.off = (dx * ez - dz * ex) / Math.sqrt(l2); out.i = i; }
  }
  out.d = Math.sqrt(bd);
  return out;
}
// where a place is by the whole course, once round from the line: out.s, out.off (to the right), out.i, out.d (m from its line)
export const onCourse = (x, z, out) => place(x, z, 0, NE, out);
export const wayAt = (i) => Math.atan2(M[i + 1][0] - M[i][0], -(M[i + 1][1] - M[i][1]));       // the course's heading there, as a car's
const zone = (n, out, dir, ring) => {
  let a = Infinity, b = -Infinity;
  for (const [x, z] of ring) { place(x, z, 0, NE, at); a = Math.min(a, at.s); b = Math.max(b, at.s); }
  return { n, out, dir, ring, s0: a, s1: b, bins: out ? Math.max(6, Math.round((b - a) / 0.5)) : 1, worth: out ? OUT : IN };
};
const square = ([x, z, yaw, n], dir) => zone(n, false, dir, [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => [x + Math.cos(yaw) * u - Math.sin(yaw) * v, z + Math.sin(yaw) * u + Math.cos(yaw) * v]));
const [B1, B3, B5, B6, B8] = DRIFT.boxes, [Q2, Q4, Q7, Q9] = DRIFT.squares;
export const ZONES = [zone(1, true, 1, B1), square(Q2, 1), zone(3, true, 1, B3), square(Q4, 1), zone(5, true, 1, B5), zone(6, true, -1, B6), square(Q7, -1), zone(8, true, 1, B8), square(Q9, 1)];
export const LINE_MAX = 60, ANGLE_MAX = 20, STYLE_MAX = 20;
// where a slide is asked for, and which way: [from, to, way]; between them the car changes sides
export const LEGS = [[LINE_B, ZONES[4].s1 + 1, 1], [ZONES[5].s0 - 1, ZONES[6].s1 + 1, -1], [ZONES[7].s0 - 1, TOP, 1]];
const METRES = LEGS.reduce((a, [p, q]) => a + q - p, 0);

// how far a point is outside a ring (0 inside)
function ringGap(ring, x, z) {
  let inside = false, best = Infinity;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const ax = ring[j][0], az = ring[j][1], bx = ring[i][0], bz = ring[i][1], dx = bx - ax, dz = bz - az;
    if ((az > z) !== (bz > z) && x < (bx - ax) * (z - az) / (bz - az) + ax) inside = !inside;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), ex = x - ax - dx * t, ez = z - az - dz * t, d = ex * ex + ez * ez;
    if (d < best) best = d;
  }
  return inside ? 0 : Math.sqrt(best);
}
const ramp = (v, none, all) => Math.max(0, Math.min(1, (v - none) / (all - none)));

// ---- the figures the marks go by
export const SIDE = 12;                                   // degrees: a slide
const FULL = 38, NONE = 8;                                // degrees: all of the angle's marks, none
const SLIPS = 9;                                          // under this where a slide is asked for: straight
const SPIN = 115, SPIN_HOLD = 0.4;
const SLOW = 3;                                           // m/s: as good as standing
const EDGE = 0.35;                                        // m past the road's edge before a wheel is off it
const OVER = 1;                                           // m past it with the part of the car nearest to it: off the track
const NOSE = 0.85, FLANK = 0.13;                          // m of body past the wheels' middles, ahead and behind and to the sides (physics.js halfLen, halfWid)
const LEFT = 40, LEFT_S = 3;                              // m from the course, s: gone from it for good
const AHEAD = 0.35;                                       // s without a metre ahead: a slide on the spot earns nothing
const PACE = [48, 88];                                    // km/h, the mean from the slide's start to the judges' last metre: none, all
const CHANGE = [2.4, 0.9];                                // s from one slide to the other: none, all
const CALM = [62, 24];                                    // degrees a second the angle wanders: none, all
export const LOST = 1;                                    // points off for each STRAIGHT and OFF
const SPUN = 5;                                           // for a spin
const ACROSS = 70;                                        // degrees: a car that comes to a stand so far round has spun too
export const HIT = 4.6;                                   // m/s the car's speed is changed by in two tenths: a crash, some 7 m/s into a wall (tyres and a brush of a soft wall: 3.4)
const HIT_AGAIN = 1;                                      // s before another counts

// ---- the points
export const RUN_COMBO = 6;                               // the combo's top
const V_REF = 15, V_LO = 0.5, V_HI = 2, V_MIN = 6;        // m/s: a metre at V_REF is worth DRIFT_K points at full angle, between V_LO and V_HI times that
const FILLED = 0.25;                                      // a filled zone's share of combo on top of its time's
export const PERFECT = 0.9;                               // of a zone filled: its points half again
export const ZONE_OUT = 1000, ZONE_IN = 600, SWITCH = 500;// points at combo 1

// One run. step(x, z, yaw, dims, hold, gas): a sample (m, rad), a tenth of a second after the last, gas: its thrusters blow; what it is worth is
// read off the fields
export function driftJudge() {
  const fill = ZONES.map((z) => new Float64Array(z.bins)), got = new Float64Array(ZONES.length), done = new Uint8Array(ZONES.length);
  const here = { s: 0, off: 0, i: 0, d: 0 }, w = { s: 0, off: 0, i: 0, d: 0 }, turned = otherTurn();
  let has, px, pz, pyaw, hint, t, far, beta, pbeta, real, blew, side, live, began, beganT, quick, twice, state, why, ang, wob, wobN, lossN, offN, line, vSum, vN, straight, offOn, offT, spinT, slowT, change, sinceSide, lastZone, lastLoss, angNow, best, sum, chain, combo, topCombo, slideT, gap, gave, gaveOf, dropped, calm, extra, spun, banked, hitN, hitT, vx, vz, wx1, wz1, ways, spinN, halt, idle, leftT, slid;
  const reset = () => {
    has = false; px = pz = pyaw = 0; hint = -1; t = 0; far = 0; beta = pbeta = real = 0; blew = false; side = 0; live = false; began = -1; beganT = 0; quick = -1; twice = false; state = 0; why = '';
    ang = wob = wobN = lossN = offN = line = vSum = vN = 0; straight = 0; offOn = 0; offT = 0; spinT = slowT = 0; change = [-1, -1]; sinceSide = 0; lastZone = -1; lastLoss = ''; angNow = 0; best = 0;
    sum = chain = 0; combo = topCombo = 1; slideT = gap = 0; gave = 0; gaveOf = ''; dropped = false; calm = false; extra = 0; spun = banked = 0; hitN = 0; hitT = 9; vx = vz = wx1 = wz1 = 0; ways = 0; spinN = 0; halt = slid = false; idle = 0; leftT = 0;
    for (const f of fill) f.fill(0);
    got.fill(0); done.fill(0); turned.reset();
  };
  reset();
  const over = (text) => { state = 3; why = text; };
  // a zone's mark (0 to 1) once it is behind the car
  const close = (k) => {
    if (done[k]) return;
    let a = 0; for (const v of fill[k]) a += v;
    got[k] = a / fill[k].length; done[k] = 1; line += got[k] * ZONES[k].worth; lastZone = k;
    if (got[k] > 0.02) {
      give((ZONES[k].out ? ZONE_OUT : ZONE_IN) * got[k] * (got[k] >= PERFECT ? 1.5 : 1), 'zone');
      combo = Math.min(RUN_COMBO, combo + FILLED * got[k]); extra += FILLED * got[k];
    }
  };
  // points that come at once (a zone, a change of side), times the combo
  function give(p, of) { const g = Math.round(p * combo / 10) * 10; sum += g; chain += g; gave += g; gaveOf = of; }
  const drop = (to) => { if (combo > to) { dropped = true; combo = Math.max(1, to); slideT = 0; extra = combo - 1; } };
  // what is at stake: safe from here on, or gone
  const bank = () => { banked = chain; chain = 0; drop(1); };
  const lose = () => { spun = chain; sum -= chain; chain = 0; drop(1); };
  // the car between two samples: which zones its wheels came through
  function sweep(x, z, yaw, dims) {
    const fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = -fz, rz = fx, [f, r, h] = dims;
    for (let k = 0; k < ZONES.length; k++) {
      const Z = ZONES[k];
      if (done[k] || here.s < Z.s0 - 8 || here.s > Z.s1 + 8 || here.s < far - 2 || Math.abs(beta) > SPIN) continue;
      const slide = ramp(beta * Z.dir, 6, 14);
      if (!(slide > 0)) continue;
      // (outside: the rear wheel away from the way it turns; inside: the front wheel on that side)
      const fore = Z.out ? -r : f, out = Z.out ? -Z.dir * h : Z.dir * h, wx = x + fx * fore + rx * out, wz = z + fz * fore + rz * out;
      place(wx, wz, here.i - 4, here.i + 5, w);
      if (Z.out) {
        const b = Math.floor((w.s - Z.s0) / (Z.s1 - Z.s0) * Z.bins);
        if (b < 0 || b >= Z.bins) continue;
        // (past it, the road's edge there: a wheel further out than that)
        const gap = ringGap(Z.ring, wx, wz), e = E[w.i], past = -Z.dir * w.off > (Z.dir > 0 ? e[0] : e[1]);
        const v = slide * (1 - ramp(gap, 0, past ? PAST : REACH));
        if (v > fill[k][b]) fill[k][b] = v;
      } else {
        const v = slide * (1 - ramp(ringGap(Z.ring, wx, wz), 0, NEAR));
        if (v > fill[k][0]) fill[k][0] = v;
      }
    }
  }
  const legAt = (s) => { for (let k = 0; k < LEGS.length; k++) if (s >= LEGS[k][0] && s <= LEGS[k][1]) return k; return -1; };
  function judge() {
    // the start of the slide: by the first line, and how quickly it came to an angle
    const init = began < 0 ? 0 : (2.5 * ramp(began, LINE_B + 8, LINE_A + 2) + 2.5 * (quick < 0 ? 0 : ramp(quick, 1.5, 0.5))) * (twice ? 0.5 : 1);
    const flow = 3 * (change[0] < 0 ? 0 : ramp(change[0], ...CHANGE)) + 3 * (change[1] < 0 ? 0 : ramp(change[1], ...CHANGE));
    const share = Math.min(1, wobN * STEP / 8), calm = wobN ? 4 * share * ramp(wob / wobN, ...CALM) * Math.max(0, 1 - lossN / 3) : 0;
    const pace = vN ? 5 * Math.min(1, vN * STEP / 8) * ramp(vSum / vN * 3.6, ...PACE) : 0;
    return { init, flow: flow + calm, pace, style: init + flow + calm + pace, angle: ANGLE_MAX * ang / METRES, line, off: LOST * (lossN + offN + 2 * hitN) + SPUN * spinN };
  }
  return {
    reset,
    step(x, z, yaw, dims = DIMS, hold = GRACE_RWD, gas = false) {
      if (state > 1) return;
      lastZone = -1; lastLoss = ''; gave = 0; gaveOf = ''; dropped = false; spun = banked = 0;
      if (!has) { place(x, z, 0, NE, here); has = true; px = x; pz = z; pyaw = yaw; far = here.s; hint = here.i; return; }
      t += STEP;
      const dx = x - px, dz = z - pz, d = Math.hypot(dx, dz), v = d / STEP;
      if (d > 12) { over('MOVED'); return; }
      const turn = Math.atan2(Math.sin(yaw - pyaw), Math.cos(yaw - pyaw));
      // (the way it goes between two samples against its heading half way between them)
      pbeta = beta;
      if (v > 1.5) { const b = pyaw + turn / 2 - Math.atan2(dx, -dz); real = beta = Math.atan2(Math.sin(b), Math.cos(b)) / RAD; }
      // (real: as it is turned, whatever pushes it)
      if (gas) beta = 0;
      if (gas !== blew) { pbeta = beta; blew = gas; }
      const s0 = here.s, n = Math.max(1, Math.ceil(d / 0.25));
      for (let j = 1; j <= n; j++) { const f = j / n; place(px + dx * f, pz + dz * f, hint - 6, hint + 8, here); hint = here.i; sweep(px + dx * f, pz + dz * f, pyaw + turn * f, dims); }
      // (off the road and back on it somewhere else: across the grass from one part of the course to another, which are 55 m apart and more)
      let moved = false;
      if (here.d > 9) { place(x, z, 0, NE, w); const e = E[w.i]; if (w.d < here.d - 5 && w.s < TOP - 12 && Math.abs(w.off) < (w.off < 0 ? e[0] : e[1])) { here.s = w.s; here.off = w.off; here.i = w.i; here.d = w.d; hint = w.i; moved = true; } }
      px = x; pz = z; pyaw = yaw;
      // (how the car goes against two tenths ago)
      const ax = dx / STEP, az = dz / STEP, jolt = ways > 1 ? Math.hypot(ax - wx1, az - wz1) : 0;
      wx1 = vx; wz1 = vz; vx = ax; vz = az; ways++; hitT += STEP;
      const s = here.s, on = moved ? 0 : Math.max(0, s - Math.max(far, s0)), way = Math.sign(beta), deg = Math.abs(beta), round = Math.abs(real);
      if (deg > best && deg < SPIN) best = deg;
      live = deg >= SIDE;
      // ---- the start
      if (state === 0) {
        // (a car that comes sideways off the grass is no run: straight on the road first, then the slide)
        const e = E[here.i], m = here.off < 0 ? e[0] : e[1], road = Math.abs(here.off) < m;
        // (with the thrusters blowing too: the run is on, its points wait till they are shut)
        if (round < SIDE && road) calm = true; else if (!road) calm = false;
        if (calm && round >= SIDE && real > 0 && s > LINE_A - 30) { state = 1; began = s; beganT = t; side = 1; sinceSide = t; }
        else if (s > LINE_B + 14) { over(''); return; }                // (nobody's run: a car on its lap)
        if (s > far) far = s;
        return;
      }
      if (quick < 0 && way > 0 && deg >= 28) quick = t - beganT;
      if (!twice && s < LINE_B + 40 && quick < 0 && t - beganT > 0.3 && deg < 7) twice = true;
      // ---- what ends it
      if (turned.step(x, z, dx, dz, here.d)) { over(''); return; }
      leftT = here.d > LEFT ? leftT + STEP : 0;
      if (leftT >= LEFT_S) { over(''); return; }
      if (t > MAX_S) { over('TOO LONG'); return; }
      // ---- a spin, once till he slides on
      spinT = round > SPIN && v > 1.5 ? spinT + STEP : 0; slowT = v < SLOW ? slowT + STEP : 0;
      // (what costs something: a mistake in a slide, or with points at stake. On his way back to one nothing more is counted or said)
      const costs = slid || chain > 0, judged = s <= TOP ? 1 : 0;
      if (!halt && (spinT >= SPIN_HOLD || (slowT >= SPIN_HOLD && round > ACROSS))) { halt = true; if (costs) { spinN += judged; lose(); lastLoss = 'SPIN'; } slid = false; }
      // ---- the wheels on the road
      {
        const fx = Math.sin(yaw), fz = -Math.cos(yaw), [f, r, h] = dims, out = here.off < 0 ? 0 : 1; let off = 0, past = Infinity;
        // (each wheel, and the body's corner out by it: past: how far the corner nearest to the edge is beyond it)
        for (let q = 0; q < 4; q++) {
          const a = q < 2 ? f : -r, b = q & 1 ? h : -h, c = a + (q < 2 ? NOSE : -NOSE), g = b + (q & 1 ? FLANK : -FLANK);
          place(x + fx * a - fz * b, z + fz * a + fx * b, here.i - 4, here.i + 5, w);
          const e = E[w.i], m = w.off < 0 ? e[0] : e[1];
          if (m < 9 && Math.abs(w.off) > m + EDGE) off++;
          place(x + fx * c - fz * g, z + fz * c + fx * g, here.i - 4, here.i + 5, w);
          const l = E[w.i][out];
          past = Math.min(past, l < 9 ? (out ? w.off : -w.off) - l : 0);
        }
        // (two wheels off cost once, the whole car once more)
        const deep = past > OVER ? 2 : off >= 2 ? 1 : 0;
        if (deep > offOn) { if (costs) { offN += judged * (deep - offOn); if (deep > 1) lose(); else drop(combo - 1); lastLoss = deep > 1 ? 'OFF THE TRACK' : 'WHEELS OFF'; } offOn = deep; if (deep > 1) slid = false; }
        if (deep) offT = 0; else if (offOn && (offT += STEP) > 0.6) offOn = 0;
        if (jolt > HIT && hitT > HIT_AGAIN) { hitT = 0; if (costs) { hitN += judged; lose(); lastLoss = 'CRASH'; } slid = false; }
      }
      // ---- the slide: its angle, how steady, its speed, where it went away
      const leg = legAt(s);
      if (judged) { vSum += v; vN++; } idle = on > 0 ? 0 : idle + STEP;
      if (leg >= 0) {
        const a = beta * LEGS[leg][2];
        angNow = ramp(a, NONE, FULL);
        ang += on * angNow;
        // (it wanders: by the angle's change from one tenth to the next, the first and last of a stretch left out)
        if (s > LEGS[leg][0] + 25 && s < LEGS[leg][1] - 6) { if (v > SLOW) { wob += Math.abs(beta - pbeta) / STEP; wobN++; } }
        straight = a < SLIPS ? straight + STEP : 0;
        if (straight > 0.35 && straight < 0.35 + STEP + 1e-6 && s > LEGS[leg][0] + 8) { if (slid) { lossN++; lastLoss = 'STRAIGHT'; } slid = false; }
        else if (straight > 0.35 && s <= LEGS[leg][0] + 8) straight = 0.3;
      } else { angNow = 0; straight = 0; }
      // the points: as KART's (driftscore.js), the slide the way the course asks for, either way between two slides
      {
        const good = live && deg < SPIN && v >= V_MIN && !offOn && idle < AHEAD && (leg < 0 || beta * LEGS[leg][2] > 0);
        if (good) {
          gap = 0; halt = false; slid = true; slideT += STEP;
          combo = Math.min(RUN_COMBO, 1 + slideT * COMBO_RATE + extra);
          const add = on * ramp(deg, DRIFT_MIN, DRIFT_FULL) * Math.max(V_LO, Math.min(V_HI, v / V_REF)) * DRIFT_K * combo;
          sum += add; chain += add;
        } else if ((gap += STEP) > hold + 1e-9) bank();
        if (combo > topCombo) topCombo = combo;
      }
      // a change of side: from the last of one slide to the first of the other
      if (live) {
        if (way !== side) {
          const k = side > 0 ? 0 : 1;
          if (change[k] < 0 && !halt && deg < SPIN && s > LEGS[k][1] - 45 && s < LEGS[k + 1][0] + 25) { change[k] = t - sinceSide - STEP; const q = ramp(change[k], ...CHANGE); if (q > 0.05) give(SWITCH * q, 'switch'); }
          side = way;
        }
        sinceSide = t;
      }
      if (s > far) far = s;
      for (let k = 0; k < ZONES.length; k++) if (!done[k] && s > ZONES[k].s1 + 4) close(k);
      if (s >= END - 0.05 && here.d < 15) { for (let k = 0; k < ZONES.length; k++) close(k); bank(); state = 2; }
    },
    // ---- the points
    get points() { return Math.floor(sum); },
    get chain() { return Math.floor(chain); },             // of them at stake: since the combo last began
    get spun() { return Math.floor(spun); },               // lost with the last sample
    get banked() { return Math.floor(banked); },           // made safe with it
    get combo() { return combo; }, get bestCombo() { return topCombo; },
    get grace() { return gap > 0 && combo > 1 ? Math.max(0, 1 - gap / GRACE_RWD) : 1; },
    get gave() { return gave; }, get gaveOf() { return gaveOf; },     // points the last sample gave at once, and for what: 'zone', 'switch'
    get dropped() { return dropped; },                     // the combo went, or a part of it
    get on() { return state === 1; },                      // the run is going
    get waiting() { return state === 0; },                 // before the slide has begun
    get finished() { return state === 2; },
    get over() { return state === 3; }, get why() { return why; },
    get angle() { return beta; }, get live() { return live; }, get full() { return angNow; },
    get s() { return here.s; }, get time() { return t; }, get began() { return beganT; },
    get zone() { return lastZone; },                       // the zone closed with the last sample (-1 none), its marks in zones
    get loss() { return lastLoss; },                       // what the last sample took off (text)
    get zones() { return got; }, get closed() { return done; },
    get bestAngle() { return Math.round(best); },
    // a zone's fill as it stands while the car is in it
    filling(k) { if (done[k]) return got[k]; let a = 0; for (const v of fill[k]) a += v; return a / fill[k].length; },
    // how far along it a wheel has come through it (0 none, 1 to its end; an inside square 1 at once): what lights the road there
    along(k) { const f = fill[k]; for (let b = f.length; b--;) if (f[b] > TOUCH) return (b + 1) / f.length; return 0; },
    get next() { for (let k = 0; k < ZONES.length; k++) if (!done[k]) return k; return -1; },
    marks: judge,
    // the judges' score in tenths of a point (0 to 1000)
    get judges() { const m = judge(); return Math.max(0, Math.min(1000, Math.round((m.line + m.angle + m.style - m.off) * 10))); },
    get counts() { return { loss: lossN, off: offN, hits: hitN, spins: spinN, change: [...change], quick, wob: wobN ? wob / wobN : 0, pace: vN ? vSum / vN * 3.6 : 0 }; },
  };
}


// a whole drive's run (its samples as replay.js keeps them: whole numbers, f values a sample), judged
export function runOf(data, n, f = 21, dims = DIMS, hold = GRACE_RWD) {
  const J = driftJudge();
  for (let i = 0; i < n; i++) J.step(data[i * f] / 100, data[i * f + 1] / 100, data[i * f + 3] / 1000, dims, hold, f > 20 && (data[i * f + 20] & BLOWS) > 0);
  return J;
}
// a replay's run as it goes (spectate.js): at each sample the points, the combo (x10), the judges' score, and the zones' fill (0 to 100, 255 not yet)
export function runTrail(frames, dims = DIMS, hold = GRACE_RWD) {
  const J = driftJudge(), n = frames.length, pts = new Int32Array(n), chain = new Int32Array(n), combo = new Uint8Array(n), judges = new Int16Array(n), live = new Uint8Array(n), zones = new Uint8Array(n * ZONES.length).fill(255), spun = new Int32Array(n);
  for (let i = 0; i < n; i++) {
    const q = frames[i]; J.step(q[0], q[1], q[3], dims, hold, (q[20] & BLOWS) > 0);
    pts[i] = J.points; chain[i] = J.chain; combo[i] = Math.round(J.combo * 10); judges[i] = J.judges; live[i] = J.live ? 1 : 0; spun[i] = J.spun;
    for (let k = 0; k < ZONES.length; k++) if (J.closed[k]) zones[i * ZONES.length + k] = Math.round(J.zones[k] * 100);
  }
  return { n, pts, chain, combo, judges, live, zones, spun, gone: 'LOST', step: STEP };
}
