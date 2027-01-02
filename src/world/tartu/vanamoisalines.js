// What is painted on the Vanamõisa ringrada's tarmac and what the years left in it (src/world/tartu/vanamoisa.js), a stretch of the lap at a time: the white
// line along both edges all the way round and the seams filled with tar, both as the film of the race of 1959 shows them, and START-FINIŠ where that
// day's programme has it, on the straight after Linna kurv.
import { jobs } from '../../jobs.js';
import { flatPaint } from '../tln/culture.js';
import { at, border, HW, N } from './vanamoisatrack.js';

const WHITE = 0xdcdad2, WORN = 0xb9b7b1, TAR = 0x54524f;
// (the same wherever the stretches are cut and whichever comes first: a number out of the metre itself)
const any = (m, k) => { const s = Math.sin(m * 12.9898 + k * 78.233) * 43758.5453; return s - Math.floor(s); };

export function* laneLines(group, h, from, to, { phone = false } = {}) {
  const paint = flatPaint(h, 0.012);
  // (two metres a piece; the brush's hand is not steady, and lorries have taken a piece of it here and there)
  for (const side of [1, -1]) {
    for (let m = from; m < to; m += 2) {
      const e = Math.min(to, m + 2), gone = any(m, side) < 0.16;
      if (gone && any(m, side + 5) < 0.3) continue;
      const a = border(m, side, -0.3), b = border(e, side, -0.3), c = border(e, side, -0.17), d = border(m, side, -0.17);
      paint.quad(a, b, c, d, gone ? WORN : WHITE, 1);
    }
    if (jobs.late()) yield;
  }
  if (from === 0) {
    const w = HW[0], across = (m, wide) => { for (let o = -w; o < w - 0.01; o += w / 4) paint.quad(at(m, o), at(m, o + w / 4), at(m + wide, o + w / 4), at(m + wide, o), WHITE, 1); };
    across(-0.2, 0.4);
  }
  if (!phone) {
    const run = (pts, wide) => {
      for (let k = 0; k + 1 < pts.length; k++) {
        const p = pts[k], q = pts[k + 1], l = Math.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) || 1, w = wide * (0.5 + 0.7 * any(p[0], 3)) / 2, nx = -(q[1] - p[1]) / l * w, nz = (q[0] - p[0]) / l * w;
        paint.quad([p[0] + nx, p[1] + nz], [q[0] + nx, q[1] + nz], [q[0] - nx, q[1] - nz], [p[0] - nx, p[1] - nz], TAR, 1);
      }
    };
    // seams right across every ten to forty metres, and a long crack that wanders near the middle now and then
    for (let m = from + Math.floor(any(from, 1) * 20); m < to; m += 11 + Math.floor(any(m, 2) * 30)) {
      const w = HW[m % N] - 0.1, pts = [], skew = (any(m, 4) - 0.5) * 1.6, far = any(m, 6) < 0.3 ? 0.1 : 1;
      for (let k = 0; k <= 8; k++) { const o = -w + 2 * w * k / 8; if (k / 8 > far && far < 1 && k > 4) break; const p = at(m + skew * k / 8 + (k && k < 8 ? (any(m, 10 + k) - 0.5) * 0.22 : 0), o); pts.push([p[0], p[1]]); }
      run(pts, 0.04);
      if (any(m, 7) < 0.4) {
        const c = [], off = (any(m, 8) - 0.5) * w;
        let wob = 0;
        for (let s = 0; s <= 14 + any(m, 9) * 16; s += 1.5) { wob = wob * 0.8 + (any(m + s, 12) - 0.5) * 0.25; const p = at(m + s, off + wob); c.push([p[0], p[1]]); }
        run(c, 0.03);
      }
      if (jobs.late()) yield;
    }
  }
  const m = paint.mesh();
  m.name = 'vanamõisa lines'; m.userData.within = phone ? 110 : 300;
  group.add(m);
}
