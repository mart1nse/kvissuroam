// Pärnu, the Papsaare junction on the way from Audru into town (Martin, 9 Dec 2026: "perhaps more detail to the olerex
// junction area when coming from audru to town. detail the junction a bit more, the olerex details aswell. also on the
// other side there is a circle k and coop. also some green fencing on one of the sides. you can make these gas stations
// just a touch more colorful than usual"), from his six Street View shots (Sept and Oct 2025) and the Land Board's
// oblique air photos of May 2024 (measured, never pasted):
//   - Olerex Papsaare (Haapsalu mnt 45): the dark grey ribbed shop with the white SÕBRAD board to the road, its glass
//     front by the canopy, the grey container at its end; the canopy with the yellow band, OLEREX on its open sides and
//     the red line under it, yellow columns, two pump islands; the tall yellow price pylon at the way in, the white
//     AUTOGAAS tank, the AdBlue cabinet and the lorry island with its yellow pylon, three yellow flags by the road and
//     the blue TALLINN / IKLA / PÄRNU sign beside them;
//   - the roundabout: the island's black and white kerb ring, its shrubs (the map's leafy lumps), a red and white
//     chevron board towards each way in;
//   - Kahva tee's mouth: the paved island with its crossing signs and blue and white bollards; the green noise walls
//     (green panels between grey posts on a concrete foot) on the south-west side of the road, by Kahva tee (the map's
//     own wall, now drawn as it is) and along the houses past the Coop turn;
//   - Circle K (Haapsalu mnt 43a, unmanned): its red canopy with the white line and the round K, the pumps, the white
//     kiosk, the price pylon and its flags;
//   - Coop Maksimarket (Haapsalu mnt 43): the dark front with the light band, coop in blue, Maksimarket and 9-22, the
//     glass entrance at its south corner; the blue Coop flags in the car park.
// The stations' brand colours are kept a little stronger than the usual pastel (his ask): keepColour below.
// Off the Audru circuit's line (270 m at the nearest): built only while no lap or race runs, then kept; one queued job in
// small steps when the car comes within 450 m, one small wall picture and one small sign picture (paintScale).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { groundTexturesSteps } from '../arhitekti.js';
import { setHouseColours, addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { rowAtlas, rowStrips, lid, canvasTex } from '../tln/culture.js';
import { keepColour } from '../pastel.js';
import * as plant from '../plantings.js';

const CENTRE = [300, 900];
// the colours: the stations' a touch stronger than pastel (kept), the rest goes soft as usual
const C = {
  oly: '#f2c43a', olyD: '#c79a1e', ink: '#24272b', olRed: '#d8572a', grey: '#3d4147', greyL: '#4a4f56',
  ckRed: '#d6150c', ckWhite: '#f2f1ed', coopBlue: '#1f63c6', coopOr: '#f08c2a', adBlue: '#1e5bb0', sign: '#2a6fc4',
};
// (keepColour is called in papsaareWorld, so other cities' pages keep their pastel as it was)

// ---------------------------------------------------------------- where things are (game metres: x = E - 526300, z = 6473800 - N)
// Olerex: s along the shop's road side (east south east), v across it (south south west, towards the road)
const OL = frame([143.9, 825.4], [0.908, 0.419]);
const SHOP = { s: 11.9, v: 13.1, h: 5.4 };
const CAN = { s0: 12.2, s1: 28.6, v0: -0.2, v1: 14.0, lo: 4.5, hi: 5.8 };
const ISLES = [[20.4, 4.0], [20.4, 9.8]];
const COLS = [[16.8, 4.0], [24.0, 4.0], [16.8, 9.8], [24.0, 9.8]];
const TOTEM = [116.0, 832.0];                        // the price pylon at the way in from the west, facing the road both ways
const TANK = [129.0, 823.5], TANK_U = [0.35, -0.94];
const BOX = [138.1, 835.1];                         // the grey container at the shop's west end
const ADBLUE = [179.4, 836.6];
const LORRY = [[177.5, 845.0], [197.5, 856.0]];      // the lorry island, its yellow and black kerb
const FLAGS = [[135.5, 848.1], [139.7, 849.1], [143.9, 850.1]];
const DIRSIGN = [148.0, 852.6];                      // TALLINN IKLA PÄRNU, to the traffic coming from Audru
// the roundabout and the island at Kahva tee
const RB = [312.4, 875.0], RB_R = 18.6;
const CHEVRONS = [150, -88, 18, 105];                // (degrees from the island's middle, x east z south: the ways in)
const KAHVA = [[190.6, 889.3], [200.6, 892.8], [191.4, 895.9]];
// the green noise walls (the first is the map's own wall, drawn here as it is)
const NOISE = [
  [[136.7, 874.6], [169.3, 887.6], [183.7, 901.3]],
  [[374.3, 986.4], [409.5, 1004.7]],
  [[414.5, 1007.3], [445.5, 1023.4]],
  [[450.5, 1026.6], [505.0, 1048.5]],
];
// Circle K: the canopy as the map has it, the kiosk north of it, the pylon by the road to the Coop
const CK = { x0: 381.8, x1: 390.2, z0: 886.2, z1: 896.3, lo: 4.0, hi: 5.0 };
const CK_KIOSK = [386.4, 871.0];
const CK_PYL = [378.6, 889.5];
const CK_FLAGS = [[376.9, 879.2], [378.4, 882.4], [380.0, 885.1]];
const COOP_FLAGS = [[421.2, 877.0], [425.7, 879.0], [429.6, 880.6], [434.0, 882.0]];

// the map's blocks built here instead (hidden), the map's own noise wall (drawn here), the plain sign boards
export function papsaareWorld(world) {
  keepColour(C.oly, C.olyD, C.olRed, C.ckRed, C.coopBlue, C.coopOr, C.adBlue, C.sign, 0xf2c43a, 0xd8572a, 0xd6150c, 0x1f63c6, 0x1e5bb0, 0x2a6fc4, 0xf08c2a, 0x78b884);   // (and the noise walls' green)
  const e = (base, x, z, wall, roof, reach, sh) => ({ base, x, z, wall, roof, reach, hide: true, ...(sh ? { shelter: true } : {}) });
  // (the shop is in the colour survey; the two canopies are roofed areas, slab and posts, only the shelter entry takes them)
  setHouseColours(world.walls, '1_2', -160, 480, [e(382, 149.3, 835.7, 0x3d4147, 0x55585c, 12)]);
  addHouseColours(world.walls, '1_2', -160, 480, [e(922, 159.3, 840.2, 0xeeeeee, 0xeeeeee, 14), e(922, 159.3, 840.2, 0xeeeeee, 0xeeeeee, 14, true), e(830, 386.0, 891.3, 0xeeeeee, 0xeeeeee, 10), e(830, 386.0, 891.3, 0xeeeeee, 0xeeeeee, 10, true)]);
  const W = NOISE[0][0];
  world.vectors.walls = (world.vectors.walls || []).filter((w) => !w.some((p) => Math.hypot(p[0] - W[0], p[1] - W[1]) < 0.5));
  const prev = world.signSkip;
  world.signSkip = (x, z) => {
    const [s, v] = OL.sv(x, z);
    if (s > -16 && s < CAN.s1 + 22 && v > -10 && v < CAN.v1 + 10) return true;                       // Olerex
    if (x > CK.x0 - 8 && x < CK.x1 + 8 && z > CK_KIOSK[1] - 6 && z < CK.z1 + 6) return true;         // Circle K
    if (Math.hypot(x - 506.0, z - 945.0) < 4) return true;                                           // (the Coop's sign: its front is painted here)
    return prev ? prev(x, z) : false;
  };
  // the roundabout's shrubs: low round ones, thicker on its south side (as on the air photo)
  const hash = (k) => { const q = Math.sin(k * 91.7 + 13.1) * 43758.5453; return q - Math.floor(q); };
  for (let k = 0; k < 150; k++) {
    const a = hash(k) * Math.PI * 2, r = Math.sqrt(hash(k + 500)) * (RB_R - 2.2), x = RB[0] + Math.cos(a) * r, z = RB[1] + Math.sin(a) * r;
    if (Math.sin(a) < -0.2 && hash(k + 900) > 0.45) continue;                // (fewer on the north half)
    plant.shrub(x, z, 1.2 + hash(k + 300) * 0.9, 0.8 + hash(k + 700) * 0.45);
  }
}

// ---------------------------------------------------------------- pictures
function word(P, t, s, y, size, col, font = '900', wmax = 0, spacing = 0) {
  const g = P.g;
  g.save(); g.font = `${font} ${size * P.px}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  if (spacing) { const n = t.length; for (let i = 0; i < n; i++) { g.fillStyle = col; g.fillText(t[i], P.X(s + (i - (n - 1) / 2) * spacing), P.Y(y)); } g.restore(); return; }
  const mw = g.measureText(t).width, sx = wmax ? Math.min(1, (wmax * P.px) / mw) : 1;
  g.translate(P.X(s), P.Y(y)); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
}
// the shop's dark grey ribbed cladding, its dark top edge and foot
function ribbed(P, w, h) {
  P.r(0, 0, w, h, C.grey);
  for (let s = 0.25; s < w; s += 0.25) P.r(s - 0.02, 0, s + 0.02, h, (Math.round(s * 4) % 2) ? C.greyL : '#363a40');
  P.r(0, 0, w, 0.25, '#2c2f34'); P.r(0, h - 0.25, w, h, '#2b2e33');
}
const glassStops = [[0, '#a8bccb'], [0.5, '#6a8090'], [1, '#2e3a45']];
function* paintRows(R) {      // (a step a wall: the first fonts and the ribs are slow on a phone)
  {
    // the side to the road: the white SÕBRAD board with OLEREX over it and "kohtuvad siin" under, a small white window
    const P = R.SW.P, w = R.SW.m, h = R.SW.h;
    ribbed(P, w, h);
    P.r(1.6, 1.4, 2.6, 2.4, '#e9e9e6'); P.r(1.7, 1.5, 2.5, 2.3, '#c3cbd2');
    P.r(4.2, 1.5, 9.6, 3.6, '#f6f4ee'); P.r(4.2, 1.5, 9.6, 1.58, '#c9c6bd');
    word(P, 'OLEREX', 6.9, 3.25, 0.26, C.olyD, '900', 1.4);
    word(P, 'SÕBRAD', 6.9, 2.6, 0.62, C.ink, '700', 0, 0.78);
    word(P, 'KOHTUVAD SIIN', 6.9, 1.95, 0.2, '#6b6b6b', '700', 2.6);
  }
  yield;
  {
    // the front under the canopy: glass, its door, Sõbrad's sign over it
    const P = R.SE.P, w = R.SE.m, h = R.SE.h;
    ribbed(P, w, h);
    P.r(1.0, 0.25, w - 1.0, 3.2, '#2a2d31');
    P.grad(1.1, 0.3, w - 1.1, 3.1, glassStops);
    for (let s = 2.6; s < w - 1.1; s += 1.6) P.r(s - 0.04, 0.3, s + 0.04, 3.1, '#2a2d31');
    P.r(5.6, 0.25, 7.6, 2.5, '#2a2d31'); P.grad(5.7, 0.3, 7.5, 2.4, [[0, '#9db0bb'], [1, '#3a4652']]);
    P.r(3.2, 3.5, 9.9, 4.3, C.oly); word(P, 'SÕBRAD · OLEREX', 6.55, 3.9, 0.42, C.ink, '900', 6.2);
  }
  yield;
  {
    // the ends and the back: plain, a grey door
    const P = R.END.P, w = R.END.m, h = R.END.h;
    ribbed(P, w, h);
    P.r(w * 0.6, 0.25, w * 0.6 + 1.0, 2.3, '#55595f'); P.r(w * 0.6 + 0.8, 1.1, w * 0.6 + 0.9, 1.2, '#b5b8bb');
  }
  yield;
  for (const name of ['BAND', 'BANDT']) {
    // the canopy's band: yellow, the red line along its foot, OLEREX on the open sides
    const P = R[name].P, w = R[name].m, h = R[name].h;
    P.r(0, 0, w, h, C.oly); P.r(0, 0, w, 0.16, C.olRed); P.r(0, 0.16, w, 0.2, C.olyD); P.r(0, h - 0.06, w, h, '#f8dc78');
    if (name === 'BANDT') { P.r(w / 2 - 3.1, 0.3, w / 2 + 3.1, h - 0.12, C.ink); word(P, 'OLEREX', w / 2, (0.3 + h - 0.12) / 2, 0.82, C.oly, '900', 5.6); }
  }
  yield;
  {
    // Circle K's band: red, its white line, the round K and the name
    const P = R.CKB.P, w = R.CKB.m, h = R.CKB.h;
    P.r(0, 0, w, h, C.ckRed); P.r(0, 0.1, w, 0.2, C.ckWhite);
    P.disc(w / 2 - 2.1, h * 0.58, h * 0.32, C.ckWhite); word(P, 'K', w / 2 - 2.1, h * 0.6, h * 0.42, C.ckRed);
    word(P, 'CIRCLE K', w / 2 + 0.6, h * 0.6, h * 0.48, C.ckWhite, '900', 4.4);
  }
  yield;
  {
    // the kiosk: white, the red band, its glass door and the card machine
    const P = R.KIOSK.P, w = R.KIOSK.m, h = R.KIOSK.h;
    P.r(0, 0, w, h, '#eeeeec'); P.r(0, 0, w, 0.2, '#9a9da2'); P.r(0, h - 0.5, w, h, C.ckRed); P.r(0, h - 0.56, w, h - 0.5, C.ckWhite);
    P.r(0.6, 0.2, 1.7, 2.1, '#2a2d31'); P.grad(0.66, 0.25, 1.64, 2.05, glassStops);
    P.r(w - 1.4, 0.9, w - 0.6, 1.9, '#3a3d42'); P.r(w - 1.3, 1.5, w - 0.7, 1.8, '#7fb2d8');
  }
}

// the sign picture (transparent where nothing is): pylons, boards, flags, the tank's word, signs
const DW = 512, DH = 512;
const DEC = {
  olPyl: { x: 0, y: 0, w: 110, h: 440 },
  ckPyl: { x: 120, y: 0, w: 90, h: 300 },
  lorry: { x: 220, y: 0, w: 60, h: 220 },
  dir: { x: 290, y: 0, w: 220, h: 160 },
  olFlag: { x: 290, y: 170, w: 110, h: 70 }, ckFlag: { x: 400, y: 170, w: 110, h: 70 },
  coopFlag: { x: 290, y: 250, w: 110, h: 70 }, orFlag: { x: 400, y: 250, w: 110, h: 70 },
  gas: { x: 120, y: 310, w: 170, h: 40 }, adblue: { x: 120, y: 360, w: 170, h: 60 },
  chev: { x: 300, y: 330, w: 200, h: 100 }, walk: { x: 0, y: 450, w: 60, h: 60 }, bol: { x: 70, y: 450, w: 40, h: 60 },
};
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    // Olerex's pylon: yellow, the white head with the drop and OLEREX, red prices on black, AdBlue and AUTOGAAS rows
    const [x, y, w, h] = R(DEC.olPyl);
    g.fillStyle = C.oly; g.fillRect(x, y, w, h);
    g.fillStyle = '#f7f5ef'; g.fillRect(x + w * 0.08, y + h * 0.03, w * 0.84, h * 0.19);
    g.fillStyle = C.ink; g.beginPath(); g.moveTo(x + w * 0.5, y + h * 0.045); g.quadraticCurveTo(x + w * 0.72, y + h * 0.1, x + w * 0.5, y + h * 0.135); g.quadraticCurveTo(x + w * 0.28, y + h * 0.1, x + w * 0.5, y + h * 0.045); g.fill();
    g.fillStyle = C.oly; g.beginPath(); g.arc(x + w * 0.5, y + h * 0.11, w * 0.06, 0, 7); g.fill();
    fit('OLEREX', x + w / 2, y + h * 0.185, w * 0.74, h * 0.04, '900', C.ink);
    ['1.409', '1.219', '0.899'].forEach((t, i) => {
      g.fillStyle = '#16181b'; g.fillRect(x + w * 0.08, y + h * (0.26 + i * 0.085), w * 0.84, h * 0.07);
      fit(t, x + w * 0.56, y + h * (0.297 + i * 0.085), w * 0.6, h * 0.055, '700', '#ff4a2e');
      g.fillStyle = ['#3e8f4e', '#3e8f4e', '#2a2d31'][i]; g.fillRect(x + w * 0.11, y + h * (0.27 + i * 0.085), w * 0.14, h * 0.05);
    });
    g.fillStyle = '#16181b'; g.fillRect(x + w * 0.08, y + h * 0.52, w * 0.84, h * 0.07);
    fit('AdBlue', x + w / 2, y + h * 0.556, w * 0.7, h * 0.045, '800', '#7cc4ff');
    g.fillStyle = '#16181b'; g.fillRect(x + w * 0.08, y + h * 0.605, w * 0.84, h * 0.07);
    fit('AUTOGAAS', x + w / 2, y + h * 0.641, w * 0.74, h * 0.04, '800', C.oly);
    g.fillStyle = C.olRed; g.fillRect(x, y + h * 0.7, w, h * 0.02);
  }
  {
    // Circle K's pylon: grey, the red head with the round K, two prices
    const [x, y, w, h] = R(DEC.ckPyl);
    g.fillStyle = '#5c6066'; g.fillRect(x, y, w, h);
    g.fillStyle = C.ckRed; g.fillRect(x, y, w, h * 0.28);
    g.fillStyle = C.ckWhite; g.beginPath(); g.arc(x + w / 2, y + h * 0.14, w * 0.3, 0, 7); g.fill();
    fit('K', x + w / 2, y + h * 0.145, w * 0.4, w * 0.4, '900', C.ckRed);
    ['1.419', '1.299'].forEach((t, i) => {
      g.fillStyle = '#16181b'; g.fillRect(x + w * 0.08, y + h * (0.34 + i * 0.13), w * 0.84, h * 0.1);
      fit(t, x + w / 2, y + h * (0.39 + i * 0.13), w * 0.74, h * 0.075, '700', '#ff5a2e');
    });
    g.fillStyle = C.ckWhite; g.fillRect(x + w * 0.08, y + h * 0.64, w * 0.84, h * 0.08);
    fit('24 h', x + w / 2, y + h * 0.68, w * 0.6, h * 0.05, '800', C.ckRed);
  }
  {
    // the lorry island's yellow pylon: DIISEL, its price
    const [x, y, w, h] = R(DEC.lorry);
    g.fillStyle = C.oly; g.fillRect(x, y, w, h);
    g.fillStyle = C.ink; g.fillRect(x + w * 0.1, y + h * 0.05, w * 0.8, h * 0.14);
    fit('OLEREX', x + w / 2, y + h * 0.12, w * 0.74, h * 0.06, '900', C.oly);
    fit('TIR', x + w / 2, y + h * 0.3, w * 0.7, h * 0.1, '900', C.ink);
    g.fillStyle = '#16181b'; g.fillRect(x + w * 0.1, y + h * 0.42, w * 0.8, h * 0.12);
    fit('1.219', x + w / 2, y + h * 0.48, w * 0.7, h * 0.08, '700', '#ff4a2e');
  }
  {
    // the blue direction board: TALLINN / IKLA / PÄRNU, the arrow up and to the left
    const [x, y, w, h] = R(DEC.dir);
    g.fillStyle = '#f3f3f1'; g.fillRect(x, y, w, h);
    g.fillStyle = C.sign; g.fillRect(x + 4 * k, y + 4 * k, w - 8 * k, h - 8 * k);
    ['TALLINN', 'IKLA', 'PÄRNU'].forEach((t, i) => fit(t, x + w * 0.6, y + h * (0.22 + i * 0.28), w * 0.62, h * 0.22, '700', '#ffffff'));
    g.strokeStyle = '#ffffff'; g.lineWidth = w * 0.045; g.lineCap = 'round';
    g.beginPath(); g.moveTo(x + w * 0.2, y + h * 0.82); g.lineTo(x + w * 0.2, y + h * 0.42); g.lineTo(x + w * 0.1, y + h * 0.22); g.stroke();
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(x + w * 0.06, y + h * 0.1); g.lineTo(x + w * 0.2, y + h * 0.2); g.lineTo(x + w * 0.07, y + h * 0.3); g.fill();
  }
  {
    // the flags: Olerex yellow, Circle K red, Coop blue, the orange one
    const fl = (r, bg, t, fg) => { const [x, y, w, h] = R(r); g.fillStyle = bg; g.fillRect(x, y, w, h); if (t) fit(t, x + w / 2, y + h * 0.52, w * 0.8, h * 0.36, '900', fg); };
    fl(DEC.olFlag, C.oly, 'OLEREX', C.ink); fl(DEC.ckFlag, C.ckRed, 'CIRCLE K', C.ckWhite); fl(DEC.coopFlag, C.coopBlue, 'coop', '#ffffff'); fl(DEC.orFlag, C.coopOr, '', '');
    const [x, y, w, h] = R(DEC.ckFlag); g.fillStyle = C.ckWhite; g.fillRect(x, y + h * 0.82, w, h * 0.08);
  }
  {
    const [x, y, w, h] = R(DEC.gas);
    g.fillStyle = C.oly; g.fillRect(x, y, w, h); fit('AUTOGAAS', x + w / 2, y + h * 0.52, w * 0.86, h * 0.66, '900', C.ink);
  }
  {
    const [x, y, w, h] = R(DEC.adblue);
    fit('AdBlue', x + w / 2, y + h * 0.5, w * 0.86, h * 0.62, '800', C.adBlue);
  }
  {
    // the chevron board: red and white arrows to the right
    const [x, y, w, h] = R(DEC.chev);
    g.fillStyle = '#ffffff'; g.fillRect(x, y, w, h);
    g.fillStyle = '#d22a24';
    for (let i = 0; i < 3; i++) {
      const a = x + w * (0.1 + i * 0.3);
      g.beginPath(); g.moveTo(a, y + h * 0.1); g.lineTo(a + w * 0.14, y + h * 0.1); g.lineTo(a + w * 0.26, y + h * 0.5); g.lineTo(a + w * 0.14, y + h * 0.9); g.lineTo(a, y + h * 0.9); g.lineTo(a + w * 0.12, y + h * 0.5); g.fill();
    }
  }
  {
    // the crossing sign: blue square, white triangle, the walker
    const [x, y, w, h] = R(DEC.walk);
    g.fillStyle = C.sign; g.fillRect(x, y, w, h);
    g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(x + w * 0.5, y + h * 0.12); g.lineTo(x + w * 0.9, y + h * 0.86); g.lineTo(x + w * 0.1, y + h * 0.86); g.fill();
    g.fillStyle = '#1b1c1e'; g.beginPath(); g.arc(x + w * 0.52, y + h * 0.4, w * 0.05, 0, 7); g.fill();
    g.fillRect(x + w * 0.47, y + h * 0.46, w * 0.08, h * 0.2);
    g.fillRect(x + w * 0.36, y + h * 0.66, w * 0.28, h * 0.06);
  }
  {
    // the bollard's stripes: blue and white
    const [x, y, w, h] = R(DEC.bol);
    for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#ffffff' : C.sign; g.fillRect(x, y + (i * h) / 6, w, h / 6 + 1); }
  }
}

// ---------------------------------------------------------------- the place
export function createPapsaare(scene, world, { shadows = true, busy = () => false } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const TF = frame(TANK, TANK_U);
  const PF = frame(TOTEM, [0.419, -0.908]);           // (its faces to the west north west and east south east)
  const AF = frame(ADBLUE, [0.86, 0.5]);
  const LF = frame(LORRY[0], [LORRY[1][0] - LORRY[0][0], LORRY[1][1] - LORRY[0][1]]), LL = Math.hypot(LORRY[1][0] - LORRY[0][0], LORRY[1][1] - LORRY[0][1]);
  const DF = frame(DIRSIGN, [0.439, -0.898]);
  const BF = frame(BOX, [0.908, 0.419]);
  const CKP = frame(CK_PYL, [0, 1]);                   // (its faces to the west and east)
  const KF = frame(CK_KIOSK, [1, 0]);
  world.addClearing({ test: (x, z) => {
    if (x < 105 || x > 205 || z < 810 || z > 866) return false;
    const [s, v] = OL.sv(x, z);
    if (s > -1 && s < CAN.s1 + 1 && v > -1.5 && v < CAN.v1 + 1) return true;
    const [a, b] = TF.sv(x, z);
    if (Math.abs(a) < 4.5 && Math.abs(b) < 1.8) return true;
    return Math.hypot(x - TOTEM[0], z - TOTEM[1]) < 2.5 || Math.hypot(x - ADBLUE[0], z - ADBLUE[1]) < 2.5;
  } });
  const solid = (Fr, s, v, ls, lv, tall) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2, ...(tall ? { tall } : {}) }; };
  const along = (a, b, t = 0.35) => {
    const out = [], l = Math.hypot(b[0] - a[0], b[1] - a[1]), F = frame(a, [b[0] - a[0], b[1] - a[1]]), n = Math.max(1, Math.ceil(l / 3));
    for (let k = 0; k < n; k++) out.push(solid(F, ((k + 0.5) * l) / n, 0, l / n, t, 3.2));
    return out;
  };
  const noiseSolids = [];
  for (const w of NOISE) for (let i = 0; i < w.length - 1; i++) noiseSolids.push(...along(w[i], w[i + 1]));
  world.addSolids([
    solid(OL, SHOP.s / 2, SHOP.v / 2, SHOP.s, SHOP.v),
    ...ISLES.map(([s, v]) => solid(OL, s, v, 6.4, 1.3)), ...COLS.map(([s, v]) => solid(OL, s, v, 0.6, 0.6)),
    solid(TF, 0, 0, 7.6, 2.0), solid(PF, 0, 0, 1.9, 0.6), solid(AF, 0, 0, 2.6, 1.3), solid(BF, 0, 0, 2.4, 6.0),
    solid(LF, LL / 2, 0, LL, 1.4),
    { x: (CK.x0 + CK.x1) / 2, z: (CK.z0 + CK.z1) / 2, yaw: 0, hx: 0.7, hz: 3.0 },
    solid(KF, 0, 0, 4.6, 3.2), solid(CKP, 0, 0, 0.6, 1.4),
    ...noiseSolids,
  ]);

  // (the shared ground pictures painted now, behind the loading bar: on the road the first of them held a phone for 32 ms, 24 Dec 2026)
  jobs.add(groundTexturesSteps, 'ground pictures');
  let built = false, done = false;
  const decalPos = [], decalUv = [], decalNor = [], decalIdx = [];
  // a sign face from a to b (the viewer sees a on the left), y0..y1, the picture's rectangle R
  function decal(a, b, y0, y1, R, out = 0.03) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = dz / l, nz = -dx / l;
    const A2 = [a[0] + nx * out, a[1] + nz * out], B2 = [b[0] + nx * out, b[1] + nz * out], o = decalPos.length / 3;
    decalPos.push(A2[0], y0, A2[1], B2[0], y0, B2[1], B2[0], y1, B2[1], A2[0], y1, A2[1]);
    const u0 = R.x / DW, u1 = (R.x + R.w) / DW, v0 = 1 - (R.y + R.h) / DH, v1 = 1 - R.y / DH;
    decalUv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    for (let q = 0; q < 4; q++) decalNor.push(nx, 0, nz);
    decalIdx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  // a board seen from both sides: its front from a to b, its back the other way round
  const both = (a, b, y0, y1, R, t = 0.03) => { decal(a, b, y0, y1, R, t); decal(b, a, y0, y1, R, t); };

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    yield* groundTexturesSteps();          // (the shared ground pictures, one a step, if no place has painted them yet)
    yield 'frame';
    const A = areaKit(world, group, { shadows });
    yield;
    const p = A.p, G = h(...OL.at(14, 6)), k = paintScale();
    const RA = rowAtlas({ SW: [SHOP.s, SHOP.h], SE: [SHOP.v, SHOP.h], END: [SHOP.v, SHOP.h], BAND: [8, CAN.hi - CAN.lo], BANDT: [CAN.s1 - CAN.s0, CAN.hi - CAN.lo], CKB: [CK.z1 - CK.z0, CK.hi - CK.lo], KIOSK: [4.6, 2.9] }, 512, k);
    yield;
    yield* paintRows(RA.rows);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    yield;
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const ws = rowStrips(RA.rows);

    // ---- Olerex: the shop, its roof edge, the units on its roof, the container
    {
      const pts = [OL.at(0, 0), OL.at(SHOP.s, 0), OL.at(SHOP.s, SHOP.v), OL.at(0, SHOP.v)];
      const low = Math.min(...pts.map((q) => h(q[0], q[1]))) - 0.35, top = G + SHOP.h;
      // (outline turning clockwise seen from above: 0 the back, 1 the front by the canopy, 2 the road side, 3 the west end)
      ws.prism(pts, low, top, (i) => (i === 1 ? 'SE' : i === 2 ? 'SW' : 'END'), 0.02, low - G);
      const g = lid(pts, top - 0.03); p.add(g, 0x55585c, 0, 0, 0); g.dispose();
      for (let i = 0; i < 4; i++) A.bar(pts[i], pts[(i + 1) % 4], 0.2, SHOP.h - 0.05, SHOP.h + 0.3, 0x2b2e33, G);
      A.box(OL, 3.5, 4.5, 2.4, 1.6, SHOP.h, SHOP.h + 1.0, 0xc4c7cb, G); A.box(OL, 7.5, 3.5, 1.4, 1.2, SHOP.h, SHOP.h + 0.7, 0xc4c7cb, G);
      const by = h(...BOX);
      A.box(BF, 0, 0, 2.44, 6.06, -0.1, 2.6, 0x6e7378, by);
      for (let t = -2.8; t <= 2.8; t += 0.4) A.box(BF, 0, t, 2.5, 0.08, 0.05, 2.55, 0x5f6469, by);
    }
    yield;

    // ---- Olerex: the canopy, its columns and the two pump islands
    {
      const { s0, s1, v0, v1, lo, hi } = CAN;
      A.box(OL, (s0 + s1) / 2, (v0 + v1) / 2, s1 - s0 - 0.1, v1 - v0 - 0.1, lo + 0.06, hi - 0.06, 0xf2f2ef, G);
      const c = [OL.at(s0, v0), OL.at(s1, v0), OL.at(s1, v1), OL.at(s0, v1)];
      // the band: OLEREX on the road side, the far end and the back; plain against the shop
      [[c[0], c[1], 'BANDT'], [c[1], c[2], 'BANDT'], [c[2], c[3], 'BANDT'], [c[3], c[0], 'BAND']].forEach(([a, b, row]) => {
        ws.face(b, a, G + lo, G + hi, row); ws.face(a, b, G + lo, G + hi, row);
      });
      for (const [s, v] of COLS) A.box(OL, s, v, 0.5, 0.5, 0, lo, 0xf2c43a, G);
      for (const [s, v] of ISLES) {
        A.box(OL, s, v, 6.4, 1.2, -0.2, 0.18, 0xc4c6c7, G);
        A.box(OL, s, v, 6.42, 1.22, 0.1, 0.18, 0xf2c43a, G);
        for (const ds of [-1.8, 1.8]) {
          A.box(OL, s + ds, v, 0.95, 0.55, 0.18, 1.95, 0xeeeeec, G);
          A.box(OL, s + ds, v, 0.97, 0.57, 1.6, 1.95, 0xf2c43a, G);
          A.box(OL, s + ds, v, 0.5, 0.6, 1.0, 1.42, 0x2a2f36, G);
        }
      }
    }
    yield;

    // ---- Olerex: the price pylon, the gas tank, AdBlue, the lorry island, the flags, the direction sign
    {
      const yy = h(...TOTEM);
      A.box(PF, 0, 0, 1.8, 0.7, -0.3, 0.3, 0x9a9c9e, yy);
      A.box(PF, 0, 0, 1.6, 0.5, -0.3, 7.6, 0xf2c43a, yy);
      both(PF.at(-0.78, 0.26), PF.at(0.78, 0.26), yy + 0.7, yy + 7.4, DEC.olPyl, 0.005);
      decal(PF.at(0.78, -0.26), PF.at(-0.78, -0.26), yy + 0.7, yy + 7.4, DEC.olPyl, 0.005);
      const ty = h(...TANK);
      for (const s of [-2.3, 2.3]) A.box(TF, s, 0, 0.5, 1.5, -0.2, 0.7, 0xb8b6b0, ty);
      const cyl = new THREE.CylinderGeometry(0.9, 0.9, 6.8, 14).rotateZ(Math.PI / 2);
      p.add(cyl, 0xf1f0ec, TANK[0], ty + 1.5, TANK[1], TF.YAW); cyl.dispose();
      for (const sg of [-1, 1]) { const gg = new THREE.SphereGeometry(0.9, 12, 6).scale(0.4, 1, 1); const [x, z] = TF.at(sg * 3.4, 0); p.add(gg, 0xf1f0ec, x, ty + 1.5, z, TF.YAW); gg.dispose(); }
      const band = new THREE.CylinderGeometry(0.915, 0.915, 0.5, 14).rotateZ(Math.PI / 2);
      { const [x, z] = TF.at(-2.6, 0); p.add(band, 0xf2c43a, x, ty + 1.5, z, TF.YAW); }
      band.dispose();
      for (const sg of [-1, 1]) decal(TF.at(sg * 1.6, sg * 0.93), TF.at(-sg * 1.6, sg * 0.93), ty + 1.35, ty + 1.85, DEC.gas, 0.0);
      A.box(TF, 0, 0, 0.6, 0.4, 2.35, 2.75, 0x9a9da2, ty);
      const ay = h(...ADBLUE);
      A.box(AF, 0, 0, 2.6, 1.3, -0.2, 2.3, 0xf4f4f2, ay);
      A.box(AF, 0, 0, 2.7, 1.4, 2.3, 2.45, 0x1e5bb0, ay);
      both(AF.at(-1.1, 0.66), AF.at(1.1, 0.66), ay + 1.3, ay + 2.0, DEC.adblue, 0.01);
      decal(AF.at(1.1, -0.66), AF.at(-1.1, -0.66), ay + 1.3, ay + 2.0, DEC.adblue, 0.01);
      const ly = h(...LORRY[0]);
      A.box(LF, LL / 2, 0, LL, 1.4, -0.2, 0.2, 0xc4c6c7, ly);
      for (let t = 0.5; t < LL; t += 1.0) A.box(LF, t, 0, 0.5, 1.44, 0.12, 0.21, (Math.round(t) % 2) ? 0xf2c43a : 0x26282c, ly);
      for (const t of [LL * 0.35, LL * 0.65]) {
        A.box(LF, t, 0, 0.6, 1.0, 0.2, 2.1, 0xeeeeec, ly); A.box(LF, t, 0, 0.62, 1.02, 1.75, 2.1, 0xf2c43a, ly);
        A.box(LF, t, 0, 0.64, 0.5, 1.1, 1.5, 0x2a2f36, ly);
      }
      const [px, pz] = LF.at(0.6, 0), pyy = h(px, pz);
      A.box(LF, 0.6, 0, 0.5, 1.0, 0.2, 4.4, 0xf2c43a, ly);
      for (const sg of [-1, 1]) { const q = LF.at(0.6 + sg * 0.26, -0.48 * sg), r = LF.at(0.6 + sg * 0.26, 0.48 * sg); decal(r, q, pyy + 1.6, pyy + 4.3, DEC.lorry, 0.0); }
      for (const [x, z] of FLAGS) {
        const y = h(x, z);
        const pole = new THREE.CylinderGeometry(0.05, 0.07, 8, 6); p.add(pole, 0xe8eaec, x, y + 4, z); pole.dispose();
        const FF = frame([x, z], [0.439, -0.898]);
        both(FF.at(0.06, 0), FF.at(1.26, 0), y + 6.2, y + 7.95, DEC.olFlag, 0.0);
      }
      const dy = h(...DIRSIGN);
      for (const s of [-0.85, 0.85]) A.box(DF, s, 0, 0.08, 0.08, -0.2, 3.2, 0x9a9da2, dy);
      decal(DF.at(-1.15, -0.06), DF.at(1.15, -0.06), dy + 1.6, dy + 3.27, DEC.dir, 0.0);
      A.box(DF, 0, 0.02, 2.3, 0.04, 1.6, 3.27, 0xb8bcc2, dy);
    }
    yield;

    // ---- the roundabout's kerb ring and chevron boards, the island at Kahva tee
    {
      const n = 96;
      for (let i = 0; i < n; i++) {
        const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
        const a = [RB[0] + Math.cos(a0) * RB_R, RB[1] + Math.sin(a0) * RB_R], b = [RB[0] + Math.cos(a1) * RB_R, RB[1] + Math.sin(a1) * RB_R];
        A.bar(a, b, 0.3, -0.15, 0.14, i % 2 ? 0xeeeeec : 0x2c2e32);
        if (jobs.late()) yield;
      }
      for (const deg of CHEVRONS) {
        const a = (deg * Math.PI) / 180, ox = Math.cos(a), oz = Math.sin(a), c = [RB[0] + ox * (RB_R - 1.0), RB[1] + oz * (RB_R - 1.0)];
        const F = frame(c, [-oz, ox]), y = h(...c);
        for (const s of [-0.6, 0.6]) A.box(F, s, 0.05, 0.07, 0.07, -0.2, 1.75, 0x9a9da2, y);
        decal(F.at(-1.0, -0.02), F.at(1.0, -0.02), y + 0.75, y + 1.75, DEC.chev, 0.0);
        A.box(F, 0, 0.01, 2.0, 0.03, 0.75, 1.75, 0xb8bcc2, y);
      }
      // Kahva tee's island: kerbs round it, pavers on top, the crossing signs and the blue and white bollards
      const ky = Math.max(...KAHVA.map(([x, z]) => h(x, z)));
      for (let i = 0; i < 3; i++) A.bar(KAHVA[i], KAHVA[(i + 1) % 3], 0.2, -0.2, 0.14, 0xd8d6d2, ky);
      { const g = lid(KAHVA, ky + 0.13); p.add(g, 0xa9a39b, 0, 0, 0); g.dispose(); }
      for (const [x, z] of [KAHVA[0], KAHVA[2]]) {
        const y = h(x, z), F = frame([x, z], [0.94, 0.34]);
        const pole = new THREE.CylinderGeometry(0.04, 0.04, 2.9, 6); p.add(pole, 0x9a9da2, x, y + 1.45, z); pole.dispose();
        both(F.at(-0.3, 0.05), F.at(0.3, 0.05), y + 2.2, y + 2.8, DEC.walk, 0.0);
      }
      for (const [x, z] of [KAHVA[1], [(KAHVA[0][0] + KAHVA[2][0]) / 2 + 0.6, (KAHVA[0][1] + KAHVA[2][1]) / 2]]) {
        const y = ky + 0.13, F = frame([x, z], [1, 0]);
        const cyl = new THREE.CylinderGeometry(0.11, 0.11, 0.95, 10); p.add(cyl, 0xf4f4f2, x, y + 0.48, z); cyl.dispose();
        for (const sg of [-1, 1]) { decal(F.at(-0.1, 0.12 * sg), F.at(0.1, 0.12 * sg), y + 0.1, y + 0.9, DEC.bol, 0.0); decal(F.at(0.12 * sg, -0.1), F.at(0.12 * sg, 0.1), y + 0.1, y + 0.9, DEC.bol, 0.0); }
      }
    }
    yield;

    // ---- the green noise walls: a concrete foot, grey posts every 3 m, green panels
    for (const w of NOISE) {
      for (let i = 0; i < w.length - 1; i++) {
        const a = w[i], b = w[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), F = frame(a, [b[0] - a[0], b[1] - a[1]]), n = Math.max(1, Math.round(l / 3));
        for (let j = 0; j < n; j++) {
          const s0 = (j * l) / n, s1 = ((j + 1) * l) / n, sm = (s0 + s1) / 2, y = Math.min(h(...F.at(s0, 0)), h(...F.at(s1, 0)));
          A.box(F, sm, 0, s1 - s0, 0.3, -0.4, 0.55, 0x8f9092, y);
          A.box(F, sm, 0, s1 - s0 - 0.1, 0.1, 0.55, 2.95, 0x78b884, y);
          A.box(F, sm, 0, s1 - s0 - 0.1, 0.12, 1.72, 1.8, 0x5f9f6b, y);
          A.box(F, s0, 0, 0.16, 0.2, -0.2, 3.05, 0x8b9096, y);
        }
        const y = h(...b);
        A.box(F, l, 0, 0.16, 0.2, -0.2, 3.05, 0x8b9096, y);
        yield;
      }
    }

    // ---- Circle K: the canopy, its columns, the pump island, the kiosk, the pylon, the flags
    {
      const g0 = h((CK.x0 + CK.x1) / 2, (CK.z0 + CK.z1) / 2), F = frame([CK.x0, CK.z0], [1, 0]);
      const lx = CK.x1 - CK.x0, lz = CK.z1 - CK.z0;
      A.box(F, lx / 2, lz / 2, lx - 0.1, lz - 0.1, CK.lo + 0.05, CK.hi - 0.05, 0xf2f1ed, g0);
      const c = [[CK.x0, CK.z0], [CK.x1, CK.z0], [CK.x1, CK.z1], [CK.x0, CK.z1]];
      for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4]; ws.face(b, a, g0 + CK.lo, g0 + CK.hi, 'CKB'); ws.face(a, b, g0 + CK.lo, g0 + CK.hi, 'CKB'); }
      const mx = (CK.x0 + CK.x1) / 2;
      A.box(F, lx / 2, lz / 2, 1.2, 6.0, -0.2, 0.18, 0xc4c6c7, g0);
      for (const dz of [-2.0, 2.0]) {
        A.box(F, lx / 2, lz / 2 + dz, 0.55, 0.95, 0.18, 1.9, 0xe8e6e1, g0);
        A.box(F, lx / 2, lz / 2 + dz, 0.57, 0.97, 1.6, 1.9, 0xd6150c, g0);
        A.box(F, lx / 2, lz / 2 + dz, 0.6, 0.5, 1.0, 1.4, 0x2a2f36, g0);
      }
      A.box(F, lx / 2, lz / 2, 0.36, 0.36, 0.18, CK.lo, 0x9a9da2, g0);
      void mx;
      // the kiosk
      const ky = h(...CK_KIOSK), kp = [KF.at(-2.3, -1.6), KF.at(2.3, -1.6), KF.at(2.3, 1.6), KF.at(-2.3, 1.6)];
      ws.prism(kp, ky - 0.3, ky + 2.9, (i) => (i % 2 ? 'KIOSK' : 'KIOSK'), 0.02, -0.3);
      const lg = lid(kp, ky + 2.88); p.add(lg, 0xd5d6d8, 0, 0, 0); lg.dispose();
      A.box(KF, 0, 0, 4.8, 3.4, 2.9, 3.05, 0xd6150c, ky);
      // the pylon
      const py = h(...CK_PYL);
      A.box(CKP, 0, 0, 0.6, 1.4, -0.3, 0.3, 0x9a9c9e, py);
      A.box(CKP, 0, 0, 0.4, 1.2, -0.3, 4.4, 0x5c6066, py);
      both(CKP.at(-0.21, -0.6), CKP.at(-0.21, 0.6), py + 0.5, py + 4.3, DEC.ckPyl, 0.005);
      decal(CKP.at(0.21, 0.6), CKP.at(0.21, -0.6), py + 0.5, py + 4.3, DEC.ckPyl, 0.005);
      CK_FLAGS.forEach(([x, z], i) => {
        const y = h(x, z), pole = new THREE.CylinderGeometry(0.05, 0.07, 8, 6); p.add(pole, 0xe8eaec, x, y + 4, z); pole.dispose();
        const FF = frame([x, z], [0.3, 0.95]);
        both(FF.at(0.06, 0), FF.at(1.26, 0), y + 6.2, y + 7.95, i === 1 ? DEC.orFlag : DEC.ckFlag, 0.0);
      });
      COOP_FLAGS.forEach(([x, z]) => {
        const y = h(x, z), pole = new THREE.CylinderGeometry(0.05, 0.07, 7, 6); p.add(pole, 0xe8eaec, x, y + 3.5, z); pole.dispose();
        const FF = frame([x, z], [0.42, -0.9]);
        both(FF.at(0.06, 0), FF.at(1.0, 0), y + 4.0, y + 6.9, DEC.coopFlag, 0.0);
      });
    }
    yield;

    {
      const wm = ws.mesh(new THREE.MeshLambertMaterial({ map: wallTex, side: THREE.FrontSide })); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.2, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(wallTex);
    yield 'frame';
    jobs.upload(decTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  // the Coop's walls, painted on the map's block
  function coop(P, W) {
    const len = W.len, top = Math.min(P.y1, W.eaves);
    P.r(0, P.y0, len, P.y1, '#3b4048');
    for (let x = 0.6; x < len; x += 1.2) P.r(x, P.y0, x + 0.04, P.y1, '#454b54');
    if (W.foot > 1.6) return;
    P.r(0, P.y0, len, 0.4, '#5b6067');
    P.r(0, top - 1.4, len, top, '#9aa1a9');
    P.r(0, top - 1.45, len, top - 1.4, '#7d848c');
    const front = W.nx < -0.75 && len > 30, corner = W.nx < -0.4 && W.nz > 0.6 && len > 20;
    if (!front && !corner) {
      if (len > 25) for (let x = 6; x < len - 6; x += 14) P.r(x, 0.3, x + 1.2, 2.4, '#565b62');
      return;
    }
    const c = P.c;
    const logo = (x, y, size) => {
      c.save(); c.font = `800 ${size * P.ppm}px "Arial Rounded MT Bold", "Helvetica Neue", Arial, sans-serif`;
      c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
      c.lineWidth = size * 0.16 * P.ppm; c.strokeStyle = '#ffffff'; c.strokeText('coop', P.X(x), P.Y(y));
      c.fillStyle = C.coopBlue; c.fillText('coop', P.X(x), P.Y(y)); c.restore();
    };
    if (front) {
      // (the long front to the car park, from its north end): coop big, Maksimarket and 9-22 on their band, shop windows
      logo(len * 0.3, 4.6, 2.6);
      P.r(len * 0.5, 3.9, len * 0.86, 5.1, C.coopBlue);
      P.text('Maksimarket', len * 0.64, 4.5, 0.85, '#ffffff', '700 %px Arial, sans-serif');
      P.r(len * 0.78, 3.95, len * 0.85, 5.05, '#d83a2e'); P.text('9-22', len * 0.815, 4.5, 0.6, '#ffffff', '800 %px Arial, sans-serif');
      P.r(len * 0.06, 0.4, len * 0.2, 2.6, '#2c3038'); P.grad(len * 0.06 + 0.1, 0.45, len * 0.2 - 0.1, 2.5, '#8fa3b2', '#4a5c69');
      P.r(len * 0.88, 0.4, len - 0.6, 3.2, '#2c3038'); P.grad(len * 0.88 + 0.1, 0.45, len - 0.7, 3.1, '#8fa3b2', '#4a5c69');
      for (let x = len * 0.88 + 1.2; x < len - 0.7; x += 1.5) P.r(x, 0.45, x + 0.06, 3.1, '#2c3038');
      P.r(len * 0.42, 0.4, len * 0.48, 2.2, '#565b62');
    } else {
      // the corner: the glass entrance under its canopy, coop over it
      P.r(len * 0.15, 0.4, len * 0.85, 3.4, '#2c3038'); P.grad(len * 0.15 + 0.1, 0.45, len * 0.85 - 0.1, 3.3, '#9cb0bf', '#4a5c69');
      for (let x = len * 0.15 + 1.6; x < len * 0.85; x += 1.6) P.r(x, 0.45, x + 0.07, 3.3, '#2c3038');
      P.r(len * 0.4, 0.4, len * 0.6, 2.6, '#1f2328'); P.grad(len * 0.4 + 0.08, 0.45, len * 0.6 - 0.08, 2.55, '#b4c5d1', '#566a78');
      P.r(len * 0.12, 3.4, len * 0.88, 3.75, '#c9ccd0');
      logo(len * 0.5, top - 2.6, 1.9);
      P.r(len * 0.86, 1.2, len * 0.95, 2.4, '#d83a2e');
    }
  }

  let skinned = false;
  return {
    info: () => ({ built, done, skinned }),
    update(car) {
      if (!car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (!skinned && world.ready(480, 910) && world.ready(450, 890) && !busy()) {
        skinned = true;
        skinHouses(world, group, [{ name: 'papsaare coop', sec: '2_2', base: 243, at: [503.2, 916.6], r: 75, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only: coop }] }], { label: 'prn papsaare coop', shadows, ppm: 10, far: 10 });
        return;
      }
      if (built || busy()) return;
      if (![OL.at(0, 0), OL.at(CAN.s1, CAN.v1), TOTEM, TANK, [CK.x0, CK.z0], CK_KIOSK, RB, ...NOISE.map((w) => w[0]), ...NOISE.map((w) => w[w.length - 1])].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'prn papsaare');
    },
  };
}
