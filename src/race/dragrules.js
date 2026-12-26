// What the server believes of a drag strip time (Martin 27 Nov 2026: the drag strip's own tab on LAP TIMES, "same
// logic as previous results"). Shared by the page (src/race/drag.js) and the server (worker/drag.js).
//
// A quarter mile goes on the board when it was clean (no red light, in its lane, to the finish) and the car could
// have done it: no quicker than the game's own physics drives that car over the quarter mile from its best launch
// revs with the shifts in its shift window (dragWindow in physics.js), less 5 %, and no faster through the trap than it does there, and 8 %
// more. (A drag run has no replay as a lap has: these limits, the server's own clock from green and the run being
// one the server started are what hold a made-up time off the board.)
// [quickest ET in s, fastest trap speed in km/h], from `node tools/drag-launch-test.mjs none limits`; a car not in
// the list (a new one, the Rocket) puts no time on the board until it is added. (3 Dec 2026, launch revs mattering: each
// figure the looser of the old and the new, so no run the board took before is refused now; again with the shift window)
export const DRAG_LIMITS = {
  w201: [15.73, 150], crv: [17.73, 134], rav4: [17.21, 140], passat: [17.19, 133], mazda6: [16.54, 141],
  f40: [11.37, 225], cgt: [11.03, 233], audi200: [14.1, 162], m3: [12.28, 202], impreza: [12.19, 186],
  focus: [11.36, 198], lfa: [11.49, 222], murcielago: [11.13, 216], gt3rs: [10.69, 223],
  e61: [14.54, 162], bus: [25.96, 86],
};
// The strip on the map, for the server's look at where a car was on its run (worker/drag.js `seenCheck`): the same
// frame as src/race/dragstrip.js D (the runway's frame RW of src/world/lennujaam.js, its start line S_LINE, running
// west), d down the strip from the start line and w across it; tools/drag-challenge-test.mjs holds the two together.
const RW_O = [-1231.9, 11083.2], RW_U = [558.3 + 1231.9, 10962.2 - 11083.2], S_LINE = 1110;
const ru = Math.hypot(RW_U[0], RW_U[1]), RU = [RW_U[0] / ru, RW_U[1] / ru];
export const STRIP_O = [RW_O[0] + RU[0] * S_LINE, RW_O[1] + RU[1] * S_LINE], STRIP_U = [-RU[0], -RU[1]];
// [d, w] of a place on the map, on the strip c (below; none: Ülenurme's)
export const stripDW = (x, z, c = null) => { const o = c ? c.o : STRIP_O, u = c ? c.u : STRIP_U; x -= o[0]; z -= o[1]; return [x * u[0] + z * u[1], -x * u[1] + z * u[0]]; };
export const DRAG_QUARTER = 402.336, DRAG_LANES = [5.5, -5.5];
// Out of the lane (Martin 2 Dec 2026: "let me be 2m off the cones with the outer edge to be a line infringement"):
// the lane runs 5.5 m to either side of its middle (the cones down the middle and along the outer edge), and a car is
// out once its outer side is over 2 m past that line: its middle over 7.5 m less its half width from the lane's.
export const DRAG_LANE_HALF = 5.5, DRAG_OUT_PAST = 2;
export const dragOut = (w, lane, halfWid, c = ULENURME) => Math.abs(w - c.lanes[lane]) > c.half + c.past - halfWid;

// THE STRIPS: Ülenurme's quarter mile, and since 26 Dec 2026 an eighth of a mile on the closed airfield's runway at Malmi,
// Helsinki (Martin, there: "perhaps a slightly simplified drag race here? ... 1/8mile is too long here perhaps?"; it fits; no board at
// first, and the same evening: "actually add then to the lap times part the malmi drag too", so each strip has its best times on LAP
// TIMES). What the page and the room do by the strip reads it from here:
//   o, u     the middle of the start line on the map, and the way down the strip (a unit vector)
//   len      the finish, m; lanes: each lane's middle across the strip (0 the right one, 1 the left); half, past: see dragOut
//   limits   what each car can do over it (`node tools/drag-launch-test.mjs none limits`, with `eighth` for the short one)
//   stop     how much road there is behind the finish, m; key: what this strip's own times are called by in the browser
export const ULENURME = { id: 'ulenurme', o: STRIP_O, u: STRIP_U, len: DRAG_QUARTER, lanes: DRAG_LANES, half: DRAG_LANE_HALF, past: DRAG_OUT_PAST, limits: DRAG_LIMITS, stop: 1100, key: '' };
// (the runway's middle line runs 8.03 degrees off north; its line stands 8 m before the gate, where tools/hel/blender/cars_malmi.py has it)
const MB = (8.03 * Math.PI) / 180;
export const MALMI = {
  id: 'malmi', o: [5685.219, 619.412], u: [Math.sin(MB), -Math.cos(MB)], len: DRAG_QUARTER / 2, lanes: [3.7, -3.7], half: 3.7, past: 1.5, stop: 430, key: '.helsinki',
  any: true,          // (whoever waits races whoever waits, both in one lane too: the newer one is put over in the other)
  limits: {
    w201: [10.18, 118], crv: [11.66, 109], rav4: [11.3, 112], passat: [11.08, 108], mazda6: [10.76, 114], f40: [7.68, 176], cgt: [7.49, 184], lfa: [7.72, 173], audi200: [9.08, 131],
    m3: [8.19, 160], impreza: [7.84, 152], focus: [7.27, 163], murcielago: [7.36, 172], e61: [9.49, 131], gt3rs: [7, 179], bus: [16.41, 70],
  },
};
// the strip of a city's room or page (one without: Ülenurme's, as the room's desk has it)
export const dragStripOf = (city) => (city === 'helsinki' ? MALMI : ULENURME);

// What the server saw of a run (2 Dec 2026, Martin: "find cheat/hacking ways of drag"): the page's figures alone
// could be made up, a run never driven or a red light left out. pts: [t s after green as the server heard it, d, w,
// ...] of the car's places on its run (each page sends its place ten times a second while on the strip); lane 0 or 1.
// { red: out of the stage beam before green, reach: the quarter mile reached, out: out of its lane, fast: quicker
// than the car can go, n: places seen }
export const SEEN_MIN = 8;                  // places a run needs to be judged by them (a run of 10 s sends ~100)
// How far the page's own clock may move a place from the moment the server heard it (s). The room stands still now and
// then (a deploy, a busy moment: 1.4 s with nothing sent to anyone on 3 Dec 2026), and the places held up meanwhile
// are then heard all at once, read by a clock that had stood still: by the server's clock alone the car leapt 50 m in
// no time. Martin's winning Focus WRC run of 11.922 at 181 km/h and R2ssu's F40 beside it were both refused as "fast"
// that way on 3 Dec 2026 and the race showed NO WINNER, neither car finished; Kompott's practice too, seen live. The
// page's stamp says when each place was taken; it is set on the server's clock by the run's usual gap between the two
// and held within this of when the place was heard, so a made-up clock cannot hide a leap of more. (6 s: after the first
// fix the room was seen standing still for 1.5 to 5 s about once a minute, and runs through a 3 s stand were still refused.)
export const SEEN_LAG = 6;
// the moment each place was taken, s after green: the page's clock `ps` (s from the run's first place) set on the
// server's by the middle of their differences, held inside [heard - SEEN_LAG, heard + SEEN_LAG] and in order
function takenAt(pts, ps) {
  const n = pts.length / 3, out = new Array(n);
  const ok = Array.isArray(ps) && ps.length === n && ps.every(Number.isFinite);
  let off = 0;
  if (ok) { const g = []; for (let i = 0; i < n; i++) g.push(pts[i * 3] - ps[i]); g.sort((x, y) => x - y); off = g[n >> 1]; }
  let prev = -Infinity;
  for (let i = 0; i < n; i++) {
    const t = pts[i * 3];
    let u = ok ? Math.min(t + SEEN_LAG, Math.max(t - SEEN_LAG, ps[i] + off)) : t;
    u = Math.max(u, prev);
    out[i] = prev = u;
  }
  return out;
}
export function seenRun(pts, lane, car, ps = null, c = ULENURME) {
  const o = { n: pts.length / 3, red: false, reach: false, out: false, fast: false };
  if (o.n < SEEN_MIN) return o;
  const tk = takenAt(pts, ps);
  // (the car's middle on the line: its first place heard; a place heard is never earlier than it was, so one heard a
  // quarter second before green really was before green)
  const d0 = pts[1], lim = c.limits[car];
  // (the server knows no car's width: the narrowest car's half width, 0.8 m, and a little for places heard late)
  const wide = c.half + c.past - 0.8 + 0.3;
  let j = -3;
  for (let i = 0; i + 2 < pts.length; i += 3) {
    const t = pts[i], d = pts[i + 1], w = pts[i + 2];
    if (t < -0.2 && d - d0 > 0.6) o.red = true;
    if (d >= c.len - 25) o.reach = true;
    if (d > 5 && d < c.len - 5 && Math.abs(w - c.lanes[lane]) > wide) o.out = true;
    // (over a second or more: no faster than the car's trap speed allows, and a fifth more; by when the places were
    // taken, as places come in bunches)
    const u = tk[i / 3];
    while (j + 3 < i && u - tk[(j + 3) / 3] >= 1) j += 3;
    if (lim && j >= 0 && u - tk[j / 3] >= 1 && (d - pts[j + 1]) / (u - tk[j / 3]) > (lim[1] / 3.6) * 1.2 + 3) o.fast = true;
  }
  return o;
}
// The electric cars stay off the strip (Martin 2 Dec 2026: "remove the rocket as other EV's from the drag cars as no
// real shifting except for RT"): the page does not put them on the line, the server holds no lane for one, and the
// board takes no time from one (they are out of DRAG_LIMITS). A new electric car goes in here too.
export const DRAG_NO_CARS = new Set(['rocket', 'enyaq', 'bz4x']);
// the board's track name for the drag strip (the laps table's `track`)
export const DRAG_TRACK = 'drag';

// r: a run's figures as the page sends them (seconds, km/h); null when it may go on the board, else why not
export function dragRefused(car, r, c = ULENURME) {
  const lim = c.limits[car];
  if (!lim) return 'car';
  if (!r || r.red || r.foul || r.dnf) return 'not clean';
  const { et, rt, vq, t60, t330, t8, t1000 } = r;
  if (![et, rt, vq].every(Number.isFinite)) return 'figures';
  if (et < lim[0] || et > 120) return 'et';
  if (vq > lim[1] || vq <= 0) return 'trap';
  if (rt < 0 || rt > 30) return 'rt';
  // (the splits, where there are any, in order and inside the run)
  const sp = [t60, t330, t8, t1000].filter((v) => v != null);
  if (!sp.every(Number.isFinite) || sp.some((v, i) => v <= 0 || v >= et || (i && v <= sp[i - 1]))) return 'splits';
  return null;
}

// A race of two's outcome from its two runs (as src/race/drag.js judges it on each page): a red light loses (both red:
// the earlier one), then leaving the lane, then not finishing; else the first over the line, by R/T + ET. 1 when a
// wins, -1 when b does, 0 when neither (both out the same way). A run that never came is no finish ({ dnf: 1 }).
export function dragWinner(a, b) {
  const bad = (r) => (r.red ? 3 : 0) + (r.foul ? 2 : 0) + (r.dnf ? 1 : 0);
  if (a.red && b.red) return Number.isFinite(a.rt) && Number.isFinite(b.rt) && a.rt !== b.rt ? (a.rt > b.rt ? 1 : -1) : 0;
  if (bad(a) !== bad(b)) return bad(a) < bad(b) ? 1 : -1;
  if (Number.isFinite(a.tot) && Number.isFinite(b.tot)) return a.tot <= b.tot ? 1 : -1;
  return 0;
}

// The running score of back-to-back races between the same two drivers (Martin 4 Dec 2026: "when multiple rematches
// between same players, show the score too. like 1-0 then 2-0 then 3-1"): the room works it out as it keeps a race of
// two (worker/index.js dragHist) and puts it in the race's history entry, sc: [left lane's wins, right lane's], so both
// pages show the same, also after a reload or a room restart (the history is kept). The series goes on while the last
// race of two each of them drove was against the other and within SERIES_GAP; a practice between does not break it,
// a race against somebody else does. A race with no winner leaves the score as it was. hist: the kept entries, newest
// first; e: the race just judged, its slots' win set. Names are unique online since 3 Dec (#1392), not accounts, so a
// series is no more than that: two names racing one after the other.
export const SERIES_GAP = 30 * 60000;
export function dragSeries(hist, e) {
  const n = (s) => String(s?.name || '').toLowerCase();
  if (e?.k !== 'd' || !e.l?.[0] || !e.l?.[1]) return null;
  const a = n(e.l[0]), b = n(e.l[1]);
  if (!a || !b || a === b) return null;
  const race = (x) => x?.k === 'd' && x.l?.[0] && x.l?.[1];
  const lastOf = (who) => (hist || []).find((x) => race(x) && (n(x.l[0]) === who || n(x.l[1]) === who));
  const pa = lastOf(a), pb = lastOf(b);
  let sc = [0, 0];
  if (pa && pa === pb && Array.isArray(pa.sc) && Date.parse(e.at) - Date.parse(pa.at) < SERIES_GAP) {
    // (their lanes may have swapped since: a rematch takes the other lane)
    sc = n(pa.l[0]) === a ? [pa.sc[0] | 0, pa.sc[1] | 0] : [pa.sc[1] | 0, pa.sc[0] | 0];
  }
  return [sc[0] + (e.l[0].win ? 1 : 0), sc[1] + (e.l[1].win ? 1 : 0)];
}
