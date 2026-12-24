// What is painted on the Biķernieki lap's tarmac and what the years left in it (src/world/riga/bikernieki.js): the white line along both
// borders, the grid's boxes in two staggered rows, the start line, the chequered band, hatched and yellow lines where the plan has them, sealed
// cracks and tyre marks. Read off the air photo laid out straight along the lap, street photographs and his two videos.
import { jobs } from '../../jobs.js';
import { flatPaint } from '../tln/culture.js';
import { at, border, half, LEN } from './biktrack.js';
import PLAN from './bikernieki-plan.json';

const WHITE = 0xdcdad4, WORN = 0xbdbab5, DARK = 0x46454a, YELLOW = 0xc9a84a, TAR = 0x4c4b50, RUBBER = 0x403f45;
const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);

export function* lines(group, h, { phone = false } = {}) {
  const paint = flatPaint(h, 0.012), rnd = rndOf(1966);
  // ---- a strip along flat points [m, q, m, q ...], a metre and a half a piece, in the lap's own bend
  const strip = (flat, wide, hexOf, step = 1.5) => {
    let p = null;
    for (let i = 0; i + 3 < flat.length; i += 2) {
      const m0 = flat[i], q0 = flat[i + 1], m1 = flat[i + 2], q1 = flat[i + 3], n = Math.max(1, Math.ceil(Math.sqrt((m1 - m0) ** 2 + (q1 - q0) ** 2) / step));
      for (let k = i ? 1 : 0; k <= n; k++) {
        const c = at(m0 + ((m1 - m0) * k) / n, q0 + ((q1 - q0) * k) / n);
        if (p) {
          const dx = c[0] - p[0], dz = c[1] - p[1], l = Math.sqrt(dx * dx + dz * dz), hex = l > 1e-4 ? hexOf() : 0;
          if (hex) { const nx = (-dz / l) * wide / 2, nz = (dx / l) * wide / 2; paint.quad([p[0] - nx, p[1] - nz], [c[0] - nx, c[1] - nz], [c[0] + nx, c[1] + nz], [p[0] + nx, p[1] + nz], hex, 1); }
        }
        p = c;
      }
    }
  };
  // ---- the borders' white line, its outer side the border: worn away in places
  for (const side of [1, -1]) {
    let bad = 0;
    for (let m = 0; m < LEN; m += 2) {
      if (rnd() < 0.05) bad = 1 + Math.floor(rnd() * 3);
      const gone = bad-- > 0;
      if (gone && rnd() < 0.3) continue;
      const a = border(m, side, -0.12), b = border(m + 2, side, -0.12), c = border(m + 2, side, 0), d = border(m, side, 0);
      paint.quad(a, b, c, d, gone ? WORN : WHITE, 1);
      if (jobs.late()) yield;
    }
  }
  yield;
  // ---- the start line under the beam (the grid's boxes are the plan's: the survey has every one that shows)
  { const w = half(0) - 0.1; paint.quad(at(-0.25, -w), at(-0.25, w), at(0.25, w), at(0.25, -w), WHITE, 6); }
  yield;
  // ---- the plan's own
  for (const [look, wide, flat] of PLAN.lines) {
    if (look === 'check') {
      // (three rows of squares across the road, five to its width or as many as go)
      const m0 = flat[0], q0 = flat[1], m1 = flat[flat.length - 2], q1 = flat[flat.length - 1], n = Math.max(3, Math.round(Math.abs(q1 - q0) / 0.5)), rows = 3, d = wide / rows;
      for (let r = 0; r < rows; r++) for (let k = 0; k < n; k++) {
        const f = (t, o) => at(m0 + (m1 - m0) * t + (r + o - rows / 2) * d, q0 + (q1 - q0) * t);
        paint.quad(f(k / n, 0), f((k + 1) / n, 0), f((k + 1) / n, 1), f(k / n, 1), (r + k) % 2 ? WHITE : DARK, 1);
      }
      continue;
    }
    const hex = look === 'yellow' ? YELLOW : WHITE;
    strip(flat, wide, () => (rnd() < 0.08 ? 0 : rnd() < 0.2 ? (look === 'yellow' ? hex : WORN) : hex));
    if (jobs.late()) yield;
  }
  // ---- cracks run full of tar, and rubber: two lines a car's width apart that sweep over the stretch
  if (!phone) for (const [m0, m1, q0, q1, look, dark] of PLAN.tarmac) {
    if (look === 'cracks') {
      const n = Math.max(1, Math.round(((m1 - m0) * Math.max(1, Math.abs(q1 - q0))) / 90));
      for (let k = 0; k < n; k++) {
        const len = Math.min(m1 - m0, 8 + rnd() * 26), a = m0 + rnd() * Math.max(0, m1 - m0 - len), q = q0 + (q1 - q0) * (0.1 + 0.8 * rnd()), flat = [];
        let w = 0;
        for (let m = a; m <= a + len; m += 0.8) { w = w * 0.85 + (rnd() - 0.5) * 0.12; flat.push(m, q + w + (m - a) * 0.004 * (k % 3 - 1)); }
        if (flat.length > 3) strip(flat, 0.03 + rnd() * 0.03, () => TAR, 0.8);
        if (rnd() < 0.4) strip([a + len / 2, q, a + len / 2 + (rnd() - 0.5) * 2, q + (rnd() < 0.5 ? -1 : 1) * (0.8 + rnd() * 2)], 0.04, () => TAR, 0.6);
        if (jobs.late()) yield;
      }
    } else if (look === 'tyremarks') {
      const n = Math.max(1, Math.round((m1 - m0) / 22));
      for (let k = 0; k < n; k++) {
        const len = Math.min(m1 - m0, 10 + rnd() * 24), a = m0 + rnd() * Math.max(0, m1 - m0 - len), s = q0 + (q1 - q0) * rnd(), e = s + (q1 - q0) * (rnd() - 0.5) * 0.5;
        for (const o of [-0.75, 0.75]) { const flat = []; for (let t = 0; t <= 1.001; t += 0.1) flat.push(a + len * t, Math.max(Math.min(q0, q1), Math.min(Math.max(q0, q1), s + (e - s) * t * t + o + 0.12 * Math.sin(t * 5 + k)))); strip(flat, 0.17, () => (rnd() < 0.12 ? 0 : RUBBER), 1.2); }
        if (jobs.late()) yield;
      }
      void dark;
    }
  }
  const m = paint.mesh();
  m.name = 'bikernieki lines'; m.userData.within = phone ? 140 : 340; group.add(m);
}
