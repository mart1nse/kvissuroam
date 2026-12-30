// Track limits by the wheels, hidden gates and the wrong way for a course of src/race/rxrules.js that asks for them (its option
// `wheels`; Tapa's autocross, src/race/taparules.js, so far alone: the Audru rallycross and Rapla's SUPERMOTO keep their own).
// Martin, 24 Dec 2026: "implement track limits (4 wheels over edge + 50cm). also add the gates and reverse blocks and the usual
// shebang". The page and the server judge a drive by these same lines (rxrules.js judgeStep, worker/rxcheck.js).
//
// The limits, as KART's (raplalimits.js): the car's innermost wheel more than `free` metres past the border on that side costs
// LIGHT seconds, more than `step` further PEN in all, either side of the course, once a lap for each part of it, a part being a
// bend with the halves of the straights beside it. A wheel on the start straight, where that opens onto the ring, is on the track.
//
// The gates: one every GATE metres from the line, passed in turn. KART's are lines square to the lap; round a hairpin tighter
// than the course is wide such lines cross each other beside its inner border, so here a gate is passed by how far along the
// lap the car is (its nearest course point) and how far out: up to GATE_IN metres past the border on a bend's inside, anywhere
// on its outside and beside a straight, where going wide gains nothing. One missed is forgiven when the next is passed; two
// in a row are a short cut.
//
// Where a course has an `edge` ([side, metres], side 1 its left; the Biķernieki speedway's white line, Martin, 30 Dec 2026: "if the two wheels go over
// more than 20cm from the whiteline, add the 2s penalty"), two wheels that far past that border are enough for LIGHT; all four go on as above.
// Where a course says `two` (Biķernieki's rallycross; Martin, 30 Dec 2026: "change the rule fomr all 4 wheels over the line to 2 wheels over the line get the
// penaly") LIGHT and PEN both go by the second deepest wheel, on either side; only the time off the course still asks for all four.
//
// Where a line is drawn further out (relax: lines as src/race/ahvrxrelax.js and bikrxrelax.js have them; none elsewhere) the ground up to it is the course's: no
// seconds, no gate missed, no time off the course, however far from the border; past it all three go by the metres from the line.
//
// The wrong way: metres driven back along the lap, which going forwards again pays back. BACK_SAY of them and the panel says
// so, more than BACK_MAX and the lap is off: room to turn a car round after a spin (at 5 m that was "too harsh").
import { partsOf, drawnGround, LIGHT, PEN, DIMS } from './raplalimits.js';

export const GATE = 10, GATE_IN = 3.5;
export const BACK_SAY = 10, BACK_MAX = 50;
const BOW_W = 10, BOW = 0.6;              // points either side, and the metres their chord lies to one side on a bend (the gates')

const BESIDE = 40;                        // m along the course before and after a drawn line in which the metres are still counted from it

// R: the course as rxRules has it ({ RX, P, N, NX, NZ, inCorridor }); O: { free, step, relax }
export function rxWheels({ RX, P, N, NX, NZ, inCorridor }, { free, step = 1, relax = null, edge = null, two = false }) {
  const wrap = (i) => ((i % N) + N) % N;
  // the borders, left then right, as plain numbers
  const EX = [new Float64Array(N), new Float64Array(N)], EZ = [new Float64Array(N), new Float64Array(N)];
  for (let i = 0; i < N; i++) for (let k = 0; k < 2; k++) { const e = (k ? RX.R : RX.L)[i]; EX[k][i] = e[0]; EZ[k][i] = e[1]; }
  const drawn = relax && drawnGround(relax, EX, EZ, BESIDE);
  // which part of the lap each point is in (partsOf is made for points 2 m apart)
  const starts = partsOf(P.filter((_, i) => i % 2 === 0)).map((i) => i * 2), PART = new Int8Array(N);
  for (let i = 0, k = starts.length - 1; i < N; i++) { while (starts[(k + 1) % starts.length] === i) k = (k + 1) % starts.length; PART[i] = k; }
  // the inside of the bend at each point: 1 left, -1 right, 0 on a straight
  const IN = new Int8Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[wrap(i - BOW_W)], b = P[wrap(i + BOW_W)], bow = ((a[0] + b[0]) / 2 - P[i][0]) * NX[i] + ((a[1] + b[1]) / 2 - P[i][1]) * NZ[i];
    IN[i] = Math.abs(bow) > BOW ? Math.sign(bow) : 0;
  }
  // metres (x, z) is past border k beside point i, under 0 on the course's side of it
  function past(k, i, x, z) {
    const X = EX[k], Z = EZ[k];
    let best = Infinity, side = 1;
    for (let j = i - 6; j < i + 6; j++) {
      const a = wrap(j), b = a + 1 === N ? 0 : a + 1, bx = X[b] - X[a], bz = Z[b] - Z[a], px = x - X[a], pz = z - Z[a];
      const t = Math.max(0, Math.min(1, (px * bx + pz * bz) / (bx * bx + bz * bz || 1))), qx = px - bx * t, qz = pz - bz * t, d = qx * qx + qz * qz;
      if (d < best) { best = d; side = bx * pz - bz * px >= 0 ? 1 : -1; }
    }
    const m = Math.sqrt(best) * (k ? side : -side);
    return drawn && m > 0 ? drawn(k, i, x, z, m) : m;
  }
  // metres (x, z), at w of the course (rxRules' where), is past its border, or past the line drawn further out there
  const wide = (w, x, z) => (drawn && w.out > 0 ? drawn(w.off >= 0 ? 0 : 1, w.i, x, z, w.out) : w.out);
  // metres the car's innermost wheel is past the border on the side its middle is (off: metres to the left of point i),
  // under 0 while any wheel is on the course
  function least(x, z, yaw, dims, i, off) {
    const k = off >= 0 ? 0 : 1, fx = Math.sin(yaw), fz = -Math.cos(yaw), h = dims[2];
    let m = Infinity;
    for (let w = 0; w < 4; w++) {
      const u = w < 2 ? dims[0] : -dims[1], v = w & 1 ? h : -h, wx = x + fx * u - fz * v, wz = z + fz * u + fx * v;
      if (inCorridor(wx, wz)) return -1;
      const d = past(k, i, wx, wz);
      if (d < m) m = d;
    }
    return m;
  }
  // metres the second deepest of its wheels is past the border on that side (off as above; two wheels are at least that far over it)
  function pair(x, z, yaw, dims, i, off) {
    const k = off >= 0 ? 0 : 1, fx = Math.sin(yaw), fz = -Math.cos(yaw), h = dims[2];
    let a = -Infinity, b = -Infinity;
    for (let w = 0; w < 4; w++) {
      const u = w < 2 ? dims[0] : -dims[1], v = w & 1 ? h : -h, wx = x + fx * u - fz * v, wz = z + fz * u + fx * v, d = inCorridor(wx, wz) ? -1 : past(k, i, wx, wz);
      if (d > a) { b = a; a = d; } else if (d > b) b = d;
    }
    return b;
  }
  // the course's own way at point i, for a drive that says nothing of its heading
  const wayAt = (i) => Math.atan2(-NZ[i], -NX[i]);
  // the lap's state in st: far (metres from the line it has been round), at (where it is now), back, miss (gates missed in a row)
  // one step of it, the car now nearest point w.i (from: the point before), w.out metres past the border: a reason, or ''
  function along(st, from, w) {
    let d = wrap(w.i - from);
    if (d > N / 2) d -= N;
    st.at = (st.at || 0) + d;
    st.back = Math.max(0, (st.back || 0) - d);
    if (st.back > BACK_MAX) return 'WRONG WAY';
    const far = st.far || 0;
    if (st.at > far) {
      const n = Math.floor(st.at / GATE) - Math.floor(far / GATE);
      if (n > 0) {
        const side = IN[w.i];
        if (side && (w.off >= 0 ? 1 : -1) === side && w.out > GATE_IN) st.miss = (st.miss || 0) + n; else st.miss = 0;
        if (st.miss >= 2) return 'SHORT CUT';
      }
      st.far = st.at;
    }
    return '';
  }
  // the seconds over: 0, or what a car `over` metres past the limit in the part of point i still owes for it (st.lim: had)
  function owes(st, i, over) {
    const p = PART[i], had = (st.lim ||= new Uint8Array(starts.length))[p], want = over > step ? PEN : over > 0 ? LIGHT : 0;
    if (want <= had) return 0;
    st.lim[p] = want;
    return want - had;
  }
  return { free, step, edge, two, DIMS, wide, least, pair, wayAt, along, owes, PART, parts: starts.length, IN };
}
