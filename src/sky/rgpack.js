// Packs a picture of two figures a pixel (a cloud's cover and the light on it: 0 to 255 each) for the graphics card, with its
// smaller copies: BC5 for a computer's card, EAC RG11 for a phone's. Both keep each figure by itself in blocks of 4 x 4, eight
// bytes a figure: two ends (or a middle and a step) of eight bits and eight levels between, so a soft slope of light stays a
// slope, where a colour picture's packing (src/world/bc1.js) would have to lay unlike figures on one line. A quarter of what the
// picture takes unpacked. It runs in the sky's worker (skypics.worker.js).

// each level half the one before, down to a block; `a` and `b` are the two figures (Uint8Array, w x h)
export function smaller(v, w, h) {
  const nw = w >> 1, nh = h >> 1, out = new Uint8Array(nw * nh);
  for (let y = 0; y < nh; y++) {
    const r = 2 * y * w, o = y * nw;
    for (let x = 0; x < nw; x++) { const i = r + 2 * x; out[o + x] = (v[i] + v[i + 1] + v[i + w] + v[i + w + 1] + 2) >> 2; }
  }
  return out;
}

const B = new Int32Array(16);
function gather(v, w, x, y) { for (let j = 0, k = 0; j < 4; j++) { const r = (y + j) * w + x; B[k++] = v[r]; B[k++] = v[r + 1]; B[k++] = v[r + 2]; B[k++] = v[r + 3]; } }

// BC4: the two ends, and three bits a pixel for which of the eight levels between them (row by row, the first pixel lowest)
const STEP = [1, 7, 6, 5, 4, 3, 2, 0];                  // (from the low end up: the format numbers the high end 0, the low end 1)
function bc4(out, o) {
  let lo = 255, hi = 0;
  for (let k = 0; k < 16; k++) { const v = B[k]; if (v < lo) lo = v; if (v > hi) hi = v; }
  out[o] = hi; out[o + 1] = lo;
  if (hi === lo) { for (let k = 2; k < 8; k++) out[o + k] = 0; return; }
  const s = 7 / (hi - lo);
  for (let half = 0; half < 2; half++) {
    let bits = 0;
    for (let k = 7; k >= 0; k--) bits = (bits << 3) | STEP[((B[half * 8 + k] - lo) * s + 0.5) | 0];
    const q = o + 2 + half * 3;
    out[q] = bits & 255; out[q + 1] = (bits >> 8) & 255; out[q + 2] = (bits >> 16) & 255;
  }
}

// EAC R11: a middle, a multiplier and one of sixteen tables of eight steps; three bits a pixel, column by column. Four of the
// tables are tried: the even one, two that reach further to the ends, and one for a flat block with a stray pixel
const TABLES = [[15, -3, -5, -7, -9, 2, 4, 6, 8], [0, -3, -6, -9, -15, 2, 5, 8, 14], [2, -2, -5, -8, -13, 1, 4, 7, 12], [13, -1, -2, -3, -10, 0, 1, 2, 9]];
const T = TABLES.map((t) => Int32Array.from(t.slice(1))), TID = TABLES.map((t) => t[0]);
const LO = T.map((t) => Math.min(...t)), HI = T.map((t) => Math.max(...t));
const pick = new Uint8Array(16), best = new Uint8Array(16);
function eac(out, o) {
  let lo = 255, hi = 0;
  for (let k = 0; k < 16; k++) { const v = B[k]; if (v < lo) lo = v; if (v > hi) hi = v; }
  let e0 = 1e12, mid = lo, mul = 1, tab = 3;
  if (hi === lo) { best.fill(4); }                        // (table 13's step of nothing)
  else for (let t = 0; t < 4; t++) {
    const tt = T[t], m = Math.min(15, Math.max(1, Math.round((hi - lo) / (HI[t] - LO[t])))), b = Math.min(255, Math.max(0, Math.round((hi + lo - (HI[t] + LO[t]) * m) / 2)));
    let e = 0;
    for (let k = 0; k < 16 && e < e0; k++) {
      let g = 1e9, gi = 0;
      for (let i = 0; i < 8; i++) { let v = b + tt[i] * m; if (v < 0) v = 0; else if (v > 255) v = 255; const d = (v - B[k]) * (v - B[k]); if (d < g) { g = d; gi = i; } }
      e += g; pick[k] = gi;
    }
    if (e < e0) { e0 = e; mid = b; mul = m; tab = t; best.set(pick); }
  }
  out[o] = mid; out[o + 1] = (mul << 4) | TID[tab];
  // (48 bits, the first pixel highest, down each column)
  let acc = 0, n = 0, q = o + 2;
  for (let x = 0; x < 4; x++) for (let y = 0; y < 4; y++) {
    acc = (acc << 3) | best[y * 4 + x]; n += 3;
    if (n >= 8) { n -= 8; out[q++] = (acc >> n) & 255; acc &= (1 << n) - 1; }
  }
}

// two figures as one packed picture with its smaller copies: [{ width, height, data }]. `mend(a, b, w, h)` may put a smaller copy
// right before it is packed (the trees' cover, src/trees/trees.worker.js); the next one is made of the copy as it was
export function packPair(a, b, w, h, kind, mend) {
  const f = kind === 'eac' ? eac : bc4, out = [];
  for (let first = true; ; first = false) {
    const d = new Uint8Array(w * h);
    let o = 0, p = a, q = b;
    if (mend && !first) { p = a.slice(); q = b.slice(); mend(p, q, w, h); }
    for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) { gather(p, w, x, y); f(d, o); gather(q, w, x, y); f(d, o + 8); o += 16; }
    out.push({ width: w, height: h, data: d });
    if (w < 8 || h < 8) return out;
    a = smaller(a, w, h); b = smaller(b, w, h); w >>= 1; h >>= 1;
  }
}
// the same unpacked (two bytes a pixel), for a card that reads neither
export function plainPair(a, b, w, h, _, mend) {
  const out = [];
  for (let first = true; ; first = false) {
    const d = new Uint8Array(w * h * 2);
    let p = a, q = b;
    if (mend && !first) { p = a.slice(); q = b.slice(); mend(p, q, w, h); }
    for (let i = 0; i < w * h; i++) { d[2 * i] = p[i]; d[2 * i + 1] = q[i]; }
    out.push({ width: w, height: h, data: d });
    if (w < 2 || h < 2) return out;
    a = smaller(a, w, h); b = smaller(b, w, h); w >>= 1; h >>= 1;
  }
}
