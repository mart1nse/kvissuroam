// Riga's online races are on the Biķernieki rallycross (Martin, 27 Dec 2026: "also shift the race part of bikernieki to this smaller
// track"): the course as a race follows it, on the page (racemode.js, grid.js) and on the server (worker/follow.js). The timed lap has a point
// a metre and two borders (rxrules.js); a race wants what the circuits have, a point every 2 m and a half width, so it is made of the same
// file here: the middle between the borders, and half the way across.
// A race is one lap of it (Martin, 30 Dec 2026: "make RX race in riga 1 lap"; three until then). Any number works here: the page and the server both read it.
import RX from './bikrx.json';

export const BIKRX_LAPS = 1;
export const BIKRX_LAP = (() => {
  const pts = [], hw = [];
  for (let i = 0; i < RX.pts.length; i += 2) {
    const l = RX.L[i], r = RX.R[i];
    pts.push([(l[0] + r[0]) / 2, (l[1] + r[1]) / 2]);
    hw.push(Math.hypot(l[0] - r[0], l[1] - r[1]) / 2);
  }
  let length = 0;
  for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length]; length += Math.hypot(b[0] - a[0], b[1] - a[1]); }
  return { name: 'Bikernieki RX', pts, hw, length, checkpoints: RX.checkpoints.map((c) => c >> 1), spawn: RX.spawn >> 1 };
})();
