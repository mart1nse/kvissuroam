// A recorded lap of the Audru rallycross (Pärnu, src/race/rxrules.js; on the board since Martin 8 Dec 2026 18:35, "add
// rallycross to the lap times board under pärnu"), judged again by the lap's own rules over the replay's places, ten a
// second: from the finish line, every sector of the course in turn, nothing that cancels a lap on the page (too long
// off the course, a short cut, behind a tyre wall (9 Dec 2026), the wrong way, too far out), over the line again at the end, and the corner cuts'
// seconds counted again (every measure EASE metres in the car's favour, so an honest lap is never charged more than
// the page charged it), as worker/velocheck.js does the velodrome's.
// Rapla's SUPERMOTO lap (src/race/smrules.js, 14 Dec 2026) is judged by the same, with its own course: rxChecker(rules).
import { AUDRU_RX } from '../src/race/rxrules.js';
import { SM_RULES } from '../src/race/smrules.js';
import { TAPA_RX } from '../src/race/taparules.js';
import { VANTAA_RX } from '../src/race/vantaarules.js';
import { VANAMOISA_RX } from '../src/race/vanamoisarules.js';
import { AHVRX_RX } from '../src/race/ahvrxrules.js';
import { BIKRX_RX } from '../src/race/bikrxrules.js';
import { SPEED_RX } from '../src/race/speedwayrules.js';

export const EASE = 0.4;
const HOP = 12;                  // m between two places: a jump (the page cancels a lap on any)
const NEAR_LINE = 6;             // m: how near the line (along the course) the first and last places are

export function rxChecker(rules) {
const { newLap, judgeStep, crossed, lapDone, where, FINISH_I, N, RX } = rules;
// xs, zs: the lap's places 0.1 s apart from the line to the line; pen: the penalty seconds its time carries.
// yaws, dims: its headings and its car's wheels (raplalimits.js dimsOf), for a course judged by the wheels (src/race/rxwheels.js).
// '' when it holds, else what is wrong with it.
function rxCheck(xs, zs, pen = 0, yaws = null, dims = undefined) {
  const n = xs.length;
  if (n < 50) return 'too short';
  const along = (k) => { const w = where(xs[k], zs[k]); return { d: Math.min(Math.abs(w.i - FINISH_I), Math.abs(w.i - FINISH_I + N), Math.abs(w.i - FINISH_I - N)), w }; };
  const a = along(0);
  if (a.d > NEAR_LINE || a.w.out > 3) return 'not from the line';
  const st = newLap(EASE);
  st.i = a.w.i;
  for (let i = 1; i < n; i++) {
    if (Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > HOP) return 'a jump';
    // (the line crossed again before the course was driven: the page starts the lap there again)
    if (i > 1 && i < n - 1 && crossed(xs[i - 1], zs[i - 1], xs[i], zs[i]) >= 0 && !lapDone(st)) return 'over the line early';
    const ev = judgeStep(st, xs[i], zs[i], 0.1, yaws?.[i], dims);
    if (ev?.cancel) return `the lap ends at ${(i / 10).toFixed(1)} s: ${ev.cancel.toLowerCase()}`;
  }
  if (along(n - 1).d > NEAR_LINE) return 'not over the line';
  if (!lapDone(st)) return 'not round the course';
  if (st.pen > pen) return `penalties: the drive has ${st.pen} s of corner cuts, its time ${pen}`;
  return '';
}

// Which of a lap's places are on the course's gravel, for the car check (src/race/plausible.js judgeDrive's `loose`:
// judged there against what the car can do on loose ground, as a Majoraadi run's gravel is). Until 9 Dec 2026 a
// rallycross lap was judged as if all of it were tarmac, so a car tuned for more grip on the gravel passed. Only the
// places plainly on it: the gravel stretch less its BLEND metres into the tarmac at either end, and inside the borders
// (LOOSE_IN m past one still counts; the grass beside it is judged as tarmac, which only errs in the driver's favour).
// The 41 drives logged by then (tools/fixtures/replays-rx has the laps among them) read 0 s over either way.
const LOOSE_IN = 0.5;
// (a lap that is tarmac all the way round has none: Vantaa's kart track; Ahvenisto's rallycross has two stretches)
const LOOSE = (!RX.gravel ? [] : Array.isArray(RX.gravel[0]) ? RX.gravel : [RX.gravel]).map(([a, b]) => [a + (RX.blend || 0), b - (RX.blend || 0)]);
const onLoose = (i) => { for (const [a, b] of LOOSE) if (i >= a && i <= b) return true; return false; };
function rxLoose(xs, zs) {
  const n = xs.length, loose = new Uint8Array(n);
  let h = -1;
  for (let i = 0; i < n; i++) {
    const w = where(xs[i], zs[i], h);
    h = w.i;
    loose[i] = onLoose(w.i) && w.out < LOOSE_IN ? 1 : 0;
  }
  return loose;
}
// the penalty seconds that places of a lap earn, whatever else is wrong with it (worker/seenline.js: where its car was seen, some 0.3 s apart)
function rxPen(xs, zs, yaws, dims) {
  const st = newLap(EASE);
  st.i = xs.length ? where(xs[0], zs[0]).i : 0;
  for (let i = 1; i < xs.length; i++) judgeStep(st, xs[i], zs[i], 0.1, yaws?.[i], dims);
  return st.pen;
}
// the same of a race of several laps, each with its own (worker/follow.js: Riga's races): a lap ends at the line, once it has been driven round
// (or, where part of it was lost on the way here, LOST places after the last)
const LOST = 250;
function rxRacePen(xs, zs, yaws, dims) {
  let st = newLap(EASE), sum = 0, from = 0;
  st.i = xs.length ? where(xs[0], zs[0]).i : 0;
  for (let i = 1; i < xs.length; i++) {
    if (crossed(xs[i - 1], zs[i - 1], xs[i], zs[i]) >= 0 && (lapDone(st) || i - from > LOST)) { sum += st.pen; st = newLap(EASE); st.i = where(xs[i], zs[i]).i; from = i; }
    judgeStep(st, xs[i], zs[i], 0.1, yaws?.[i], dims);
  }
  return sum + st.pen;
}
return { rxCheck, rxLoose, rxPen, rxRacePen };
}
export const { rxCheck, rxLoose } = rxChecker(AUDRU_RX);
export const SM_CHECK = rxChecker(SM_RULES);
// (Tapa's autocross, Tallinn's room: src/race/taparules.js, 23 Dec 2026)
export const TAPA_CHECK = rxChecker(TAPA_RX);
// (Vantaa's kart track, Helsinki's room: src/race/vantaarules.js, 24 Dec 2026)
export const VANTAA_CHECK = rxChecker(VANTAA_RX);
// Tartu's Vanamõisa ringrada, the room's track 'rx' (2 Jan 2027)
export const VANAMOISA_CHECK = rxChecker(VANAMOISA_RX);
// (Ahvenisto's rallycross, Hämeenlinna's room: src/race/ahvrxrules.js, 25 Dec 2026)
export const AHVRX_CHECK = rxChecker(AHVRX_RX);
// (Biķernieki's rallycross, Riga's room: src/race/bikrxrules.js, 27 Dec 2026)
export const BIKRX_CHECK = rxChecker(BIKRX_RX);
// (the Biķernieki speedway, Riga's room, on the track name 'speed': src/race/speedwayrules.js, 27 Dec 2026)
export const SPEED_CHECK = rxChecker(SPEED_RX);
