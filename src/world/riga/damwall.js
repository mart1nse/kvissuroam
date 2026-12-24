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
