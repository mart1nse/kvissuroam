// The look of the blocks that stand 10 cm out of a wall (src/cars/snag.js; Martin, 30 Dec 2026: "take like 10cm of the wall out abruptly"): a slab's end that has come forward at
// a concrete wall, a splice plate with its bolts round a steel rail, a post at an air fence. One shape a kind as copies, one drawing for a whole lap, near enough to the car
// alone. The faces the cars come at are worn yellow, as a wall's open end is, so one sees them in time.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { grainy, metreUV } from './grain.js';
import { roundAll } from '../still.js';
import { SNAG_OUT } from '../cars/snag.js';

// [half as long along the wall, foot, top, how far back into the wall] (m), its grain and colours: the front, the faces the cars come at
const KINDS = {
  concrete: { box: [0.24, -0.25, 1.1, 0.12], grain: 'concrete', front: 0xb5b0a8, side: 0xd2a94e, bolts: false },
  rail: { box: [0.17, 0.26, 1.0, 0.12], grain: 'metal', front: 0xb4b7bd, side: 0xd2a94e, bolts: true },
  post: { box: [0.09, -0.3, 1.34, 0.12], grain: 'metal', front: 0xa9adb4, side: 0xd2a94e, bolts: true },
};
const shapes = new Map();
function shapeOf(kind) {
  if (shapes.has(kind)) return shapes.get(kind);
  const K = KINDS[kind], [w, y0, y1, back] = K.box, list = [], front = new THREE.Color(K.front), side = new THREE.Color(K.side);
  const box = (a, b, c, d, e, f, tone) => {
    const g = new THREE.BoxGeometry(b - a, d - c, f - e); g.translate((a + b) / 2, (c + d) / 2, (e + f) / 2);
    const nor = g.attributes.normal, pos = g.attributes.position, col = new Float32Array(nor.count * 3);
    for (let i = 0; i < nor.count; i++) {
      const q = tone || (Math.abs(nor.getX(i)) > 0.5 ? side : front), up = (pos.getY(i) - y0) / (y1 - y0), k = 0.62 + 0.38 * Math.min(1, up * 1.6);       // (dirt at its foot)
      col[i * 3] = q.r * k; col[i * 3 + 1] = q.g * k; col[i * 3 + 2] = q.b * k;
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); list.push(g);
  };
  // (z 0 is its front: the wall's face stands SNAG_OUT behind it)
  box(-w, w, y0, y1, -SNAG_OUT - back, 0);
  if (K.bolts) { const dark = new THREE.Color(0x6d7078), b = 0.018; for (const y of [0.18, 0.5, 0.82]) for (const u of w > 0.12 ? [-0.55, 0.55] : [0]) { const q = y0 + (y1 - y0) * y; box(u * w - b, u * w + b, q - b, q + b, -0.01, 0.014, dark); } }
  // (concrete: a yellow band along its top edge, broken by a joint)
  else { const y = y1 - 0.2; box(-w - 0.004, w + 0.004, y, y1 + 0.004, -SNAG_OUT - back, 0.004, side); }
  const g = metreUV(mergeGeometries(list), K.grain);
  shapes.set(kind, g);
  return g;
}
const paints = new Map(), paint = (grain) => { if (!paints.has(grain)) paints.set(grain, grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), grain)); return paints.get(grain); };

// the pieces of one kind: `list` as addSnags got it (a block's foot on the wall's face, the way out), `ground(x, z)` what they stand on
export function snagBlocks(kind, list, ground, { within = 220, name = 'wall blocks' } = {}) {
  const K = KINDS[kind], im = new THREE.InstancedMesh(shapeOf(kind), paint(K.grain), list.length), m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  list.forEach((s, i) => { const x = s.x + s.nx * SNAG_OUT, z = s.z + s.nz * SNAG_OUT; m.compose(p.set(x, ground(x, z), z), q.setFromAxisAngle(up, Math.atan2(s.nx, s.nz)), one); im.setMatrixAt(i, m); });
  im.name = name; im.userData.within = within; im.castShadow = false; im.receiveShadow = true; im.matrixAutoUpdate = false;
  roundAll(im, 0.5);
  return im;
}
