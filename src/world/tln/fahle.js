// Fahle by Tartu maantee (Martin, 1 Dec 2026, the "areafahle" folder: a map outline from Fahle to the Ülemiste junction
// and Street View shots of April 2023, August 2024 and October 2025; batch 1 of that area: the Fahle side). Tallinn only.
//
// What the shots show and is built here:
//  - the Fahle tower (Tartu mnt 84a): the old paper mill's limestone tower, seven tall storeys of grey limestone with
//    rows of tall windows (dark red panels in some of them), a cornice, then a recessed glazed storey and the glass box
//    of five storeys on top, a mosaic of blue and teal panes with white opening lights, overhanging the old tower at the
//    road end and over the lower limestone wing behind it. The map's own block of the tower (the box drawn down to the
//    ground) is cut away (the triangles over 60.5 m inside its outline) and drawn again;
//  - the other limestone mill buildings of the Fahle quarter along the road (Tartu mnt 80 to 82: Postimees, Apollo,
//    Argentiina, Workland, the halls behind): their walls painted as limestone with tall white-framed windows, shop
//    windows on the ground floor to the road, through skinHouses on the map's own blocks (their roofs stay to land on);
//  - the old limestone wall along the road south east of the Sossimägi junction (OpenStreetMap's wall, 117 m) with its
//    blind arches and its pillars;
//  - the brick chimney in the yard behind Workland (read on the Land Board's air photo) and the red and white chimney
//    of the Ülemiste boiler house (Masina 18);
//  - across the road, Tartu mnt 85: the yellow house of Riigi Kinnisvara and the grey green one beside it, painted.
// Measured on OpenStreetMap's outlines, the map's LOD2 blocks and the Land Board's 10 cm air photo (never pasted).
// Built through the work queue in steps when the car comes within 480 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { addHouseColours } from '../streetkit.js';
import { skinHouses } from '../houseskin.js';
import { rowAtlas, rowStrips, lid, canvasTex } from './culture.js';

const S7 = { sec: '-5_7', x0: -4000, z0: 3680 };
const CENTRE = [-3680, 4215];

// ---------------------------------------------------------------- the tower: its outline in the map's block (the glass box's)
const TA = [-3651.0, 4244.5], TD = [-3683.2, 4286.1];
const TF = frame(TA, [TD[0] - TA[0], TD[1] - TA[1]]);           // s from the road end along the tower, v across (-TW..0)
const TL = 52.6, TW = 13.36;
const inTower = (x, z, m = 0.3) => { const [s, v] = TF.sv(x, z); return s > -m && s < TL + m && v > -TW - m && v < m; };
const TOWER_CUT = 60.5;                                         // the map's triangles of the tower: over this, inside it
const H = { base: 28.6, glass0: 32.0, top: 52.6, wing: 20.5 };   // heights over the ground at its foot
// ---------------------------------------------------------------- the old wall along the road (OpenStreetMap 90709479)
const W0 = [-3614.6, 4236.9], W1 = [-3522.7, 4309.9];
const WF = frame(W0, [W1[0] - W0[0], W1[1] - W0[1]]);
const WL = Math.hypot(W1[0] - W0[0], W1[1] - W0[1]), BAY = 9;
// ---------------------------------------------------------------- the chimneys: foot, radius at the foot and the top, height
const CHIMNEYS = [
  { at: [-3751.0, 4249.0], r0: 2.5, r1: 1.55, h: 48, kind: 'brick' },
  { at: [-3882.1, 4283.1], r0: 4.6, r1: 3.7, h: 76, kind: 'red' },
];

// the things before the fronts (from the shots of October 2025 and the air photo)
const TOTEM = [-3717.3, 4135.4], MENORAH = [-3735.5, 4111.5], FLAGS = [-3728.9, 4122.4], FSIGN = [-3668.7, 4187.7];
const PMSIGN = [[-3745.0, 4115.7], [-3750.6, 4110.1]];            // the Postimees name over the roof of Tartu mnt 80
const COL = { lime: '#b8b2a5', limeDark: '#9d978b', limeLight: '#cbc6ba', frame: '#ebe8e1', glassDark: '#2f3a44', red: '#7d3a31', yellow: '#e4cf86', green: '#a3a991' };
const lift = (hex, f) => '#' + [1, 3, 5].map((i) => Math.max(0, Math.min(255, Math.round(parseInt(hex.slice(i, i + 2), 16) * f))).toString(16).padStart(2, '0')).join('');

// ---------------------------------------------------------------- painting: limestone (both painters take r(x0, y0, x1, y1, col))
function rng(seed) { let s = seed % 2147483647 || 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); }
function ashlar(P, x0, y0, x1, y1, seed, course = 0.34) {
  const r = rng(seed);
  P.r(x0, y0, x1, y1, COL.lime);
  // blocks a shade lighter or darker, a handful a square metre at most
  const n = Math.round((x1 - x0) * (y1 - y0) * 0.35);
  for (let k = 0; k < n; k++) {
    const y = y0 + Math.floor(r() * (y1 - y0) / course) * course, x = x0 + r() * (x1 - x0), w = 0.5 + r() * 1.1;
    P.r(x, y, Math.min(x1, x + w), Math.min(y1, y + course), r() < 0.5 ? 'rgba(255,252,240,0.13)' : 'rgba(70,64,58,0.11)');
  }
  for (let y = y0 + course; y < y1; y += course) P.r(x0, y - 0.012, x1, y + 0.012, 'rgba(60,56,50,0.16)');
}
// a tall window of the mill: white frame, small panes; red: a dark red panel in its lower half
function millWin(P, x, y, w, h, { red = false, glass = '#46535f' } = {}) {
  P.r(x - w / 2 - 0.1, y - 0.12, x + w / 2 + 0.1, y + h + 0.06, COL.limeLight);     // the stone surround and sill
  P.r(x - w / 2, y, x + w / 2, y + h, COL.frame);
  P.r(x - w / 2 + 0.07, y + 0.07, x + w / 2 - 0.07, y + h - 0.07, glass);
  if (red) P.r(x - w / 2 + 0.07, y + 0.07, x + w / 2 - 0.07, y + h * 0.42, COL.red);
  P.r(x - 0.025, y, x + 0.025, y + h, COL.frame);
  for (const t of [0.42, 0.72]) P.r(x - w / 2, y + h * t - 0.02, x + w / 2, y + h * t + 0.02, COL.frame);
}

// ---------------------------------------------------------------- the LOD walls of the quarter, painted (houseskin's painter)
// x along the wall from the viewer's left, y up from the wall's ground line
function limeWall({ shops = false, storey = 3.9, pitch = 2.9, red = 0 } = {}) {
  return (P, W) => {
    const L = W.len, low = P.y0, top = P.y1, seed = Math.round(Math.abs(W.mid[0] * 7.1 + W.mid[1] * 3.3)) % 997 + 3, r = rng(seed);
    ashlar(P, 0, low, L, top, seed);
    P.r(0, low, L, 0.55, COL.limeDark);                                           // the plinth
    const eaves = Math.min(W.eaves, top) - 0.6;
    if (eaves - W.foot > 2.2) P.r(0, eaves + 0.05, L, eaves + 0.4, COL.limeLight);   // the cornice under the eaves
    const n = Math.max(1, Math.round((L - 1.2) / pitch));
    const g0 = Math.max(W.foot, 0) + 0.9;
    const floors = Math.max(0, Math.floor((eaves - g0 - 0.4) / storey));
    for (let f = 0; f < floors; f++) {
      const y = g0 + f * storey + (f === 0 && shops ? 0 : 0.5), wh = f === 0 && shops ? storey - 1.0 : Math.min(2.4, storey - 1.3);
      for (let k = 0; k < n; k++) {
        const x = (k + 0.5) * L / n;
        if (W.topAt(x) - 0.4 < y + wh || W.botAt(x) > y - 0.3) continue;
        if (f === 0 && shops) {
          // the ground floor's big windows and doors, now shops and restaurants
          const w = Math.min(2.2, L / n - 0.6);
          P.r(x - w / 2 - 0.12, -0.05, x + w / 2 + 0.12, wh + 0.1, '#3b3f44');
          P.grad(x - w / 2, 0.05, x + w / 2, wh, '#7d8e9b', '#2b333b');
          if (r() < 0.25) P.r(x - 0.03, 0.05, x + 0.03, wh, '#3b3f44');
          continue;
        }
        millWin(P, x, y, Math.min(1.3, L / n - 0.7), wh, { red: red > 0 && r() < red });
      }
    }
  };
}
// Tartu mnt 85: a rendered house of two storeys on a limestone plinth
function renderedWall(col) {
  return (P, W) => {
    const L = W.len, low = P.y0, top = P.y1;
    P.r(0, low, L, top, col);
    P.r(0, low, L, 0.9, COL.limeDark);
    for (let y = 0.15; y < 0.9; y += 0.3) P.r(0, y - 0.012, L, y + 0.012, 'rgba(50,46,40,0.2)');
    const eaves = Math.min(W.eaves, top);
    P.r(0, eaves - 0.45, L, eaves, lift(col, 1.08));
    const n = Math.max(1, Math.round((L - 1) / 2.6));
    for (const y of [1.5, 4.7]) {
      if (y + 1.8 > eaves - 0.5) continue;
      for (let k = 0; k < n; k++) {
        const x = (k + 0.5) * L / n;
        if (W.topAt(x) - 0.4 < y + 1.8 || W.botAt(x) > y - 0.3) continue;
        P.win(x - 0.6, y, x + 0.6, y + 1.75, { frame: '#f6f4ee', glass: '#4c5966', bars: 1, rails: 1, surround: 0.1, sc: '#f2efe6', sill: 0.08 });
      }
    }
  };
}

// ---------------------------------------------------------------- the houses (base: the LOD2 block's base height in cm)
const LIME = { kind: 'smooth', wall: [184, 178, 165], corners: false, eaves: false, floors: [], attic: null };
const QUARTER = [
  { name: 'Tartu mnt 80 (Postimees)', base: 2481, at: [-3773, 4160], r: 75, red: 0.1 },
  { name: 'Tartu mnt 80, the north block', base: 2413, at: [-3794, 4107], r: 45 },
  { name: 'Tartu mnt 80d (Apollo)', base: 3220, at: [-3738, 4191], r: 60 },
  { name: 'Tartu mnt 80e', base: 3427, at: [-3700, 4180], r: 28 },
  { name: 'Tartu mnt 82 (Workland)', base: 3529, at: [-3702, 4220], r: 50 },
  { name: 'Tartu mnt 80f', base: 3437, at: [-3737, 4232], r: 25 },
  { name: 'Tartu mnt 84a (round the tower)', base: 3624, at: [-3690, 4255], r: 60, red: 0.2, pick: (x, z, top) => !(inTower(x, z) && top > TOWER_CUT) },
  { name: 'Tartu mnt 80l', base: 3571, at: [-3740, 4283], r: 35 },
  { name: 'Tartu mnt 80k', base: 3267, at: [-3773, 4277], r: 50 },
  { name: 'Tartu mnt 80k, the small hall', base: 3491, at: [-3744, 4260], r: 15 },
];
const ACROSS = [
  { name: 'Tartu mnt 85 (Riigi Kinnisvara, yellow)', base: 3267, at: [-3662, 4080], r: 60, col: COL.yellow },
  { name: 'Tartu mnt 85, the grey green house', base: 3456, at: [-3659, 4118], r: 35, col: COL.green },
  { name: 'Tartu mnt 85/1', base: 3446, at: [-3633, 4079], r: 18, col: COL.green },
];
const towardRoad = (W) => W.nx * 0.668 - W.nz * 0.744;            // + facing north east (to Tartu mnt from the Fahle side)
// the fronts to the road the shots show, by the wall's middle (x from the viewer's left = the wall's south east end)
const FRONTS = [
  { near: [-3728.1, 4129.3], draw(P, W) {                                 // Apollo: the big letters over the ground floor, flags before it
    P.text('APOLLO', W.len * 0.58, 6.2, 1.5, '#f2f0ea', '600 %px "Helvetica Neue", Arial, sans-serif');
  } },
  { near: [-3745.0, 4110.1], draw(P) {                                     // Argentiina and neutro over their doors
    P.r(4.6, 4.05, 8.6, 5.05, '#2b2621'); P.text('ARGENTIINA', 6.6, 4.62, 0.5, '#d9b36a', '700 %px Georgia, serif'); P.text('restoran', 6.6, 4.25, 0.22, '#d9b36a');
    P.text('neutro', 13.6, 4.6, 0.6, '#eeeeea', '600 %px "Helvetica Neue", Arial, sans-serif');
    P.r(10.4, 0, 12.6, 3.3, '#2a2e33'); P.grad(10.55, 0.05, 12.45, 3.2, '#6f7f8b', '#252c33');
  } },
  { near: [-3677.1, 4188.7], draw(P, W) {                                  // Workland: the new big windows of the ground floor, its name
    P.text('WORKLAND', W.len * 0.5, 4.3, 0.55, '#eeeeea', '500 %px "Helvetica Neue", Arial, sans-serif', 'center');
    P.r(W.len * 0.5 - 1.2, 0, W.len * 0.5 + 1.2, 3.4, '#2e3338'); P.grad(W.len * 0.5 - 1.05, 0.05, W.len * 0.5 + 1.05, 3.3, '#7b8a95', '#283038');
    P.r(W.len * 0.5 - 2.3, 3.0, W.len * 0.5 - 1.6, 3.35, '#7a3f2c'); P.text('82', W.len * 0.5 - 1.95, 3.17, 0.2, '#f1e6dc');
  } },
];
const frontOf = (W) => FRONTS.find((f) => Math.hypot(f.near[0] - W.mid[0], f.near[1] - W.mid[1]) < 2.5);

export function fahleWalls(walls) {
  if (!TALLINN) return;
  const hex = (c) => parseInt(c.slice(1), 16);
  const list = [
    ...QUARTER.map((Q) => ({ base: Q.base, x: Q.at[0], z: Q.at[1], wall: 0xb8b2a5, roof: 0x666b70, reach: Q.r, plain: true, ...(Q.base === 3624 ? { cut: (x, z, top) => top > TOWER_CUT && inTower(x, z) } : {}) })),
    ...ACROSS.map((Q) => ({ base: Q.base, x: Q.at[0], z: Q.at[1], wall: hex(Q.col), roof: 0x77797c, reach: Q.r, plain: true })),
  ];
  // (an entry the colour survey already has for the same block takes these looks in place: the nearest one wins)
  const a = walls && walls.sectors && walls.sectors[S7.sec];
  const extra = a && ((walls.extra ||= {})[S7.sec] ||= {});
  const fresh = [];
  for (const e of list) {
    let hit = false;
    if (a) for (let i = 0; i < a.length; i += 4) {
      if (a[i] !== e.base || Math.hypot(a[i + 1] / 10 + S7.x0 - e.x, a[i + 2] / 10 + S7.z0 - e.z) > e.reach) continue;
      a[i + 3] = (a[i + 3] & 0x1000000) | e.wall;
      extra[i / 4] = { roof: e.roof, reach: e.reach, plain: true, cut: e.cut };
      hit = true;
    }
    if (!hit) fresh.push(e);
  }
  addHouseColours(walls, S7.sec, S7.x0, S7.z0, fresh);
}

// ---------------------------------------------------------------- the tower's and the wall's own pictures
function paintLime(R) {
  // one storey of the old tower, 11.2 m (four bays) repeated: plain, and with the red panels
  for (const [name, red] of [['LF', false], ['LR', true]]) {
    const P = R[name].P, m = R[name].m, h = R[name].h;
    ashlar(P, 0, 0, m, h, name === 'LF' ? 11 : 23);
    for (let k = 0; k < 4; k++) millWin(P, 1.4 + k * 2.8, 0.75, 1.3, 2.35, { red: red && k % 2 === 0 });
  }
  {
    // the ground storey: the plinth, two tall openings and a door a bay
    const P = R.LG.P, m = R.LG.m, h = R.LG.h;
    ashlar(P, 0, 0, m, h, 31);
    P.r(0, 0, m, 0.7, COL.limeDark);
    for (let k = 0; k < 4; k++) millWin(P, 1.4 + k * 2.8, 1.2, 1.3, 2.6, {});
    P.r(0, h - 0.3, m, h, COL.limeLight);
  }
  {
    // the cornice: a band of lighter stone, a dark line under it
    const P = R.LC.P, m = R.LC.m, h = R.LC.h;
    ashlar(P, 0, 0, m, h, 41);
    P.r(0, 0.2, m, 0.28, 'rgba(50,46,40,0.25)');
    P.r(0, 0.28, m, h, COL.limeLight);
    for (let s = 0.35; s < m; s += 0.7) P.r(s, 0.28, s + 0.3, 0.5, COL.limeDark);    // the dentils
  }
}
function paintGlass(R) {
  // the glass box: storeys of panes 1.2 m wide in blues and teals, mullions, white opening lights here and there
  const tones = ['#4e7f95', '#3d6e86', '#5a93a4', '#2f5f77', '#6aa1ad', '#46778f', '#3a6a7e', '#7fb0ba', '#527c8c'];
  for (const [name, seed] of [['GA', 5], ['GB', 9]]) {
    const P = R[name].P, m = R[name].m, h = R[name].h, r = rng(seed);
    P.r(0, 0, m, h, '#2d3e48');
    for (let s = 0; s < m - 0.01; s += 1.2) {
      for (const [y0, y1] of [[0.1, 1.5], [1.5, 3.1], [3.1, 3.9]]) {
        P.r(s + 0.04, y0 + 0.03, s + 1.16, y1 - 0.03, tones[Math.floor(r() * tones.length)]);
        if (r() < 0.22) P.r(s + 0.04, y0 + 0.03, s + 1.16, y1 - 0.03, 'rgba(230,240,245,0.22)');    // the sky in it
      }
      if (r() < 0.16) { const y = 1.7 + r() * 0.6; P.r(s + 0.45, y, s + 0.75, y + 0.9, '#eef2f2'); }   // an opening light
    }
    for (let s = 0; s < m; s += 1.2) P.r(s - 0.03, 0, s + 0.03, h, '#9fb2ba');
    P.r(0, 0, m, 0.1, '#9fb2ba'); P.r(0, 3.9, m, 4, '#c6d2d6');
  }
  {
    // the recessed storey under the box: dark glass, slim posts
    const P = R.GR.P, m = R.GR.m, h = R.GR.h;
    P.grad(0, 0, m, h, [[0, '#56656f'], [1, '#1f272e']]);
    for (let s = 0; s < m; s += 2.4) P.r(s - 0.05, 0, s + 0.05, h, '#8e9aa1');
  }
  {
    // the old wall's bays: limestone rubble, a blind arch a bay, the pillars between are boxes of their own
    const P = R.AR.P, m = R.AR.m, h = R.AR.h, r = rng(77);
    P.r(0, 0, m, h, '#a9a294');
    for (let k = 0; k < m * h * 6; k++) {
      const x = r() * m, y = r() * h, w = 0.25 + r() * 0.45, hh = 0.12 + r() * 0.2;
      P.r(x, y, x + w, y + hh, ['#b9b2a2', '#9a9385', '#c2bbab', '#8f897d', '#aea797'][Math.floor(r() * 5)]);
    }
    for (const c of [2.25, 6.75]) {
      // the arch: a darker recess with a round head, its voussoirs lighter
      const w = 3.1, y0 = 0.3, y1 = 1.35, rr = w / 2;
      P.r(c - rr - 0.12, y0, c + rr + 0.12, y1, '#cfc8b8');
      P.r(c - rr, y0, c + rr, y1, '#857e72');
      for (let a = 0; a <= 16; a++) {
        const t = Math.PI * (a / 16), x = c - Math.cos(t) * rr, y = y1 + Math.sin(t) * rr * 0.55;
        P.r(x - 0.16, y - 0.1, x + 0.16, y + 0.12, '#cfc8b8');
      }
      for (let a = 0; a < 16; a++) {
        const t = Math.PI * ((a + 0.5) / 16), x = c - Math.cos(t) * (rr - 0.14), y = y1 + Math.sin(t) * (rr - 0.14) * 0.55;
        P.r(Math.min(x, c), y1, Math.max(x, c) + 0.01, y, '#857e72');
      }
      P.r(c - rr, y0, c + rr, y0 + 0.08, 'rgba(255,255,255,0.12)');
    }
    P.r(0, h - 0.12, m, h, '#c4bdae');
  }
}

function paintSigns(R, G) {
  {
    // the column: light grey, the names of the houses' tenants down it, the Fahle mark at its foot
    const P = R.TO.P, m = R.TO.m, h = R.TO.h;
    P.r(0, 0, m, h, '#dcdbd7'); P.r(0.08, 0.08, m - 0.08, h - 0.08, '#e6e5e1');
    P.text('Postimees', m / 2, 5.0, 0.24, '#3c3f45', '700');
    ['APOLLO', 'FINEST', 'Miele', 'betsson'].forEach((t, i) => P.text(t, m / 2, 4.2 - i * 0.62, 0.22, '#3c3f45', '700'));
    for (let k = 0; k < 7; k++) P.r(0.42 + k * 0.1, 0.9, 0.46 + k * 0.1, 1.5, '#3c3f45');
    P.r(0.4, 0.86, 1.1, 0.92, '#3c3f45');
    P.text('FAHLE', m / 2, 0.55, 0.22, '#3c3f45', '800');
  }
  {
    const P = R.FS.P, m = R.FS.m, h = R.FS.h;
    P.r(0, 0, m, h, '#7a4a34'); P.r(0.05, 0.05, m - 0.05, h - 0.05, '#8a5640');
    P.text('Fahle', m / 2, 1.5, 0.42, '#f3ece4', 'italic 700', 0, 'Georgia, serif');
  }
  {
    // the Postimees name: blue letters on nothing
    const P = G.PM.P, m = G.PM.m, h = G.PM.h;
    P.text('Postimees', m / 2, h * 0.5, 1.3, '#2f62c9', '700', 0, 'Georgia, serif');
  }
}

// ---------------------------------------------------------------- the place
export function createFahle(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const onWall = (x, z) => { const [s, v] = WF.sv(x, z); return s > -1 && s < WL + 1 && Math.abs(v) < 1.2; };
  world.addClearing({ test: (x, z) => inTower(x, z, 1.5) || onWall(x, z) || CHIMNEYS.some((c) => Math.hypot(x - c.at[0], z - c.at[1]) < c.r0 + 1.5) });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  world.addSolids([
    ...Array.from({ length: Math.ceil(WL / 6) }, (_, i) => { const s0 = i * 6, s1 = Math.min(WL, s0 + 6); return solid(WF, (s0 + s1) / 2, 0, s1 - s0, 0.7); }),
    ...CHIMNEYS.map((c) => ({ x: c.at[0], z: c.at[1], yaw: 0, hx: c.r0 * 0.9, hz: c.r0 * 0.9 })),
  ]);

  let built = false, done = false;
  const houses = [
    ...QUARTER.map((Q) => ({ name: Q.name, ...S7, base: Q.base, at: Q.at, r: Q.r, pick: Q.pick, spec: LIME, walls: [], paint: limeWall({ red: Q.red || 0 }), shopPaint: limeWall({ shops: true, red: Q.red || 0 }) })),
    ...ACROSS.map((Q) => ({ name: Q.name, ...S7, base: Q.base, at: Q.at, r: Q.r, spec: { ...LIME, wall: Q.col }, walls: [], paint: renderedWall(Q.col) })),
  ];
  // every wall goes through its house's painter: the walls to the road with shop windows (houseskin asks `walls` for overrides
  // by the wall's middle; a catch-all with a huge reach gives every wall the house's painter)
  for (const Hs of houses) Hs.walls = [{ near: Hs.at, within: 1e4, only: (P, W) => {
    (Hs.shopPaint && towardRoad(W) > 0.55 ? Hs.shopPaint : Hs.paint)(P, W);
    const f = frontOf(W); if (f) f.draw(P, W);
  } }];

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const k = paintScale();
    // ---- the walls of the quarter, painted on the map's blocks (their own queued job, a wall a step)
    skinHouses(world, group, houses, { ppm: 15, far: 6, shadows, label: 'fahle quarter', faces: (W) => towardRoad(W) > 0.55 || towardRoad(W) < -0.55 });
    yield;

    // ---- the pictures
    const LA = rowAtlas({ LG: [11.2, 4.6], LF: [11.2, 3.8], LR: [11.2, 3.8], LC: [11.2, 1.2] }, 512, k);
    paintLime(LA.rows);
    yield;
    const GA = rowAtlas({ GA: [26.4, 4.0], GB: [26.4, 4.0], GR: [26.4, 3.4], AR: [9, 2.4], PM: [8, 1.6] }, 1024, k);
    const SA = rowAtlas({ TO: [1.5, 5.5], FS: [1.6, 2.4] }, 128, k);
    paintSigns(SA.rows, GA.rows);
    paintGlass(GA.rows);
    yield;
    const limeTex = canvasTex(LA.cv), glassTex = canvasTex(GA.cv), signTex = canvasTex(SA.cv, false);

    // ---- the tower: the old limestone tower, the lower wing behind it, the recessed storey, the glass box
    const G = h(...TF.at(TL / 2, -TW / 2));
    const foot = Math.min(...[[0, 0], [TL, 0], [0, -TW], [TL, -TW]].map(([s, v]) => h(...TF.at(s, v)))) - 0.4;
    const rect = (s0, s1, v0, v1) => [TF.at(s0, v0), TF.at(s1, v0), TF.at(s1, v1), TF.at(s0, v1)];
    const ls = rowStrips(LA.rows), gs = rowStrips(GA.rows);
    const old = rect(1.6, 30, -12.7, -0.6), wing = rect(30, 50.8, -12.4, -0.9);
    const storeys = (pts, y0, n, every) => {
      ls.prism(pts, foot, G + y0 + 4.6, () => 'LG', 0.02, foot - G);
      for (let f = 0; f < n; f++) ls.prism(pts, G + y0 + 4.6 + f * 3.8, G + y0 + 4.6 + (f + 1) * 3.8, () => (every && f % every === 1 ? 'LR' : 'LF'), 0.02);
      return y0 + 4.6 + n * 3.8;
    };
    const oTop = storeys(old, 0, 6, 2);
    ls.prism(old, G + oTop, G + H.base, () => 'LC', 0.02);
    const wTop = storeys(wing, 0, 4, 0);
    ls.prism(wing, G + wTop, G + H.wing, () => 'LC', 0.02);
    for (const [pts, y, c] of [[wing, G + H.wing, 0x8e9194], [old, G + H.base, 0x8e9194]]) { const g = lid(pts, y - 0.02); p.add(g, c, 0, 0, 0); g.dispose(); }
    for (const pts of [old, wing]) {
      const y = pts === old ? G + H.base : G + H.wing;
      for (let i = 0; i < 4; i++) A.bar(pts[i], pts[(i + 1) % 4], 0.5, y - G - 0.35, y - G + 0.12, 0xc9c4b8, G);      // the cornice's lip
    }
    yield;
    gs.prism(rect(2.4, 50.2, -12.2, -1.1), G + H.base, G + H.glass0, () => 'GR', 0.02);
    for (let f = 0; f < 5; f++) gs.prism(rect(0, TL, -TW, 0), G + H.glass0 + f * 4, G + H.glass0 + (f + 1) * 4, () => (f % 2 ? 'GB' : 'GA'), 0.02);
    {
      const box = rect(0, TL, -TW, 0);
      // its soffit (seen from under the overhangs) faces down: the lid turned over
      const under = lid(box, G + H.glass0 - 0.02), pos = under.getAttribute('position');
      const idx = []; for (let i = 0; i < pos.count; i += 3) idx.push(i, i + 2, i + 1);
      under.setIndex(idx); under.computeVertexNormals();
      p.add(under, 0x6e7a82, 0, 0, 0); under.dispose();
      const roof = lid(box, G + H.top - 0.02); p.add(roof, 0x7c8186, 0, 0, 0); roof.dispose();
      for (let i = 0; i < 4; i++) {
        A.bar(box[i], box[(i + 1) % 4], 0.22, H.top - 0.25, H.top + 0.05, 0xb8c3c8, G);                  // the box's top edge
        A.bar(box[i], box[(i + 1) % 4], 0.06, H.top + 0.95, H.top + 1.02, 0xa9b0b4, G);                  // the rail on the roof
      }
      for (let s = 0; s <= TL; s += 2.63) for (const v of [-0.1, -TW + 0.1]) A.box(TF, s, v, 0.05, 0.05, H.top, H.top + 1.0, 0xa9b0b4, G);
      for (const [s, v, ls2, lv, hh] of [[12, -6, 4, 3, 2.2], [26, -7, 2.5, 2.5, 1.6], [38, -5.5, 5, 3, 2.6]]) A.box(TF, s, v, ls2, lv, H.top, H.top + hh, 0x9a9fa3, G);   // the units on the roof
    }
    yield;

    // ---- the old wall along the road: bays of rubble with blind arches, pillars between, a coping
    {
      const g0 = (s) => h(...WF.at(s, 0));
      for (let s = 0; s < WL - 0.1; s += BAY) {
        const s1 = Math.min(WL, s + BAY), gy = Math.min(g0(s), g0(s1), g0((s + s1) / 2)) - 0.25;
        const a = WF.at(s, -0.32), b = WF.at(s1, -0.32), c = WF.at(s1, 0.32), d = WF.at(s, 0.32);
        gs.face(a, b, gy, gy + 2.4 + 0.25, 'AR', 0, 0);
        gs.face(c, d, gy, gy + 2.4 + 0.25, 'AR', 0, 0);
        A.bar(WF.at(s, 0), WF.at(s1, 0), 0.8, 2.6, 2.76, 0xb9b2a2, gy + 0.05);
      }
      for (let s = 0; s <= WL + 0.01; s += BAY) {
        const ss = Math.min(s, WL), gy = g0(ss) - 0.2;
        A.box(WF, ss, 0, 0.95, 0.95, 0, 3.0, 0xaea797, gy);
        A.box(WF, ss, 0, 1.08, 1.08, 3.0, 3.16, 0xbcb5a5, gy);
        p.add(new THREE.SphereGeometry(0.45, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), 0xb3ac9c, ...xyz(WF, ss, 0, gy + 3.16));
      }
    }
    yield;

    // ---- before the fronts: the Fahle and Postimees column, the menorah, the flags at Apollo, the rust Fahle sign at
    // Workland, the Postimees name on the roof
    const decal = (a, b, y0, y1, R) => ss.face(a, b, y0, y1, R, 0, 0);
    const ss = rowStrips({ ...SA.rows });
    const gsx = rowStrips({ PM: GA.rows.PM });
    {
      const SF = frame(TOTEM, [0.6, 0.8]), gy = h(...TOTEM);
      A.box(SF, 0, 0, 1.5, 0.5, -0.3, 5.5, 0xd7d6d2, gy);
      decal(SF.at(0.75, -0.26), SF.at(-0.75, -0.26), gy, gy + 5.5, 'TO');
      decal(SF.at(-0.75, 0.26), SF.at(0.75, 0.26), gy, gy + 5.5, 'TO');
    }
    {
      const SF = frame(FSIGN, [0.78, 0.62]), gy = h(...FSIGN);
      A.box(SF, 0, 0, 1.6, 0.4, -0.3, 2.4, 0x7a4a34, gy);
      decal(SF.at(0.8, -0.21), SF.at(-0.8, -0.21), gy, gy + 2.4, 'FS');
    }
    {
      // the menorah: a steel stem and three pairs of square arms on a plinth
      const MF = frame(MENORAH, [0.7, 0.71]), gy = h(...MENORAH), st = 0x9ea4a8;
      A.box(MF, 0, 0, 1.2, 0.8, -0.2, 0.45, 0x8d8f91, gy);
      A.box(MF, 0, 0, 0.22, 0.22, 0.45, 3.4, st, gy);
      for (const [r, y] of [[0.45, 2.1], [0.85, 1.75], [1.25, 1.4]]) {
        A.box(MF, 0, 0, 2 * r + 0.18, 0.18, y, y + 0.18, st, gy);
        for (const sgn of [-1, 1]) A.box(MF, sgn * r, 0, 0.18, 0.18, y, 3.4, st, gy);
      }
    }
    for (let i = 0; i < 4; i++) {                                         // the flags before Apollo
      const [x, z] = [FLAGS[0] + 4.2 * i * 0.6, FLAGS[1] + 4.2 * i * 0.8], gy = h(x, z);
      p.add(new THREE.CylinderGeometry(0.05, 0.07, 8, 6), 0xd9dcdf, x, gy + 4, z);
      A.box(frame([x, z], [0.6, 0.8]), 0, 0.55, 0.04, 1.0, 5.4, 7.8, i % 2 ? 0x2e6b4c : 0x3d5f37, gy);
    }
    gsx.face(PMSIGN[0], PMSIGN[1], 60.0, 61.6, 'PM', 0, 0);
    gsx.face(PMSIGN[1], PMSIGN[0], 60.0, 61.6, 'PM', 0, 0);
    yield;

    // ---- the chimneys: courses of brick narrowing to the top; the boiler house's grey shaft with its red and white head
    for (const c of CHIMNEYS) {
      const gy = h(...c.at) - 0.5, rAt = (y) => c.r0 + (c.r1 - c.r0) * (y / c.h);
      const bands = c.kind === 'brick'
        ? [[0, 3, 0x6f5141], [3, c.h - 1.6, 0x9a6c4f], [c.h - 1.6, c.h, 0x4a3a33]]
        : [[0, c.h - 17, 0xc9c6bf], [c.h - 17, c.h - 12, 0xc4523f], [c.h - 12, c.h - 9.5, 0xf0eeea], [c.h - 9.5, c.h - 5, 0xc4523f], [c.h - 5, c.h - 3, 0xf0eeea], [c.h - 3, c.h, 0xc4523f]];
      for (const [y0, y1, col] of bands) p.add(new THREE.CylinderGeometry(rAt(y1), rAt(y0), y1 - y0, 20, 1, true), col, c.at[0], gy + (y0 + y1) / 2, c.at[1]);
      if (c.kind === 'brick') for (let y = 8; y < c.h - 3; y += 9) p.add(new THREE.CylinderGeometry(rAt(y) + 0.06, rAt(y) + 0.06, 0.35, 20, 1, true), 0x7d5644, c.at[0], gy + y, c.at[1]);
      p.add(new THREE.CylinderGeometry(rAt(c.h) * 0.8, rAt(c.h) * 0.8, 0.3, 20), 0x1f1d22, c.at[0], gy + c.h - 0.1, c.at[1]);     // the dark mouth
    }
    yield;

    {
      const lm = ls.mesh(new THREE.MeshLambertMaterial({ map: limeTex })); lm.castShadow = shadows; group.add(lm);
      const gm = gs.mesh(new THREE.MeshLambertMaterial({ map: glassTex })); gm.castShadow = shadows; group.add(gm);
      const sm = ss.mesh(new THREE.MeshLambertMaterial({ map: signTex, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); group.add(sm);
      const pm = gsx.mesh(new THREE.MeshLambertMaterial({ map: glassTex, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide })); group.add(pm);
    }
    yield 'frame';
    jobs.upload(limeTex);
    yield 'frame';
    jobs.upload(glassTex);
    yield 'frame';
    jobs.upload(signTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || !TALLINN) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 480) return;
      if (![TA, TD, W0, W1, ...QUARTER.map((Q) => Q.at), ...ACROSS.map((Q) => Q.at)].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'fahle');
    },
  };
}

// a point of a frame at height y, as x, y, z
function xyz(Fr, s, v, y) { const [x, z] = Fr.at(s, v); return [x, y, z]; }
