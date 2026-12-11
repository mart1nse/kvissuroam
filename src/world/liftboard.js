// A neon plank on top of the squat rack on Jänese tänav, counting the lifter's squats as he comes up (Martin 11 Dec
// 2026: "add a neon plank on top of the squat rack counting the lifts in real time"). The count comes from the clock
// (regulars.js), the same for every player and the same as on /stats.
//
// Light on purpose: one mesh, one unlit material, one small picture painted once (the plank's face and a strip of the
// ten digits under it). A new count only moves the digits' corners and picture coordinates (a few hundred bytes to
// the graphics card every 4.6 s); the picture is never painted again, so a phone can let its canvas go as usual.
// Local frame: x to the right of someone reading it, y up, the face looking down +z; the plank's middle at 0.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const W = 2.0, H = 0.5, D = 0.05;            // the plank, metres
const CW = 512, CH = 192, FACE = 128;        // the picture: the face on top (512 x 128), the digit strip under it
const PPM = CW / W;                          // picture pixels a metre on the face
const CELL = 40, CELL_H = 44, STRIP_Y = 140; // a digit's cell in the strip; cell 10 is blank
const DARK = [480, 160];                     // a spot of the plank's dark back, for its back and edges
const BG = '#21123a', BACK = '#140c26', PINK = '#ff8fd6', CYAN = '#8ff0ff';
const FONT = 'italic 800 {}px "Avenir Next", "Futura", "Trebuchet MS", sans-serif';
const SLOTS = 9;                             // up to 999 999 999
const GAP = 0.055;                           // the gap between groups of three, metres
const DIGIT_Y = 79;                          // the digits' middle on the face, picture pixels from its top

function paint() {
  const cv = document.createElement('canvas');
  cv.width = CW; cv.height = CH;
  const g = cv.getContext('2d');
  g.fillStyle = BACK; g.fillRect(0, 0, CW, CH);
  // the face: deep violet with a pink neon tube round its edge
  g.fillStyle = BG; g.fillRect(0, 0, CW, FACE);
  const r = 18, m = 9;
  g.beginPath(); g.roundRect(m, m, CW - 2 * m, FACE - 2 * m, r);
  for (const [blur, col, w] of [[9, PINK, 5], [0, 'rgba(255,240,250,0.9)', 1.6]]) {
    g.shadowColor = PINK; g.shadowBlur = blur; g.strokeStyle = col; g.lineWidth = w; g.stroke();
  }
  // the label over the digits, cyan
  g.shadowBlur = 0; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = FONT.replace('{}', 19); g.letterSpacing = '5px';
  g.shadowColor = CYAN; g.shadowBlur = 8; g.fillStyle = CYAN; g.fillText('LIFTS SINCE 17 NOV 2026', CW / 2 + 3, 31);
  g.shadowBlur = 0; g.letterSpacing = '0px';
  // the strip of digits, each on the face's own violet so that a digit's quad sits on the face unseen
  g.fillStyle = BG; g.fillRect(0, FACE, CELL * 11 + 8, CH - FACE);        // (wider than the cells: filtering reads past their edges)
  g.font = FONT.replace('{}', 44);
  for (let d = 0; d < 10; d++) {
    const x = d * CELL + CELL / 2, y = STRIP_Y + CELL_H / 2 + 2;
    g.save(); g.beginPath(); g.rect(d * CELL, STRIP_Y, CELL, CELL_H); g.clip();
    g.shadowColor = PINK; g.shadowBlur = 5; g.fillStyle = PINK; g.fillText(String(d), x + 1, y + 1);
    g.shadowBlur = 0; g.fillStyle = 'rgba(255,246,252,0.95)'; g.fillText(String(d), x, y);
    g.restore();
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

const u = (px) => px / CW, v = (py) => 1 - py / CH;     // picture pixels to texture coordinates (flipY)

export function buildLiftBoard() {
  // the plank: a box, its front showing the face, the rest the dark back
  const box = new THREE.BoxGeometry(W, H, D);
  const uv = box.attributes.uv;
  for (let i = 0; i < uv.count; i++) {
    const front = i >= 16 && i < 20;                    // BoxGeometry's faces: +x -x +y -y +z -z, four corners each
    if (front) uv.setXY(i, uv.getX(i), v(FACE) + uv.getY(i) * (1 - v(FACE)));
    else uv.setXY(i, u(DARK[0]), v(DARK[1]));
  }
  // two short struts down onto the rack's top bar
  const struts = [-0.56, 0.56].map((x) => {
    const s = new THREE.BoxGeometry(0.05, 0.09, 0.03).translate(x, -H / 2 - 0.045, 0);
    const a = s.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, u(DARK[0]), v(DARK[1]));
    return s;
  });
  // the digits: SLOTS quads just in front of the face
  const n = SLOTS * 4, pos = new Float32Array(n * 3), uvs = new Float32Array(n * 2), nrm = new Float32Array(n * 3), idx = [];
  for (let i = 0; i < n; i++) nrm[i * 3 + 2] = 1;
  for (let s = 0; s < SLOTS; s++) { const b = s * 4; idx.push(b, b + 1, b + 2, b, b + 2, b + 3); }
  const digits = new THREE.BufferGeometry();
  digits.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  digits.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
  digits.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  digits.setIndex(idx);
  const geo = mergeGeometries([box, ...struts, digits]);
  box.dispose(); digits.dispose(); for (const s of struts) s.dispose();
  geo.computeBoundingSphere();
  const P = geo.attributes.position, T = geo.attributes.uv, base = P.count - n;
  P.setUsage(THREE.DynamicDrawUsage); T.setUsage(THREE.DynamicDrawUsage);

  const mat = new THREE.MeshBasicMaterial({ map: paint(), toneMapped: false });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'liftboard';

  const dw = CELL / PPM, dh = CELL_H / PPM, yc = H / 2 - DIGIT_Y / PPM, z = D / 2 + 0.002;
  let shown = -1;
  function set(count) {
    count = Math.max(0, Math.floor(count));
    if (count === shown) return;
    shown = count;
    const s = String(Math.min(count, 10 ** SLOTS - 1));
    const groups = Math.floor((s.length - 1) / 3);
    let x = -(s.length * dw + groups * GAP) / 2;
    for (let k = 0; k < SLOTS; k++) {
      const b = base + k * 4;
      if (k >= s.length) { for (let j = 0; j < 4; j++) { P.setXYZ(b + j, 0, yc, z); T.setXY(b + j, 0, 0); } continue; }
      const d = s.charCodeAt(k) - 48, x0 = x, x1 = x + dw, y0 = yc - dh / 2, y1 = yc + dh / 2;
      P.setXYZ(b, x0, y0, z); P.setXYZ(b + 1, x1, y0, z); P.setXYZ(b + 2, x1, y1, z); P.setXYZ(b + 3, x0, y1, z);
      const u0 = u(d * CELL), u1 = u(d * CELL + CELL), v0 = v(STRIP_Y + CELL_H), v1 = v(STRIP_Y);
      T.setXY(b, u0, v0); T.setXY(b + 1, u1, v0); T.setXY(b + 2, u1, v1); T.setXY(b + 3, u0, v1);
      x = x1;
      const left = s.length - 1 - k;                    // digits still to come: a gap before each group of three
      if (left > 0 && left % 3 === 0) x += GAP;
    }
    P.needsUpdate = true; T.needsUpdate = true;
  }
  return { mesh, set, get shown() { return shown; } };
}
