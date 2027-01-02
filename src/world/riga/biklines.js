// What is painted on the Biķernieki lap's tarmac and what the years left in it (src/world/riga/bikernieki.js): the white line along both
// borders, the grid's boxes in two staggered rows, the start line, the chequered band, hatched and yellow lines where the plan has them, narrow
// repairs and sealed cuts (cracks and tyre marks lie with the worn line, tools/riga/bikernieki/line.py). Read off the air photo laid out straight along the lap, street photographs and his two videos.
import { jobs } from '../../jobs.js';
import { flatPaint } from '../tln/culture.js';
import { at, border, half, LEN } from './biktrack.js';
import PLAN from './bikernieki-plan.json';

const WHITE = 0xdcdad4, WORN = 0xbdbab5, DARK = 0x46454a, YELLOW = 0xc9a84a, PALE = 0x9c9890;
const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);

export function* lines(group, h, { phone = false } = {}) {
  const paint = flatPaint(h, 0.012), rnd = rndOf(1966);
  // ---- a strip along flat points [m, q, m, q ...], a metre and a half a piece, in the lap's own bend. A long line that leads away from the lap
  // (an old loop's edge, a road that joins) is evened: read off a photo it wanders by some 10 cm, which seen along it is a zigzag
  const strip = (flat, wide, hexOf, step = 1.5) => {
    const X = [], Z = [];
    let far = 0;
    for (let i = 0; i + 3 < flat.length; i += 2) {
      const m0 = flat[i], q0 = flat[i + 1], m1 = flat[i + 2], q1 = flat[i + 3], n = Math.max(1, Math.ceil(Math.sqrt((m1 - m0) ** 2 + (q1 - q0) ** 2) / step));
      for (let k = i ? 1 : 0; k <= n; k++) { const c = at(m0 + ((m1 - m0) * k) / n, q0 + ((q1 - q0) * k) / n); X.push(c[0]); Z.push(c[1]); }
      far = Math.max(far, Math.abs(q0));
    }
    // (there and a little back again, so a bend keeps its size)
    if (far > 12 && flat.length > 14) for (let r = 0; r < 48; r++) for (const V of [X, Z]) { let was = V[0]; const w = r % 2 ? -0.26 : 0.25; for (let k = 1; k + 1 < V.length; k++) { const v = V[k]; V[k] = v + w * (was + V[k + 1] - 2 * v); was = v; } }
    for (let k = 1; k < X.length; k++) {
      const dx = X[k] - X[k - 1], dz = Z[k] - Z[k - 1], l = Math.sqrt(dx * dx + dz * dz), hex = l > 1e-4 ? hexOf() : 0;
      if (hex) { const nx = (-dz / l) * wide / 2, nz = (dx / l) * wide / 2; paint.quad([X[k - 1] - nx, Z[k - 1] - nz], [X[k] - nx, Z[k] - nz], [X[k] + nx, Z[k] + nz], [X[k - 1] + nx, Z[k - 1] + nz], hex, 1); }
    }
  };
  // ---- a crack somebody poured tar into: it wanders as a crack does, thick here and thin there, its corners round, the tar worn pale and dull in places
  const tarOf = [0x58575d, 0x5f5e64, 0x67656b, 0x6f6d73];
  const seal = (given, wide) => {
    let flat = given;
    for (let r = 0; r < 2; r++) {
      const F = [flat[0], flat[1]], e = flat.length;
      for (let i = 0; i + 3 < e; i += 2) { const a = i ? 0.25 : 0, b = i + 5 < e ? 0.75 : 1; if (i) F.push(flat[i] + (flat[i + 2] - flat[i]) * a, flat[i + 1] + (flat[i + 3] - flat[i + 1]) * a); F.push(flat[i] + (flat[i + 2] - flat[i]) * b, flat[i + 1] + (flat[i + 3] - flat[i + 1]) * b); }
      flat = F;
    }
    let l = null, way = 0, w = wide * 0.35, t = 1.5;
    for (let i = 0; i + 3 < flat.length; i += 2) {
      const m0 = flat[i], q0 = flat[i + 1], dm = flat[i + 2] - m0, dq = flat[i + 3] - q0, long = Math.sqrt(dm * dm + dq * dq) || 1, n = Math.max(1, Math.round(long / 0.22));
      for (let k = i ? 1 : 0; k <= n; k++) {
        way = way * 0.8 + (rnd() - 0.5) * 0.07; w += (wide * (0.2 + rnd() * 0.4) - w) * 0.4; t = Math.max(0, Math.min(3, t + (rnd() - 0.5) * 1.6));
        const m = m0 + (dm * k) / n - (dq / long) * way, q = q0 + (dq * k) / n + (dm / long) * way;
        const c = at(m, q), a = at(m + (dq / long) * w, q - (dm / long) * w), b = at(m - (dq / long) * w, q + (dm / long) * w);
        if (l) { paint.quad(l[0], a, c, l[1], tarOf[Math.round(t)], 1); paint.quad(l[1], c, b, l[2], tarOf[Math.min(3, Math.round(t + rnd()))], 1); }
        l = [a, c, b];
      }
    }
  };
  // ---- the borders' white line, its outer side the border: worn away in places; none, or a thin rest of one, on some stretches
  const NONE = { 1: [[2862, 2890], [3443, 3506.5]], '-1': [[1834, 1865.5], [2882, 2924], [3138, 3162]] }, THIN = { 1: [[2890, 2931]], '-1': [] }, inn = (list, m) => { for (const r of list) if (m >= r[0] && m < r[1]) return true; return false; };
  for (const side of [1, -1]) {
    let bad = 0;
    for (let m = 0; m < LEN; m += 2) {
      if (rnd() < 0.05) bad = 1 + Math.floor(rnd() * 3);
      const gone = bad-- > 0;
      if (inn(NONE[side], m)) continue;
      const thin = inn(THIN[side], m), w = thin ? -0.06 : -0.12;
      if ((gone || thin) && rnd() < (thin ? 0.2 : 0.3)) continue;
      const a = border(m, side, w), b = border(m + 2, side, w), c = border(m + 2, side, 0), d = border(m, side, 0);
      paint.quad(a, b, c, d, gone || thin ? WORN : WHITE, 1);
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
    const mend = look === 'pale' ? PALE : 0;                       // (a narrow repair: whole from end to end)
    if (look === 'tar') { seal(flat, wide); continue; }
    if (mend) { strip(flat, wide, () => mend); continue; }
    const hex = look === 'yellow' ? YELLOW : WHITE;
    strip(flat, wide, () => (rnd() < 0.08 ? 0 : rnd() < 0.2 ? (look === 'yellow' ? hex : WORN) : hex));
    if (jobs.late()) yield;
  }
  const m = paint.mesh();
  m.name = 'bikernieki lines'; m.userData.within = phone ? 140 : 340;
  for (const o of [m, m.userData.thin]) if (o) o.userData.ahead = true;             // (its lists go to the card as the warmer lets it in, not in the drawing that first shows them)
  group.add(m);
}
