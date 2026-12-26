// A person made in Blender and moved here: the local heroes (tools/heroes, Martin, 26 Dec 2026: "remake the local heroes ... do it all in blender"): the lifter on
// Jänese tänav, the jogger and the two boys of Äksi, the family at their disc golf. One skinned mesh a person with one picture, where each was some 45 plain shapes.
//   figureSteps(name): for a build in the work queue; the person's file and picture, or null where they cannot be had (the plain figure then stays)
//   new Figure(file, k): a person to be put into a group that is drawn k times as big as it is written. Everything it is told and tells is in that group's own
//   metres: he looks to -z, y up, the ground at y = 0, the left hand at -x. A pose is told from the inside out, `body` first, then `leg` and `arm`, then `done`.
// The bones are flat: each has a turn from how it was modelled and the place of its own joint, worked out here in plain numbers and handed to three.js as the
// picture of matrices its skinning reads; three.js' own tree of bones is not used. Nothing is made anew from frame to frame.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { canvasPage, frontPacking } from './packfront.js';

const MADE = 1;                                                  // (raise it when the files change: a browser keeps what it has)
const files = new Map();

async function unpacked(r) {
  if (!r.ok) throw new Error(r.status);
  const b = await r.arrayBuffer(), u = new Uint8Array(b, 0, 2);
  return u[0] === 0x1f && u[1] === 0x8b ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b;
}
export function* figureSteps(name, small = false) {
  let f = files.get(name);
  if (!f) {
    files.set(name, f = { name, ready: false, failed: false });
    const at = `/data/heroes/${name}`;
    Promise.all([fetch(`${at}.bin?v=${MADE}`).then(unpacked), fetch(`${at}.webp?v=${MADE}`).then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then((b) => createImageBitmap(b))])
      .then(([buf, img]) => { f.buf = buf; f.img = img; }).catch((e) => { console.warn('hero stays plain:', name, e.message); f.failed = true; });
    while (!f.buf && !f.failed) yield 'wait';
    if (f.failed) return null;
    yield 'frame';
    read(f, f.buf);
    // (1024 pixels; where the card takes no packed picture a phone has half of that)
    const px = small && !frontPacking() ? 512 : f.img.width, cv = document.createElement('canvas');
    cv.width = cv.height = px;
    cv.getContext('2d', { willReadFrequently: frontPacking() }).drawImage(f.img, 0, 0, px, px);
    f.img.close(); f.img = f.buf = null;
    yield;
    f.mat = new THREE.MeshLambertMaterial({ map: yield* canvasPage(cv), side: THREE.DoubleSide, shadowSide: THREE.BackSide });      // (the inside of a collar, a cuff, a cap)
    f.mat.name = 'hero';
    f.mat.onBeforeCompile = plainCloth;
    f.ready = true;
  }
  while (!f.ready && !f.failed) yield 'wait';
  return f.failed ? null : f;
}

// (a hook of its own, one for all of them, so the one all plain materials share leaves them alone: a blue shirt is no window, ../glass.js)
function plainCloth() {}

function read(f, buf) {
  const n0 = new DataView(buf).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0))), n = h.n;
  let o = 4 + n0;
  const next = (T, size, norm) => { const a = new THREE.BufferAttribute(new T(buf.slice(o, o += n * size * T.BYTES_PER_ELEMENT)), size, norm); return a; };
  f.attrs = { position: next(Int16Array, 4, false), normal: next(Int8Array, 4, true), uv: next(Uint16Array, 2, true), skinIndex: next(Uint8Array, 4, false), skinWeight: next(Uint8Array, 4, true) };
  f.index = new THREE.BufferAttribute(new Uint16Array(buf.slice(o)), 1);
  f.lists = h.lists; f.bones = h.bones; f.top = h.top;
  f.J = Object.fromEntries(Object.entries(h.J).map(([k, v]) => [k, new THREE.Vector3(...v)]));
  f.place = new THREE.Matrix4().makeScale(h.scale, h.scale, h.scale).setPosition(...h.at);
}

const X = new THREE.Vector3(1, 0, 0), FORWARD = new THREE.Vector3(0, 0, -1), ONE = new THREE.Quaternion(), NONE = new THREE.Matrix4();
const m4 = new THREE.Matrix4(), va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3(), vd = new THREE.Vector3(), vn = new THREE.Vector3(), vp = new THREE.Vector3(), vo = new THREE.Vector3(), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), qc = new THREE.Quaternion();
// the turn whose x goes along d and whose z is as near n as it can be
function frame(d, n, out) {
  va.copy(d).normalize(); vb.crossVectors(n, va).normalize(); vc.crossVectors(va, vb);
  return out.setFromRotationMatrix(m4.makeBasis(va, vb, vc));
}
// how a limb of two parts bends: where its middle joint is, for a root a, an end c, the parts' lengths and the side it bends to (pole). false: too far, stretched out
function knee(a, c, l1, l2, pole, out) {
  vd.subVectors(c, a);
  const far = vd.length(), L = Math.min(far, l1 + l2 - 1e-4);
  vd.multiplyScalar(1 / (far || 1));
  const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  vp.copy(pole).addScaledVector(vd, -pole.dot(vd)).normalize();
  out.copy(a).addScaledVector(vd, x).addScaledVector(vp, h);
  vn.crossVectors(vp, vd);                                     // (the hinge)
}

const PAD_IN = 0.045, PAD_DOWN = 0.03;
const HALVES = [['shoulderL', 'chest', 'uarmL'], ['shoulderR', 'chest', 'uarmR'], ['elbowL', 'uarmL', 'farmL'], ['elbowR', 'uarmR', 'farmR'], ['hipL', 'pelvis', 'thighL'], ['hipR', 'pelvis', 'thighR'], ['kneeL', 'thighL', 'shinL'], ['kneeR', 'thighR', 'shinR']];

export class Figure {
  constructor(file, k = 1, shadows = false) {
    this.file = file; this.k = k;
    const J = file.J, n = file.bones.length, g = new THREE.BufferGeometry();
    for (const a in file.attrs) g.setAttribute(a, file.attrs[a]);
    g.setIndex(file.index);
    this.at = Object.fromEntries(file.bones.map((b, i) => [b, i]));
    this.turn = file.bones.map(() => new THREE.Quaternion()); this.spot = file.bones.map((b) => (J[b] ? J[b].clone() : new THREE.Vector3()));      // (each bone's turn, where its joint is now)
    this.rest = file.bones.map((b) => J[b] || new THREE.Vector3());
    this.half = HALVES.map(([h, a, b]) => { this.rest[this.at[h]] = J[b]; return [this.at[h], this.at[a], this.at[b]]; });
    this.pads = ['L', 'R'].map((g) => { const way = J['farm' + g].clone().sub(J['uarm' + g]).normalize(); return { way, slope: way.y, inside: new THREE.Vector3(-Math.sign(J['uarm' + g].x), 0, 0) }; });
    const side = 4 * Math.ceil(Math.sqrt(n * 4) / 4), data = new Float32Array(side * side * 4), tex = new THREE.DataTexture(data, side, side, THREE.RGBAFormat, THREE.FloatType);
    this.data = data; this.tex = tex;
    const mesh = this.mesh = new THREE.SkinnedMesh(g, file.mat);
    mesh.updateMatrixWorld = THREE.Mesh.prototype.updateMatrixWorld;            // (a SkinnedMesh's own would write over bindMatrixInverse)
    mesh.bindMatrix.copy(file.place); mesh.bindMatrixInverse.copy(NONE);
    mesh.skeleton = { bones: [], boneMatrices: data, boneTexture: tex, frame: -1, update() {}, dispose() { tex.dispose(); } };
    mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, file.top * 0.5, 0), file.top * 0.8);
    g.boundingSphere = mesh.boundingSphere;
    mesh.scale.setScalar(1 / k); mesh.castShadow = shadows; mesh.receiveShadow = shadows; mesh.name = 'hero ' + file.name;
    this.list = -1; this.far(0);
    // (its shadow is drawn from the thinner list)
    mesh.onBeforeShadow = () => { const l = file.lists[Math.max(1, this.list)]; g.setDrawRange(l[0], l[1]); };
    mesh.onAfterShadow = () => { const l = file.lists[this.list]; g.setDrawRange(l[0], l[1]); };
    // how he is made, in the group's own metres: from the middle between the hips (2 cm over their joints, as the plain figures count it)
    this.root = new THREE.Vector3(0, J.thighR.y + 0.02 * k, J.thighR.z);
    const long = (a, b) => J[a].distanceTo(J[b]) / k;
    this.THIGH = long('thighR', 'shinR'); this.SHIN = long('shinR', 'footR'); this.UPPER = long('uarmR', 'farmR'); this.FORE = long('farmR', 'handR'); this.PALM = long('handR', 'palmR');
    this.ANKLE = J.footR.y / k; this.SOLE = (J.footR.z - J.toeR.z) / k; this.HIP = J.thighR.x / k; this.SHOULDER = (J.uarmR.y - this.root.y) / k;
    this.turned = {};                                         // (the modelled turns, turned back)
    for (const s of ['L', 'R']) {
      const back = (name, d, n_) => { this.turned[name + s] = frame(d, n_, new THREE.Quaternion()).invert(); };
      const u = va.subVectors(J['farm' + s], J['uarm' + s]).clone(), f = va.subVectors(J['hand' + s], J['farm' + s]).clone(), hinge = u.clone().cross(f), h = J['palm' + s].clone().sub(J['hand' + s]);
      back('uarm', u, hinge); back('farm', f, hinge); back('hand', h, J['out' + s]);
      const t = J['shin' + s].clone().sub(J['thigh' + s]), c = J['foot' + s].clone().sub(J['shin' + s]), kn = FORWARD.clone().cross(J['foot' + s].clone().sub(J['thigh' + s]));
      back('thigh', t, kn); back('shin', c, kn);
    }
    this.fore = file.J.palmR.clone().sub(J.handR);
  }
  // how much of him is drawn, by how far off the camera is (m)
  far(d) {
    const i = d < 22 ? 0 : d < 70 ? 1 : 2;
    if (i === this.list) return;
    this.list = i;
    this.mesh.geometry.setDrawRange(this.file.lists[i][0], this.file.lists[i][1]);
  }
  // a place of the figure as modelled, where bone b has it now (m, not the group's)
  held(b, p, out) { const i = this.at[b]; return out.subVectors(p, this.rest[i]).applyQuaternion(this.turn[i]).add(this.spot[i]); }
  set(b, q, from) { const i = this.at[b]; this.turn[i].copy(q); if (from) this.held(from, this.rest[i], this.spot[i]); }
  // hip: the middle between the hips; lean: the trunk's turn; nod: the head's on top of that; pelvis: how much of the trunk's turn the hips take
  body(hip, lean, nod, pelvis = 0.7) {
    const { at, spot, turn, file: { J } } = this, p = at.pelvis;
    turn[p].slerpQuaternions(ONE, lean, pelvis);
    spot[p].subVectors(J.pelvis, this.root).applyQuaternion(turn[p]).addScaledVector(hip, this.k);
    qa.slerpQuaternions(turn[p], lean, 0.6); this.set('belly', qa, 'pelvis');
    this.set('chest', lean, 'belly');
    qb.multiplyQuaternions(lean, nod);
    qa.slerpQuaternions(lean, qb, 0.45); this.set('neck', qa, 'chest');
    this.set('head', qb, 'neck');
  }
  // the legs as they were modelled (somebody who sits): they go with the hips' place, not their turn
  legsRest() { for (const s of ['L', 'R']) { this.set('thigh' + s, ONE, 'pelvis'); this.set('shin' + s, ONE, 'thigh' + s); this.set('foot' + s, ONE, 'shin' + s); this.set('toe' + s, ONE, 'foot' + s); } }
  // s: -1 left, 1 right; ankle: where it is; pole: the way the knee looks; foot: the foot's turn; toe: the toes', where it is another
  leg(s, ankle, pole, foot, toe = foot) {
    const g = s < 0 ? 'L' : 'R', { at, spot, rest, k } = this, a = at['thigh' + g], b = at['shin' + g];
    this.held('pelvis', rest[a], spot[a]);
    vo.copy(ankle).multiplyScalar(k);
    knee(spot[a], vo, this.THIGH * k, this.SHIN * k, pole, spot[b]);
    this.turn[a].multiplyQuaternions(frame(vp.subVectors(spot[b], spot[a]), vn, qa), this.turned['thigh' + g]);
    this.turn[b].multiplyQuaternions(frame(vp.subVectors(vo, spot[b]), vn, qa), this.turned['shin' + g]);
    this.set('foot' + g, foot, 'shin' + g);
    this.set('toe' + g, toe, 'foot' + g);
  }
  // hand: where the middle of the palm is; pole: the way the elbow looks. Without the next two the wrist is straight and the back of the hand looks outwards.
  // back: the way the back of the hand looks; along: from the wrist to the knuckles
  arm(s, hand, pole, back, along) {
    const g = s < 0 ? 'L' : 'R', { at, spot, rest, k } = this, a = at['uarm' + g], b = at['farm' + g], palm = this.PALM * k;
    this.held('chest', rest[a], spot[a]);
    vo.copy(hand).multiplyScalar(k);
    if (along) vo.addScaledVector(along, -palm);
    knee(spot[a], vo, this.UPPER * k, this.FORE * k + (along ? 0 : palm), pole, spot[b]);
    this.turn[a].multiplyQuaternions(frame(vp.subVectors(spot[b], spot[a]), vn, qa), this.turned['uarm' + g]);
    vp.subVectors(vo, spot[b]);
    qc.multiplyQuaternions(frame(vp, vn, qa), this.turned['farm' + g]);                       // (the forearm as the elbow alone would turn it)
    if (back) vn.copy(back); else if (vn.x * s < 0) vn.negate();
    qb.multiplyQuaternions(frame(vp, vn, qa), this.turned['hand' + g]);                       // (and as the hand does: half of that twist is the forearm's)
    this.turn[b].slerpQuaternions(qc, qb, 0.55);
    if (along) qb.multiplyQuaternions(frame(along, vn, qa), this.turned['hand' + g]);
    this.set('hand' + g, qb, 'farm' + g);
  }
  // where something held in the palm is, off the palm by `out` m to the back of the hand (less than 0: before the palm), in the group's metres
  grip(s, off, out) { const g = s < 0 ? 'L' : 'R'; vo.copy(this.file.J['palm' + g]).addScaledVector(this.file.J['out' + g], off * this.k); return this.held('hand' + g, vo, out).divideScalar(this.k); }
  tail(q1, q2, q3) { const { turn, at } = this; qa.multiplyQuaternions(turn[at.head], q1); this.set('tail1', qa, 'head'); qa.multiply(q2); this.set('tail2', qa, 'tail1'); qa.multiply(q3); this.set('tail3', qa, 'tail2'); }
  // the pose handed over
  done() {
    const { turn, spot, rest, data, half } = this;
    for (let i = 0; i < half.length; i++) { const h = half[i][0], b = half[i][2]; turn[h].slerpQuaternions(turn[half[i][1]], turn[b], 0.5); spot[h].copy(spot[b]); }
    for (let i = 0; i < 2; i++) {                                                               // (an arm that hangs takes its shoulder down and in with it, or a shirt stands out there like a pad)
      const h = half[i], p = this.pads[i], chest = turn[h[1]]; va.copy(p.way).applyQuaternion(turn[h[2]]); vb.set(0, 1, 0).applyQuaternion(chest);
      const hang = Math.max(0, p.slope - va.dot(vb)) * this.k; spot[h[0]].addScaledVector(va.copy(p.inside).applyQuaternion(chest), hang * PAD_IN).addScaledVector(vb, -hang * PAD_DOWN);
    }
    for (let i = 0; i < turn.length; i++) {
      const { x, y, z, w } = turn[i], r = rest[i], p = spot[i], o = i * 16;
      const a = 1 - 2 * (y * y + z * z), b = 2 * (x * y + w * z), c = 2 * (x * z - w * y), d = 2 * (x * y - w * z), e = 1 - 2 * (x * x + z * z), f = 2 * (y * z + w * x), g = 2 * (x * z + w * y), h = 2 * (y * z - w * x), j = 1 - 2 * (x * x + y * y);
      data[o] = a; data[o + 1] = b; data[o + 2] = c; data[o + 4] = d; data[o + 5] = e; data[o + 6] = f; data[o + 8] = g; data[o + 9] = h; data[o + 10] = j; data[o + 15] = 1;
      data[o + 12] = p.x - a * r.x - d * r.y - g * r.z; data[o + 13] = p.y - b * r.x - e * r.y - h * r.z; data[o + 14] = p.z - c * r.x - f * r.y - j * r.z;
    }
    this.tex.needsUpdate = true;
  }
}
