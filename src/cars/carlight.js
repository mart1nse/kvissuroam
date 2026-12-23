// The player's own car in fewer triangles where nobody can tell (Martin, 23 Dec 2026, of ten ideas for Pärnu: "Do 1 2 3 4 5 6
// 7 8 10", the fourth a lighter own car on the lowest level): it was 43 to 67 thousand triangles whatever the graphics level,
// a quarter of all that the lowest one draws in a street. Each big piece gets a second list of triangles over its own
// corners (src/cars/lighten.js, in the car worker), no place on the car moved more than ERR: a third of a dot from the chase
// camera on a computer, less on a phone. The same corners, pictures, materials and programs; some 100 KB for the list.
// Shown while driving, on the graphics levels under full effects and on every phone (`want`, src/main.js); the garage, where
// the camera goes round the car close by, has the whole one. `?carlight=0` always whole, `?carlight=1` light on every level.
import * as THREE from 'three';
import { lightenInWorker } from './models/index.js';

export const CAR_LIGHT = typeof location === 'undefined' ? null : new URLSearchParams(location.search).get('carlight');
const MANY = 1000;                       // (triangles in a piece worth a second list)
const ERR = 0.003;                       // m
const PICTURES = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'bumpMap', 'alphaMap', 'clearcoatMap'];
const shown = (o, top) => { for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q === top) return true; } return false; };
export const floats = (a) => (a ? (a.array instanceof Float32Array && !a.isInterleavedBufferAttribute ? a.array : Float32Array.from({ length: a.count * a.itemSize }, (_, i) => a.getComponent(Math.floor(i / a.itemSize), i % a.itemSize))) : null);
export const pictured = (m) => PICTURES.some((k) => m[k]);

// model: the car as built (its scanned body may come later: model.ready); id: which car; still(): is it the player's yet?
export function lightCar(model, id, still) {
  const pairs = [];                      // [a piece's own shape, the same corners with the light list]
  const meshes = [];                     // [mesh, pair]
  let on = false;
  // (what one has been given since, a car's contact shading say, the other has too)
  const put = ([mesh, pair]) => {
    const now = mesh.geometry, then = pair[on ? 1 : 0];
    if (now === then || (now !== pair[0] && now !== pair[1])) return;
    for (const k of Object.keys(now.attributes)) if (then.attributes[k] !== now.attributes[k]) then.setAttribute(k, now.attributes[k]);
    mesh.geometry = then;
  };
  const gather = () => {
    if (!still()) return;
    const by = new Map();
    model.group.traverse((o) => {
      const g = o.geometry, p = g?.attributes?.position;
      if (!o.isMesh || o.userData.shadowOnly || !p || !g.attributes.normal || g.groups.length > 1 || Array.isArray(o.material) || !shown(o, model.group)) return;
      if ((g.index ? g.index.count : p.count) < MANY * 3 || !p.array || (g.index && !g.index.array) || (o.material.transparent && !o.material.depthWrite)) return;
      if (by.has(g)) by.get(g).push(o); else by.set(g, [o]);
    });
    for (const [g, list] of by) {
      lightenInWorker(id, { pos: floats(g.attributes.position), nrm: floats(g.attributes.normal), uv: list.some((o) => pictured(o.material)) ? floats(g.attributes.uv) : null, list: g.index ? Uint32Array.from(g.index.array) : null, err: ERR }).then((idx) => {
        if (!idx || idx.length > (g.index ? g.index.count : g.attributes.position.count) * 0.8 || !still()) return;
        const l = new THREE.BufferGeometry();
        l.setIndex(new THREE.BufferAttribute(g.attributes.position.count > 65535 ? idx : Uint16Array.from(idx), 1));
        if (!g.boundingSphere) g.computeBoundingSphere();
        l.boundingSphere = g.boundingSphere; l.boundingBox = g.boundingBox;
        const pair = [g, l];
        pairs.push(pair);
        for (const o of list) { meshes.push([o, pair]); put(meshes.at(-1)); }
      }, () => {});
    }
  };
  if (model.ready) model.ready.then(gather, () => {}); else gather();
  return {
    want(v) { if (v !== on) { on = v; meshes.forEach(put); } },
    // before the car goes: its own shapes back on, and the light lists let go (their corners are the shapes' own)
    free() { on = false; meshes.forEach(put); for (const [, l] of pairs) { for (const k of Object.keys(l.attributes)) l.deleteAttribute(k); l.dispose(); } meshes.length = pairs.length = 0; },
    get triangles() { return pairs.map(([g, l]) => [(g.index ? g.index.count : g.attributes.position.count) / 3, l.index.count / 3]); },
    get on() { return on; },
  };
}
