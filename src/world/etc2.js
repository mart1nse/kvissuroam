// ETC2 packing of an RGBA picture, for the painted house fronts on a phone's graphics card (src/world/packfront.js; it
// runs in src/world/packfront.worker.js; Martin, 23 Dec 2026, of ten ideas for Pärnu: "Do 1 2 3 4 5 6 7 8 10"). A phone's
// card knows no BC1 (src/world/bc1.js), but every one that has WebGL2 reads ETC2: eight bytes for each block of 4 x 4
// pixels as well, an eighth of what the picture took as a canvas.
//
// Two of the format's ways of a block are made here. The old one (ETC1): the block in two halves, side by side or one
// over the other, each a colour of its own and one step of four lighter or darker for every pixel, which is what boards,
// bricks and window frames want. And the plane: three colours at the block's corners and an even slope between them, for
// smooth plaster and glass, where the halves' colours would show in steps.
//
// The colours have five or six bits, a step of 4 to 8 in 255, and a smooth wall's blocks all round the same way over a
// metre and then the other way: pink and blue patches on grey plaster. So what a block's mean colour misses goes on to its
// neighbours (the way a picture is dithered), and over some ten pixels the wall has its own colour again.

const STEPS = [[2, 8], [5, 17], [9, 29], [13, 42], [18, 60], [24, 80], [33, 106], [47, 183]];
const SMALL = new Float64Array(STEPS.map((s) => s[0])), LARGE = new Float64Array(STEPS.map((s) => s[1])), HALF = new Float64Array(STEPS.map((s) => (s[0] + s[1]) / 2));
const WR = 0.3, WG = 0.59, WB = 0.11;                 // how much an error in each colour shows (bc1.js has the same)

const P = new Float64Array(48);                       // the block's pixels, column by column (the format's own order)
const SIDE = [new Uint8Array(16), new Uint8Array(16)];  // which half a pixel is in: [side by side, one over the other]
for (let k = 0; k < 16; k++) { SIDE[0][k] = k >> 3; SIDE[1][k] = (k & 3) >> 1; }
const clamp = (v, m) => (v < 0 ? 0 : v > m ? m : v);
const S = new Float64Array(8);

// the best table for the half `h` of the way `sides` round the colour (r, g, b), and the error with it
const got = { t: 0, e: 0 };
function table(sides, h, r, g, b) {
  let base = 0, n = 0;
  for (let k = 0; k < 16; k++) {
    if (sides[k] !== h) continue;
    const dr = P[k * 3] - r, dg = P[k * 3 + 1] - g, db = P[k * 3 + 2] - b, s = dr * WR + dg * WG + db * WB;
    base += dr * dr * WR + dg * dg * WG + db * db * WB - s * s;     // (what no step of light and dark can mend)
    S[n++] = s < 0 ? -s : s;
  }
  let best = Infinity, bt = 0;
  for (let t = 0; t < 8; t++) {
    const lo = SMALL[t], hi = LARGE[t], mid = HALF[t];
    let e = 0;
    for (let i = 0; i < 8; i++) { const d = S[i] - (S[i] < mid ? lo : hi); e += d * d; }
    if (e < best) { best = e; bt = t; }
  }
  got.t = bt; got.e = best + base;
}

// one way of halving the block: the two colours, the tables and the error, into `W`
const way = () => ({ e: Infinity, flip: 0, diff: 0, c: new Int32Array(6), t: new Int32Array(2), rgb: new Float64Array(6) });
const A = new Float64Array(6);
function halves(flip, W) {
  const sides = SIDE[flip];
  A.fill(0);
  for (let k = 0; k < 16; k++) { const o = sides[k] * 3; A[o] += P[k * 3]; A[o + 1] += P[k * 3 + 1]; A[o + 2] += P[k * 3 + 2]; }
  for (let i = 0; i < 6; i++) A[i] /= 8;
  W.e = Infinity;
  for (let pass = 0; pass < 2; pass++) {
    // the two colours five bits each where they are near one another, four each where not
    let diff = 1;
    for (let i = 0; i < 6; i++) Q[i] = clamp(Math.round(A[i] * 31 / 255), 31);
    for (let i = 0; i < 3; i++) { const d = Q[i + 3] - Q[i]; if (d < -4 || d > 3) diff = 0; }
    if (!diff) for (let i = 0; i < 6; i++) Q[i] = clamp(Math.round(A[i] * 15 / 255), 15);
    for (let i = 0; i < 6; i++) V[i] = diff ? (Q[i] << 3) | (Q[i] >> 2) : (Q[i] << 4) | Q[i];
    table(sides, 0, V[0], V[1], V[2]); const t0 = got.t, e0 = got.e;
    table(sides, 1, V[3], V[4], V[5]); const t1 = got.t, e = e0 + got.e;
    if (e < W.e) { W.e = e; W.flip = flip; W.diff = diff; W.t[0] = t0; W.t[1] = t1; for (let i = 0; i < 6; i++) { W.c[i] = Q[i]; W.rgb[i] = V[i]; } }
    if (pass) break;
    // the colours once more, now that each pixel's step is known
    A.fill(0);
    for (let k = 0; k < 16; k++) {
      const o = sides[k] * 3, t = sides[k] ? t1 : t0, s = (P[k * 3] - V[o]) * WR + (P[k * 3 + 1] - V[o + 1]) * WG + (P[k * 3 + 2] - V[o + 2]) * WB;
      const m = (s < 0 ? -1 : 1) * ((s < 0 ? -s : s) < HALF[t] ? SMALL[t] : LARGE[t]);
      A[o] += P[k * 3] - m; A[o + 1] += P[k * 3 + 1] - m; A[o + 2] += P[k * 3 + 2] - m;
    }
    for (let i = 0; i < 6; i++) A[i] = clamp(A[i] / 8, 255);
  }
}
const Q = new Int32Array(6), V = new Float64Array(6);
const W0 = way(), W1 = way();

function writeHalves(W, out, o) {
  const c = W.c, sides = SIDE[W.flip];
  for (let i = 0; i < 3; i++) out[o + i] = W.diff ? (c[i] << 3) | ((c[i + 3] - c[i]) & 7) : (c[i] << 4) | c[i + 3];
  out[o + 3] = (W.t[0] << 5) | (W.t[1] << 2) | (W.diff << 1) | W.flip;
  let hi = 0, lo = 0;
  for (let k = 0; k < 16; k++) {
    const h = sides[k] * 3, t = W.t[sides[k]], s = (P[k * 3] - W.rgb[h]) * WR + (P[k * 3 + 1] - W.rgb[h + 1]) * WG + (P[k * 3 + 2] - W.rgb[h + 2]) * WB;
    if (s < 0) hi |= 1 << k;
    if ((s < 0 ? -s : s) >= HALF[t]) lo |= 1 << k;
  }
  out[o + 4] = hi >> 8; out[o + 5] = hi & 255; out[o + 6] = lo >> 8; out[o + 7] = lo & 255;
}

// The plane: the colour at the block's first pixel, four pixels along and four down, by least squares (the weights of a
// 4 x 4 block are the same for every block), six, seven and six bits each
const O = new Int32Array(9), F = new Float64Array(9);   // (first, along, down) of each colour, in bits and as the card has them
const six = (v) => (v << 2) | (v >> 4), seven = (v) => (v << 1) | (v >> 6);
function plane() {
  let e = 0;
  for (let c = 0; c < 3; c++) {
    let m = 0, sx = 0, sy = 0;
    for (let k = 0; k < 16; k++) { const v = P[k * 3 + c]; m += v; sx += v * ((k >> 2) - 1.5); sy += v * ((k & 3) - 1.5); }
    m /= 16; sx /= 20; sy /= 20;
    const o = m - 1.5 * sx - 1.5 * sy, g = c === 1, top = g ? 127 : 63;
    O[c] = clamp(Math.round(o * top / 255), top); O[3 + c] = clamp(Math.round((o + 4 * sx) * top / 255), top); O[6 + c] = clamp(Math.round((o + 4 * sy) * top / 255), top);
    for (let i = 0; i < 9; i += 3) F[i + c] = g ? seven(O[i + c]) : six(O[i + c]);
    const w = c === 0 ? WR : g ? WG : WB;
    for (let k = 0; k < 16; k++) {
      const x = k >> 2, y = k & 3, v = clamp((x * (F[3 + c] - F[c]) + y * (F[6 + c] - F[c]) + 4 * F[c] + 2) >> 2, 255), d = P[k * 3 + c] - v;
      e += d * d * w;
    }
  }
  return e;
}
const signed = (v) => (v & 4 ? v - 8 : v);
function writePlane(out, o) {
  const [ro, go, bo, rh, gh, bh, rv, gv, bv] = O;
  // (the spare bits are set so that the first two colours read as an ordinary block and the third runs over its range:
  // that is how the format tells a plane)
  let b0 = (ro << 1) | (go >> 6), b1 = ((go & 63) << 1) | (bo >> 5);
  const over = (b) => { const v = (b >> 3) + signed(b & 7); return v < 0 || v > 31; };
  if (over(b0)) b0 |= 128;
  if (over(b1)) b1 |= 128;
  const p = (bo >> 3) & 3, q = (bo >> 1) & 3;
  out[o] = b0; out[o + 1] = b1;
  out[o + 2] = p + q >= 4 ? 0xe0 | (p << 3) | q : (p << 3) | 4 | q;
  out[o + 3] = ((bo & 1) << 7) | ((rh >> 1) << 2) | 2 | (rh & 1);
  out[o + 4] = (gh << 1) | (bh >> 5);
  out[o + 5] = ((bh & 31) << 3) | (rv >> 3);
  out[o + 6] = ((rv & 7) << 5) | (gv >> 2);
  out[o + 7] = ((gv & 3) << 6) | bv;
}

// what the block as it was written shows, all its pixels together, a colour each (into `T`)
const T = new Float64Array(3);
function shownPlane() { for (let c = 0; c < 3; c++) T[c] = 16 * F[c] + 6 * (F[3 + c] - F[c]) + 6 * (F[6 + c] - F[c]); }
function shownHalves(W) {
  const sides = SIDE[W.flip];
  T.fill(0);
  for (let k = 0; k < 16; k++) {
    const h = sides[k] * 3, t = W.t[sides[k]], s = (P[k * 3] - W.rgb[h]) * WR + (P[k * 3 + 1] - W.rgb[h + 1]) * WG + (P[k * 3 + 2] - W.rgb[h + 2]) * WB;
    const m = (s < 0 ? -1 : 1) * ((s < 0 ? -s : s) >= HALF[t] ? LARGE[t] : SMALL[t]);
    T[0] += clamp(W.rgb[h] + m, 255); T[1] += clamp(W.rgb[h + 1] + m, 255); T[2] += clamp(W.rgb[h + 2] + m, 255);
  }
}

// ETC2 blocks of a picture whose sides are multiples of 4
const MISS = 6;                                       // (no more than this is handed on: past it the block is an edge)
export function etc2(px, w, h) {
  const out = new Uint8Array((w / 4) * (h / 4) * 8);
  // what the row's blocks have been handed, and what the next row's have so far (a block of room at either end)
  let row = new Float64Array((w / 4 + 2) * 3), next = new Float64Array(row.length);
  let o = 0;
  for (let by = 0; by < h; by += 4) {
    for (let bx = 0, j = 3; bx < w; bx += 4, j += 3, o += 8) {
      const r = row[j], g = row[j + 1], b = row[j + 2];
      let mr = 0, mg = 0, mb = 0;
      for (let k = 0; k < 16; k++) {
        const s = ((by + (k & 3)) * w + bx + (k >> 2)) * 4;
        mr += P[k * 3] = clamp(px[s] + r, 255); mg += P[k * 3 + 1] = clamp(px[s + 1] + g, 255); mb += P[k * 3 + 2] = clamp(px[s + 2] + b, 255);
      }
      halves(0, W0); halves(1, W1);
      const W = W0.e <= W1.e ? W0 : W1;
      if (W.e > 0 && plane() < W.e) { writePlane(out, o); shownPlane(); } else { writeHalves(W, out, o); shownHalves(W); }
      for (let c = 0; c < 3; c++) {
        const miss = ((c === 0 ? mr : c === 1 ? mg : mb) - T[c]) / 16, d = miss > MISS ? MISS : miss < -MISS ? -MISS : miss;
        row[j + 3 + c] += d * 0.4375; next[j - 3 + c] += d * 0.1875; next[j + c] += d * 0.3125; next[j + 3 + c] += d * 0.0625;
      }
    }
    const t = row; row = next; next = t; next.fill(0);
  }
  return out;
}

// (for tests: the picture the card makes of such blocks)
export function unetc2(d, w, h) {
  const px = new Uint8Array(w * h * 4).fill(255), c = new Int32Array(6);
  let o = 0;
  for (let by = 0; by < h; by += 4) for (let bx = 0; bx < w; bx += 4, o += 8) {
    const diff = d[o + 3] & 2, flip = d[o + 3] & 1;
    let bad = -1;
    for (let i = 0; i < 3; i++) {
      const b = d[o + i];
      if (diff) { const a = b >> 3, e = a + signed(b & 7); if (e < 0 || e > 31) { bad = i; break; } c[i] = (a << 3) | (a >> 2); c[i + 3] = (e << 3) | (e >> 2); }
      else { const a = b >> 4, e = b & 15; c[i] = (a << 4) | a; c[i + 3] = (e << 4) | e; }
    }
    if (bad >= 0 && bad < 2) throw new Error('a block of a kind this file does not make');
    if (bad === 2) {
      const [b0, b1, b2, b3, b4, b5, b6, b7] = d.subarray(o, o + 8);
      const ro = (b0 >> 1) & 63, go = ((b0 & 1) << 6) | ((b1 >> 1) & 63), bo = ((b1 & 1) << 5) | (((b2 >> 3) & 3) << 3) | ((b2 & 3) << 1) | (b3 >> 7);
      const rh = (((b3 >> 2) & 31) << 1) | (b3 & 1), gh = b4 >> 1, bh = ((b4 & 1) << 5) | (b5 >> 3), rv = ((b5 & 7) << 3) | (b6 >> 5), gv = ((b6 & 31) << 2) | (b7 >> 6), bv = b7 & 63;
      const f = [six(ro), seven(go), six(bo), six(rh), seven(gh), six(bh), six(rv), seven(gv), six(bv)];
      for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) for (let i = 0; i < 3; i++) px[((by + y) * w + bx + x) * 4 + i] = clamp((x * (f[3 + i] - f[i]) + y * (f[6 + i] - f[i]) + 4 * f[i] + 2) >> 2, 255);
      continue;
    }
    const hi = (d[o + 4] << 8) | d[o + 5], lo = (d[o + 6] << 8) | d[o + 7];
    for (let k = 0; k < 16; k++) {
      const half = SIDE[flip][k], t = half ? (d[o + 3] >> 2) & 7 : d[o + 3] >> 5, m = STEPS[t][(lo >> k) & 1] * ((hi >> k) & 1 ? -1 : 1), s = ((by + (k & 3)) * w + bx + (k >> 2)) * 4;
      for (let i = 0; i < 3; i++) px[s + i] = clamp(c[half * 3 + i] + m, 255);
    }
  }
  return px;
}
