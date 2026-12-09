// A feather flag standing in the Audru rallycross's tractor tyre (Martin 9 Dec 2026: "perhaps also insert a banner flag in
// the middle, reading from totp to bottom: L I N N A R I N G", with a photo of a row of feather flags).
//
// A fibreglass pole from the tyre's hole, straight up and bent over at the top towards the flag's free edge; the sail
// 0.9 m wide and 3.6 m tall from about a metre over the ground, its top following the pole's bend. Charcoal with the
// letters of LINNARING stacked upright from top to bottom in white and the logo's pink sun above them, as the ridges'
// faces (src/race/rxridges.js), readable from both sides (the back a second mesh with the picture flipped). It bellies a little.
// Three meshes, nothing per frame: it moves only when the tyre is shoved (follow(), from the wall's offset).
import * as THREE from 'three';
import { stir } from '../../still.js';

const W = 0.9;                    // m, the sail's width
const BOT = 1.05, TOP = 4.65;     // m over the ground: the sail's foot, the bent pole's tip
const BEND = 1.3;                 // m: the top length over which the pole bends across to the free edge
const POLE_R = 0.022;
const COLOURS = { body: '#3a3b42', word: '#efebe8', sun: '#e59ac4' };
const LETTERS = 'LINNARING';

// the pole's line in the flag's plane: (u across from the pole's foot, y up), s 0 at the bend's start to 1 at the tip
const bendAt = (s) => [W * (1 - Math.cos((s * Math.PI) / 2)), TOP - BEND + BEND * Math.sin((s * Math.PI) / 2)];
// the sail's pole-side edge at height y
function poleU(y) {
  if (y <= TOP - BEND) return 0;
  const s = (2 / Math.PI) * Math.asin(Math.min(1, (y - (TOP - BEND)) / BEND));
  return bendAt(s)[0];
}

function sailPicture() {
  const c = document.createElement('canvas');
  c.width = 160; c.height = 640;
  const x = c.getContext('2d');
  x.fillStyle = COLOURS.body; x.fillRect(0, 0, c.width, c.height);
  // (v: 0 at the sail's foot, 1 at the tip; the canvas's top is the tip)
  const yOf = (y) => c.height * (1 - (y - BOT) / (TOP - BOT));
  // the sun, in the sail's widest part under the bend
  const cy = yOf(TOP - BEND - 0.05), r = 36, sx = 80;
  x.fillStyle = COLOURS.sun; x.beginPath(); x.arc(sx, cy, r, 0, Math.PI * 2); x.fill();
  x.fillStyle = COLOURS.body;
  for (const [o, h] of [[0.12, 0.08], [0.32, 0.1], [0.55, 0.14]]) x.fillRect(sx - r, cy + r * (0.05 + o * 1.5), 2 * r, r * h * 1.5 + 1);
  // the letters, one under another, from under the sun to near the foot
  const y0 = cy + r + 22, y1 = c.height - 14, step = (y1 - y0) / LETTERS.length;
  x.fillStyle = COLOURS.word; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.font = `900 ${Math.round(step * 0.95)}px "Avenir Next", "Futura", "Century Gothic", "Trebuchet MS", sans-serif`;
  for (let k = 0; k < LETTERS.length; k++) x.fillText(LETTERS[k], 80, y0 + step * (k + 0.5));
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// x, z: the tyre's middle, y: the ground there; wall: the tyre's giving wall (its stack 0's offset dx, dz)
export function createFeatherFlag({ group, x, z, y, wall = null, shadows = true, yaw = 0.6 }) {
  const flag = new THREE.Group();
  flag.name = 'rallycross feather flag';
  flag.position.set(x, y, z); flag.rotation.y = yaw;

  // the sail: rows up its height, from the pole's edge to the free edge, bellied out a little in the middle
  const ROWS = 30, COLS = 4, pos = [], uv = [], idx = [];
  for (let r = 0; r <= ROWS; r++) {
    const yy = BOT + ((TOP - BOT) * r) / ROWS, u0 = poleU(yy);
    for (let c = 0; c <= COLS; c++) {
      const t = c / COLS, u = u0 + (W - u0) * t;
      const belly = 0.07 * Math.sin(Math.PI * Math.min(1, u / W)) * (0.6 + 0.4 * Math.sin(((yy - BOT) / (TOP - BOT)) * Math.PI));
      pos.push(u, yy, belly);
      uv.push(u / W, (yy - BOT) / (TOP - BOT));
      if (r && c) { const a = (r - 1) * (COLS + 1) + c - 1, b = a + COLS + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    }
  }
  const sg = new THREE.BufferGeometry();
  sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  sg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  sg.setIndex(idx); sg.computeVertexNormals();
  const pic = sailPicture(), back = pic.clone();
  back.wrapS = THREE.RepeatWrapping; back.repeat.x = -1; back.offset.x = 1;     // (the same picture, flipped across)
  const sail = new THREE.Mesh(sg, new THREE.MeshLambertMaterial({ map: pic, side: THREE.FrontSide }));
  const sailBack = new THREE.Mesh(sg, new THREE.MeshLambertMaterial({ map: back, side: THREE.BackSide }));
  sail.castShadow = shadows; sail.name = 'feather flag sail'; sailBack.name = 'feather flag sail back';

  // the pole: from the hole's floor straight up, then bent over along the sail's top (one tube)
  const pts = [new THREE.Vector3(0, -0.1, 0), new THREE.Vector3(0, TOP - BEND, 0)];
  for (let k = 1; k <= 8; k++) { const [u, yy] = bendAt(k / 8); pts.push(new THREE.Vector3(u, yy, 0)); }
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal');
  const pole = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, POLE_R, 5, false), new THREE.MeshLambertMaterial({ color: 0x8c8c94 }));
  pole.castShadow = shadows; pole.name = 'feather flag pole';
  flag.add(sail, sailBack, pole);
  group.add(flag);

  let ox = 0, oz = 0;
  return {
    group: flag,
    // where the tyre was shoved to (its wall's offset), the flag with it
    follow() {
      if (!wall) return;
      const dx = wall.dx[0] || 0, dz = wall.dz[0] || 0;
      if (Math.abs(dx - ox) < 0.002 && Math.abs(dz - oz) < 0.002) return;
      ox = dx; oz = dz;
      flag.position.set(x + dx, y, z + dz);
      stir(flag);
    },
  };
}
