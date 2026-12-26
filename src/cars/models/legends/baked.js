// A parked car that was made whole in Blender comes as two files, public/data/cars/<id>.bin (its shapes) and <id>.webp (its one picture), and this
// reads them for its builder (./p356.js, ./f31.js). The shapes are laid out as the car's own pack.py says (tools/cars/<id>): groups of one
// material each, a half and its mirror image written once, the wheel and what stands still beside it (`caliper`) once for all four.
import * as THREE from 'three';
import { palUV } from '../kit.js';

// the materials whose corners have a place in the picture; the others take one colour of the kit's palette, or none
const PICTURED = { atlas: true, head: true, tail: true };

function shapes(buf) {
  const n0 = new DataView(buf).getUint32(0, true), { box, groups } = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0)));
  const inPicture = groups.filter((g) => PICTURED[g[0]]).map((g) => g[3]), each = groups.map((g) => g[3]), sum = (l) => l.reduce((s, n) => s + n, 0);
  const all = sum(each), painted = sum(inPicture), corners = sum(groups.map((g) => g[4]));
  let at = 4 + n0;
  // (a list of steps, its low bytes first, then its high ones; each group begins from nothing)
  const list = (n, wide, of) => {
    const low = new Uint8Array(buf, at, n), high = wide ? new Uint8Array(buf, at + n, n) : null, out = new Float32Array(n), mask = wide ? 65535 : 255;
    at += wide ? 2 * n : n;
    let i = 0;
    for (const m of of) for (let k = 0, v = 0; k < m; k++, i++) { v = (v + low[i] + (wide ? high[i] << 8 : 0)) & mask; out[i] = v; }
    return out;
  };
  const axis = (k) => { const a = list(all, true, each), lo = box[k], d = (box[k + 3] - lo) / 65535; for (let i = 0; i < all; i++) a[i] = lo + a[i] * d; return a; };
  const way = () => { const a = list(all, false, each); for (let i = 0; i < all; i++) a[i] = (a[i] > 127 ? a[i] - 256 : a[i]) / 127; return a; };
  const share = () => { const a = list(painted, true, inPicture); for (let i = 0; i < painted; i++) a[i] /= 65535; return a; };
  const P = [axis(0), axis(1), axis(2)], N = [way(), way(), way()], U = [share(), share()], I = list(corners, true, groups.map((g) => g[4]));
  const out = {};
  let v = 0, u = 0, t = 0;
  for (const [mat, colour, twin, n, m] of groups) {
    const s = (out[mat] ||= new Shape()), uv = colour && palUV(colour), own = PICTURED[mat];
    for (const side of twin ? [1, -1] : [1]) {
      const base = s.p.length / 3;
      for (let i = 0; i < n; i++) {
        s.p.push(side * P[0][v + i], P[1][v + i], P[2][v + i]); s.n.push(side * N[0][v + i], N[1][v + i], N[2][v + i]);
        s.uv.push(uv ? uv[0] : own ? U[0][u + i] : 0, uv ? uv[1] : own ? U[1][u + i] : 0);
      }
      for (let i = 0; i < m; i += 3) s.i.push(base + I[t + i], base + I[t + i + (side > 0 ? 1 : 2)], base + I[t + i + (side > 0 ? 2 : 1)]);
    }
    v += n; t += m;
    if (own) u += n;
  }
  return out;
}
// what assembleCar (../kit.js) asks of a part
class Shape {
  constructor() { this.p = []; this.n = []; this.uv = []; this.i = []; }
  get tris() { return this.i.length / 3; }
  toGeometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setIndex(this.i);
    return g;
  }
}

// both files of a car: { parts: { paint, glass, pal, ..., wheel, caliper }, picture: an ImageBitmap }. made: the files' print, so a new bake is fetched
export async function bakedCar(id, made) {
  const get = async (name) => {
    const r = await fetch(`/data/cars/${id}.${name}?v=${made}`);
    if (!r.ok) throw new Error(`${id}.${name}: ${r.status}`);
    return r;
  };
  const unpacked = async (r) => {
    const b = await r.arrayBuffer(), h = new Uint8Array(b, 0, 2);      // (a server that says the file is packed has it unpacked already)
    return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
  };
  const [parts, picture] = await Promise.all([get('bin').then(unpacked).then(shapes), get('webp').then((r) => r.blob()).then((b) => createImageBitmap(b))]);
  return { parts, picture };
}
