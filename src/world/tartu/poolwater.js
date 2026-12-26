// The water of a pool a car drives through (Aura, src/world/tartu/halls.js): a sheet a hand over the pool's floor with the net of light that
// ripples throw, one small picture painted once, drifting. A kind of material the page has already (a picture, see-through), so no program more.
import * as THREE from 'three';

const N = 256, CELLS = 7;
let mat = null, tex = null;
// (how near a point is to the second nearest of a square's points less the nearest: 0 on the lines between their cells, which is where light gathers)
function net(D) {
  const P = [];
  for (let i = 0; i < CELLS * CELLS; i++) { const a = Math.sin(i * 127.1 + 3.7) * 43758.5453, b = Math.sin(i * 269.5 + 1.3) * 24634.6345; P.push(a - Math.floor(a), b - Math.floor(b)); }
  for (let y = 0, o = 0; y < N; y++) for (let x = 0; x < N; x++, o += 4) {
    const s = (2 * Math.PI) / N, u = (x / N) * CELLS + 0.22 * Math.sin(y * s * 3) + 0.1 * Math.sin(x * s * 5), v = (y / N) * CELLS + 0.22 * Math.sin(x * s * 2 + 1) + 0.1 * Math.sin(y * s * 4);
    const cu = Math.floor(u), cv = Math.floor(v);
    let a = 9, b = 9;
    for (let j = cv - 1; j <= cv + 1; j++) for (let i = cu - 1; i <= cu + 1; i++) {
      const k = (((j % CELLS) + CELLS) % CELLS) * CELLS + (((i % CELLS) + CELLS) % CELLS), du = i + P[k * 2] - u, dv = j + P[k * 2 + 1] - v, d = Math.sqrt(du * du + dv * dv);
      if (d < a) { b = a; a = d; } else if (d < b) b = d;
    }
    const line = Math.max(0, 1 - (b - a) * 3.4), l = line * line;
    D[o] = 116 + 139 * l; D[o + 1] = 205 + 48 * l; D[o + 2] = 214 + 38 * l; D[o + 3] = 86 + 120 * l;
  }
}
export function poolWater() {
  if (mat) return mat;
  const c = document.createElement('canvas');
  c.width = c.height = N;
  const g = c.getContext('2d'), im = g.createImageData(N, N);
  net(im.data); g.putImageData(im, 0, 0);
  tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, vertexColors: true });
  return mat;
}
// (every frame that a pool is near: the net goes slowly along and sways)
export function driftPools(t) { if (tex) tex.offset.set(t * 0.021 + 0.03 * Math.sin(t * 0.7), 0.035 * Math.sin(t * 0.43)); }
