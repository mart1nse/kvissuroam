// A lap held to the line its car was seen on (26 Dec 2026; Martin: "do cheating and edge case and innovative approaches checks for ahvenisto
// rallycross, ahvenisto circuit, helsinki thunder track"). A lap could be driven honestly and its drive changed before it was sent: livecheck.js
// asks only that the drive pass within 30 m of where the car was seen, so 15 s of penalties came off a circuit lap by moving its places back over
// the white line, and a rallycross lap that cut 180 m of the course stood with another lap's drive. In the rooms of LINE_ROOMS:
//   - the drive passes by every heading seen to a hand's width, as a drift score's (driftcheck.js: 0.6 m, 0.06 rad, five or 8 in 100 may miss);
//     a lap seen without headings (a page with no connection, the server started again meanwhile) by every place, those being whole metres;
//   - the places seen lie all along the lap, not only at its end (SLOTS: a start told late, with an earlier time on it, left none before);
//   - it takes the time it took: between the first and the last place seen the drive is no quicker than the page's own clock was, less what its
//     game lost to long frames (paceOf). The two marks alone leave 3.5 s, for slow frames and a stalled line, and a drive sent 3.3 s quicker stood;
//   - the seconds of the penalties the car was seen to earn are in its time, whatever its drive says.
// The players' own drives of 23 to 26 Dec (42 of 43 with not one heading off the line, 0.15 m and 0.03 rad at most) are why this may refuse.
import { LIVE_BACK, LIVE_FWD } from './livecheck.js';
import { driftSeen, seenOk, SEEN_MIN } from './driftcheck.js';

export const LINE_ROOMS = new Set(['hameenlinna', 'helsinki', 'riga']);
const PLACE_R = 2.5;                       // m: a seen place is a whole metre each way, and between two of the drive's samples
const PLACE_FREE = 2, PLACE_MISS = 0.1;    // places that may miss: this many, or this share
const SLOT = 10, SLOT_SHARE = 0.6;         // s: of the lap's stretches this long, the share the car must have been seen in

const PACE_R = 0.6, PACE_FREE = 350;       // m round a seen place that the drive's time there is looked for; ms it may be quicker by (honest ones: some 20)

// each position a page sends on a lap: tr.net is the ms its own clock has gone on since the first, less what its game lost to long frames
export function paceOf(tr, stamp, lost) {
  if (!Number.isFinite(stamp) || !Number.isFinite(lost)) return;
  const on = (a, b) => (((a - b) % 60000) + 60000) % 60000, d = tr.net == null ? 0 : on(stamp, tr.stamp);
  if (d > 50000) return;                   // (an older one, come late)
  tr.net = (tr.net || 0) + d - (tr.net == null ? 0 : on(lost, tr.lost));
  tr.stamp = stamp; tr.lost = lost;
}
// ms by which the drive is quicker, from the first to the last heading seen on it, than it was driven (net: tr.net at each heading; none: 0)
export function quicker(ys, net, drive, step = 0.1) {
  if (net.length * 4 !== ys.length || !net.every(Number.isFinite)) return 0;
  // the drive's time at a seen place: the earliest or the latest within PACE_R of it, whichever is in its favour
  const last = drive.xs.length - 1, at = (i, dir) => {
    const t = ys[4 * i] / 10, x = ys[4 * i + 1] / 10, z = ys[4 * i + 2] / 10, a = Math.max(1, Math.floor((t - LIVE_BACK) / step)), b = Math.min(last, Math.ceil((t + LIVE_FWD) / step));
    for (let j = dir > 0 ? a : b; j >= a && j <= b; j += dir) {
      const ax = drive.xs[j - 1], az = drive.zs[j - 1], ex = drive.xs[j] - ax, ez = drive.zs[j] - az, l2 = ex * ex + ez * ez;
      const u = l2 > 0 ? Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l2)) : 0;
      if (Math.hypot(ax + ex * u - x, az + ez * u - z) <= PACE_R) return (j - 1 + u) * step * 1000;
    }
    return NaN;
  };
  let i = 0, j = net.length - 1, a = NaN, b = NaN;
  while (i < j && Number.isNaN(a = at(i, 1))) i++;
  while (j > i && Number.isNaN(b = at(j, -1))) j--;
  return j > i ? net[j] - net[i] - (b - a) : 0;
}

const parsed = (s) => { try { const l = JSON.parse(s || '[]'); return Array.isArray(l) ? l : []; } catch { return []; } };
const near = (x, z, ax, az, bx, bz) => {
  const ex = bx - ax, ez = bz - az, l2 = ex * ex + ez * ez, u = l2 > 0 ? Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l2)) : 0;
  return Math.hypot(ax + ex * u - x, az + ez * u - z);
};

// row: the lap as the server saw it (lapseen: took, trail, yaws); drive: { xs, zs, yaws } 0.1 s apart; penSeen(xs, zs, yaws): the seconds
// of penalty those places earn; pen: what the lap's time carries. '' when it holds, else what is wrong
export function heldToLine(row, drive, penSeen, pen, step = 0.1) {
  const pts = parsed(row.trail), ys = parsed(row.yaws), slots = new Set(), all = Math.max(1, Math.floor(row.took / 1000 / SLOT));
  for (let i = 0; i + 2 < pts.length; i += 3) if (pts[i] >= 0 && pts[i] * 100 <= row.took) slots.add(Math.min(all - 1, Math.floor(pts[i] / 10 / SLOT)));
  if (slots.size < SLOT_SHARE * all) return `line: the car was seen in ${slots.size} of the lap's ${all} stretches of ${SLOT} s`;
  const c = driftSeen(ys, drive.xs, drive.zs, drive.yaws, row.took, step);
  if (c.n >= SEEN_MIN) {
    if (!seenOk(c)) return `line: ${c.miss} of the ${c.n} places the car was seen at are off its drive's line`;
    const q = quicker(ys, parsed(row.pace), drive, step);
    if (q > PACE_FREE) return `line: ${Math.round(q)} ms quicker than it was driven`;
    const xs = [], zs = [], yaws = [];
    for (let i = 0; i + 3 < ys.length; i += 4) if (ys[i] >= 0 && ys[i] * 100 <= row.took) { xs.push(ys[i + 1] / 10); zs.push(ys[i + 2] / 10); yaws.push(ys[i + 3] / 1000); }
    const s = penSeen(xs, zs, yaws);
    return s > pen ? `line: the car was seen earning ${s} s of penalties, its time has ${pen}` : '';
  }
  let n = 0, miss = 0;
  const last = drive.xs.length - 1;
  for (let i = 0; i + 2 < pts.length; i += 3) {
    const t = pts[i] / 10;
    if (!(t >= 0) || t * 1000 > row.took) continue;
    n++;
    let d = Infinity;
    for (let j = Math.max(1, Math.floor((t - LIVE_BACK) / step)), e = Math.min(last, Math.ceil((t + LIVE_FWD) / step)); j <= e && d > PLACE_R; j++) d = near(pts[i + 1], pts[i + 2], drive.xs[j - 1], drive.zs[j - 1], drive.xs[j], drive.zs[j]);
    if (d > PLACE_R) miss++;
  }
  return miss > Math.max(PLACE_FREE, PLACE_MISS * n) ? `line: ${miss} of the ${n} places the car was seen at are off its drive's line` : '';
}
