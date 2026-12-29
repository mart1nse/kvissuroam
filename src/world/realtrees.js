// Realistic trees: a bark-textured stem with real limbs, a crown of leaf-twig cards you can see
// through, and a flat picture of the same tree for the distance. Everything (bark, twigs, the
// distant picture) is drawn here at start-up, so there is nothing to download.
//
// A species is built once as a unit tree (height 1, crown diameter 1) like the simple trees in
// scenery.js, so the same per-tree instance matrices place both.
import * as THREE from 'three';
import { cardOnlyData } from './cardonly.js';
import { LEAN, TALLINN, RAPLA, RICH_LOOK, RICH_TOWN } from '../city.js';
import { bakeImpostor, clearFill, impostorGeometry, impostorMaterial } from './impostor.js';
import { DIS_VERT, DIS_FRAG_NEAR, DIS_FRAG_FAR, dis3, FAR3_M } from './treefade.js';
export { DISSOLVE_OUT } from './treefade.js';

const AW = 1024, AH = 512;          // a species' atlas: four foliage cards (2 x 2, 256 px), stem bark, limb bark
const BARK = 544, DARK = 800;      // bark columns start clear of the leaf cells, so no bark creeps onto a card's edge
const LOD = 150;                    // m: cards nearer than this, the flat picture beyond
// How finely a species' two pictures are made: 1, or a half on an older iPhone and other phones short of memory (`px` of
// createRealTrees; 24 Dec 2026, Martin: "review the start as well, the chrome crashe issues on iPhone 13"). The six species' leaves
// and flat trees were 28 MB on such a phone's card, the most of any pictures there; 7 at half. A card of leaves is some 3 m wide:
// 10 m off that is 60 to 150 of its screen's pixels, a cell of 128 here. The same strokes on a smaller canvas, so what it shows
// is the full picture's own first smaller copy, which is what the phone read at nearly every distance.
let PX = 1;

function rng(seed) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

// ---------------------------------------------------------------- textures
function birchLeaf(g, x, y, ang, size, hue, light, sat) {
  g.save();
  g.translate(x, y); g.rotate(ang);
  const w = size * 0.42;
  // triangular-ovate blade with a drawn-out tip, stalk at the origin
  g.beginPath();
  g.moveTo(0, size * 0.12);
  g.bezierCurveTo(w * 1.25, size * 0.16, w * 1.05, size * 0.62, 0, size);
  g.bezierCurveTo(-w * 1.05, size * 0.62, -w * 1.25, size * 0.16, 0, size * 0.12);
  const grad = g.createLinearGradient(-w, 0, w, 0);
  grad.addColorStop(0, `hsl(${hue},${sat}%,${light - 5}%)`);
  grad.addColorStop(0.5, `hsl(${hue + 4},${sat}%,${light + 3}%)`);
  grad.addColorStop(1, `hsl(${hue - 3},${sat - 4}%,${light - 2}%)`);
  g.fillStyle = grad;
  g.fill();
  g.strokeStyle = `hsla(${hue + 12},${sat - 10}%,${light + 16}%,0.55)`;
  g.lineWidth = 0.7;
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, size * 0.9); g.stroke();
  g.restore();
}

// Cells 0 and 1: a hanging spray of birch twigs, thin dark shoots falling from the top edge.
// Cells 2 and 3: a clump of foliage, the body of the crown.
function birchTwig(g, ox, oy, variant) {
  const r = rng(977 + variant * 7919);
  const leaves = [];
  g.lineCap = 'round';
  const shoot = (x0, y0, x1, y1, bend, every, both) => {
    const c1x = x0 + (x1 - x0) * 0.7 + bend, c1y = y0 + (y1 - y0) * 0.12, c2x = x1 + bend * 0.4, c2y = y0 + (y1 - y0) * 0.6;
    g.strokeStyle = `hsl(${12 + r() * 14},20%,${13 + r() * 7}%)`;
    g.lineWidth = 1.3;
    g.beginPath(); g.moveTo(ox + x0, oy + y0); g.bezierCurveTo(ox + c1x, oy + c1y, ox + c2x, oy + c2y, ox + x1, oy + y1); g.stroke();
    const n = Math.floor(Math.hypot(x1 - x0, y1 - y0) / every);
    for (let i = 1; i <= n; i++) {
      const t = i / n, u = 1 - t;
      const px = u * u * u * x0 + 3 * u * u * t * c1x + 3 * u * t * t * c2x + t * t * t * x1;
      const py = u * u * u * y0 + 3 * u * u * t * c1y + 3 * u * t * t * c2y + t * t * t * y1;
      const side = i % 2 ? 1 : -1;
      // leaves hang, fanned to either side of the shoot
      leaves.push([px + side * (1 + r() * 4), py + r() * 3, side * -(0.2 + r() * 0.8) + (r() - 0.5) * 0.3, 9 + r() * 5, r()]);
      if (r() < both) leaves.push([px - side * (2 + r() * 5), py + 2 + r() * 4, side * (0.2 + r() * 0.9), 8 + r() * 5, r()]);
    }
  };
  if (variant < 2) {
    const shoots = 9 + variant * 2;
    for (let k = 0; k < shoots; k++) {
      const x0 = 128 + (r() - 0.5) * 110, x1 = Math.max(20, Math.min(236, x0 + (k / (shoots - 1) - 0.5) * 130 + (r() - 0.5) * 40));
      shoot(x0, 10 + r() * 14, x1, 130 + r() * 108, (r() - 0.5) * 30, 5, 0.6);
    }
  } else {
    // twigs fanning from the middle, hanging more the further out they get
    for (let k = 0; k < 26; k++) {
      const a = r() * 6.283, d0 = r() * 30, d1 = 50 + r() * 58;
      const x0 = 128 + Math.cos(a) * d0, y0 = 112 + Math.sin(a) * d0 * 0.8;
      shoot(x0, y0, 128 + Math.cos(a) * d1, 112 + Math.sin(a) * d1 * 0.8 + 16 + r() * 22, (r() - 0.5) * 24, 4.5, 0.75);
    }
    // and loose leaves to close the middle
    for (let i = 0; i < 150; i++) {
      const a = r() * 6.283, d = Math.sqrt(r()) * 78;
      leaves.push([128 + Math.cos(a) * d, 112 + Math.sin(a) * d * 0.85, (r() - 0.5) * 2.4, 8 + r() * 5, r() * 0.7]);
    }
  }
  // back to front: darker leaves first, so the foliage has depth
  leaves.sort((a, b) => a[4] - b[4]);
  for (const [x, y, a, s, d] of leaves) {
    if (x < 18 || x > 238 || y < 14 || y > 238 - s) continue;
    const turned = r() < 0.025;
    birchLeaf(g, ox + x, oy + y, a, s, turned ? 64 + r() * 10 : 76 + r() * 24, 19 + d * 23 + (turned ? 5 : 0), turned ? 46 : 30 + r() * 16);
  }
}

// ---- the other species: one leaf, a clump of them, a conifer bough, furrowed bark
function leafShape(g, shape, x, y, ang, size, hue, light, sat) {
  if (shape === 'birch') return birchLeaf(g, x, y, ang, size, hue, light, sat);
  g.save();
  g.translate(x, y); g.rotate(ang);
  g.beginPath();
  let w;
  if (shape === 'lime') {
    // a lopsided heart with a short point
    w = size * 0.56;
    g.moveTo(0, size * 0.1);
    g.bezierCurveTo(w * 1.5, -size * 0.12, w * 1.35, size * 0.72, 0, size);
    g.bezierCurveTo(-w * 1.25, size * 0.7, -w * 1.5, -size * 0.08, 0, size * 0.1);
  } else if (shape === 'poplar') {
    // a broad triangle on a long stalk
    w = size * 0.5;
    g.moveTo(0, size * 0.2);
    g.bezierCurveTo(w * 1.6, size * 0.18, w * 0.8, size * 0.6, 0, size);
    g.bezierCurveTo(-w * 0.8, size * 0.6, -w * 1.6, size * 0.18, 0, size * 0.2);
  } else {
    // oak: long, widest beyond the middle, with a wavy lobed edge
    w = size * 0.36;
    const edge = (t, side) => [side * w * (0.35 + 1.1 * Math.sin(Math.PI * Math.pow(t, 1.3))) * (1 + 0.38 * Math.sin(t * 19)), size * (0.08 + 0.92 * t)];
    g.moveTo(0, size * 0.08);
    for (let i = 1; i <= 12; i++) g.lineTo(...edge(i / 12, 1));
    for (let i = 12; i >= 0; i--) g.lineTo(...edge(i / 12, -1));
  }
  const grad = g.createLinearGradient(-w, 0, w, 0);
  grad.addColorStop(0, `hsl(${hue},${sat}%,${light - 5}%)`);
  grad.addColorStop(0.5, `hsl(${hue + 4},${sat}%,${light + 3}%)`);
  grad.addColorStop(1, `hsl(${hue - 3},${sat - 4}%,${light - 2}%)`);
  g.fillStyle = grad;
  g.fill();
  g.strokeStyle = `hsla(${hue + 12},${sat - 10}%,${light + 16}%,0.5)`;
  g.lineWidth = 0.7;
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, size * 0.9); g.stroke();
  g.restore();
}

// A clump of broad leaves in a 256 px cell: twigs fanning from the middle, leaves along them and
// loose ones between. o: { shape, size [from, span], hue [from, span], light [from, span], sat [from, span], twigs, loose }
function leafClump(g, ox, oy, variant, o) {
  const r = rng(o.seed + variant * 7919);
  const leaves = [];
  g.lineCap = 'round';
  const rx = variant < 2 ? 96 : 104, ry = variant < 2 ? 92 : 80;      // two rounder cells, two flatter
  for (let k = 0; k < o.twigs; k++) {
    const a = r() * 6.283, d0 = r() * 26, d1 = 44 + r() * 54;
    const x0 = 128 + Math.cos(a) * d0, y0 = 124 + Math.sin(a) * d0 * 0.8;
    const x1 = 128 + Math.cos(a) * d1 * (rx / 98), y1 = 124 + Math.sin(a) * d1 * (ry / 98) + 6 + r() * 12;
    g.strokeStyle = `hsl(${18 + r() * 14},20%,${13 + r() * 7}%)`;
    g.lineWidth = 1.5;
    g.beginPath(); g.moveTo(ox + x0, oy + y0); g.quadraticCurveTo(ox + (x0 + x1) / 2 + (r() - 0.5) * 20, oy + (y0 + y1) / 2 - 6, ox + x1, oy + y1); g.stroke();
    const n = Math.floor(Math.hypot(x1 - x0, y1 - y0) / (o.size[0] * 0.5));
    for (let i = 1; i <= n; i++) {
      const t = i / n, side = i % 2 ? 1 : -1;
      // leaves lean out from the twig and droop a little
      leaves.push([x0 + (x1 - x0) * t + side * (1 + r() * 4), y0 + (y1 - y0) * t + r() * 3, a - 1.571 + side * (0.5 + r() * 0.7), o.size[0] + r() * o.size[1], r()]);
    }
  }
  for (let i = 0; i < o.loose; i++) {
    const a = r() * 6.283, d = Math.sqrt(r());
    leaves.push([128 + Math.cos(a) * d * rx * 0.86, 124 + Math.sin(a) * d * ry * 0.86, (r() - 0.5) * 2.6, o.size[0] + r() * o.size[1], r() * 0.75]);
  }
  leaves.sort((a, b) => a[4] - b[4]);
  for (const [x, y, a, sz, d] of leaves) {
    if (x < 18 + sz * 0.6 || x > 238 - sz * 0.6 || y < 14 + sz * 0.6 || y > 238 - sz) continue;
    leafShape(g, o.shape, ox + x, oy + y, a, sz, o.hue[0] + r() * o.hue[1], o.light[0] + d * o.light[1], o.sat[0] + r() * o.sat[1]);
  }
}

// A spruce bough seen flat: a spine from the top edge with side shoots swept back towards the tip,
// every shoot thick with short needles.
function spruceBough(g, ox, oy, variant) {
  const r = rng(555 + variant * 104729);
  g.lineCap = 'round';
  const drift = (r() - 0.5) * 30, tip = 232;
  const spine = (t) => [128 + drift * t * t, 14 + (tip - 14) * t];
  const shoots = [];
  for (let y = 20; y < tip - 8; y += 6.5) {
    const t = (y - 14) / (tip - 14), side = shoots.length % 2 ? 1 : -1;
    // widest a little over half way down, closing to a point
    const len = (16 + 88 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.7)), 0.8)) * (0.8 + r() * 0.35) * (variant < 2 ? 1 : 0.86);
    shoots.push([t, side, len, 0.75 + r() * 0.35, r()]);
  }
  // back shoots first
  shoots.sort((a, b) => a[4] - b[4]);
  for (const [t, side, len, sweep, d] of shoots) {
    const [sx, sy] = spine(t);
    const ang = side * (1.571 - sweep);                 // from straight down
    const ex = sx + Math.sin(ang) * len, ey = Math.min(240, sy + Math.cos(ang) * len);
    const lightness = 13 + d * 17;
    g.strokeStyle = `hsl(${24 + r() * 10},22%,${12 + r() * 6}%)`;
    g.lineWidth = 1.4;
    g.beginPath(); g.moveTo(ox + sx, oy + sy); g.lineTo(ox + ex, oy + ey); g.stroke();
    const n = Math.floor(len / 1.7);
    g.lineWidth = 1.25;
    for (let i = 2; i <= n; i++) {
      const u = i / n, px = sx + (ex - sx) * u, py = sy + (ey - sy) * u;
      if (px < 18 || px > 238) break;
      for (const ns of [-1, 1]) {
        const na = ang + ns * (0.9 + r() * 0.5), nl = 4.5 + r() * 3;
        g.strokeStyle = `hsl(${106 + r() * 30},${26 + r() * 14}%,${lightness + r() * 9 + (u > 0.82 ? 7 : 0)}%)`;    // paler new growth at the tips
        g.beginPath(); g.moveTo(ox + px, oy + py); g.lineTo(ox + px + Math.sin(na) * nl, oy + Math.min(242, py + Math.cos(na) * nl)); g.stroke();
      }
    }
  }
  g.strokeStyle = 'hsl(22,24%,15%)';
  g.lineWidth = 2.4;
  g.beginPath(); g.moveTo(ox + 128, oy + 14);
  for (let t = 0.1; t <= 1.001; t += 0.1) g.lineTo(ox + spine(t)[0], oy + spine(t)[1]);
  g.stroke();
}

// The spruce at the kart track's wood (RICH): the bough above is a feather of long needles in a herringbone. A
// spruce's bough carries twigs that hang from it like a curtain, each forking once more, thick with needles of two or
// three pixels: dark in the body, paler at the ends, ragged along its sides with air between the hanging twigs.
function spruceSpray(g, ox, oy, variant) {
  const r = rng(577 + variant * 104729);
  g.lineCap = 'round';
  const drift = (r() - 0.5) * 34, tip = 226;
  const spine = (t) => [128 + drift * t * t, 14 + (tip - 14) * t];
  const twigs = [];
  const hang = (x0, y0, ang, len, d, depth) => {
    const x1 = x0 + Math.sin(ang) * len, y1 = Math.min(238, y0 + Math.cos(ang) * len);
    twigs.push([x0, y0, x1, y1, d, depth]);
    if (depth < 1 && len > 22) {
      const n = 2 + Math.floor(len / 30);
      for (let i = 0; i < n; i++) {
        const u = 0.25 + 0.6 * (i + r() * 0.6) / n, s = i % 2 ? 1 : -1;
        hang(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, ang * 0.5 + s * (0.35 + r() * 0.3), len * (0.3 + r() * 0.22), d * 0.8 + r() * 0.2, depth + 1);
      }
    }
  };
  let k = 0;
  for (let y = 18; y < tip - 10; y += 7.5) {
    const t = (y - 14) / (tip - 14), side = k++ % 2 ? 1 : -1;
    if (r() < 0.12) continue;                                                       // a gap in the curtain
    const len = (18 + 84 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.7)), 0.8)) * (0.6 + r() * 0.6) * (variant < 2 ? 1 : 0.86);
    const [sx, sy] = spine(t);
    hang(sx, sy, side * (0.55 + r() * 0.4), len, r(), 0);
  }
  twigs.sort((a, b) => a[4] - b[4]);
  for (const [x0, y0, x1, y1, d, depth] of twigs) {
    const len = Math.hypot(x1 - x0, y1 - y0), ang = Math.atan2(x1 - x0, y1 - y0);
    // the twig's dark body keeps its cover from far away
    g.strokeStyle = `hsl(${118 + r() * 14},28%,${10 + d * 7}%)`;
    g.lineWidth = depth ? 3 : 4;
    g.beginPath(); g.moveTo(ox + x0, oy + y0); g.lineTo(ox + x1, oy + y1); g.stroke();
    g.lineWidth = 1;
    const n = Math.floor(len / 1.1);
    for (let i = 1; i <= n; i++) {
      const u = i / n, px = x0 + (x1 - x0) * u, py = y0 + (y1 - y0) * u;
      if (px < 20 || px > 236) continue;
      const na = ang + (i % 2 ? 1 : -1) * (0.5 + r() * 0.9), nl = 2.6 + r() * 2.6;
      g.strokeStyle = `hsl(${108 + r() * 30},${24 + r() * 16}%,${17 + d * 18 + r() * 10 + (u > 0.8 ? 9 : 0)}%)`;
      g.beginPath(); g.moveTo(ox + px, oy + py); g.lineTo(ox + px + Math.sin(na) * nl, oy + Math.min(242, py + Math.cos(na) * nl)); g.stroke();
    }
  }
  g.strokeStyle = 'hsl(22,24%,14%)';
  g.lineWidth = 2.2;
  g.beginPath(); g.moveTo(ox + 128, oy + 14);
  for (let t = 0.1; t <= 0.9; t += 0.1) g.lineTo(ox + spine(t)[0], oy + spine(t)[1]);
  g.stroke();
}

// Pine: bursts of long paired needles at the twig ends, more of them pointing up than down.
function pineTufts(g, ox, oy, variant) {
  const r = rng(808 + variant * 15485863);
  g.lineCap = 'round';
  const tufts = [];
  for (let k = 0; k < 16; k++) {
    const a = r() * 6.283, d0 = r() * 24, d1 = 34 + r() * 50;
    const x0 = 128 + Math.cos(a) * d0, y0 = 132 + Math.sin(a) * d0 * 0.7;
    const x1 = 128 + Math.cos(a) * d1, y1 = 132 + Math.sin(a) * d1 * 0.72 - 8;
    g.strokeStyle = `hsl(${20 + r() * 12},38%,${22 + r() * 10}%)`;
    g.lineWidth = 2;
    g.beginPath(); g.moveTo(ox + x0, oy + y0); g.quadraticCurveTo(ox + (x0 + x1) / 2, oy + (y0 + y1) / 2 - 8, ox + x1, oy + y1); g.stroke();
    tufts.push([x1, y1, a, r()], [(x0 + x1) / 2, (y0 + y1) / 2 - 4, a, r() * 0.6]);
  }
  tufts.sort((a, b) => a[3] - b[3]);
  g.lineWidth = 1.15;
  for (const [x, y, a, d] of tufts) {
    for (let i = 0; i < 46; i++) {
      // round the twig's own direction, tipped skywards
      const na = a + (r() - 0.5) * 3.6, len = 15 + r() * 13;
      const ex = x + Math.cos(na) * len, ey = y + Math.sin(na) * len * 0.9 - 5;
      if (ex < 18 || ex > 238 || ey < 14 || ey > 238) continue;
      g.strokeStyle = `hsl(${100 + r() * 36},${20 + r() * 16}%,${17 + d * 17 + r() * 10}%)`;
      g.beginPath(); g.moveTo(ox + x, oy + y); g.lineTo(ox + ex, oy + ey); g.stroke();
    }
  }
}

// The pine as it is at the kart track's wood (RICH): on a card of 3 m a needle of 6 cm is five pixels, not twenty,
// so the tufts above read as big leaves. Here a bough forks twice and carries many small round bursts of short
// needles, dark underneath and pale on top, with air between the bursts.
function pineBough(g, ox, oy, variant) {
  const r = rng(909 + variant * 15485863);
  g.lineCap = 'round';
  const bursts = [];
  const twig = (x0, y0, a, len, w, depth) => {
    const x1 = x0 + Math.cos(a) * len, y1 = y0 + Math.sin(a) * len * 0.8 - len * 0.12;
    g.strokeStyle = `hsl(${18 + r() * 12},34%,${17 + r() * 9}%)`;
    g.lineWidth = w;
    g.beginPath(); g.moveTo(ox + x0, oy + y0); g.quadraticCurveTo(ox + (x0 + x1) / 2, oy + (y0 + y1) / 2 - len * 0.1, ox + x1, oy + y1); g.stroke();
    if (depth < 2) {
      const n = depth ? 2 : 3;
      for (let i = 0; i < n; i++) twig(x0 + (x1 - x0) * (0.45 + 0.5 * i / n), y0 + (y1 - y0) * (0.45 + 0.5 * i / n), a + (r() - 0.5) * 1.9, len * (0.45 + r() * 0.25), Math.max(1, w * 0.6), depth + 1);
    }
    if (depth) {
      bursts.push([x1, y1, r()]);
      if (r() < 0.7) bursts.push([(x0 + x1) / 2 + (r() - 0.5) * 6, (y0 + y1) / 2 - 3 + (r() - 0.5) * 6, r() * 0.7]);
    }
  };
  const n0 = 6 + (variant & 1);
  for (let k = 0; k < n0; k++) twig(128 + (r() - 0.5) * 16, 136 + (r() - 0.5) * 12, k * 6.283 / n0 + r() * 0.7, 40 + r() * 30, 2.6, 0);
  bursts.sort((a, b) => a[2] - b[2]);
  for (const [x, y, d] of bursts) {
    const R = 9 + r() * 5;
    if (x < 18 + R || x > 238 - R || y < 14 + R || y > 238 - R) continue;
    // the burst's dark body, so it keeps its cover from far away
    g.fillStyle = `hsl(${118 + r() * 16},26%,${9 + d * 6}%)`;
    g.beginPath(); g.ellipse(ox + x, oy + y, R * 0.62, R * 0.5, 0, 0, 6.283); g.fill();
    g.lineWidth = 1;
    for (let i = 0; i < 64; i++) {
      const na = r() * 6.283, len = R * (0.55 + r() * 0.5), upw = -Math.sin(na);       // 1 for a needle pointing up
      const ex = x + Math.cos(na) * len, ey = y + Math.sin(na) * len * 0.85 - 2;
      g.strokeStyle = `hsl(${96 + r() * 34},${22 + r() * 16}%,${15 + d * 12 + 9 * Math.max(0, upw) + r() * 9}%)`;
      g.beginPath(); g.moveTo(ox + x + (r() - 0.5) * 3, oy + y + (r() - 0.5) * 3); g.lineTo(ox + ex, oy + ey); g.stroke();
    }
  }
}

// Furrowed bark: long dark cracks and paler ridges on a base colour; plates adds the cross
// cracks of pine and spruce.
function furrowBark(g, x0, w, h, seed, base, dark, pale, plates = 0) {
  const r = rng(seed);
  g.save();
  g.beginPath(); g.rect(x0, 0, w, h); g.clip();
  g.fillStyle = base;
  g.fillRect(x0, 0, w, h);
  for (let i = 0; i < 1100; i++) {
    const x = x0 + r() * w, y = r() * h, len = 14 + r() * 70, crack = r() < 0.55;
    g.strokeStyle = crack ? `rgba(${dark},${0.25 + r() * 0.45})` : `rgba(${pale},${0.1 + r() * 0.22})`;
    g.lineWidth = crack ? 1 + r() * 3 : 1.5 + r() * 4;
    g.beginPath(); g.moveTo(x, y - len / 2); g.quadraticCurveTo(x + (r() - 0.5) * 9, y, x + (r() - 0.5) * 6, y + len / 2); g.stroke();
  }
  for (let i = 0; i < plates; i++) {
    const x = x0 + r() * w, y = r() * h, len = 10 + r() * 34;
    g.strokeStyle = `rgba(${dark},${0.3 + r() * 0.4})`;
    g.lineWidth = 1 + r() * 2;
    g.beginPath(); g.moveTo(x - len / 2, y); g.quadraticCurveTo(x, y + (r() - 0.5) * 8, x + len / 2, y + (r() - 0.5) * 5); g.stroke();
  }
  g.restore();
}

function birchBark(g, x0, w, h) {
  const r = rng(4242);
  g.fillStyle = '#e4e1d8';
  g.fillRect(x0, 0, w, h);
  // soft vertical tone, cream and grey blotches
  for (let i = 0; i < 260; i++) {
    const x = x0 + r() * w, y = r() * h, bw = 6 + r() * 34, bh = 14 + r() * 70;
    g.fillStyle = r() < 0.5 ? `rgba(246,243,234,${0.1 + r() * 0.25})` : `rgba(${150 + r() * 40},${146 + r() * 36},${138 + r() * 30},${0.05 + r() * 0.16})`;
    g.beginPath(); g.ellipse(x, y, bw, bh, 0, 0, 6.283); g.fill();
  }
  // lenticels: the short dark dashes that run round a birch stem
  for (let i = 0; i < 520; i++) {
    const x = x0 + r() * w, y = r() * h, len = 4 + r() * r() * 46;
    g.strokeStyle = `rgba(${40 + r() * 30},${36 + r() * 26},${34 + r() * 22},${0.35 + r() * 0.5})`;
    g.lineWidth = 0.8 + r() * 1.6;
    g.beginPath(); g.moveTo(x - len / 2, y); g.quadraticCurveTo(x, y + (r() - 0.5) * 3, x + len / 2, y + (r() - 0.5) * 2); g.stroke();
  }
  // black scars where limbs were: a blot with whiskers to both sides
  for (let i = 0; i < 9; i++) {
    const x = x0 + 20 + r() * (w - 40), y = 20 + r() * (h - 40), s = 8 + r() * 14;
    g.fillStyle = `rgba(22,20,20,${0.8 + r() * 0.2})`;
    g.beginPath();
    g.moveTo(x - s * 2.4, y + s * 0.5); g.quadraticCurveTo(x - s * 0.6, y - s * 0.2, x, y - s * 0.9);
    g.quadraticCurveTo(x + s * 0.6, y - s * 0.2, x + s * 2.4, y + s * 0.5);
    g.quadraticCurveTo(x, y + s * 0.5, x - s * 2.4, y + s * 0.5);
    g.fill();
  }
  // a little peeling paper bark
  for (let i = 0; i < 40; i++) {
    const x = x0 + r() * w, y = r() * h, len = 10 + r() * 30;
    g.strokeStyle = `rgba(255,252,244,${0.25 + r() * 0.3})`;
    g.lineWidth = 1 + r() * 2;
    g.beginPath(); g.moveTo(x - len / 2, y); g.lineTo(x + len / 2, y + (r() - 0.5) * 3); g.stroke();
  }
}

function darkBark(g, x0, w, h) {
  const r = rng(99);
  g.fillStyle = '#33262a';
  g.fillRect(x0, 0, w, h);
  for (let i = 0; i < 900; i++) {
    const x = x0 + r() * w, y = r() * h, len = 8 + r() * 40;
    g.strokeStyle = r() < 0.6 ? `rgba(16,12,14,${0.2 + r() * 0.4})` : `rgba(${110 + r() * 50},${84 + r() * 40},${80 + r() * 30},${0.1 + r() * 0.25})`;
    g.lineWidth = 0.8 + r() * 2.2;
    g.beginPath(); g.moveTo(x, y - len / 2); g.lineTo(x + (r() - 0.5) * 5, y + len / 2); g.stroke();
  }
}

// draw(g) paints the cells and bark columns; fill is the leaf colour the clear pixels are given.
function makeAtlas(draw, fill) {
  const cv = document.createElement('canvas'), w = AW * PX, h = AH * PX;
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d', { willReadFrequently: true });
  g.scale(PX, PX);
  draw(g);
  const img = g.getImageData(0, 0, w, h), d = img.data;
  cv.width = 0;                                                      // (read: its pixels need not wait for the page's clearing up)
  // Clear pixels come back black, and the smaller mip levels would mix that black into the leaf
  // edges. Give them leaf colour instead and keep only the outline in alpha.
  const [fr, fg, fb] = fill;
  for (let i = 0; i < d.length; i += 4) {
    const a = d[i + 3];
    if (a === 0) { d[i] = fr; d[i + 1] = fg; d[i + 2] = fb; }
    else if (a < 255) { const k = a / 255; d[i] = d[i] * k + fr * (1 - k); d[i + 1] = d[i + 1] * k + fg * (1 - k); d[i + 2] = d[i + 2] * k + fb * (1 - k); }
  }
  const tex = new THREE.DataTexture(new Uint8Array(d.buffer), w, h, THREE.RGBAFormat);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.generateMipmaps = true;
  tex.anisotropy = LEAF_LIGHT ? 1 : 4;            // (a tenth of an office laptop's frame, and at the light page's few dots the same leaves)
  tex.needsUpdate = true;
  return cardOnlyData(tex);      // (phones: cardonly.js)
}
const cells = (g, fn) => { for (let v = 0; v < 4; v++) fn(g, (v % 2) * 256, (v >> 1) * 256, v); };

// Photographed spruce sprays (Martin, 15 Dec 2026, the greenery proposal's option 3; ?photo=0 the painted ones): three
// sprays cut from ambientCG's LeafSet019 (CC0, public/data/rpl/spruce-sprays.webp, 135 KB; the PNG it was until 22 Dec 2026 308) laid along each of the spruce's
// four cards as the painted twigs are, the far ones darker. The same 1024 x 512 picture and cards: no memory more. The
// photo loads with this module and is used if it is there when the trees' pictures are painted (the page's start), or
// the painted sprays are: a picture is never painted again once it is shown.
const PHOTO = RAPLA && RICH_LOOK && typeof document !== 'undefined' && !/[?&](photo|crowns)=0/.test(location.search);
const SPRAYS = [[0, 0, 218, 105], [0, 109, 420, 152], [0, 265, 455, 170]];   // in the photo, tip to the right
const SPRAY_PIC = PHOTO ? (() => {
  const o = { ready: false, shades: null };
  const im = new Image();
  im.src = '/data/rpl/spruce-sprays.webp';
  im.decode().then(() => {
    // each spray in four shades, made once (canvas filters are not in every browser): darkened on its own canvas,
    // and its colour a quarter of the way to grey
    o.shades = SPRAYS.map(([sx, sy, sw, sh]) => [0.8, 1.0, 1.15, 1.3].map((b) => {
      const c = document.createElement('canvas'); c.width = sw; c.height = sh;
      const g = c.getContext('2d');
      g.drawImage(im, sx, sy, sw, sh, 0, 0, sw, sh);
      g.fillStyle = 'rgba(128,128,128,0.25)'; g.globalCompositeOperation = 'saturation'; g.fillRect(0, 0, sw, sh);
      g.globalCompositeOperation = 'source-atop';
      if (b < 1) { g.fillStyle = `rgba(0,0,0,${(1 - b).toFixed(2)})`; g.fillRect(0, 0, sw, sh); }
      else { g.fillStyle = `rgba(255,255,255,${((b - 1) * 0.35).toFixed(2)})`; g.globalCompositeOperation = 'soft-light'; g.fillRect(0, 0, sw, sh); }
      // (the blend modes paint the clear pixels too: cut back to the spray's own outline)
      g.globalCompositeOperation = 'destination-in'; g.drawImage(im, sx, sy, sw, sh, 0, 0, sw, sh);
      return c;
    }));
    o.ready = true;
  }).catch(() => {});
  return o;
})() : null;
function photoSpray(g, ox, oy, v) {
  const r = rng(91 + v * 7919);
  g.save(); g.beginPath(); g.rect(ox + 6, oy + 6, 244, 244); g.clip();
  const drift = (r() - 0.5) * 30, tip = 228, list = [];
  for (let y = 16, k = 0; y < tip - 8; y += 8, k++) {
    const t = (y - 14) / (tip - 14), side = k % 2 ? 1 : -1;
    if (r() < 0.4) continue;                                // (air between the sprays, as the painted twigs have)
    const len = (22 + 66 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.7)), 0.8)) * (0.7 + r() * 0.5);
    list.push([128 + drift * t * t, y, side * (0.5 + r() * 0.5), len, r()]);
  }
  list.sort((a, b) => a[4] - b[4]);                         // the far ones first, darker
  for (const [x, y, ang, len, d] of list) {
    const k = Math.floor(r() * 3), [, , sw, sh] = SPRAYS[k];
    const w = len, h = len * (sh / sw) * 1.15;
    g.save();
    g.translate(ox + x, oy + y);
    g.rotate(Math.PI / 2 - ang);                             // tip outwards and down
    g.drawImage(SPRAY_PIC.shades[k][Math.min(3, Math.floor(d * 4))], 0, -h / 2, w, h);
    g.restore();
  }
  g.strokeStyle = 'hsl(22,24%,14%)'; g.lineWidth = 2.2;
  g.beginPath(); g.moveTo(ox + 128, oy + 14); g.lineTo(ox + 128 + drift, oy + tip); g.stroke();
  g.restore();
}

// ---------------------------------------------------------------- geometry
// Collects triangles in metres for a reference tree, then squeezes them into the unit tree.
function builder(refH, refC) {
  const pos = [], nor = [], uv = [], col = [], sway = [], idx = [], wood = [];
  let stem = null;                    // the first limb is the stem: kept (unit tree) for what is fitted round it
  let mark = 0, marked = false;       // (WOOD_GROWN: a bough's height in the unit tree, a dry stub's as a negative)
  const v = (x, y, z, nx, ny, nz, u, w, c, s) => {
    pos.push(x / refC, y / refH, z / refC); nor.push(nx, ny, nz); uv.push(u / AW, w / AH); col.push(c, c, c); sway.push(s); wood.push(mark);
    return pos.length / 3 - 1;
  };
  return {
    v, idx,
    mark(m) { mark = m; if (m) marked = true; },
    // a tapering limb along a list of points [x, y, z, radius]; bark from the atlas column at u0
    limb(pts, sides, u0, uw, vPerM, shade, swayFn, lift = 0) {
      if (!stem) stem = pts.map((p) => [p[0] / refC, p[1] / refH, p[2] / refC, p[3] / refC]);
      let vv = 0;
      const rings = [];
      for (let i = 0; i < pts.length; i++) {
        const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
        if (i > 0) vv += Math.hypot(p[0] - a[0], p[1] - a[1], p[2] - a[2]) * vPerM;
        // a frame across the limb
        let tx = b[0] - a[0], ty = b[1] - a[1], tz = b[2] - a[2];
        const tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
        let ax = Math.abs(ty) > 0.9 ? 1 : 0, ay = Math.abs(ty) > 0.9 ? 0 : 1;
        let ux = ay * tz - 0 * ty, uy = 0 * tx - ax * tz, uz = ax * ty - ay * tx;
        const ul = Math.hypot(ux, uy, uz); ux /= ul; uy /= ul; uz /= ul;
        const wx = ty * uz - tz * uy, wy = tz * ux - tx * uz, wz = tx * uy - ty * ux;
        // the bark runs up and back down (mirrored) so it never shows a seam along the limb
        const m = vv % 2, vt = (m > 1 ? 2 - m : m) * (AH - 8) + 4;
        const ring = [];
        for (let k = 0; k <= sides; k++) {
          const ang = (k / sides) * 6.283, c = Math.cos(ang), s = Math.sin(ang);
          const nx = ux * c + wx * s, ny = uy * c + wy * s, nz = uz * c + wz * s;
          const kk = k / sides, ut = u0 + 4 + (kk > 0.5 ? 2 - 2 * kk : 2 * kk) * (uw - 8);
          // (lift tips the lighting normal skywards: a pale stem catches the sky's light all round)
          const ll = Math.hypot(nx, ny + lift, nz);
          ring.push(v(p[0] + nx * p[3], p[1] + ny * p[3], p[2] + nz * p[3], nx / ll, (ny + lift) / ll, nz / ll, ut, vt, shade(p), swayFn(p)));
        }
        rings.push(ring);
      }
      for (let i = 0; i + 1 < rings.length; i++) for (let k = 0; k < sides; k++) {
        const a = rings[i][k], b = rings[i][k + 1], c = rings[i + 1][k], d = rings[i + 1][k + 1];
        idx.push(a, c, b, b, c, d);
      }
    },
    // a twig card hanging from (x, y, z): w wide, h tall, turned by yaw, leaning by tilt
    card(x, y, z, w, h, yaw, tilt, variant, normalOf, shade, swayTop, anchor = 0) {
      const cx = Math.cos(yaw), sz = Math.sin(yaw);
      const u0 = (variant % 2) * 256 + 8, v0 = ((variant >> 1) & 1) * 256 + 8, us = 240;
      const flip = variant & 4 ? -1 : 1;
      const q = [];
      for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) {
        const lx = (i - 0.5) * w * flip, drop = (j - anchor) * h;
        // tilt swings the lower edge out of the plane
        const ox = lx * cx + Math.sin(tilt) * drop * -sz, oz = lx * sz + Math.sin(tilt) * drop * cx, oy = -Math.cos(tilt) * drop;
        const px = x + ox, py = y + oy, pz = z + oz;
        const n = normalOf(px, py, pz);
        q.push(v(px, py, pz, n[0], n[1], n[2], u0 + i * us, v0 + j * us, shade(px, py, pz), swayTop + j * 0.75));
      }
      idx.push(q[0], q[2], q[1], q[1], q[2], q[3]);
    },
    build() {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      geo.setAttribute('sway', new THREE.Float32BufferAttribute(sway, 1));
      if (marked) geo.setAttribute('wood', new THREE.Float32BufferAttribute(wood, 1));
      geo.setIndex(idx);
      // the stem's line [x, y, z, radius] in the unit tree, foot first (tln/treebags.js fits the straw sacks round it)
      geo.userData.stem = stem;
      return geo;
    },
  };
}

// Silver birch: one pale leaning stem, dark limbs that rise and then weep, twigs hanging in curtains.
function birchGeometry() {
  const H = 16, C = 9, b = builder(H, C), r = rng(31337);   // (the laser-scan crown widths run wide: 9 m is typical)
  // crown: an egg from 4.2 m to the top, widest a third of the way up
  const crownR = (y) => {
    const t = (y - 4.2) / (H - 4.2);
    if (t <= 0 || t >= 1) return 0.25;
    return 0.3 + 2.5 * Math.pow(Math.sin(Math.PI * Math.pow(t, 0.72)), 0.8);
  };
  const leanX = (y) => 0.35 * Math.sin((y / H) * 2.2) + 0.012 * y, leanZ = (y) => 0.22 * Math.sin((y / H) * 3.1 + 1);
  // the nearer the stem and the lower in the crown, the darker
  const shadeAt = (x, y, z) => {
    const d = Math.hypot(x - leanX(y), z - leanZ(y)) / crownR(y);
    return Math.min(1, 0.5 + 0.34 * Math.min(1, d) + 0.2 * Math.min(1, Math.max(0, (y - 3.5) / 9)));
  };
  // leaf cards are lit as if the crown were one soft egg
  const normalOf = (x, y, z) => {
    let nx = x - leanX(y), ny = (y - 9.6) * 0.5 + 1.1, nz = z - leanZ(y);
    const l = Math.hypot(nx, ny, nz) || 1;
    return [nx / l, ny / l, nz / l];
  };

  const stem = [];
  for (let i = 0; i <= 10; i++) {
    const y = (i / 10) * H * 0.95;
    stem.push([leanX(y), y, leanZ(y), 0.02 + 0.2 * Math.pow(1 - i / 10, 1.15) + (i === 0 ? 0.07 : 0)]);
  }
  // dark, fissured foot; white above
  b.limb(stem, 8, BARK, 224, 0.42, (p) => (p[1] < 0.3 ? 0.3 : p[1] < 1.7 ? 0.62 : 0.5 + 0.5 * Math.min(1, 0.75 + (p[1] - 1.7) / 14)), (p) => Math.pow(p[1] / H, 2) * 0.3, 0.7);

  let variant = 0;
  // hanging sprays (cells 0, 1) and clumps of foliage (cells 2, 3); bit 2 mirrors the card
  const hang = (x, y, z, scale, n) => {
    for (let k = 0; k < n; k++) {
      const w = (1.7 + r() * 0.8) * scale, h = (2.2 + r() * 1.3) * scale;
      b.card(x + (r() - 0.5) * 0.5, y + 0.2 + r() * 0.3, z + (r() - 0.5) * 0.5, w, h, r() * 6.283, (r() - 0.5) * 0.4, (variant++ % 2) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.25);
    }
  };
  const clump = (x, y, z, scale, n) => {
    for (let k = 0; k < n; k++) {
      const w = (2.3 + r() * 0.9) * scale;
      b.card(x + (r() - 0.5) * 0.7, y + (r() - 0.3) * 0.6, z + (r() - 0.5) * 0.7, w, w * (0.95 + r() * 0.25), r() * 6.283, (r() - 0.5) * 0.9, 2 + (variant++ % 2) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.3, 0.45);
    }
  };
  const limbs = 14;
  for (let i = 0; i < limbs; i++) {
    const t = i / (limbs - 1), y0 = 4.0 + t * (H * 0.88 - 4.0) + (r() - 0.5) * 0.5;
    const az = i * 2.39996 + r() * 0.5, reach = crownR(y0 + 1.2) * (0.8 + r() * 0.25);
    const dx = Math.cos(az), dz = Math.sin(az), rise = 0.75 + 0.5 * (1 - t);
    const pts = [];
    for (let k = 0; k <= 5; k++) {
      const s = k / 5, out = reach * s;
      // up and out, then drooping at the tip
      const y = y0 + rise * reach * (s - 0.55 * s * s * s) * 1.25;
      pts.push([leanX(y0) + dx * out, y, leanZ(y0) + dz * out, Math.max(0.012, (0.07 - 0.035 * t) * (1 - s * 0.85))]);
    }
    b.limb(pts, 3, DARK, 224, 0.5, (p) => 0.6 + 0.3 * Math.min(1, Math.hypot(p[0], p[2]) / 2.5), (p) => Math.pow(p[1] / H, 2) * 0.4);
    const sc = 0.8 + 0.3 * (1 - t);
    for (let k = 2; k <= 5; k++) clump(pts[k][0], pts[k][1], pts[k][2], sc, 1);
    hang(pts[4][0], pts[4][1], pts[4][2], sc, 1);
    hang(pts[5][0], pts[5][1], pts[5][2], sc, 2);
  }
  // fill the middle of the crown and feather the top
  for (let i = 0; i < 22; i++) {
    const y = 6 + r() * (H - 7), a = r() * 6.283, d = crownR(y) * (0.15 + r() * 0.6);
    clump(leanX(y) + Math.cos(a) * d, y, leanZ(y) + Math.sin(a) * d, 0.9, 1);
  }
  // a skirt of hanging twigs round the widest part
  for (let i = 0; i < 12; i++) {
    const y = 6.5 + r() * 4.5, a = i * 0.5236 + r() * 0.4, d = crownR(y) * (0.8 + r() * 0.2);
    hang(leanX(y) + Math.cos(a) * d, y, leanZ(y) + Math.sin(a) * d, 0.95, 1);
  }
  clump(leanX(H * 0.95), H * 0.97, leanZ(H * 0.95), 0.6, 3);
  return b.build();
}

// A broad crown on a stem: lime, oak, poplar and (with needle tufts) pine. The crown is a shell of
// foliage cards facing outwards over a few limbs, with some more inside so it is not hollow.
// c: H, C (m), seed, base (m, where the crown starts), maxR (m), profile(t) 0..1 up the crown -> 0..1 width,
// lumpy, lean, stemR, stemTop, lift, stemShade(y), limbs, rise, droop, limbR, shell, inner, card [from, span] (m), squat
function crownGeometry(c) {
  const { H, C } = c, b = builder(H, C), r = rng(c.seed);
  const crownR = (y) => {
    const t = (y - c.base) / (H - c.base);
    return t <= 0 || t >= 1 ? 0.3 : 0.3 + c.maxR * c.profile(t);
  };
  const leanX = (y) => c.lean * (0.4 * Math.sin((y / H) * 2.2) + 0.012 * y), leanZ = (y) => c.lean * 0.25 * Math.sin((y / H) * 3.1 + 1);
  const mid = c.base + (H - c.base) * 0.45;
  const shadeAt = (x, y, z) => {
    const d = Math.hypot(x - leanX(y), z - leanZ(y)) / crownR(y);
    return Math.min(1, 0.46 + 0.36 * Math.min(1, d) + 0.22 * Math.min(1, Math.max(0, (y - c.base) / (H - c.base))));
  };
  const normalOf = (x, y, z) => {
    const nx = x - leanX(y), ny = (y - mid) * 0.7 + c.maxR * 0.3, nz = z - leanZ(y);
    const l = Math.hypot(nx, ny, nz) || 1;
    return [nx / l, ny / l, nz / l];
  };

  const stem = [];
  for (let i = 0; i <= 8; i++) {
    const y = (i / 8) * H * c.stemTop;
    stem.push([leanX(y), y, leanZ(y), 0.03 + c.stemR * Math.pow(1 - i / 8, 0.9) + (i === 0 ? c.stemR * 0.35 : 0)]);
  }
  b.limb(stem, 7, BARK, 224, 0.4, (p) => c.stemShade(p[1]), (p) => Math.pow(p[1] / H, 2) * 0.25, c.lift);

  let variant = 0;
  // a card that faces out of the crown at azimuth az; high in the crown it lies back like a roof tile
  const clump = (x, y, z, az, scale) => {
    const up = Math.max(0, Math.min(1, (y - mid) / (H - mid)));
    const w = (c.card[0] + r() * c.card[1]) * scale * (1 - 0.3 * up * up);        // smaller at the very top, or they stick out like sheets
    b.card(x, y, z, w, w * (c.squat || 1) * (0.9 + r() * 0.25), az + 1.571 + (r() - 0.5) * 1.5, -up * 0.75 + (r() - 0.5) * 0.6,
      (variant++ % 4) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.3, 0.45);
  };
  for (let i = 0; i < c.limbs; i++) {
    const t = i / Math.max(1, c.limbs - 1), y0 = c.base * 0.92 + t * (H * 0.8 - c.base * 0.92) + (r() - 0.5) * 0.5;
    const az = i * 2.39996 + r() * 0.5, reach = crownR(y0 + c.rise * 1.5) * (0.7 + r() * 0.2);
    const dx = Math.cos(az), dz = Math.sin(az);
    const pts = [];
    for (let k = 0; k <= 4; k++) {
      const s = k / 4, out = reach * s, bend = c.crook ? Math.sin(s * 5 + i) * c.crook * reach : 0;
      const y = y0 + c.rise * reach * (s - c.droop * s * s * s);
      pts.push([leanX(y0) + dx * out - dz * bend, y, leanZ(y0) + dz * out + dx * bend, Math.max(0.015, c.limbR * (1 - 0.5 * t) * (1 - s * 0.8))]);
    }
    b.limb(pts, 3, DARK, 224, 0.5, () => 0.75, (p) => Math.pow(p[1] / H, 2) * 0.35);
    for (let k = 2; k <= 4; k++) clump(pts[k][0], pts[k][1], pts[k][2], az + (r() - 0.5), 0.95);
  }
  // the shell, spread evenly over the crown's height and round it
  for (let i = 0; i < c.shell; i++) {
    const t = Math.pow((i + 0.5) / c.shell, 0.85), y = c.base + 0.2 + t * (H - c.base - 0.7);
    const az = i * 2.39996 + r() * 0.6;
    const d = crownR(y) * (0.78 + r() * 0.16) * (1 + (c.lumpy || 0) * Math.sin(az * 3 + y * 0.6));
    clump(leanX(y) + Math.cos(az) * d, y, leanZ(y) + Math.sin(az) * d, az, 1);
  }
  for (let i = 0; i < c.inner; i++) {
    const y = c.base + 0.8 + r() * (H - c.base - 1.6), az = r() * 6.283, d = crownR(y) * (0.15 + r() * 0.4);
    clump(leanX(y) + Math.cos(az) * d, y, leanZ(y) + Math.sin(az) * d, az, 0.9);
  }
  return b.build();
}

// Norway spruce: a straight stem to the tip, whorls of boughs that droop and lift at the ends,
// short curtains of twigs hanging from them. Green to the ground.
// road: the spruce that stands by a road (Tallinn's lap, Martin 28 Nov 2026: "make the branches start a bit higher up
// and perhaps more reduced on the side of the road"): the stem bare for its lowest third, and the boughs on its +x
// side, which scenery.js turns to the road, cut to two fifths of their length.
// wood: a spruce that may stand inside a wood (WOOD_GROWN): its lowest whorls marked as kept only at a wood's edge, and
// dry stubs on the stem under them marked as shown only inside it; the tree program reads which it is by its depth.
function spruceGeometry(road = false, wood = false) {
  const H = 18, C = 7, b = builder(H, C), r = rng(2024);
  const base = road ? 5.6 : 1.2;
  const coneR = (y) => Math.max(0.15, 3.3 * Math.pow(Math.max(0, 1 - (y - base) / (H - base)), 0.82));
  const shadeAt = (x, y, z) => Math.min(1, 0.42 + 0.42 * Math.min(1, Math.hypot(x, z) / coneR(y)) + 0.18 * Math.min(1, y / H));
  const normalOf = (x, y, z) => {
    const l = Math.hypot(x, z) || 1, nx = x / l, nz = z / l, n = Math.hypot(1, 0.75);
    return [nx / n, 0.75 / n, nz / n];
  };
  const stem = [];
  for (let i = 0; i <= 6; i++) { const y = (i / 6) * H * 0.98; stem.push([0, y, 0, 0.015 + 0.2 * (1 - i / 6) + (i === 0 ? 0.06 : 0)]); }
  b.limb(stem, 6, BARK, 224, 0.4, (p) => (p[1] < 0.4 ? 0.5 : 0.75), (p) => Math.pow(p[1] / H, 2) * 0.2, 0.2);
  if (wood) {
    // the dead lower boughs of a spruce grown in a stand: grey stubs, short and drooping, thinning out upwards
    const rs = rng(77);
    for (let k = 0; k < 22; k++) {
      const y = 0.9 + rs() * (WOOD_CUT * H - 0.6), az = rs() * 6.283, len = 0.35 + rs() * 1.1 * (1 - y / (WOOD_CUT * H) * 0.4);
      const R0 = 0.015 + 0.2 * (1 - y / H) + 0.02, dx = Math.cos(az), dz = Math.sin(az), drop = 0.1 + rs() * 0.45;
      b.mark(-y / H);
      b.limb([[dx * R0 * 0.6, y, dz * R0 * 0.6, 0.035], [dx * (R0 + len), y - drop, dz * (R0 + len), 0.008]], 3, DARK, 224, 1.2, () => 0.5, () => 0);
    }
    b.mark(0);
  }
  let variant = 0;
  const whorls = 15;
  for (let i = 0; i < whorls; i++) {
    const t = i / (whorls - 1), y = base + 0.5 + Math.pow(t, 0.92) * (H - base - 1.4), R = coneR(y - 0.4);
    const n = t > 0.8 ? 4 : 7, turn = r() * 6.283;
    if (wood) b.mark(y / H);
    for (let k = 0; k < n; k++) {
      const az = turn + (k / n) * 6.283 + (r() - 0.5) * 0.4, dx = Math.cos(az), dz = Math.sin(az);
      const cut = road ? 1 - 0.6 * Math.max(0, dx) : 1;
      const len = R * (0.95 + r() * 0.2) * cut, w = Math.max(0.9, len * (0.95 + r() * 0.3));
      // the bough: a card from the stem outwards, drooping
      b.card(dx * 0.1, y + 0.25, dz * 0.1, w, len * 1.12, az - 1.571, 1.08 + r() * 0.22, (variant++ % 4) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.05, 0);
      // and a curtain of twigs hanging across it, which is what you see from the side
      if (len > 0.9) {
        const d = len * (0.45 + r() * 0.3), cw = Math.max(1.1, len * 1.1), ch = 1.3 + R * 0.5;
        b.card(dx * d, y + 0.15 - d * 0.42, dz * d, cw, ch, az + (r() - 0.5) * 0.5, (r() - 0.5) * 0.3, (variant++ % 4) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.3, 0.12);
      }
    }
  }
  b.mark(0);
  // the leader
  for (let k = 0; k < 3; k++) b.card(0, H * 1.0, 0, 0.9, 1.7, k * 2.09, 0.12, k, normalOf, shadeAt, 0.4, 0);
  return b.build();
}

// One lump of a laser-scanned hedge or bush: a unit clump (1 wide, 1 high, foot at the origin) of six leaf
// cards, five standing round it facing outwards and one lying over the top. Thousands are drawn, one per
// half-metre cell, each scaled to the hedge's height, so it has to be this cheap (12 triangles).
function lumpGeometry() {
  const b = builder(1, 1), r = rng(909);
  const shadeAt = (x, y) => Math.min(1, 0.5 + 0.5 * Math.min(1, Math.max(0, y) / 0.8));
  const normalOf = (x, y, z) => { const l = Math.hypot(x, y - 0.3, z) || 1; return [x / l, (y - 0.3) / l, z / l]; };
  for (let k = 0; k < 5; k++) {
    const az = k * 1.2566 + r() * 0.4, d = 0.2 + r() * 0.06;
    b.card(Math.cos(az) * d, 0.5, Math.sin(az) * d, 1.08, 1.04, az + 1.571, -0.22 + (r() - 0.5) * 0.2, k + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.12, 0.5);
  }
  b.card(0, 0.92, 0, 1.05, 1.05, r() * 3, 1.22, 2, normalOf, shadeAt, 0.15, 0.5);
  return b.build();
}

// A garden bush, in metres with its foot at the origin: a low dome of the lime's leaf clumps on a
// few woody stems. Not instanced: placed as an ordinary mesh.
function bushGeometry() {
  const b = builder(1, 1), r = rng(606);
  const R = 1.35, top = 2.0;
  const shadeAt = (x, y, z) => Math.min(1, 0.5 + 0.3 * Math.min(1, Math.hypot(x, z) / R) + 0.25 * Math.min(1, y / top));
  const normalOf = (x, y, z) => { const l = Math.hypot(x, y - 0.5, z) || 1; return [x / l, (y - 0.5) / l, z / l]; };
  for (let k = 0; k < 4; k++) {
    const a = k * 1.7 + r(), d = 0.35 + r() * 0.3;
    b.limb([[Math.cos(a) * 0.12, 0, Math.sin(a) * 0.12, 0.035], [Math.cos(a) * d, 0.7, Math.sin(a) * d, 0.022], [Math.cos(a) * d * 1.6, 1.3, Math.sin(a) * d * 1.6, 0.012]],
      3, DARK, 224, 1.2, () => 0.7, () => 0);
  }
  let variant = 0;
  const leaf = (x, y, z, az, w, lie) => b.card(x, y, z, w, w * (0.9 + r() * 0.2), az + 1.571 + (r() - 0.5) * 1.4, lie + (r() - 0.5) * 0.6,
    (variant++ % 4) + (r() < 0.5 ? 4 : 0), normalOf, shadeAt, 0.3, 0.45);
  for (let i = 0; i < 20; i++) {
    // from the skirt up over the top
    const t = (i + 0.5) / 20, el = t * 1.45, az = i * 2.39996 + r() * 0.5;
    const d = Math.cos(el) * R * (0.8 + r() * 0.15), y = 0.75 + Math.sin(el) * (top - 0.95);
    leaf(Math.cos(az) * d, y, Math.sin(az) * d, az, 1.35 + r() * 0.45, -t * 0.8);
  }
  for (let i = 0; i < 5; i++) { const az = r() * 6.283, d = r() * 0.5; leaf(Math.cos(az) * d, 0.8 + r() * 0.7, Math.sin(az) * d, az, 1.3, 0); }
  return b.build();
}

// ---------------------------------------------------------------- materials
// How deep in a wood a tree stands, its tier (scenery.js treeDepths: 0 the first rows from the road, 1, 2, 3 deeper),
// rides in its tint: instance colour red + 4 x tier. The deeper, the nearer the camera must come before the tree is
// leafy: TIER_NEAR[tier] x the leafy distance (uLod). A tier 3 tree is not drawn at all past TIER3_SEEN x uLod (at
// least TIER3_MIN m) while the camera is near the ground (25 to 60 m above its foot, a different height for each tree,
// so that rising over a wood, the TV tower's lift, brings its middle back a tree at a time).
export const TIER_NEAR = [1, 0.5, 0.25, 0.18];
const TIER3_SEEN = 0.6, TIER3_MIN = 45;
// how much a crown's cover is raised for each halving of its picture (treeMaterial)
const MIP_COVER = 0.5;
const TIER_GLSL = `
        float tierNear = tier < 0.5 ? 1.0 : tier < 1.5 ? ${TIER_NEAR[1].toFixed(3)} : tier < 2.5 ? ${TIER_NEAR[2].toFixed(3)} : ${TIER_NEAR[3].toFixed(3)};`;

// Fuller crowns, tried in Rapla (Martin, 14 Dec 2026: "Better tree and bush models where you look closest, such as
// along the tracks"; ?crowns=0 or ?rich=0 the crowns of everywhere else). The same models and pictures, shaded as a crown is: dark
// under and inside where its own leaves stand in the light's way, full light only at the top (by the height in the
// tree, a sum per corner); every tree its own strength and cast of green, from where it stands (a wood was one green
// all through); and the low sun coming through the far side's leaves gold, not lime. Nothing built or held for it.
// (and Tartu's trial of the look, ?rich=1 on a Tartu page, for its autumn: Martin, 15 Dec 2026, "perhaps autumn as one
// option in its yellowness and fewer leaves")
const RICH = (RICH_LOOK || RICH_TOWN) && !(typeof location !== 'undefined' && /[?&]crowns=0/.test(location.search));
// (the light page's leafy trees: their light at the leaves' corners and their picture read plainly, below at LIT_VERT)
const LEAF_LIGHT = LEAN && RICH && !(typeof location !== 'undefined' && /[?&]leaflight=0/.test(location.search));
export const CROWNS = RICH;
// (a touch of late summer in the broadleaves there, Martin: "where the leaves are starting to catch just a touch of colour"; ?autumn=0 without)
const AUTUMN = RICH && !/[?&]autumn=0/.test(location.search);
// A spruce grown in a wood (Martin, 15 Dec 2026, his photos of forest roads: tall bare stems, the green high up; option 1
// of the greenery proposal): in a stand the lower boughs die for want of light, so a spruce a few rows into the wood
// (its tier, treeDepths, 1 or deeper) has no green under WOOD_CUT of its height, only dry stubs, and the trunks show
// between the crowns. The edge rows keep the skirt they have in the open. One model: its lowest whorls and the stubs
// are marked, and the tree program puts what a tree of that depth does not have out of the picture. Rapla's woods only.
// (and in the towns' look since 16 Dec 2026, Martin: "the tree fix went to other cities as well, where the green part
// starts from higher up? if not, we could use that approach": a spruce in the Kloostrimetsa woods or a park's stand bare
// below as at Rapla, a lone one by a street green to the ground or from a fifth up; the moss on the stems' feet stays
// the track's woods' own)
const WOOD_GROWN = (RAPLA || RICH_TOWN) && RICH && !/[?&]woodform=0/.test(location.search);
const MOSS = RAPLA && WOOD_GROWN;
const WOOD_CUT = 0.36;
// Far trees lit from every side (src/world/impostor.js; ?imp=0 the flat pictures): on a computer, every page with the
// richer look (Rapla's woods first; every city since 17 Dec 2026, the night's ideas: "impostors all cities"). With
// them the leafy trees give way nearer (IMP_LEAFY m at most, scenery.js), and the deepest rows stay as far as they
// were drawn at the top level's 150 m.
export const IMPOSTORS = RICH && !/[?&]imp=0/.test(location.search);
// The far views' tone brought to the leafy tree's (Martin, 17 Dec 2026, of trees turning from one form to the other:
// "a bit too sudden steps"): drawn side by side 85 m off, the same trees from three sides, the far views read brighter
// than the leafy crowns by species, lime 6 %, birch 27, oak 13, poplar 40, spruce 38, pine 42 (the bake lights a crown
// from every side where the leafy one has its own shade inside). Each species' views are drawn that much darker, so a
// tree turning does not change its tone. `?imptone=0` as baked.
const IMP_TONE = /[?&]imptone=0/.test(location.search) ? {} : { 0: 0.94, 1: 0.79, 2: 0.88, 3: 0.72, 4: 0.73, 5: 0.7, 6: 0.73 };
const IMP_TONE_ELSE = /[?&]imptone=0/.test(location.search) ? 1 : 0.8;
export const IMP_LEAFY = +((typeof location !== "undefined" && location.search.match(/[?&]impleafy=(\d+)/)) || [0, 90])[1];
// The look's `autumn` and `bare` (sliders, src/tune.js): how much of each broadleaf species' own turning shows (1 as it
// was, 3 most of a crown gold, 0 none) and how thin the crowns are (0 as they were, 1 much sky through them). Two values
// every tree program reads; the conifers have no turning of their own and stay green.
// And `tcon` and `tsat` (TREE CONTRAST, TREE COLOUR; 1 as before; Martin, 16 Dec 2026, of Tartu's bushes and trees and
// Pirita-Kose's trees near the road: "very contrasty and prominent and not that well fitting in ... toned down a bit
// from colour and contrast wise to fit in"): the leaves' and stems' own lights and darks drawn together round a leaf's
// usual brightness (a power of the brightness, the colour kept), the green calmed towards grey, and the side away from
// the sun given a little of the light that comes through a crown, so a shaded crown is not black. Every tree, bush and
// hedge (one tree program); nothing built.
export const TREE_LOOK = { uAutumn: { value: 1 }, uBare: { value: 0 }, uCon: { value: 1 }, uTSat: { value: 1 }, uTFit: { value: 0 }, uAir: { value: new THREE.Vector3(0.5, 0.45, 0.55) } };

// The lines of TREE CONTRAST, TREE COLOUR and TREES IN THE AIR (TREE_LOOK), shared by the trees' own program and every
// other plant's (treeTone): after the colour, in the sun's light, before the fog.
const TONE_COLOUR = `#include <color_fragment>
        {
          // TREE CONTRAST and TREE COLOUR (TREE_LOOK): lights and darks drawn together round a leaf's usual brightness
          float tl = max(dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15)), 1e-4);
          float tn = pow(tl, uCon) * pow(0.07, 1.0 - uCon);
          diffuseColor.rgb = mix(vec3(tn), diffuseColor.rgb * (tn / tl), uTSat);
        }`;
// (and with less TREE CONTRAST the side away from the sun takes some of the light coming through the leaves)
// On the light page (LEAN) the same calmer greens without a power a pixel, and none of the crown's own light and gaps worked out leaf by leaf: at a town square's
// trees that was a fifth of an office laptop's frame. What the corners say (dark at the foot and within, each tree's own green) it has, as that costs nothing.
const TONE_LEAN = `#include <color_fragment>
        diffuseColor.rgb = mix(vec3(dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15))), diffuseColor.rgb, 1.2 * uTSat) * vec3(1.2, 1.5, 1.05);`;
const TONE_FILL = `reflectedLight.indirectDiffuse += (1.0 - min(uCon, 1.0)) * 0.5 * directionalLights[0].color * diffuseColor.rgb;`;
const TONE_FOG = `#ifdef USE_FOG
          gl_FragColor.rgb = mix(gl_FragColor.rgb, uAir, uTFit * (0.4 + 0.6 * smoothstep(4.0, 60.0, vFogDepth)));
        #endif
        #include <fog_fragment>`;
const TONE_UNIFORMS = 'uniform float uCon;\n        uniform float uTSat;\n        uniform float uTFit;\n        uniform vec3 uAir;\n';

// Every other plant follows the same three values (Martin, 16 Dec 2026: "review each kind of bush and other greenery that
// they would also be impacted by the tree color and contrast? for example all the new undergrowth"): a Lambert plant's
// material (the wood floor's ferns, bilberry and logs, the far trees' views) gets those lines in its own program, after
// its own hook. No program more: the material's one program has them. Pages without the richer look: nothing.
export function treeTone(mat, kind = 'plant') {
  if (!RICH || mat.userData.treeTone) return mat;
  mat.userData.treeTone = true;
  // (a material's own hook is kept; the kind's shared one, the windows' mirror, is not a plant's: left out)
  const before = Object.prototype.hasOwnProperty.call(mat, 'onBeforeCompile') ? mat.onBeforeCompile : null;
  const k0 = before ? mat.customProgramCacheKey() : '';
  mat.onBeforeCompile = (sh, r) => {
    if (before) before.call(mat, sh, r);
    sh.uniforms.uCon = TREE_LOOK.uCon; sh.uniforms.uTSat = TREE_LOOK.uTSat; sh.uniforms.uTFit = TREE_LOOK.uTFit; sh.uniforms.uAir = TREE_LOOK.uAir;
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\n        ' + TONE_UNIFORMS)
      .replace('#include <color_fragment>', TONE_COLOUR)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
          ${TONE_FILL}
        #endif`)
      .replace('#include <fog_fragment>', TONE_FOG);
  };
  mat.customProgramCacheKey = () => k0 + ':tone:' + kind;
  return mat;
}

// The light page's leafy trees take their light at the leaves' corners (Martin, 29 Dec 2026: "what could be done to office laptops to work better. some novel ideas
// to keep almost the same look but with nice savings"; `?leaflight=0` in every dot, as before). A leaf is a card lit by its crown's shape, not by the way it faces, so
// the sun, the sky and what comes through the leaves run smoothly over it; worked out in every dot, with the sky's picture read there, they were a sixth of such a tree's cost.
const LIT_VERT = (through, last) => `{
          vec3 n = normalize(transformedNormal), by = directionalLights[0].color;
          float toSun = dot(n, directionalLights[0].direction);
          vec3 sky = ambientLightColor;
          #if NUM_HEMI_LIGHTS > 0
            sky += mix(hemisphereLights[0].groundColor, hemisphereLights[0].skyColor, 0.5 * dot(n, hemisphereLights[0].direction) + 0.5);
          #endif
          vLit = (max(toSun, 0.0) * by + sky) * RECIPROCAL_PI + (1.0 - min(uCon, 1.0)) * 0.5 * by
            + vLeaf * (max(-toSun, 0.0) * 0.5 + 0.12) * ${(1.5 * through).toFixed(3)} * by * vec3(0.95, 1.0, 0.45);
          #ifdef USE_ENVMAP
            vLit += textureLod(envMap, envMapRotation * (vec4(n, 0.0) * viewMatrix).xyz, ${last}).rgb * envMapIntensity;
          #endif
        }`;

// Shared by the close tree and the flat one: each tree draws itself only on its side of LOD,
// sways in the wind, and lets some sun through its leaves.
function treeMaterial(map, uniforms, opts) {
  const mat = new THREE.MeshLambertMaterial({ map, vertexColors: true, alphaTest: opts.alphaTest, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uTime = uniforms.uTime;
    sh.uniforms.uLod = uniforms.uLod;
    sh.uniforms.uAutumn = TREE_LOOK.uAutumn;
    sh.uniforms.uBare = TREE_LOOK.uBare;
    sh.uniforms.uCon = TREE_LOOK.uCon;
    sh.uniforms.uTSat = TREE_LOOK.uTSat;
    sh.uniforms.uTFit = TREE_LOOK.uTFit;
    sh.uniforms.uAir = TREE_LOOK.uAir;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute float sway;
        ${opts.flat ? 'attribute float lie;' : ''}
        ${opts.wood ? 'attribute float wood;' : ''}
        uniform float uTime;
        uniform float uLod;
        varying float vLeaf;
        varying float vOwn;
        varying vec3 vObj;
        ${opts.lod ? 'varying vec2 vDis;' : ''}`)
      .replace('#include <color_vertex>', `#include <color_vertex>
        float tier = 0.0;
        ${opts.lod ? `#ifdef USE_INSTANCING_COLOR
          tier = floor(instanceColor.r * 0.25);
          vColor.r *= (instanceColor.r - tier * 4.0) / max(instanceColor.r, 0.001);
        #endif` : ''}`)
      .replace('#include <project_vertex>', `
        vec4 wp = vec4(transformed, 1.0);
        vec3 root = vec3(0.0);
        #ifdef USE_INSTANCING
          wp = instanceMatrix * wp;
          root = instanceMatrix[3].xyz;
        #endif
        wp = modelMatrix * wp;
        // gusts roll across the map; each tree picks them up a little differently
        float ph = uTime * 1.15 + root.x * 0.06 + root.z * 0.045;
        float gust = sin(ph) + 0.5 * sin(ph * 2.3 + 1.7);
        wp.xz += sway * ${opts.sway.toFixed(3)} * (vec2(0.8, 0.55) * gust + 0.35 * vec2(sin(uTime * 3.1 + wp.y * 1.7 + root.x), cos(uTime * 2.7 + wp.x * 1.3 + root.z)));
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        ${RICH ? `{
          float own = fract(sin(dot(floor(root.xz * 4.0), vec2(127.1, 311.7))) * 43758.5453), hue = fract(own * 7.31);
          vOwn = own;
          vColor.rgb *= mix(0.46, 1.0, smoothstep(0.1, 0.95, position.y)) * (0.74 + 0.3 * own) * mix(vec3(${LEAN ? '0.98, 1.0, 0.8' : '1.02, 0.97, 0.74'}), vec3(0.8, 0.95, 1.02), hue);
        }` : ''}
        ${RICH ? '' : 'vOwn = 0.0;'}
        vLeaf = ${opts.flat ? '1.0' : 'step(uv.x, 0.51)'};
        vObj = position;
        ${RICH && !opts.flat ? `// a crown is dark inside, where its own leaves stand between the sky and the leaf
        vColor.rgb *= mix(1.0, mix(0.6, 1.0, smoothstep(0.06, 0.4, length(position.xz))), vLeaf);` : ''}
        ${opts.flat ? `// the lying picture is only for looking down on the tree: from the road it would be a plate
        vec3 toCam = cameraPosition - wp.xyz;
        if (lie > 0.5 && toCam.y < 0.5 * length(toCam.xz)) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);` : ''}
        ${opts.lod ? `float dCam = distance(root.xz, cameraPosition.xz);${TIER_GLSL}${DIS_VERT}
        // (each form only on its side of the tree's own switch and the band round it: treefade.js)
        if (dCam ${opts.lod > 0 ? '> tL + tB' : '< tL - tB'}) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);` : ''}
        ${opts.wood ? `// how high a spruce's green starts by how deep in the wood it stands (WOOD_GROWN): two in five of the edge
        // rows green to the ground, the rest from a fifth of their height, those further in from WOOD_CUT; under it dry stubs
        {
          float own = fract(sin(dot(floor(root.xz * 4.0), vec2(63.7, 157.3))) * 43758.5453);
          float cut = tier > 0.5 ? ${WOOD_CUT.toFixed(2)} : own < 0.4 ? 0.0 : 0.13 + 0.12 * own;
          if (wood != 0.0 && (wood > 0.0 ? wood < cut : -wood > cut)) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        }` : ''}
        ${opts.lod < 0 ? `if (tier > 2.5 && cameraPosition.y - root.y < 25.0 + 35.0 * fract(root.x * 0.371 + root.z * 0.713)) {
          float t3 = max(uLod * ${TIER3_SEEN.toFixed(2)}, ${TIER3_MIN.toFixed(1)});
          if (dCam > t3 + ${FAR3_M.toFixed(1)}) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          ${dis3('t3')}
        }` : ''}`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\n        uniform float uAutumn;\n        uniform float uBare;\n        uniform float uCon;\n        uniform float uTSat;\n        uniform float uTFit;\n        uniform vec3 uAir;\n        varying float vLeaf;\n        varying float vOwn;\n        varying vec3 vObj;' + (opts.lod ? '\n        varying vec2 vDis;' : ''))
      .replace('#include <alphatest_fragment>', (opts.lod > 0 ? DIS_FRAG_NEAR : opts.lod < 0 ? DIS_FRAG_FAR : '') + '#include <alphatest_fragment>')
      // Further off, the picture's smaller copies average the leaves with the gaps between them, their cover drops under
      // alphaTest and the crown melts away from the top down, leaving bare stems (Martin, 1 Dec 2026, the Pirita start:
      // "add the upper part of the trees back, but with very low cost"). The cover is raised by how far down the copies
      // the picture is read, so a crown keeps its body at any distance: a few sums per pixel, nothing to build or hold.
      .replace('#include <map_fragment>', `#include <map_fragment>
        float tRim = 0.0;
        ${LEAN && RICH && opts.flat ? `{
          // (the far tree's depth, below, by its simplest rule)
          float a = diffuseColor.a;
          diffuseColor.rgb *= 0.62 + 0.55 * smoothstep(0.55, 0.95, a);
          diffuseColor.a = min(1.0, a * 2.0);
        }` : RICH && opts.flat ? `// DEPTH: a flat tree's picture says how near each bough stood (snapshot): the boughs that reach out
        // take the light and the hollows between them lie in shade, so a far crown has a body and is no cutout
        // (EDGES: a texel at a bough's rim is the picture's cover mixed with the clear air round it, so its cover reads
        // as the crown's far side and every rim was drawn in the hollows' shade, a dark outline round each bough and the
        // whole tree; Martin, 17 Dec 2026: "some trees have fairly contrasty edges, the contrast should drop around the
        // edges or at least make them less dark". Under 0.5 no texel of the picture is covered, and where the cover
        // changes fast across the pixel (fwidth) it is a rim: both take the lit boughs' tone, not the shade)
        {
          float a = diffuseColor.a;
          float nearness = clamp(a * 2.0 - 1.0, 0.0, 1.0);
          float rim = max(1.0 - smoothstep(0.32, 0.56, a), smoothstep(0.2, 0.5, fwidth(a)));
          // (and the crown's sides: a bough tip at the silhouette stood at the crown's middle depth, so the shade by
          // nearness drew a dark band some pixels wide inside every outline; towards the sides it fades to the lit tone)
          float side = smoothstep(0.1, 0.4, abs(vObj.x));
          diffuseColor.rgb *= mix(mix(mix(0.55, 1.18, smoothstep(0.15, 0.85, nearness)), 1.05, 0.75 * side), 1.1, rim);
          tRim = rim;
          diffuseColor.a = min(1.0, a * 2.0);
        }` : ''}
        #ifdef USE_MAP
        {
          vec2 tc = vMapUv * vec2(textureSize(map, 0));
          vec2 ddx = dFdx(tc), ddy = dFdy(tc);
          float mip = max(0.0, 0.5 * log2(max(dot(ddx, ddx), dot(ddy, ddy))));
          diffuseColor.a *= 1.0 + mip * ${MIP_COVER.toFixed(2)};
        }
        #endif
        ${RICH && !LEAN ? `{
          // gaps in the crown that the sky shows through, and the leaves round a gap in shade: a crown is boughs with
          // air between them, not one green body (three sines of the place in the tree, no picture)
          vec3 q = vObj * vec3(15.0, 19.0, 15.0);
          float n = sin(q.x + 1.7 * sin(q.y * 0.9)) * sin(q.y + 1.3 * sin(q.z)) * sin(q.z + 1.9 * sin(q.x * 1.1));
          float crown = vLeaf * smoothstep(0.22, 0.4, vObj.y);
          // (Martin, that evening: "if moving towards the edges more light comes through the tree. Also more inside
          // there might be some parts or patches with less leaves": the gaps open wider towards the crown's edge, and
          // in a few broad patches of it the leaves are thin)
          float edge = smoothstep(0.16, 0.48, ${opts.flat ? 'abs(vObj.x)' : 'length(vObj.xz)'});
          float thin = ${opts.flat ? '0.0' : 'smoothstep(0.25, 0.75, sin(vObj.x * 6.0 + 1.0 + vOwn * 9.0) * sin(vObj.y * 7.0 + vObj.z * 5.0))'};
          float open = ${opts.flat ? '0.0' : '0.13 * edge + 0.2 * thin'} + uBare * (0.2 + 0.25 * edge);
          diffuseColor.a *= 1.0 - 0.95 * crown * smoothstep(0.34 - open, 0.6 - open, n);
          diffuseColor.rgb *= 1.0 - 0.3 * crown * (1.0 - 0.5 * edge) * (1.0 - tRim) * smoothstep(-0.1, 0.34, n);
          ${opts.autumn ? `{
            // late summer: the first leaves turning, in patches, more on one tree than on its neighbour
            float an = sin(vObj.x * 8.0 + vOwn * 40.0) * sin(vObj.y * 10.0 + vOwn * 17.0) + 0.5 * sin(vObj.z * 13.0 + vObj.y * 5.0 + vOwn * 5.0);
            float au = ${opts.autumn.toFixed(2)} * uAutumn * (0.25 + 1.5 * fract(vOwn * 13.7)) * smoothstep(0.5 - 0.45 * max(0.0, uAutumn - 1.0), 1.1, an + 0.45 * edge) * vLeaf * smoothstep(0.0, 0.05, diffuseColor.g - diffuseColor.r);
            diffuseColor.rgb *= mix(vec3(1.0), mix(vec3(1.95, 1.25, 0.3), vec3(2.1, 0.95, 0.3), step(0.8, fract(vOwn * 29.3))), min(1.0, au));
            // (a full autumn, the look's autumn over 1: the turned leaves go on to gold and rust, their own green gone)
            float aul = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15));
            diffuseColor.rgb = mix(diffuseColor.rgb, aul * mix(vec3(2.1, 1.35, 0.32), vec3(2.2, 0.85, 0.3), step(0.75, fract(vOwn * 29.3))), min(1.0, au) * clamp(uAutumn - 1.0, 0.0, 1.0) * 0.85);
          }` : ''}
          // (and the leaves that catch the light stand out from those that do not: the picture's own lights lifted)
          float lum = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15));
          // (a flat tree's rim is its leaves mixed with the picture's dark fill: it takes a lit leaf's lift, not a dark
          // one's, or the lift drew every outline darker again; Martin, 17 Dec: "still ... the dark edge mainly")
          diffuseColor.rgb *= mix(0.86 + 0.75 * smoothstep(0.05, 0.3, lum) * vLeaf, 1.45, tRim) * mix(1.0, ${(opts.lift || 1).toFixed(2)}, vLeaf);
        }` : ''}`)
      .replace('#include <color_fragment>', LEAN && RICH ? TONE_LEAN : RICH ? TONE_COLOUR : '#include <color_fragment>')
      // (TREES IN THE AIR, `tfit`: a veil of the air's own colour (the haze's undarkened, as the low clouds have it: uAir,
      // set by main.js's fogPut) over the near leaves too, as over a wall, so a crown
      // by the road is not the one dark cutout in a hazy street)
      .replace('#include <fog_fragment>', RICH ? TONE_FOG : '#include <fog_fragment>')
      // cards are lit by the crown's shape, whichever way a card happens to face
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n        normal = normalize(vNormal);')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
          // sunlight coming through the leaves on the far side of the crown
          float through = max(0.0, dot(-normal, directionalLights[0].direction)) * 0.5 + 0.12;
          ${RICH && LEAN ? 'through *= 1.5;' : RICH ? `through *= 0.75 + 1.5 * smoothstep(0.16, 0.48, ${opts.flat ? 'abs(vObj.x)' : 'length(vObj.xz)'});` : ''}
          reflectedLight.directDiffuse += vLeaf * through * ${opts.through.toFixed(2)} * directionalLights[0].color * diffuseColor.rgb * ${RICH && !LEAN ? 'vec3(1.0, 0.8, 0.36)' : 'vec3(0.95, 1.0, 0.45)'};
          ${RICH ? TONE_FILL : ''}
        #endif`);
  };
  if (LEAF_LIGHT && !opts.flat) {
    const before = mat.onBeforeCompile;
    mat.onBeforeCompile = (sh, r) => {
      before(sh, r);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
        #include <lights_pars_begin>
        #ifdef USE_ENVMAP
          uniform float envMapIntensity; uniform mat3 envMapRotation; uniform samplerCube envMap;
        #endif
        uniform float uCon; varying vec3 vLit;`).replace('#include <fog_vertex>', `#include <fog_vertex>
        #if NUM_DIR_LIGHTS > 0
        ${LIT_VERT(opts.through, (sh.envMapMaxLod || 0).toFixed(1))}
        #endif`);
      const f = sh.fragmentShader, a = f.indexOf('#include <specularmap_fragment>'), b = f.indexOf('#include <opaque_fragment>');
      if (a < 0 || b < a) { console.warn('leaf light: the program\'s lines not found'); return; }
      sh.fragmentShader = f.slice(0, a).replace('#include <common>', '#include <common>\nvarying vec3 vLit;') + 'vec3 outgoingLight = diffuseColor.rgb * vLit;\n' + f.slice(b);
    };
  }
  if (opts.moss) {
    const before = mat.onBeforeCompile;
    mat.onBeforeCompile = (sh, r) => {
      before(sh, r);
      // moss climbing a stem's foot on one side, in tongues (WOOD_GROWN; no picture: the place on the stem)
      sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
        if (vLeaf < 0.5) {
          float ang = atan(vObj.z, vObj.x);
          float mn = sin(vObj.y * 60.0 + 3.0 * sin(ang * 3.0)) * sin(ang * 5.0 + vObj.y * 23.0);
          float side = smoothstep(-0.2, 0.9, cos(ang - 1.2 - vOwn * 6.0));
          float m = (1.0 - smoothstep(0.02, 0.12, vObj.y - 0.05 * side)) * smoothstep(-0.5, 0.4, mn + side * 0.6);
          float l = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.2, 0.27, 0.09) * (0.6 + 1.2 * l), clamp(m, 0.0, 0.8));
        }`);
    };
  }
  mat.customProgramCacheKey = () => `tree:${opts.lod}:${opts.flat}:${opts.sway}:${opts.through}:${RICH}:${opts.lift || 1}:${opts.autumn || 0}:${opts.wood ? 1 : 0}:${opts.moss ? 1 : 0}${LEAF_LIGHT && !opts.flat ? ':lit' : ''}`;
  return mat;
}

// The flat tree: two crossed upright pictures and one lying in the crown for views from above.
function flatGeometry(halfW) {
  const pos = [], nor = [], uv = [], col = [], sway = [], lie = [], idx = [];
  const quad = (pts, uvs, nrm, lying = 0) => {
    const o = pos.length / 3;
    for (let i = 0; i < 4; i++) {
      pos.push(...pts[i]); uv.push(...uvs[i]); col.push(1, 1, 1); sway.push(pts[i][1] * pts[i][1]); lie.push(lying);
      const n = nrm(pts[i]), l = Math.hypot(...n); nor.push(n[0] / l, n[1] / l, n[2] / l);
    }
    idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2);
  };
  const S = 2 / 3;                                   // the side view takes the left two thirds of the picture
  const side = (c, s) => quad(
    [[-halfW * c, 0, -halfW * s], [halfW * c, 0, halfW * s], [-halfW * c, 1.04, -halfW * s], [halfW * c, 1.04, halfW * s]],
    [[0, 0], [S, 0], [0, 1], [S, 1]],
    // lit like a round crown: the edge towards the sun is the bright one
    (p) => [p[0] * 2.2, 0.3 + (p[1] - 0.5) * 0.5, p[2] * 2.2]);
  side(1, 0); side(0, 1);
  quad([[-halfW, 0.6, halfW], [halfW, 0.6, halfW], [-halfW, 0.6, -halfW], [halfW, 0.6, -halfW]],
    [[S, 0], [1, 0], [S, 0.5], [1, 0.5]], (p) => [p[0], 0.9, p[2]], 1);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setAttribute('sway', new THREE.Float32BufferAttribute(sway, 1));
  geo.setAttribute('lie', new THREE.Float32BufferAttribute(lie, 1));
  geo.setIndex(idx);
  return geo;
}

// The depth such a picture was drawn with, let go once it is drawn: three.js keeps it as long as the picture, 1.5 MB of the
// card a species on every device (24 Dec 2026). (A buffer of the target that is bound comes off it as it is deleted.)
function depthGone(renderer, rt) {
  const of = renderer.properties.get(rt);
  if (!of.__webglDepthbuffer || Array.isArray(of.__webglDepthbuffer)) return;
  renderer.setRenderTarget(rt);
  renderer.getContext().deleteRenderbuffer(of.__webglDepthbuffer);
  of.__webglDepthbuffer = undefined;
}

// Photograph the close tree, unlit, from the side and from above: the picture the flat tree wears.
function snapshot(renderer, geo, map, halfW, fill) {
  const S = 512 * PX, Q = S / 2, W = S + Q, Hh = S;
  const rt = new THREE.WebGLRenderTarget(W, Hh, { depthBuffer: true });      // (no multisampling: its buffers would stay allocated for every species)
  rt.texture.minFilter = THREE.LinearMipmapLinearFilter;
  rt.texture.generateMipmaps = true;
  rt.texture.anisotropy = 4;
  const scene = new THREE.Scene();
  const mat = new THREE.MeshBasicMaterial({ map, vertexColors: true, alphaTest: 0.4, side: THREE.DoubleSide });
  // what is drawn is wholly there: a leaf's soft edge kept at 0.5 would fall under the flat tree's alphaTest as soon as
  // the picture is read from a smaller copy, and the far crowns would thin to their stems (1 Dec 2026)
  // (RICH: the picture also keeps how near each bough stood to the eye that took it, in the half of its cover that
  // nothing used, 0.5 the crown's far side and 1 its near side: the flat tree is shaded by it, DEPTH below)
  mat.onBeforeCompile = (sh) => {
    if (RICH) sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying float vNearness;').replace('#include <project_vertex>', '#include <project_vertex>\n  vNearness = clamp(0.5 + (mvPosition.z + 5.0) / 1.3, 0.0, 1.0);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', RICH ? '#include <common>\n  varying float vNearness;' : '#include <common>')
      .replace('#include <alphatest_fragment>', `#include <alphatest_fragment>\n  diffuseColor.a = ${RICH ? '0.5 + 0.5 * vNearness' : '1.0'};`);
  };
  mat.customProgramCacheKey = () => `tree-snapshot:${RICH}`;
  scene.add(new THREE.Mesh(geo, mat));
  const keep = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear };
  renderer.setRenderTarget(rt);
  renderer.autoClear = false;
  clearFill(renderer, new THREE.Color(fill[0] / 255, fill[1] / 255, fill[2] / 255).convertSRGBToLinear());
  const cam = new THREE.OrthographicCamera(-halfW, halfW, 1.04, 0, 0.1, 10);
  cam.position.set(0, 0, 5); cam.updateMatrixWorld();
  rt.viewport.set(0, 0, S, S); rt.scissor.set(0, 0, S, S); rt.scissorTest = true;
  renderer.setRenderTarget(rt);
  renderer.render(scene, cam);
  const top = new THREE.OrthographicCamera(-halfW, halfW, halfW, -halfW, 0.1, 10);
  top.position.set(0, 5, 0); top.up.set(0, 0, -1); top.lookAt(0, 0, 0); top.updateMatrixWorld();
  rt.viewport.set(S, 0, Q, Q); rt.scissor.set(S, 0, Q, Q);
  renderer.setRenderTarget(rt);
  renderer.render(scene, top);
  rt.viewport.set(0, 0, W, Hh); rt.scissorTest = false;
  depthGone(renderer, rt);
  renderer.setRenderTarget(keep.target);
  renderer.setClearColor(keep.color, keep.alpha);
  renderer.autoClear = keep.auto;
  mat.dispose();
  return rt.texture;
}

// The six species, by their numbers in scenery.js. Each: atlas painter, leaf colour, close-tree
// builder, half width of the flat picture (unit tree), wind, and how much sun the foliage lets through.
const dome = (t) => Math.pow(Math.sin(Math.PI * Math.pow(t, 0.8)), 0.6);
const SPECIES = {
  // lime or maple: a full, even, rounded crown
  0: {
    fill: [50, 86, 34], halfW: 0.62, sway: 0.13, through: 0.3, autumn: 0.4,
    draw(g) {
      cells(g, (g2, x, y, v) => leafClump(g2, x, y, v, { seed: 11, shape: 'lime', size: [11, 6], hue: [80, 24], light: [17, 23], sat: [32, 16], twigs: 22, loose: 190 }));
      furrowBark(g, BARK, 224, AH, 71, '#5b5149', '26,22,20', '150,138,122');
      furrowBark(g, DARK, 224, AH, 72, '#3d342f', '14,12,12', '120,104,92');
    },
    geo: () => crownGeometry({ H: 15, C: 9, seed: 101, base: 3.6, maxR: 4.0, profile: dome, lumpy: 0.07, lean: 0.4, stemR: 0.26, stemTop: 0.7, lift: 0.25,
      stemShade: (y) => (y < 0.4 ? 0.55 : 0.85), limbs: 9, rise: 0.75, droop: 0.3, limbR: 0.09, shell: 78, inner: 16, card: [3.0, 0.9] }),
  },
  // silver birch
  1: {
    fill: [58, 92, 36], halfW: 0.5, sway: 0.16, through: 0.3, autumn: 0.55,
    draw(g) { cells(g, birchTwig); birchBark(g, BARK, 224, AH); darkBark(g, DARK, 224, AH); },
    geo: birchGeometry,
  },
  // oak: low, wide and lumpy on a thick stem, heavy crooked limbs
  2: {
    fill: [42, 72, 30], halfW: 0.68, sway: 0.09, through: 0.24, autumn: 0.22,
    draw(g) {
      cells(g, (g2, x, y, v) => leafClump(g2, x, y, v, { seed: 23, shape: 'oak', size: [13, 6], hue: [76, 22], light: [14, 20], sat: [28, 16], twigs: 20, loose: 170 }));
      furrowBark(g, BARK, 224, AH, 81, '#4a4038', '16,13,12', '128,116,100');
      furrowBark(g, DARK, 224, AH, 82, '#372e29', '12,10,10', '104,92,80');
    },
    geo: () => crownGeometry({ H: 14, C: 11, seed: 202, base: 3.0, maxR: 5.0, profile: (t) => Math.pow(Math.sin(Math.PI * Math.pow(t, 0.62)), 0.5), lumpy: 0.16, lean: 0.5, stemR: 0.4, stemTop: 0.55, lift: 0.2,
      stemShade: (y) => (y < 0.4 ? 0.5 : 0.8), limbs: 8, rise: 0.5, droop: 0.2, limbR: 0.16, crook: 0.12, shell: 86, inner: 18, card: [3.5, 1.0] }),
  },
  // poplar: a tall narrow column, limbs swept up against the stem
  3: {
    fill: [48, 84, 36], halfW: 0.4, sway: 0.2, through: 0.32, autumn: 0.35,
    draw(g) {
      cells(g, (g2, x, y, v) => leafClump(g2, x, y, v, { seed: 37, shape: 'poplar', size: [10, 5], hue: [84, 24], light: [18, 22], sat: [30, 16], twigs: 24, loose: 200 }));
      furrowBark(g, BARK, 224, AH, 91, '#716d5f', '34,32,28', '170,166,148');
      furrowBark(g, DARK, 224, AH, 92, '#4a463c', '20,18,16', '130,124,108');
    },
    geo: () => crownGeometry({ H: 22, C: 6, seed: 303, base: 2.2, maxR: 1.35, profile: (t) => Math.pow(Math.sin(Math.PI * Math.pow(t, 0.55)), 0.45), lean: 0.15, stemR: 0.24, stemTop: 0.9, lift: 0.3,
      stemShade: (y) => (y < 0.4 ? 0.55 : 0.85), limbs: 10, rise: 2.4, droop: 0.1, limbR: 0.06, shell: 84, inner: 10, card: [2.1, 0.7], squat: 1.25 }),
  },
  // Norway spruce
  4: {
    fill: [30, 58, 36], halfW: 0.56, sway: 0.07, through: 0.14, lift: 1.3,
    draw(g) {
      cells(g, SPRAY_PIC && SPRAY_PIC.ready ? photoSpray : RICH && !/[?&]spray=0/.test(location.search) ? spruceSpray : spruceBough);
      if (SPRAY_PIC) { console.log(SPRAY_PIC.ready ? 'spruce: photographed sprays' : 'spruce: photo not ready, painted sprays'); SPRAY_PIC.ready = false; SPRAY_PIC.shades = null; }   // (painted once: let the photo go)
      furrowBark(g, BARK, 224, AH, 61, '#5a4840', '24,18,16', '140,118,104', 260);
      furrowBark(g, DARK, 224, AH, 62, '#3a2e2a', '14,11,10', '110,92,82', 160);
    },
    geo: () => spruceGeometry(false, WOOD_GROWN), wood: WOOD_GROWN,
  },
  // Scots pine: a long bare stem, orange towards the top, under a flat ragged crown
  5: {
    fill: [44, 72, 48], halfW: 0.6, sway: 0.1, through: 0.14, lift: 1.55,
    draw(g) {
      cells(g, RICH ? pineBough : pineTufts);
      furrowBark(g, BARK, 224, AH, 51, '#a8643c', '60,30,18', '214,150,96', 420);
      furrowBark(g, DARK, 224, AH, 52, '#8a5234', '48,24,16', '190,128,84', 300);
    },
    geo: () => crownGeometry({ H: 20, C: 8, seed: 404, base: 10.5, maxR: 3.7, profile: (t) => Math.pow(Math.sin(Math.PI * Math.pow(t, 1.5)), 0.45), lumpy: RICH ? 0.42 : 0.25, lean: 0.6, stemR: 0.3, stemTop: 0.9, lift: 0.35,
      // grey and plated below, the orange showing from half way up
      stemShade: (y) => (y < 0.4 ? 0.35 : y < 9 ? 0.45 + 0.05 * y : 1), limbs: RICH ? 11 : 8, rise: 0.5, droop: 0.4, limbR: RICH ? 0.17 : 0.13, crook: 0.18, shell: RICH ? 44 : 58, inner: RICH ? 3 : 10, card: [3.3, 1.0], squat: 0.72 }),
  },
  // the spruce by the lap's road in Tallinn (scenery.js ROADSIDE): the spruce's own pictures, its lower stem bare
  6: {
    fill: [30, 58, 36], halfW: 0.56, sway: 0.07, through: 0.14, like: 4, tallinn: true,
    geo: () => spruceGeometry(true),
  },
};

// Returns species { n: { near, nearMat, far, farMat } } keyed by the species numbers of scenery.js,
// update(time) to move the wind, setLod(m) to move the distance where the flat picture takes over, and
// bush() for a hand-placed bush.
// only: a list of species to build (the lab page); cards false leaves out the close trees; px: see PX.
export function createRealTrees(renderer, { cards = true, lod = LOD, only = null, imp = false, px = 1 } = {}) {
  PX = px;
  const uniforms = { uTime: { value: 0 }, uLod: { value: lod } };
  const species = {}, atlases = {}, pictures = {}, young = {};
  let impGeo = null;
  for (const id in SPECIES) {
    if (only && !only.includes(+id)) continue;
    const sp = SPECIES[id];
    if (sp.tallinn && !TALLINN) continue;
    // (like: the foliage and bark of another species, already made)
    const atlas = sp.like != null && atlases[sp.like] ? atlases[sp.like] : makeAtlas(sp.draw || SPECIES[sp.like].draw, sp.fill);
    atlases[id] = atlas;
    const near = sp.geo();
    const picture = snapshot(renderer, near, atlas, sp.halfW, sp.fill);
    pictures[id] = picture;
    // (far trees from every side: the species' views baked now, while the page starts)
    const im = imp && cards && lod ? bakeImpostor(renderer, near, atlas, { halfW: sp.halfW, fill: sp.fill, rich: RICH }) : null;
    species[id] = {
      imp: im ? { geo: (impGeo ||= impostorGeometry()), mat: treeTone(impostorMaterial(im, uniforms, { through: sp.through, rich: RICH, lift: RICH && sp.lift || 1, tierNear: TIER_NEAR, tier3: [TIER3_SEEN * 150 / IMP_LEAFY, TIER3_MIN], tone: IMP_TONE[id] ?? IMP_TONE_ELSE }), 'imp') } : null,
      near: cards ? near : null, half: sp.halfW,
      stem: near.userData.stem,
      nearMat: treeMaterial(atlas, uniforms, { alphaTest: 0.4, lod: lod ? 1 : 0, sway: sp.sway, through: sp.through, lift: RICH && sp.lift || 1, autumn: AUTUMN && sp.autumn || 0, flat: false, moss: MOSS, wood: !!sp.wood && !!lod }),
      far: flatGeometry(sp.halfW),
      // where there are no close trees to take over, the flat one is drawn at every distance
      farMat: treeMaterial(picture, uniforms, { alphaTest: 0.45, lod: cards && lod ? -1 : 0, sway: sp.sway * 0.6, through: sp.through, lift: RICH && sp.lift || 1, autumn: AUTUMN && sp.autumn || 0, flat: true }),
      // for a hand-placed tree that is always drawn in full (the row on the start straight)
      soloMat: treeMaterial(atlas, uniforms, { alphaTest: 0.4, lod: 0, sway: sp.sway, through: sp.through, lift: RICH && sp.lift || 1, autumn: AUTUMN && sp.autumn || 0, flat: false, moss: MOSS }),
    };
    if (!cards) { near.dispose(); atlas.dispose(); }
  }
  // a leafy bush in the lime's foliage: a mesh in metres, foot at its origin
  let bushGeo = null;
  const bush = () => (species[0] ? new THREE.Mesh((bushGeo ||= bushGeometry()), species[0].soloMat) : null);
  // the unit lump that hedges and bushes from the map data are built of, in the same foliage
  let lumpGeo = null;
  const lump = () => (species[0] ? { geometry: (lumpGeo ||= lumpGeometry()), material: species[0].soloMat } : null);
  // a young tree of species `id`: its flat picture's two crossed sheets (6 triangles) drawn at every distance, for
  // many small copies at a wood's edge (src/world/rpl/undergrowth.js). The species' own picture; one material each.
  const sapling = (id) => (species[id] ? { geometry: species[id].far, material: (young[id] ||= treeMaterial(pictures[id], uniforms, { alphaTest: 0.45, lod: 0, sway: SPECIES[id].sway * 0.5, through: SPECIES[id].through, lift: RICH && SPECIES[id].lift || 1, autumn: AUTUMN && SPECIES[id].autumn || 0, flat: true })) } : null);
  return { species, bush, lump, sapling, imp: !!impGeo, update(t) { uniforms.uTime.value = t; }, setLod(m) { uniforms.uLod.value = m; } };
}
