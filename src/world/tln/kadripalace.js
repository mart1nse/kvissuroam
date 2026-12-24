// Kadriorg palace by hand (Martin, 30 Nov 2026: "extremely high quality to kadrioru loss, both sides of it"), from
// Kaupo Kalda's drone photos of September 2020 (the Weizenbergi front head on, the south wing from the south-west, the
// whole from above and from both ends), the Maa-amet orthophoto (to measure, nothing pasted) and the LOD2 model's
// heights. The map's own blocks are hidden (palace 993, its porch 1359, the pavilions 1041 and 1023 in '-4_5'); their
// footprints and roofs stay in the map's solids, so everything here stands on the same lines.
//   - the main block, 37.2 x 14 m, on the low Weizenbergi side three storeys: the red ground floor, the piano nobile
//     and the upper floor under a giant order of white pilasters with gold capitals, 11 window bays (4, the centre
//     risalit of 3, 4): cream panels with red arches, gold shells over the main windows, red aprons under the upper
//     ones; the porch of four columns carrying the balcony, three doors under it; the arched centre door and the
//     oculus over it; frieze, cornice and the attic balustrade; the copper hip roof with the curved baroque gable
//     front and back, oval dormers, chimneys and the two flag poles with gold balls;
//   - the two wings reaching to the garden and, between them, the great hall in one tall storey of arched French
//     windows under the balustraded terrace, the landing and steps down into the flower garden, cones in white boxes;
//   - the side pavilions, red with white pilasters under hipped roofs with dormers;
//   - on the Weizenbergi side the forecourt: the retaining walls with their balustrades and the mascaron niches
//     between the palace and the pavilions, the clipped trees above them, the triple lanterns, the white planters
//     and benches before the front.
// One painted atlas (window bays in metres, 48 px a metre times paintScale), one copper texture for the roofs; the
// balusters, lanterns and trees are a second mesh drawn only within 420 m. Built in steps through the work queue when
// the car comes within 600 m.
// On a page with TLN_PREVIEW (live since 24 Dec 2026) all of it is Blender's instead (kadriblend.js); this stands there only if its file fails.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { addHouseColours, leafyPlants } from '../streetkit.js';
import { TLN_PREVIEW } from '../../city.js';
import { askBake } from './bake.js';
import { kadriBuild, kadriGround, kadriSolids } from './kadriblend.js';
import { O, A, B, L, YAW, lin, atlas, Kit, balustrade } from './kadrimesh.js';

const KEY = '-4_5', X0 = -3360, Z0 = 2400;
const HIDE = [
  { base: 993, x: -3115.6, z: 2772.9, reach: 34 },     // the palace
  { base: 1359, x: -3123.4, z: 2767.1, reach: 8 },     // its porch
  { base: 1041, x: -3135.2, z: 2829.3, reach: 20 },    // the south pavilion
  { base: 1023, x: -3095.1, z: 2715.2, reach: 20 },    // the north pavilion
];
export function kadripalaceWalls(walls) {
  if (!walls || !walls.sectors) return;
  const a = walls.sectors[KEY] || [], extra = ((walls.extra ||= {})[KEY] ||= {}), fresh = [];
  for (const e of HIDE) {
    let seen = false;
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] === e.base && Math.hypot(a[i + 1] / 10 + X0 - e.x, a[i + 2] / 10 + Z0 - e.z) < 30) { extra[i / 4] = { ...(extra[i / 4] || {}), reach: e.reach, hide: true }; seen = true; }
    }
    if (!seen) fresh.push({ base: e.base, x: e.x, z: e.z, wall: 0xc25a3c, reach: e.reach, hide: true });
  }
  addHouseColours(walls, KEY, X0, Z0, fresh);
}

// ---------------------------------------------------------------- colours
const HEX = {
  red: 0xc25a3c, red2: 0xa94a31, cream: 0xf1d9ab, white: 0xf6f1e6, white2: 0xe3dccd, gold: 0xe3b23c, plinth: 0xb9a799,
  copper: 0x6aa892, copper2: 0x5a9682, pipe: 0x3f6a35, terrace: 0xcdc8bd, step: 0xc9c2b6, iron: 0x26282b, glass: 0x2c333d,
  box: 0xf3f1ec, cone: 0x2f5a2e, leaf: 0x3c6a33, trunk: 0x5a4636, wood: 0x8a6a4a, lamp: 0xf3e9c8,
};
const COL = Object.fromEntries(Object.entries(HEX).map(([k, v]) => [k, lin(v)]));
const CSS = Object.fromEntries(Object.entries(HEX).map(([k, v]) => [k, '#' + v.toString(16).padStart(6, '0')]));

// ---------------------------------------------------------------- painting (metres, y up from the tile's foot)
function glazing(g, x, y, w, h, cols, rows, arch = 0) {
  const path = () => {
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.lineTo(x + w, y + h);
    if (arch) g.ellipse(x + w / 2, y + h, w / 2, arch, 0, 0, Math.PI, false); else g.lineTo(x, y + h);
    g.closePath();
  };
  const gr = g.createLinearGradient(0, y, 0, y + h + arch);
  gr.addColorStop(0, '#262c35'); gr.addColorStop(0.55, '#3c4652'); gr.addColorStop(1, '#7d8c99');
  path(); g.fillStyle = gr; g.fill();
  g.save(); path(); g.clip();
  // a curtain's pale edge inside, and the sky's light on the upper panes
  g.fillStyle = 'rgba(235,225,205,0.18)'; g.fillRect(x, y, w * 0.18, h); g.fillRect(x + w * 0.82, y, w * 0.18, h);
  g.strokeStyle = '#eee8dc'; g.lineWidth = 0.05;
  for (let i = 1; i < cols; i++) { g.beginPath(); g.moveTo(x + (w * i) / cols, y); g.lineTo(x + (w * i) / cols, y + h + arch); g.stroke(); }
  for (let j = 1; j < rows; j++) { g.beginPath(); g.moveTo(x, y + (h * j) / rows); g.lineTo(x + w, y + (h * j) / rows); g.stroke(); }
  if (arch) for (let i = 1; i < 4; i++) { const t = (Math.PI * i) / 4; g.beginPath(); g.moveTo(x + w / 2, y + h); g.lineTo(x + w / 2 + Math.cos(t) * w, y + h + Math.sin(t) * arch * 2); g.stroke(); }
  // the shadow under the lintel
  g.fillStyle = 'rgba(0,0,0,0.25)'; g.fillRect(x, y + h + arch - 0.08, w, 0.08);
  g.restore();
  g.lineWidth = 0.07; g.strokeStyle = '#f4efe4'; path(); g.stroke();
}
// a white casing round an opening, with its shadow to the right and below
function casing(g, x, y, w, h, t, arch = 0, ears = false) {
  g.fillStyle = 'rgba(60,30,20,0.25)';
  g.fillRect(x - t + 0.05, y - t - 0.05, w + 2 * t, h + 2 * t);
  g.fillStyle = CSS.white;
  g.beginPath(); g.moveTo(x - t, y - t); g.lineTo(x + w + t, y - t); g.lineTo(x + w + t, y + h);
  if (arch) g.ellipse(x + w / 2, y + h, w / 2 + t, arch + t, 0, 0, Math.PI, false); else { g.lineTo(x + w + t, y + h + t); g.lineTo(x - t, y + h + t); }
  g.closePath(); g.fill();
  if (ears) { g.fillRect(x - t - 0.1, y + h - 0.05, 0.12, t + 0.05); g.fillRect(x + w + t - 0.02, y + h - 0.05, 0.12, t + 0.05); }
  g.strokeStyle = 'rgba(150,130,110,0.6)'; g.lineWidth = 0.025; g.strokeRect(x - t * 0.45, y - t * 0.45, w + t * 0.9, arch ? h : h + t * 0.9);
}
function shell(g, x, y, r) {
  for (let i = 0; i < 7; i++) {
    const a0 = (Math.PI * i) / 7, a1 = (Math.PI * (i + 1)) / 7;
    g.beginPath(); g.moveTo(x, y - r * 0.15); g.arc(x, y, r, a0, a1); g.closePath();
    g.fillStyle = i % 2 ? '#e8bd47' : '#d9a92f'; g.fill();
  }
  g.strokeStyle = '#a97c1c'; g.lineWidth = 0.02;
  for (let i = 0; i <= 7; i++) { const t = (Math.PI * i) / 7; g.beginPath(); g.moveTo(x, y - r * 0.15); g.lineTo(x + Math.cos(t) * r, y + Math.sin(t) * r); g.stroke(); }
  g.beginPath(); g.ellipse(x, y - r * 0.15, r * 0.35, r * 0.2, 0, 0, Math.PI * 2); g.fillStyle = '#c9961f'; g.fill();
}
function balusterPanel(g, cx, y, w, h, bg) {
  g.fillStyle = CSS.white; g.fillRect(cx - w / 2, y, w, h);
  g.fillStyle = bg;
  const n = 5, gw = (w - 0.2) / n;
  for (let i = 0; i < n; i++) {
    const x = cx - w / 2 + 0.1 + i * gw + gw * 0.18, ww = gw * 0.64;
    g.beginPath(); g.moveTo(x, y + 0.1); g.lineTo(x + ww, y + 0.1); g.lineTo(x + ww * 0.85, y + h * 0.5); g.lineTo(x + ww, y + h - 0.1); g.lineTo(x, y + h - 0.1); g.lineTo(x + ww * 0.15, y + h * 0.5); g.closePath(); g.fill();
  }
  g.strokeStyle = 'rgba(120,100,80,0.5)'; g.lineWidth = 0.02; g.strokeRect(cx - w / 2, y, w, h);
}
const wallShade = (g, w, h) => {
  // the light falls from above: a little darker at the foot, a soft shadow under the cornice
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, 'rgba(60,30,20,0.10)'); gr.addColorStop(0.85, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(40,20,10,0.12)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
};

// side bays of the main floor (14.1 to 18.7): cream (side sections) or red (the risalit)
function mainBay(kind, what) {
  return (g, w, h) => {
    const bg = kind === 'red' ? CSS.red : CSS.cream, cx = w / 2;
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // a red arch behind the hood (on the cream), a darker one on the red
    g.fillStyle = kind === 'red' ? CSS.red2 : CSS.red;
    g.beginPath(); g.moveTo(cx - 1.0, 3.05); g.lineTo(cx - 1.0, 3.45); g.ellipse(cx, 3.45, 1.0, 0.75, 0, Math.PI, 0, true); g.lineTo(cx + 1.0, 3.05); g.closePath(); g.fill();
    if (what !== 'door') balusterPanel(g, cx, 0.1, 1.5, 0.85, bg);
    const y0 = what === 'door' ? 0.08 : 1.15, wh = 3.3 - y0;
    if (what === 'blind') {
      casing(g, cx - 0.62, y0, 1.24, wh, 0.13);
      g.fillStyle = kind === 'red' ? '#b8553a' : '#e9cf9c'; g.fillRect(cx - 0.62, y0, 1.24, wh);
      g.strokeStyle = 'rgba(120,80,50,0.35)'; g.lineWidth = 0.04; g.strokeRect(cx - 0.5, y0 + 0.12, 1.0, wh - 0.24);
    } else {
      casing(g, cx - 0.62, y0, 1.24, wh, 0.13);
      glazing(g, cx - 0.62, y0, 1.24, wh, 2, what === 'door' ? 6 : 4);
    }
    // the hood: a white segmental arch with the gold shell
    g.fillStyle = CSS.white;
    g.beginPath(); g.moveTo(cx - 0.85, 3.3); g.lineTo(cx + 0.85, 3.3); g.lineTo(cx + 0.85, 3.5); g.ellipse(cx, 3.5, 0.85, 0.42, 0, 0, Math.PI, false); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(140,110,80,0.6)'; g.lineWidth = 0.03; g.beginPath(); g.ellipse(cx, 3.5, 0.72, 0.3, 0, 0, Math.PI, false); g.stroke();
    shell(g, cx, 3.62, 0.27);
    wallShade(g, w, h);
  };
}
// the upper floor (18.7 to 22.1)
function upperBay(kind, what) {
  return (g, w, h) => {
    const bg = kind === 'red' ? CSS.red : CSS.cream, cx = w / 2;
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // the apron under the window: red with a curved foot (darker on the red)
    g.fillStyle = kind === 'red' ? CSS.red2 : CSS.red;
    g.beginPath(); g.moveTo(cx - 0.78, 0.78); g.lineTo(cx - 0.78, 0.45); g.quadraticCurveTo(cx - 0.4, 0.05, cx, 0.12); g.quadraticCurveTo(cx + 0.4, 0.05, cx + 0.78, 0.45); g.lineTo(cx + 0.78, 0.78); g.closePath(); g.fill();
    g.fillStyle = CSS.white; g.fillRect(cx - 0.75, 0.74, 1.5, 0.1);
    if (what === 'blind') {
      casing(g, cx - 0.57, 0.86, 1.14, 1.9, 0.12, 0, true);
      g.fillStyle = kind === 'red' ? '#b8553a' : '#e9cf9c'; g.fillRect(cx - 0.57, 0.86, 1.14, 1.9);
    } else {
      casing(g, cx - 0.57, 0.86, 1.14, 1.9, 0.12, 0, true);
      glazing(g, cx - 0.57, 0.86, 1.14, 1.9, 2, 3);
    }
    g.fillStyle = CSS.white; g.fillRect(cx - 0.8, 2.86, 1.6, 0.12);
    g.fillStyle = kind === 'red' ? CSS.red2 : CSS.red; g.fillRect(cx - 0.65, 2.98, 1.3, 0.08);
    wallShade(g, w, h);
  };
}
// the ground floor of the Weizenbergi side (10.0 to 14.1): red
function groundBay(g, w, h) {
  const cx = w / 2;
  g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
  g.fillStyle = CSS.plinth; g.fillRect(0, 0, w, 0.38);
  casing(g, cx - 0.64, 0.85, 1.28, 2.15, 0.14);
  glazing(g, cx - 0.64, 0.85, 1.28, 2.15, 2, 4);
  g.fillStyle = CSS.white; g.fillRect(cx - 0.82, 0.7, 1.64, 0.12); g.fillRect(cx - 0.8, 3.14, 1.6, 0.14);
  wallShade(g, w, h);
}
// a door under the porch: arched, grey-blue leaves glazed above
function porchDoor(g, w, h) {
  const cx = w / 2;
  g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
  g.fillStyle = CSS.plinth; g.fillRect(0, 0, w, 0.38);
  casing(g, cx - 0.72, 0.35, 1.44, 2.55, 0.16, 0.55);
  g.fillStyle = '#8b95a0'; g.fillRect(cx - 0.72, 0.35, 1.44, 1.1);
  g.strokeStyle = '#6c7680'; g.lineWidth = 0.04;
  for (const x of [cx - 0.55, cx + 0.07]) { g.strokeRect(x, 0.5, 0.48, 0.38); g.strokeRect(x, 0.98, 0.48, 0.38); }
  glazing(g, cx - 0.72, 1.45, 1.44, 1.45, 2, 3, 0.55);
  g.fillStyle = '#6c7680'; g.fillRect(cx - 0.025, 0.35, 0.05, 1.1);
  wallShade(g, w, h);
}
// the centre of the main floor: the arched doorway onto the balcony, its fanlight grille and a big gold shell
function centreMain(g, w, h) {
  const cx = w / 2;
  g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
  g.fillStyle = CSS.white; g.fillRect(cx - 1.25, 0, 2.5, 4.3);
  g.fillStyle = CSS.red2; g.fillRect(cx - 1.05, 0, 2.1, 4.05);
  casing(g, cx - 0.78, 0.05, 1.56, 2.95, 0.15, 0.78);
  glazing(g, cx - 0.78, 0.05, 1.56, 2.95, 2, 5, 0.78);
  // the fanlight's iron scrolls
  g.strokeStyle = '#1e2126'; g.lineWidth = 0.035;
  for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(cx, 3.0, 0.18 + i * 0.13, 0, Math.PI); g.stroke(); }
  shell(g, cx, 4.05, 0.42);
  wallShade(g, w, h);
}
// the centre of the upper floor: the oculus in its white frame, a gold garland under it
function centreUpper(g, w, h) {
  const cx = w / 2, cy = 1.85;
  g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
  g.fillStyle = CSS.white; g.fillRect(cx - 1.1, 0.35, 2.2, 2.8);
  g.fillStyle = CSS.red2; g.fillRect(cx - 0.95, 0.5, 1.9, 2.5);
  g.beginPath(); g.arc(cx, cy, 0.78, 0, Math.PI * 2); g.fillStyle = CSS.white; g.fill();
  g.beginPath(); g.arc(cx, cy, 0.6, 0, Math.PI * 2);
  const gr = g.createLinearGradient(0, cy - 0.6, 0, cy + 0.6); gr.addColorStop(0, '#2a313b'); gr.addColorStop(1, '#7f8e9b');
  g.fillStyle = gr; g.fill();
  g.strokeStyle = '#eee8dc'; g.lineWidth = 0.05;
  for (let i = 0; i < 4; i++) { const t = (i * Math.PI) / 4; g.beginPath(); g.moveTo(cx + Math.cos(t) * 0.6, cy + Math.sin(t) * 0.6); g.lineTo(cx - Math.cos(t) * 0.6, cy - Math.sin(t) * 0.6); g.stroke(); }
  g.beginPath(); g.arc(cx, cy, 0.3, 0, Math.PI * 2); g.stroke();
  // garland and the keystone
  g.strokeStyle = CSS.gold; g.lineWidth = 0.1;
  g.beginPath(); g.moveTo(cx - 0.75, 0.95); g.quadraticCurveTo(cx, 0.55, cx + 0.75, 0.95); g.stroke();
  g.fillStyle = CSS.white; g.fillRect(cx - 0.14, cy + 0.6, 0.28, 0.35);
  shell(g, cx, cy + 1.0, 0.2);
  wallShade(g, w, h);
}
// the great hall's arched French windows (13.3 to 19.1)
function hallBay(door) {
  return (g, w, h) => {
    const cx = w / 2, ww = door ? 1.8 : 1.5;
    g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
    g.fillStyle = CSS.plinth; g.fillRect(0, 0, w, 0.8);
    casing(g, cx - ww / 2, 0.8, ww, 3.25, 0.15, 0.55);
    glazing(g, cx - ww / 2, 0.8, ww, 3.25, 2, 6, 0.55);
    if (door) { g.fillStyle = '#8b95a0'; g.fillRect(cx - ww / 2, 0.8, ww, 0.7); }
    shell(g, cx, 4.62, door ? 0.34 : 0.25);
    wallShade(g, w, h);
  };
}
// the pavilions: red, white framed windows with ears and a keystone
function pavBay(what) {
  return (g, w, h) => {
    const cx = w / 2;
    g.fillStyle = CSS.red; g.fillRect(0, 0, w, h);
    if (what === 'low') {
      casing(g, cx - 0.55, 1.2, 1.1, 1.35, 0.12);
      glazing(g, cx - 0.55, 1.2, 1.1, 1.35, 2, 2);
      g.fillStyle = CSS.plinth; g.fillRect(0, 0, w, 0.45);
    } else if (what === 'door') {
      casing(g, cx - 0.7, 0.3, 1.4, 2.8, 0.14, 0, true);
      g.fillStyle = '#7d6a55'; g.fillRect(cx - 0.7, 0.3, 1.4, 1.6);
      g.strokeStyle = '#5d4c3c'; g.lineWidth = 0.04; for (const x of [cx - 0.6, cx + 0.05]) { g.strokeRect(x, 0.45, 0.55, 0.6); g.strokeRect(x, 1.15, 0.55, 0.6); }
      glazing(g, cx - 0.7, 1.9, 1.4, 1.2, 2, 2);
      g.fillStyle = CSS.white; g.fillRect(cx - 0.16, 3.2, 0.32, 0.35);
    } else {
      casing(g, cx - 0.65, 0.95, 1.3, 2.3, 0.13, 0, true);
      glazing(g, cx - 0.65, 0.95, 1.3, 2.3, 2, 4);
      g.fillStyle = CSS.white; g.fillRect(cx - 0.8, 0.8, 1.6, 0.12); g.fillRect(cx - 0.15, 3.35, 0.3, 0.32);
    }
    wallShade(g, w, h);
  };
}
// the oval dormer's face
function ovalFace(g, w, h) {
  g.fillStyle = CSS.copper2; g.fillRect(0, 0, w, h);
  g.beginPath(); g.ellipse(w / 2, h * 0.45, 0.42, 0.34, 0, 0, Math.PI * 2); g.fillStyle = CSS.white; g.fill();
  g.beginPath(); g.ellipse(w / 2, h * 0.45, 0.32, 0.25, 0, 0, Math.PI * 2); g.fillStyle = '#353c46'; g.fill();
  g.strokeStyle = '#eee8dc'; g.lineWidth = 0.04; g.beginPath(); g.moveTo(w / 2, h * 0.45 - 0.25); g.lineTo(w / 2, h * 0.45 + 0.25); g.stroke();
}
// the forecourt's retaining walls: cream panels framed in white over a red foot, and one with the mascaron
function terracePanel(mask) {
  return (g, w, h) => {
    g.fillStyle = '#efd8a4'; g.fillRect(0, 0, w, h);
    g.fillStyle = CSS.red; g.fillRect(0, 0, w, 0.55);
    g.fillStyle = CSS.white; g.fillRect(0, 0.55, w, 0.1); g.fillRect(0, 0, 0.28, h); g.fillRect(w - 0.28, 0, 0.28, h);
    g.strokeStyle = CSS.white; g.lineWidth = 0.1; g.strokeRect(0.55, 0.95, w - 1.1, h - 1.35);
    g.strokeStyle = 'rgba(120,90,60,0.35)'; g.lineWidth = 0.025; g.strokeRect(0.62, 1.02, w - 1.24, h - 1.49);
    if (mask) {
      const cx = w / 2, cy = h * 0.58;
      g.beginPath(); g.ellipse(cx, cy, 0.26, 0.34, 0, 0, Math.PI * 2); g.fillStyle = '#8e8a82'; g.fill();
      g.fillStyle = '#6d6a64'; g.fillRect(cx - 0.12, cy + 0.06, 0.07, 0.05); g.fillRect(cx + 0.05, cy + 0.06, 0.07, 0.05);
      g.beginPath(); g.ellipse(cx, cy - 0.16, 0.08, 0.05, 0, 0, Math.PI * 2); g.fillStyle = '#3d3b38'; g.fill();
      g.strokeStyle = 'rgba(70,110,130,0.5)'; g.lineWidth = 0.05; g.beginPath(); g.moveTo(cx, cy - 0.2); g.lineTo(cx, 0.75); g.stroke();
    }
    wallShade(g, w, h);
  };
}

const TILES = {
  g: { w: 2.8, h: 4.1, bg: CSS.red, paint: groundBay },
  pd: { w: 2.8, h: 4.1, bg: CSS.red, paint: porchDoor },
  pc: { w: 3.2, h: 4.1, bg: CSS.red, paint: porchDoor },
  sm: { w: 2.8, h: 4.6, bg: CSS.cream, paint: mainBay('cream', 'win') },
  bm: { w: 2.8, h: 4.6, bg: CSS.cream, paint: mainBay('cream', 'blind') },
  dm: { w: 2.8, h: 4.6, bg: CSS.cream, paint: mainBay('cream', 'door') },
  rm: { w: 2.8, h: 4.6, bg: CSS.red, paint: mainBay('red', 'win') },
  cm: { w: 3.2, h: 4.6, bg: CSS.red, paint: centreMain },
  su: { w: 2.8, h: 3.4, bg: CSS.cream, paint: upperBay('cream', 'win') },
  bu: { w: 2.8, h: 3.4, bg: CSS.cream, paint: upperBay('cream', 'blind') },
  ru: { w: 2.8, h: 3.4, bg: CSS.red, paint: upperBay('red', 'win') },
  cu: { w: 3.2, h: 3.4, bg: CSS.red, paint: centreUpper },
  hd: { w: 2.8, h: 5.8, bg: CSS.red, paint: hallBay(false) },
  hc: { w: 3.2, h: 5.8, bg: CSS.red, paint: hallBay(true) },
  pw: { w: 3.2, h: 4.4, bg: CSS.red, paint: pavBay('win') },
  pdr: { w: 3.2, h: 4.4, bg: CSS.red, paint: pavBay('door') },
  pl: { w: 3.2, h: 3.5, bg: CSS.red, paint: pavBay('low') },
  ov: { w: 1.1, h: 1.0, bg: CSS.copper2, paint: ovalFace },
  tw: { w: 3.2, h: 3.4, bg: '#efd8a4', paint: terracePanel(false) },
  tm: { w: 3.2, h: 3.4, bg: '#efd8a4', paint: terracePanel(true) },
};

// the copper roofs' own picture (repeated every 2.5 m): standing seams up the slope, cross seams, patina
function roofTexture(scale) {
  const n = Math.max(64, Math.round(256 * scale)), cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const g = cv.getContext('2d'), k = n / 2.5;
  g.fillStyle = '#ffffff'; g.fillRect(0, 0, n, n);
  let s = 11;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '210,235,225' : '120,150,140'},${0.06 + r() * 0.08})`; g.beginPath(); g.ellipse(r() * n, r() * n, (0.2 + r() * 0.5) * k, (0.1 + r() * 0.3) * k, 0, 0, 7); g.fill(); }
  for (let i = 0; i < 5; i++) {
    const x = (i * 0.5 + 0.02) * k;
    g.fillStyle = 'rgba(255,255,255,0.55)'; g.fillRect(x, 0, Math.max(1, 0.03 * k), n);
    g.fillStyle = 'rgba(40,70,60,0.35)'; g.fillRect(x + 0.03 * k, 0, Math.max(1, 0.035 * k), n);
  }
  for (let j = 0; j < 2; j++) for (let i = 0; i < 5; i++) {
    const y = ((j * 1.25 + (i % 2) * 0.62) % 2.5) * k;
    g.fillStyle = 'rgba(40,70,60,0.18)'; g.fillRect((i * 0.5 + 0.07) * k, y, 0.44 * k, Math.max(1, 0.02 * k));
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

// ---------------------------------------------------------------- the palace's plan (garden frame: a east, b south)
const F = -22.2, BK = -8.2, HB = 18.6;               // the main block: front, back, half length
const WA = -15.0, WE = -0.5, WB = 24.3;              // the wings: front, garden end, outer side
const RIS = 0.35, RB = 5.5;                          // the front risalit: how far forward, half width
const LV = { g0: 10.0, g1: 14.1, m1: 18.7, u1: 22.1, fr: 22.9, eave: 23.18, hall: 19.1, garden: 13.3 };

// a facade: items laid from its left end (as seen from outside) to its right
//   { p: w } a pilaster, { w } a stretch of plain wall, { b: w, t: { g, m, u, h } } a bay with its tiles per storey,
//   off: how far the item stands forward of the face (the risalit)
function facade(k, uv, o, items, rows, opt = {}) {
  const [a0, b0] = o.at, [da, db] = o.dir, [na, nb] = o.out;
  const P = (s, y, e) => [a0 + da * s + na * e, y, b0 + db * s + nb * e];
  const out = [na, 0, nb];
  let s = 0;
  for (const it of items) {
    const w = it.p ?? it.b ?? it.w, off = it.off || 0, s0 = s, s1 = s + w;
    if (it.b) {
      for (const r of rows) {
        const id = it.t[r.k];
        if (!id) continue;
        const y0 = r.y0, y1 = r.y1;
        k.quad(P(s0, y0, off + 0.02), P(s1, y0, off + 0.02), P(s1, y1, off + 0.02), P(s0, y1, off + 0.02), [1, 1, 1], uv[id], out);
      }
    }
    if (it.p && opt.pil) {
      // the giant order: a pilaster (two side by side when wide), its base and gold capital
      const pairs = w > 0.95 ? [[s0 + 0.04, s0 + w / 2 - 0.06], [s0 + w / 2 + 0.06, s1 - 0.04]] : [[s0 + 0.04, s1 - 0.04]];
      const [py0, py1] = opt.pil;
      for (const [q0, q1] of pairs) {
        const d = off + 0.24;
        addSlab(k, P, q0, q1, py0, py1, off, d, COL.white);
        addSlab(k, P, q0 - 0.06, q1 + 0.06, py0, py0 + 0.32, off, d + 0.05, COL.white2);
        addSlab(k, P, q0 - 0.08, q1 + 0.08, py1 - 0.34, py1, off, d + 0.08, COL.gold);
        addSlab(k, P, q0 - 0.1, q1 + 0.1, py1 - 0.1, py1, off, d + 0.1, COL.white);
      }
      if (opt.strip) {
        // the ground floor's flat strips under them, with a gold shell
        const [sy0, sy1] = opt.strip;
        addSlab(k, P, s0 + 0.06, s1 - 0.06, sy0, sy1, off, off + 0.1, COL.white);
        const m = (s0 + s1) / 2, q = P(m, sy1 - 0.55, off + 0.11);
        k.geo(SHELL, q[0], q[1], q[2], COL.gold, Math.atan2(-na, nb));
      }
    }
    s = s1;
  }
  return s;
}
// a slab on a face: from s0 to s1 along it, y0 to y1, standing e0 to e1 out of it
function addSlab(k, P, s0, s1, y0, y1, e0, e1, col) {
  const c = [P(s0, y0, e0), P(s1, y0, e0), P(s1, y0, e1), P(s0, y0, e1)], t = [P(s0, y1, e0), P(s1, y1, e0), P(s1, y1, e1), P(s0, y1, e1)];
  const mid = P((s0 + s1) / 2, (y0 + y1) / 2, (e0 + e1) / 2);
  const o = (p, q) => [(p[0] + q[0]) / 2 - mid[0], 0, (p[2] + q[2]) / 2 - mid[2]];
  k.quad(c[3], c[2], t[2], t[3], col, null, o(c[3], c[2]));
  k.quad(c[0], c[3], t[3], t[0], col, null, o(c[0], c[3]));
  k.quad(c[1], c[2], t[2], t[1], col, null, o(c[1], c[2]));
  k.quad(t[0], t[1], t[2], t[3], col, null, [0, 1, 0]);
  k.quad(c[0], c[1], c[2], c[3], col, null, [0, -1, 0]);
}
// a run of entablature along a face (frieze, cornice and its copper flashing)
function entablature(k, at, dir, out, len, y0, y1, deep = 0.45, off = 0) {
  const P = (s, y, e) => [at[0] + dir[0] * s + out[0] * e, y, at[1] + dir[1] * s + out[1] * e];
  addSlab(k, P, -0.1, len + 0.1, y0, y1 - 0.3, off, off + 0.12, COL.white);
  addSlab(k, P, -0.25, len + 0.25, y1 - 0.3, y1 - 0.05, off, off + deep, COL.white);
  addSlab(k, P, -0.3, len + 0.3, y1 - 0.05, y1 + 0.02, off, off + deep + 0.05, COL.copper2);
}
// a hip roof: eaves rectangle a0..a1 x b0..b1 at y0, ridge along a (alongA) or b at y1; into the roof kit with
// metres for the repeated copper picture
function hipRoof(r, a0, a1, b0, b1, y0, y1, alongA, col) {
  const run = alongA ? (b1 - b0) / 2 : (a1 - a0) / 2;
  let R0, R1;
  if (alongA) { const bm = (b0 + b1) / 2; R0 = [a0 + run, y1, bm]; R1 = [a1 - run, y1, bm]; } else { const am = (a0 + a1) / 2; R0 = [am, y1, b0 + run]; R1 = [am, y1, b1 - run]; }
  if (alongA ? R0[0] > R1[0] : R0[2] > R1[2]) { const m = alongA ? [(R0[0] + R1[0]) / 2, y1, R0[2]] : [R0[0], y1, (R0[2] + R1[2]) / 2]; R0 = R1 = m; }
  const E = [[a0, y0, b0], [a1, y0, b0], [a1, y0, b1], [a0, y0, b1]];
  const faces = alongA ? [[E[0], E[1], R1, R0], [E[1], E[2], R1], [E[2], E[3], R0, R1], [E[3], E[0], R0]] : [[E[0], E[1], R0], [E[1], E[2], R1, R0], [E[2], E[3], R1], [E[3], E[0], R0, R1]];
  for (const f of faces) slope(r, f, col);
}
function slope(r, f, col) {
  // texture metres: along the eave (f[0] -> f[1]) and up the slope
  const e = [f[1][0] - f[0][0], 0, f[1][2] - f[0][2]], el = Math.hypot(e[0], e[2]);
  const ex = e[0] / el, ez = e[2] / el;
  const top = f[2], up = [top[0] - f[0][0], top[1] - f[0][1], top[2] - f[0][2]];
  const along = (p) => ((p[0] - f[0][0]) * ex + (p[2] - f[0][2]) * ez) / 2.5;
  const nx = -ez, nz = ex;                                   // across the eave, in the plan
  const sl = Math.hypot(up[0] * nx + up[2] * nz, up[1]);
  const upm = (p) => { const d = (p[0] - f[0][0]) * nx + (p[2] - f[0][2]) * nz, h = p[1] - f[0][1]; return Math.hypot(d, h) / 2.5 * Math.sign(h + 1e-9) || 0; };
  const t = (p) => [along(p), upm(p)];
  const outN = [0, 1, 0];
  void sl;
  r.tri(f[0], f[1], f[2], col, t(f[0]), t(f[1]), t(f[2]), outN);
  if (f[3]) r.tri(f[0], f[2], f[3], col, t(f[0]), t(f[2]), t(f[3]), outN);
}

// the curved baroque gable: half outline in (s, y) from its foot, mirrored
function gableShape(grow) {
  const sh = new THREE.Shape(), gx = 1 + grow / 5.2, gy = 1 + grow / 3.3;
  const P = (s, y) => [s * gx, y * gy];
  const half = [[5.2, 0], [5.2, 0.95], ['q', 4.3, 1.0, 3.6, 1.2], ['q', 2.85, 1.45, 2.95, 1.95], ['q', 3.0, 2.25, 2.6, 2.3], [2.5, 2.3], [2.5, 2.95], [2.78, 2.95], [2.78, 3.1], [0.95, 3.1], ['q', 0.5, 3.55, 0, 3.55]];
  const pts = [];
  for (const h of half) pts.push(h);
  sh.moveTo(...P(-5.2, 0));
  sh.lineTo(...P(5.2, 0));
  for (const h of pts.slice(1)) { if (h[0] === 'q') sh.quadraticCurveTo(...P(h[1], h[2]), ...P(h[3], h[4])); else sh.lineTo(...P(h[0], h[1])); }
  // and back down the other side
  const back = [...pts].reverse();
  for (let i = 0; i < back.length - 1; i++) {
    const h = back[i], nxt = back[i + 1];
    const to = nxt[0] === 'q' ? [nxt[3], nxt[4]] : [nxt[0], nxt[1]];
    if (h[0] === 'q') sh.quadraticCurveTo(...P(-h[1], h[2]), ...P(-to[0], to[1]));
    else sh.lineTo(...P(-to[0], to[1]));
  }
  return sh;
}

// ---------------------------------------------------------------- the building
export function createKadripalace(scene, world, { shadows = true, touch = false } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const seg = touch ? 4 : 6;
  // no shop signs from the map on the palace and its pavilions (the museum's name boxes stood on its walls)
  const prev = world.signSkip;
  world.signSkip = (x, z) => {
    const dx = x - O[0], dz = z - O[1], a = dx * A[0] + dz * A[1], b = dx * B[0] + dz * B[1];
    return (a > -32 && a < 4 && Math.abs(b) < 70) || (prev ? prev(x, z) : false);
  };
  // the forecourt's retaining walls, the landing and the porch are solid
  const solid = [];
  const box = (a, b, w, d) => { const [x, z] = L(a, b); solid.push({ x, z, yaw: YAW, hx: w / 2, hz: d / 2 }); };
  for (const sg of [-1, 1]) {
    box(-19.2, sg * 26.55, 0.7, 15.9);
    box(-19.2, sg * 45.8, 0.7, 9.4);
    box(-17.6, sg * 37.8, 3.4, 6.8);                   // (the niche: cars keep out of it)
  }
  box(2.95, 0, 6.9, 15.6);                             // the landing and steps into the garden
  if (TLN_PREVIEW) { kadriGround(world); kadriSolids(world); } else world.addSolids(solid);
  let fine = null, blender = false;

  function* build() {
    if (TLN_PREVIEW && (blender = !!(yield* kadriBuild(scene, world, { shadows, touch })))) return;
    const s = paintScale();
    LEAFY = leafyPlants(group, shadows);
    const at = atlas(TILES, 48, s);
    yield* at.paint();
    const tex = new THREE.CanvasTexture(at.canvas);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    const roofTex = roofTexture(s);
    const mat = new THREE.MeshLambertMaterial({ map: tex, vertexColors: true });
    const rmat = new THREE.MeshLambertMaterial({ map: roofTex, vertexColors: true });
    yield 'frame';
    jobs.upload(tex);
    yield;
    jobs.upload(roofTex);
    yield;

    const uv = at.uv, k = new Kit(uv.white), f = new Kit(uv.white), r = new Kit(uv.white);
    const gH = (a, b) => world.heightAt(...L(a, b));

    // ---- the masses
    k.box(F, BK, 9.6, LV.eave, -HB, HB, COL.red);
    k.box(F - RIS, F, 9.6, LV.eave, -RB, RB, COL.red, 'a1');
    for (const sg of [-1, 1]) { const b0 = sg < 0 ? -WB : HB, b1 = sg < 0 ? -HB : WB; k.box(WA, WE, 11.0, LV.eave, b0, b1, COL.red); }
    k.box(BK, WE, 12.9, LV.hall - 0.2, -HB, HB, COL.red);
    k.box(BK, WE - 0.05, LV.hall - 0.25, LV.hall, -HB, HB, COL.terrace);
    yield;

    // ---- the Weizenbergi front: 4 bays, the risalit of 3, 4
    const S = (u, m, gg) => ({ b: 2.8, t: { g: gg ?? 'g', m, u } });
    const front = [
      { p: 0.9 }, S('su', 'sm'), S('su', 'sm'), { p: 1.0 }, S('su', 'sm'), S('su', 'sm'), { p: 1.1 },
      { b: 2.8, off: RIS, t: { g: 'pd', m: 'rm', u: 'ru' } }, { b: 3.2, off: RIS, t: { g: 'pc', m: 'cm', u: 'cu' } }, { b: 2.8, off: RIS, t: { g: 'pd', m: 'rm', u: 'ru' } },
      { p: 1.1 }, S('su', 'sm'), S('su', 'sm'), { p: 1.0 }, S('su', 'sm'), S('su', 'sm'), { p: 0.9 },
    ];
    const rowsFront = [{ k: 'g', y0: LV.g0, y1: LV.g1 }, { k: 'm', y0: LV.g1, y1: LV.m1 }, { k: 'u', y0: LV.m1, y1: LV.u1 }];
    const pilOpt = { pil: [LV.g1 + 0.2, LV.u1], strip: [LV.g0 + 0.35, LV.g1 - 0.15] };
    facade(k, uv, { at: [F, -HB], dir: [0, 1], out: [-1, 0] }, front, rowsFront, pilOpt);
    // the risalit's pilasters stand forward with it
    facade(k, uv, { at: [F, -HB], dir: [0, 1], out: [-1, 0] }, front.map((it, i) => (i === 6 || i === 10 ? { p: it.p, off: RIS } : it.p ? { w: it.p } : { w: it.b })), [], { pil: [LV.g1 + 0.2, LV.u1], strip: [LV.g0 + 0.35, LV.g1 - 0.15] });
    yield;
    // bands: under the main floor, the plinth, the entablature (the risalit's stands forward)
    entablature(k, [F, -HB], [0, 1], [-1, 0], HB - RB, LV.u1, LV.eave);
    entablature(k, [F, RB], [0, 1], [-1, 0], HB - RB, LV.u1, LV.eave);
    entablature(k, [F - RIS, -RB], [0, 1], [-1, 0], 2 * RB, LV.u1, LV.eave, 0.45);
    {
      const P = (s, y, e) => [F - e, y, -HB + s];
      addSlab(k, P, -0.1, 2 * HB + 0.1, LV.g1 - 0.18, LV.g1 + 0.2, 0, 0.16, COL.white);
      addSlab(k, P, -0.1, 2 * HB + 0.1, 9.6, LV.g0 + 0.36, 0, 0.08, COL.plinth);
      addSlab(k, P, HB - RB - 0.05, HB + RB + 0.05, LV.g1 - 0.18, LV.g1 + 0.2, RIS, RIS + 0.16, COL.white);
      addSlab(k, P, HB - RB - 0.05, HB + RB + 0.05, 9.6, LV.g0 + 0.36, RIS, RIS + 0.08, COL.plinth);
      // the downpipes
      for (const b of [-17.7, -5.6, 5.6, 17.7]) k.geo(PIPE, F - (Math.abs(b) < 6 ? RIS : 0) - 0.3, LV.g0, b, COL.pipe);
    }
    yield;

    // ---- the main block's ends, the wings
    const ends = [
      // the main block's ends (low side: the ground floor shows where the forecourt is low)
      { at: [-15.0, -HB], dir: [-1, 0], out: [0, -1], items: [{ p: 0.7 }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { b: 2.8, t: { m: 'sm', u: 'su', g: 'g' } }, { p: 0.9 }] },
      { at: [F, HB], dir: [1, 0], out: [0, 1], items: [{ p: 0.9 }, { b: 2.8, t: { m: 'sm', u: 'su', g: 'g' } }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { p: 0.7 }] },
      // the wings' fronts towards Weizenbergi
      { at: [WA, -WB], dir: [0, 1], out: [-1, 0], items: [{ p: 0.9 }, { w: 0.65 }, { b: 2.8, t: { m: 'sm', u: 'su' } }, { w: 0.65 }, { p: 0.7 }] },
      { at: [WA, HB], dir: [0, 1], out: [-1, 0], items: [{ p: 0.7 }, { w: 0.65 }, { b: 2.8, t: { m: 'sm', u: 'su' } }, { w: 0.65 }, { p: 0.9 }] },
      // the wings' outer sides (the south one as on the photo from the south-west: blind, door, window, blind)
      { at: [WE, -WB], dir: [-1, 0], out: [0, -1], items: [{ p: 0.7 }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { b: 2.8, t: { m: 'sm', u: 'su' } }, { p: 1.0 }, { b: 2.8, t: { m: 'dm', u: 'su' } }, { p: 0.7 }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { p: 0.9 }] },
      { at: [WA, WB], dir: [1, 0], out: [0, 1], items: [{ p: 0.9 }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { p: 0.7 }, { b: 2.8, t: { m: 'dm', u: 'su' } }, { p: 1.0 }, { b: 2.8, t: { m: 'sm', u: 'su' } }, { b: 2.8, t: { m: 'bm', u: 'bu' } }, { p: 0.7 }] },
      // the wings' garden ends
      { at: [WE, -HB], dir: [0, -1], out: [1, 0], items: [{ p: 0.7 }, { w: 0.65 }, { b: 2.8, t: { m: 'dm', u: 'su' } }, { w: 0.65 }, { p: 0.9 }] },
      { at: [WE, WB], dir: [0, -1], out: [1, 0], items: [{ p: 0.9 }, { w: 0.65 }, { b: 2.8, t: { m: 'dm', u: 'su' } }, { w: 0.65 }, { p: 0.7 }] },
    ];
    for (const e of ends) {
      // a ground floor bay only where the ground is low enough to show it
      const items = e.items.map((it) => it);
      let s = 0;
      for (const it of items) {
        const w = it.p ?? it.b ?? it.w;
        if (it.b && it.t.g) { const m = s + w / 2, h = gH(e.at[0] + e.dir[0] * m, e.at[1] + e.dir[1] * m); if (h > 12.2) it.t = { ...it.t, g: null }; }
        s += w;
      }
      const len = facade(k, uv, e, items, rowsFront, { pil: [LV.g1 + 0.2, LV.u1] });
      entablature(k, e.at, e.dir, e.out, len, LV.u1, LV.eave);
      const P = (ss, y, ee) => [e.at[0] + e.dir[0] * ss + e.out[0] * ee, y, e.at[1] + e.dir[1] * ss + e.out[1] * ee];
      addSlab(k, P, -0.1, len + 0.1, LV.g1 - 0.18, LV.g1 + 0.2, 0, 0.14, COL.white);
      addSlab(k, P, -0.1, len + 0.1, 9.6, LV.g0 + 0.36, 0, 0.05, COL.plinth);
      yield;
    }
    // the wings' inner sides and the main block's garden face, over the terrace
    const over = [
      { at: [-8.2, -HB], dir: [1, 0], out: [0, 1], items: [{ p: 0.7 }, { b: 2.8, t: { u: 'su' } }, { p: 0.7 }, { b: 2.8, t: { u: 'su' } }, { p: 0.7 }] },
      { at: [WE, HB], dir: [-1, 0], out: [0, -1], items: [{ p: 0.7 }, { b: 2.8, t: { u: 'su' } }, { p: 0.7 }, { b: 2.8, t: { u: 'su' } }, { p: 0.7 }] },
      { at: [BK, HB], dir: [0, -1], out: [1, 0], items: front.map((it) => (it.b ? { b: it.b, t: { u: it.t.u } } : it)) },
    ];
    for (const e of over) {
      const len = facade(k, uv, e, e.items, [{ k: 'u', y0: LV.m1, y1: LV.u1 }], { pil: [LV.hall + 0.1, LV.u1] });
      entablature(k, e.at, e.dir, e.out, len, LV.u1, LV.eave);
    }
    // the great hall's garden front
    {
      const items = front.map((it) => (it.b ? { b: it.b, t: { h: it.b > 3 ? 'hc' : 'hd' } } : it));
      const e = { at: [WE, HB], dir: [0, -1], out: [1, 0] };
      facade(k, uv, e, items, [{ k: 'h', y0: LV.garden, y1: LV.hall }], { pil: [LV.garden + 0.8, LV.hall - 0.4] });
      const P = (ss, y, ee) => [WE + ee, y, HB - ss];
      addSlab(k, P, -0.1, 2 * HB + 0.1, LV.hall - 0.45, LV.hall - 0.05, 0, 0.35, COL.white);
      addSlab(k, P, -0.1, 2 * HB + 0.1, LV.hall - 0.05, LV.hall + 0.02, 0, 0.4, COL.copper2);
    }
    yield;

    // ---- the attic balustrades
    const bal = (a0, b0, a1, b1, y, every = 3.1, h = 0.85) => balustrade(k, f, seg, a0, b0, a1, b1, y, COL.white, every, h);
    bal(F - 0.15, -HB, F - 0.15, -RB, LV.eave + 0.02);
    bal(F - 0.15, RB, F - 0.15, HB, LV.eave + 0.02);
    for (const sg of [-1, 1]) {
      bal(F, sg * (HB + 0.15), WA, sg * (HB + 0.15), LV.eave + 0.02);
      bal(WA - 0.15, sg * HB, WA - 0.15, sg * WB, LV.eave + 0.02);
      bal(WA, sg * (WB + 0.15), WE, sg * (WB + 0.15), LV.eave + 0.02);
      bal(WE + 0.15, sg * WB, WE + 0.15, sg * HB, LV.eave + 0.02);
      bal(BK, sg * (HB - 0.15), WE, sg * (HB - 0.15), LV.eave + 0.02);
    }
    bal(BK + 0.15, -HB, BK + 0.15, HB, LV.eave + 0.02);
    bal(WE + 0.1, -HB, WE + 0.1, HB, LV.hall + 0.02, 3.1, 0.9);
    yield;

    // ---- the roofs: the main block's hip, the wings', the gables front and back, dormers, chimneys, flag poles
    hipRoof(r, F + 0.25, BK - 0.25, -HB + 0.25, HB - 0.25, LV.eave, 26.6, false, COL.copper);
    for (const sg of [-1, 1]) { const b0 = sg < 0 ? -WB + 0.25 : HB + 0.25, b1 = sg < 0 ? -HB - 0.25 : WB - 0.25; hipRoof(r, WA + 0.25, WE - 0.25, b0, b1, LV.eave, 24.75, true, COL.copper); }
    // ridge caps
    k.box(-15.35, -15.05, 26.55, 26.72, -11.6, 11.6, COL.copper2);
    yield;
    const red = gableShape(0), white = gableShape(0.16);
    const gR = new THREE.ExtrudeGeometry(red, { depth: 0.45, bevelEnabled: false, curveSegments: 6 });
    const gW = new THREE.ExtrudeGeometry(white, { depth: 0.38, bevelEnabled: false, curveSegments: 6 });
    for (const [a, turn, crown] of [[F - RIS, Math.PI / 2, true], [BK, -Math.PI / 2, false]]) {
      const dirOut = turn > 0 ? -1 : 1;
      k.geo(gW, a - dirOut * 0.1, LV.eave, 0, COL.white, turn, 1, 0.8, 1);
      k.geo(gR, a - dirOut * 0.02, LV.eave + 0.06, 0, COL.red, turn, 0.97, 0.77, 1);
      // its white pilaster strips, the cornice ledge and the crowning urn and cartouche
      for (const b of [-1.6, 1.6]) k.box(Math.min(a + dirOut * 0.42, a + dirOut * 0.56), Math.max(a + dirOut * 0.42, a + dirOut * 0.56), LV.eave + 0.15, LV.eave + 2.3, b - 0.22, b + 0.22, COL.white);
      k.box(Math.min(a + dirOut * 0.6, a - dirOut * 0.2), Math.max(a + dirOut * 0.6, a - dirOut * 0.2), LV.eave + 2.42, LV.eave + 2.56, -2.3, 2.3, COL.white);
      if (crown) { k.geo(URN, a + dirOut * 0.1, LV.eave + 2.82, 0, COL.white, 0, 1.3, 1.3, 1.3); f.geo(CARTOUCHE, a + dirOut * 0.5, LV.eave + 1.05, 0, COL.white, turn, 1, 0.8, 1); }
      else k.geo(URN, a + dirOut * 0.1, LV.eave + 2.82, 0, COL.white);
    }
    gR.dispose(); gW.dispose();
    yield;
    // oval dormers: two on each long slope
    for (const [a, out] of [[F + 1.6, -1], [BK - 1.6, 1]]) for (const b of [-9.5, 9.5]) {
      k.box(a - 0.45, a + 0.45, LV.eave + 0.6, LV.eave + 1.65, b - 0.6, b + 0.6, COL.copper2);
      const fa = a + out * 0.46;
      k.quad([fa, LV.eave + 0.62, b + out * 0.55], [fa, LV.eave + 0.62, b - out * 0.55], [fa, LV.eave + 1.62, b - out * 0.55], [fa, LV.eave + 1.62, b + out * 0.55], [1, 1, 1], uv.ov, [out, 0, 0]);
      r.geo(DORMER_TOP, a, LV.eave + 1.65, b, COL.copper, Math.PI / 2);
    }
    // chimneys, white with a cornice and a copper cap
    for (const [a, b] of [[-19.2, -10.8], [-19.2, 10.8], [-12.0, -4.3], [-12.0, 4.3], [-11.6, -15.0], [-11.6, 15.0]]) {
      k.box(a - 0.42, a + 0.42, 24.0, 27.4, b - 0.42, b + 0.42, COL.white);
      k.box(a - 0.52, a + 0.52, 27.1, 27.3, b - 0.52, b + 0.52, COL.white2);
      k.box(a - 0.5, a + 0.5, 27.4, 27.52, b - 0.5, b + 0.5, COL.copper2);
    }
    for (const b of [-10.6, 10.6]) { f.geo(POLE, -15.2, 26.3, b, COL.white); f.geo(BALL, -15.2, 28.62, b, COL.gold); }
    yield;

    // ---- the porch: four columns carrying the balcony, steps before it
    {
      const pa0 = -25.2, pa1 = F - RIS;
      k.box(pa0 - 0.7, pa0, 9.6, 10.18, -5.6, 5.6, COL.step);
      k.box(pa0, pa1, 9.6, 10.36, -4.85, 4.85, COL.step);
      for (const b of [-4.35, -1.45, 1.45, 4.35]) {
        f.geo(COLUMN, pa0 + 0.45, 10.36, b, COL.white);
        k.box(pa0 + 0.1, pa0 + 0.8, 10.36, 10.62, b - 0.35, b + 0.35, COL.white2);
        k.box(pa0 + 0.08, pa0 + 0.82, 13.5, 13.72, b - 0.37, b + 0.37, COL.white);
        k.box(pa1 - 0.25, pa1, 10.36, 13.6, b - 0.3, b + 0.3, COL.white);
      }
      k.box(pa0, pa1, 13.72, 14.28, -4.85, 4.85, COL.white);
      k.box(pa0 - 0.12, pa1, 14.18, 14.34, -4.97, 4.97, COL.white2);
      const yb = 14.34;
      bal(pa0 + 0.1, -4.85, pa0 + 0.1, 4.85, yb, 2.9, 0.9);
      bal(pa0 + 0.1, -4.75, pa1, -4.75, yb, 2.9, 0.9);
      bal(pa0 + 0.1, 4.75, pa1, 4.75, yb, 2.9, 0.9);
      // the lanterns before it, and the white planters and benches along the front
      for (const b of [-8.4, 8.4]) lantern(f, -27.4, gH(-27.4, b), b);
      for (const b of [-16.3, -13.5, -9.7, -6.9, 6.9, 9.7, 13.5, 16.3]) planter(k, f, F - 0.9, gH(F - 0.9, b), b, 'ball');
      for (const b of [-6.0, 6.0]) planter(k, f, -30.5, gH(-30.5, b), b, 'cone');
      for (const b of [-18.5, -11.8, 11.8, 18.5]) bench(k, -31.0, gH(-31.0, b), b);
    }
    yield;

    // ---- the garden side: the landing and steps, cones in white boxes along the front
    {
      const y = LV.g1;
      k.box(WE, 3.6, 12.9, y, -7.8, 7.8, COL.step);
      k.box(WE, 3.6, y - 0.04, y, -7.8, 7.8, COL.terrace);
      for (let i = 0; i < 5; i++) { const a0 = 3.6 + i * 0.56; k.box(a0, a0 + 0.56, 12.9, y - (i + 1) * 0.16, -5.8, 5.8, COL.step); }
      for (const sg of [-1, 1]) { bal(WE + 0.1, sg * 7.6, 3.5, sg * 7.6, y, 2.0, 0.9); bal(3.5, sg * 7.6, 3.5, sg * 5.9, y, 1.7, 0.9); }
      for (const sg of [-1, 1]) for (let i = 0; i < 8; i++) planter(k, f, 4.6, gH(4.6, sg * (10.5 + i * 2)), sg * (10.5 + i * 2), 'cone');
    }
    yield;

    // ---- the forecourt's retaining walls between the palace and the pavilions, with their niches
    for (const sg of [-1, 1]) {
      const aw = -19.2, nb = sg * 37.8, top = LV.garden + 0.05;
      const line = [];
      for (let b = HB; b <= 50.5 + 1e-6; b += 0.5) {
        const d = Math.abs(b - 37.8);
        const a = d < 3.3 ? aw + Math.sqrt(3.3 * 3.3 - d * d) : aw;      // the niche bows in towards the palace
        line.push([a, sg * b]);
      }
      // the face: panels of 3.2 m, the niche's own pieces, a mascaron at its back
      for (let i = 0; i < line.length - 1; i++) {
        const [a0, b0] = line[i], [a1, b1] = line[i + 1], bm = (b0 + b1) / 2;
        const g0 = Math.min(gH(a0 - 1.0, b0), gH(a1 - 1.0, b1)) - 0.3;
        const niche = Math.abs(Math.abs(bm) - 37.8) < 3.3;
        const u0 = ((Math.abs(b0) - HB) % 3.2) / 3.2, u1 = Math.min(1, u0 + 0.5 / 3.2);
        const t = uv.tw, uu = (x) => t[0] + (t[2] - t[0]) * x;
        const out = [-1, 0, 0];
        const pa = [a0 - 0.3, g0, b0], pb = [a1 - 0.3, g0, b1], pc = [a1 - 0.3, top, b1], pd = [a0 - 0.3, top, b0];
        const rect = niche ? [uu(0.42), t[1], uu(0.58), t[3]] : [uu(u0), t[1], uu(u1), t[3]];
        if (sg > 0) k.quad(pa, pb, pc, pd, [1, 1, 1], rect, out); else k.quad(pb, pa, pd, pc, [1, 1, 1], [rect[0], rect[1], rect[2], rect[3]], out);
        k.quad([a0 - 0.32, top, b0], [a1 - 0.32, top, b1], [a1 + 0.32, top, b1], [a0 + 0.32, top, b0], COL.white, null, [0, 1, 0]);
        if (jobs.late()) yield;
      }
      // the coping and the balustrade on it, the niche's basin
      for (let i = 0; i < line.length - 1; i += 6) {
        const j = Math.min(line.length - 1, i + 6);
        bal(line[i][0], line[i][1], line[j][0], line[j][1], top, 3.0, 0.9);
      }
      // the mascaron at the niche's back and its basin
      {
        const gy = gH(aw - 1, nb) - 0.3, t = uv.tm, ab = aw + 3.3 - 0.33, uu = (x) => t[0] + (t[2] - t[0]) * x;
        const q0 = [ab, gy, nb - sg * 0.8], q1 = [ab, gy, nb + sg * 0.8], q2 = [ab, top, nb + sg * 0.8], q3 = [ab, top, nb - sg * 0.8];
        k.quad(q0, q1, q2, q3, [1, 1, 1], [uu(0.25), t[1], uu(0.75), t[3]], [-1, 0, 0]);
        k.geo(BASIN, ab - 0.02, gy + 0.3, nb, COL.white2);
      }
      // the clipped trees on the lawn above
      for (const b of [36.0, 39.25, 42.5, 45.75, 49.0]) lollipop(f, -13.3, gH(-13.3, sg * b), sg * b);
    }
    yield;

    // ---- the side pavilions
    for (const pv of PAVILIONS) { yield* pavilion(k, f, r, uv, pv, gH); yield; }

    // ---- into the picture
    const mk = (kit, m) => { const o = kit.mesh(m); if (o) { o.castShadow = shadows; o.receiveShadow = true; group.add(o); } return o; };
    mk(k, mat);
    yield;
    mk(r, rmat);
    yield;
    fine = mk(f, mat);
    yield;
    LEAFY.finish();
    LEAFY = null;
  }

  let built = false;
  const C = L(-10, 0);
  return {
    info: () => ({ built, blender }), group,
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - C[0], car.z - C[1]);
      if (fine) fine.visible = d < 420;
      if (TLN_PREVIEW && !built && d < 1100) askBake('kadriorg');
      if (built || d > 600 || !world.ready(...C) || !world.ready(...L(-20, -60)) || !world.ready(...L(-20, 60))) return;
      built = true;
      jobs.add(build, 'kadripalace');
    },
  };
}

// the pavilions (LOD2 footprints): a0..a1 x b0..b1, the side that faces the palace
const PAVILIONS = [
  { a0: -21.0, a1: 1.6, b0: -64.5, b1: -54.8, inner: 1 },
  { a0: -22.4, a1: -0.3, b0: 54.6, b1: 64.7, inner: -1 },
];
function* pavilion(k, f, r, uv, pv, gH) {
  const { a0, a1, b0, b1 } = pv, eave = 18.45, top = 21.35, main0 = 13.55, main1 = 17.95;
  k.box(a0, a1, 9.6, eave, b0, b1, COL.red);
  const sides = [
    { at: [a0, b0], dir: [1, 0], out: [0, -1], len: a1 - a0 },
    { at: [a1, b1], dir: [-1, 0], out: [0, 1], len: a1 - a0 },
    { at: [a0, b1], dir: [0, -1], out: [-1, 0], len: b1 - b0 },
    { at: [a1, b0], dir: [0, 1], out: [1, 0], len: b1 - b0 },
  ];
  // (the long sides seen from outside run the other way: their left end is where `dir` starts from the far corner)
  sides[0].at = [a1, b0]; sides[0].dir = [-1, 0];
  sides[1].at = [a0, b1]; sides[1].dir = [1, 0];
  sides[2].at = [a0, b0]; sides[2].dir = [0, 1];
  sides[3].at = [a1, b1]; sides[3].dir = [0, -1];
  for (const sd of sides) {
    const n = Math.max(2, Math.round((sd.len - 1.6) / 3.4)), bw = (sd.len - 1.6) / n;
    const faceIn = (sd.out[1] === pv.inner);
    const items = [{ p: 0.8 }];
    for (let i = 0; i < n; i++) {
      const m = 0.8 + bw * (i + 0.5), h = gH(sd.at[0] + sd.dir[0] * m, sd.at[1] + sd.dir[1] * m);
      const door = faceIn && i === n - 2;
      items.push({ b: bw, t: { m: door ? 'pdr' : 'pw', g: h < 12.3 ? 'pl' : null } });
    }
    items.push({ p: 0.8 });
    const len = facade(k, uv, sd, items, [{ k: 'g', y0: 10.05, y1: main0 }, { k: 'm', y0: main0, y1: main1 }], { pil: [9.9, main1] });
    const P = (s, y, e) => [sd.at[0] + sd.dir[0] * s + sd.out[0] * e, y, sd.at[1] + sd.dir[1] * s + sd.out[1] * e];
    addSlab(k, P, -0.1, len + 0.1, main1, eave - 0.2, 0, 0.12, COL.white);
    addSlab(k, P, -0.25, len + 0.25, eave - 0.2, eave, 0, 0.4, COL.white);
    addSlab(k, P, -0.1, len + 0.1, 9.6, main0 - 0.05, 0, 0.04, COL.red2);
    yield;
  }
  hipRoof(r, a0 - 0.35, a1 + 0.35, b0 - 0.35, b1 + 0.35, eave, top, true, COL.copper);
  const bm = (b0 + b1) / 2;
  // three dormers each long side, two chimneys
  for (const sg of [-1, 1]) for (const t of [0.3, 0.5, 0.7]) {
    const a = a0 + (a1 - a0) * t, b = bm + sg * 3.3;
    k.box(a - 0.55, a + 0.55, eave + 0.55, eave + 1.5, b - 0.45, b + 0.45, COL.white);
    const fb = b + sg * 0.46;
    k.quad([a - sg * 0.45, eave + 0.62, fb], [a + sg * 0.45, eave + 0.62, fb], [a + sg * 0.45, eave + 1.42, fb], [a - sg * 0.45, eave + 0.62 + 0.8, fb], [1, 1, 1], uv.ov, [0, 0, sg]);
    r.geo(DORMER_TOP, a, eave + 1.5, b, COL.copper, 0, 1.1, 1, 0.9);
  }
  for (const t of [0.28, 0.72]) { const a = a0 + (a1 - a0) * t; k.box(a - 0.4, a + 0.4, top - 1.2, top + 1.0, bm - 0.4, bm + 0.4, COL.white); k.box(a - 0.48, a + 0.48, top + 1.0, top + 1.1, bm - 0.48, bm + 0.48, COL.copper2); }
}

// ---------------------------------------------------------------- small shared shapes
const SHELL = new THREE.CircleGeometry(0.24, 7, 0, Math.PI);
const PIPE = new THREE.CylinderGeometry(0.07, 0.07, 13.0, 6).translate(0, 6.5, 0);
const POLE = new THREE.CylinderGeometry(0.045, 0.06, 2.3, 6).translate(0, 1.15, 0);
const BALL = new THREE.SphereGeometry(0.13, 8, 6);
const URN = new THREE.LatheGeometry([[0.12, 0], [0.2, 0.05], [0.12, 0.12], [0.3, 0.3], [0.34, 0.48], [0.2, 0.62], [0.26, 0.68], [0.08, 0.72], [0.05, 0.9], [0, 0.92]].map(([r, y]) => new THREE.Vector2(r, y)), 8);
const CARTOUCHE = new THREE.CylinderGeometry(0.4, 0.4, 0.12, 10).rotateX(Math.PI / 2).scale(1, 1.25, 1);
const COLUMN = new THREE.LatheGeometry([[0.36, 0], [0.36, 0.08], [0.3, 0.16], [0.28, 0.3], [0.24, 2.95], [0.27, 3.0], [0.33, 3.1], [0.34, 3.14], [0, 3.14]].map(([r, y]) => new THREE.Vector2(r, y)), 10);
const DORMER_TOP = new THREE.CylinderGeometry(0.62, 0.62, 1.0, 8, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateY(Math.PI / 2);
const BASIN = new THREE.CylinderGeometry(0.9, 0.7, 0.55, 10, 1, false, Math.PI, Math.PI).translate(0, 0.28, 0);
const CONE = new THREE.ConeGeometry(0.42, 1.5, 8).translate(0, 0.75, 0);
const BALLTREE = new THREE.SphereGeometry(0.42, 8, 6);
const CROWN = new THREE.SphereGeometry(1.0, 10, 7);
const STEM = new THREE.CylinderGeometry(0.06, 0.08, 1.8, 5).translate(0, 0.9, 0);
const LAMPPOST = new THREE.CylinderGeometry(0.07, 0.11, 3.6, 6).translate(0, 1.8, 0);
const LAMP = new THREE.CylinderGeometry(0.16, 0.1, 0.45, 6).translate(0, 0.22, 0);

// the plants in tubs and the clipped trees are leafy bushes of the realistic trees (Martin, 1 Dec 2026: plants are never
// green balls or cones); LEAFY is the build's collection (streetkit.js leafyPlants), plain shapes only with ?trees=old
let LEAFY = null;
const leafAt = (a, b) => L(a, b);
function planter(k, f, a, y, b, what) {
  k.box(a - 0.33, a + 0.33, y - 0.1, y + 0.6, b - 0.33, b + 0.33, COL.box);
  const [x, z] = leafAt(a, b), c = (a * 7 + b * 3) % 6;
  if (what === 'cone') {
    if (LEAFY?.ok) LEAFY.thuja(x, y + 0.6, z, 1.6, 0.42, c); else f.geo(CONE, a, y + 0.6, b, COL.cone);
  } else {
    f.geo(STEM, a, y + 0.6, b, COL.trunk, 0, 1, 0.35, 1);
    if (LEAFY?.ok) LEAFY.bush(x, y + 1.05, z, 1.0, 0.9, c, [0.62, 0.8, 0.6]); else f.geo(BALLTREE, a, y + 1.45, b, COL.cone);
  }
}
function lollipop(f, a, y, b) {
  f.geo(STEM, a, y, b, COL.trunk);
  const [x, z] = leafAt(a, b);
  if (LEAFY?.ok) LEAFY.bush(x, y + 1.75, z, 1.7, 1.45, (a + b) % 6, [0.7, 0.86, 0.66]); else f.geo(CROWN, a, y + 2.35, b, COL.leaf, 0, 1, 0.9, 1);
}
function lantern(f, a, y, b) {
  f.geo(LAMPPOST, a, y, b, COL.iron);
  f.tbox(a, y + 3.55, b, 0.08, 0.06, 1.1, COL.iron);
  f.tbox(a, y + 3.55, b, 1.1, 0.06, 0.08, COL.iron);
  for (const [da, db] of [[0, -0.52], [0, 0.52], [-0.52, 0]]) { f.geo(LAMP, a + da, y + 3.58, b + db, COL.lamp); f.tbox(a + da, y + 4.07, b + db, 0.36, 0.06, 0.36, COL.iron); }
  f.geo(LAMP, a, y + 3.9, b, COL.lamp);
}
function bench(k, a, y, b) {
  k.box(a - 0.25, a + 0.25, y + 0.42, y + 0.48, b - 0.9, b + 0.9, COL.white);
  k.box(a + 0.22, a + 0.28, y + 0.48, y + 0.9, b - 0.9, b + 0.9, COL.white);
  for (const d of [-0.75, 0.75]) k.box(a - 0.22, a + 0.25, y, y + 0.42, b + d - 0.05, b + d + 0.05, COL.iron);
}
