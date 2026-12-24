// Bare earth seen close, as one channel of the gravel's own picture (Martin, 24 Dec 2026, of Ahvenisto's bare banks beside
// the grass with its needles: "Perhaps add a abit of sharpness or elements to the new bare parts too? CUrrently they are a
// bit more blurred in contrast to the sharper grassy parts"). Seen from above, 256 px over 2.4 m: crumbled clods with dry
// cracks between them in places, grit and small stones, thin roots lying on it, and a pine wood's needles; lit from the
// sun's side, 128 neither lighter nor darker. The ground's program reads it with the stones it reads anyway (the gravel
// picture's alpha: nothing more on the card, no read more). Plain numbers, every edge wraps.
export function earthRelief(n = 256, sun = [-0.7, -0.7]) {
  let seed = 90211;
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296), at = (x, y) => (((y % n) + n) % n) * n + (((x % n) + n) % n);
  const h = new Float32Array(n * n), ink = new Float32Array(n * n);
  // where it is crumbled and where trodden smooth: soft blotches of 60 cm
  const C = 4, v = Float32Array.from({ length: C * C }, rnd), patch = (x, y) => {
    const fx = x / n * C, fy = y / n * C, x0 = Math.floor(fx), y0 = Math.floor(fy), a = fx - x0, b = fy - y0, tx = a * a * (3 - 2 * a), ty = b * b * (3 - 2 * b);
    const g = (i, j) => v[(j % C) * C + (i % C)], p = g(x0, y0) + (g(x0 + 1, y0) - g(x0, y0)) * tx, q = g(x0, y0 + 1) + (g(x0 + 1, y0 + 1) - g(x0, y0 + 1)) * tx;
    return p + (q - p) * ty;
  };
  // clods and crumbs, 2 to 14 cm, each its own ragged outline, heaped over one another where the ground is crumbled
  for (let o = 0; o < h.length; o++) h[o] = (rnd() - 0.5) * 0.7;
  const lump = (x0, y0, r, el, up, tone, rag) => {
    const an = rnd() * 6.28, c = Math.cos(an), s = Math.sin(an), p1 = rnd() * 6.28, p2 = rnd() * 6.28, R = Math.ceil(r * 1.3 + 1);
    for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) {
      const x = Math.floor(x0) + dx, y = Math.floor(y0) + dy, ux = x + 0.5 - x0, uy = y + 0.5 - y0, q = (ux * c + uy * s) / r, w = (uy * c - ux * s) / (r * el), t = Math.atan2(w, q);
      const d = Math.sqrt(q * q + w * w) * (1 + rag * (0.6 * Math.sin(3 * t + p1) + 0.4 * Math.sin(5 * t + p2)));
      if (d >= 1) continue;
      const o = at(x, y), z = up * Math.sqrt(1 - d * d) + (rnd() - 0.5) * 0.35 * rag * up;
      if (z > h[o]) { h[o] = z; ink[o] = tone; }
    }
  };
  for (let k = 0; k < 7000; k++) {
    const x = rnd() * n, y = rnd() * n; if (rnd() > (patch(x, y) - 0.15) * 1.7) continue;
    const r = 0.8 + rnd() ** 14 * 6; lump(x, y, r, 0.6 + 0.4 * rnd(), 0.4 + 0.5 * r * (0.6 + 0.5 * rnd()), (rnd() - 0.55) * 0.3, 0.16);
  }
  // grit and small stones, 1 to 6 cm, more of the small
  for (let k = 0; k < 520; k++) lump(rnd() * n, rnd() * n, 0.75 + rnd() ** 3 * 2.4, 0.65 + 0.35 * rnd(), 2.4 + 1.4 * rnd(), (rnd() - 0.3) * 0.55, 0.06);
  // thin roots over it, each a wandering line that thins out
  const line = (x, y, a, len, w, turn, up, tone) => {
    for (let t = 0; t < len; t += 0.5) {
      const k = 1 - t / len, r = w * (0.4 + 0.6 * k), R = Math.ceil(r);
      for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) {
        const X = Math.floor(x) + dx, Y = Math.floor(y) + dy, d = Math.hypot(X + 0.5 - x, Y + 0.5 - y);
        if (d < r) { const o = at(X, Y); h[o] = Math.max(h[o], up * Math.sqrt(1 - (d / r) ** 2)); ink[o] = tone; }
      }
      a += (rnd() - 0.5) * turn; x += Math.cos(a) * 0.5; y += Math.sin(a) * 0.5;
    }
  };
  for (let k = 0; k < 9; k++) line(rnd() * n, rnd() * n, rnd() * 6.28, 40 + rnd() * 110, 0.8 + rnd() * 0.8, 0.22, 1.7, -0.3 - 0.2 * rnd());
  // needles, two fingers long, pale old ones and dark ones, thick in places
  for (let k = 0; k < 1000; k++) {
    const x0 = rnd() * n, y0 = rnd() * n; if (rnd() > 0.15 + 1.1 * (1 - patch(x0, y0))) continue;
    const a = rnd() * 6.28, l = 3 + rnd() * 4, tone = rnd() < 0.55 ? 0.3 + 0.35 * rnd() : -0.3 - 0.35 * rnd(), c = Math.cos(a), s = Math.sin(a);
    for (let t = 0; t < l; t += 0.7) { const o = at(Math.floor(x0 + c * t), Math.floor(y0 + s * t)); ink[o] = tone; h[o] += 0.25; }
  }
  // lit from the sun's side, darker where it lies lower than what is round it
  const out = new Uint8Array(n * n), l = Math.hypot(sun[0], sun[1]) || 1, lx = sun[0] / l, ly = sun[1] / l, val = new Float32Array(n * n);
  let sum = 0;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const gx = (h[at(x + 1, y)] - h[at(x - 1, y)]) / 2, gy = (h[at(x, y + 1)] - h[at(x, y - 1)]) / 2, o = y * n + x;
    const round = (h[at(x + 3, y)] + h[at(x - 3, y)] + h[at(x, y + 3)] + h[at(x, y - 3)]) / 4;
    const e = 1 - 0.3 * (gx * lx + gy * ly) + 0.2 * Math.max(-1.6, Math.min(0.6, h[o] - round)) + ink[o];
    sum += val[o] = Math.max(0.12, Math.min(2, e));
  }
  for (let i = 0, m = 128 * n * n / sum; i < out.length; i++) out[i] = Math.min(255, Math.round(val[i] * m));
  return out;
}
