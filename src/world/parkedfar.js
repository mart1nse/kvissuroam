// A parked car's two far forms ready-made, one small file a kind (public/data/parked/<kind>.bin), for phones (Martin, 24 Dec 2026: "review the
// start as well, the chrome crashe issues on iPhone 13"). A phone built them itself: from 8 s after DRIVE on, one kind of car after another, the
// whole car was cut and painted in the car worker, some 100 MB thrown away a kind, only to be thinned to the 3,200 triangles that nearly
// every parked car is ever seen as, and until its turn came the bays stood empty. Now they are fetched (30 to 60 KB a kind), stand there
// from the start, and a kind is built whole only when one of its cars is near (src/world/parked.js, `fillNear`).
// The files are the worker's own far forms, written down by node tools/bake/parked-lods.mjs (dev server): run it after a change to a parked car's
// model, or it would be another car from afar than close up. light-lint says so. `?parkedfiles=0` builds them as before.
import * as THREE from 'three';

export const PHONE_TRIS = 3200, PHONE_LOW = 450;      // triangles of the far form and of the very far one on a phone (a bus 0.85 of the first)

// how a parked car is built (the builders' own options: no roof rack, the drawn body and not the scanned one)
export const PARKED_OPTS = { passat: { scan: false }, audi200: { scan: false }, enyaq: { rack: false }, w201: { scan: false }, gt3rs: { scan: false }, f40: { scan: false } };
// the kinds that stand parked in some city; the bus wears its city's livery
const KINDS = new Set(['accord', 'audi200', 'bz4x', 'ceedsw', 'cgt', 'crv', 'enyaq', 'f31', 'f40', 'gt3rs', 'impreza', 'm3', 'mazda6', 'merce', 'mercglc',
  'model3', 'modely', 'passat', 'rav4', 'rocket', 'w201', 'bus-tartu', 'bus-tallinn', 'bus-parnu',
  // (the legends of Finnish car culture, src/cars/models/legends)
  'datsun100a', 'volvo240', 'amazon', 'escort2', 'ae86', 'saab96', 'saab900', 'evo6', 'delta', 'belair', 'mustang', 'e30', 'w123', 'r32', 'kupla', 'lada', 'hiace',
  // (its tuners and drifters)
  's14', 's14d', 'e36', 'e36d', 'golf2', 'supra', 'civic', 'rx7', 'rx7d', 's2', 'v940', 'v940d', 'sierra',
  // (the old cars made in Riga, and the big saloon of those years: no apostrophe here, tools/bake/parked-lods.mjs reads this list)
  'raf977', 'raf2203', 'raf2203a', 'volga',
  // (the open 356 at the start)
  'p356']);
export const farKinds = () => [...KINDS];
// the file's name for a kind on this city's page, null where there is none
export function farName(id, city) {
  const name = id === 'bus' ? `bus-${city === 'tallinn' || city === 'parnu' ? city : 'tartu'}` : id;
  return KINDS.has(name) ? name : null;
}

// One file: its head's length (4 bytes), the head (JSON), then for each corner its place (3 x 16 bits over the car's box), its way (3 signed
// bytes), its colour (3 bytes, as a screen has them) and the number of its finish in the head's list; the two lists of triangles (16 bits).
const toScreen = (v) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055), toLight = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);

// d: what the car worker makes of a parked car (packParked in parkedbake.js)
export function packFar(d) {
  const P = d.lod.attrs.position.array, N = d.lod.attrs.normal.array, C = d.lod.attrs.color.array, M = d.lod.attrs.aMat.array, n = P.length / 3, box = d.lod.box;
  if (n > 65535) throw new Error('too many corners');
  const low = d.lowIndex || new Uint16Array(0), finish = [], kinds = new Map();
  const head0 = { n, tri: d.lodIndex.length, low: low.length, box, sphere: d.lod.sphere, size: d.size, wheelbase: d.wheelbase, track: d.track, own: d.own, finish };
  const place = new Uint16Array(n * 3), rest = new Uint8Array(n * 7), way = new Int8Array(rest.buffer);
  for (let i = 0; i < n; i++) {
    const l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1;
    for (let k = 0; k < 3; k++) {
      place[i * 3 + k] = Math.round((P[i * 3 + k] - box[k]) / (box[k + 3] - box[k] || 1) * 65535);
      way[i * 7 + k] = Math.round(N[i * 3 + k] / l * 127);
      rest[i * 7 + 3 + k] = Math.round(toScreen(Math.min(1, Math.max(0, C[i * 3 + k]))) * 255);
    }
    const m = [M[i * 3], +M[i * 3 + 1].toFixed(3), +M[i * 3 + 2].toFixed(3)], key = m.join();
    if (!kinds.has(key)) { kinds.set(key, finish.length); finish.push(m); }
    rest[i * 7 + 6] = kinds.get(key);
  }
  if (finish.length > 256) throw new Error('too many finishes');
  let head = JSON.stringify(head0, (k, v) => (typeof v === 'number' && !Number.isInteger(v) ? +v.toFixed(5) : v));
  head += ' '.repeat((4 - (new TextEncoder().encode(head).length % 4)) % 4);
  const h = new TextEncoder().encode(head), even = (n * 7 + 1) & ~1, out = new Uint8Array(4 + h.length + place.byteLength + even + (head0.tri + head0.low) * 2);
  new DataView(out.buffer).setUint32(0, h.length, true);
  let at = 4; out.set(h, at); at += h.length;
  out.set(new Uint8Array(place.buffer), at); at += place.byteLength;
  out.set(rest, at); at += even;
  out.set(new Uint8Array(Uint16Array.from(d.lodIndex).buffer), at); at += head0.tri * 2;
  out.set(new Uint8Array(Uint16Array.from(low).buffer), at);
  return out;
}

const LIGHT = new Float32Array(256).map((_, i) => toLight(i / 255));
// { lod, low, own, size, wheelbase, track }: the shapes as the far material reads them (position, normal, color, aMat)
export function unpackFar(buf) {
  const hl = new DataView(buf).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), n = h.n;
  let at = 4 + hl;
  const place = new Uint16Array(buf, at, n * 3); at += n * 6;
  const rest = new Uint8Array(buf, at, n * 7), way = new Int8Array(buf, at, n * 7); at += (n * 7 + 1) & ~1;
  const p = new Float32Array(n * 3), q = new Int8Array(n * 4), c = new Float32Array(n * 3), m = new Uint8Array(n * 4), b = h.box;
  for (let i = 0; i < n; i++) {
    const f = h.finish[rest[i * 7 + 6]];
    for (let k = 0; k < 3; k++) {
      p[i * 3 + k] = b[k] + place[i * 3 + k] / 65535 * (b[k + 3] - b[k]);
      q[i * 4 + k] = way[i * 7 + k];
      c[i * 3 + k] = LIGHT[rest[i * 7 + 3 + k]];
      m[i * 4 + k] = Math.round(f[k] * 255);
    }
  }
  const sphere = new THREE.Sphere(new THREE.Vector3(h.sphere[0], h.sphere[1], h.sphere[2]), h.sphere[3]);
  const box = new THREE.Box3(new THREE.Vector3(b[0], b[1], b[2]), new THREE.Vector3(b[3], b[4], b[5]));
  // (a colour of four figures would be a see-through one to three.js, another program)
  const attrs = { position: new THREE.BufferAttribute(p, 3), normal: new THREE.BufferAttribute(q, 4, true), color: new THREE.BufferAttribute(c, 3), aMat: new THREE.BufferAttribute(m, 4, true) };
  const shape = (from, count) => {
    const g = new THREE.BufferGeometry();
    for (const [k, a] of Object.entries(attrs)) g.setAttribute(k, a);
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf.slice(from, from + count * 2)), 1));
    g.boundingSphere = sphere; g.boundingBox = box;
    return g;
  };
  const lod = shape(at, h.tri);
  return { lod, low: h.low ? shape(at + h.tri * 2, h.low) : lod, own: h.own, size: h.size, wheelbase: h.wheelbase, track: h.track };
}
