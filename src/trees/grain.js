// Leaves for the far trees, one small picture for all kinds: a view (views.js) is some 15 cm a pixel, so from the near form's end to
// where that is a pixel of the screen a far crown was smooth, its rim round like a cloud's. This lies over it in the tree's own metres:
// how far out the leaf here stands (red, about a half: added to the cover, so the rim is leaves and not a line, and the deep ones are
// darker) and how light it is (green, about a half). Its own smaller copies come to the mean, so it is gone by itself further off.
import * as THREE from 'three';

let made = null;
export function leafGrain() {
  if (made) return made;
  const S = 128, top = new Float32Array(S * S), tone = new Float32Array(S * S); let seed = 77003;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let k = 0, n = 620; k < n; k++) {
    const cx = rnd() * S, cy = rnd() * S, a = rnd() * 6.283, c = Math.cos(a), s = Math.sin(a), long = 4.6 + 2.6 * rnd(), wide = long * (0.42 + 0.2 * rnd()), light = 0.25 + 0.6 * rnd(), z = (k + 1) / n;
    for (let j = -8; j <= 8; j++) for (let i = -8; i <= 8; i++) {
      const u = (i * c + j * s) / long, v = (j * c - i * s) / wide, d = u * u + v * v; if (d > 1) continue;
      const at = ((Math.floor(cy + j) + S) % S) * S + (Math.floor(cx + i) + S) % S;
      top[at] = z * (1 - 0.35 * d); tone[at] = light + (v > 0 ? 0.12 : -0.12) - 0.1 * d;      // (one half of a leaf leans to the light)
    }
  }
  const px = new Uint8Array(S * S * 2);
  for (const [list, o] of [[top, 0], [tone, 1]]) {
    let mean = 0, dev = 0; for (const x of list) mean += x; mean /= S * S; for (const x of list) dev += (x - mean) ** 2; dev = Math.sqrt(dev / (S * S));
    for (let i = 0; i < S * S; i++) px[i * 2 + o] = Math.max(0, Math.min(255, 127.5 + (list[i] - mean) / dev * 58));
  }
  const t = new THREE.DataTexture(px, S, S, THREE.RGFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.colorSpace = THREE.NoColorSpace; t.name = 'far trees: leaves'; t.needsUpdate = true;
  return (made = t);
}
