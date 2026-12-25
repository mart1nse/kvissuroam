// The walls of Riga's highways on dams (a deck with `wall`, tools/riga/ends.py; src/world/decks.js asks): concrete down to the ground, a shade darker at its
// foot and from one stretch to the next, with a pale parapet as thick as it is beside the road. One merged piece a map square, one shared grain picture.
import * as THREE from 'three';
import { grainy, metreUV } from '../grain.js';
import { slim } from '../slim.js';

const TOP = new THREE.Color(0xa8a2ae), FOOT = new THREE.Color(0x857f8d), PALE = new THREE.Color(0xc6c0ca), UP = 0.85, WIDE = 0.28;
let mat = null;

// a, b: the deck's edge at two stations; ia, ib: the same points WIDE further in; ya, yb: where the wall ends in the ground; rail: whether a parapet stands on it
export function damSide(out, a, b, ia, ib, ya, yb, rail) {
  const up = rail ? UP : 0, band = rail ? UP - 0.3 : -0.35, tone = 0.95 + 0.1 * Math.abs(Math.sin(a[0] * 1.7 + a[2] * 2.3));
  const put = (p, y, c, k) => { out.pos.push(p[0], y, p[2]); out.col.push(c.r * k, c.g * k, c.b * k); };
  const face = (p, q, p1, q1, p0, q0, hi, lo, k, s = p, t = q) => {
    put(p, p1, hi, k); put(q, q1, hi, k); put(s, p0, lo, k);
    put(s, p0, lo, k); put(q, q1, hi, k); put(t, q0, lo, k);
  };
  face(a, b, a[1] + band, b[1] + band, ya, yb, TOP, FOOT, tone);                          // the wall
  face(a, b, a[1] + up, b[1] + up, a[1] + band, b[1] + band, PALE, PALE, 1);              // the band along its top
  if (!rail) return;
  face(a, b, a[1] + up, b[1] + up, ia[1] + up, ib[1] + up, PALE, PALE, 1.04, ia, ib);     // the parapet's top and its side by the road
  face(ia, ib, ia[1] + up, ib[1] + up, ia[1], ib[1], PALE, TOP, 1);
}

// One piece (i) of a street tunnel (a deck with `tube`: how far from its middle its walls stand; tools/riga/tubes.py): its two walls, a lamp to each side under the
// slab every 8 m, and at its ends the wall round the mouth with a parapet over it. ha, hb: how thick the slab is.
export function tube(out, lamps, world, d, i, ha, hb) {
  const P = d.pts, mid = 2 + ((P[0].length - 2) >> 1), a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
  const at = (p, along, o, y) => [p[0] + (dx / l) * along + nx * o, y, p[1] + (dz / l) * along + nz * o], foot = (p) => world.heightAt(p[0], p[2]) - 0.5;
  // (where the trench's floor is asked: a step inside the wall, the ground beside it stands up to the slab)
  const low = (p, sg) => foot([p[0] - nx * 0.8 * sg, 0, p[2] - nz * 0.8 * sg]);
  for (const sg of [1, -1]) {
    const p = at(a, 0, d.tube * sg, a[mid] - ha + 0.03), q = at(b, 0, d.tube * sg, b[mid] - hb + 0.03);
    damSide(out, p, q, p, q, low(p, sg), low(q, sg), false);
    for (let m = 1; m < Math.max(2, Math.round(l / 8) + 1); m++) {
      const t = (m - 0.5) / Math.max(1, Math.round(l / 8)), y = a[mid] - ha + (b[mid] - hb - a[mid] + ha) * t - 0.04, o = (d.tube - 1.5) * sg;
      const c = [at(a, t * l - 0.8, o - 0.11, y), at(a, t * l + 0.8, o - 0.11, y), at(a, t * l - 0.8, o + 0.11, y), at(a, t * l + 0.8, o + 0.11, y)];
      lamps.push(...c[0], ...c[1], ...c[2], ...c[2], ...c[1], ...c[3]);
    }
  }
  for (const [p, h, sg] of [...(i === 0 ? [[a, ha, 1]] : []), ...(i === P.length - 2 ? [[b, hb, -1]] : [])]) {
    const w = Math.min(d.hw, d.tube + 3.2) + 1.5, X = [-w, -d.tube, d.tube, w];
    for (let k = 0; k < 3; k++) {
      const q = at(p, 0, X[k], p[mid]), r = at(p, 0, X[k + 1], p[mid]), u = at(p, WIDE * sg, X[k], p[mid]), v = at(p, WIDE * sg, X[k + 1], p[mid]);
      const y = (e) => (k === 1 ? p[mid] - h : Math.min(p[mid] - h, foot(at(p, -1.2 * sg, e, 0))));
      damSide(out, q, r, u, v, y(X[k]), y(X[k + 1]), true);
    }
  }
}

export function damMesh(out) {
  mat ||= Object.assign(grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'concrete'), { name: 'dam walls' });
  mat.userData.shared = true;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(out.pos), 3));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(out.col), 3));
  g.computeVertexNormals();
  const m = new THREE.Mesh(slim(metreUV(g, 'concrete')), mat);
  m.castShadow = m.receiveShadow = true;
  m.name = 'dam walls';
  return m;
}
