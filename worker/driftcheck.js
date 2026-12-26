// A drift lap's drive against how the server saw the car turned while the lap was driven (Rapla's kart track, 14 Dec 2026).
//
// The drift score is counted here from the drive a page sends (src/race/driftscore.js, worker/index.js takeDrift), and
// the drive's places are held to what a record's are. But the score is in where the car points, and a page could send
// an honest lap's places with every heading turned 40 degrees. The car's positions come in all along a lap with their
// headings (a page on a lap sends them whether anyone else is online or not), so the lobby keeps one about every
// SEEN_MS from the start mark on, and the drive must show the car turned the same way at each of those places.
//
// seen: [ds, x, z, yaw, ...] (tenths of a second after the start mark, decimetres, thousandths of a radian);
// xs, zs, yaws: the drive, `step` s apart. A place is looked for on the drive round its time (the lap's own clock
// may be behind the server's: the leeways of livecheck.js) and its heading held between the samples either side.
//
// And closer (26 Dec 2026, Martin, of what a test of cheating got through: "Only the three cheats"): 6 m, 0.2 rad and one
// in seven left room for a drive drawn anew beside the one driven, worth two to three times as much. A page sends the
// place the car is at, so an honest drive passes through it to a hand's width: `tight` counts what lies over LINE_R off
// the drive's own line or LINE_YAW off its heading there, and tightOk says how many may. Notes only for now (GET
// /api/drifts?notes=1, driftNotes in worker/index.js), until real players' drives have shown their own.
import { LIVE_BACK, LIVE_FWD } from './livecheck.js';

export const SEEN_MS = 280;        // a heading of a car on a lap is kept this often (a page alone sends 3 a second)
export const SEEN_MAX = 4000;      // headings kept of one lap
export const SEEN_MIN = 10;        // a lap needs this many to be judged by them
const SEEN_R = 6;                  // m from the drive that a seen place may be
const SEEN_YAW = 0.2;              // rad between the heading seen and the drive's there
const SEEN_FREE = 3, SEEN_MISS = 0.15;   // headings that may miss: this many, or this share of them

const LINE_R = 0.6, LINE_YAW = 0.06;     // the same, held to the drive's own line: m, rad
const LINE_FREE = 3, LINE_MISS = 0.05;

const turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
// { n: headings judged, miss: of them not as the drive has the car, tight: not on its line }; off: a list that gets each one's [m, rad]
export function driftSeen(seen, xs, zs, yaws, took = Infinity, step = 0.1, off = null) {
  let n = 0, miss = 0, tight = 0;
  const last = xs.length - 1;
  for (let i = 0; i + 3 < seen.length; i += 4) {
    const t = seen[i] / 10, x = seen[i + 1] / 10, z = seen[i + 2] / 10, yaw = seen[i + 3] / 1000;
    if (!(t >= 0) || t * 1000 > took) continue;
    n++;
    const j0 = Math.max(0, Math.floor((t - LIVE_BACK) / step)), j1 = Math.min(last, Math.ceil((t + LIVE_FWD) / step));
    let best = -1, bd = SEEN_R;
    for (let j = j0; j <= j1; j++) { const d = Math.hypot(xs[j] - x, zs[j] - z); if (d < bd) { bd = d; best = j; } }
    if (best < 0) { miss++; tight++; off?.push([SEEN_R, Math.PI]); continue; }
    // (the drive's heading at the seen place itself: on the stretch to the sample before or after, whichever passes
    // nearer, the heading taken that share of the way between the two. Until 19 Dec 2026 the heading was let be anywhere
    // between the neighbours' and 0.2 past them, so a drive whose every other heading was swung 0.45 rad passed)
    let h = yaws[best], hd = bd;
    for (const k of [best - 1, best + 1]) {
      if (k < 0 || k > last) continue;
      const ex = xs[k] - xs[best], ez = zs[k] - zs[best], l2 = ex * ex + ez * ez;
      if (!(l2 > 1e-6)) continue;
      const u = Math.max(0, Math.min(1, ((x - xs[best]) * ex + (z - zs[best]) * ez) / l2));
      const d = Math.hypot(xs[best] + ex * u - x, zs[best] + ez * u - z);
      if (d < hd) { hd = d; h = yaws[best] + turn(yaws[k] - yaws[best]) * u; }
    }
    const w = Math.abs(turn(yaw - h));
    if (w > SEEN_YAW) miss++;
    if (hd > LINE_R || w > LINE_YAW) tight++;
    off?.push([hd, w]);
  }
  return { n, miss, tight };
}
export const seenOk = ({ n, miss }) => n >= SEEN_MIN && miss <= Math.max(SEEN_FREE, SEEN_MISS * n);
export const tightOk = ({ n, tight }) => n >= SEEN_MIN && tight <= Math.max(LINE_FREE, LINE_MISS * n);
