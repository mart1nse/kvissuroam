// A small body of noise, one picture of 32 x 32 x 32 points that tiles every way (64 KB): soft billows in its red, rounder clots in its
// green. What drifts as a body reads it (the damp air of a street, src/streetair.js; steam, src/world/steam.js): read twice at two sizes and moved
// two ways it never shows that it repeats, and a read costs a pixel far less than noise worked out there. Made once on the page, in steps
// (`yield* mistNoiseSteps()` in a queued job: some 25 ms in all), and shared by all who ask.
import * as THREE from 'three';

const N = 32;
export const MIST_NOISE = { value: null };

function hash(x, y, z, s) { let h = (x * 374761393 + y * 668265263 + z * 1274126177 + s * 974634777) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
const smooth = (t) => t * t * (3 - 2 * t);
// one layer of the billows: value noise of p cells to a side, added into `out`
function layer(out, k, z, p, s, w) {
  const c = p / N, fz = z * c, z0 = Math.floor(fz), tz = smooth(fz - z0), z1 = (z0 + 1) % p;
  for (let y = 0; y < N; y++) {
    const fy = y * c, y0 = Math.floor(fy), ty = smooth(fy - y0), y1 = (y0 + 1) % p;
    for (let x = 0; x < N; x++) {
      const fx = x * c, x0 = Math.floor(fx), tx = smooth(fx - x0), x1 = (x0 + 1) % p;
      const a = hash(x0, y0, z0, s) * (1 - tx) + hash(x1, y0, z0, s) * tx, b = hash(x0, y1, z0, s) * (1 - tx) + hash(x1, y1, z0, s) * tx;
      const d = hash(x0, y0, z1, s) * (1 - tx) + hash(x1, y0, z1, s) * tx, e = hash(x0, y1, z1, s) * (1 - tx) + hash(x1, y1, z1, s) * tx;
      out[k + y * N + x] += w * ((a * (1 - ty) + b * ty) * (1 - tz) + (d * (1 - ty) + e * ty) * tz);
    }
  }
}
// the clots: how near the nearest of p to the third points strewn is
function clots(out, k, z, p, s) {
  const c = p / N;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const fx = x * c, fy = y * c, fz = z * c, x0 = Math.floor(fx), y0 = Math.floor(fy), z0 = Math.floor(fz);
    let m = 9;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let l = -1; l <= 1; l++) {
      const a = (x0 + i + p) % p, b = (y0 + j + p) % p, d = (z0 + l + p) % p;
      const dx = x0 + i + hash(a, b, d, s) - fx, dy = y0 + j + hash(a, b, d, s + 1) - fy, dz = z0 + l + hash(a, b, d, s + 2) - fz, q = dx * dx + dy * dy + dz * dz;
      if (q < m) m = q;
    }
    out[k + y * N + x] = Math.max(0, 1 - Math.sqrt(m));
  }
}
let made = false;
export function* mistNoiseSteps() {
  if (made) return;
  made = true;
  const a = new Float32Array(N * N * N), b = new Float32Array(N * N * N);
  for (let z = 0; z < N; z++) {
    const k = z * N * N;
    layer(a, k, z, 4, 1, 0.56); layer(a, k, z, 8, 2, 0.29); layer(a, k, z, 16, 3, 0.15);
    clots(b, k, z, 6, 11);
    if (z % 2) yield;
  }
  const out = new Uint8Array(N * N * N * 2);
  // (drawn out to the whole of a byte)
  let lo = 9, hi = -9, lb = 9, hb = -9;
  for (let i = 0; i < a.length; i++) { lo = Math.min(lo, a[i]); hi = Math.max(hi, a[i]); lb = Math.min(lb, b[i]); hb = Math.max(hb, b[i]); }
  for (let i = 0; i < a.length; i++) { out[i * 2] = 255 * (a[i] - lo) / (hi - lo); out[i * 2 + 1] = 255 * (b[i] - lb) / (hb - lb); }
  const t = new THREE.Data3DTexture(out, N, N, N);
  t.format = THREE.RGFormat; t.type = THREE.UnsignedByteType; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true;
  MIST_NOISE.value = t;
}
