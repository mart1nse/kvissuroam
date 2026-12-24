// The lump that the map's hedges and bushes are made of (thousands, one for each half metre of a hedge, 12 triangles each) and a garden bush in
// metres with its foot at the origin, in a kind's own sprays (src/trees/skin.js): the lists such a mesh wants, light and all.
import * as THREE from 'three';

function random(seed) { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
class Sheets {
  constructor(centre, body) { this.p = []; this.uv = []; this.n = []; this.la = []; this.lb = []; this.idx = []; this.c = centre; this.body = body; }
  // a spray standing at (x, y, z), its middle there, turned by `az`, leaning back by `lean`; cell 0 to 3, `flip` its other side
  spray(x, y, z, w, h, az, lean, cell, flip) {
    const o = this.p.length / 3, sa = Math.sin(az), ca = Math.cos(az), cl = Math.cos(lean), sl = Math.sin(lean), u0 = (cell % 2) * 0.375, v0 = (cell >> 1) * 0.5, e = 5 / 1024;
    for (let i = 0; i < 4; i++) {
      const s = i % 2 ? 0.5 : -0.5, t = i > 1 ? 0.5 : -0.5, up = t * h * cl, out = t * h * sl;
      const X = x + s * w * ca + out * sa, Y = y + up, Z = z - s * w * sa + out * ca;
      this.p.push(X, Y, Z); this.uv.push(u0 + (((flip ? -s : s) + 0.5) * (0.375 - 2 * e) + e), (1 - (v0 + 0.5 - e - (t + 0.5) * (0.5 - 2 * e))) / 8);
      const [cx, cy, cz] = this.c, dx = X - cx, dy = (Y - cy) * 0.8 + 0.12, dz = Z - cz, l = Math.hypot(dx, dy, dz) || 1, nx = dx / l, ny = dy / l, nz = dz / l; this.n.push(nx, ny, nz);
      // (how much of each side's light reaches there: a round body, open above, its foot in the dark)
      const foot = Math.min(1, 0.25 + 0.95 * Math.max(0, Y) / this.body), side = (q) => Math.sqrt(Math.min(1, Math.max(0.04, 0.42 + 0.62 * q)) * foot);
      this.la.push(side(nx), side(-nx), side(nz), side(-nz)); this.lb.push(Math.sqrt(Math.min(1, 0.45 + 0.6 * ny) * foot), Math.sqrt((0.42 + 0.5 * Math.max(0, ny)) * foot + 0.06), 1, 128 / 255);
    }
    this.idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2);
  }
  geometry() {
    const g = new THREE.BufferGeometry(), b8 = (a) => Uint8Array.from(a, (x) => Math.round(Math.min(1, Math.max(0, x)) * 255));
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    const n = new Int8Array(this.n.length / 3 * 4); for (let i = 0; i < this.n.length / 3; i++) for (let k = 0; k < 3; k++) n[i * 4 + k] = Math.round(this.n[i * 3 + k] * 127);
    g.setAttribute('normal', new THREE.BufferAttribute(n, 4, true)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('la', new THREE.BufferAttribute(b8(this.la), 4, true)); g.setAttribute('lb', new THREE.BufferAttribute(b8(this.lb), 4, true)); g.setIndex(this.idx);
    g.computeBoundingBox(); g.computeBoundingSphere();
    return g;
  }
}
export function lumpGeometry() {
  const r = random(909), b = new Sheets([0, 0.35, 0], 0.8);
  for (let k = 0; k < 5; k++) { const az = k * 1.2566 + r() * 0.4, d = 0.2 + r() * 0.06; b.spray(Math.sin(az) * d, 0.5, Math.cos(az) * d, 1.10, 1.08, az, -0.22 + (r() - 0.5) * 0.2, k % 4, r() < 0.5); }
  b.spray(0, 0.90, 0, 1.08, 1.08, r() * 3, 1.25, 2, false);
  return b.geometry();
}
export function bushGeometry() {
  const r = random(606), b = new Sheets([0, 0.6, 0], 1.3), R = 1.25, top = 2.0; let k = 0;
  for (let i = 0; i < 22; i++) {
    const t = (i + 0.5) / 22, el = t * 1.45, az = i * 2.39996 + r() * 0.5, d = Math.cos(el) * R * (0.78 + r() * 0.17), y = 0.62 + Math.sin(el) * (top - 0.95), w = 0.95 + r() * 0.4;
    b.spray(Math.sin(az) * d, y, Math.cos(az) * d, w, w * 1.3, az + (r() - 0.5) * 1.2, -t * 0.8 + (r() - 0.5) * 0.5, k++ % 4, r() < 0.5);
  }
  for (let i = 0; i < 6; i++) { const az = r() * 6.283, d = r() * 0.5; b.spray(Math.sin(az) * d, 0.7 + r() * 0.6, Math.cos(az) * d, 1.0, 1.35, r() * 6.283, 0, k++ % 4, r() < 0.5); }
  return b.geometry();
}
