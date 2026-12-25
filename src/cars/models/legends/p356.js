// Porsche 356 B cabriolet of 1962, roof down, parked before Kvissentali tee 10 (Martin, 25 Dec 2026: "perhaps a new take on the 356 porsche model
// ... to make it more realistic. cabrio"). The other legends are drawn out of figures by classic.js; this one's body is all one curve, so it is a
// surface fitted to photographs of the real car and cut and dressed in Blender: tools/cars/p356 writes both files read here, the shapes (half of
// the car, the rest is its mirror image, and one wheel) and the one picture with the cockpit's leather and cloth, their soft shade laid in, the
// plate, the lamps' glass and the dials. Two sources, one print: MADE is theirs, so a new bake is fetched and its far form made again (light-lint).
// No name, crest or lettering on it, and a plate that begins with a nought, as no real one does.
import * as THREE from 'three';
import { canvasTex, assembleCar, tintPaint, palUV } from '../kit.js';

const MADE = '324e92de', FILE = '/data/cars/p356';
const NAVY = 0x1b2349;

const get = async (name) => {
  const r = await fetch(`${FILE}.${name}?v=${MADE}`);
  if (!r.ok) throw new Error(`${FILE}.${name}: ${r.status}`);
  return r;
};

// the shapes: each group a material, laid out as tools/cars/p356/pack.py says
function shapes(buf) {
  const n0 = new DataView(buf).getUint32(0, true), { box, groups } = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0)));
  const all = groups.reduce((s, g) => s + g[3], 0), painted = groups.reduce((s, g) => s + (g[0] === 'atlas' ? g[3] : 0), 0), corners = groups.reduce((s, g) => s + g[4], 0);
  let at = 4 + n0;
  // (a list of steps, its low bytes first, then its high ones; each group begins from nothing)
  const list = (n, wide, of) => {
    const low = new Uint8Array(buf, at, n), high = wide ? new Uint8Array(buf, at + n, n) : null, out = new Float32Array(n), mask = wide ? 65535 : 255;
    at += wide ? 2 * n : n;
    let i = 0;
    for (const m of of) for (let k = 0, v = 0; k < m; k++, i++) { v = (v + low[i] + (wide ? high[i] << 8 : 0)) & mask; out[i] = v; }
    return out;
  };
  const each = groups.map((g) => g[3]), inPicture = groups.filter((g) => g[0] === 'atlas').map((g) => g[3]);
  const axis = (k) => { const a = list(all, true, each), lo = box[k], d = (box[k + 3] - lo) / 65535; for (let i = 0; i < all; i++) a[i] = lo + a[i] * d; return a; };
  const way = () => { const a = list(all, false, each); for (let i = 0; i < all; i++) a[i] = (a[i] > 127 ? a[i] - 256 : a[i]) / 127; return a; };
  const share = () => { const a = list(painted, true, inPicture); for (let i = 0; i < painted; i++) a[i] /= 65535; return a; };
  const P = [axis(0), axis(1), axis(2)], N = [way(), way(), way()], U = [share(), share()], I = list(corners, true, groups.map((g) => g[4]));
  const out = {};
  let v = 0, u = 0, t = 0;
  for (const [mat, colour, twin, n, m] of groups) {
    const s = (out[mat] ||= new Shape()), uv = colour && palUV(colour);
    for (const side of twin ? [1, -1] : [1]) {
      const base = s.p.length / 3;
      for (let i = 0; i < n; i++) {
        s.p.push(side * P[0][v + i], P[1][v + i], P[2][v + i]); s.n.push(side * N[0][v + i], N[1][v + i], N[2][v + i]);
        s.uv.push(uv ? uv[0] : mat === 'atlas' ? U[0][u + i] : 0, uv ? uv[1] : mat === 'atlas' ? U[1][u + i] : 0);
      }
      for (let i = 0; i < m; i += 3) s.i.push(base + I[t + i], base + I[t + i + (side > 0 ? 1 : 2)], base + I[t + i + (side > 0 ? 2 : 1)]);
    }
    v += n; t += m;
    if (mat === 'atlas') u += n;
  }
  return out;
}
// what assembleCar asks of a part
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

// both files in, then the builder itself, which answers at once as every car's does (legendReady in ../index.js)
export async function readyP356() {
  const unpacked = async (r) => {
    const b = await r.arrayBuffer(), h = new Uint8Array(b, 0, 2);      // (a server that says the file is packed has it unpacked already)
    return h[0] === 0x1f && h[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
  };
  const [parts, picture] = await Promise.all([get('bin').then(unpacked).then(shapes), get('webp').then((r) => r.blob()).then((b) => createImageBitmap(b))]);
  let atlas = null;
  return function buildP356({ paint = NAVY } = {}) {
    atlas ||= canvasTex(512, 512, (g) => { g.drawImage(picture, 0, 0); picture.close(); });
    const { wheel, ...body } = parts;
    const car = assembleCar({
      id: 'p356', parts: body, tex: { atlas }, wheel: { soup: wheel },
      dims: { length: 4.0, width: 1.67, height: 1.17, wheelbase: 2.1, track: 1.3, trackFront: 1.326, wheelRadius: 0.318 },
    });
    tintPaint(car, 'p356', paint, { roughness: 0.3 });
    // (clear glass, not the kit's near-black: one looks through the screen into the cockpit. The kind the F40's glass over its lamps is, ../../carkinds.js)
    const glass = car.group.getObjectByName('p356_glass'), leather = car.group.getObjectByName('p356_atlas');
    glass.material = new THREE.MeshStandardMaterial({ color: 0xdfe8ea, transparent: true, opacity: 0.2, roughness: 0.04, metalness: 0 });
    glass.castShadow = false;
    leather.material.roughness = 0.62; leather.material.metalness = 0; leather.receiveShadow = true;
    return car;
  };
}
