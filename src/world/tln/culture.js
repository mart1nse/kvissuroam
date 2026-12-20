// Shared pieces for Tallinn's car places (Martin, 30 Nov 2026: "very nice expert detailing to all these areas based on
// ortos mapillary etc. Tone of the tarmac, lines, facades kerbstones everything": the kart tracks, the shopping
// centres' car parks, the harbour front and the rest, one module each beside this one).
//   plainColours: a map building in its own colour without the generated windows, whether the colour survey knows
//     it or not (its walls are painted by hand over it)
//   painterFor / glass / panels / roller / corrugated: drawing a wall on a canvas in metres
//   wallQuads: painted wall pieces standing a few centimetres off the map's own walls, one mesh a picture
//   tyrePile: a low pile of tyres, drawn once per place (instanced), tinted per pile
//   flatPaint: coloured shapes painted on the ground (a blue bay), one mesh
//   inRing: is a point inside an outline
import * as THREE from 'three';
import { setHouseColours } from '../streetkit.js';
import { thinFade, THIN_ON, THIN_W } from '../thinfade.js';

// entries { base (cm), x, z, wall, roof, reach } in game coordinates; sector key 'sx_sz' with its corner x0, z0
export function plainColours(walls, key, x0, z0, list) {
  if (!walls || !walls.sectors) return;
  setHouseColours(walls, key, x0, z0, list.map((e) => ({ ...e, plain: true })));
  // (setHouseColours keeps a surveyed house's entry and only recolours it: mark those plain too)
  const a = walls.sectors[key] || [], extra = ((walls.extra ||= {})[key] ||= {});
  for (const e of list) {
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] === e.base && Math.hypot(a[i + 1] / 10 + x0 - e.x, a[i + 2] / 10 + z0 - e.z) < 30) extra[i / 4] = { ...(extra[i / 4] || {}), roof: e.roof, reach: e.reach || 16, plain: true };
    }
  }
}

export function inRing(q, x, z) {
  let c = false;
  for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
    if ((q[i][1] > z) !== (q[j][1] > z) && x < ((q[j][0] - q[i][0]) * (z - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) c = !c;
  }
  return c;
}
export function boxOf(rings) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const r of rings) for (const p of r) { x0 = Math.min(x0, p[0]); z0 = Math.min(z0, p[1]); x1 = Math.max(x1, p[0]); z1 = Math.max(z1, p[1]); }
  return [x0, z0, x1, z1];
}

// ---------------------------------------------------------------- painting walls, in metres
// R: a region of the picture { x, y, w, h } in metres from its top left corner; ppm: pixels a metre; k: paintScale()
export function painterFor(g, R, ppm, k) {
  const X = (s) => (R.x + s) * ppm * k, Y = (y) => (R.y + R.h - y) * ppm * k;
  return {
    r(s0, y0, s1, y1, col) { g.fillStyle = col; g.fillRect(X(s0), Y(y1), X(s1) - X(s0), Y(y0) - Y(y1)); },
    grad(s0, y0, s1, y1, stops) {
      const gr = g.createLinearGradient(0, Y(y1), 0, Y(y0));
      for (const [t, c] of stops) gr.addColorStop(t, c);
      g.fillStyle = gr; g.fillRect(X(s0), Y(y1), X(s1) - X(s0), Y(y0) - Y(y1));
    },
    text(t, s, y, size, col, font = '700', spacing = 0, face = '"Helvetica Neue", Arial, sans-serif') {
      g.fillStyle = col; g.font = `${font} ${size * ppm * k}px ${face}`; g.textBaseline = 'middle'; g.textAlign = 'center';
      if (!spacing) { g.fillText(t, X(s), Y(y)); return; }
      const n = t.length;
      for (let i = 0; i < n; i++) g.fillText(t[i], X(s + (i - (n - 1) / 2) * spacing), Y(y));
    },
    disc(s, y, r, col) { g.fillStyle = col; g.beginPath(); g.arc(X(s), Y(y), r * ppm * k, 0, 7); g.fill(); },
    X, Y, k, g, px: ppm * k, w: R.w, h: R.h,
  };
}
// glass: the sky in the upper panes, the inside darker below; mullions every `bay` metres, transoms at ys
export function glass(P, s0, y0, s1, y1, { bay = 2.4, ys = [], sky = true, frame = '#555a60' } = {}) {
  P.grad(s0, y0, s1, y1, sky ? [[0, '#a9bfcc'], [0.45, '#6f8796'], [1, '#2d3a44']] : [[0, '#46525c'], [1, '#232a31']]);
  const n = Math.max(1, Math.round((s1 - s0) / bay));
  for (let i = 0; i <= n; i++) { const s = s0 + ((s1 - s0) * i) / n; P.r(s - 0.04, y0, s + 0.04, y1, frame); }
  for (const y of ys) P.r(s0, y - 0.035, s1, y + 0.035, frame);
  P.r(s0, y0, s1, y0 + 0.07, frame); P.r(s0, y1 - 0.07, s1, y1, frame);
}
export function panels(P, s0, y0, s1, y1, base, line, dx = 1.6, dy = 1.0) {
  P.r(s0, y0, s1, y1, base);
  for (let y = y0 + dy; y < y1; y += dy) P.r(s0, y - 0.015, s1, y + 0.015, line);
  for (let s = s0 + dx; s < s1; s += dx) P.r(s - 0.012, y0, s + 0.012, y1, line);
}
export function roller(P, s0, s1, h, col = '#9a9da1', y0 = 0) {
  P.r(s0 - 0.1, y0, s1 + 0.1, y0 + h + 0.12, '#6d7075');
  P.r(s0, y0, s1, y0 + h, col);
  for (let y = y0 + 0.12; y < y0 + h; y += 0.12) P.r(s0, y - 0.012, s1, y + 0.012, 'rgba(0,0,0,0.12)');
}
// profiled steel sheet: upright ribs every `pitch` metres, a little dirt running down from the top and up from the foot
export function corrugated(P, s0, y0, s1, y1, base, { pitch = 0.2, rib = 'rgba(0,0,0,0.085)', dirt = 0.1 } = {}) {
  P.r(s0, y0, s1, y1, base);
  for (let s = s0 + pitch / 2; s < s1; s += pitch) P.r(s, y0, s + pitch * 0.32, y1, rib);
  if (dirt > 0) {
    P.grad(s0, y1 - 0.5, s1, y1, [[0, `rgba(60,60,55,${dirt})`], [1, 'rgba(60,60,55,0)']]);
    P.grad(s0, y0, s1, y0 + 0.45, [[0, 'rgba(70,62,50,0)'], [1, `rgba(70,62,50,${dirt * 1.6})`]]);
  }
}

// ---------------------------------------------------------------- painted wall pieces
// A collector of upright quads that share one picture. face(a, b, y0, y1, R, m0, m1): a wall from map point a to b
// seen from its outside with a on the viewer's LEFT, between heights y0 and y1, showing the region R of the picture
// from m0 to m1 metres along it (the whole region when left out). wall(A, B, centre, ...): the same for a wall of a
// building whose middle is `centre`: the points are put in order and the quad stands `out` metres off the wall.
export function wallQuads(AW, AH, ppm) {
  const pos = [], uv = [], nor = [], idx = [];
  const U = (m) => m / (AW / ppm), V = (m) => 1 - m / (AH / ppm);
  function face(a, b, y0, y1, R, m0 = 0, m1 = R.w) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, o = pos.length / 3;
    pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]);
    uv.push(U(R.x + m0), V(R.y + R.h), U(R.x + m1), V(R.y + R.h), U(R.x + m1), V(R.y), U(R.x + m0), V(R.y));
    for (let k = 0; k < 4; k++) nor.push(nx, 0, nz);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  function wall(A, B, centre, y0, y1, R, out = 0.06, m0 = 0, m1 = R.w) {
    const dx = B[0] - A[0], dz = B[1] - A[1], l = Math.hypot(dx, dz) || 1;
    let nx = -dz / l, nz = dx / l;                           // to the right of A..B seen from above
    const away = (A[0] + B[0]) / 2 - centre[0], awayZ = (A[1] + B[1]) / 2 - centre[1];
    let a = A, b = B;
    if (nx * away + nz * awayZ < 0) { a = B; b = A; nx = -nx; nz = -nz; }
    face([a[0] + nx * out, a[1] + nz * out], [b[0] + nx * out, b[1] + nz * out], y0, y1, R, m0, m1);
  }
  function mesh(mat) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setIndex(idx);
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    return m;
  }
  return { face, wall, mesh };
}

// ---------------------------------------------------------------- tyres
// Two tyres lying one on the other, 0.62 m across and 0.4 m high, in shades of white: the pile's colour comes from
// its instance (black, red, white). 96 triangles.
export function tyrePile() {
  const pos = [], col = [], idx = [];
  const SIDES = 8, R = 0.31, HOLE = 0.16;
  const ring = (y, r, c) => { const o = pos.length / 3; for (let k = 0; k < SIDES; k++) { const a = (k / SIDES) * Math.PI * 2; pos.push(Math.cos(a) * r, y, Math.sin(a) * r); col.push(c, c, c); } return o; };
  const band = (a, b) => { for (let k = 0; k < SIDES; k++) { const k2 = (k + 1) % SIDES; idx.push(a + k, a + k2, b + k, b + k, a + k2, b + k2); } };
  const rows = [ring(0, R - 0.03, 0.62), ring(0.05, R, 0.86), ring(0.17, R, 0.9), ring(0.2, R - 0.035, 0.42), ring(0.23, R, 0.9), ring(0.36, R, 1), ring(0.4, R - 0.05, 0.9), ring(0.4, HOLE, 0.62), ring(0.28, HOLE, 0.12)];
  for (let k = 0; k < rows.length - 1; k++) band(rows[k], rows[k + 1]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// instances of one shape at [x, y, z, yaw, sy, colour (THREE.Color)], in clumps of at most `per` so that the ones
// out of sight are not drawn
export function instanced(geo, mat, list, per = 160) {
  const out = [];
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  for (let o = 0; o < list.length; o += per) {
    const part = list.slice(o, o + per), im = new THREE.InstancedMesh(geo, mat, part.length);
    part.forEach(([x, y, z, yaw, sy, c], k) => {
      p.set(x, y, z); q.setFromAxisAngle(up, yaw); s.set(1, sy, 1);
      im.setMatrixAt(k, m.compose(p, q, s));
      if (c) im.setColorAt(k, c);
    });
    im.instanceMatrix.needsUpdate = true;
    if (im.instanceColor) im.instanceColor.needsUpdate = true;
    im.computeBoundingSphere();
    im.matrixAutoUpdate = false;
    out.push(im);
  }
  return out;
}

// ---------------------------------------------------------------- paint on the ground
// Flat coloured shapes lying on the ground (a blue bay, a green one, an island's top), one mesh for a place.
// quad(a, b, c, d, hex, n): corners in order round it, a..b and d..c its long sides, laid in n pieces so that it
// follows the slope; h(x, z) is the ground's height.
export function flatPaint(h, lift = 0.045) {
  // (a strip under THIN_W wide goes into a second list, drawn by a mesh of its own that fades out with distance:
  // src/world/thinfade.js, Martin 20 Dec 2026, the thin lines that blinked on a phone)
  const all = [[[], [], []], [[], [], []]], C = new THREE.Color();
  const mix = (p, q, t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
  function quad(a, b, c, d, hex, n = 1) {
    C.setHex(hex);
    const thin = Math.min(Math.hypot(a[0] - d[0], a[1] - d[1]), Math.hypot(b[0] - c[0], b[1] - c[1])) < THIN_W;
    const [pos, col, idx] = all[thin && THIN_ON ? 1 : 0];
    for (let i = 0; i < n; i++) {
      const o = pos.length / 3;
      for (const q of [mix(a, b, i / n), mix(d, c, i / n), mix(a, b, (i + 1) / n), mix(d, c, (i + 1) / n)]) { pos.push(q[0], h(q[0], q[1]) + lift, q[1]); col.push(C.r, C.g, C.b); }
      idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
    }
  }
  function one([pos, col, idx]) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    return m;
  }
  // the painted shapes as one mesh; its thin lines, if any, a child of it (`thin`) that fades out with distance
  function mesh() {
    const m = one(all[0]);
    if (all[1][2].length) {
      const t = one(all[1]);
      thinFade(t.material);
      t.name = 'thin lines';
      m.add(t); m.userData.thin = t;
    }
    return m;
  }
  return { quad, mesh, count: () => (all[0][2].length + all[1][2].length) / 6 };
}

// ---------------------------------------------------------------- walls from rows of one picture (Pirita Selver, 30 Nov)
// An atlas of rows, { name: [tile width m, height m] }: each row is one tile that repeats along a wall (u wraps), drawn
// with its own painter in metres. W: the picture's width in pixels (before paintScale).
export function rowAtlas(spec, W, k) {
  const rows = {};
  let y = 0;
  for (const [name, [m, h]] of Object.entries(spec)) { const px = Math.round((h * W) / m); rows[name] = { m, h, y, px }; y += px + 4; }
  const cv = document.createElement('canvas');
  cv.width = Math.round(W * k); cv.height = Math.round(y * k);
  const g = cv.getContext('2d');
  for (const R of Object.values(rows)) {
    R.v0 = 1 - (R.y + R.px) / y; R.v1 = 1 - R.y / y;
    const ppm = W / R.m;
    R.P = painterFor(g, { x: 0, y: R.y / ppm, w: R.m, h: R.h }, ppm, k);
  }
  return { cv, g, rows };
}
// Upright quads showing rows of a rowAtlas: face(a, b, y0, y1, row, m0, yIn) with a on the viewer's left (its outside
// faces the viewer); prism(pts, y0, y1, rowOf, out): the walls round an outline of map points, rowOf(i, a, b, nx, nz) naming
// each side's row (n: its outward direction) (or null for none), standing `out` off the outline.
export function rowStrips(rows) {
  const pos = [], uv = [], nor = [], idx = [];
  function face(a, b, y0, y1, row, m0 = 0, yIn = 0) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l, o = pos.length / 3;
    const R = rows[row], f = (y) => R.v0 + (R.v1 - R.v0) * Math.max(0, Math.min(1, y / R.h)), v0 = f(yIn), v1 = f(yIn + y1 - y0);
    pos.push(a[0], y0, a[1], b[0], y0, b[1], b[0], y1, b[1], a[0], y1, a[1]);
    uv.push(m0 / R.m, v0, (m0 + l) / R.m, v0, (m0 + l) / R.m, v1, m0 / R.m, v1);
    for (let k = 0; k < 4; k++) nor.push(nx, 0, nz);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  function prism(pts, y0, y1, rowOf, out = 0.04, yIn = 0) {
    const n = pts.length, cw = area(pts) > 0;              // (positive: clockwise seen from above, as x east and z south)
    for (let i = 0; i < n; i++) {
      const a = pts[i], b = pts[(i + 1) % n], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
      let nx = dz / l, nz = -dx / l;                       // outward for a clockwise outline
      if (!cw) { nx = -nx; nz = -nz; }
      const row = rowOf(i, a, b, nx, nz);
      if (!row) continue;
      const A = [a[0] + nx * out, a[1] + nz * out], B = [b[0] + nx * out, b[1] + nz * out];
      if (cw) face(B, A, y0, y1, row, 0, yIn); else face(A, B, y0, y1, row, 0, yIn);
    }
  }
  function mesh(mat) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setIndex(idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat);
    m.receiveShadow = true; m.matrixAutoUpdate = false;
    return m;
  }
  return { face, prism, mesh };
}
// twice the signed area of an outline of map points (x, z)
export function area(pts) {
  let s = 0;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) s += (pts[j][0] - pts[i][0]) * (pts[j][1] + pts[i][1]);
  return s;
}
// a flat lid over an outline of map points at height y, facing up
export function lid(pts, y) {
  const tri = THREE.ShapeUtils.triangulateShape(pts.map(([x, z]) => new THREE.Vector2(x, z)), []);
  const pos = [];
  for (const [a, b, c] of tri) {
    const A = pts[a], B = pts[b], C = pts[c];
    const up = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) < 0;   // (x, z) turning so the normal is +y
    for (const q of up ? [A, B, C] : [A, C, B]) pos.push(q[0], y, q[1]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}
export function canvasTex(cv, repeat = true) {
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repeat) t.wrapS = THREE.RepeatWrapping;
  return t;
}
