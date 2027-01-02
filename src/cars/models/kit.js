// Shared procedural car-building toolkit for LINNARING.
// Everything is generated in code: lofted body shells, surface-conforming decals
// (glass, lamps, trim, shut lines), wheels, canvas textures.
//
// Conventions: metres, +Y up, car FRONT toward -Z, right side of the car is +X.
import * as THREE from 'three';

const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (t) => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };

// ---------------------------------------------------------------- keyed curves
// Monotone cubic interpolation through [[x, v], ...]; numbers become constants.
export function keyed(keys) {
  if (typeof keys === 'number') return () => keys;
  if (typeof keys === 'function') return keys;
  const n = keys.length;
  if (n === 1) return () => keys[0][1];
  const xs = keys.map((k) => k[0]), ys = keys.map((k) => k[1]);
  const d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d[i] = (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]);
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (x) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i]
      + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

// ---------------------------------------------------------------- 2D paths
// Fillet the corners of a polyline/polygon. pts: [a, b, r?]; r falls back to opts.r.
export function fillet(pts, { closed = false, r = 0, seg = 5 } = {}) {
  const out = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const P = pts[i];
    const ri = P[2] !== undefined ? P[2] : r;
    if ((!closed && (i === 0 || i === n - 1)) || !(ri > 0)) { out.push([P[0], P[1]]); continue; }
    const A = pts[(i + n - 1) % n], B = pts[(i + 1) % n];
    const ax = A[0] - P[0], ay = A[1] - P[1], bx = B[0] - P[0], by = B[1] - P[1];
    const la = Math.hypot(ax, ay), lb = Math.hypot(bx, by);
    const dd = Math.min(ri, 0.45 * la, 0.45 * lb);
    if (dd < 1e-6) { out.push([P[0], P[1]]); continue; }
    const p0 = [P[0] + ax / la * dd, P[1] + ay / la * dd], p1 = [P[0] + bx / lb * dd, P[1] + by / lb * dd];
    for (let k = 0; k <= seg; k++) {
      const t = k / seg, u = 1 - t;
      out.push([u * u * p0[0] + 2 * u * t * P[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * P[1] + t * t * p1[1]]);
    }
  }
  return out;
}
export const rpoly = (pts, r = 0.02, seg = 4) => fillet(pts, { closed: true, r, seg });
export const rect = (a0, b0, a1, b1, r = 0, seg = 4) => {
  const p = [[a0, b0], [a1, b0], [a1, b1], [a0, b1]];
  return r > 0 ? rpoly(p, r, seg) : p;
};
// Thick polyline -> list of convex quads.
export function stroke(pts, width) {
  const out = [], h = width / 2;
  for (let i = 0; i < pts.length - 1; i++) {
    const [a0, b0] = pts[i], [a1, b1] = pts[i + 1];
    const dx = a1 - a0, dy = b1 - b0, l = Math.hypot(dx, dy);
    if (l < 1e-6) continue;
    const ex = dx / l * h, ey = dy / l * h, nx = -dy / l * h, ny = dx / l * h;
    out.push([[a0 - ex + nx, b0 - ey + ny], [a0 - ex - nx, b0 - ey - ny], [a1 + ex - nx, b1 + ey - ny], [a1 + ex + nx, b1 + ey + ny]]);
  }
  return out;
}
function area2(p) { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return s; }
// Grow (d > 0) or shrink a polygon by moving vertices along averaged edge normals.
export function grow(poly, d) {
  const n = poly.length, sgn = area2(poly) > 0 ? 1 : -1, out = [];
  for (let i = 0; i < n; i++) {
    const A = poly[(i + n - 1) % n], P = poly[i], B = poly[(i + 1) % n];
    let e1x = P[0] - A[0], e1y = P[1] - A[1], e2x = B[0] - P[0], e2y = B[1] - P[1];
    const l1 = Math.hypot(e1x, e1y) || 1, l2 = Math.hypot(e2x, e2y) || 1;
    let nx = e1y / l1 + e2y / l2, ny = -e1x / l1 - e2x / l2;
    const l = Math.hypot(nx, ny) || 1;
    out.push([P[0] + sgn * nx / l * d, P[1] + sgn * ny / l * d]);
  }
  return out;
}
function isConvex(p) {
  const n = p.length; let sign = 0;
  for (let i = 0; i < n; i++) {
    const a = p[i], b = p[(i + 1) % n], c = p[(i + 2) % n];
    const cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);
    if (Math.abs(cr) < 1e-12) continue;
    const s = cr > 0 ? 1 : -1;
    if (sign === 0) sign = s; else if (s !== sign) return false;
  }
  return true;
}
function convexPieces(poly) {
  let p = poly.map((q) => [q[0], q[1]]);
  if (area2(p) < 0) p.reverse();
  if (isConvex(p)) return [p];
  const v = p.map((q) => new THREE.Vector2(q[0], q[1]));
  return THREE.ShapeUtils.triangulateShape(v, []).map((t) => {
    const tri = [p[t[0]], p[t[1]], p[t[2]]];
    if (area2(tri) < 0) tri.reverse();
    return tri;
  });
}

// ---------------------------------------------------------------- palette
// One texture-palette material covers every plain (non-paint) surface type.
const PALETTE = {
  plastic: ['#0b0b0c', 0.62, 0.0],
  gloss: ['#040405', 0.18, 0.0],
  clad: ['#24262a', 0.78, 0.0],
  bumper: ['#141517', 0.6, 0.0],
  rubber: ['#0a0a0a', 0.92, 0.0],
  chrome: ['#eeeeee', 0.07, 1.0],
  alloy: ['#c2c5c9', 0.28, 1.0],
  mirroralloy: ['#dfe2e6', 0.27, 0.95],      // (polished alloy: the 190E's 15-spoke wheels)
  darkalloy: ['#34363a', 0.4, 1.0],
  steel: ['#8d8f92', 0.22, 1.0],
  line: ['#000000', 1.0, 0.0],
  well: ['#030303', 1.0, 0.0],
  disc: ['#5c5f63', 0.45, 1.0],
  silver: ['#cfd1d4', 0.3, 0.9],
  reflector: ['#8a0606', 0.2, 0.2],
  amber: ['#d07000', 0.25, 0.2],
  lens: ['#dfe3e6', 0.12, 0.6],
  darkglass: ['#07090b', 0.05, 0.9],
  gold: ['#c9a452', 0.34, 1.0],
  polished: ['#cfd2d6', 0.2, 1.0],
  whitealloy: ['#eceeee', 0.32, 0.15],     // (painted white rally wheels: the Focus WRC's OZs)
  gunmetal: ['#868a90', 0.3, 0.95],        // (the LFA's wheels, Martin 2026-12-05: "a bit more gunmetal" than the silver of his photos)
  satinblack: ['#18191c', 0.42, 0.5],      // (the Murciélago's black wheels)
  limegreen: ['#74c22c', 0.35, 0.1],       // (its green calipers)
  bronze: ['#7a6142', 0.45, 0.8],         // (the GT3 RS's satin bronze wheels, Martin's photos 6 Dec 2026)
  caliperyellow: ['#e2b80c', 0.35, 0.1],   // (its yellow calipers)
  cream: ['#efe2c2', 0.34, 0.1],           // (Riga's old minibuses: the cream over the coloured flank; the ambulance's red band and blue lamp)
  bandred: ['#b2181c', 0.34, 0.1],
  lampblue: ['#1c49b4', 0.15, 0.2],
  raplablue: ['#43a3d2', 0.4, 0.1],        // (the second colour of the town buses: Rapla's lower half, Helsinki's back, Riga's skirt)
  hslgrey: ['#dadedc', 0.4, 0.1],
  rigablue: ['#2a3d9c', 0.4, 0.1],
};
const PAL_NAMES = Object.keys(PALETTE);
export function palUV(name) {
  const i = PAL_NAMES.indexOf(name);
  if (i < 0) throw new Error('unknown palette entry ' + name);
  return [(i + 0.5) / PAL_NAMES.length, 0.5];
}
// palette entry under a palette u coordinate: [colour, roughness, metalness]
export const palAt = (u) => PALETTE[PAL_NAMES[Math.max(0, Math.min(PAL_NAMES.length - 1, Math.floor(u * PAL_NAMES.length)))]];
let _shared = null;
function sharedMaterials() {
  if (_shared) return _shared;
  const n = PAL_NAMES.length;
  const mk = (fn) => {
    const c = document.createElement('canvas'); c.width = n * 4; c.height = 4;
    const g = c.getContext('2d');
    PAL_NAMES.forEach((k, i) => { g.fillStyle = fn(PALETTE[k]); g.fillRect(i * 4, 0, 4, 4); });
    const t = new THREE.CanvasTexture(c);
    t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
    return t;
  };
  const col = mk((e) => e[0]); col.colorSpace = THREE.SRGBColorSpace;
  const orm = mk((e) => `rgb(255,${Math.round(e[1] * 255)},${Math.round(e[2] * 255)})`);
  orm.colorSpace = THREE.NoColorSpace;
  col.userData.shared = orm.userData.shared = true;
  _shared = {
    paint: new THREE.MeshPhysicalMaterial({
      color: 0x060607, metalness: 0.55, roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.035,
    }),
    glass: new THREE.MeshPhysicalMaterial({
      color: 0x0a0e12, metalness: 0.92, roughness: 0.035, envMapIntensity: 1.15,
      polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
    }),
    pal: new THREE.MeshStandardMaterial({
      map: col, roughnessMap: orm, metalnessMap: orm, roughness: 1, metalness: 1,
    }),
  };
  // (every car built on the page wears these, other players' too, and the tinted copies below are kept for the next
  // build of that car: a car change must not free them, see freeModel in main.js)
  for (const m of Object.values(_shared)) m.userData.shared = true;
  return _shared;
}

// ---------------------------------------------------------------- triangle soup
export class Soup {
  constructor() { this.p = []; this.n = []; this.uv = []; }
  get tris() { return this.p.length / 9; }
  _fillUV() { const need = this.p.length / 3 * 2; while (this.uv.length < need) this.uv.push(0); }
  add(...list) {
    for (const s of list) {
      if (!s) continue;
      this._fillUV(); s._fillUV();
      for (let i = 0; i < s.p.length; i++) { this.p.push(s.p[i]); this.n.push(s.n[i]); }
      for (let i = 0; i < s.uv.length; i++) this.uv.push(s.uv[i]);
    }
    return this;
  }
  clone() { return new Soup().add(this); }
  mirrored() {
    const o = new Soup(); this._fillUV();
    const P = this.p, N = this.n, U = this.uv;
    for (let t = 0; t < P.length; t += 9) {
      for (const k of [0, 2, 1]) {
        const i = t + k * 3, j = (t / 3 + k) * 2;
        o.p.push(-P[i], P[i + 1], P[i + 2]); o.n.push(-N[i], N[i + 1], N[i + 2]); o.uv.push(U[j], U[j + 1]);
      }
    }
    return o;
  }
  sym() { return this.clone().add(this.mirrored()); }
  xform(m) {
    const nm = new THREE.Matrix3().getNormalMatrix(m), v = new THREE.Vector3();
    for (let i = 0; i < this.p.length; i += 3) {
      v.set(this.p[i], this.p[i + 1], this.p[i + 2]).applyMatrix4(m); this.p[i] = v.x; this.p[i + 1] = v.y; this.p[i + 2] = v.z;
      v.set(this.n[i], this.n[i + 1], this.n[i + 2]).applyMatrix3(nm).normalize(); this.n[i] = v.x; this.n[i + 1] = v.y; this.n[i + 2] = v.z;
    }
    return this;
  }
  pal(name) {
    const [u, v] = palUV(name); this.uv.length = 0;
    for (let i = 0; i < this.p.length / 3; i++) this.uv.push(u, v);
    return this;
  }
  // map existing 0..1 uvs into an atlas rectangle [u0, v0, u1, v1]
  uvRect(r) {
    this._fillUV();
    for (let i = 0; i < this.uv.length; i += 2) { this.uv[i] = lerp(r[0], r[2], this.uv[i]); this.uv[i + 1] = lerp(r[1], r[3], this.uv[i + 1]); }
    return this;
  }
  toGeometry() {
    this._fillUV();
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
}

export function M({ p = [0, 0, 0], r = [0, 0, 0], s = 1 } = {}) {
  const sc = typeof s === 'number' ? new THREE.Vector3(s, s, s) : new THREE.Vector3(...s);
  return new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(r[0], r[1], r[2], 'YXZ')), sc);
}
// Any THREE geometry -> Soup (optionally transformed, optionally palette coloured).
export function fromGeo(geo, opts, pal) {
  let g = geo.index ? geo.toNonIndexed() : geo;
  if (!g.attributes.normal) g.computeVertexNormals();
  const s = new Soup(), P = g.attributes.position.array, N = g.attributes.normal.array, U = g.attributes.uv ? g.attributes.uv.array : null;
  for (let i = 0; i < P.length; i++) { s.p.push(P[i]); s.n.push(N[i]); }
  if (U) for (let i = 0; i < U.length; i++) s.uv.push(U[i]);
  if (opts) s.xform(opts.isMatrix4 ? opts : M(opts));
  if (pal) s.pal(pal);
  geo.dispose();
  return s;
}
export const box = (w, h, d, opts, pal) => fromGeo(new THREE.BoxGeometry(w, h, d), opts, pal);
// rounded "pill" box: a sphere-ish superellipsoid, good for mirrors/handles
export function blob(w, h, d, opts, pal, e = 4, seg = 12) {
  const g = new THREE.SphereGeometry(1, seg * 2, seg);
  const P = g.attributes.position;
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i), y = P.getY(i), z = P.getZ(i);
    const k = Math.pow(Math.abs(x) ** e + Math.abs(y) ** e + Math.abs(z) ** e, -1 / e);
    P.setXYZ(i, x * k * w / 2, y * k * h / 2, z * k * d / 2);
  }
  g.computeVertexNormals();
  return fromGeo(g, opts, pal);
}
export const cyl = (r0, r1, h, seg, opts, pal, open = false) => fromGeo(new THREE.CylinderGeometry(r0, r1, h, seg, 1, open), opts, pal);
// tube along a 3D polyline
export function tube(points, radius, opts, pal, seg = 6, closed = false) {
  const c = new THREE.CatmullRomCurve3(points.map((p) => new THREE.Vector3(...p)), closed, 'centripetal');
  return fromGeo(new THREE.TubeGeometry(c, Math.max(4, points.length * 3), radius, seg, closed), opts, pal);
}
// flat textured quad: corners a,b,c,d counter-clockwise seen from the front; uv rect optional
export function quad(a, b, c, d, uvr = [0, 0, 1, 1]) {
  const s = new Soup();
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b), vd = new THREE.Vector3(...d);
  const n = vb.clone().sub(va).cross(vd.clone().sub(va)).normalize();
  const put = (q, u, v) => { s.p.push(...q); s.n.push(n.x, n.y, n.z); s.uv.push(u, v); };
  put(a, uvr[0], uvr[1]); put(b, uvr[2], uvr[1]); put(c, uvr[2], uvr[3]);
  put(a, uvr[0], uvr[1]); put(c, uvr[2], uvr[3]); put(d, uvr[0], uvr[3]);
  return s;
}

// ---------------------------------------------------------------- body loft
function outline(pts) {
  const dense = fillet(pts, { seg: 6 });
  for (let i = 1; i < dense.length; i++) if (dense[i][0] <= dense[i - 1][0]) dense[i][0] = dense[i - 1][0] + 1e-5;
  return {
    pts: dense,
    eval(z) {
      const p = dense;
      if (z <= p[0][0]) return p[0][1];
      if (z >= p[p.length - 1][0]) return p[p.length - 1][1];
      let lo = 0, hi = p.length - 1;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (p[m][0] <= z) lo = m; else hi = m; }
      const t = (z - p[lo][0]) / (p[hi][0] - p[lo][0]);
      return lerp(p[lo][1], p[hi][1], t);
    },
  };
}
function walkStations(p, ds, dzMax) {
  const out = [{ z: p[0][0], sp: ds }];
  let accL = 0, accA = 0, lastZ = p[0][0], prevDir = null;
  for (let i = 0; i < p.length - 1; i++) {
    const dz = p[i + 1][0] - p[i][0], dy = p[i + 1][1] - p[i][1], L = Math.hypot(dz, dy);
    if (L < 1e-9) continue;
    const dir = Math.atan2(dy, dz);
    if (prevDir !== null) accA += Math.abs(dir - prevDir);
    prevDir = dir;
    if (accA > 0.2 && p[i][0] > lastZ) { out.push({ z: p[i][0], sp: Math.max(p[i][0] - lastZ, 1e-4) }); lastZ = p[i][0]; accL = 0; accA = 0; }
    const steep = Math.abs(dy) / L;
    const sp = lerp(dzMax, ds, smooth(steep * 1.6));
    const n = Math.max(1, Math.ceil((L + accL) / sp - 0.3));
    for (let k = 1; k <= n; k++) {
      const z = p[i][0] + dz * k / n;
      if (k < n || accL + L >= sp * 0.6 || i === p.length - 2) {
        if (z > lastZ) { out.push({ z, sp: Math.max(z - lastZ, 1e-4) }); lastZ = z; accL = 0; accA = 0; }
      } else accL += L;
    }
  }
  return out;
}

const NF = 6, NS = 4, SIDE = [5, 5, 2, 6], NR = 6, NT = 12;
const BODY_DEFAULTS = { w: 0.85, yWaist: 0.6, tuck: 0.05, yBelt: 0.95, sh: 0.02, ledge: 0.012, th: 0.38, thc: 0, rr: 0.07, rs: 0.06, crown: 0.03, bow: 0, bowN: 3 };

// Lofts a symmetric car shell from a side profile (top + bottom outlines, both running
// front tip -> rear tip with strictly increasing z) and keyed section parameters.
export function buildBody(spec) {
  const f = {};
  for (const k in BODY_DEFAULTS) f[k] = keyed(spec[k] !== undefined ? spec[k] : BODY_DEFAULTS[k]);
  const top = outline(spec.top), bot = outline(spec.bottom);
  const ySill = spec.ySill !== undefined ? spec.ySill : 0.2, ledgeH = spec.ledgeH || 0.03;
  const ds = spec.ds || 0.05, dzMax = spec.dzMax || 0.11;
  const cand = walkStations(top.pts, ds, dzMax).concat(walkStations(bot.pts, ds, dzMax)).sort((a, b) => a.z - b.z);
  const zEnd = top.pts[top.pts.length - 1][0];
  const zs = [cand[0].z];
  for (const c of cand) if (c.z - zs[zs.length - 1] >= Math.max(0.0012, 0.4 * Math.min(c.sp, dzMax))) zs.push(c.z);
  if (zEnd - zs[zs.length - 1] < 5e-4) zs[zs.length - 1] = zEnd; else zs.push(zEnd);

  const Mn = 1 + NF + NS + SIDE.reduce((a, b) => a + b, 0) + NR + NT;
  const rows = [];
  for (const z of zs) {
    const yb = bot.eval(z), yt = Math.max(top.eval(z), yb + 1e-5);
    const w = f.w(z), yWaist = f.yWaist(z), tuck = f.tuck(z), yBelt = f.yBelt(z), sh = f.sh(z), ledge = f.ledge(z), th = f.th(z), thc = f.thc(z);
    const crown = Math.min(f.crown(z), 0.35 * (yt - yb));
    const yE = yt - crown, H = yE - yb;
    const sideX = (y) => {
      let x = w;
      if (y < yWaist) { const u = Math.min(1.4, (yWaist - y) / Math.max(0.05, yWaist - ySill)); x -= tuck * u * u; }
      else if (y < yBelt) { const u = (y - yWaist) / Math.max(0.05, yBelt - yWaist); x -= sh * u * u; }
      else { const h = y - yBelt; x -= sh + ledge * smooth(h / ledgeH) + th * h + thc * h * h; }
      return Math.max(x, 0.02);
    };
    const rs = Math.min(f.rs(z), 0.45 * H), rr = Math.min(f.rr(z), 0.45 * H);
    const xs = sideX(yb), xr = sideX(yE);
    const B = f.bow(z), bn = f.bowN(z), dir = z < 0 ? 1 : -1;
    const row = new Float64Array(Mn * 3); let c = 0;
    const put = (x, y, t) => {
      t = clamp(t, 0, 1);
      const g = B > 0 ? 1 - Math.pow(Math.max(0, 1 - Math.pow(t, bn)), 1 / bn) : 0;
      row[c++] = x; row[c++] = y; row[c++] = z + dir * B * g;
    };
    // floor
    const fx = Math.max(xs - rs, 0);
    for (let k = 0; k <= NF; k++) { const s = 1 - Math.pow(1 - k / NF, 1.5); put(fx * s, yb, fx * s / xs); }
    // sill corner
    const s1x = sideX(yb + rs), s1y = yb + rs;
    for (let k = 1; k <= NS; k++) {
      const t = k / NS, u = 1 - t;
      const x = u * u * fx + 2 * u * t * xs + t * t * s1x, y = u * u * yb + 2 * u * t * yb + t * t * s1y;
      put(x, y, x / xs);
    }
    // side
    const y0 = yb + rs, y1 = yE - rr;
    const bp = [y0, clamp(yWaist, y0, y1), clamp(yBelt, y0, y1), clamp(yBelt + ledgeH, y0, y1), y1];
    for (let s = 0; s < SIDE.length; s++) for (let k = 1; k <= SIDE[s]; k++) { const y = lerp(bp[s], bp[s + 1], k / SIDE[s]); put(sideX(y), y, 1); }
    // rail corner + top (with crown)
    const q0x = sideX(y1), q1x = xr - Math.min(Math.max(rr, 0.02), 0.5 * xr);
    const cr = (x) => (x < xr ? crown * (1 - (x / xr) * (x / xr)) : 0);
    for (let k = 1; k <= NR; k++) {
      const t = k / NR, u = 1 - t;
      const x = u * u * q0x + 2 * u * t * xr + t * t * q1x, y = u * u * y1 + 2 * u * t * yE + t * t * yE;
      put(x, y + cr(x), x / xr);
    }
    for (let k = 1; k <= NT; k++) { const x = q1x * (1 - Math.pow(k / NT, 1.35)); put(x, yE + cr(x), x / xr); }
    rows.push(row);
  }

  // normals: area-weighted face normals accumulated on the grid, welded where points coincide
  const R = rows.length, nrm = rows.map(() => new Float64Array(Mn * 3));
  const acc = (i, j, x, y, z) => { nrm[i][j * 3] += x; nrm[i][j * 3 + 1] += y; nrm[i][j * 3 + 2] += z; };
  const tri = (i0, j0, i1, j1, i2, j2) => {
    const a = rows[i0], b = rows[i1], c = rows[i2];
    const ux = b[j1 * 3] - a[j0 * 3], uy = b[j1 * 3 + 1] - a[j0 * 3 + 1], uz = b[j1 * 3 + 2] - a[j0 * 3 + 2];
    const vx = c[j2 * 3] - a[j0 * 3], vy = c[j2 * 3 + 1] - a[j0 * 3 + 1], vz = c[j2 * 3 + 2] - a[j0 * 3 + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    acc(i0, j0, nx, ny, nz); acc(i1, j1, nx, ny, nz); acc(i2, j2, nx, ny, nz);
    return nx * nx + ny * ny + nz * nz;
  };
  for (let i = 0; i < R - 1; i++) for (let j = 0; j < Mn - 1; j++) { tri(i, j, i, j + 1, i + 1, j); tri(i, j + 1, i + 1, j + 1, i + 1, j); }
  for (let i = 0; i < R; i++) {
    const r = rows[i], n = nrm[i];
    let j = 0;
    while (j < Mn) {
      let k = j, sx = n[j * 3], sy = n[j * 3 + 1], sz = n[j * 3 + 2];
      while (k + 1 < Mn && Math.hypot(r[(k + 1) * 3] - r[k * 3], r[(k + 1) * 3 + 1] - r[k * 3 + 1], r[(k + 1) * 3 + 2] - r[k * 3 + 2]) < 1e-6) { k++; sx += n[k * 3]; sy += n[k * 3 + 1]; sz += n[k * 3 + 2]; }
      for (let q = j; q <= k; q++) { n[q * 3] = sx; n[q * 3 + 1] = sy; n[q * 3 + 2] = sz; }
      j = k + 1;
    }
    n[0] = 0; n[(Mn - 1) * 3] = 0;
    for (let q = 0; q < Mn; q++) {
      const l = Math.hypot(n[q * 3], n[q * 3 + 1], n[q * 3 + 2]) || 1;
      n[q * 3] /= l; n[q * 3 + 1] /= l; n[q * 3 + 2] /= l;
    }
  }
  const half = new Soup();
  const emit = (i0, j0, i1, j1, i2, j2) => {
    const a = rows[i0], b = rows[i1], c = rows[i2];
    const ux = b[j1 * 3] - a[j0 * 3], uy = b[j1 * 3 + 1] - a[j0 * 3 + 1], uz = b[j1 * 3 + 2] - a[j0 * 3 + 2];
    const vx = c[j2 * 3] - a[j0 * 3], vy = c[j2 * 3 + 1] - a[j0 * 3 + 1], vz = c[j2 * 3 + 2] - a[j0 * 3 + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    if (nx * nx + ny * ny + nz * nz < 1e-16) return;
    for (const [i, j] of [[i0, j0], [i1, j1], [i2, j2]]) {
      half.p.push(rows[i][j * 3], rows[i][j * 3 + 1], rows[i][j * 3 + 2]);
      half.n.push(nrm[i][j * 3], nrm[i][j * 3 + 1], nrm[i][j * 3 + 2]);
    }
  };
  for (let i = 0; i < R - 1; i++) for (let j = 0; j < Mn - 1; j++) { emit(i, j, i, j + 1, i + 1, j); emit(i, j + 1, i + 1, j + 1, i + 1, j); }
  return { soup: half.sym(), stations: R, top, bot };
}

// ---------------------------------------------------------------- clipping
function clipPolygon(poly, fn, refine) {
  // poly: array of Float64Array vertices (x,y,z,nx,ny,nz); keeps fn(v) >= 0
  const out = [], n = poly.length, fv = poly.map(fn);
  for (let i = 0; i < n; i++) {
    const a = poly[i], b = poly[(i + 1) % n], fa = fv[i], fb = fv[(i + 1) % n];
    if (fa >= 0) out.push(a);
    if ((fa >= 0) !== (fb >= 0)) {
      let t = fa / (fa - fb);
      const mix = (tt) => { const v = new Float64Array(6); for (let k = 0; k < 6; k++) v[k] = a[k] + (b[k] - a[k]) * tt; return v; };
      if (refine) {
        let lo = 0, hi = 1;
        for (let it = 0; it < 14; it++) { const m = (lo + hi) / 2; if ((fn(mix(m)) >= 0) === (fa >= 0)) lo = m; else hi = m; }
        t = (lo + hi) / 2;
      }
      out.push(mix(t));
    }
  }
  return out;
}
function triVerts(s, t) {
  const v = [];
  for (let k = 0; k < 3; k++) { const i = t * 9 + k * 3; v.push(Float64Array.of(s.p[i], s.p[i + 1], s.p[i + 2], s.n[i], s.n[i + 1], s.n[i + 2])); }
  return v;
}
// Keep the part of the soup where fn(vertex) >= 0 (fn gets [x,y,z,...]).
// (The three corners are tested in scratch arrays: only a triangle that is cut gets vertices of its
// own. Making them for every triangle threw away about 150 MB per car model, which a phone building the
// parked cars at DRIVE could not afford.)
const _tv = [new Float64Array(6), new Float64Array(6), new Float64Array(6)];
export function clipSoup(soup, fn) {
  const out = new Soup(), P = soup.p, N = soup.n;
  for (let t = 0; t < soup.tris; t++) {
    for (let k = 0; k < 3; k++) {
      const i = t * 9 + k * 3, q = _tv[k];
      q[0] = P[i]; q[1] = P[i + 1]; q[2] = P[i + 2]; q[3] = N[i]; q[4] = N[i + 1]; q[5] = N[i + 2];
    }
    const f0 = fn(_tv[0]) >= 0, f1 = fn(_tv[1]) >= 0, f2 = fn(_tv[2]) >= 0;
    let poly = _tv;
    if (!f0 && !f1 && !f2) continue;
    if (!(f0 && f1 && f2)) poly = clipPolygon(triVerts(soup, t), fn, true);
    for (let k = 1; k < poly.length - 1; k++) for (const q of [poly[0], poly[k], poly[k + 1]]) {
      out.p.push(q[0], q[1], q[2]);
      const l = Math.hypot(q[3], q[4], q[5]) || 1; out.n.push(q[3] / l, q[4] / l, q[5] / l);
    }
  }
  return out;
}

// Nearest ray hit against a soup (brute force). Returns { t, p:[x,y,z], n:[x,y,z] } or null.
// The hit's normal is worked out in a function of its own (`rayHit`), and both lists are read before the loop: the
// loop is compiled while it runs (on-stack), and lines after it that had never run had no type feedback, so V8 threw
// the compiled code out at the first hit, 58 times on a lap (`node tools/fast-code.cjs`, 18 Dec 2026).
export function raycast(soup, o, d) {
  const P = soup.p, N = soup.n; let bt = Infinity, bu = 0, bv = 0, bi = -1;
  for (let i = 0; i < P.length; i += 9) {
    const e1x = P[i + 3] - P[i], e1y = P[i + 4] - P[i + 1], e1z = P[i + 5] - P[i + 2];
    const e2x = P[i + 6] - P[i], e2y = P[i + 7] - P[i + 1], e2z = P[i + 8] - P[i + 2];
    const px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x;
    const det = e1x * px + e1y * py + e1z * pz;
    if (Math.abs(det) < 1e-14) continue;
    const inv = 1 / det, tx = o[0] - P[i], ty = o[1] - P[i + 1], tz = o[2] - P[i + 2];
    const u = (tx * px + ty * py + tz * pz) * inv;
    if (u < -1e-9 || u > 1 + 1e-9) continue;
    const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x;
    const v = (d[0] * qx + d[1] * qy + d[2] * qz) * inv;
    if (v < -1e-9 || u + v > 1 + 1e-9) continue;
    const t = (e2x * qx + e2y * qy + e2z * qz) * inv;
    if (t > 1e-6 && t < bt) { bt = t; bu = u; bv = v; bi = i; }
  }
  return bi < 0 ? null : rayHit(N, bi, bu, bv, bt, o, d);
}
function rayHit(N, bi, bu, bv, bt, o, d) {
  const w = 1 - bu - bv;
  const nx = N[bi] * w + N[bi + 3] * bu + N[bi + 6] * bv;
  const ny = N[bi + 1] * w + N[bi + 4] * bu + N[bi + 7] * bv;
  const nz = N[bi + 2] * w + N[bi + 5] * bu + N[bi + 8] * bv;
  const l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
  return { t: bt, p: [o[0] + d[0] * bt, o[1] + d[1] * bt, o[2] + d[2] * bt], n: [nx / l, ny / l, nz / l] };
}
// convenience probes on a body soup
export const probe = (soup) => ({
  sideX: (z, y) => { const h = raycast(soup, [3, y, z], [-1, 0, 0]); return h ? h.p[0] : 0; },
  rearZ: (x, y) => { const h = raycast(soup, [x, y, 6], [0, 0, -1]); return h ? h.p[2] : 0; },
  frontZ: (x, y) => { const h = raycast(soup, [x, y, -6], [0, 0, 1]); return h ? h.p[2] : 0; },
  topY: (x, z) => { const h = raycast(soup, [x, 4, z], [0, -1, 0]); return h ? h.p[1] : 0; },
  side: (z, y) => raycast(soup, [3, y, z], [-1, 0, 0]),
  rear: (x, y) => raycast(soup, [x, y, 6], [0, 0, -1]),
  front: (x, y) => raycast(soup, [x, y, -6], [0, 0, 1]),
  top: (x, z) => raycast(soup, [x, 4, z], [0, -1, 0]),
});

// Cut circular wheel arches (through the outer `depth` of the body) and build the dark liners.
// arches: [{ z, y, r }] on the +x side (mirrored automatically). Returns { soup, liner }.
export function cutArches(body, arches, { halfWidth, depth = 0.34 }) {
  const xWall = halfWidth - depth;
  let soup = body;
  const liner = new Soup();
  for (const a of arches) {
    soup = clipSoup(soup, (v) => Math.max((v[2] - a.z) ** 2 + (v[1] - a.y) ** 2 - a.r * a.r, xWall - Math.abs(v[0])));
    const pts = [];
    for (let deg = -60; deg <= 240; deg += 6) {
      const th = deg * Math.PI / 180, z = a.z + a.r * Math.cos(th), y = a.y + a.r * Math.sin(th);
      const h = raycast(body, [3, y, z], [-1, 0, 0]);
      if (h && h.p[0] > xWall + 0.04) pts.push([h.p[0], y, z, Math.cos(th), Math.sin(th)]);
    }
    const half = new Soup();
    const pv = (x, y, z, nx, ny, nz) => { half.p.push(x, y, z); half.n.push(nx, ny, nz); };
    const rI = 1.004;
    for (let i = 0; i < pts.length - 1; i++) {
      const A = pts[i], B = pts[i + 1];
      const ay = a.y + (A[1] - a.y) * rI, az = a.z + (A[2] - a.z) * rI, by = a.y + (B[1] - a.y) * rI, bz = a.z + (B[2] - a.z) * rI;
      // tunnel strip (faces the wheel)
      pv(A[0], ay, az, 0, -A[4], -A[3]); pv(xWall, ay, az, 0, -A[4], -A[3]); pv(B[0], by, bz, 0, -B[4], -B[3]);
      pv(B[0], by, bz, 0, -B[4], -B[3]); pv(xWall, ay, az, 0, -A[4], -A[3]); pv(xWall, by, bz, 0, -B[4], -B[3]);
      // inner wall
      pv(xWall, a.y, a.z, 1, 0, 0); pv(xWall, by, bz, 1, 0, 0); pv(xWall, ay, az, 1, 0, 0);
    }
    if (pts.length > 2) {
      const A = pts[pts.length - 1], B = pts[0];
      pv(xWall, a.y, a.z, 1, 0, 0); pv(xWall, B[1], B[2], 1, 0, 0); pv(xWall, A[1], A[2], 1, 0, 0);
    }
    liner.add(half.sym());
  }
  return { soup, liner: liner.pal('well') };
}

// ---------------------------------------------------------------- decals
// Projects 2D polygon(s) onto the body along -out and returns the covered surface, lifted
// by `offset` along the surface normals. u/v are the 2D axes in world space.
// uv: polygon bbox (or o.box = [a0,b0,a1,b1]) mapped to 0..1.
export function decal(soup, o) {
  const { u, v, out, origin = [0, 0, 0], offset = 0.004, minFacing = 0.12, filter } = o;
  const polys = o.polys || [o.poly];
  const res = new Soup();
  let A0 = Infinity, B0 = Infinity, A1 = -Infinity, B1 = -Infinity;
  for (const p of polys) for (const q of p) { A0 = Math.min(A0, q[0]); A1 = Math.max(A1, q[0]); B0 = Math.min(B0, q[1]); B1 = Math.max(B1, q[1]); }
  const bx = o.box || [A0, B0, A1, B1];
  const pieces = [];
  for (const p of polys) for (const c of convexPieces(p)) {
    let a0 = Infinity, b0 = Infinity, a1 = -Infinity, b1 = -Infinity;
    for (const q of c) { a0 = Math.min(a0, q[0]); a1 = Math.max(a1, q[0]); b0 = Math.min(b0, q[1]); b1 = Math.max(b1, q[1]); }
    pieces.push({ c, a0, b0, a1, b1 });
  }
  const P = soup.p, N = soup.n;
  const pa = (q) => (q[0] - origin[0]) * u[0] + (q[1] - origin[1]) * u[1] + (q[2] - origin[2]) * u[2];
  const pb = (q) => (q[0] - origin[0]) * v[0] + (q[1] - origin[1]) * v[1] + (q[2] - origin[2]) * v[2];
  const [u0, u1, u2] = u, [v0, v1, v2] = v, [o0, o1, o2] = origin;
  for (let t = 0; t < P.length; t += 9) {
    // (the cheap tests first, without making any vertices: most of the body is nowhere near the decal.
    // Same sums as pa / pb, so the same result as testing the vertices.)
    let ta0 = Infinity, tb0 = Infinity, ta1 = -Infinity, tb1 = -Infinity;
    for (let i = t; i < t + 9; i += 3) {
      const a = (P[i] - o0) * u0 + (P[i + 1] - o1) * u1 + (P[i + 2] - o2) * u2;
      const b = (P[i] - o0) * v0 + (P[i + 1] - o1) * v1 + (P[i + 2] - o2) * v2;
      if (a < ta0) ta0 = a; if (a > ta1) ta1 = a; if (b < tb0) tb0 = b; if (b > tb1) tb1 = b;
    }
    if (ta1 < A0 || ta0 > A1 || tb1 < B0 || tb0 > B1) continue;
    const e1x = P[t + 3] - P[t], e1y = P[t + 4] - P[t + 1], e1z = P[t + 5] - P[t + 2];
    const e2x = P[t + 6] - P[t], e2y = P[t + 7] - P[t + 1], e2z = P[t + 8] - P[t + 2];
    let nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x;
    const nl = Math.hypot(nx, ny, nz);
    if (nl < 1e-12 || (nx * out[0] + ny * out[1] + nz * out[2]) / nl < minFacing) continue;
    // (the corners as vertices only once a piece needs them)
    let verts = null;
    const mk = () => {
      verts = [];
      for (let k = 0; k < 3; k++) { const i = t + k * 3; verts.push(Float64Array.of(P[i], P[i + 1], P[i + 2], N[i], N[i + 1], N[i + 2])); }
      return verts;
    };
    if (filter && !filter(mk()[0])) continue;
    const a0 = (P[t] - o0) * u0 + (P[t + 1] - o1) * u1 + (P[t + 2] - o2) * u2, b0 = (P[t] - o0) * v0 + (P[t + 1] - o1) * v1 + (P[t + 2] - o2) * v2;
    const a1 = (P[t + 3] - o0) * u0 + (P[t + 4] - o1) * u1 + (P[t + 5] - o2) * u2, b1 = (P[t + 3] - o0) * v0 + (P[t + 4] - o1) * v1 + (P[t + 5] - o2) * v2;
    const a2 = (P[t + 6] - o0) * u0 + (P[t + 7] - o1) * u1 + (P[t + 8] - o2) * u2, b2 = (P[t + 6] - o0) * v0 + (P[t + 7] - o1) * v1 + (P[t + 8] - o2) * v2;
    for (const pc of pieces) {
      if (ta1 < pc.a0 || ta0 > pc.a1 || tb1 < pc.b0 || tb0 > pc.b1) continue;
      const c = pc.c;
      // a triangle wholly inside or wholly outside one edge of the piece needs no clipping by it
      // (the same sums as the clipping's test; this saves most of the garbage a car's decals made)
      let inside = true, outside = false;
      for (let e = 0; e < c.length; e++) {
        const p0 = c[e], p1 = c[(e + 1) % c.length], ex = p1[0] - p0[0], ey = p1[1] - p0[1];
        const s0 = ex * (b0 - p0[1]) - ey * (a0 - p0[0]) >= 0, s1 = ex * (b1 - p0[1]) - ey * (a1 - p0[0]) >= 0, s2 = ex * (b2 - p0[1]) - ey * (a2 - p0[0]) >= 0;
        if (!s0 && !s1 && !s2) { outside = true; break; }
        if (!(s0 && s1 && s2)) inside = false;
      }
      if (outside) continue;
      let poly = verts || mk();
      for (let e = 0; !inside && e < c.length && poly.length >= 3; e++) {
        const p0 = c[e], p1 = c[(e + 1) % c.length], ex = p1[0] - p0[0], ey = p1[1] - p0[1];
        poly = clipPolygon(poly, (q) => ex * (pb(q) - p0[1]) - ey * (pa(q) - p0[0]), false);
      }
      if (poly.length < 3) continue;
      for (let k = 1; k < poly.length - 1; k++) for (const q of [poly[0], poly[k], poly[k + 1]]) {
        const l = Math.hypot(q[3], q[4], q[5]) || 1, qx = q[3] / l, qy = q[4] / l, qz = q[5] / l;
        res.p.push(q[0] + qx * offset, q[1] + qy * offset, q[2] + qz * offset);
        res.n.push(qx, qy, qz);
        res.uv.push((pa(q) - bx[0]) / (bx[2] - bx[0]), (pb(q) - bx[1]) / (bx[3] - bx[1]));
      }
    }
  }
  return res;
}
// Decal helpers bound to a body. Side decals are authored on the right side in (z, y).
export function decals(soup) {
  const one = (frame) => (poly, o = {}) => decal(soup, { ...frame, ...(Array.isArray(poly[0][0]) ? { polys: poly } : { poly }), ...o });
  return {
    side: one({ u: [0, 0, 1], v: [0, 1, 0], out: [1, 0, 0] }),          // (z, y), right side only
    rear: one({ u: [1, 0, 0], v: [0, 1, 0], out: [0, 0, 1] }),          // (x, y) seen from behind
    front: one({ u: [-1, 0, 0], v: [0, 1, 0], out: [0, 0, -1] }),       // (-x, y) seen from the front
    top: one({ u: [1, 0, 0], v: [0, 0, 1], out: [0, 1, 0] }),           // (x, z) seen from above
    // rotated about Y: yaw 0 = rear view, yaw > 0 turns the projector toward the right side
    yaw: (deg) => { const a = deg * Math.PI / 180; return one({ u: [Math.cos(a), 0, -Math.sin(a)], v: [0, 1, 0], out: [Math.sin(a), 0, Math.cos(a)] }); },
    any: (frame) => one(frame),
  };
}

// ---------------------------------------------------------------- wheels
function windowHoles(shape, n, r1, r2, spokeHalf, round, phase = 0, innerHalf) {
  for (let i = 0; i < n; i++) {
    const a0 = phase + (i + 0.5) * Math.PI * 2 / n, pts = [];
    const hw = (r, sw) => Math.max(0.02, Math.PI / n - Math.asin(Math.min(0.95, sw / r)));
    const h1 = hw(r1, innerHalf !== undefined ? innerHalf : spokeHalf), h2 = hw(r2, spokeHalf);
    for (let k = 0; k <= 2; k++) { const a = a0 - h1 + 2 * h1 * k / 2; pts.push([r1 * Math.cos(a), r1 * Math.sin(a)]); }
    for (let k = 0; k <= 6; k++) { const a = a0 + h2 - 2 * h2 * k / 6; pts.push([r2 * Math.cos(a), r2 * Math.sin(a)]); }
    const rp = rpoly(pts, round, 3);
    const path = new THREE.Path();
    rp.forEach((p, k) => (k ? path.lineTo(p[0], p[1]) : path.moveTo(p[0], p[1])));
    path.closePath();
    shape.holes.push(path);
  }
}
function faceSoup(shape, depth, x, pal, bevel = 0.003) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1, curveSegments: 7 });
  g.rotateY(Math.PI / 2); g.translate(x, 0, 0);
  return fromGeo(g, null, pal);
}
function lathe(prof, pal, seg = 40) {
  const g = new THREE.LatheGeometry(prof.map((p) => new THREE.Vector2(p[0], p[1])), seg);
  g.rotateZ(-Math.PI / 2);
  return fromGeo(g, null, pal);
}
// Wheel with its axis on X, outer face toward +X, centred on the origin.
export function buildWheel({ R, width, rimR, style }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR;
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.3, -hw * 0.98], [rimR + sh * 0.7, -hw], [R - 0.014, -hw * 0.9], [R - 0.003, -hw * 0.76], [R, -hw * 0.5], [R, hw * 0.5],
    [R - 0.003, hw * 0.76], [R - 0.014, hw * 0.9], [rimR + sh * 0.7, hw], [rimR + sh * 0.3, hw * 0.98], [rimR - 0.006, hw * 0.8]], 'rubber', 44));
  // tread grooves (dark rings slightly sunk are invisible on black rubber; skip)
  const dark = style === 'aero';
  s.add(lathe([[rimR - 0.012, hw * 0.78], [rimR - 0.012, -hw * 0.7]], 'darkalloy', 36));
  s.add(lathe([[rimR - 0.004, hw * 0.74], [rimR + 0.004, hw * 0.86], [rimR - 0.004, hw * 0.9], [rimR - 0.016, hw * 0.84], [rimR - 0.02, hw * 0.55]], dark ? 'gloss' : 'alloy', 44));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.008, 32), { p: [-hw * 0.5, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  s.add(cyl(rimR * 0.74, rimR * 0.74, 0.024, 32, { p: [hw * 0.05, 0, 0], r: [0, 0, Math.PI / 2] }, 'disc'));
  s.add(cyl(rimR * 0.3, rimR * 0.34, hw * 0.9, 20, { p: [hw * 0.25, 0, 0], r: [0, 0, -Math.PI / 2] }, 'darkalloy'));
  const disc = (r) => { const sp = new THREE.Shape(); sp.absarc(0, 0, r, 0, Math.PI * 2, false); return sp; };
  const rf = rimR - 0.017;
  if (style === 'gulli') {
    // Mercedes 15-hole "Gullideckel"
    const sp = disc(rf);
    for (let i = 0; i < 15; i++) {
      const a = i * Math.PI * 2 / 15, h = new THREE.Path();
      h.absellipse(Math.cos(a) * rf * 0.8, Math.sin(a) * rf * 0.8, rf * 0.085, rf * 0.062, 0, Math.PI * 2, true, a);
      sp.holes.push(h);
    }
    s.add(faceSoup(sp, 0.014, hw * 0.62, 'alloy', 0.003));
    s.add(lathe([[rf * 0.96, hw * 0.62 + 0.017], [rf * 0.99, hw * 0.62 + 0.03], [rf * 1.03, hw * 0.62 + 0.034]].reverse().map(p => p), 'alloy', 44));
    s.add(cyl(rf * 0.4, rf * 0.43, 0.014, 28, { p: [hw * 0.62 + 0.024, 0, 0], r: [0, 0, -Math.PI / 2] }, 'alloy'));
    s.add(cyl(rf * 0.2, rf * 0.22, 0.01, 20, { p: [hw * 0.62 + 0.034, 0, 0], r: [0, 0, -Math.PI / 2] }, 'chrome'));
  } else if (style === 'spoke5') {
    const sp = disc(rf);
    windowHoles(sp, 5, rf * 0.34, rf * 0.9, rf * 0.15, rf * 0.09, Math.PI / 2, rf * 0.11);
    s.add(faceSoup(sp, 0.022, hw * 0.5, 'alloy', 0.005));
    s.add(cyl(rf * 0.2, rf * 0.23, 0.02, 20, { p: [hw * 0.5 + 0.034, 0, 0], r: [0, 0, -Math.PI / 2] }, 'silver'));
    for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + Math.PI / 2; s.add(cyl(0.011, 0.011, 0.012, 8, { p: [hw * 0.5 + 0.03, Math.sin(a) * rf * 0.27, Math.cos(a) * rf * 0.27], r: [0, 0, -Math.PI / 2] }, 'chrome')); }
  } else {
    // Enyaq-style two-tone aero wheel: bright 5 twin-spoke face over a gloss-black aero plate
    const back = disc(rf);
    windowHoles(back, 5, rf * 0.5, rf * 0.8, rf * 0.3, rf * 0.05, Math.PI / 2 + Math.PI / 5, rf * 0.3);
    s.add(faceSoup(back, 0.012, hw * 0.5, 'gloss', 0.002));
    const sp = disc(rf * 0.985);
    windowHoles(sp, 5, rf * 0.36, rf * 0.93, rf * 0.2, rf * 0.06, Math.PI / 2, rf * 0.12);
    // slit in every spoke
    for (let i = 0; i < 5; i++) {
      const a = Math.PI / 2 + i * Math.PI * 2 / 5, c = Math.cos(a), sn = Math.sin(a), h = new THREE.Path();
      const pts = rpoly([[rf * 0.45, -rf * 0.035], [rf * 0.9, -rf * 0.075], [rf * 0.9, rf * 0.075], [rf * 0.45, rf * 0.035]], rf * 0.03, 3);
      pts.forEach((p, k) => { const x = p[0] * c - p[1] * sn, y = p[0] * sn + p[1] * c; k ? h.lineTo(x, y) : h.moveTo(x, y); });
      h.closePath(); sp.holes.push(h);
    }
    s.add(faceSoup(sp, 0.014, hw * 0.5 + 0.016, 'alloy', 0.003));
    s.add(cyl(rf * 0.19, rf * 0.21, 0.012, 20, { p: [hw * 0.5 + 0.04, 0, 0], r: [0, 0, -Math.PI / 2] }, 'gloss'));
  }
  return s;
}

// ---------------------------------------------------------------- textures
export function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
// Estonian plate: white, black border, blue EU strip with "EST" (in its own small file, for src/cars/plate.js)
export { drawPlate } from '../drawplate.js';
// Number plate as geometry: returns { face (atlas uv), back (palette) } at position p, facing +z
// when yaw = 0 (rear) or -z when front = true; tilt leans the top toward the car.
// (each plate's corners are noted for assembleCar, which keeps them on the car: a player's own plate is laid
// over them, src/cars/plate.js)
let platesMade = [];
export function forgetPlates() { platesMade = []; }
export function plate(p, uvr, { front = false, tilt = 0, w = 0.52, h = 0.113 } = {}) {
  const m = M({ p, r: [front ? tilt : -tilt, front ? Math.PI : 0, 0] });
  const face = quad([-w / 2, -h / 2, 0.006], [w / 2, -h / 2, 0.006], [w / 2, h / 2, 0.006], [-w / 2, h / 2, 0.006], uvr).xform(m);
  const q = face.p;
  platesMade.push([...q.slice(0, 9), ...q.slice(15, 18)].map((x) => Math.round(x * 1e5) / 1e5));
  const back = box(w + 0.012, h + 0.012, 0.01, null, 'plastic').xform(m);
  return { face, back };
}

// ---------------------------------------------------------------- assembly
// parts: soups keyed by material: paint, glass, pal, tail, chmsl, reverse, head, atlas
// tex: { tailMap, tailGlow, headMap, headGlow, atlas }
export function assembleCar({ id, dims, parts, tex = {}, wheel, wheelFront = null }) {
  const sh = sharedMaterials();
  const group = new THREE.Group(); group.name = id;
  group.userData.plates = platesMade; platesMade = [];
  const mats = {
    paint: sh.paint, glass: sh.glass, pal: sh.pal,
    tail: new THREE.MeshStandardMaterial({ map: tex.tailMap || null, emissiveMap: tex.tailGlow || null, emissive: 0xff0000, emissiveIntensity: 0, roughness: 0.22, metalness: 0.1 }),
    chmsl: new THREE.MeshStandardMaterial({ color: 0x4a0505, emissive: 0xff0000, emissiveIntensity: 0, roughness: 0.25 }),
    reverse: new THREE.MeshStandardMaterial({ color: 0xc9cdd0, emissive: 0xffffff, emissiveIntensity: 0, roughness: 0.18, metalness: 0.3 }),
    head: new THREE.MeshStandardMaterial({ map: tex.headMap || null, emissiveMap: tex.headGlow || null, emissive: HEAD_LIT, emissiveIntensity: 0, roughness: 0.12, metalness: 0.5 }),
    atlas: new THREE.MeshStandardMaterial({ map: tex.atlas || null, alphaTest: 0.5, roughness: 0.45, metalness: 0.15 }),
  };
  for (const k of ['tail', 'chmsl', 'reverse', 'head', 'atlas']) { mats[k].polygonOffset = true; mats[k].polygonOffsetFactor = -2; mats[k].polygonOffsetUnits = -2; }
  let triangles = 0;
  for (const k of Object.keys(mats)) {
    const s = parts[k];
    if (!s || !s.tris) continue;
    const mesh = new THREE.Mesh(s.toGeometry(), mats[k]);
    mesh.name = `${id}_${k}`; mesh.castShadow = true; mesh.receiveShadow = k === 'paint';
    group.add(mesh); triangles += s.tris;
  }
  // Optional per-axle wheels: wheelFront (soup) at dims.wheelRadiusFront / dims.trackFront; `wheel` and
  // dims.wheelRadius / dims.track are the rear (and the default for both axles).
  const wgeo = wheel.soup.toGeometry();
  const wgeoF = wheelFront ? wheelFront.soup.toGeometry() : wgeo;
  const wheels = {}, fixedGeo = new Map();
  const hz = dims.wheelbase / 2, hx = dims.track / 2, hxF = (dims.trackFront || dims.track) / 2;
  const rF = dims.wheelRadiusFront || dims.wheelRadius;
  for (const [name, x, z] of [['fl', -hxF, -hz], ['fr', hxF, -hz], ['rl', -hx, hz], ['rr', hx, hz]]) {
    const front = z < 0, wg = front ? wgeoF : wgeo;
    const steer = new THREE.Object3D(); steer.name = `${id}_steer_${name}`; steer.position.set(x, front ? rF : dims.wheelRadius, z);
    const spin = new THREE.Object3D(); spin.name = `${id}_spin_${name}`;
    const mesh = new THREE.Mesh(wg, sh.pal); mesh.name = `${id}_wheel_${name}`; mesh.castShadow = true;
    if (x < 0) mesh.rotation.y = Math.PI;
    spin.add(mesh); steer.add(spin); group.add(steer);
    wheels[name] = { steer, spin };
    triangles += (front && wheelFront ? wheelFront : wheel).soup.tris;
    // (`fixed`: a soup that steers with the wheel but does not turn with it, the brake caliper: behind the axle
    // at the front, ahead of it at the rear)
    const w = front && wheelFront ? wheelFront : wheel, fx = w.fixed || w.soup.caliper;
    if (fx) {
      const geo = fixedGeo.get(fx) || fixedGeo.set(fx, fx.toGeometry()).get(fx);
      const cal = new THREE.Mesh(geo, sh.pal); cal.name = `${id}_caliper_${name}`;
      if (x < 0) cal.rotation.y = Math.PI;
      if ((x < 0) === front) cal.rotation.x = Math.PI;
      steer.add(cal); triangles += fx.tris;
    }
  }
  const car = {
    group, wheels,
    wheelRadius: dims.wheelRadius, wheelbase: dims.wheelbase, track: dims.track,
    size: { length: dims.length, width: dims.width, height: dims.height },
    triangles,
    // the lamp materials setLights drives (the scanned body adds its own as glb, see glbbody.js); copies of
    // this car made by instanceCarModel (index.js) get their own copies of these and nothing else
    lit: { tail: mats.tail, chmsl: mats.chmsl, reverse: mats.reverse, head: mats.head },
    lights: { brake: false, reverse: false, headlights: false },
  };
  car.setLights = (o = {}) => applyLights(car, o);
  car.setLights();
  return car;
}
const HEAD_LIT = 0xfff4dd;         // (what a lit head lamp of these models is)
// lamps on or off: o = { brake, reverse, headlights } (missing ones keep their state)
// `car.night` (src/cars/carlights.js, in a city as dark as Finland's two; undefined elsewhere): { k, how much of it; tail, stop, how bright its red lamps are there all the time and on
// the brakes, the same on every kind of car, where each was set by itself for a pale evening; red, how red the picture of a scan's lamps is on the whole; head and scan, what colour a
// model's own head lamps have there, and a scan's, whose picture is multiplied by it; hue, the same for the picture of its red ones }
export function applyLights(car, o = {}) {
  const s = Object.assign(car.lights, o), L = car.lit, N = car.night, k = N ? N.k : 0, day = 1 - k;
  const dark = k > 0 ? (s.brake ? N.stop : s.headlights ? N.tail : 0) * k : 0, scan = k > 0 ? dark / N.red : 0;
  L.tail.emissiveIntensity = (s.brake ? 1.2 : s.headlights ? 0.35 : 0) * day + dark;
  L.chmsl.emissiveIntensity = s.brake ? 1.2 * day + dark : 0;
  L.reverse.emissiveIntensity = s.reverse ? 2.2 : 0;
  L.head.emissiveIntensity = s.headlights ? 2.4 : 0;
  // the scanned body's own lamps (its emissive texture): { tail, brake } intensities from useGlbBody.
  // A scan whose tail lamps have a picture of their own (glbLamps) glows there with the lights on, and the
  // body's own glow is then only its high stop lamp: on the brakes alone.
  // (at night that lamp is no brighter than a full red still is: raised as the darker picture of the lamps is it came out orange)
  const g = car.glbGlow;
  if (L.glb && g) L.glb.emissiveIntensity = s.brake ? g.brake * day + (L.glbLamps ? Math.min(scan, k) : scan) : s.headlights && !L.glbLamps ? g.tail * day + scan : 0;
  if (L.glbBack && L.glb) L.glbBack.emissiveIntensity = L.glb.emissiveIntensity;     // (the body's own back, where it wears a finer picture: glbbody.js)
  if (L.glbLamps && g) L.glbLamps.emissiveIntensity = s.brake ? g.brake * day + scan : s.headlights ? g.tail * day + scan : 0;
  if (L.glbHead && g) L.glbHead.emissiveIntensity = s.headlights ? g.head ?? 1 : 0;
  if (N) {
    L.head.emissive.set(HEAD_LIT).lerp(N.head, k);
    if (L.glbHead) L.glbHead.emissive.set(0xffffff).lerp(N.scan, k);
    if (L.glb) L.glb.emissive.set(0xffffff).lerp(N.hue, k);
    if (L.glbBack && L.glb) L.glbBack.emissive.copy(L.glb.emissive);
    if (L.glbLamps) L.glbLamps.emissive.set(0xffffff).lerp(N.hue, k);
  }
}

// ---------------------------------------------------------------- small shared helpers
export const arcPts = (cz, cy, r, a0, a1, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return [cz + r * Math.cos(a), cy + r * Math.sin(a)]; });
// decal frame looking at the front corner: yaw 0 = straight front view, yaw > 0 turns toward the right side.
// 2D coords: a = -(x cos) - (z - oz) sin (so inboard is toward 0, right side negative), b = y.
export const frontYaw = (deg, oz) => { const a = deg * Math.PI / 180; return { u: [-Math.cos(a), 0, -Math.sin(a)], v: [0, 1, 0], out: [Math.sin(a), 0, -Math.cos(a)], origin: [0, 0, oz] }; };
// rear wiper lying on the glass: from pivot (x0,y0) to tip (x1,y1), z probed on the body
export function rearWiper(pr, x0, y0, x1, y1) {
  const s = new Soup(), pts = [];
  for (let i = 0; i <= 4; i++) { const x = x0 + (x1 - x0) * i / 4, y = y0 + (y1 - y0) * i / 4; pts.push([x, y, pr.rearZ(x, y) + 0.022]); }
  s.add(tube(pts, 0.007, null, 'plastic', 5));
  s.add(tube(pts.slice(2), 0.011, null, 'rubber', 5));
  s.add(cyl(0.022, 0.026, 0.035, 12, { p: [x0, y0, pr.rearZ(x0, y0) + 0.012], r: [Math.PI / 2, 0, 0] }, 'plastic'));
  return s;
}
// Per-car paint colour: swaps the shared paint material on an assembled car for a tinted clone
// (one clone per car id, reused across rebuilds). props are extra material properties.
const _tints = new Map();
export function tintPaint(car, id, color, props = {}, key = id) {
  const mesh = car.group.getObjectByName(`${id}_paint`);
  if (!mesh) return car;
  let m = _tints.get(key);
  if (!m) { m = mesh.material.clone(); m.color.set(color); Object.assign(m, props); _tints.set(key, m); }
  mesh.material = m;
  return car;
}
// Per-car glazing, e.g. a lighter tint than the shared near-black glass.
const _glass = new Map();
export function tintGlass(car, id, props) {
  const mesh = car.group.getObjectByName(`${id}_glass`);
  if (!mesh) return car;
  let m = _glass.get(id);
  if (!m) { m = mesh.material.clone(); Object.assign(m, props); if (props.color !== undefined) m.color = new THREE.Color(props.color); _glass.set(id, m); }
  mesh.material = m;
  return car;
}
// Roof rail on the right side (sym() it): a tube following the roof at lateral position x from z0 to z1,
// standing h above the surface and dipping into the roof at both ends.
export function roofRail(pr, x, z0, z1, h = 0.04, pal = 'plastic', r = 0.013) {
  const pts = [], n = 12;
  for (let i = 0; i <= n; i++) {
    const t = i / n, z = z0 + (z1 - z0) * t, k = smooth(Math.min(1, Math.min(t, 1 - t) * 8));
    pts.push([x, pr.topY(x, z) + h * k - 0.006 * (1 - k), z]);
  }
  return tube(pts, r, null, pal, 6);
}
