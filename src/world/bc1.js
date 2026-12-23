// BC1 (DXT1) packing of an RGBA picture, and its mipmaps, for the painted house fronts on a computer's card
// (src/world/packfront.js; it runs in src/world/packfront.worker.js). Eight bytes for each block of 4 x 4 pixels:
// an eighth of the picture as the card held it, which is also what the card reads for every pixel it draws.

// sRGB <-> linear light, by table (the mipmaps are averaged in linear light, as the card averages an sRGB picture)
const TO_LIN = new Float32Array(256);
for (let i = 0; i < 256; i++) { const c = i / 255; TO_LIN[i] = c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }
const SRGB_N = 4096, TO_SRGB = new Uint8Array(SRGB_N + 1);
for (let i = 0; i <= SRGB_N; i++) { const l = i / SRGB_N; TO_SRGB[i] = Math.round(255 * (l <= 0.0031308 ? l * 12.92 : 1.055 * l ** (1 / 2.4) - 0.055)); }

// The picture's rows turned over (bottom row first), then its mipmaps, each half the one before, for as long as both
// sides of a level stay a multiple of 4. Returns [{ w, h, px }] (RGBA bytes).
export function mipLevels(src, w, h) {
  const row = w * 4, top = new Uint8Array(src.length);
  for (let y = 0; y < h; y++) top.set(src.subarray((h - 1 - y) * row, (h - y) * row), y * row);
  const out = [{ w, h, px: top }];
  let cw = w, ch = h, cur = top;
  while (cw % 8 === 0 && ch % 8 === 0) {
    const nw = cw / 2, nh = ch / 2, nx = new Uint8Array(nw * nh * 4);
    for (let y = 0; y < nh; y++) {
      for (let x = 0; x < nw; x++) {
        const a = ((2 * y) * cw + 2 * x) * 4, b = a + cw * 4, o = (y * nw + x) * 4;
        for (let k = 0; k < 3; k++) {
          const l = (TO_LIN[cur[a + k]] + TO_LIN[cur[a + 4 + k]] + TO_LIN[cur[b + k]] + TO_LIN[cur[b + 4 + k]]) * 0.25;
          nx[o + k] = TO_SRGB[Math.round(l * SRGB_N)];
        }
        nx[o + 3] = 255;
      }
    }
    out.push({ w: nw, h: nh, px: nx });
    cw = nw; ch = nh; cur = nx;
  }
  return out;
}

const q565 = (r, g, b) => ((Math.round(Math.min(255, Math.max(0, r)) * 31 / 255) << 11) | (Math.round(Math.min(255, Math.max(0, g)) * 63 / 255) << 5) | Math.round(Math.min(255, Math.max(0, b)) * 31 / 255));
const un565 = (c, out, o) => { const r = (c >> 11) & 31, g = (c >> 5) & 63, b = c & 31; out[o] = (r << 3) | (r >> 2); out[o + 1] = (g << 2) | (g >> 4); out[o + 2] = (b << 3) | (b >> 2); };

// One block: the line through its colours (their main direction), the two ends quantised, every pixel the nearest
// of the four colours the card makes from them, then the ends fitted again to the pixels so chosen (least squares).
const P = new Float32Array(48), PAL = new Float32Array(12), IDX = new Uint8Array(16);
function block(px, w, bx, by, out, o, row, j0) {         // (row at j0: what the block has been handed by its neighbours, see bc1)
  let mr = 0, mg = 0, mb = 0;
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
    const s = ((by + j) * w + bx + i) * 4, d = (j * 4 + i) * 3;
    mr += P[d] = Math.min(255, Math.max(0, px[s] + row[j0])); mg += P[d + 1] = Math.min(255, Math.max(0, px[s + 1] + row[j0 + 1])); mb += P[d + 2] = Math.min(255, Math.max(0, px[s + 2] + row[j0 + 2]));
  }
  mr /= 16; mg /= 16; mb /= 16;
  let rr = 0, rg = 0, rb = 0, gg = 0, gb = 0, bb = 0;
  for (let k = 0; k < 48; k += 3) {
    const r = P[k] - mr, g = P[k + 1] - mg, b = P[k + 2] - mb;
    rr += r * r; rg += r * g; rb += r * b; gg += g * g; gb += g * b; bb += b * b;
  }
  let c0, c1;
  if (rr + gg + bb < 1e-3) { c0 = c1 = q565(mr, mg, mb); }
  else {
    // main direction by a few rounds of power iteration
    let vr = 0.577, vg = 0.577, vb = 0.577;
    for (let it = 0; it < 6; it++) {
      const r = rr * vr + rg * vg + rb * vb, g = rg * vr + gg * vg + gb * vb, b = rb * vr + gb * vg + bb * vb;
      const n = Math.hypot(r, g, b) || 1; vr = r / n; vg = g / n; vb = b / n;
    }
    let lo = Infinity, hi = -Infinity;
    for (let k = 0; k < 48; k += 3) { const t = (P[k] - mr) * vr + (P[k + 1] - mg) * vg + (P[k + 2] - mb) * vb; if (t < lo) lo = t; if (t > hi) hi = t; }
    let ar = mr + vr * hi, ag = mg + vg * hi, ab = mb + vb * hi, br = mr + vr * lo, bg = mg + vg * lo, bbb = mb + vb * lo;
    for (let pass = 0; pass < 2; pass++) {
      if (pass) { c0 = near(ar, br, 31) << 11; c1 = second << 11; c0 |= near(ag, bg, 63) << 5; c1 |= second << 5; c0 |= near(ab, bbb, 31); c1 |= second; }
      else { c0 = q565(ar, ag, ab); c1 = q565(br, bg, bbb); }
      if (c0 === c1) break;
      choose(c0, c1);
      if (pass === 1) break;
      // least squares: each pixel is (1 - t) a + t b with t of its index
      let aa = 0, ab2 = 0, bb2 = 0, xr = 0, xg = 0, xb = 0, yr = 0, yg = 0, yb = 0;
      for (let k = 0; k < 16; k++) {
        const t = T[IDX[k]], s = 1 - t, d = k * 3;
        aa += s * s; ab2 += s * t; bb2 += t * t;
        xr += s * P[d]; xg += s * P[d + 1]; xb += s * P[d + 2];
        yr += t * P[d]; yg += t * P[d + 1]; yb += t * P[d + 2];
      }
      share = (ab2 + bb2) / 16;
      const det = aa * bb2 - ab2 * ab2;
      if (Math.abs(det) < 1e-6) break;
      const f = 1 / det;
      ar = (xr * bb2 - yr * ab2) * f; ag = (xg * bb2 - yg * ab2) * f; ab = (xb * bb2 - yb * ab2) * f;
      br = (yr * aa - xr * ab2) * f; bg = (yg * aa - xg * ab2) * f; bbb = (yb * aa - xb * ab2) * f;
    }
  }
  if (c0 === c1) { write(out, o, c0, c1, 0); return; }
  if (c0 < c1) { const t = c0; c0 = c1; c1 = t; }
  choose(c0, c1);
  let bits = 0;
  for (let k = 15; k >= 0; k--) bits = (bits << 2) | IDX[k];
  write(out, o, c0, c1, bits >>> 0);
}
// One colour of the two ends, each of the two whole steps round it, so that the block as a whole comes nearest its own: both rounded the
// same way is a tint over all of it, one up and one down is none. (`share`: how much of the block the second end is)
let share = 0.5, second = 0;
function near(a, b, top) {
  const x = Math.min(255, Math.max(0, a)) * top / 255, y = Math.min(255, Math.max(0, b)) * top / 255, i = Math.min(top - 1, Math.floor(x)), j = Math.min(top - 1, Math.floor(y));
  let best = Infinity, first = i;
  for (let k = 0; k < 4; k++) {
    const p = i + (k & 1) - x, q = j + (k >> 1) - y, m = p * (1 - share) + q * share, e = m * m * 64 + p * p * (1 - share) + q * q * share;
    if (e < best) { best = e; first = i + (k & 1); second = j + (k >> 1); }
  }
  return first;
}
// (the place along the line of each index: 0 the first end, 1 the second, 2 a third of the way, 3 two thirds)
const T = [0, 1, 1 / 3, 2 / 3];
function choose(c0, c1) {
  un565(c0, PAL, 0); un565(c1, PAL, 3);
  for (let k = 0; k < 3; k++) { PAL[6 + k] = (2 * PAL[k] + PAL[3 + k]) / 3; PAL[9 + k] = (PAL[k] + 2 * PAL[3 + k]) / 3; }
  for (let k = 0; k < 16; k++) {
    const d = k * 3; let best = 0, bd = Infinity;
    for (let c = 0; c < 4; c++) {
      const r = P[d] - PAL[c * 3], g = P[d + 1] - PAL[c * 3 + 1], b = P[d + 2] - PAL[c * 3 + 2];
      const e = r * r * 0.3 + g * g * 0.59 + b * b * 0.11;
      if (e < bd) { bd = e; best = c; }
    }
    IDX[k] = best;
  }
}
function write(out, o, c0, c1, bits) {
  out[o] = c0 & 255; out[o + 1] = c0 >> 8; out[o + 2] = c1 & 255; out[o + 3] = c1 >> 8;
  out[o + 4] = bits & 255; out[o + 5] = (bits >>> 8) & 255; out[o + 6] = (bits >>> 16) & 255; out[o + 7] = bits >>> 24;
}

// BC1 blocks of a picture whose sides are multiples of 4. What a block's mean colour misses goes on to its neighbours, the way a
// picture is dithered (23 Dec 2026): the colours have five or six bits, a step of 8 in 255, and a smooth wall's blocks all rounded the same
// way over a metre and then the other way, which stood as pink and blue patches on grey plaster.
const MISS = 6;                                       // (no more than this is handed on: past it the block is an edge)
export function bc1(px, w, h) {
  const out = new Uint8Array((w / 4) * (h / 4) * 8);
  // what the row's blocks have been handed, and what the next row's have so far (a block of room at either end)
  let row = new Float64Array((w / 4 + 2) * 3), next = new Float64Array(row.length);
  let o = 0;
  for (let by = 0; by < h; by += 4) {
    for (let bx = 0, j = 3; bx < w; bx += 4, j += 3, o += 8) {
      block(px, w, bx, by, out, o, row, j);
      // (the colours the card has for the block, all its pixels together)
      un565(out[o] | (out[o + 1] << 8), PAL, 0); un565(out[o + 2] | (out[o + 3] << 8), PAL, 3);
      let t = 0; for (let k = 0; k < 16; k++) t += T[(out[o + 4 + (k >> 2)] >> ((k & 3) * 2)) & 3];
      for (let c = 0; c < 3; c++) {
        let m = 0; for (let k = c; k < 48; k += 3) m += P[k];
        const miss = (m - PAL[c] * (16 - t) - PAL[3 + c] * t) / 16, d = miss > MISS ? MISS : miss < -MISS ? -MISS : miss;
        row[j + 3 + c] += d * 0.4375; next[j - 3 + c] += d * 0.1875; next[j + c] += d * 0.3125; next[j + 3 + c] += d * 0.0625;
      }
    }
    const t = row; row = next; next = t; next.fill(0);
  }
  return out;
}

// (for tests: the picture the card makes of BC1 blocks)
export function unbc1(data, w, h) {
  const px = new Uint8Array(w * h * 4), pal = new Float32Array(12);
  let o = 0;
  for (let by = 0; by < h; by += 4) for (let bx = 0; bx < w; bx += 4, o += 8) {
    const c0 = data[o] | (data[o + 1] << 8), c1 = data[o + 2] | (data[o + 3] << 8);
    const bits = (data[o + 4] | (data[o + 5] << 8) | (data[o + 6] << 16) | (data[o + 7] << 24)) >>> 0;
    un565(c0, pal, 0); un565(c1, pal, 3);
    for (let k = 0; k < 3; k++) {
      if (c0 > c1) { pal[6 + k] = (2 * pal[k] + pal[3 + k]) / 3; pal[9 + k] = (pal[k] + 2 * pal[3 + k]) / 3; }
      else { pal[6 + k] = (pal[k] + pal[3 + k]) / 2; pal[9 + k] = 0; }
    }
    for (let k = 0; k < 16; k++) {
      const c = (bits >>> (2 * k)) & 3, s = ((by + (k >> 2)) * w + bx + (k & 3)) * 4;
      px[s] = Math.round(pal[c * 3]); px[s + 1] = Math.round(pal[c * 3 + 1]); px[s + 2] = Math.round(pal[c * 3 + 2]); px[s + 3] = 255;
    }
  }
  return px;
}
