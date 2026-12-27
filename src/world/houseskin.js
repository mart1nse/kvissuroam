// Painted house fronts for whole streets. The map's own 3D houses (LOD2) are plain blocks; here every wall of
// a chosen house gets a picture painted for it (boards, plinth, windows, doors, signs) that is laid a hand's
// breadth in front of the real wall, on exactly the wall's own triangles, so gables and odd shapes fit.
// All pictures of a street share a few big textures (an atlas), so a street costs a handful of draw calls.
import { pastel, soft255 } from './pastel.js';
import * as THREE from 'three';
import { rnd } from '../race/landmarks.js';
import { paintScale } from './paintscale.js';
import { jobs as work } from '../jobs.js';
import { cutPage, packPage, paperPage } from './packfront.js';
import { FINE_FRONTS, NEW_PREVIEW, TLN_PREVIEW, TOOME_PREVIEW, TOWN_PREVIEW } from '../city.js';
import { askWallGrain, wallGrainReady, pushGrain, wallGrain } from './prn/wallgrain.js';
import { bareRelief } from './frontrooms.js';
import { cutDoors, doorsIn } from './tartu/hollow.js';
import { reliefFor, ownEaves, covers, notesWindow, notesWall, addRelief, edgeOf, layOf } from './relief.js';

export const tone = (rgb, k) => `rgb(${Math.min(255, rgb[0] * k) | 0},${Math.min(255, rgb[1] * k) | 0},${Math.min(255, rgb[2] * k) | 0})`;
const hexRgb = (hex) => { const n = parseInt(hex.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
const shade = (hex, k) => tone(hexRgb(hex), k);
export const rgbHex = (rgb) => (rgb[0] << 16) | (rgb[1] << 8) | rgb[2];

// Many small rectangles at once (the bricks of a wall, the grains of an asphalt picture). Each one's share
// of every pixel it touches is worked out here, as the canvas would blend it, and the lot is laid on the
// canvas in one piece: drawn one by one, the 20 000 bricks of a big wall were a third of the time a painted
// street took to build.
//   pixelSheet(c, i0, j0, i1, j1, base) -> { add(left, top, right, bottom, r, g, b), lay() } or null (then draw the old way)
//   base [r, g, b]: the area is one plain colour already. Then the sheet replaces those pixels (no blending
//   by the canvas, and its clip does not hold: keep the area inside what may be painted).
let ACC = new Float32Array(0), IMG = null, SCRATCH = null;
export function pixelSheet(c, i0, j0, i1, j1, base = null) {
  i0 = Math.max(0, Math.floor(i0)); j0 = Math.max(0, Math.floor(j0)); i1 = Math.min(c.canvas.width, Math.ceil(i1)); j1 = Math.min(c.canvas.height, Math.ceil(j1));
  const w = i1 - i0, h = j1 - j0, n = w * h * 4;
  if (w <= 0 || h <= 0 || typeof ImageData === 'undefined' || (c.getTransform && !c.getTransform().isIdentity)) return null;
  if (ACC.length < n) ACC = new Float32Array(n);
  const acc = ACC;                       // colour times cover in three numbers and the cover in the fourth, per pixel
  if (base && pastel.on) base = soft255(base[0], base[1], base[2]);           // (a Tallinn place's paint: src/world/pastel.js)
  if (base) for (let o = 0; o < n; o += 4) { acc[o] = base[0]; acc[o + 1] = base[1]; acc[o + 2] = base[2]; acc[o + 3] = 1; }
  else acc.fill(0, 0, n);
  return {
    add(l, t, r, b, cr, cg, cb) {
      if (pastel.on) [cr, cg, cb] = soft255(cr, cg, cb);
      const ja = Math.max(j0, Math.floor(t)), jb = Math.min(j1, Math.ceil(b)), ia = Math.max(i0, Math.floor(l)), ib = Math.min(i1, Math.ceil(r));
      for (let j = ja; j < jb; j++) {
        const cy = Math.min(b, j + 1) - Math.max(t, j);
        if (cy <= 0) continue;
        for (let i = ia, o = ((j - j0) * w + ia - i0) * 4; i < ib; i++, o += 4) {
          const al = (Math.min(r, i + 1) - Math.max(l, i)) * cy;
          if (al <= 0) continue;
          const keep = 1 - al;
          acc[o] = cr * al + acc[o] * keep; acc[o + 1] = cg * al + acc[o + 1] * keep; acc[o + 2] = cb * al + acc[o + 2] * keep; acc[o + 3] = al + acc[o + 3] * keep;
        }
      }
    },
    lay() {
      if (!IMG || IMG.width < w || IMG.height < h) IMG = new ImageData(Math.max(w, IMG ? IMG.width : 256), Math.max(h, IMG ? IMG.height : 256));
      const d = IMG.data, W = IMG.width;
      for (let j = 0; j < h; j++) {
        for (let i = 0, o = j * w * 4, q = j * W * 4; i < w; i++, o += 4, q += 4) {
          const a = acc[o + 3];
          if (a > 0) { d[q] = acc[o] / a + 0.5; d[q + 1] = acc[o + 1] / a + 0.5; d[q + 2] = acc[o + 2] / a + 0.5; d[q + 3] = a * 255 + 0.5; } else d[q + 3] = 0;
        }
      }
      if (base) { c.putImageData(IMG, i0, j0, 0, 0, w, h); return; }
      if (!SCRATCH || SCRATCH.width < w || SCRATCH.height < h) {
        const cv = document.createElement('canvas');
        cv.width = Math.max(w, SCRATCH ? SCRATCH.width : 256); cv.height = Math.max(h, SCRATCH ? SCRATCH.height : 256);
        SCRATCH = cv;
      }
      SCRATCH.getContext('2d', { willReadFrequently: true }).putImageData(IMG, 0, 0, 0, 0, w, h);
      c.drawImage(SCRATCH, 0, 0, w, h, i0, j0, w, h);
    },
  };
}
// A tile of brickwork, 16 bricks wide and 32 courses high (4.16 by 2.88 m), every brick its own shade, mortar
// between, painted once for a colour and a sharpness and kept: { cv, tw, th }. It repeats without a seam
// (the half brick that an odd course starts with is the other half of its last). Three different tiles per
// colour, by the wall's seed.
const TILES = new Map();
function brickTile(rgb, ppm, seed) {
  const NX = 16, NY = 32, BW = 0.26, CH = 0.09;
  const tw = Math.max(8, Math.round(NX * BW * ppm)), th = Math.max(8, Math.round(NY * CH * ppm)), v = Math.abs(seed | 0) % 3;
  const key = `${rgb[0] | 0},${rgb[1] | 0},${rgb[2] | 0}|${tw}x${th}|${v}`;
  let T = TILES.get(key);
  if (T) return T;
  const cv = document.createElement('canvas');
  cv.width = tw; cv.height = th; cv.keptTile = true;                 // (never painted again: src/world/paper.js)
  const c = cv.getContext('2d', { willReadFrequently: true });
  const sh = pixelSheet(c, 0, 0, tw, th, [Math.min(255, rgb[0] * 0.8) | 0, Math.min(255, rgb[1] * 0.8) | 0, Math.min(255, rgb[2] * 0.8) | 0]);
  if (!sh) return null;
  const sx = tw / (NX * BW), sy = th / (NY * CH), bh = Math.max(1, 0.066 * sy), r = rnd(v * 7 + 3);
  for (let row = 0; row < NY; row++) {
    const t = th - (row * CH + 0.078) * sy;
    for (let k = 0; k < NX; k++) {
      const x = k * BW - (row % 2) * 0.13, s = 0.9 + r() * 0.2;
      const cr = Math.min(255, rgb[0] * s) | 0, cg = Math.min(255, rgb[1] * s) | 0, cb = Math.min(255, rgb[2] * s) | 0;
      sh.add((x + 0.012) * sx, t, (x + 0.25) * sx, t + bh, cr, cg, cb);
      if (x < 0) sh.add((x + 0.012) * sx + tw, t, (x + 0.25) * sx + tw, t + bh, cr, cg, cb);      // the part that wraps round
    }
  }
  sh.lay();
  if (TILES.size > 60) TILES.delete(TILES.keys().next().value);
  TILES.set(key, (T = { cv, tw, th }));
  return T;
}
// The bricks of a wall for any painter: X, Y turn metres into the canvas's pixels, lim [left, top, right, bottom]
// is the part of the canvas this painter may paint on. Few bricks are drawn one by one, a wall of them as a sheet.
// A wall of them is laid from a tile (brickTile below), one fill whatever the wall's size: bricks worked out
// one by one for every wall were the longest steps of painting a street, 20 ms and more for a big wall, and a
// tenth of all the painting on a lap (22 Nov 2026).
export function paintBricks(c, X, Y, ppm, lim, x0, ya, x1, yb, rgb, seed = 1) {
  const r = rnd(seed), bh = Math.max(1, 0.066 * ppm);
  const many = ((yb - ya) / 0.09) * ((x1 - x0) / 0.26) > 120;
  if (many && typeof DOMMatrix !== 'undefined') {
    const T = brickTile(rgb, ppm, seed), pat = T && c.createPattern(T.cv, 'repeat');
    if (pat && pat.setTransform) {
      // (the tile's left edge on the wall's, its foot on the wall's foot: the courses start there)
      pat.setTransform(new DOMMatrix().translate(Math.round(X(x0)), Math.round(Y(ya)) - T.th));
      c.fillStyle = pat; c.fillRect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm);
      return;
    }
  }
  c.fillStyle = tone(rgb, 0.8); c.fillRect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm);
  // (the sheet replaces the mortar's pixels: only those wholly inside the mortar, and inside the painter's own part)
  const i0 = Math.ceil(Math.max(lim[0], X(x0))), j0 = Math.ceil(Math.max(lim[1], Y(yb))), i1 = Math.floor(Math.min(lim[2], X(x1))), j1 = Math.floor(Math.min(lim[3], Y(ya)));
  const sh = many ? pixelSheet(c, i0, j0, i1, j1, [Math.min(255, rgb[0] * 0.8) | 0, Math.min(255, rgb[1] * 0.8) | 0, Math.min(255, rgb[2] * 0.8) | 0]) : null;
  for (let y = ya, row = 0; y < yb; y += 0.09, row++) {
    for (let x = x0 - (row % 2) * 0.13; x < x1; x += 0.26) {
      const k = 0.9 + r() * 0.2;
      const xa = Math.max(x0, x + 0.012), xb = Math.min(x1, x + 0.25);
      if (xb <= xa) continue;
      const l = X(xa), t = Y(Math.min(yb, y + 0.078));
      if (!sh) { c.fillStyle = tone(rgb, k); c.fillRect(l, t, (xb - xa) * ppm, bh); continue; }
      const rr = l + (xb - xa) * ppm, bb = t + bh;
      sh.add(l, t, rr, bb, Math.min(255, rgb[0] * k) | 0, Math.min(255, rgb[1] * k) | 0, Math.min(255, rgb[2] * k) | 0);
      if (l < i0 || rr > i1 || t < j0 || bb > j1) {     // what of a brick lies on the half pixels round the sheet
        c.fillStyle = tone(rgb, k);
        if (l < i0) c.fillRect(l, t, Math.min(rr, i0) - l, bh);
        if (rr > i1) c.fillRect(Math.max(l, i1), t, rr - Math.max(l, i1), bh);
        const la = Math.max(l, i0), ra = Math.min(rr, i1);
        if (ra > la && t < j0) c.fillRect(la, t, ra - la, Math.min(bb, j0) - t);
        if (ra > la && bb > j1) c.fillRect(la, Math.max(t, j1), ra - la, bb - Math.max(t, j1));
      }
    }
  }
  if (sh) sh.lay();
}

// ---------------------------------------------------------------- the paint box
// Drawing in metres on a rectangle of an atlas canvas: x along the wall, y up from the house's ground line.
// `relief`: the front's windows and belts are noted there and shaded (relief.js; null almost everywhere)
export function painter(c, px, py, wm, y0, y1, ppm, relief = null) {
  const X = (x) => px + x * ppm, Y = (y) => py + (y1 - y) * ppm;
  if (relief !== null) relief.w = wm;
  const P = {
    w: wm, y0, y1, c, ppm, X, Y, relief, clad: null,     // (clad: what most of the wall is clothed in, src/world/prn/wallgrain.js)
    r(x0, ya, x1, yb, col) { if (relief !== null) covers(relief, x0, ya, x1, yb, col); c.fillStyle = col; c.fillRect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm); },
    grad(x0, ya, x1, yb, top, bottom) {
      if (relief !== null) covers(relief, x0, ya, x1, yb, top);
      const g = c.createLinearGradient(0, Y(yb), 0, Y(ya));
      g.addColorStop(0, top); g.addColorStop(1, bottom);
      c.fillStyle = g; c.fillRect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm);
    },
    // (writing a place draws by itself: no glass is laid over it)
    said(x0, y0, x1, y1) { if (relief !== null) relief.texts.push([x0, y0, x1, y1]); },
    text(str, x, y, size, col, font = '700 %px Arial, sans-serif', align = 'center', angle = 0) {
      if (relief !== null) { const h = str.length * size * 0.29, x0 = x - (align === 'left' ? 0 : align === 'right' ? 2 * h : h); relief.texts.push([x0, y - size / 2, x0 + 2 * h, y + size / 2]); }
      c.save(); c.translate(X(x), Y(y)); c.rotate(angle);
      c.font = font.replace('%', Math.max(4, Math.round(size * ppm))); c.fillStyle = col; c.textAlign = align; c.textBaseline = 'middle';
      c.fillText(str, 0, 0); c.restore();
    },
    arc(x, y, r, col, a0 = 0, a1 = Math.PI * 2) { if (relief !== null) { covers(relief, x - r, y - r, x + r, y + r, col); relief.arcs.push([x, y, r, col, a0, a1]); } c.fillStyle = col; c.beginPath(); c.moveTo(X(x), Y(y)); c.arc(X(x), Y(y), r * ppm, a0, a1); c.fill(); },
    poly(pts, col) { if (relief !== null) { const xs = pts.map((q) => q[0]), ys = pts.map((q) => q[1]); covers(relief, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), col); } c.fillStyle = col; c.beginPath(); pts.forEach(([x, y], k) => (k ? c.lineTo(X(x), Y(y)) : c.moveTo(X(x), Y(y)))); c.closePath(); c.fill(); },
    line(x0, ya, x1, yb, col, w = 0.04) { c.strokeStyle = col; c.lineWidth = Math.max(1, w * ppm); c.beginPath(); c.moveTo(X(x0), Y(ya)); c.lineTo(X(x1), Y(yb)); c.stroke(); },
    // a window: surround, frame, glass with mullions. T: a cross bar a third down with one upright under it
    win(x0, ya, x1, yb, { frame = '#f4f1ea', glass = '#5d6f8c', fw = 0.07, bars = 1, rails = 0, T = false, surround = 0, sc = '#f4f1ea', lit = 0, hood = 0, sill = 0.08, apron = 0 } = {}) {
      if (surround) P.r(x0 - surround, ya - surround * 0.6, x1 + surround, yb + surround, sc);
      if (hood) P.r(x0 - surround - 0.1, yb + surround, x1 + surround + 0.1, yb + surround + hood, sc);
      if (sill) P.r(x0 - surround - 0.06, ya - surround * 0.6 - sill, x1 + surround + 0.06, ya - surround * 0.6, sc);
      if (apron) P.r(x0 - surround * 0.5, ya - surround * 0.6 - sill - apron, x1 + surround * 0.5, ya - surround * 0.6 - sill, sc);
      P.r(x0, ya, x1, yb, frame);
      if (lit) P.grad(x0 + fw, ya + fw, x1 - fw, yb - fw, '#fff0c4', '#f6d79a'); else P.grad(x0 + fw, ya + fw, x1 - fw, yb - fw, glass, shade(glass, 0.72));
      if (T) {
        const yt = yb - (yb - ya) * 0.3;
        P.r(x0, yt - fw / 2, x1, yt + fw / 2, frame);
        P.r((x0 + x1) / 2 - fw / 2, ya, (x0 + x1) / 2 + fw / 2, yt, frame);
      } else {
        for (let k = 1; k <= bars; k++) { const x = x0 + (x1 - x0) * k / (bars + 1); P.r(x - fw / 2, ya, x + fw / 2, yb, frame); }
        for (let k = 1; k <= rails; k++) { const y = ya + (yb - ya) * k / (rails + 1); P.r(x0, y - fw / 2, x1, y + fw / 2, frame); }
      }
      if (relief) notesWindow(P, x0, ya, x1, yb, { frame, fw, surround, sc, hood, sill, lit, glass, bars, rails, T });
    },
    brick(x0, ya, x1, yb, rgb, seed = 1) { if (relief !== null) { covers(relief, x0, ya, x1, yb); if (yb - ya > 2) relief.brick = true; } if (yb - ya > 2 && x1 - x0 > wm * 0.5) P.clad = { ch: 1, ya }; paintBricks(c, X, Y, ppm, [px - 2, py - 2, px + wm * ppm + 2, py + (y1 - y0) * ppm + 2], x0, ya, x1, yb, rgb, seed); },
    // field stones in mortar
    rubble(x0, ya, x1, yb, seed = 1, mortar = '#6f675f', tones = [[176, 160, 140], [150, 138, 128], [190, 172, 150], [160, 140, 124], [140, 134, 136], [186, 150, 132]], size = 1) {
      const r = rnd(seed);
      if (yb - ya > 2 && x1 - x0 > wm * 0.5) P.clad = { ch: 3, ya };
      P.r(x0, ya, x1, yb, mortar);
      c.save(); c.beginPath(); c.rect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm); c.clip();
      for (let y = ya + 0.16 * size; y < yb + 0.1; y += 0.3 * size) {
        for (let x = x0 - r() * 0.2; x < x1; ) {
          const w = (0.24 + r() * 0.34) * size, h = (0.2 + r() * 0.14) * size, t = tones[Math.floor(r() * tones.length)];
          c.fillStyle = tone(t, 0.9 + r() * 0.2);
          c.beginPath(); c.ellipse(X(x + w / 2), Y(y + (r() - 0.5) * 0.06), w / 2 * ppm, h / 2 * ppm, (r() - 0.5) * 0.5, 0, 7); c.fill();
          x += w + 0.03;
        }
      }
      c.restore();
    },
    // weatherboards lying (or standing: upright = true)
    boards(x0, ya, x1, yb, rgb, pitch = 0.15, upright = false) {
      if (relief !== null && yb - ya > 2) relief.wood = true;
      if (yb - ya > 2 && x1 - x0 > wm * 0.5) P.clad = { ch: 0, ya, pitch, upright };
      P.r(x0, ya, x1, yb, tone(rgb, 1));
      if (upright) for (let x = x0; x < x1; x += pitch) P.r(x, ya, Math.min(x1, x + 0.022), yb, tone(rgb, 0.8));
      else for (let y = ya; y < yb; y += pitch) P.r(x0, y, x1, Math.min(yb, y + 0.024), tone(rgb, 0.8));
    },
    // years of rain: darker and paler streaks over a stretch of wall
    weather(x0, ya, x1, yb, amount, seed = 1) {
      const r = rnd(seed);
      c.save(); c.beginPath(); c.rect(X(x0), Y(yb), (x1 - x0) * ppm, (yb - ya) * ppm); c.clip();
      for (let k = 0; k < (x1 - x0) * (yb - ya) * 1.6 * amount; k++) {
        // soft streaks running down the wall, never hard-edged blocks
        const x = x0 + r() * (x1 - x0), y = ya + r() * (yb - ya), w = 0.12 + r() * 0.5, h = 0.5 + r() * 1.6;
        const dark = r() < 0.6, a = (dark ? 0.035 + r() * 0.06 : 0.03 + r() * 0.05) * amount, col = dark ? '60,48,44' : '236,226,210';
        const g = c.createLinearGradient(X(x), 0, X(x + w), 0);
        g.addColorStop(0, `rgba(${col},0)`); g.addColorStop(0.5, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`);
        c.fillStyle = g;
        c.fillRect(X(x), Y(y + h), w * ppm, h * ppm);
      }
      c.restore();
    },
    // a panelled door (two leaves when wider than 1.25 m)
    door(x0, x1, h, col, { frame = '#f4f1ea', fw = 0.1, light = 0.35, panels = 2, glass = '#5d6f8c' } = {}) {
      P.r(x0 - fw, 0, x1 + fw, h + fw, frame);
      P.r(x0, 0, x1, h, col);
      if (relief !== null) relief.doors.push({ x0, x1, h, col, frame, fw, light, panels, glass });
      const leaves = x1 - x0 > 1.25 ? 2 : 1, lw = (x1 - x0) / leaves, dark = shade(col, 0.78);
      const hh = h - (light ? light + 0.06 : 0);
      if (light) { P.r(x0, h - light - 0.05, x1, h - light, frame); P.r(x0 + 0.04, h - light, x1 - 0.04, h - 0.04, glass); }
      for (let l = 0; l < leaves; l++) {
        const xa = x0 + l * lw;
        for (let k = 0; k < panels; k++) P.r(xa + 0.1, 0.18 + (hh - 0.3) * k / panels, xa + lw - 0.1, 0.1 + (hh - 0.3) * (k + 1) / panels, dark);
        if (l) P.r(xa - 0.012, 0, xa + 0.012, hh, dark);
      }
    },
  };
  return P;
}

// ---------------------------------------------------------------- the atlas
// `high`: the height of a page where it is not square (skinHouses: half-height pages)
// (`away`: the pages are given to packPage or canvasPage in the end, so the worker may paint them: src/world/paper.js)
export function createAtlas(size = paintScale() < 1 ? 1024 : 2048, high = size, away = false) {
  const pages = [];
  let cur = null;                // the page being filled
  const page = (w = size, h = high) => {
    const cv = paperPage(w, h, away);
    // (willReadFrequently: the canvas is painted by the processor from the start. Painting is made to happen
    // wall by wall by reading a pixel (see skinHouses), and on a canvas the graphics card paints, each such
    // read waits for the card and fetches the picture back; after two of them the browser moves the canvas
    // to the processor anyway. This way a real computer does what the test drives measure.)
    const p = { cv, c: cv.getContext('2d', { willReadFrequently: true }), x: 2, y: 2, row: 0, w, h };
    pages.push(p);
    return p;
  };
  // a rectangle of w x h pixels: { page index, x, y }. A rectangle too big for a page gets a page of its
  // own, just its size (pages have their size in .w and .h).
  function take(w, h) {
    // (rounded up to 64, or it could not be packed for the card: src/world/packfront.js)
    if (w + 4 > size || h + 4 > high) { const p = page(Math.ceil((w + 4) / 64) * 64, Math.ceil((h + 4) / 64) * 64); p.row = h; return { k: pages.indexOf(p), x: 2, y: 2 }; }
    let p = cur || (cur = page());
    if (p.x + w + 2 > size) { p.x = 2; p.y += p.row + 4; p.row = 0; }
    if (p.y + h + 2 > high) { p = cur = page(); }
    const r = { k: pages.indexOf(p), x: p.x, y: p.y };
    p.x += w + 4; p.row = Math.max(p.row, h);
    return r;
  }
  return { pages, take, size };
}

// ---------------------------------------------------------------- the walls of a house
// All upright wall faces of the buildings in a sector that share `base` (the LOD2 base height in cm) and
// whose triangles pass pick(x, z), sorted into flat walls.
const squareOf = (world, secKey) => { const [sx, sz] = secKey.split('_').map(Number); return world.sectors.get((sx + 512) * 4096 + (sz + 512)); };
// (a square's list of upright triangles by base, one part of it: triangles t1 - 3 down to t0)
function skinHeads(cache, t0, t1) {
  const { kind, nq, base: bs, head: m, next } = cache;
  for (let t = t1 - 3; t >= t0; t -= 3) {
    if ((kind[t] & 7) === 1 || (kind[t] & 7) === 3 || Math.abs(nq[t * 3 + 1]) > 0.3 * 127) continue;      // (Hämeenlinna's houses keep their recipe over the low three bits, and boards and stones have kinds of their own)
    const l = m.get(bs[t]);
    if (l !== undefined) next[t / 3] = l;
    m.set(bs[t], t);
  }
}
// The same made ahead in steps, for a queued job: a big square's list was 20 to 37 ms in one go.
export function* wallIndexSteps(world, secKey) {
  const s = squareOf(world, secKey);
  if (!s || !s.buildings || !s.buildings.nv || (s.buildings.skin && s.buildings.skin.head)) return;
  const { nv, buf, offset } = s.buildings;
  const cache = s.buildings.skin || {
    pq: new Int16Array(buf.slice(offset, offset + nv * 6)), nq: new Int8Array(buf, offset + nv * 6, nv * 3),
    kind: new Uint8Array(buf, offset + nv * 12, nv), base: new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15)),
  };
  const list = { ...cache, head: new Map(), next: new Int32Array(nv / 3).fill(-1) };
  if (work.late(3)) yield;
  for (let t1 = nv; t1 > 0; t1 -= 6000) { skinHeads(list, Math.max(0, t1 - 6000), t1); if (work.late(3)) yield; }
  if (!s.buildings.skin || !s.buildings.skin.head) s.buildings.skin = list;
}
export function wallPlanes(world, secKey, base, pick) {
  const s = squareOf(world, secKey);
  if (!s || !s.buildings || !s.buildings.nv) return [];
  const { nv, buf, offset } = s.buildings;
  const cache = (s.buildings.skin ||= {
    pq: new Int16Array(buf.slice(offset, offset + nv * 6)), nq: new Int8Array(buf, offset + nv * 6, nv * 3),
    kind: new Uint8Array(buf, offset + nv * 12, nv), base: new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15)),
  });
  const { pq, nq } = cache;
  // (each house's upright triangles are looked up, not searched for: the square's list was walked from end to
  // end for every house of a street, and a triangle's corners were made before asking whether it was wanted)
  // (one list for the whole square: `head` a base's first triangle, `next` the one after each)
  if (!cache.head) { cache.head = new Map(); cache.next = new Int32Array(nv / 3).fill(-1); skinHeads(cache, 0, nv); }
  // (a triangle's corners, made only for those wanted: a street of houses shares its base with hundreds of others in the square)
  const corners = (t) => [0, 3, 6].map((k) => [s.x0 + pq[t * 3 + k] * 0.05, pq[t * 3 + k + 1] * 0.01, s.z0 + pq[t * 3 + k + 2] * 0.05]);
  const groups = [], left = TOOME_PREVIEW ? [] : null;
  for (let t = cache.head.get(base) ?? -1; t >= 0; t = cache.next[t / 3]) {
    const a = t * 3, x0 = s.x0 + pq[a] * 0.05, y0 = pq[a + 1] * 0.01, z0 = s.z0 + pq[a + 2] * 0.05, x1 = s.x0 + pq[a + 3] * 0.05, y1 = pq[a + 4] * 0.01, z1 = s.z0 + pq[a + 5] * 0.05,
      x2 = s.x0 + pq[a + 6] * 0.05, y2 = pq[a + 7] * 0.01, z2 = s.z0 + pq[a + 8] * 0.05;
    if (!pick((x0 + x1 + x2) / 3, (z0 + z1 + z2) / 3, Math.max(y0, y1, y2))) { left?.push(t); continue; }
    const v = corners(t);
    let nx = nq[t * 3] / 127, nz = nq[t * 3 + 2] / 127;
    const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
    const d = v[0][0] * nx + v[0][2] * nz;
    let g = null;
    for (const q of groups) if (q.nx * nx + q.nz * nz > 0.996 && Math.abs(q.d - d) < 0.3) { g = q; break; }
    if (!g) groups.push((g = { nx, nz, d, tris: [] }));
    g.tris.push(v);
  }
  // (the other half of a wall whose middle lies past the house's reach: a long wall was painted down to its diagonal alone)
  if (left?.length) for (const g of groups) {
    const along = (p) => p[0] * g.nz - p[2] * g.nx, same = (p, q) => Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) < 0.02;
    let a = 1e9, b = -1e9;
    for (const tr of g.tris) for (const p of tr) { a = Math.min(a, along(p)); b = Math.max(b, along(p)); }
    for (const t of left) {
      if (Math.abs((s.x0 + pq[t * 3] * 0.05) * g.nx + (s.z0 + pq[t * 3 + 2] * 0.05) * g.nz - g.d) >= 0.3) continue;
      const v = corners(t);
      if (v.every((p) => Math.abs(p[0] * g.nx + p[2] * g.nz - g.d) < 0.3 && along(p) > a - 0.1 && along(p) < b + 0.1) && g.tris.some((tr) => v.filter((p) => tr.some((q) => same(p, q))).length === 2)) g.tris.push(v);
    }
  }
  const out = [];
  for (const g of groups) {
    const ux = g.nz, uz = -g.nx;                       // along the wall with the outside on the right-hand side
    let s0 = 1e9, s1 = -1e9, ylo = 1e9, yhi = -1e9;
    for (const tr of g.tris) for (const p of tr) { const q = p[0] * ux + p[2] * uz; if (q < s0) s0 = q; if (q > s1) s1 = q; if (p[1] < ylo) ylo = p[1]; if (p[1] > yhi) yhi = p[1]; }
    const len = s1 - s0;
    if (len < 0.9 || yhi - ylo < 0.8) continue;
    // the wall's upper and lower edge every 25 cm
    const n = Math.max(2, Math.ceil(len / 0.25)), top = new Float32Array(n).fill(-1e9), bot = new Float32Array(n).fill(1e9);
    for (const tr of g.tris) {
      const q = tr.map((p) => [p[0] * ux + p[2] * uz - s0, p[1]]);
      const a = Math.min(q[0][0], q[1][0], q[2][0]), b = Math.max(q[0][0], q[1][0], q[2][0]);
      for (let k = Math.max(0, Math.floor(a / len * n)); k <= Math.min(n - 1, Math.floor(b / len * n)); k++) {
        const sc = Math.min(b, Math.max(a, (k + 0.5) * len / n));
        for (let e = 0; e < 3; e++) {
          const p = q[e], r = q[(e + 1) % 3];
          if ((p[0] - sc) * (r[0] - sc) > 0 && Math.abs(p[0] - r[0]) > 1e-6) continue;
          const y = Math.abs(p[0] - r[0]) < 1e-6 ? null : p[1] + (r[1] - p[1]) * (sc - p[0]) / (r[0] - p[0]);
          for (const yy of y === null ? [p[1], r[1]] : [y]) { if (yy > top[k]) top[k] = yy; if (yy < bot[k]) bot[k] = yy; }
        }
      }
    }
    const ax = g.nx * g.d + ux * s0, az = g.nz * g.d + uz * s0;
    out.push({ ...g, ux, uz, s0, len, ylo, yhi, top, bot, a: [ax, az], b: [ax + ux * len, az + uz * len], mid: [ax + ux * len / 2, az + uz * len / 2] });
  }
  return out;
}

// ---------------------------------------------------------------- a street's worth of house fronts
// houses: [{ sec, base, at: [x, z], r, spec, walls: [{ near: [x, z], ...overrides }] }]
// spec (all lengths in metres; colours [r, g, b] or css):
//   kind 'wood' | 'plaster' | 'brick' | 'stone'; wall; upright; pitch; weather; trim (corner boards, belts, eaves);
//   plinth { h, type 'plaster' | 'rubble' | 'brick', col }; floors [{ sill, h }] ; win { w, pitch, ... P.win options };
//   belts [y]; attic { w, h }; doors [{ x, w, h, col, canopy }] (per wall via walls[].doors); draw(P, W, auto)
// What each call painted, for tools/freeze-profile.cjs: { label, walls, px, pages, ms, longest (ms of one step), at }
export const skinLog = [];
// the houses given painted fronts so far (src/world/stores.js leaves a store with a front of its own as it is; tools/tartu/painted.mjs
// writes down what each is painted as, for the recipe under it)
export const skinned = [];
// the walls that have a painted front, by the 16 m square their pieces lie in: what is set on a house's own windows and
// doors (src/world/tartu/houseparts.js) leaves those out, for the paint has its own. On a page with TOWN_PREVIEW alone.
const fronted = new Map();
let frontedN = 0;
function noteFront(W) {
  for (let s = 0; ; s += 8) {
    const t = Math.min(s, W.len), k = Math.floor((W.a[0] + W.ux * t) / 16) * 65536 + Math.floor((W.a[1] + W.uz * t) / 16);
    const l = fronted.get(k);
    if (!l) fronted.set(k, [W]); else if (l[l.length - 1] !== W) l.push(W);
    if (t === W.len) break;
  }
  frontedN++;
}
export const frontsCount = () => frontedN;
// the same for a front a place lays before a wall by itself, from s0 to s1 (w: streetkit.js's wallOf)
export function noteWall(w, s0 = 0, s1 = w.len, relief = null) {
  if (TOOME_PREVIEW) noteFront({ a: w.at(s0, 0), ux: w.ux, uz: w.uz, nx: w.nx, nz: w.nz, len: s1 - s0, relief, glass: !!w.glassy });
}
// does a painted front cover the wall that faces (nx, nz) at (x, z)? pipe: is something painted there that no rain pipe
// runs down over, a window, a door or a wall of glass?
export function frontAt(x, z, nx, nz, pipe = false) {
  if (!frontedN) return false;
  const a = Math.floor(x / 16), b = Math.floor(z / 16);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const l = fronted.get((a + i) * 65536 + b + j);
    if (l) for (const W of l) {
      const dx = x - W.a[0], dz = z - W.a[1], s = dx * W.ux + dz * W.uz;
      if (W.nx * nx + W.nz * nz > 0.95 && s > -0.3 && s < W.len + 0.3 && Math.abs(dx * W.nx + dz * W.nz) < 0.5 && (!pipe || W.glass || W.relief?.wins.some((w) => s > w.x0 - w.m - 0.08 && s < w.x1 + w.m + 0.08) || W.relief?.doors.some((d) => s > d.x0 - 0.2 && s < d.x1 + 0.2) || W.relief?.panes.some(([a, b]) => s > a && s < b))) return true;
    }
  }
  return false;
}

// the doorways of a sight one drives into (hollow.js) cut into a painted front: its wall there, and the windows and doors that stood in the way
function openWays(W, relief) {
  const ways = doorsIn(W.a[0], W.a[1], W.ux, W.uz, W.len, W.nx, W.nz);
  if (!ways) return;
  W.tris = cutDoors(W.tris, W.ux, W.uz, W.s0, ways);
  if (!relief) return;
  const off = (x0, x1, y0, y1) => ways.every(([a, b, lo, hi]) => x1 < a - 0.25 || x0 > b + 0.25 || y0 > hi - W.yref || y1 < lo - W.yref);
  relief.wins = relief.wins.filter((w) => off(w.x0, w.x1, w.ya, w.yb));
  relief.doors = relief.doors.filter((d) => off(d.x0, d.x1, 0, d.h));
  if (relief.shops) relief.shops = relief.shops.filter((q) => off(q.x0, q.x1, q.y0, q.y1));
}
export function skinHouses(world, group, houses, { faces = () => true, ppm = 26, far = 11, shadows = true, debug = false, label = 'house fronts' } = {}) {
  const log = { label, walls: 0, px: 0, pages: 0, ms: 0, longest: 0, at: null };
  skinLog.push(log);
  for (const H of houses) if (H.at) skinned.push({ x: H.at[0], z: H.at[1], r: H.r || 16, sec: H.sec, base: H.base, spec: H.spec, glass: H.glass });
  // (queued: a wall is painted at a time, a few milliseconds of it a frame, and the fronts are hung on the
  // houses when the last one is done. Painted in one go, a street of them was 0.1 to 0.3 s of standstill.)
  work.add(function* () {
    // (pages of 1024 pixels, also where the fronts are painted at full size: a 2048 page was one picture of
    // 16 MB sent to the graphics card in one step, 50 to 480 ms of standstill in the test drives. The fronts
    // themselves are as sharp as before: a wall too big for a page gets a page of its own.)
    // (and of 512 on the extra low setup: a page goes to the graphics card in one step, and an old computer
    // took 50 to 80 ms over one of 1024)
    // (and half as high since 22 Nov 2026: with four streets of new fronts on the lap, a lap sent a quarter
    // more picture to the graphics card than the day before, a megapixel at a time, and Martin's MacBook
    // Pro, smooth until then, had the faintest of hitches coming down Vanemuise. Half a megapixel a step.)
    const atlas = createAtlas(paintScale() < 0.5 ? 512 : 1024, 512, true);
    const done = [];
    let inked = 0;                      // pixels painted since the canvas was last made to paint
    const h = (x, z) => world.heightAt(x, z);
    for (const H of houses) {
      const r2 = (H.r || 16) ** 2;
      let planes;
      yield* wallIndexSteps(world, H.sec);
      try { planes = wallPlanes(world, H.sec, H.base, (x, z, top) => (x - H.at[0]) ** 2 + (z - H.at[1]) ** 2 < r2 && (!H.pick || H.pick(x, z, top))); } catch { continue; }      // (its square of the map was unloaded while this waited)
      if (work.late(3)) yield;            // (finding a big house's walls is a step's worth by itself on a slow machine)
      if (debug) console.log('house', H.name || H.base, planes.map((w) => `${w.mid[0].toFixed(1)},${w.mid[1].toFixed(1)} L${w.len.toFixed(1)} n${w.nx.toFixed(2)},${w.nz.toFixed(2)}`).join(' | '));
      for (const W of planes) {
        let s0 = performance.now();
        const over = (H.walls || []).find((o) => Math.hypot(o.near[0] - W.mid[0], o.near[1] - W.mid[1]) < (o.within || 2.5)) || {};
        if (over.skip === true || (typeof over.skip === 'function' && over.skip(W))) continue;      // (a function: which of the walls it reaches to leave as they are)
        const spec = { ...H.spec, ...(over.spec || {}) };
        // the ground along the wall's foot; the house's ground line is its highest point
        let gmax = -1e9, gmin = 1e9;
        for (let k = 0; k <= 4; k++) { const y = h(W.a[0] + W.ux * W.len * k / 4 + W.nx * 0.6, W.a[1] + W.uz * W.len * k / 4 + W.nz * 0.6); if (y > gmax) gmax = y; if (y < gmin) gmin = y; }
        W.yref = over.yref ?? gmax;
        const ylo = Math.max(W.ylo, gmin - 0.6), yhi = W.yhi;
        if (yhi - ylo < 0.6) continue;
        const front = faces(W);
        // (a side nobody has painted by hand, blurred at `far` pixels a metre: the house's own recipe draws it sharp, src/world/tartu/houses.js)
        if (!front && W.len >= 3 && !over.near && !H.glass && ownEaves(W.mid[0], W.mid[1])) continue;
        let q = (front ? (over.ppm || spec.ppm || ppm) : far) * paintScale();
        // (Tallinn's preview: a front painted at 10 pixels a metre is a blur beside the houses round it, src/world/tartu/houses.js)
        if ((TLN_PREVIEW || NEW_PREVIEW) && front && paintScale() === 1) q = Math.max(q, 15);
        // (no wall wider or higher than 900 pixels, on any device since 22 Nov 2026: a 1290 x 436 px front on
        // Vanemuise was 20 ms of painting in one step and more than half a megapixel to the card in another)
        const most = 1024 * 0.88;
        q = Math.min(q, most / W.len, most / (yhi - ylo));
        const pw = Math.max(4, Math.round(W.len * q)), ph = Math.max(4, Math.round((yhi - ylo) * q));
        // (a big wall is a few milliseconds of painting by itself: not on top of a frame's worth of small ones)
        if (pw * ph > 50000) { yield 'frame'; s0 = performance.now(); }
        const rect = atlas.take(pw, ph);
        const pg = atlas.pages[rect.k], c = pg.c;
        c.save();
        c.beginPath(); c.rect(rect.x - 2, rect.y - 2, pw + 4, ph + 4); c.clip();
        const P = painter(c, rect.x, rect.y, W.len, ylo - W.yref, yhi - W.yref, pw / W.len, (front || (TOOME_PREVIEW && over.near)) && !(over.glass ?? H.glass) ? reliefFor(W.a, W.mid, W.b) || bareRelief() : bareRelief());      // (bare: for the rooms behind its windows alone)
        // helpers that know the wall's outline
        const k = (x) => Math.max(0, Math.min(W.top.length - 1, Math.floor(x / W.len * W.top.length)));
        W.topAt = (x) => W.top[k(x)] - W.yref;
        W.botAt = (x) => W.bot[k(x)] - W.yref;
        const sorted = Array.from(W.top).filter((v) => v > -1e8).sort((a, b) => a - b);
        W.eaves = (sorted[Math.floor(sorted.length * 0.12)] ?? yhi) - W.yref;
        W.peak = yhi - W.yref;
        W.foot = Math.min(...Array.from(W.bot)) - W.yref;
        W.front = front;
        c.fillStyle = typeof spec.wall === 'string' ? spec.wall : tone(spec.wall || [200, 200, 200], 1);
        c.fillRect(rect.x - 2, rect.y - 2, pw + 4, ph + 4);
        paintWall(P, W, spec, over, H);
        const bare = P.relief?.bare ? P.relief : null;
        if (bare) P.relief = null;
        if (P.relief) notesWall(P, { eaves: W.eaves, foot: W.foot, deep: TOOME_PREVIEW && W.peak - W.eaves > 1 ? 0 : 0.3 });       // (no eaves run across a gable)
        c.restore();
        openWays(W, P.relief);
        if (TOWN_PREVIEW) noteFront({ a: W.a, ux: W.ux, uz: W.uz, nx: W.nx, nz: W.nz, len: W.len, relief: P.relief, glass: !!(over.glass ?? H.glass) });
        done.push({ W, rect, pw, ph, ylo, yhi, glass: !!(over.glass ?? H.glass), spec, of: H, relief: P.relief, bare, clad: P.clad });
        // (a canvas only really paints when it is first read: without this the whole page was painted at
        // its upload, 50 to 80 ms in one frame. Reading one pixel now and then spreads that over the walls.)
        // (every 60 thousand pixels since 22 Nov 2026, was 150: the reading step paid for the walls before it)
        if (work.live && (inked += pw * ph) > 60000) { inked = 0; c.getImageData(rect.x, rect.y, 1, 1); }      // (nothing on a Paper: src/world/paper.js)
        { const d = performance.now() - s0; log.walls++; log.px += pw * ph; log.ms += d; if (d > log.longest) { log.longest = d; log.at = [Math.round(W.mid[0]), Math.round(W.mid[1]), pw, ph]; } }
        yield;
      }
    }
    // (a page is rarely full, the last one of a place least of all: each is cut down to the rows that were
    // painted, so that a place with a few fronts does not hold a whole 1024 px page, in memory and on the
    // graphics card. The phone's memory through the centre stood at 848 of its 870 MB, 22 Nov.)
    for (const pg of atlas.pages) { cutPage(pg); yield; }
    if (debug) console.log('fronts', label, done.length, 'walls,', atlas.pages.map((q) => q.w + 'x' + q.h).join(' '));
    // (on a computer the pages are packed for the card in a worker while the walls' shapes are made: packfront.js)
    const packs = [];
    for (const pg of atlas.pages) packs.push(yield* packPage(pg.cv));
    // geometry: every wall's own triangles, pushed 7 cm out, one mesh per atlas page
    const OFF = 0.07;
    // (a glass building's walls, `glass` on the house or the wall, are a piece of their own on the same page whose material
    // says so, `userData.glassWin`: src/glass.js takes their cool panes as windows whatever their tone, where a painted
    // curtain wall's pale panes and its frames read as no window at all; Martin, 17 Dec 2026, of Tallinn's centre: "the
    // tall glassy buldings are only somewhat glass")
    for (let pk = 0, pass = 0; pk < atlas.pages.length; pass ? (pk++, pass = 0) : (pass = 1)) {
      const pg = atlas.pages[pk];
      const pos = [], nor = [], uv = [], grain = TOWN_PREVIEW && !pass ? [] : null;
      for (const { W, rect, pw, ph, ylo, yhi, glass, clad, relief, spec } of done) {
        if (rect.k !== pk || glass !== !!pass) continue;
        const pl = relief?.plinth || (W.foot > 1.6 ? -99 : spec.plinth?.h ?? -99);
        for (const tr of W.tris) {
          const ex = tr[1][0] - tr[0][0], ey = tr[1][1] - tr[0][1], ez = tr[1][2] - tr[0][2], fx = tr[2][0] - tr[0][0], fy = tr[2][1] - tr[0][1], fz = tr[2][2] - tr[0][2];
          const cx = ey * fz - ez * fy, cz = ex * fy - ey * fx;
          const order = cx * W.nx + cz * W.nz >= 0 ? [0, 1, 2] : [0, 2, 1];
          for (const i of order) {
            const p = tr[i], sm = p[0] * W.ux + p[2] * W.uz - W.s0;
            pos.push(p[0] + W.nx * OFF, p[1], p[2] + W.nz * OFF);
            nor.push(W.nx, 0, W.nz);
            uv.push((rect.x + sm / W.len * pw) / pg.w, 1 - (rect.y + (yhi - Math.max(ylo, p[1])) / (yhi - ylo) * ph) / pg.h);
            if (grain) pushGrain(grain, clad, sm, Math.max(ylo, p[1]) - W.yref, pl);
          }
        }
      }
      if (!pos.length) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      if (grain) { askWallGrain(); while (!wallGrainReady()) yield 'wait'; g.setAttribute('aWall', new THREE.Float32BufferAttribute(grain, 4)); }
      let tex = pg.tex || null;
      if (!tex) {
        const got = packs[pk];
        while (got.tex === undefined) yield 'wait';
        if ((tex = got.tex)) { got.cv.width = got.cv.height = 0; got.cv = pg.cv = null; } else pg.cv = got.cv;   // (the canvas let go: the card has the packed page)
      }
      const sent = !!pg.tex;
      if (!tex) { tex = new THREE.CanvasTexture(pg.cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; }
      pg.tex = tex;                       // (the page's glass piece shares its picture)
      const m = new THREE.Mesh(g, Object.assign(new THREE.MeshLambertMaterial({ map: tex }), pass ? { userData: { glassWin: true } } : {}));
      if (grain) wallGrain(m.material);
      m.receiveShadow = shadows;
      yield 'frame';
      if (!sent) work.upload(tex);        // the page goes to the graphics card by itself, not with the others in one frame
      group.add(m);
      yield;
    }
    // (their windows' casings, sills and eaves as shapes: Toomemägi's remaster, Pärnu's and Tallinn's, src/world/relief.js)
    const deep = [];
    for (const { W, spec, of, relief: R, bare, ylo } of done) {
      const relief = R || bare;
      if (!relief) continue;
      deep.push({ relief, W, spec, of, ground: h, lay: layOf(W, ylo), x: W.a[0] + W.nx * OFF, z: W.a[1] + W.nz * OFF, y: W.yref, ux: W.ux, uz: W.uz, nx: W.nx, nz: W.nz, len: W.len, line: edgeOf(W.top, W.len).map(([s, y]) => [s, y - W.yref]), out: spec.eaves === false || ownEaves(W.mid[0], W.mid[1]) ? 0 : spec.kind === 'smooth' ? 0.06 : 0.22, trim: css(spec.trim || '#f1ede4'), pipe: W.len > 7 && W.peak - W.eaves < 0.6 && W.foot < 1.6 && spec.kind !== 'smooth' && !ownEaves(W.mid[0], W.mid[1]) });
      if (work.late()) yield;
    }
    if (deep.length) yield* addRelief(group, deep, () => work.late());
  }, label);                            // (a place can give its own name, so that the freeze profile says whose fronts took long)
}

const css = (v, k = 1) => (typeof v === 'string' ? (k === 1 ? v : shade(v, k)) : tone(v, k));

// The standard house wall: plinth, cladding, trim, rows of windows fitted to the wall's length and outline,
// doors, a window in the gable. over.draw(P, W) paints extras on top; over.only(P, W) replaces everything.
export function paintWall(P, W, spec, over = {}, H = {}) {
  const len = W.len, seed = Math.round(Math.abs(W.mid[0] * 7.3 + W.mid[1] * 3.1)) % 997 + 1, r = rnd(seed);
  if (over.only) { over.only(P, W, spec); return; }
  const wall = spec.wall || [200, 200, 200], trim = spec.trim || '#f1ede4';
  const pl = spec.plinth || { h: 0.6, type: 'plaster', col: '#9a989e' };
  const raised = W.foot > 1.6;                          // a wall that starts above a roof: no plinth, no door
  const top = P.y1, low = P.y0;
  // cladding
  if (spec.kind === 'brick') P.brick(0, low, len, top, wall, seed);
  else if (spec.kind === 'smooth') P.r(0, low, len, top, css(wall));          // fresh render: one fill (the plaster's hundreds of blotches made a 60 m wall one long painting step)
  else if (spec.kind === 'stone') P.rubble(0, low, len, top, seed);
  else if (spec.kind === 'plaster') {
    P.r(0, low, len, top, css(wall));
    for (let k = 0; k < len * (top - low) * 0.5; k++) { P.c.fillStyle = `rgba(${r() < 0.5 ? '255,250,240' : '90,80,80'},${0.03 + r() * 0.04})`; const x = r() * len, y = low + r() * (top - low); P.r(x, y, x + 0.4 + r() * 1.5, y + 0.2 + r() * 0.8, P.c.fillStyle); }
  } else P.boards(0, low, len, top, wall, spec.pitch || 0.15, !!spec.upright);
  if (spec.upper && !raised) {                           // a different cladding above a height
    const u = spec.upper;
    if (u.kind === 'plaster') P.r(0, u.from, len, top, css(u.wall)); else P.boards(0, u.from, len, top, u.wall, u.pitch || spec.pitch || 0.15, !!u.upright);
  }
  if (spec.weather) P.weather(0, low, len, top, spec.weather, seed);
  if (!raised) {
    // plinth
    if (pl.type === 'rubble') P.rubble(0, low, len, pl.h, seed + 3); else if (pl.type === 'brick') P.brick(0, low, len, pl.h, pl.col || [170, 96, 80], seed + 3); else P.r(0, low, len, pl.h, css(pl.col || '#9a989e'));
    if (pl.band) P.r(0, pl.h, len, pl.h + (pl.bandH || 0.14), css(pl.band));
    if (pl.vents) for (let x = 1.2 + r() * 1.5; x < len - 1.2; x += pl.vents) P.r(x, Math.max(0.12, pl.h - 0.5), x + 0.55, Math.max(0.3, pl.h - 0.18), '#2e2c33');
  }
  for (const y of spec.belts || []) if (y < W.eaves - 0.2 && y > W.foot) { P.r(0, y, len, y + 0.14, css(trim)); if (P.relief && !P.relief.belts.some((b) => b.y0 === y)) P.relief.belts.push({ y0: y, y1: y + 0.14, col: css(trim) }); }
  if (spec.corners !== false && spec.kind !== 'brick' && spec.kind !== 'stone') {
    const cw = spec.corners || 0.14, y0 = raised ? low : pl.h;
    P.r(0, y0, cw, top, css(trim)); P.r(len - cw, y0, len, top, css(trim));
  }
  // doors first, windows keep clear of them
  const doors = (over.doors || []).map((d) => ({ w: 1.0, h: 2.15, col: spec.door || '#6a4a3c', ...d, x: d.x < 0 ? len + d.x : d.x }));
  // windows
  const wn = { w: 1.0, pitch: 2.4, T: true, surround: 0.1, sc: trim, frame: '#f4f1ea', glass: '#56647c', ...(spec.win || {}), ...(over.win || {}) };
  let floors = over.floors || spec.floors;
  if (!floors) {                                         // storeys fitted between the plinth and the eaves
    const y0 = raised ? W.foot : pl.h, room = W.eaves - y0 - 0.25, st = spec.storey || 3.0;
    const nf = Math.max(1, Math.min(spec.maxFloors || 4, Math.round(room / st))), sh = room / nf, wh = Math.min(spec.winH || 1.55, sh - 1.15);
    floors = wh < 0.5 ? [] : Array.from({ length: nf }, (_, k) => ({ sill: y0 + k * sh + Math.max(0.55, (sh - wh) * 0.52), h: wh }));
  }
  const n = over.n ?? Math.max(1, Math.round((len - 0.6) / wn.pitch));
  const xs = over.xs ? over.xs.map((x) => (x < 0 ? len + x : x)) : Array.from({ length: n }, (_, k) => (k + 0.5) * len / n);
  const { w: ww, pitch: _p, ...wopt } = wn;
  const blind = over.blind || [];
  floors.forEach((f, fi) => {
    if (len < ww + 0.7) return;
    const fxs = f.xs ? f.xs.map((x) => (x < 0 ? len + x : x)) : xs, fw = f.w || ww;
    fxs.forEach((x, xi) => {
      const y0 = f.sill, y1 = f.sill + f.h;
      if (Math.min(W.topAt(x - fw / 2), W.topAt(x + fw / 2), W.topAt(x)) < y1 + 0.3) return;      // under the roof slope
      if (Math.max(W.botAt(x - fw / 2), W.botAt(x + fw / 2)) > y0 - 0.25) return;                  // the wall starts higher here
      if (fi === 0 && doors.some((d) => Math.abs(d.x - x) < (d.w + fw) / 2 + 0.3)) return;
      if (blind.some(([bf, bx]) => bf === fi && bx === xi)) {                                         // boarded up
        P.r(x - fw / 2 - 0.08, y0 - 0.08, x + fw / 2 + 0.08, y1 + 0.08, css(trim)); P.boards(x - fw / 2, y0, x + fw / 2, y1, typeof wall === 'string' ? hexRgb(wall) : wall.map((v) => v * 0.9), 0.15, true);
        return;
      }
      const lit = W.front && r() < (spec.lit ?? 0.16);
      P.win(x - fw / 2, y0, x + fw / 2, y1, { ...wopt, ...(f.win || {}), lit });
      if (f.shutters || (fi === 0 && spec.shutters)) { const sc = css(f.shutters || spec.shutters); for (const d of [-1, 1]) { const xa = x + d * (fw / 2 + 0.12), xb = xa + d * fw * 0.48; P.r(Math.min(xa, xb), y0, Math.max(xa, xb), y1, sc); P.r(Math.min(xa, xb) + 0.05, y0 + 0.08, Math.max(xa, xb) - 0.05, y1 - 0.08, shade(sc.startsWith('#') ? sc : '#b0a080', 0.9)); } }
    });
  });
  // the gable: a window (or two) under the ridge
  const at = spec.attic === undefined ? { w: 0.8, h: 1.0 } : spec.attic;
  const lastTop = floors.length ? floors[floors.length - 1].sill + floors[floors.length - 1].h : 0;
  if (at && !over.noAttic && W.peak - W.eaves > 2.0 && len > 3) {
    let pk = 0; for (let k = 0; k < W.top.length; k++) if (W.top[k] > W.top[pk]) pk = k;
    const x = (pk + 0.5) * len / W.top.length, y0 = Math.max(W.eaves + 0.25, lastTop + 0.9);
    if (x > 1.2 && x < len - 1.2 && W.topAt(x - at.w / 2 - 0.3) > y0 + at.h + 0.3 && W.topAt(x + at.w / 2 + 0.3) > y0 + at.h + 0.3) {
      if (at.round) { P.arc(x, y0 + at.h / 2, at.h / 2 + 0.08, css(trim)); P.arc(x, y0 + at.h / 2, at.h / 2 - 0.04, '#56647c'); }
      else P.win(x - at.w / 2, y0, x + at.w / 2, y0 + at.h, { ...wopt, T: false, bars: at.bars ?? 1, rails: 0 });
    }
  }
  if (spec.eaves !== false && W.peak - W.eaves < 0.6) P.r(0, top - (spec.eaves || 0.22), len, top, css(trim));
  for (const d of doors) {
    if (raised) break;
    P.door(d.x - d.w / 2, d.x + d.w / 2, d.h, d.col, { frame: css(d.frame || trim), light: d.light ?? 0.35, panels: d.panels ?? 2 });
    if (d.canopy) { P.poly([[d.x - d.w / 2 - 0.5, d.h + 0.35], [d.x + d.w / 2 + 0.5, d.h + 0.35], [d.x + d.w / 2 + 0.3, d.h + 0.6], [d.x - d.w / 2 - 0.3, d.h + 0.6]], css(d.canopy)); }
    if (d.steps) for (let k = 0; k < d.steps; k++) P.r(d.x - d.w / 2 - 0.3 + k * 0.05, low, d.x + d.w / 2 + 0.3 - k * 0.05, 0.02 - (d.steps - 1 - k) * 0.17, '#a39c98');
  }
  if (over.draw) over.draw(P, W, spec);
}

// A picture of its own (not in an atlas), drawn in metres: for fences, walls and signs
export function paintTexture(wm, y0, y1, ppm, draw, { repeat = false, alpha = false } = {}) {
  ppm *= paintScale();
  const cv = document.createElement('canvas');
  cv.width = Math.max(4, Math.round(wm * ppm)); cv.height = Math.max(4, Math.round((y1 - y0) * ppm));
  const c = cv.getContext('2d');
  if (alpha) c.clearRect(0, 0, cv.width, cv.height);
  draw(painter(c, 0, 0, wm, y0, y1, ppm));
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repeat) t.wrapS = THREE.RepeatWrapping;
  return t;
}
