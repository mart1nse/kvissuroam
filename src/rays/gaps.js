// Where the crowns let the sun through (NEW_RAYS in src/city.js). A wood seen from the sun has holes: between the sprays, between two
// trees, some hand-wide ones together where a crown is thin and none where it is thick. Two trees behind one another close each
// other's own, so the holes each tree has for itself (src/trees/shade.js) are gone two trees deep, and every ray of light with
// them. So there is one pattern across the sun's way for whatever stands on a sun's line: what comes through the first crown comes
// through the last, lies on the ground as a patch of sun and stands in the air between as a ray. The picture of the crowns
// (canopy.js) and the sun's own shadow of the trees (src/trees/shade.js, on a computer) read this one picture, so a ray ends on its patch.
//
// 96 m a side, 512 pixels, one byte each (how much of the leaves stays: 0 a hole), every edge wraps. Worked out on the page in some milliseconds.
import * as THREE from 'three';

export const GAP_TILE = 96;
const PX = 512, M = GAP_TILE / PX;

// tex the picture; u, v: a point of the map's place in it (three figures for x, y, z and one to add), set by canopy.js as the sun stands
export const GAPS = { tex: { value: null }, u: { value: new THREE.Vector4() }, v: { value: new THREE.Vector4() } };

function holes() {
  const px = new Uint8Array(PX * PX).fill(255);
  let seed = 20261224;
  const rnd = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
  // (one hole: a round one gone ragged, soft over its rim; its outline swings three times and twice round it)
  const hole = (x, y, r) => {
    const p3 = rnd() * 6.28, s3 = 0.17 * Math.sin(p3), c3 = 0.17 * Math.cos(p3), k2 = 0.22 * (rnd() - 0.5), long = 1 + 0.5 * rnd(), an = rnd() * 3.14, c = Math.cos(an) / long, s = Math.sin(an) / long, c1 = c * long, s1 = s * long;
    const R = Math.ceil(r * long * 1.3 / M), x0 = Math.floor(x / M), y0 = Math.floor(y / M), far = (r * 1.45) * (r * 1.45);
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
      const dx = (x0 + i + 0.5) * M - x, dy = (y0 + j + 0.5) * M - y, a = dx * c + dy * s, b = dy * c1 - dx * s1, q = a * a + b * b;
      if (q >= far) continue;
      const l = Math.sqrt(q) || 1e-6, u = a / l, w = b / l;
      const d = l / r * (1 + (3 * w - 4 * w * w * w) * c3 + (4 * u * u * u - 3 * u) * s3 + 2 * u * w * k2), k = Math.min(1, Math.max(0, (d - 0.72) / 0.42));
      if (k >= 1) continue;
      const o = ((y0 + j) & (PX - 1)) * PX + ((x0 + i) & (PX - 1)), v = 255 * k * k * (3 - 2 * k);
      if (v < px[o]) px[o] = v;
    }
  };
  // thin places in the wood, some 9 m apart, so nearly every crown has one, each with a few wide holes and many small ones round them
  const NET = 11, W = GAP_TILE / NET;
  for (let g = 0; g < NET * NET; g++) {
    const x = (g % NET + 0.15 + 0.7 * rnd()) * W, y = ((g / NET | 0) + 0.15 + 0.7 * rnd()) * W, open = rnd(), R = 2.2 + 3.4 * open;
    const put = (n, r0, r1, far) => { for (let k = 0; k < n; k++) { const an = rnd() * 6.28, d = R * far * Math.sqrt(rnd()); hole(x + Math.cos(an) * d, y + Math.sin(an) * d, r0 + (r1 - r0) * rnd()); } };
    put(1 + Math.round(2 * open), 0.52, 1.0, 0.8); put(3 + Math.round(5 * open), 0.27, 0.52, 1.0); put(7 + Math.round(10 * open), 0.16, 0.30, 1.25);
  }
  // and single ones everywhere
  for (let k = 0; k < 620; k++) hole(rnd() * GAP_TILE, rnd() * GAP_TILE, 0.15 + 0.32 * rnd() * rnd());
  return px;
}

export function gapsReady() {
  if (GAPS.tex.value) return GAPS;
  const t = new THREE.DataTexture(holes(), PX, PX, THREE.RedFormat, THREE.UnsignedByteType);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.unpackAlignment = 1;
  t.name = 'where the crowns let the sun through'; t.needsUpdate = true;
  GAPS.tex.value = t;
  return GAPS;
}
