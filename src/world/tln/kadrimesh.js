// Kadriorg's own building kit (the palace, its pavilions and the flower garden: kadripalace.js, kadriorg.js).
// Everything is built in the garden's frame, a out from the palace's garden front along its axis (east), y up,
// b along the front (south), and turned into the map's x and z once at the end. One merged geometry per mesh with
// positions, normals, a picture's u and v and a colour: a plain coloured piece takes the picture's white corner, a
// painted one (a window bay, a bed) its own part of the picture, so the whole palace is one drawing.
//
// An atlas is painted in metres: tiles of w x h metres at ppm pixels a metre (times paintScale on phones and weak
// computers), each given as a function painting into a canvas whose y runs UP from the tile's foot.
import * as THREE from 'three';

export const O = [-3105.1, 2775.7], A = [0.9505, 0.3107], B = [-0.3107, 0.9505];
export const L = (a, b) => [O[0] + a * A[0] + b * B[0], O[1] + a * A[1] + b * B[1]];
export const frameOf = (x, z) => { const dx = x - O[0], dz = z - O[1]; return [dx * A[0] + dz * A[1], dx * B[0] + dz * B[1]]; };
export const YAW = Math.atan2(-A[1], A[0]);          // a Parts / solid yaw that turns local x onto a, local z onto b

const C = new THREE.Color();
export const lin = (hex) => { C.setHex(hex, THREE.SRGBColorSpace); return [C.r, C.g, C.b]; };

// ---------------------------------------------------------------- the atlas
export function atlas(tiles, ppm, scale, width = 1024) {
  // shelf packing, tallest first; 3 px of each tile's edge colour round it against bleeding
  const P = 3, k = ppm * scale, W = Math.round(width * scale);
  const list = Object.entries(tiles).map(([id, t]) => ({ id, ...t, pw: Math.ceil(t.w * k) + 2 * P, ph: Math.ceil(t.h * k) + 2 * P }));
  list.sort((p, q) => q.ph - p.ph);
  let x = 0, y = 0, row = 0;
  for (const t of list) {
    if (x + t.pw > W) { x = 0; y += row; row = 0; }
    t.px = x; t.py = y; x += t.pw; row = Math.max(row, t.ph);
  }
  const H = Math.ceil((y + row) / 4) * 4;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
  const uv = {};
  for (const t of list) {
    const x0 = t.px + P, y0 = t.py + P, w = t.pw - 2 * P, h = t.ph - 2 * P;
    uv[t.id] = [x0 / W, 1 - (y0 + h) / H, (x0 + w) / W, 1 - y0 / H];
  }
  // the white corner: the canvas is white where nothing is painted; one spot is kept for plain pieces
  uv.white = [(W - 2) / W, 2 / H, (W - 2) / W, 2 / H];
  return {
    canvas: cv, uv, W, H,
    // paint the tiles a few at a time (a generator for the work queue)
    *paint() {
      for (const t of list) {
        const x0 = t.px + P, y0 = t.py + P, w = t.pw - 2 * P, h = t.ph - 2 * P;
        g.save();
        g.beginPath(); g.rect(t.px, t.py, t.pw, t.ph); g.clip();
        g.translate(x0, y0 + h); g.scale(w / t.w, -h / t.h);
        // the edge colour out into the margin
        if (t.bg) { g.fillStyle = t.bg; g.fillRect(-P / k, -P / k, t.w + 2 * P / k, t.h + 2 * P / k); }
        t.paint(g, t.w, t.h);
        g.restore();
        yield;
      }
    },
  };
}

// ---------------------------------------------------------------- the geometry
export class Kit {
  constructor(white) { this.P = []; this.N = []; this.U = []; this.C = []; this.white = white; this.inst = new Map(); }
  get tris() { return this.P.length / 9; }
  _v(p, n, u, v, c) { this.P.push(p[0], p[1], p[2]); this.N.push(n[0], n[1], n[2]); this.U.push(u, v); this.C.push(c[0], c[1], c[2]); }
  // a triangle with a flat normal; the corners turned to face `out` when given
  tri(p0, p1, p2, col, t0, t1, t2, out) {
    const ux = p1[0] - p0[0], uy = p1[1] - p0[1], uz = p1[2] - p0[2], vx = p2[0] - p0[0], vy = p2[1] - p0[1], vz = p2[2] - p0[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l = Math.hypot(nx, ny, nz) || 1;
    nx /= l; ny /= l; nz /= l;
    if (out && nx * out[0] + ny * out[1] + nz * out[2] < 0) { [p1, p2] = [p2, p1]; [t1, t2] = [t2, t1]; nx = -nx; ny = -ny; nz = -nz; }
    const n = [nx, ny, nz], w = this.white;
    t0 ||= [w[0], w[1]]; t1 ||= t0; t2 ||= t0;
    this._v(p0, n, t0[0], t0[1], col); this._v(p1, n, t1[0], t1[1], col); this._v(p2, n, t2[0], t2[1], col);
  }
  // a quad p0 p1 p2 p3 (round its edge), facing `out`; uv a rect [u0, v0, u1, v1]: p0 takes (u0, v0), p1 (u1, v0),
  // p2 (u1, v1), p3 (u0, v1)
  quad(p0, p1, p2, p3, col, uv, out) {
    const r = uv || [this.white[0], this.white[1], this.white[0], this.white[1]];
    const t0 = [r[0], r[1]], t1 = [r[2], r[1]], t2 = [r[2], r[3]], t3 = [r[0], r[3]];
    this.tri(p0, p1, p2, col, t0, t1, t2, out);
    this.tri(p0, p2, p3, col, t0, t2, t3, out);
  }
  // a box along the frame's axes: a0..a1, y0..y1, b0..b1; skip: a set of faces left out ('a0', 'a1', 'y0', 'y1', 'b0', 'b1')
  box(a0, a1, y0, y1, b0, b1, col, skip = '') {
    const q = (f, p0, p1, p2, p3, out) => { if (!skip.includes(f)) this.quad(p0, p1, p2, p3, col, null, out); };
    q('a0', [a0, y0, b0], [a0, y0, b1], [a0, y1, b1], [a0, y1, b0], [-1, 0, 0]);
    q('a1', [a1, y0, b0], [a1, y0, b1], [a1, y1, b1], [a1, y1, b0], [1, 0, 0]);
    q('b0', [a0, y0, b0], [a1, y0, b0], [a1, y1, b0], [a0, y1, b0], [0, 0, -1]);
    q('b1', [a0, y0, b1], [a1, y0, b1], [a1, y1, b1], [a0, y1, b1], [0, 0, 1]);
    q('y1', [a0, y1, b0], [a1, y1, b0], [a1, y1, b1], [a0, y1, b1], [0, 1, 0]);
    q('y0', [a0, y0, b0], [a1, y0, b0], [a1, y0, b1], [a0, y0, b1], [0, -1, 0]);
  }
  // a box centred on (a, y, b), w along a, d along b, turned by `turn` (radians, from a towards b)
  tbox(a, y, b, w, h, d, col, turn = 0) {
    if (!turn) { this.box(a - w / 2, a + w / 2, y - h / 2, y + h / 2, b - d / 2, b + d / 2, col); return; }
    const c = Math.cos(turn), s = Math.sin(turn);
    const at = (u, v, yy) => [a + u * c - v * s, yy, b + u * s + v * c];
    const P = [];
    for (const [u, v] of [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]]) P.push([at(u, v, y - h / 2), at(u, v, y + h / 2)]);
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4, mid = [(P[i][0][0] + P[j][0][0]) / 2 - a, 0, (P[i][0][2] + P[j][0][2]) / 2 - b];
      this.quad(P[i][0], P[j][0], P[j][1], P[i][1], col, null, mid);
    }
    this.quad(P[0][1], P[1][1], P[2][1], P[3][1], col, null, [0, 1, 0]);
  }
  // a three.js geometry, scaled by (sx, sy, sz), turned by `turn` and moved to (a, y, b); its normals turned along
  geo(gm, a, y, b, col, turn = 0, sx = 1, sy = 1, sz = 1) {
    // (a shape used hundreds of times, a baluster: kept as copies of one shape on the card, not merged)
    if (gm.userData.inst) {
      let l = this.inst.get(gm);
      if (!l) this.inst.set(gm, (l = []));
      l.push(a, y, b, turn, sx, sy, sz, col[0], col[1], col[2]);
      return;
    }
    const pos = gm.attributes.position.array, nor = gm.attributes.normal.array, idx = gm.index ? gm.index.array : null;
    const n = idx ? idx.length : pos.length / 3, c = Math.cos(turn), s = Math.sin(turn), w = this.white;
    for (let i = 0; i < n; i++) {
      const k = (idx ? idx[i] : i) * 3;
      const x = pos[k] * sx, yy = pos[k + 1] * sy, z = pos[k + 2] * sz;
      this.P.push(a + x * c - z * s, y + yy, b + x * s + z * c);
      const nx = nor[k] / sx, ny = nor[k + 1] / sy, nz = nor[k + 2] / sz, l = Math.hypot(nx, ny, nz) || 1;
      this.N.push((nx * c - nz * s) / l, ny / l, (nx * s + nz * c) / l);
      this.U.push(w[0], w[1]);
      this.C.push(col[0], col[1], col[2]);
    }
  }
  // the map's x and z from the frame, and a mesh
  mesh(mat) {
    const insts = this.instances(mat);
    if (!this.P.length) {
      if (!insts.length) return null;
      const o = new THREE.Object3D();
      o.matrixAutoUpdate = false;
      for (const m of insts) o.add(m);
      return o;
    }
    const P = new Float32Array(this.P), N = new Float32Array(this.N);
    for (let i = 0; i < P.length; i += 3) {
      const a = P[i], b = P[i + 2], na = N[i], nb = N[i + 2];
      P[i] = O[0] + a * A[0] + b * B[0]; P[i + 2] = O[1] + a * A[1] + b * B[1];
      N[i] = na * A[0] + nb * B[0]; N[i + 2] = na * A[1] + nb * B[1];
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.U), 2));
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.C), 3));
    g.computeBoundingSphere();
    this.P = this.N = this.U = this.C = [];
    const m = new THREE.Mesh(g, mat);
    m.matrixAutoUpdate = false;
    for (const im of insts) m.add(im);       // (shown and hidden with it)
    return m;
  }
  // the copies of shared shapes, one InstancedMesh each, in the map's x and z; their colours per copy
  instances(mat) {
    const out = [], M = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), C = new THREE.Color();
    for (const [gm, l] of this.inst) {
      const n = l.length / 10, im = new THREE.InstancedMesh(gm, mat, n);
      for (let i = 0; i < n; i++) {
        const o = i * 10, a = l[o], b = l[o + 2];
        // (the frame's turn is the map's turn less the frame's own: yaw of the a axis is atan2(-A[1], A[0]))
        Q.setFromAxisAngle(Y, Math.atan2(-A[1], A[0]) - l[o + 3]);
        V.set(O[0] + a * A[0] + b * B[0], l[o + 1], O[1] + a * A[1] + b * B[1]);
        S.set(l[o + 4], l[o + 5], l[o + 6]);
        im.setMatrixAt(i, M.compose(V, Q, S));
        im.setColorAt(i, C.setRGB(l[o + 7], l[o + 8], l[o + 9], THREE.LinearSRGBColorSpace));
      }
      im.matrixAutoUpdate = false;
      im.computeBoundingSphere();
      out.push(im);
    }
    this.inst = new Map();
    return out;
  }
}

// a turned baluster, 0.72 m (shared): `seg` sides round
const BALS = new Map();
export function baluster(seg) {
  if (!BALS.has(seg)) {
    // (one shape on the graphics card, drawn where each baluster stands: some 1500 of them at the palace and the garden)
    const prof = [[0.09, 0], [0.09, 0.08], [0.055, 0.13], [0.11, 0.33], [0.05, 0.56], [0.09, 0.64], [0.09, 0.72], [0, 0.72]];
    const g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), seg);
    g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3).fill(1), 3));
    g.userData.inst = true;
    BALS.set(seg, g);
  }
  return BALS.get(seg);
}

// A balustrade from (a0, b0) to (a1, b1) standing on y0 (a function of the run t in 0..1, or a number): plinth,
// balusters every 0.26 m, pedestals every `every` metres, the rail; returns nothing. `fine` takes the balusters
// (a second kit, drawn only near), `k` the rest.
export function balustrade(k, fine, seg, a0, b0, a1, b1, y0, col, every = 3.2, h = 0.95) {
  const len = Math.hypot(a1 - a0, b1 - b0), da = (a1 - a0) / len, db = (b1 - b0) / len, turn = Math.atan2(db, da);
  const at = (t) => (typeof y0 === 'function' ? y0(t) : y0);
  const np = Math.max(1, Math.round(len / every));
  // the plinth and the rail, in pieces as long as the pedestals' spacing (they follow a slope)
  for (let i = 0; i < np; i++) {
    const t0 = i / np, t1 = (i + 1) / np, tm = (t0 + t1) / 2, y = at(tm), l = len / np;
    const ca = a0 + da * len * tm, cb = b0 + db * len * tm;
    k.tbox(ca, y + 0.07, cb, l, 0.14, 0.34, col, turn);
    k.tbox(ca, y + h - 0.07, cb, l, 0.12, 0.36, col, turn);
    // balusters between the pedestals
    const n = Math.max(1, Math.floor((l - 0.42) / 0.26));
    for (let j = 0; j < n; j++) {
      const d = len * t0 + 0.21 + (j + 0.5) * ((l - 0.42) / n);
      fine.geo(baluster(seg), a0 + da * d, at(d / len) + 0.14, b0 + db * d, col, 0, 1, (h - 0.26) / 0.72, 1);
    }
  }
  for (let i = 0; i <= np; i++) {
    const t = i / np, y = at(t);
    k.tbox(a0 + da * len * t, y + h / 2 + 0.02, b0 + db * len * t, 0.42, h + 0.04, 0.42, col, turn);
    k.tbox(a0 + da * len * t, y + h + 0.06, b0 + db * len * t, 0.5, 0.08, 0.5, col, turn);
  }
}
