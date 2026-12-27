// What the local heroes' places share (Martin, 26 Dec 2026: "remake the local heroes. lifter and his equipment ... runners in äksi ... the disc golf family with
// their drinks and discs. do it all in blender"): the lifter of Jänese tänav (janese.js), the jogger and the boys (aksi.js, karkna.js) and the family of Sireli 7a
// (discgolf.js) ask here for their people and things as Blender made them (tools/heroes). Each has null for an answer where the look is the old one, on a weak
// computer or where a file did not come, and then builds the plain shapes it always had. ?heroes=0 the plain ones.
// All of it is for a build in the work queue: a file is waited for there, and what is added is let into the picture by the warmer.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { TOOME_PREVIEW } from '../city.js';
import { MOVING } from '../shadowcache.js';
import { loadUnits, tinted } from './blenderkit.js';
import { slim } from './slim.js';
import { cardOnly } from './cardonly.js';
import { figureSteps } from './figure.js';
import { boyFine } from './herofine.js';
import { STRIDE } from './kids.js';

export const HEROES = TOOME_PREVIEW && new URLSearchParams(location.search).get('heroes') !== '0';
const MADE = 2;                                                  // (raise it when gear.bin changes)
const NAMES = ['mint', 'lilac'], SIZE = 0.79;                    // (the two boys, in the order of BOYS in kids.js, and how big they are drawn)
let solid = null, clear = null;

// a person's file, or null
export function* heroFile(name, shadows) { return HEROES ? yield* figureSteps(name, !shadows) : null; }
// their things' file, or null
export function* heroGear() {
  if (!HEROES) return null;
  let file;
  loadUnits(`/data/heroes/gear.bin?v=${MADE}`).then((f) => { file = f; });
  while (file === undefined) yield 'wait';
  if (file && !solid) {
    solid = new THREE.MeshLambertMaterial({ vertexColors: true }); solid.name = 'heroes things';
    clear = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false }); clear.name = 'heroes glass';
  }
  return file;
}
// parts of units as one shape: what = [[unit, { part: its colour, 0xffffff as it was made }], ...]
const shapes = new Map();
export function gearShape(file, what) {
  const key = JSON.stringify(what);
  let g = shapes.get(key);
  if (!g) {
    const all = what.map(([u, parts]) => tinted(file, u, parts || Object.fromEntries(Object.keys(file.head.units[u].pieces).filter((p) => p !== 'clear').map((p) => [p, 0xffffff]))));
    g = all.length > 1 ? mergeGeometries(all) : all[0];
    g.computeBoundingSphere(); g.computeBoundingBox(); g.userData.boxed = true;
    shapes.set(key, g = slim(g)); cardOnly(g);
  }
  return g;
}
export function gearMesh(file, what, shadows, glass = false) {
  const m = new THREE.Mesh(gearShape(file, what), glass ? clear : solid);
  m.castShadow = !!shadows && !glass; m.receiveShadow = !glass; m.name = `heroes ${what[0][0]}`;
  return m;
}
// a fine form within `near` metres of the camera and a simple one past that, which casts the shadow for both
export function gearPair(file, fine, far, near, shadows) {
  const g = new THREE.Group(), a = gearMesh(file, fine, false), b = gearMesh(file, far, shadows);
  if (!b.geometry.userData.shared) { b.geometry.userData.shared = true; b.geometry.boundingSphere.copy(a.geometry.boundingSphere); }      // (one ball for both, so one of them is always drawn)
  a.userData.within = near; b.userData.beyond = near; b.userData.casts = true;
  g.add(a, b);
  return g;
}
// a glass: what it holds and the glass itself
export function gearGlass(file, unit, shadows) {
  const g = new THREE.Group();
  g.add(gearMesh(file, [[unit, null]], shadows), gearMesh(file, [[unit, { clear: 0xffffff }]], false, true));
  return g;
}
// somebody who moves by himself: drawn anew over the sun's kept shadow, as his matrix does not tell that he moves
export function alive(group) { MOVING.add(group); return group; }

// one of the two boys as kids.js' buildBoy gives him, or null
export function* heroBoy(i, stand, { shadows, seed }) {
  const file = yield* heroFile(NAMES[i], shadows), gear = file && (yield* heroGear());
  if (!gear) return null;
  const phone = stand === 'phone' ? gearMesh(gear, [['phone', null]], shadows) : null;
  if (phone) phone.scale.setScalar(1 / SIZE);
  const fig = boyFine(file, { size: SIZE, stride: STRIDE, stand, phone, seed, shadows });
  alive(fig.group);
  return fig;
}
