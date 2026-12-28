// Tarmac's stones and its wear, as two small tiling pictures worked out in plain numbers (Martin, 24 Dec 2026: "The tarmac,
// even when it is dry, should perhaps have a more small-stone'y, grainy and more sharp look? Currently it is more blurry").
// What was there was one sheet of soft noise read at three sizes: from the car the finest was far under a pixel, so it came to
// nothing, and what one saw were blotches of 14 cm without an edge. Real tarmac is crushed stone rolled flat, 4 to 11 mm across, each
// stone its own grey and a hair out of level, in a dark binder; where the top has worn away it goes to blotches with an edge.
// Two layers of the gravel's own picture (terrain.js: gravelTexture), so the ground's program has no picture more:
//   stones(n), 1.2 m a side:  R the stone's own grey, G and B which way its top leans (along x and z), A how much of it is stone's top
//   wear(n), 5.6 m a side:     R single pale stones, dark pits and clusters, G where the top has worn off (an edge of its own), B the
//                              broader stretches that are worn, A as R but coarser
// In all of them 128 is neither lighter nor darker, level, half. No three.js in here: the test and the workers can read it.
const lcg = (seed) => () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const byte = (v) => (v <= 0 ? 0 : v >= 1 ? 255 : Math.round(v * 255));
export const STONES_M = 1.2, STONES_TOP = 0.375, WEAR_M = 5.6;          // (STONES_TOP: the mean of the stones' A)

// The stones in the tarmac's shine (Martin, 24 Dec 2026, with a photo of a street at night: the light on it is thousands of small bright
// stones with dark gaps between them, to as far as one sees it). From the car a stone is under a pixel some 6 m off, and its picture
// comes to an even grey there: that is what made the glow smooth. But a glint is far brighter than what lies round it, so in life a
// handful of stones that happen to catch the light still stand out. So the stones' picture is read bigger the further off it is, so a
// stone is always about two pixels: at two sizes, one twice the other, going over from one to the next. (Which size each of the two reads
// has changes only while it weighs nothing, so neither the picture's own mipmaps nor the eye find a step.) Where the road is seen so flat
// that such stones would be wide dashes they are kept narrower, and the glow runs smooth by itself far ahead, as it does in the photo.
// And in the shine a stone is a fifth smaller than the road's own (GLINT_FINE; Martin, 25 Dec 2026: "make it a little bit more fine
// grained and make the dark spots less stand out. 20% less both perhaps?"): that much nearer a pixel's size, the dark gaps come out a
// fifth to a quarter fainter by themselves (measured as a phone, at 1080p and at the size of his Mac), so GLINT_DEEP stays.
//   p on the ground (m), z how much smaller than usual the tarmac's own stones are, foot the pixel's narrow and long side there (m)
//   (size: under 1 where the picture on the screen is finer than what is drawn, a phone's, src/temporal.js)
//   -> x how much of the shine this spot throws back (1 on average), yz which way its stone leans
const STONE = 0.0125, GLINT_LONG = 1.1, GLINT_WIDE = 1.8, GLINT_DEEP = 2.1, GLINT_FINE = 1.25;
export const GLINT_LEAN = 2;
export const LEAN_MOST = 0.5 * GLINT_LEAN;      // the most the shine leans by a stone: under one stone in a thousand of the picture leans by more than half of its height
export const glintGLSL = (read, size = 1) => `vec3 glint(vec2 p, float z, vec2 foot) {
  const mat2 rA = mat2(0.788, 0.616, -0.616, 0.788), rB = mat2(0.94, -0.342, 0.342, 0.94);
  float k = max(0.0, log2(min(${(GLINT_LONG * size).toFixed(2)} * foot.y, ${(GLINT_WIDE * size).toFixed(2)} * foot.x) * z / ${STONE}));
  float n = floor(k), w = mod(n, 2.0) < 0.5 ? k - n : 1.0 - k + n;
  vec4 q = mix(${read(`rA * p * (z * ${(GLINT_FINE / STONES_M).toFixed(3)} * exp2(-2.0 * floor(0.5 * n + 0.5)))`, 1)}, ${read(`rB * p * (z * ${(GLINT_FINE / STONES_M).toFixed(3)} * exp2(-2.0 * floor(0.5 * n) - 1.0)) + 0.37`, 1)}, w);
  return vec3(max(0.0, 1.0 + ${GLINT_DEEP.toFixed(1)} * (q.a / ${STONES_TOP} * (0.15 + 1.7 * q.r) - 1.0)), (q.gb * 2.0 - 1.0) * rA);
}
`;

// one stone a cell of a loose grid, each point the nearest one's (so they meet in straight edges, as crushed stone does), a
// gap of binder between two of them, and one in five missing: sand and binder there
const HOLE = 0.12;                                                       // (how wide a place may be that stays dark in the shine, of a cell)
export function stones(n = 512) {
  const rnd = lcg(40961), low = lcg(5501), C = Math.round(STONES_M / 0.0125), m = n / C, N = C * C;
  const cx = new Float32Array(N), cy = new Float32Array(N), big = new Float32Array(N), grey = new Float32Array(N), lx = new Float32Array(N), ly = new Float32Array(N), up = new Float32Array(N), lit = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    cx[i] = 0.12 + 0.76 * rnd(); cy[i] = 0.12 + 0.76 * rnd();
    big[i] = 0.42 * (rnd() - 0.4);
    const k = rnd(), v = rnd();
    // (granite's greys: most near the middle, one in nine pale, one in eight dark)
    grey[i] = k < 0.11 ? 1.55 + 0.75 * v : k < 0.24 ? 0.5 + 0.22 * v : 0.8 + 0.5 * v;
    up[i] = rnd() < 0.2 ? 0 : 0.75 + 0.25 * rnd();
    const a = rnd() * 6.2832, l = 0.34 * Math.pow(rnd(), 1.6);
    lx[i] = Math.cos(a) * l; ly[i] = Math.sin(a) * l;
  }
  // A place without a stone is as wide as a stone and the gaps round it, and two side by side twice that: in the shine those were the few
  // dark spots larger than the rest (Martin, 24 Dec 2026, of `glint`: "just take out most of the very largest of the darker spots").
  // So only small ones that have no other beside them stay dark there; in the rest the sand throws back about what the road does on
  // average. In A alone, which the shine reads: no height, lean or grey of the road changes
  for (let i = 0; i < N; i++) {
    let dark = up[i] === 0 && big[i] < HOLE;
    const y = Math.floor(i / C), x = i - y * C, v = low();
    for (let b = -1; dark && b <= 1; b++) for (let a = -1; a <= 1; a++) {
      const j = ((y + b + C) % C) * C + (x + a + C) % C;
      if (j < i && lit[j] === 0) dark = false;
    }
    lit[i] = dark ? 0 : up[i] || 0.5 + 0.35 * v;
  }
  const H = new Float32Array(n * n), A = new Float32Array(n * n), T = new Float32Array(n * n);
  for (let y = 0; y < n; y++) stoneRow(y);
  function stoneRow(y) {
    const gy = (y + 0.5) / m, jy = Math.floor(gy);
    for (let x = 0; x < n; x++) {
      const gx = (x + 0.5) / m, jx = Math.floor(gx);
      let d1 = 9, d2 = 9, id = 0, ex = 0, ey = 0;
      for (let b = -1; b <= 1; b++) {
        const ry = ((jy + b + C) % C) * C;
        for (let a = -1; a <= 1; a++) {
          const i = ry + ((jx + a + C) % C), dx = gx - (jx + a) - cx[i], dy = gy - (jy + b) - cy[i], d = Math.sqrt(dx * dx + dy * dy) - big[i];
          if (d < d1) { d2 = d1; d1 = d; id = i; ex = dx; ey = dy; } else if (d < d2) d2 = d;
        }
      }
      const o = y * n + x, e = (d2 - d1 - 0.12) / 0.3, k = e <= 0 ? 0 : e >= 1 ? 1 : e * e * (3 - 2 * e), top = up[id] * k, g = rnd();
      T[o] = lit[id] * k;
      H[o] = top * (1 + 0.9 * (lx[id] * ex + ly[id] * ey)) + 0.22 * g * (1 - top);
      A[o] = (0.4 + 0.42 * g) * (1 - top) + grey[id] * (0.9 + 0.2 * g) * top;
    }
  }
  let mean = 0;
  for (let i = 0; i < A.length; i++) mean += A[i];
  mean /= A.length;
  const out = new Uint8Array(n * n * 4), s = 0.36 * n / 512;         // (a slope is a slope whatever the picture's size)
  for (let y = 0; y < n; y++) {
    const u = ((y + n - 1) % n) * n, d = ((y + 1) % n) * n, r = y * n;
    for (let x = 0; x < n; x++) {
      const o = r + x, i = o * 4;
      out[i] = byte(0.5 * A[o] / mean);
      out[i + 1] = byte(0.5 + 0.5 * s * (H[r + (x + n - 1) % n] - H[r + (x + 1) % n]));
      out[i + 2] = byte(0.5 + 0.5 * s * (H[u + x] - H[d + x]));
      out[i + 3] = byte(T[o]);
    }
  }
  return out;
}

// soft noise that tiles, c cells a side, eased between them
function soft(n, c, rnd) {
  const v = new Float32Array(c * c), out = new Float32Array(n * n), m = c / n;
  for (let i = 0; i < v.length; i++) v[i] = rnd();
  for (let y = 0; y < n; y++) {
    const fy = y * m, y0 = Math.floor(fy), b = fy - y0, ty = b * b * (3 - 2 * b), r0 = (y0 % c) * c, r1 = ((y0 + 1) % c) * c;
    for (let x = 0; x < n; x++) {
      const fx = x * m, x0 = Math.floor(fx), a = fx - x0, tx = a * a * (3 - 2 * a), i = x0 % c, j = (x0 + 1) % c;
      const p = v[r0 + i] + (v[r0 + j] - v[r0 + i]) * tx, q = v[r1 + i] + (v[r1 + j] - v[r1 + i]) * tx;
      out[y * n + x] = p + (q - p) * ty;
    }
  }
  return out;
}
const edge = (a, b, v) => { const t = (v - a) / (b - a); return t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t); };
export function wear(n = 512) {
  const rnd = lcg(77003), s = n / 512;
  const a = soft(n, 128, rnd), b = soft(n, 64, rnd), c = soft(n, 24, rnd), d = soft(n, 9, rnd), e = soft(n, 40, rnd), f = soft(n, 5, rnd);
  const R = new Float32Array(n * n), G = new Float32Array(n * n), B = new Float32Array(n * n), A = new Float32Array(n * n);
  for (let o = 0; o < R.length; o++) {
    // (what is left of the stones at a centimetre a point, and clusters of a few of them)
    const g = rnd();
    R[o] = 1 + 0.62 * (g - 0.5) + 0.5 * (a[o] - 0.5) + 0.3 * (b[o] - 0.5);
    // where the top has gone: blotches of 8 to 30 cm, ragged at the stones' own size, more of them in some stretches
    G[o] = edge(0.52, 0.6, 0.5 * c[o] + 0.27 * b[o] + 0.17 * a[o] + 0.06 * g + 0.34 * (d[o] - 0.5) + 0.12 * (f[o] - 0.5));
    B[o] = edge(0.6, 0.7, 0.55 * e[o] + 0.3 * a[o] + 0.15 * g + 0.4 * (f[o] - 0.5));
    A[o] = 0.5 + 0.5 * (c[o] - 0.5) + 0.35 * (d[o] - 0.5) + 0.3 * (b[o] - 0.5);
  }
  // single stones that lie paler than the rest, and pits where one has come out
  const dot = (count, lo, hi, r0, r1) => {
    for (let k = 0; k < count; k++) {
      const x0 = rnd() * n, y0 = rnd() * n, v = lo + (hi - lo) * rnd(), r = (r0 + (r1 - r0) * rnd() * rnd()) * s, W = Math.ceil(r);
      for (let dy = -W; dy <= W; dy++) for (let dx = -W; dx <= W; dx++) {
        const X = Math.floor(x0) + dx, Y = Math.floor(y0) + dy, ux = X + 0.5 - x0, uy = Y + 0.5 - y0, q = 1 - edge(r - 0.5, r + 0.5, Math.sqrt(ux * ux + uy * uy));
        if (q > 0) { const o = ((Y + n) % n) * n + (X + n) % n; R[o] += (v - R[o]) * q; }
      }
    }
  };
  dot(5200, 1.45, 2, 0.55, 1.25);
  dot(4600, 0.2, 0.55, 0.55, 1.5);
  let mr = 0, ma = 0;
  for (let o = 0; o < R.length; o++) { mr += R[o]; ma += A[o]; }
  mr /= R.length; ma /= A.length;
  const out = new Uint8Array(n * n * 4);
  for (let o = 0, i = 0; o < R.length; o++, i += 4) {
    out[i] = byte(0.5 * R[o] / mr); out[i + 1] = byte(G[o]); out[i + 2] = byte(B[o]); out[i + 3] = byte(0.5 * A[o] / ma);
  }
  return out;
}

// Tarmac mixed ahead for the light page (Martin, 28 Dec 2026, of ten ideas for old office laptops: "i think all are good ideas"): the stones and the wear above, put together once
// into one small picture of one channel, so the ground's program has them for the one read that was a soft noise before. TAR_M a side; 128 neither lighter nor darker. n is
// a multiple of 4: four of the stones' tiles go each way, each of their dots the mean of a square of the finer picture.
export const TAR_M = 4 * STONES_M;
export function tarmac(n = 512) {
  const f = 512, st = stones(f), we = wear(n), out = new Uint8Array(n * n), k = 4 * f / n, V = new Float32Array(n * n);
  let mean = 0;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let a = 0;
    for (let b = 0; b < k; b++) for (let c = 0; c < k; c++) a += st[((((y * k + b) % f) * f) + ((x * k + c) % f)) * 4];
    const o = y * n + x, i = o * 4, v = (1 + (a / (k * k) / 128 - 1) * 1.6) * (1 + (we[i] / 128 - 1) * 0.6) * (1 + 0.16 * (we[i + 1] / 255 - 0.3)) * (1 + 0.1 * (we[i + 3] / 128 - 1));
    V[o] = v; mean += v;
  }
  mean /= V.length;
  for (let o = 0; o < V.length; o++) out[o] = byte(0.5 * V[o] / mean);
  return out;
}
