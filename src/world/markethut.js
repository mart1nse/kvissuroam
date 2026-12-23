// A Christmas market's wooden hut, in detail and at next to no cost (Martin, 17 Dec 2026, of Tallinn's Raekoja plats:
// "remove a few of them and make the detail of them to the next next level. no cost").
//
// One hut is modelled once, in its own frame, as a few looks (roof, awning, sign and goods differ), and every hut of a
// look is a copy of it in one InstancedMesh: a market of thirty huts is six pieces (three looks, each lit and unlit) and a
// seventh that casts all their shadows from a plain shape. The wood takes the shared grain (src/world/grain.js, 'wood'):
// on the walls its streaks lie as boards, on the roof as rows of shingles, no picture of its own.
//
// What a hut has: a plinth on sleepers, walls of boards between darker corner posts with a rail and braces on the sides,
// a counter with battens under it, a sign board with its lettering, a striped awning raised over the counter with a
// scalloped edge and bulbs under it, two shelves of goods (jars of honey and jam, mugs, gingerbread hearts, knitted hats, candles) lit
// warm from inside, crates and a basket on the counter, the roof with its ridge cap and barge boards, swags of green
// garland with bulbs along the front eave, a lantern at each front corner, a wreath on each side and a star on each
// gable. About 1,400 triangles and 400 more of goods seen from near; the plain shape that casts the shadow 36.
//
//   const kit = marketHuts({ W: 3.0, D: 2.2, looks: 3 });
//   yield* kit.place(group, list, { shadows, within, near })   // list: [x, y, z, yaw, look] each, y the floor's foot;
//                                                        // the goods and the sign's letters only within `near` m
//
// Local frame: x along the front, +z out of the front (the side it sells from), y up from the ground.
import * as THREE from 'three';
import { Parts } from '../race/landmarks.js';
import { grainy, metreUV } from './grain.js';
import { haze } from '../still.js';
import { jobs } from '../jobs.js';

// each look: its roof, the awning's stripe, the sign, the sign's letters and what it sells
const LOOKS = [
  { roof: 0x7c2f36, stripe: 0xe6aeb0, sign: 0xf3e6c8, ink: 0x7c2f36, goods: ['jar', 'heart', 'mug', 'jar'] },
  { roof: 0x6e2a33, stripe: 0xb9d6c8, sign: 0xf1e9d6, ink: 0x2f5c44, goods: ['hat', 'mug', 'hat', 'candle'] },
  { roof: 0x86393a, stripe: 0xf0d79a, sign: 0xf5ead0, ink: 0x6e2a33, goods: ['heart', 'candle', 'jar', 'heart'] },
];
const WOOD = 0xe2bd8a, POST = 0x9a7356, RAIL = 0xb48a64, PLINTH = 0x7d6253, COUNTER = 0xbf9468, SHELF = 0xa9805c;
const IRON = 0x3a343c, GREEN = 0x3c6a4e, GREEN2 = 0x2f5c44, LAMP = 0xfff0c4, WARM = 0xffd3a0, CREAM = 0xf6efe2;
const GOOD = {
  jar: [0xe8a23a, 0xc94a4a, 0xf0c66a, 0x9b3d5a],
  mug: [0xf6e7c4, 0xd8323e, 0x6f8fb0, 0xf6e7c4],
  heart: [0x8a5a3c, 0xa06a44, 0x8a5a3c],
  hat: [0xd8323e, 0xf3efe6, 0x4f6f9a, 0x6a8f5e],
  candle: [0xf6eedc, 0xe9d9b8, 0xd8323e],
};

function rnd(seed) { let s = seed; return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }

// one look of the hut: its lit-by-the-sun geometry (vertex colours, metre UVs) and its glowing geometry
// (in steps: a look is a few hundred boxes, 30 to 45 ms at once on a slow computer)
function* hutGeometry(W, D, look, v) {
  const p = new Parts(), g = new Parts(), fine = new Parts(), F = D / 2, r = rnd(17 + v * 31);
  const bx = (w, h, d, hex, x, y0, z, parts = p) => parts.box(w, h, d, hex, x, y0 + h / 2, z);
  const add = (geo, hex, x, y, z, parts = p) => { parts.add(geo, hex, x, y, z); };
  const made = [];
  const G = (geo) => { made.push(geo); return geo; };
  const Y0 = 0.25, EAVE = 2.45;

  if (jobs.late()) yield;
  // ---- body
  bx(W + 0.06, Y0, D + 0.06, PLINTH, 0, 0, 0);                                         // plinth on its sleepers
  for (const sx of [-1, 1]) bx(0.12, 0.08, D + 0.12, 0x5e4a40, sx * (W / 2 - 0.25), 0, 0); // sleepers' ends
  bx(W - 0.2, EAVE - Y0, 0.07, WOOD, 0, Y0, -F + 0.035);                                // back
  for (const sx of [-1, 1]) bx(0.07, EAVE - Y0, D - 0.2, WOOD, sx * (W / 2 - 0.035), Y0, 0);   // sides
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) bx(0.13, EAVE - Y0 + 0.02, 0.13, POST, sx * (W / 2 - 0.065), Y0, sz * (F - 0.065));
  // a rail round the sides and back at counter height, braces under it on the sides
  for (const sx of [-1, 1]) bx(0.05, 0.08, D - 0.26, RAIL, sx * (W / 2 + 0.01), 1.02, 0);
  bx(W - 0.26, 0.08, 0.05, RAIL, 0, 1.02, -F - 0.01);
  const brace = G(new THREE.BoxGeometry(0.04, 0.07, Math.hypot(D - 0.3, 0.72)).rotateX(-Math.atan2(0.72, D - 0.3)));
  const brace2 = G(new THREE.BoxGeometry(0.04, 0.07, Math.hypot(D - 0.3, 0.72)).rotateX(Math.atan2(0.72, D - 0.3)));
  for (const sx of [-1, 1]) { add(brace, RAIL, sx * (W / 2 + 0.01), Y0 + 0.4, 0); add(brace2, RAIL, sx * (W / 2 + 0.01), 1.7, 0); }
  bx(0.05, 0.08, D - 0.26, RAIL, -(W / 2 + 0.01), 2.0, 0); bx(0.05, 0.08, D - 0.26, RAIL, W / 2 + 0.01, 2.0, 0);

  if (jobs.late()) yield;
  // ---- the front: counter wall with battens, counter, the opening's frame and the sign
  bx(W - 0.2, 1.05 - Y0, 0.07, WOOD, 0, Y0, F - 0.035);
  for (let j = 0; j < 7; j++) bx(0.05, 1.05 - Y0 - 0.04, 0.03, RAIL, -W / 2 + 0.32 + j * (W - 0.64) / 6, Y0 + 0.02, F + 0.01);
  bx(W - 0.05, 0.06, 0.52, COUNTER, 0, 1.05, F - 0.08);                                // the counter, over the front
  bx(W - 0.05, 0.04, 0.03, POST, 0, 1.01, F + 0.17);                                   // its lip
  bx(W - 0.2, EAVE - 1.95, 0.07, WOOD, 0, 1.95, F - 0.035);                             // over the opening
  bx(W - 0.26, 0.06, 0.1, POST, 0, 1.9, F - 0.02);                                      // the lintel
  for (const sx of [-1, 1]) bx(0.07, 0.85, 0.09, POST, sx * (W / 2 - 0.16), 1.11, F - 0.02);   // jambs
  bx(W * 0.72, 0.3, 0.04, look.sign, 0, 2.03, F + 0.02);                               // sign board
  bx(W * 0.72 + 0.08, 0.035, 0.06, POST, 0, 2.0, F + 0.02); bx(W * 0.72 + 0.08, 0.035, 0.06, POST, 0, 2.33, F + 0.02);
  // its lettering: a word of blocky letters, one tall at the front
  { let x = -W * 0.3; const n = 6 + (v % 3);
    for (let j = 0; j < n; j++) { const w = 0.07 + r() * 0.06, h = j === 0 ? 0.17 : 0.11 + r() * 0.03; bx(w, h, 0.012, look.ink, x + w / 2, 2.09, F + 0.045, fine); x += w + 0.04; } }

  if (jobs.late()) yield;
  // ---- the awning raised over the counter: stripes, a scalloped edge and bulbs under it
  const AW = W - 0.1, AL = 0.78, ADROP = 0.22, aA = Math.atan2(ADROP, AL), aLen = Math.hypot(AL, ADROP), NS = 6;
  const strip = G(new THREE.BoxGeometry(AW / NS, 0.03, aLen).rotateX(aA));
  for (let j = 0; j < NS; j++) add(strip, j % 2 ? CREAM : look.stripe, -AW / 2 + (j + 0.5) * AW / NS, 1.93 - ADROP / 2, F + 0.05 + AL / 2);
  const scallop = G(new THREE.CylinderGeometry(AW / NS / 2, AW / NS / 2, 0.025, 4, 1, false, -Math.PI / 2, Math.PI).rotateX(Math.PI / 2).scale(1, 0.5, 1));
  for (let j = 0; j < NS; j++) add(scallop, j % 2 ? CREAM : look.stripe, -AW / 2 + (j + 0.5) * AW / NS, 1.93 - ADROP, F + 0.06 + AL);
  // a row of small bulbs under the awning's edge, lighting the counter
  const awb = G(new THREE.OctahedronGeometry(0.04, 0));
  for (let j = 0; j < 7; j++) add(awb, j % 3 === 1 ? 0xffc9a0 : LAMP, -AW / 2 + 0.2 + j * (AW - 0.4) / 6, 1.93 - ADROP - 0.15, F + AL - 0.02, g);

  if (jobs.late()) yield;
  // ---- inside: the back lit warm, two shelves of goods, crates and a basket on the counter
  bx(W - 0.34, 0.95, 0.02, WARM, 0, 1.12, -F + 0.085, g);                               // the lit back
  bx(W - 0.4, 0.03, 0.03, LAMP, 0, 1.86, F - 0.1, g);                                   // a strip of light under the lintel
  const shelfY = [1.3, 1.68];
  // the goods are a piece of their own, drawn only from near (`fine`)
  const jar = G(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 5)), lid = G(new THREE.BoxGeometry(0.08, 0.025, 0.08));
  const mug = G(new THREE.CylinderGeometry(0.045, 0.04, 0.09, 5));
  const heart = G(new THREE.BoxGeometry(0.13, 0.13, 0.02).rotateZ(Math.PI / 4));
  const hat = G(new THREE.SphereGeometry(0.085, 5, 2, 0, Math.PI * 2, 0, Math.PI / 2)), bobble = G(new THREE.OctahedronGeometry(0.035, 0));
  const candle = G(new THREE.CylinderGeometry(0.03, 0.03, 0.16, 5)), flame = G(new THREE.OctahedronGeometry(0.02, 0));
  shelfY.forEach((sy, si) => {
    bx(W - 0.3, 0.035, 0.28, SHELF, 0, sy, -F + 0.21);
    for (const sx of [-1, 1]) bx(0.03, 0.14, 0.26, SHELF, sx * (W / 2 - 0.17), sy - 0.14, -F + 0.21);   // brackets
    const kind = look.goods[(si * 2 + v) % look.goods.length], cols = GOOD[kind], n = kind === 'hat' ? 8 : 10, y = sy + 0.035;
    for (let j = 0; j < n; j++) {
      const x = -W / 2 + 0.28 + (j + 0.2 * r()) * (W - 0.56) / n, z = -F + 0.17 + (j % 2) * 0.09, c = cols[(j + si) % cols.length];
      if (kind === 'jar') { add(jar, c, x, y + 0.06, z, fine); add(lid, j % 3 ? 0xf3efe6 : 0xc94a4a, x, y + 0.13, z, fine); }
      else if (kind === 'mug') add(mug, c, x, y + 0.045, z, fine);
      else if (kind === 'heart') add(heart, c, x, y + 0.1, z - 0.04, fine);
      else if (kind === 'hat') { add(hat, c, x, y, z, fine); add(bobble, CREAM, x, y + 0.09, z, fine); }
      else { add(candle, c, x, y + 0.08, z, fine); add(flame, 0xffd27a, x, y + 0.18, z, g); }
    }
  });
  // on the counter: two low crates of goods and a basket
  for (const sx of [-1, 1]) {
    const cx = sx * 0.85;
    bx(0.5, 0.12, 0.3, RAIL, cx, 1.11, F - 0.06);
    const kind = look.goods[(sx + 1 + v) % look.goods.length], cols = GOOD[kind];
    for (let j = 0; j < 4; j++) bx(0.1, 0.05, 0.1, cols[j % cols.length], cx - 0.17 + j * 0.115, 1.23, F - 0.06 + ((j % 2) - 0.5) * 0.08, fine);
  }
  const basket = G(new THREE.CylinderGeometry(0.17, 0.12, 0.13, 6, 1, true));
  add(basket, 0xb08a5a, 0, 1.175, F + 0.02); bx(0.26, 0.04, 0.26, look.goods.includes('heart') ? 0x8a5a3c : 0xd8323e, 0, 1.15, F + 0.02);

  if (jobs.late()) yield;
  // ---- the roof: two halves over the ridge, the gables, its ridge cap and barge boards
  const rise = 0.8, run = F + 0.5, slope = Math.atan2(rise, run), len = Math.hypot(rise, run), eave = rise * (1 - F / run);
  add(G(new THREE.BoxGeometry(W + 0.5, 0.07, len).rotateX(slope).translate(0, rise / 2, run / 2)), look.roof, 0, EAVE, 0);
  add(G(new THREE.BoxGeometry(W + 0.5, 0.07, len).rotateX(-slope).translate(0, rise / 2, -run / 2)), look.roof, 0, EAVE, 0);
  bx(W + 0.56, 0.08, 0.2, 0x5a2228, 0, EAVE + rise - 0.01, 0);                          // ridge cap
  for (const sz of [-1, 1]) bx(W - 0.2, eave, 0.07, WOOD, 0, EAVE, sz * (F - 0.035));     // up to the roof, front and back
  const gable = new THREE.Shape([new THREE.Vector2(-F, 0), new THREE.Vector2(F, 0), new THREE.Vector2(F, eave), new THREE.Vector2(0, rise), new THREE.Vector2(-F, eave)]);
  const gableE = G(new THREE.ShapeGeometry(gable).rotateY(Math.PI / 2)), gableW = G(new THREE.ShapeGeometry(gable).rotateY(-Math.PI / 2));
  add(gableE, WOOD, W / 2 - 0.02, EAVE, 0); add(gableW, WOOD, -W / 2 + 0.02, EAVE, 0);   // each facing out
  const barge = (s) => G(new THREE.BoxGeometry(0.05, 0.11, len).rotateX(s * slope).translate(0, rise / 2 - 0.045, s * run / 2));
  const bF = barge(1), bB = barge(-1);
  for (const sx of [-1, 1]) { add(bF, CREAM, sx * (W / 2 + 0.25), EAVE, 0); add(bB, CREAM, sx * (W / 2 + 0.25), EAVE, 0); }
  for (const sz of [-1, 1]) bx(W + 0.5, 0.1, 0.04, POST, 0, EAVE - 0.08, sz * (run - 0.02));   // fascia under the eaves
  // a star on each gable, a wreath with its bow on each side
  const star = G(new THREE.OctahedronGeometry(0.14, 0).scale(1, 1, 0.35).rotateY(Math.PI / 2));
  for (const sx of [-1, 1]) add(star, 0xffe2a0, sx * (W / 2 + 0.04), EAVE + rise * 0.55, 0, g);
  const wreath = G(new THREE.TorusGeometry(0.2, 0.055, 3, 8).rotateY(Math.PI / 2));
  for (const sx of [-1, 1]) {
    add(wreath, GREEN, sx * (W / 2 + 0.06), 1.55, 0);
    bx(0.03, 0.08, 0.14, 0xc8404a, sx * (W / 2 + 0.1), 1.3, 0);
  }

  if (jobs.late()) yield;
  // ---- garland swags along the front eave with bulbs, a lantern at each front corner
  const gz = run - 0.06, gy = EAVE - 0.12, x0 = -W / 2 - 0.2, x1 = W / 2 + 0.2, SW = 3, SEG = 4;
  const pts = [];
  for (let k = 0; k <= SW * SEG; k++) { const t = k / (SW * SEG), u = (k % SEG) / SEG; pts.push([x0 + (x1 - x0) * t, gy - 0.2 * 4 * u * (1 - u)]); }
  for (let k = 0; k < pts.length - 1; k++) {
    const [ax, ay] = pts[k], [bx2, by] = pts[k + 1], l = Math.hypot(bx2 - ax, by - ay);
    add(G(new THREE.BoxGeometry(l + 0.04, 0.11, 0.11).rotateZ(Math.atan2(by - ay, bx2 - ax))), k % 2 ? GREEN : GREEN2, (ax + bx2) / 2, (ay + by) / 2, gz);
  }
  const bulb = G(new THREE.OctahedronGeometry(0.055, 0));
  pts.forEach(([x, y], k) => { if (k % SEG) add(bulb, k % 3 === 0 ? 0xff9a8a : LAMP, x, y - 0.07, gz + 0.03, g); });
  for (const sx of [-1, 1]) {
    const lx = sx * (W / 2 + 0.02), lz = F + 0.32;
    bx(0.03, 0.03, 0.34, IRON, lx, 2.2, F + 0.17);                                     // bracket
    bx(0.02, 0.12, 0.02, IRON, lx, 2.08, lz);
    bx(0.17, 0.04, 0.17, IRON, lx, 2.04, lz); bx(0.12, 0.03, 0.12, IRON, lx, 1.83, lz);
    bx(0.11, 0.18, 0.11, 0xffe2b0, lx, 1.86, lz, g);
  }

  if (jobs.late()) yield;
  const body = (yield* p.meshSteps(null)).geometry;
  if (jobs.late()) yield;
  const goods = (yield* fine.meshSteps(null)).geometry, glow = (yield* g.meshSteps(null)).geometry;
  if (jobs.late()) yield;
  metreUV(body, 'wood'); metreUV(goods, 'wood');
  for (const m of made) m.dispose();
  return { body, goods, glow };
}

// the plain shape that casts a hut's shadow: its box and its roof
function shadowGeometry(W, D) {
  const p = new Parts(), F = D / 2, rise = 0.8, run = F + 0.5, slope = Math.atan2(rise, run), len = Math.hypot(rise, run);
  p.box(W, 2.45, D, 0xffffff, 0, 1.225, 0);
  const a = new THREE.BoxGeometry(W + 0.5, 0.07, len).rotateX(slope).translate(0, 2.45 + rise / 2, run / 2);
  const b = new THREE.BoxGeometry(W + 0.5, 0.07, len).rotateX(-slope).translate(0, 2.45 + rise / 2, -run / 2);
  p.add(a, 0xffffff, 0, 0, 0); p.add(b, 0xffffff, 0, 0, 0); a.dispose(); b.dispose();
  const geo = p.mesh(null).geometry; geo.deleteAttribute('color');
  return geo;
}

let TWIN = null;
function twinShown() { this.count = this.userData.shade; }
function twinHidden() { this.count = 0; }

export function marketHuts({ W = 3.0, D = 2.2, looks = LOOKS.length } = {}) {
  return {
    looks,
    // list: [x, y, z, yaw, look] each. Adds the pieces to `group`, a look a step (a generator for the work queue:
    // `yield* kit.place(...)`), and returns them, for the caller to dispose.
    *place(group, list, { shadows = true, within = 0, near = 0 } = {}) {
      const out = [], m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), pos = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0), tint = new THREE.Color();
      const mats = {
        body: grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'wood'),
        glow: new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }),
      };
      const set = (im, k, [x, y, z, yaw]) => { q.setFromAxisAngle(up, yaw); pos.set(x, y, z); im.setMatrixAt(k, m4.compose(pos, q, one)); };
      const fin = (im, name, w = within) => {
        im.name = name; im.matrixAutoUpdate = false; im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
        if (w) im.userData.within = w;
        group.add(im); out.push(im);
      };
      for (let v = 0; v < looks; v++) {
        const mine = list.filter((h) => (h[4] % looks) === v);
        if (!mine.length) continue;
        const { body, goods, glow } = yield* hutGeometry(W, D, LOOKS[v], v);
        const b = new THREE.InstancedMesh(body, mats.body, mine.length), gl = new THREE.InstancedMesh(glow, mats.glow, mine.length);
        const gd = new THREE.InstancedMesh(goods, mats.body, mine.length);
        mine.forEach((h, k) => {
          set(b, k, h); set(gl, k, h); set(gd, k, h);
          const s = 0.95 + 0.08 * (((h[0] * 7.13 + h[2] * 3.7) % 1 + 1) % 1);         // each hut's boards a touch its own
          b.setColorAt(k, tint.setRGB(s, s * 0.99, s * 0.97));
        });
        b.castShadow = false; b.receiveShadow = true;
        gd.castShadow = false; gd.receiveShadow = false;
        fin(b, `market huts ${v}`); fin(gl, `market huts ${v}, lit`); fin(gd, `market huts ${v}, goods`, near || within);
        haze.inAside(gd, false);
        yield 'frame';
      }
      if (shadows && list.length) {
        TWIN ||= Object.assign(new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }), { name: 'market huts shadow' });
        const s = new THREE.InstancedMesh(shadowGeometry(W, D), TWIN, list.length);
        list.forEach((h, k) => set(s, k, h));
        s.userData.shade = list.length; s.count = 0;
        s.onBeforeShadow = twinShown; s.onAfterShadow = twinHidden;
        s.frustumCulled = false; s.castShadow = true; s.receiveShadow = false;
        fin(s, 'market huts, shadow');
        haze.inAside(s, false);
      }
      return out;
    },
  };
}
