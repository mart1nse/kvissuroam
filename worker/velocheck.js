// A recorded lap of the Pirita velodrome (src/race/velorules.js, Martin 1 Dec 2026), judged again by the lap's own
// rules over the replay's places, ten a second: from the line, every sector of the oval in turn, nothing that cancels
// a lap on the page (too long off the track, a short cut, the wrong way, off the velodrome), over the line again at
// the end, and the penalty seconds counted again (every measure EASE metres in the car's favour, so an honest lap is
// never charged more than the page charged it).
import { newLap, judgeStep, crossed, lapDone, toUV, FIN_U, FIN_V0, FIN_V1 } from '../src/race/velorules.js';

export const EASE = 0.4;
const HOP = 12;                  // m between two places: a jump (the page cancels a lap on any)

// xs, zs: the lap's places 0.1 s apart from the line to the line; pen: the penalty seconds its time carries.
// '' when it holds, else what is wrong with it.
export function veloCheck(xs, zs, pen = 0) {
  const n = xs.length;
  if (n < 20) return 'too short';
  const [u0, v0] = toUV(xs[0], zs[0]);
  if (Math.abs(u0 - FIN_U) > 1.5 || v0 < FIN_V0 - 3 || v0 > FIN_V1 + 4) return 'not from the line';
  const st = newLap(EASE);
  for (let i = 1; i < n; i++) {
    if (Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > HOP) return 'a jump';
    // (the line crossed again before the oval was driven: the page starts the lap there again)
    if (i > 1 && i < n - 1 && crossed(xs[i - 1], zs[i - 1], xs[i], zs[i], EASE) >= 0 && !lapDone(st)) return 'over the line early';
    const ev = judgeStep(st, xs[i], zs[i], 0.1);
    if (ev?.cancel) return `the lap ends at ${(i / 10).toFixed(1)} s: ${ev.cancel.toLowerCase()}`;
  }
  const [un] = toUV(xs[n - 1], zs[n - 1]);
  if (Math.abs(un - FIN_U) > 1.5) return 'not over the line';
  if (!lapDone(st)) return 'not round the oval';
  if (st.pen > pen) return `penalties: the drive has ${st.pen} s of them, its time ${pen}`;
  return '';
}
