// The player's own car in the sun's shadow pass (Martin, 22 Dec 2026: "a thorough performance ... optimization"). It was
// drawn there whole every frame: 25 to 67 thousand triangles into a picture whose dots are 7 cm on the ground, nine in
// ten of all that pass drew on a phone. Now a wheel's shadow is a drum of its size, and that of a scanned body is the
// same corners in the light list of triangles another player's car is drawn with past 25 m (thinned in the car worker,
// no corner moved more than 3 cm), a drawn body's pieces the same corners in a list no place of which is over 2 cm off. They are pieces that only the shadow pass draws (`userData.shadowOnly`, src/still.js),
// hung on what they stand for, so they steer and turn with it. The car as it is seen is untouched. `?carshadow=0` the
// whole car, as before.
import * as THREE from 'three';
import { lightenInWorker, thinInWorker } from './models/index.js';

const ON = typeof location === 'undefined' || !/[?&]carshadow=0\b/.test(location.search);
const MANY = 6000;                       // (corners in a list worth thinning)
const mats = new Map();                  // (one a side the car's own surfaces are drawn from: nothing of them is ever seen)
function plain(side) {
  let m = mats.get(side);
  if (!m) { m = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side }); m.name = 'car shadow'; m.userData.shared = true; mats.set(side, m); }
  return m;
}
export function piece(geometry, side, name) {
  const m = new THREE.Mesh(geometry, plain(side));
  m.name = name; m.castShadow = true; m.userData.shadowOnly = true;
  return m;
}
const shown = (o, top) => { for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q === top) return true; } return false; };

// the wheel's drum: as wide and as big round as all that turns with it
function drum(spin) {
  const box = new THREE.Box3(), one = new THREE.Box3(), inv = new THREE.Matrix4().copy(spin.matrixWorld).invert(), rel = new THREE.Matrix4(), parts = [];
  spin.traverse((o) => {
    if (!o.isMesh || !o.castShadow || o.userData.shadowOnly) return;
    const g = o.geometry;
    if (!g.boundingBox) { if (!g.attributes.position?.array) return; g.computeBoundingBox(); }
    box.union(one.copy(g.boundingBox).applyMatrix4(rel.multiplyMatrices(inv, o.matrixWorld)));
    parts.push(o);
  });
  if (!parts.length || box.isEmpty()) return;
  const s = box.getSize(new THREE.Vector3()), c = box.getCenter(new THREE.Vector3());
  const axis = s.x <= s.y && s.x <= s.z ? 'x' : s.z <= s.y ? 'z' : 'y', w = s[axis], r = Math.max(s.x, s.y, s.z) / 2;
  const g = new THREE.CylinderGeometry(r * 0.99, r * 0.99, w, 20, 1);
  if (axis === 'x') g.rotateZ(Math.PI / 2); else if (axis === 'z') g.rotateX(Math.PI / 2);
  g.translate(c.x, c.y, c.z);
  spin.add(piece(g, THREE.FrontSide, 'wheel shadow'));
  for (const o of parts) o.castShadow = false;
}

// model: the car as built (its scanned body may come later: model.ready); id: which car; still(): is it the player's yet?
export function lightShadow(model, id, still) {
  if (!ON || !model?.wheels) return;
  const top = model.group;
  top.updateMatrixWorld(true);
  for (const w of Object.values(model.wheels)) if (w?.spin) drum(w.spin);
  const body = () => {
    if (!still()) return;
    const big = [];
    top.traverse((o) => {
      const g = o.geometry, p = g?.attributes?.position;
      if (!o.isMesh || !o.castShadow || o.userData.shadowOnly || !p || (g.index ? !g.index.array : !(g.attributes.normal?.array instanceof Float32Array)) || (g.index ? g.index.count : p.count) < MANY || o.material?.transparent || g.groups.length > 1 || Array.isArray(o.material)) return;
      if (!p || p.isInterleavedBufferAttribute || !(p.array instanceof Float32Array) || p.itemSize !== 3 || !shown(o, top)) return;
      big.push(o);
    });
    for (const o of big) {
      const g = o.geometry, p = g.attributes.position, n = g.index ? g.index.count : p.count;
      (g.index ? thinInWorker(id, Uint32Array.from(g.index.array), p.array, Math.floor(n / 12) * 3) : lightenInWorker(id, { pos: p.array, nrm: g.attributes.normal.array, uv: null, list: null, err: 0.02 })).then((idx) => {
        if (!idx || idx.length > n * 0.75 || !still() || !o.parent) return;
        const l = new THREE.BufferGeometry();
        l.setAttribute('position', p);
        l.setIndex(new THREE.BufferAttribute(idx, 1));
        if (!g.boundingSphere) g.computeBoundingSphere();
        l.boundingSphere = g.boundingSphere;
        const t = piece(l, o.material.side, 'body shadow');
        t.position.copy(o.position); t.quaternion.copy(o.quaternion); t.scale.copy(o.scale);
        o.parent.add(t);
        o.castShadow = false;
      }, () => {});
    }
  };
  if (model.ready) model.ready.then(body, () => {}); else body();
}
