// A thing taken out of the merged piece it is drawn in, so that a car can knock it over: its triangles in that piece's list are emptied, and what tumbles is
// a shape of the same corners with those triangles as a list of its own. So nothing is held for it before it is hit but the piece's list of triangles, which
// has to stay on the page (never `cardOnlyIndex` there); its corners may be the card's alone. For `world.giveWay` (src/world/props.js): Riga's and Helsinki's
// wires' poles, Biķernieki's lamps and boards, the landmarks' posts (Martin, 30 Dec 2026: "make more of the road furniture and posts break and or move").
import * as THREE from 'three';

// pieces: [mesh, [first, how many, first ...] (places in its list of triangles, corners counted), standIn: true (a far form, not what tumbles)];
// x, y, z where the thing stands; box [x0, y0, z0, x1, y1, z1] round it from there
export function cutOut(pieces, x, y, z, box) {
  const kept = [];
  let out = false;
  return {
    hide() {
      if (out) return;
      out = true;
      for (const [m, runs, far] of pieces) {
        const I = m.geometry.index;
        if (!I?.array) continue;
        let n = 0, at = 0;
        for (let i = 1; i < runs.length; i += 2) n += runs[i];
        const own = far || !make ? null : new I.array.constructor(n);
        for (let i = 0; i < runs.length; i += 2) {
          const a = runs[i], b = a + runs[i + 1];
          if (own) { own.set(I.array.subarray(a, b), at); at += b - a; }
          I.array.fill(0, a, b); I.addUpdateRange(a, b - a);
        }
        I.needsUpdate = true;
        m.userData.shadowNow = true;                             // (its shade in the kept shadow goes with it)
        if (own) kept.push([m, own]);
      }
    },
    make,
  };
  function make() {
    return kept.map(([m, own]) => {
      const g = new THREE.BufferGeometry();
      for (const k in m.geometry.attributes) g.setAttribute(k, m.geometry.attributes[k]);
      g.setIndex(new THREE.BufferAttribute(own, 1));
      const o = m.position, b = new THREE.Box3(new THREE.Vector3(box[0], box[1], box[2]), new THREE.Vector3(box[3], box[4], box[5]));
      g.boundingBox = b.clone().translate(new THREE.Vector3(x - o.x, y - o.y, z - o.z));
      g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
      g.userData.boxed = g.userData.lent = true;                 // (lent: its corners are the standing piece's, not to be thrown away with it)
      const it = new THREE.Mesh(g, m.material);
      it.position.set(o.x - x, o.y - y, o.z - z);
      it.receiveShadow = m.receiveShadow; it.castShadow = m.castShadow; it.renderOrder = m.renderOrder;
      it.userData.box = b;
      return it;
    });
  }
}
// throw such a shape away, its corners not with it
export function letLent(g) { for (const k of Object.keys(g.attributes)) g.deleteAttribute(k); g.dispose(); }
