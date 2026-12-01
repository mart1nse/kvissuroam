// The TV tower terrace's lap and its board (Martin, 1 Dec 2026: "have a 10 place leaderboard up which you can minimize
// when on the terrace"). The terrace (src/world/tln/teletornlift.js) and the rules a lap of it is judged by, shared by
// the page (the lap's replay, src/world/tln/towerlap.js; the panel, towerboard.js) and the server (worker/index.js
// takeTowerLap), so both see the same ring. Plain sums, no imports: the server takes it as it is.

export const TOWER_AT = [2307.2, -940.2];      // the tower's middle (teletornlift.js TOWER)
export const TER_IN = 13, TER_OUT = 21.4;      // the terrace between the storey's glass and the rail
export const TER_Y = 197.01;                   // its floor, metres over the map's zero (the tower's foot 24.31 + 172.7)
export const GAP_ANG = Math.PI * 0.75;         // atan2(z, x) from the tower's middle to the bridge's mouth, where a lap starts
export const GAP_HALF = Math.asin((3 + 0.35) / TER_OUT);   // the gap in the rail there, half of it (teletornlift.js RAIL_GAP)

export const TLAP_TRACK = 'towerlap';
// The least lap time taken. A car does the ring in 9 s (F40, CGT on the outside line) and the Rocket on its fans in
// under 7 s (measured 1 Dec 2026 with the game's own physics); 2.5 s round the inside line (2 pi 13.5 m) would be
// 122 km/h held round a 13.5 m circle, 9 g. Well under anything driven, and the rest of the checks hold the lap.
export const TLAP_MIN = 2500;
export const TLAP_MAX = 120000;                // ms: a lap this long or longer is not sent
export const TLAP_SAMPLES = Math.ceil(TLAP_MAX / 100) + 4;
export const TLAP_TOP = 20;                    // names on the board (one line each, their best)

const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

// Why a lap is not taken ('' when it is), from its replay's places, 10 a second (xs, zs, ys: the car's middle at its
// wheels' bottom, src/net/multiplayer.js poseNow), the lap time (ms) and the car's top speed (km/h). The replay holds the
// sample just before the lap's start (the clock started between samples 0 and 1) to the first after its finish
// (between n-2 and n-1): so the samples turn at least once round the tower, those inside them not quite.
export function towerLapRefused({ ms, top }, xs, zs, ys) {
  const n = xs.length;
  if (!(Number.isFinite(ms) && ms >= TLAP_MIN && ms < TLAP_MAX)) return 'time';
  if (!(n >= 4 && n <= TLAP_SAMPLES && zs.length === n && ys.length === n)) return 'samples';
  // the time against the samples: the lap's clock ran from between the first two to between the last two
  const s = ms / 1000;
  if (s > (n - 1) * 0.1 + 0.12 || s < (n - 3) * 0.1 - 0.12) return 'clock';
  // every sample on the terrace (the one before the start may still be on the bridge into it), at its floor; the
  // rail curves 1.6 m out at each side of a gap in it (teletornlift.js railPieces), and the floor with it
  for (let i = 0; i < n; i++) {
    const r = Math.hypot(xs[i] - TOWER_AT[0], zs[i] - TOWER_AT[1]);
    if (r < TER_IN - 1 || r > TER_OUT + (i === 0 ? 4 : 2.6)) return 'terrace';
    if (Math.abs(ys[i] - TER_Y) > 1.5) return 'height';
  }
  // nothing moves faster than the car goes (with room for a sample's rounding), and never a jump round the ring
  const vmax = (top || 330) / 3.6 * 1.15 + 6;
  const ang = (i) => Math.atan2(zs[i] - TOWER_AT[1], xs[i] - TOWER_AT[0]);
  let turn = 0, inner = 0;
  for (let i = 1; i < n; i++) {
    if (Math.hypot(xs[i] - xs[i - 1], zs[i] - zs[i - 1]) > vmax * 0.1 + 0.5) return 'speed';
    const d = wrap(ang(i) - ang(i - 1));
    if (Math.abs(d) > 0.8) return 'speed';
    turn += d;
    if (i >= 2 && i <= n - 2) inner += d;
  }
  // from the bridge's mouth once round, either way: the start beside the gap in the rail, a whole turn round
  if (Math.min(Math.abs(wrap(ang(0) - GAP_ANG)), Math.abs(wrap(ang(1) - GAP_ANG))) > GAP_HALF + 0.12) return 'start';
  if (Math.abs(turn) < Math.PI * 2 - 0.03 || Math.abs(inner) > Math.PI * 2 + 0.03) return 'lap';
  return '';
}
