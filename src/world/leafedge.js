// The edges of the trees' shade are leaves (Martin, 26 Dec 2026, of the flecks of sun on the track, with pictures of real trees' shadows: "i like the contrast of
// the tree shadows on the floor. however, could this edges be more textureed so instead of a quick blur transition, thre are leaf like transiitoins more complex ...
// make it textured and stunning and immersive"; `?leafedge=0` the soft edges of before).
//
// Where a crown thins out it covers a part of the sun, and that part was drawn as a grey going from dark to light. In life it is a few sprays, then a few leaves,
// then none. So here is one small tiling picture of sprays laid over one another at random, each with a rank, and a point of it says how much of the crown has to be
// there before a leaf lies on that point. A half covered place then comes out as leaves over half of it, a thin one as single leaf tips, a thick one as the
// small gaps between leaves, and as every figure is as common as any other, the shade stays as dark as it was.
//   R broad leaves (lime, maple, oak, elm)   G small ones on thin twigs (birch, aspen, ash, rowan)   B spruce   A pine
// It lies across the sun's way (as the crowns' picture, src/rays/canopy.js), and the sun's own
// shadow of the trees (src/trees/shade.js) and the ground's program (terrain.js, a layer of its gravel's pile: no picture more for it) read the same leaf at the same
// place: the first says where a leaf's shadow lies, as sharp as that picture is, some 7 cm, the second gives it back its outline.
//
// Worked out in plain numbers behind the loading bar, some 40 to 100 ms (a phone has a quarter of the points and is as slow over them as a computer over all). No three.js here: tools/trees/leafedge.mjs draws it by itself.
export const LEAF_M = 8;                // m a side. (It goes into the crowns' picture's sides, 256 to 384 m and 160 to 256, a whole number of times: what reads it from there has no seam)
export const LEAF_LAYER = 3;                  // where it lies in the ground's gravel pile
export const LEAF_FLAT = 2;                   // (and laid twice as close up the sun's way as across it: leaves lie more flat than upright, so the low sun, which draws all else out two and three times as long, leaves them about as long as wide)
export const LEAF_DOTS = 0.5;                 // (how the sun's shadow keeps it, src/world/treeshade.js: the pattern's share)
export const LEAF_PILE = { value: null };        // (that pile, once terrain.js has made it)
export const BROAD = 0, SMALL = 1, SPRUCE = 2, PINE = 3;

// (half a leaf's width from its stalk to its tip, in shares of its length: widest a third of the way out; a lobed one swings in and out on its way)
const outline = (lobes) => Float32Array.from({ length: 65 }, (_, i) => Math.pow(i / 64, 0.55) * Math.pow(1 - i / 64, 0.95) * (1.28 + lobes * Math.cos(i / 64 * 17.5 + 0.6)));
const PLAIN = outline(0), LOBED = outline(0.34);

// one spray as a list of points and how late each of them comes, in the measure of a picture of 512
function spray(kind, rnd, k) {
  const R = Math.ceil(32 * k), W = 2 * R + 1, a = new Float32Array(W * W), late = new Float32Array(W * W);
  const put = (x, y, v, l) => { const i = (y + R) * W + x + R; if (x >= -R && x <= R && y >= -R && y <= R && v > a[i]) { a[i] = v; late[i] = l; } };
  // (a line that thins from w0 to w1)
  const line = (x0, y0, x1, y1, w0, w1, l) => {
    const dx = x1 - x0, dy = y1 - y0, q = dx * dx + dy * dy || 1, m = Math.max(w0, w1) + 1;
    for (let y = Math.floor(Math.min(y0, y1) - m); y <= Math.max(y0, y1) + m; y++) for (let x = Math.floor(Math.min(x0, x1) - m); x <= Math.max(x0, x1) + m; x++) {
      const t = Math.min(1, Math.max(0, ((x - x0) * dx + (y - y0) * dy) / q)), ex = x - x0 - dx * t, ey = y - y0 - dy * t, v = 0.5 + (w0 + (w1 - w0) * t) / 2 - Math.sqrt(ex * ex + ey * ey);
      if (v > 0) put(x, y, Math.min(1, v), l);
    }
  };
  // (a leaf from its stalk at x, y along an, long L, wide w of that; lobes: is it cut)
  const leaf = (x, y, an, L, w, lobes, l) => {
    const c = Math.cos(an), s = Math.sin(an), m = w * L * 0.6 + 1, ex = x + c * L, ey = y + s * L, half = lobes ? LOBED : PLAIN;
    for (let py = Math.floor(Math.min(y, ey) - m); py <= Math.max(y, ey) + m; py++) for (let px = Math.floor(Math.min(x, ex) - m); px <= Math.max(x, ex) + m; px++) {
      const u = ((px - x) * c + (py - y) * s) / L;
      if (u < -0.05 || u > 1.05) continue;
      const d = w * half[u <= 0 ? 0 : u >= 1 ? 64 : u * 64 + 0.5 | 0] * L - Math.abs((py - y) * c - (px - x) * s) + 0.5;
      if (d > 0) put(px, py, Math.min(1, d), l);
    }
  };
  const an0 = rnd() * 6.2832, bend = (rnd() - 0.5) * 0.9, long = (kind === PINE ? 30 : kind === BROAD ? 32 : 40) * k * (0.8 + 0.35 * rnd());
  // the twig, from one side of the stamp to the other
  const at = (t) => { const an = an0 + bend * (t - 0.5); return [Math.cos(an) * long * (t - 0.5), Math.sin(an) * long * (t - 0.5), an]; };
  const twig = (w) => { for (let i = 0; i < 8; i++) { const p = at(i / 8), q = at((i + 1) / 8); line(p[0], p[1], q[0], q[1], w * (1 - 0.09 * i), w * (1 - 0.09 * (i + 1)), 0); } };
  if (kind === BROAD) {
    const cut = rnd() < 0.4, n = 6 + (rnd() * 3 | 0);
    twig(1.5 * k);
    for (let i = 0; i <= n; i++) {
      const t = (i + 0.6) / (n + 0.6), [x, y, an] = at(t), side = i === n ? 0 : i & 1 ? 1 : -1, a1 = an + side * (0.75 + 0.5 * rnd()), stalk = (1.5 + 1.5 * rnd()) * k, L = (9 + 4.5 * rnd()) * k;
      const x1 = x + Math.cos(a1) * stalk * Math.abs(side), y1 = y + Math.sin(a1) * stalk * Math.abs(side);
      line(x, y, x1, y1, k, k, 0.02); leaf(x1, y1, a1 + 0.4 * (rnd() - 0.5), L, 0.72 + 0.2 * rnd(), cut, 0.02 + 0.07 * rnd());
    }
  } else if (kind === SMALL) {
    const n = 12 + (rnd() * 5 | 0);
    twig(1.1 * k);
    for (let i = 0; i <= n; i++) {
      const [x, y, an] = at((i + 0.5) / (n + 0.5)), side = i === n ? 0 : i & 1 ? 1 : -1, a1 = an + side * (0.7 + 0.6 * rnd()), stalk = (1.2 + 2.4 * rnd()) * k * Math.abs(side);
      leaf(x + Math.cos(a1) * stalk, y + Math.sin(a1) * stalk, a1 + 0.7 * (rnd() - 0.5), (5 + 3 * rnd()) * k, 0.68 + 0.22 * rnd(), false, 0.01 + 0.11 * rnd());
    }
  } else if (kind === SPRUCE) {
    // (side twigs like a feather's, longest near the foot, each a row of short needles)
    twig(2.2 * k);
    for (let i = 0; i < 9; i++) for (const side of [-1, 1]) {
      const t = (i + 0.4 + 0.4 * rnd()) / 9.4, [x, y, an] = at(t), a1 = an + side * (0.75 + 0.25 * rnd()), L = (3 + 13 * (1 - t) * (0.7 + 0.5 * rnd())) * k, l = 0.02 + 0.06 * rnd(), c = Math.cos(a1), s = Math.sin(a1);
      line(x, y, x + c * L, y + s * L, 1.5 * k, 0.8 * k, l);
      for (let d = 1.5 * k; d < L; d += 1.6 * k) for (const e of [-1, 1]) { const a2 = a1 + e * 0.85, nl = (1.6 + 1.3 * rnd()) * k; line(x + c * d, y + s * d, x + c * d + Math.cos(a2) * nl, y + s * d + Math.sin(a2) * nl, 0.9 * k, 0.5 * k, l + 0.03); }
    }
  } else {
    // (bare twigs with a brush of long needles at their ends)
    twig(1.5 * k);
    for (const [t, side] of [[0.42, -1], [0.62, 1], [1, 0]]) {
      const [x, y, an] = at(t), a1 = an + side * (0.6 + 0.3 * rnd()), stalk = 6 * k * Math.abs(side), x1 = x + Math.cos(a1) * stalk, y1 = y + Math.sin(a1) * stalk, n = 15 + (rnd() * 6 | 0);
      line(x, y, x1, y1, 1.4 * k, 1.2 * k, 0.01);
      for (let i = 0; i < n; i++) { const f = 2.6 * ((i + rnd()) / n - 0.5), b = (1.5 - rnd() * 4.5) * k, L = (7.5 + 4.5 * rnd()) * k * (1 - 0.18 * Math.abs(f)), x2 = x1 + Math.cos(a1) * b, y2 = y1 + Math.sin(a1) * b; line(x2, y2, x2 + Math.cos(a1 + f) * L, y2 + Math.sin(a1 + f) * L, 1.05 * k, 0.6 * k, 0.015 + 0.05 * rnd()); }
    }
  }
  let n = 0;
  for (let i = 0; i < a.length; i++) if (a[i] > 0.02) n++;
  const o = new Int16Array(n * 2), v = new Float32Array(n);
  for (let i = 0, j = 0; i < a.length; i++) if (a[i] > 0.02) { o[j * 2] = i % W - R; o[j * 2 + 1] = (i / W | 0) - R; v[j++] = late[i] + 0.09 * (1 - a[i]); }      // (a leaf's rim comes last)
  return { o, v };
}

// n points a side (a power of two), four bytes a point: how much of a crown has to be there before a leaf of each of the four lies on it
// (each kind a little larger than life, or a needle would be under a pixel from the car)
const SHAPES = 24, LAYERS = 3.2, LARGE = [1.15, 1.2, 1.35, 1.35];
export function leafSheet(n = 512) {
  let seed = 20261226;
  const rnd = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  const px = new Uint8Array(n * n * 4), rank = new Float32Array(n * n), k = n / 512, count = new Uint32Array(4096), to = new Uint8Array(4096);
  for (let kind = 0; kind < 4; kind++) {
    const shapes = Array.from({ length: SHAPES }, () => spray(kind, rnd, k * LARGE[kind]));
    rank.fill(1.2);
    let laid = 0;
    while (laid < LAYERS * n * n) {
      const { o, v } = shapes[rnd() * SHAPES | 0], x = rnd() * n | 0, y = rnd() * n | 0, r = rnd();
      laid += v.length;
      for (let i = 0; i < v.length; i++) { const at = ((y + o[i * 2 + 1]) & (n - 1)) * n + ((x + o[i * 2]) & (n - 1)), q = r * 0.35 + v[i]; if (q < rank[at]) rank[at] = q; }
    }
    // (evened out, so that a share of cover darkens that share of the ground)
    count.fill(0);
    for (let i = 0; i < rank.length; i++) count[rank[i] * 3400 | 0]++;
    for (let i = 0, sum = 0; i < 4096; i++) { to[i] = 255 * (sum + count[i] * 0.5) / rank.length + 0.5; sum += count[i]; }
    for (let i = 0; i < rank.length; i++) px[i * 4 + kind] = to[rank[i] * 3400 | 0];
  }
  return px;
}
