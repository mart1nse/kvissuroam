// What every railway of the game is drawn with (Tapa's, src/world/tapa/rails.js; Helsinki's, src/world/hel/rails.js): corners put together a piece at a
// time, as one shape for the card, and the beds' one painted picture.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { bytes3, cardOnly } from './cardonly.js';

export const lin = (hex) => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
export const RUST = lin(0x7d5f54), STEEL = lin(0xb4b1b6), RUBBER = lin(0x5b5760), ZINC = lin(0xa9aeb4), ZINC_DARK = lin(0x8a8f97), CLAY = lin(0x7b4f45), FOOT = lin(0xb4ada4);

// corners and triangles put together a piece at a time
export function strip() {
  const S = { p: [], q: [], c: [], uv: [], i: [], n: 0 };
  S.add = (x, y, z, nx, ny, nz, r, g, b, u = 0, v = 0) => { S.p.push(x, y, z); S.q.push(nx, ny, nz); S.c.push(r, g, b); S.uv.push(u, v); return S.n++; };
  // a square bar from a to b, t from its middle to a side, its ends open
  S.bar = (a, b, t, [r, g, bl]) => {
    let dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
    const L = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    dx /= L; dy /= L; dz /= L;
    let sx = dz, sy = 0, sz = -dx;                               // (one side level, or along x where the bar is upright)
    const l = Math.sqrt(sx * sx + sz * sz);
    if (l < 0.05) { sx = 1; sz = 0; } else { sx /= l; sz /= l; }
    const ux = dy * sz - dz * sy, uy = dz * sx - dx * sz, uz = dx * sy - dy * sx;
    for (const [e, f] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
      const nx = sx * e + ux * f, ny = sy * e + uy * f, nz = sz * e + uz * f, wx = -sx * f + ux * e, wy = -sy * f + uy * e, wz = -sz * f + uz * e, k = S.n;
      for (const [q, o] of [[a, -1], [a, 1], [b, 1], [b, -1]]) S.add(q[0] + (nx + wx * o) * t, q[1] + (ny + wy * o) * t, q[2] + (nz + wz * o) * t, nx, ny, nz, r, g, bl);
      S.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
    }
  };
  return S;
}

// as one shape about x0, z0: normals four signed bytes, colours four bytes, places as they are
// (cut: its list of triangles stays on the page, for what is taken out of it later: src/world/loosecut.js)
export function shape(S, x0, z0, uv = false, cut = false) {
  const n = S.n, g = new THREE.BufferGeometry(), p = new Float32Array(n * 3), q = new Int8Array(n * 4), c = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    p[3 * i] = S.p[3 * i] - x0; p[3 * i + 1] = S.p[3 * i + 1]; p[3 * i + 2] = S.p[3 * i + 2] - z0;
    for (let k = 0; k < 3; k++) { q[4 * i + k] = Math.round(S.q[3 * i + k] * 127); c[4 * i + k] = Math.round(Math.min(1, S.c[3 * i + k]) * 255); }
  }
  g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', bytes3(q)); g.setAttribute('color', bytes3(c));
  if (uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(S.uv), 2));
  g.setIndex(new THREE.BufferAttribute(new (n < 65536 ? Uint16Array : Uint32Array)(S.i), 1));
  g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
  cardOnly(g, { index: !cut });
  return g;
}

// Squares of ground, `size` m a side, that are built in the queue once the car is within `near` of them (and the ground under their four corners is the
// real one) and go when it is past `far`. `make(i, j)`: a new square's own lists; `leave(c)`: it goes now; `build*(c)` returns its group.
export function squares(scene, world, name, { size, near, far, make, build, leave }) {
  const cells = new Map(), key = (i, j) => i * 4096 + j;
  let last = NaN, missing = false;
  const drop = (c) => { leave?.(c); scene.remove(c.group); c.group.traverse((o) => { if (o.geometry && !o.isInstancedMesh) o.geometry.dispose(); else if (o.isInstancedMesh) o.dispose(); }); c.group = null; c.built = false; };
  function* put(c) { const g = yield* build(c); scene.add(g); c.group = g; }
  return {
    at(x, z) {
      const i = Math.floor(x / size), j = Math.floor(z / size), k = key(i, j);
      let c = cells.get(k);
      if (!c) cells.set(k, c = { ...make(i, j), i, j, x0: (i + 0.5) * size, z0: (j + 0.5) * size, built: false, group: null });
      return c;
    },
    again() { last = NaN; },
    // (every frame: a look at its square's neighbours when the car goes into another 20 m, nothing else)
    update(car) {
      const here = Math.floor(car.x / 20) * 8192 + Math.floor(car.z / 20);
      if (here === last && !missing) return;
      last = here; missing = false;
      const r = Math.ceil(far / size) + 1, ci = Math.floor(car.x / size), cj = Math.floor(car.z / size);
      for (const c of cells.values()) if (c.group && (Math.abs(c.i - ci) > r || Math.abs(c.j - cj) > r)) drop(c);
      for (let i = ci - r; i <= ci + r; i++) for (let j = cj - r; j <= cj + r; j++) {
        const c = cells.get(key(i, j));
        if (!c) continue;
        const x = i * size, z = j * size, dx = Math.max(0, x - car.x, car.x - x - size), dz = Math.max(0, z - car.z, car.z - z - size), d = dx * dx + dz * dz;
        if (c.group && d > far * far) drop(c);
        else if (!c.built && d < near * near) {
          if (!(world.ready(x, z) && world.ready(x + size, z) && world.ready(x, z + size) && world.ready(x + size, z + size))) { missing = true; continue; }
          c.built = true;
          jobs.add(function* () { yield* put(c); }, name);
        }
      }
    },
    info: () => ({ cells: cells.size, built: [...cells.values()].filter((c) => c.group).length }),
  };
}

// the beds' one picture: 3.6 m across and 4.8 m along in each half, eight sleepers; broken granite with its rust, concrete sleepers with their
// fastenings on the left, wooden ones going to grass on the right; the rails themselves in it too, for afar. Its edges fray into the ground.
export function* bedPicture(N) {
  const W = N, H = N, cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d'), im = g.createImageData(W, H), D = im.data, half = W / 2, px = 3.6 / half, py = 4.8 / H;
  const cs = 0.062, cx = Math.round(3.6 / cs), cy = Math.round(4.8 / cs), jit = new Float32Array(cx * cy * 6);      // (a stone's place in its cell, its shade, its tint)
  let seed = 41;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < jit.length; i++) jit[i] = rnd();
  const blot = new Float32Array(16 * 16 * 2); for (let i = 0; i < blot.length; i++) blot[i] = rnd();
  const soft = (x, y, o) => { const a = ((x % 16) + 16) % 16, b = ((y % 16) + 16) % 16, i = Math.floor(a), j = Math.floor(b), f = a - i, h = b - j, F = f * f * (3 - 2 * f), K = h * h * (3 - 2 * h), q = (m, n) => blot[((n % 16) * 16 + (m % 16)) * 2 + o]; return (q(i, j) * (1 - F) + q(i + 1, j) * F) * (1 - K) + (q(i, j + 1) * (1 - F) + q(i + 1, j + 1) * F) * K; };
  function row(j) {
    for (let i = 0; i < W; i++) {
      const wood = i >= half ? 1 : 0, x = ((i % half) + 0.5) * px - 1.8, y = (j + 0.5) * py, X = (x + 1.8) / cs, Y = y / cs, gx = Math.floor(X), gy = Math.floor(Y);
      let d1 = 9, d2 = 9, who = 0;
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) {
        const m = Math.min(cx - 1, Math.max(0, gx + a)), n = (gy + b + cy) % cy, k = (n * cx + m) * 6 + wood * 3, dx = gx + a + jit[k] - X, dy = gy + b + jit[k + 1] - Y, d = dx * dx + dy * dy;
        if (d < d1) { d2 = d1; d1 = d; who = k; } else if (d < d2) d2 = d;
      }
      const edge = Math.min(1, (Math.sqrt(d2) - Math.sqrt(d1)) * 2.6), t = jit[who + 2], big = soft(x * 2.2 + 5, y * 16 / 4.8, wood), ax = Math.abs(x);
      let k = (0.5 + 0.34 * t + 0.16 * edge) * (0.62 + 0.38 * edge) * (0.86 + 0.28 * big), r = 176 * k, gr = 166 * k, b = 160 * k, al = 1;
      const rust = Math.max(0, 1 - Math.abs(ax - 0.76) / 0.55) * (0.24 + 0.4 * big); r *= 1 + 0.06 * rust; gr *= 1 - 0.13 * rust; b *= 1 - 0.24 * rust;
      if (wood) { const q = Math.min(1, Math.max(0, (soft(x * 3 + 9, y * 16 / 4.8 * 1, 0) * 0.7 + t * 0.5 - 0.5) * 2.6)); r += (112 - r) * 0.6 * q; gr += (124 - gr) * 0.6 * q; b += (84 - b) * 0.6 * q; al = 1 - 0.5 * q; }
      // (a sleeper: 0.6 m from the next, some under the stones in part)
      const q = ((y % 0.6) + 0.6) % 0.6 - 0.3, n = Math.floor(y / 0.6), wide = wood ? 0.115 + 0.012 * jit[n * 6] : 0.125 - 0.018 * Math.max(0, 1 - ax / 0.6), long = wood ? 1.32 + 0.05 * jit[n * 6 + 1] : 1.35, o = wood ? (jit[n * 6 + 2] - 0.5) * 0.05 : 0;
      const inside = Math.min(1, Math.min(wide - Math.abs(q - o), long - ax) / 0.014);
      if (inside > 0 && t * 0.8 + big * 0.5 < (wood ? 0.98 : 1.12)) {
        const lit = 0.9 + 0.1 * Math.min(1, (q - o + wide) / 0.05), s = wood ? (0.8 + 0.3 * Math.abs(Math.sin((q - o) * 210 + 2 * soft(x * 7, n * 3.1, 1))) * 0.6 + 0.12 * t) * lit : (0.95 + 0.07 * t) * lit * (1 - 0.1 * big);
        const R = wood ? 116 : 178, G = wood ? 102 : 173, B = wood ? 96 : 168;
        r += (R * s - r) * inside; gr += (G * s - gr) * inside; b += (B * s - b) * inside; al = Math.max(al, inside);
        const fx = Math.abs(ax - 0.76); if (fx < 0.17 && Math.abs(q - o) < 0.075) { const f = 0.62; r *= f; gr *= f * 0.94; b *= f * 0.9; }              // (what holds the rail)
      }
      const rail = Math.abs(ax - 0.76);
      if (rail < 0.075) { const top = rail < 0.036; r = top ? 176 : 98; gr = top ? 172 : 78; b = top ? 174 : 72; al = 1; } else if (rail < 0.13) { r *= 0.72; gr *= 0.7; b *= 0.7; }
      const out = 1.36 + 0.34 * big + 0.12 * (t - 0.5); al *= Math.min(1, Math.max(0, (out + 0.07 - ax) / 0.1));
      const z = (j * W + i) * 4; D[z] = r; D[z + 1] = gr; D[z + 2] = b; D[z + 3] = 255 * al;
    }
  }
  for (let j = 0; j < H; j++) { row(j); if (jobs.late()) yield; }
  yield;
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.name = 'tapa rail beds';
  yield 'frame';
  jobs.upload(t);
  yield;
  return t;
}
