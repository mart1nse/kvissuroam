// One big piece of triangles as several by squares of ground, so that a frame draws only the squares in view (22 Dec
// 2026, Martin's round of optimizations: the lines, kerbs and wear of a whole lap were one piece each, drawn whole from
// every place on it). The squares share the piece's own lists of corners, on the page and on the card; each has only its
// own list of triangles and its own bounds. For a piece that stays as long as the page does: letting one of them go
// would take the shared corners off the card with it.
import * as THREE from 'three';

export function cutSquares(geo, size = 200) {
  const P = geo.attributes.position, n = geo.index ? geo.index.count : P.count, I = geo.index?.array;
  const cells = new Map();
  for (let i = 0; i < n; i += 3) {
    const a = I ? I[i] : i, b = I ? I[i + 1] : i + 1, c = I ? I[i + 2] : i + 2;
    const k = Math.floor((P.getX(a) + P.getX(b) + P.getX(c)) / 3 / size) * 65536 + Math.floor((P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3 / size);
    let l = cells.get(k);
    if (!l) cells.set(k, l = []);
    l.push(a, b, c);
  }
  const out = [], at = new THREE.Vector3(), box = new THREE.Box3();
  for (const l of cells.values()) {
    const g = new THREE.BufferGeometry();
    for (const name in geo.attributes) g.setAttribute(name, geo.attributes[name]);
    g.setIndex(new THREE.BufferAttribute(P.count > 65535 ? new Uint32Array(l) : new Uint16Array(l), 1));
    box.makeEmpty();
    for (const v of l) box.expandByPoint(at.fromBufferAttribute(P, v));
    g.boundingBox = box.clone();
    g.boundingSphere = new THREE.Sphere();
    box.getCenter(g.boundingSphere.center);
    let r = 0;
    for (const v of l) r = Math.max(r, at.fromBufferAttribute(P, v).distanceToSquared(g.boundingSphere.center));
    g.boundingSphere.radius = Math.sqrt(r);
    out.push(g);
  }
  return out;
}
