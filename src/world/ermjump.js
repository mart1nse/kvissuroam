// How far a car flew off the ERM's roof (Martin, 30 Nov 2026: "When you launch from the roof of ERM then after
// falling, show how many meters you travelled"; then a board of the longest jumps, with a replay of each).
// The last spot where the car's wheels were on the roof is the take-off; the first touch of anything well below
// it (the ground, a car park, a parked car's top) by any part of the car is the landing: a wheel, or the nose, the
// tail, a side or the roof come down first (Martin 2 Dec 2026, "first contact with the land either on side front or
// rear logs the distance"; physics.js car.touch), if the car stays down there: one the ground throws up again, or that
// only brushed a lip and is over the drop behind it, flies on, and the landing is where it does stay down (a bounce, 10
// Dec, and a skim, 12 Dec: BOUNCE_V and STAY_T below). The distance is along the ground, take-off to
// landing, the way a long jump is measured. A hop over a skylight that comes down on the roof again is no jump,
// nor a roll down the plates at the east end to the runway (it has to come down over 4 m below where it left).
// Near the hall the car is written down ten times a second (the values a lap replay keeps, src/race/replay.js), the
// last few seconds only, so a jump's replay is its run-up, the flight, the landing and what the car does for up to
// JUMP_AFTER (20 s and more: there is usually more jumping and flying right after) or until it has stood still a
// while, is put somewhere else or a frame comes late (the server holds each step to the car's top speed): up to about
// 5 KB, sent once with the jump (send) at that end. A few sums a frame, nothing drawn but the message.
// A page can go before that end: an iPhone 13's browser threw it out as the car landed (Martin 26 Dec 2026: "landing on the erm jump made a
// refresh unfortunately. user said the jump was with boing to around 1100m"), and nobody heard of those metres again. So the jump is handed over
// to be kept (keep) as soon as its metres are said, with the replay as far as it goes, and once more when it has stayed down; what has not
// reached the server by itself the next page sends (keepJump, sendKeptJump in src/net/multiplayer.js).
import { POSE_DEC, FIELDS } from '../race/replay.js';
import { ermSv, SE, ERM_O, JUMP_DROP, JUMP_AIR, JUMP_BEFORE, JUMP_AFTER, JUMP_SAMPLES, JUMP_AIR_MAX, jumpTopSpeed, launchedEarly, JUMP_LAUNCH } from './ermroof.js';

const NEAR = 1.0;         // the car's wheels within this of the roof's top: on the roof
const KEEP = 1.0;         // s: tipping over the edge, the car can lie on it a moment before it is in the air
const MOVED = 40;         // m in one step: put somewhere else (R, the map, the garage): no jump
const ROUND = 950;        // m (along x plus along z) from the hall: the car is written down
const STEP = 0.1;         // s between samples
const STILL = 3;          // s standing still after the landing: the replay ends there
const BEST = 'kvissuroam.ermJumpBest';
// A bounce (Martin 10 Dec 2026, "lets add bounce option, but give a witty comment reg bounced jumps"): a Rocket off the
// roof skims the low ground west of Raadi at 300 km/h and more, meets the steep bank there and is thrown 20 to 80 m up.
// Until then the first touch ended the jump, unless the frames missed it (thrown up between two of them), when the
// flight went on to 700 to 1400 m and the server refused it for its rise. Now a touch that sends the car up again
// carries the jump on, every time, and the jump says how often it bounced (BOING on the boards).
// A skim (Martin 12 Dec 2026, 67's 447 m: "it seems like it actually jumped, but the jump part did not count"): the
// ground west of the hall is not level. A FLIP's let-down sets the wheels on the lip of the low ground there for a
// frame or two and the car is over the drop behind it, flying on; or it comes down in the pit and the bank 30 to 60 m on
// throws it up half a second later. Neither went up off the touch within 0.3 s, so the jump ended at the lip (389 m in a
// test flight that came down for good at 1129 m). Now the landing is where the car stays down: a touch it is in the air
// again from before it has been on the ground for STAY_T, thrown up or well clear of the ground under it, carries the
// jump on as a bounce does (bn, BOING). The message still comes SAY_T after the touch, and again if the jump flies on.
const BOUNCE_V = 6;       // m/s up off the ground after a touch: a bounce (1.8 m up and more), not a hop
const CLEAR = 1.8;        // m over the ground under it, in the air after a touch: the ground fell away (as high as that bounce goes)
const SAY_T = 0.3;        // s on the ground after a touch: the message (until 12 Dec the landing was that touch from then, whatever came)
const STAY_T = 1;         // s on the ground after a touch: it stayed down, the landing is that touch
const KICK = 3;           // m/s gained upward in one frame in the air with no FLIP flying it: the ground threw it (a touch no frame saw)
const SC = POSE_DEC.map((d) => 10 ** d);

// roofAt(x, z): the roof's top there (-Infinity off it); show(jump): the message; pose(car, out): the car's values
// as a replay keeps them (multiplayer.js poseNow); send(jump, trace, spec): to the board, trace { n, ms, data } as a
// lap replay's, spec the car it was jumped in (nothing sent offline); keep(jump, trace, spec, at): the same, to be kept until it is sent, at the
// clock's time of its take-off, which send has too. A Rocket's THRUST and FLIP count (Martin 2 Dec 2026,
// "let erm jump use thrust and jump aswell"). groundAt(x, z, y): what a car at height y there is over (the ground, a
// deck, a roof), for a skim; without it only a bounce carries a jump on
export function createErmJump({ roofAt, show, pose = null, send = null, keep = null, groundAt = null }) {
  let on = null, fly = null, land = null, px = NaN, pz = NaN, t = 0, next = 0, seen = -Infinity, still = 0, vyWas = 0, flipWas = false;
  let best = 0;
  try { best = +localStorage.getItem(BEST) || 0; } catch { /* no storage */ }
  // the samples: times and values, the oldest dropped (an array of small typed arrays, reused)
  const ts = [], rows = [], spare = [], cur = new Float64Array(FIELDS);
  const drop = (k) => { for (let i = 0; i < k; i++) spare.push(rows[i]); ts.splice(0, k); rows.splice(0, k); };
  const clear = () => drop(ts.length);
  // (each sample at its exact moment, k tenths of a second: the place and speed between the frame before and this
  // one, so the server can tell a steady flight from one pushed on; the rest as this frame has them)
  const prev = new Float64Array(FIELDS);
  let prevT = -1;
  function sample(car) {
    if (!pose) return;
    pose(car, cur);
    const pt = prevT;
    prevT = t;
    if (t < next) { prev.set(cur); return; }
    const at = pt >= 0 && t - pt < 0.25 && next > pt ? next : t;
    const f = at === t ? 1 : (at - pt) / (t - pt);
    next = Math.max(next + STEP, t - STEP);
    const r = spare.pop() || new Int32Array(FIELDS);
    for (let k = 0; k < FIELDS; k++) r[k] = Math.round((k <= 2 || k === 6 || k === 7 ? prev[k] + (cur[k] - prev[k]) * f : cur[k]) * SC[k]);
    prev.set(cur);
    // (after the landing: the replay ends before a sample the server would refuse it for, one a late frame put over
    // a quarter of a second after the last or further from it than the car goes, and when it is full)
    if (land && at > land.t1 && ts.length) {
      const l = rows[rows.length - 1], top = jumpTopSpeed(land.spec);
      const d = Math.hypot(r[0] - l[0], r[1] - l[1]) / SC[0];
      if (at - ts[ts.length - 1] > 0.25 || d > ((top / 3.6) * 1.15 + 6) * STEP * 0.9 + 0.5 || ts.length >= JUMP_SAMPLES) finish();
    }
    ts.push(at); rows.push(r);
    // (kept: the run-up before the take-off, or the last few seconds while nothing is in the air)
    const from = (land || fly ? (land || fly).t0 : t) - JUMP_BEFORE - 0.15;
    let k = 0;
    while (k < ts.length && ts[k] < from) k++;
    if (ts.length - k > JUMP_SAMPLES) k = ts.length - JUMP_SAMPLES;
    if (k) drop(k);
  }
  // a jump j that has come down, with its replay as far as that goes now: the run-up from JUMP_BEFORE before the take-off to JUMP_AFTER after the
  // landing at the end (or whatever came of that before the car stood still, was put elsewhere or the next jump landed); null: too little written down
  function whole(j) {
    if (!pose) return null;
    let a = 0;
    while (a < ts.length - 1 && ts[a + 1] <= j.t0 - JUMP_BEFORE) a++;
    let i0 = -1, i1 = -1;
    for (let i = a; i < ts.length; i++) { if (ts[i] <= j.t0 + 1e-6) i0 = i; if (i1 < 0 && ts[i] >= j.t1 - 1e-6) i1 = i; }
    if (i0 < 0 || i1 < 0) return null;
    const n = ts.length - a, data = new Int32Array(n * FIELDS);
    for (let i = 0; i < n; i++) data.set(rows[a + i], i * FIELDS);
    return [{ m: j.m, air: Math.round((j.t1 - j.t0) * 1000) / 1000, drop: j.drop, i0: i0 - a, i1: i1 - a, lx: j.lx, lz: j.lz, ...(j.bn ? { bn: j.bn } : {}) }, { n, ms: Math.round((n - 1) * STEP * 1000), data }, j.spec, j.at];
  }
  function finish() {
    const j = land && send && whole(land);
    land = null;
    if (j) send(...j);
  }
  function hold(j) { const w = keep && whole(j); if (w) keep(...w); }
  // the message of a touch p: how far, before it is known whether the car stays down there (the best is kept at the landing)
  const metres = (p) => Math.round(Math.hypot(p.x - fly.x, p.z - fly.z) * 10) / 10;
  // the flight that came down at p, as a jump
  const jumpTo = (p) => ({ m: metres(p), drop: Math.round(p.fell * 100) / 100, t0: fly.t0, t1: p.t, spec: p.spec, lx: Math.round(p.x * 10) / 10, lz: Math.round(p.z * 10) / 10, bn: fly.bn, at: fly.at });
  function say(p) {
    const m = metres(p);
    p.said = true;
    if (fly.early) { show({ m, air: p.air, drop: p.fell, best, newBest: false, x: p.x, z: p.z, bn: fly.bn, early: true }); return; }
    show({ m, air: p.air, drop: p.fell, best: Math.max(best, m), newBest: m > best && best > 0, x: p.x, z: p.z, bn: fly.bn });
  }
  // the landing: at the touch p (the first, or the last after the bounces)
  function landed(p) {
    const m = metres(p);
    if (!p.said) say(p);
    // (launched too early, a skylight's throw halfway along the roof: said, not kept, not sent; the replay is let go)
    if (fly.early) { finish(); fly = null; on = null; clear(); return; }
    if (m > best) { best = m; try { localStorage.setItem(BEST, String(m)); } catch { /* no storage */ } }
    finish();                                      // (the one before, if the car flew again within its time)
    land = jumpTo(p);
    fly = null; on = null;
    hold(land);
  }
  return {
    // (put elsewhere, by any way: H, R, the map, START, the garage, place in main.js. The board by the roof goes with
    // it, Martin 6 Dec 2026: "if i respawn somewhere in tartu when coming from erm jump, then remove the erm jump top
    // board"; put back on the roof or its approach, this frame's update brings it straight back)
    // (a touch still waited on: it had not flown on from it, so that was the landing)
    reset() { if (fly?.touch) landed(fly.touch); finish(); on = fly = null; px = pz = NaN; prevT = -1; clear(); seen = -Infinity; vyWas = 0; flipWas = false; },
    // seconds since the car was last on the roof (the board by the roof shows for a while after)
    get ago() { return t - seen; },
    update(car, dt) {
      t += dt;
      const moved = Math.abs(car.x - px) + Math.abs(car.z - pz);
      if (moved > MOVED) { if (fly?.touch) landed(fly.touch); finish(); on = fly = null; prevT = -1; clear(); }
      // (standing still a while after the landing: the replay has what there was to see)
      still = land && !car.airborne && moved < dt * 1 ? still + dt : 0;
      px = car.x; pz = car.z;
      const round = Math.abs(car.x - ERM_O[0]) + Math.abs(car.z - ERM_O[1]) < ROUND;
      // (and on while it is in the air: a Rocket's FLIP off the edge flies on 700 m and more, Martin 5 Dec 2026; until then
      // a flight out past ROUND lost its samples and was never sent)
      if (round || land || fly) sample(car); else { prevT = -1; if (ts.length) clear(); }
      if (land && (t >= land.t1 + JUMP_AFTER || still > STILL)) finish();
      // (the board by the roof shows there, and on the runway and the car park leading up to the plates at the east
      // end: Martin 30 Nov, "already show the best times on the wide road/parking lot that leads up to erm"; the
      // runway's far part, where the map's ERM star puts the car, is further than ROUND from the hall's middle)
      { const [s, v] = ermSv(car.x, car.z); if (s > SE - 20 && s < SE + 550 && Math.abs(v) < 110) seen = t; }
      // (thrown up by the ground in the air: a FLIP's own lift and landing burn are its plan's, not the ground's)
      const inFlip = !!car.rocket?.flight;
      const kick = !inFlip && !flipWas && car.airborne && car.vyUp > vyWas + KICK;
      vyWas = car.vyUp || 0; flipWas = inFlip;
      if (!round && !fly) return;
      const top = roofAt(car.x, car.z);
      const onIt = top > -Infinity && Math.abs(car.y - top) < NEAR;
      if (onIt) seen = t;
      // (down: on its wheels, or anything of it touching the ground in the air, physics.js; a page from before
      // car.touch, the wheels only)
      const down = !car.airborne || car.touch === true;
      // (a touch well below the roof: the landing, if the car stays down there. In the air again before it has, going
      // up or with the ground gone from under it, the jump flies on: a bounce, a skim. A hop off the landing is neither,
      // and the time in it is not time on the ground; a new FLIP is a new launch)
      if (fly && fly.touch && !(down && onIt)) {
        const tc = fly.touch;
        if (inFlip) { landed(tc); return; }
        if (down) {
          tc.down += dt;
          if (tc.down > STAY_T) landed(tc); else if (tc.down > SAY_T && !tc.said) { say(tc); if (!fly.early) hold(jumpTo(tc)); }
          return;
        }
        if (car.vyUp > BOUNCE_V || (groundAt && car.y - groundAt(car.x, car.z, car.y) > CLEAR)) { fly.bn++; fly.touch = null; }
        return;
      }
      if (!down) {
        if (!fly && on && t - on.t < KEEP) fly = { x: on.x, z: on.z, y: on.y, t0: on.t, t, bn: 0, touch: null, at: Date.now() };
        // (climbing over the roof before its last JUMP_LAUNCH metres: launched too early, src/world/ermroof.js)
        if (fly && !fly.early) { const [s, v] = ermSv(car.x, car.z); if (launchedEarly(s, v, car.y)) fly.early = true; }
        if (fly && t - fly.t > JUMP_AIR_MAX) fly = null; // (a Rocket on its thrusters: long gone; 30 s until 20 Dec 2026)
        else if (fly && kick && t - fly.t > JUMP_AIR && fly.y - car.y > JUMP_DROP) fly.bn++;
        return;
      }
      if (onIt) { on = { x: car.x, z: car.z, y: car.y, t }; fly = null; return; }
      if (fly) {
        const air = t - fly.t, fell = fly.y - car.y;
        if (air > JUMP_AIR && fell > JUMP_DROP) fly.touch = { t, x: car.x, z: car.z, y: car.y, air, fell, spec: car.spec, down: 0, said: false };
        else if (!car.airborne) { fly = null; on = null; }
        // (a nose or a tail brushing the roof's edge on the way off, still in the air: it flies on)
      } else if (on && t - on.t > KEEP) on = null;
    },
  };
}

// the message: "ERM JUMP 54.3 M", and the player's best off this roof
export const jumpText = ({ m, best, newBest, bn = 0, early = false }) => early ? `ERM JUMP ${m.toFixed(1)} M · NOT COUNTED: TAKE OFF IN THE LAST ${JUMP_LAUNCH} M` : `ERM JUMP ${m.toFixed(1)} M${bn ? ` · ${boing(bn)}` : ''}${newBest ? ' · NEW BEST' : best > m ? ` · BEST ${best.toFixed(1)} M` : ''}`;
// a bounced jump's word (the boards too, src/world/ermboard.js and src/board.js): BOING, BOING BOING, BOING ×3
export const BOING_TIP = 'Touched the ground and flew on, a bounce or a skim: measured to where it finally stayed down';
// (under the LAP TIMES board's ERM JUMP table when any of its jumps bounced)
export const BOING_NOTE = 'BOING: bounced off the bank and kept flying. Newton has filed a complaint.';
export const boing = (bn) => (bn >= 3 ? `BOING ×${bn}` : bn === 2 ? 'BOING BOING' : 'BOING');
// (the board by the roof says it short, B, BB, B×3, so that the names get the room: Martin 13 Dec 2026, "change boing to
// B and BB so that user would be shown better"; the whole word is in its tip, the jump's message and LAP TIMES)
export const boingShort = (bn) => (bn >= 3 ? `B×${bn}` : bn === 2 ? 'BB' : 'B');
