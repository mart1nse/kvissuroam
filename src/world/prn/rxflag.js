// A feather flag standing in the Audru rallycross's tractor tyre (Martin 9 Dec 2026: "perhaps also insert a banner flag in
// the middle, reading from totp to bottom: L I N N A R I N G", with a photo of a row of feather flags).
//
// A fibreglass pole from the tyre's hole, straight up and bent over at the top towards the flag's free edge; the sail
// 1.26 m wide and 6.5 m tall from about a metre over the ground, its top following the pole's bend. The aqua LINNARING
// banner's look (sailPicture) with the letters stacked upright from top to bottom, readable from both sides (the back a second mesh with its own picture, flipped, the logo laid out so it lands in the same place). It bellies a little.
// Three meshes, nothing per frame: it moves only when the tyre is shoved (follow(), from the wall's offset).
import * as THREE from 'three';
import { stir } from '../../still.js';
import { pastel } from '../pastel.js';
import { FONT, loadFont } from '../hologram.js';
import { drawSunMark } from './audruads.js';

// (Martin 9 Dec 2026 15:00, "you can make the linnaring flag bigger": 1.4 times its first size, 1.26 x 5 m, a tall
// feather flag's; the layout below scales with it by S)
const S = 1.4;
const W = 0.9 * S;                // m, the sail's width
// (and taller again, 15:42: "elongate the whole flag and make the linnaring letters also a bit elongated": 6.5 m of sail,
// the letters as wide as before and 1.37 times as tall)
const BOT = 1.15, TOP = BOT + 6.5;     // m over the ground: the sail's foot, the bent pole's tip
const BEND = 1.3 * S;             // m: the top length over which the pole bends across to the free edge
const POLE_R = 0.03;
const LETTERS = 'LINNARING';

// the pole's line in the flag's plane: (u across from the pole's foot, y up), s 0 at the bend's start to 1 at the tip
const bendAt = (s) => [W * (1 - Math.cos((s * Math.PI) / 2)), TOP - BEND + BEND * Math.sin((s * Math.PI) / 2)];
// the sail's pole-side edge at height y
function poleU(y) {
  if (y <= TOP - BEND) return 0;
  const s = (2 / Math.PI) * Math.asin(Math.min(1, (y - (TOP - BEND)) / BEND));
  return bendAt(s)[0];
}

// the font of the loading screen's logo, asked for as this module loads (rallycross.js waits for it before painting)
let fontOk = false;
loadFont().then(() => { fontOk = true; });
export const flagFontReady = () => fontOk;

// the sail's picture: the aqua LINNARING banner round the Audru circuit (Martin 9 Dec 2026, of the flag: "can you perhaps
// use for the green background + font option from the parallel thread": drawLinnaringBanner 'g' in audruads.js), its
// letters stacked: teal into deep turquoise, the loading screen's heavy italic, LINNA in chrome (white to cyan, a blue
// break, pale cyan) with a hot pink drop, RING in the sun's yellow to pink to violet with a dark violet drop, each with
// its haze. Painted outside the pastel rule, as the banners: the logo's own colours.
// back: the back's picture (drawn flipped across, so its logo is painted at the mirrored place: Martin 9 Dec 14:47, "from
// other side the logo is not visible", the flipped front had put it under the bend)
function sailPicture(back = false) {
  const was = pastel.on;
  pastel.on = false;
  try {
    const c = document.createElement('canvas');
    c.width = 224; c.height = 1152;
    const g = c.getContext('2d'), Wc = c.width, Hc = c.height;
    const band = g.createLinearGradient(0, 0, 0, Hc);
    band.addColorStop(0, '#0c7f8e'); band.addColorStop(1, '#073f5e');     // (darker than the banners': 14:47 "you can use a more darker background")
    g.fillStyle = band; g.fillRect(0, 0, Wc, Hc);
    // (v: 0 at the sail's foot, 1 at the tip; the canvas's top is the tip. Martin 9 Dec 14:40: "shift the text and logo
    // more up, so it fills the flag abit better": the logo's sun up in the bend, the letters from under it to the foot,
    // drawn wider than the font so they fill the sail across)
    const pxm = Hc / (TOP - BOT), yOf = (y) => Hc * (1 - (y - BOT) / (TOP - BOT)), xOf = (u) => (u / W) * Wc;
    const sunY = TOP - 0.6 * S, sunD = 0.56 * S * pxm, sunX = (xOf(poleU(sunY + 0.28 * S)) + Wc) / 2;
    drawSunMark(g, (back ? Wc - sunX : sunX) - sunD / 2, yOf(sunY) - sunD * 0.56, sunD, { tile: null });
    const y0 = yOf(TOP - 0.95 * S), y1 = Hc - 10, step = (y1 - y0) / LETTERS.length, size = 72, wide = 1.45, tall = (step * 0.98) / size;
    g.font = `italic 900 ${Math.round(size)}px ${FONT}, "Montserrat", "Avenir Next", Arial, sans-serif`;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const d = size * 0.06, cx = Wc * 0.5 / wide;   // (drawn in the scaled canvas: y / tall)
    g.save(); g.scale(wide, tall);
    for (let k = 0; k < LETTERS.length; k++) {
      const y = (y0 + step * (k + 0.5)) / tall, top = y - size * 0.5, bot = y + size * 0.5, linna = k < 5;
      const fill = g.createLinearGradient(0, top, 0, bot);
      if (linna) { fill.addColorStop(0.1, '#ffffff'); fill.addColorStop(0.48, '#2ff3ff'); fill.addColorStop(0.52, '#2b6bff'); fill.addColorStop(1, '#c9f9ff'); }
      else { fill.addColorStop(0.15, '#ffd45e'); fill.addColorStop(0.55, '#ff5fa2'); fill.addColorStop(1, '#8a3ffc'); }
      g.fillStyle = linna ? '#ff2bd6' : '#2b0a5c'; g.fillText(LETTERS[k], cx + d / wide, y + d);
      g.shadowColor = linna ? 'rgba(47,243,255,0.55)' : 'rgba(255,95,162,0.6)'; g.shadowBlur = size * 0.22;
      g.fillStyle = fill; g.fillText(LETTERS[k], cx, y);
      g.shadowBlur = 0;
    }
    g.restore();
    weathered(g, Wc, Hc, back);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    return t;
  } finally { pastel.on = was; }
}

// The cloth worn by the weather (Martin 9 Dec 2026 15:18, with a screenshot of the flag: "a bit more texture to the background
// of the flag, perhaps a bit more faded look"): over the whole printed sail, a sun-bleached wash that grows towards the free
// edge and the tip (the parts that flap in the sun), cloudy patches of it, streaks down the length where the cloth folds,
// soft diagonal creases and a fine weave. All of it slow next to a pixel (the smallest the weave's 2 px, a mipmap's average
// far off) so nothing shimmers. Keyed by the sail's own place (u across from the pole), so the back shows the same cloth.
// One pass over the picture's pixels (about 4 ms a side), painted once with the flag.
function weathered(g, Wc, Hc, back) {
  const img = g.getImageData(0, 0, Wc, Hc), d = img.data;
  let seed = 0x2f6e2b1;
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
  // (value noise: a coarse grid, eased between its corners)
  const grid = (cw, ch) => {
    const nx = Math.ceil(Wc / cw) + 2, ny = Math.ceil(Hc / ch) + 2, v = new Float32Array(nx * ny);
    for (let i = 0; i < v.length; i++) v[i] = rnd();
    return (x, y) => {
      const fx = x / cw, fy = y / ch, ix = fx | 0, iy = fy | 0;
      let tx = fx - ix, ty = fy - iy;
      tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
      const a = v[iy * nx + ix], b = v[iy * nx + ix + 1], c = v[(iy + 1) * nx + ix], e = v[(iy + 1) * nx + ix + 1];
      return a + (b - a) * tx + (c - a) * ty + (a - b - c + e) * tx * ty;
    };
  };
  const blot = grid(70, 120), blot2 = grid(26, 40), streak = grid(9, 400), crease = grid(40, 40);
  // (the faded cloth's colour: a pale grey-teal, where the dye has gone)
  const FR = 168, FG = 196, FB = 198;
  for (let y = 0; y < Hc; y++) {
    const tip = 1 - y / Hc;                                  // (0 at the foot, 1 at the tip)
    for (let px = 0; px < Wc; px++) {
      const x = back ? Wc - 1 - px : px, u = x / Wc;        // (u: 0 at the pole, 1 at the free edge)
      const m = blot(x, y), m2 = blot2(x, y);
      let fade = 0.1 + 0.16 * u * u + 0.08 * tip + 0.17 * Math.max(0, m - 0.45) + 0.06 * (m2 - 0.5);
      fade = Math.min(0.42, Math.max(0.03, fade));
      // (light and shade of the cloth: streaks down the folds, creases across, the weave)
      const sv = streak(x, y) - 0.5, cr = Math.sin((x * 0.55 + y) * 0.06 + crease(x, y) * 5);
      const weave = ((x >> 1) + (y >> 1)) & 1 ? 1.025 : 0.975;
      const shade = (1 + 0.1 * sv + 0.035 * cr) * weave;
      const i = (y * Wc + px) * 4;
      const r = d[i], gg = d[i + 1], b = d[i + 2], l = 0.3 * r + 0.59 * gg + 0.11 * b;
      // (the dye greys a little first, then gives way to the bleached cloth)
      const gr = fade * 0.6;
      d[i] = ((r + (l - r) * gr) * (1 - fade) + FR * fade) * shade;
      d[i + 1] = ((gg + (l - gg) * gr) * (1 - fade) + FG * fade) * shade;
      d[i + 2] = ((b + (l - b) * gr) * (1 - fade) + FB * fade) * shade;
    }
  }
  g.putImageData(img, 0, 0);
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
      const belly = 0.07 * S * Math.sin(Math.PI * Math.min(1, u / W)) * (0.6 + 0.4 * Math.sin(((yy - BOT) / (TOP - BOT)) * Math.PI));
      pos.push(u, yy, belly);
      uv.push(u / W, (yy - BOT) / (TOP - BOT));
      if (r && c) { const a = (r - 1) * (COLS + 1) + c - 1, b = a + COLS + 1; idx.push(a, a + 1, b, b, a + 1, b + 1); }
    }
  }
  const sg = new THREE.BufferGeometry();
  sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  sg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  sg.setIndex(idx); sg.computeVertexNormals();
  const pic = sailPicture(), back = sailPicture(true);
  back.wrapS = THREE.RepeatWrapping; back.repeat.x = -1; back.offset.x = 1;     // (flipped across: the letters read the right way)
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
