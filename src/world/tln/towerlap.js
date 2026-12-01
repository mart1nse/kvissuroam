// A terrace lap's replay, for the board (Martin, 1 Dec 2026: a 10-place board of the TV tower terrace's laps). The
// lap itself is timed in src/world/tln/teletornlift.js; up by the terrace the car is written down here ten times a
// second (the values a lap replay keeps, src/race/replay.js), the last lap's worth only. When the lift says a lap
// started and when it ended, the samples from just before the start to just after the finish are the lap's replay,
// sent with its time (towerrules.js has the rules the server holds it to). A few sums a frame, nothing drawn.
import { POSE_DEC, FIELDS } from '../../race/replay.js';
import { TOWER_AT, TER_Y, TLAP_MIN, TLAP_MAX, TLAP_SAMPLES } from './towerrules.js';

const STEP = 0.1;          // s between samples
const NEAR = 45;           // m from the tower's middle, and
const HIGH = 6;            // m from the terrace's floor: the car is written down
const SC = POSE_DEC.map((d) => 10 ** d);

// pose(car, out): the car's values as a replay keeps them (multiplayer.js poseNow); send(lap, trace, spec): to the
// board, lap { ms }, trace { n, ms, data } as a lap replay's, spec the car it was driven in
export function createTowerLap({ pose = null, send = null }) {
  let t = 0, next = 0, prevT = -1, start = -1, done = null, px = NaN, pz = NaN;
  const ts = [], rows = [], spare = [], cur = new Float64Array(FIELDS), prev = new Float64Array(FIELDS);
  const drop = (k) => { for (let i = 0; i < k; i++) spare.push(rows[i]); ts.splice(0, k); rows.splice(0, k); };
  const clear = () => { drop(ts.length); prevT = -1; start = -1; done = null; };
  // (each sample at its exact moment, k tenths of a second: the place between the frame before and this one)
  function sample(car) {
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
    // (a gap in the samples, a frame over a quarter of a second late: the lap under way has no replay)
    if (ts.length && at - ts[ts.length - 1] > 0.25) { drop(ts.length); start = -1; done = null; }
    ts.push(at); rows.push(r);
    // (kept: from the sample before the lap's start, or the finished one's till its replay is sent; while no lap is
    // on, the last few)
    const from = (done ? done.t0 : start >= 0 ? start : t - 1) - STEP * 1.5;
    let k = 0;
    while (k < ts.length - 1 && ts[k + 1] <= from) k++;
    if (ts.length - k > TLAP_SAMPLES) k = ts.length - TLAP_SAMPLES;
    if (k) drop(k);
  }
  // the finished lap's replay: the sample at or before its start to the first after its finish
  function finish() {
    const d = done;
    done = null;
    if (!d || !send) return;
    let a = -1, b = -1;
    for (let i = 0; i < ts.length; i++) { if (ts[i] <= d.t0 + 1e-6) a = i; if (b < 0 && ts[i] > d.t1 + 1e-6) b = i; }
    if (a < 0 || b < 0) return;
    const n = b - a + 1, data = new Int32Array(n * FIELDS);
    for (let i = 0; i < n; i++) data.set(rows[a + i], i * FIELDS);
    send({ ms: d.ms }, { n, ms: Math.round((n - 1) * STEP * 1000), data }, d.spec);
  }
  return {
    reset() { clear(); px = pz = NaN; },
    // every frame, after the car's physics step and before the lift's lap is counted (main.js)
    update(car, dt) {
      t += dt;
      const moved = Math.abs(car.x - px) + Math.abs(car.z - pz);
      px = car.x; pz = car.z;
      if (moved > 20) clear();
      const near = Math.hypot(car.x - TOWER_AT[0], car.z - TOWER_AT[1]) < NEAR && Math.abs(car.y - TER_Y) < HIGH;
      if (!near || !pose) { if (ts.length || start >= 0) clear(); return; }
      sample(car);
      if (done && ts.length && ts[ts.length - 1] > done.t1 + 1e-6) finish();
    },
    // the lift: a lap's clock started now (the first off the bridge, or the next one at the line)
    started() { start = t; },
    // ... and one ended now, after s seconds; best: this browser's best now
    lap(s, car) {
      const t0 = start;
      start = t;
      if (t0 < 0 || done) { done = null; return; }
      const ms = Math.round(s * 1000);
      if (ms < TLAP_MIN || ms >= TLAP_MAX) return;
      done = { t0, t1: t, ms, spec: car?.spec };
    },
    // up by the terrace (the board shows): on it, on the bridge or at the lift's top
    near(car) { return Math.hypot(car.x - TOWER_AT[0], car.z - TOWER_AT[1]) < NEAR && car.y > TER_Y - 40; },
  };
}
