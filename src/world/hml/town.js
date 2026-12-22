// Hämeenlinna's first façades by hand (21 Dec 2026, Martin: the city's façades should "closely resemble their real-world
// counterparts"): the town hall on the market square (Raatihuoneenkatu 15) and the railway station, painted onto the
// bake's own walls (src/world/houseskin.js skinHouses) from the source pack's annotations of its photographs
// (Hameenlinna/facade-seeds.json; the photographs themselves never in the build):
//  - the town hall's square face: seven principal bays at 0.08 .. 0.916 of the face, the outer two rectangular windows
//    with a round opening above, five arches between them, the middle one the tallest; a rusticated ground floor with
//    a central arched entrance and smaller openings either side; paired columns and a balcony at the middle bay, a deep
//    cornice; warm pale ochre with light trim and a grey base; its roof dark metal.
//  - the station: red brick with pale trim at the window arches, small round-headed windows, a much larger central
//    fanlight and a clock on the forecourt (south-west) face.
// Each house's walls are found by its base in its map square (looked up here, not written in by hand: a new bake moves
// it). Built when the car comes within 450 m.
import * as THREE from 'three';
import { skinHouses, paintWall } from '../houseskin.js';
import { still } from '../../still.js';
import { grainy, metreUV } from '../grain.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const SITES = [
  { name: 'hml town hall', at: [2568.5, 949.6], r: 26, face: [[2577.3, 934.0], [2551.6, 943.7]], draw: 'hall', set: 'square' },
  // mid: the projecting middle on the forecourt side, a rounded front of short walls (read off the bake's walls)
  { name: 'hml station', at: [3278.0, 284.1], r: 60, draw: 'station', mid: [3278.4, 295.8], set: 'station' },
];
const keyOf = (x, z) => `${Math.floor((x + 800) / 640)}_${Math.floor((z + 800) / 640)}`;

// the base (the bake's key of a house in its square) of the upright walls nearest a point
function baseNear(world, secKey, x, z) {
  const [sx, sz] = secKey.split('_').map(Number);
  const s = world.sectors.get((sx + 512) * 4096 + (sz + 512));
  if (!s || !s.buildings || !s.buildings.nv) return null;
  const { nv, buf, offset } = s.buildings;
  const pq = new Int16Array(buf.slice(offset, offset + nv * 6)), kind = new Uint8Array(buf, offset + nv * 12, nv);
  const base = new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15));
  // the house whose walls stand round the point (the register's points lie inside the house, often nearer a
  // neighbour's wall than its own), the smallest such; else the nearest wall's within 30 m
  const box = new Map();
  let best = null, bd = 1e18;
  for (let t = 0; t < nv; t += 3) {
    if ((kind[t] & 7) === 1 || (kind[t] & 7) === 3) continue;
    const a = t * 3, tx = s.x0 + (pq[a] + pq[a + 3] + pq[a + 6]) * 0.05 / 3, tz = s.z0 + (pq[a + 2] + pq[a + 5] + pq[a + 8]) * 0.05 / 3;
    const d = (tx - x) ** 2 + (tz - z) ** 2;
    if (d < bd) { bd = d; best = base[t]; }
    const b = box.get(base[t]) || [1e9, 1e9, -1e9, -1e9];
    for (let k = 0; k < 3; k++) { const vx = s.x0 + pq[a + k * 3] * 0.05, vz = s.z0 + pq[a + k * 3 + 2] * 0.05; b[0] = Math.min(b[0], vx); b[1] = Math.min(b[1], vz); b[2] = Math.max(b[2], vx); b[3] = Math.max(b[3], vz); }
    box.set(base[t], b);
  }
  let inside = null, area = 1e18;
  for (const [k, b] of box) if (x > b[0] && x < b[2] && z > b[1] && z < b[3] && (b[2] - b[0]) * (b[3] - b[1]) < area) { area = (b[2] - b[0]) * (b[3] - b[1]); inside = k; }
  if (inside !== null) return inside;
  return bd < 30 * 30 ? best : null;
}

// the top of a wall painted as a roof seen from the street: the bake raised every house to its highest point, so a house
// with a tall roof stands as a block; from the eaves up its walls are the roof's dark metal (standing seams), with a deep
// cornice under it and, where asked, a raised crest over the middle (the town hall's)
function darkRoof(P, L, y0, top, { crest = null, col = '#3a3d44', cornice = TRIM } = {}) {
  if (top - y0 < 0.4) return;
  P.r(0, y0, L, top, col);
  for (let x = 0.3; x < L; x += 0.55) P.r(x, y0 + 0.2, x + 0.05, top, 'rgba(255,255,255,0.07)');
  P.r(0, y0 + (top - y0) * 0.55, L, y0 + (top - y0) * 0.55 + 0.06, 'rgba(0,0,0,0.25)');
  P.r(0, y0 - 0.15, L, y0 + 0.55, cornice); P.r(0, y0 - 0.3, L, y0 - 0.15, 'rgba(90,70,40,0.45)');
  if (crest !== null && top - y0 > 2.2) {
    const h = Math.min(top - y0 - 0.3, 3.4), w = 2.6;
    P.poly([[crest - w, y0 + 0.5], [crest + w, y0 + 0.5], [crest + w * 0.8, y0 + h * 0.7], [crest, y0 + h], [crest - w * 0.8, y0 + h * 0.7]], `rgb(${OCHRE})`);
    P.arc(crest, y0 + h * 0.5, 0.55, '#b8382f'); P.arc(crest, y0 + h * 0.5, 0.35, '#f0e0a0');
  }
}
const OCHRE = [226, 196, 140], TRIM = '#f2ebdc', BASE = '#9c9890', GLASS = '#4f5d74';
// the town hall's square face, its bays where the annotations put them
function hallFace(P, W) {
  const L = W.len, top = W.eaves, g = Math.min(4.2, top * 0.3);
  P.r(0, P.y0, L, P.y1, `rgb(${OCHRE})`);
  P.weather(0, P.y0, L, top, 0.5, 7);
  // rusticated ground floor: grey base, ochre courses with deep joints
  P.r(0, P.y0, L, 0.7, BASE);
  for (let y = 0.7; y < g; y += 0.42) P.r(0, y, L, y + 0.05, 'rgba(110,86,52,0.55)');
  P.r(0, g, L, g + 0.28, TRIM);                                      // the belt over it
  const bays = [0.08, 0.216, 0.34, 0.5, 0.655, 0.78, 0.916].map((f) => f * L);
  const mid = bays[3];
  // the middle bay stands forward: lighter, paired columns either side, a balcony
  P.r(mid - 2.3, g, mid + 2.3, top, 'rgba(255,248,230,0.22)');
  for (const s of [-1, 1]) for (const o of [1.75, 2.15]) P.r(mid + s * o - 0.16, g + 0.3, mid + s * o + 0.16, top - 0.5, TRIM);
  // ground floor: the arched entrance in the middle, smaller openings at the other bays
  P.r(mid - 1.25, P.y0, mid + 1.25, g - 1.0, TRIM);
  P.arc(mid, g - 1.0, 1.25, TRIM, Math.PI, Math.PI * 2);
  P.r(mid - 1.0, P.y0, mid + 1.0, g - 1.0, '#4b3a30');
  P.arc(mid, g - 1.0, 1.0, '#4b3a30', Math.PI, Math.PI * 2);
  for (const x of bays) if (x !== mid) P.win(x - 0.55, 1.2, x + 0.55, g - 0.6, { glass: GLASS, frame: TRIM, surround: 0.12, sc: TRIM, bars: 1, rails: 1 });
  // the one floor over it (the photographs: two storeys and a tall dark metal roof): rectangles with a round opening
  // over them at the ends, arches between, the middle one the tallest
  const fh = Math.min(6.0, top - g - 1.2), ya = g + 1.0, yb = g + fh - 0.9;
  bays.forEach((x, k) => {
    if (k === 0 || k === 6) {
      P.win(x - 0.6, ya, x + 0.6, yb - 0.9, { glass: GLASS, frame: TRIM, surround: 0.14, sc: TRIM, bars: 1, rails: 1 });
      P.arc(x, yb - 0.05, 0.42, TRIM); P.arc(x, yb - 0.05, 0.3, GLASS);
    } else {
      const w = k === 3 ? 0.85 : 0.65, hi = k === 3 ? yb + 0.4 : yb;
      P.r(x - w - 0.14, ya - 0.1, x + w + 0.14, hi - w, TRIM); P.arc(x, hi - w, w + 0.14, TRIM, Math.PI, Math.PI * 2);
      P.r(x - w, ya, x + w, hi - w, GLASS); P.arc(x, hi - w, w, GLASS, Math.PI, Math.PI * 2);
      P.r(x - 0.04, ya, x + 0.04, hi - w * 0.4, TRIM);
    }
  });
  darkRoof(P, L, g + fh, top, { crest: mid });
  P.r(mid - 2.0, ya - 0.25, mid + 2.0, ya - 0.05, '#3a3a40');                  // the balcony's railing
  for (let x = mid - 1.9; x < mid + 1.9; x += 0.22) P.r(x, ya - 0.95, x + 0.05, ya - 0.25, '#3a3a40');
  P.r(mid - 2.1, ya - 1.05, mid + 2.1, ya - 0.95, TRIM);
}
// the station's brick, its round-headed windows; the forecourt face's big fanlight and clock
function stationWall(P, W, forecourt) {
  const L = W.len, top = W.eaves;
  P.brick(0, P.y0, L, P.y1, [150, 62, 44], Math.round(W.mid[0]));
  P.weather(0, P.y0, L, top, 0.4, 3);
  P.r(0, P.y0, L, 0.55, '#8d8580');
  const n = Math.max(1, Math.round(L / 2.6)), mid = L / 2;
  for (let k = 0; k < n && !forecourt; k++) {
    const x = (k + 0.5) * L / n;
    for (const [ya, h] of [[1.0, 1.8], ...(top > 6 ? [[top - 2.4, 1.3]] : [])]) {
      if (ya + h + 0.6 > top) continue;
      const w = 0.5;
      P.r(x - w - 0.1, ya - 0.08, x + w + 0.1, ya + h, '#efe6d6'); P.arc(x, ya + h, w + 0.1, '#efe6d6', Math.PI, Math.PI * 2);
      P.r(x - w, ya, x + w, ya + h, GLASS); P.arc(x, ya + h, w, GLASS, Math.PI, Math.PI * 2);
      P.r(x - 0.03, ya, x + 0.03, ya + h + w * 0.8, '#efe6d6');
    }
  }
  if (forecourt) {
    // a short wall of the rounded middle: pale trim, one tall arched opening, the clock over the one facing the forecourt
    P.r(0, P.y0, L, P.y1, 'rgba(239,230,214,0.35)');
    const r = Math.min(L * 0.36, 1.6), yc = Math.min(top - r - 1.4, 4.0);
    P.r(mid - r - 0.15, 0, mid + r + 0.15, yc, '#efe6d6'); P.arc(mid, yc, r + 0.15, '#efe6d6', Math.PI, Math.PI * 2);
    P.r(mid - r, 0.0, mid + r, yc, GLASS); P.arc(mid, yc, r, GLASS, Math.PI, Math.PI * 2);
    for (let a = 1; a < 4; a++) { const t = Math.PI + a * Math.PI / 4; P.line(mid, yc, mid + Math.cos(t) * r, yc - Math.sin(t) * r, '#efe6d6', 0.06); }
    if (W.nx < -0.35 && W.nz > 0.35) {
      P.r(mid - r - 0.6, 2.3, mid + r + 0.6, 2.55, '#3d3a38');                       // the entrance canopy
      const yk = Math.min(top - 0.8, yc + r + 1.0); P.arc(mid, yk, 0.6, '#efe6d6'); P.arc(mid, yk, 0.5, '#f8f4ea');
      P.line(mid, yk, mid, yk + 0.36, '#222', 0.06); P.line(mid, yk, mid + 0.26, yk - 0.1, '#222', 0.06);
    }
  }
  P.r(0, top - 0.3, L, top, '#efe6d6');
}

// the town hall's other walls: the same ochre, rusticated ground floor and arched upper floor under the dark roof
function hallSide(P, W) {
  const L = W.len, top = W.eaves, g = Math.min(4.2, top * 0.3);
  P.r(0, P.y0, L, P.y1, `rgb(${OCHRE})`);
  P.weather(0, P.y0, L, top, 0.5, 11);
  P.r(0, P.y0, L, 0.7, BASE);
  for (let y = 0.7; y < g; y += 0.42) P.r(0, y, L, y + 0.05, 'rgba(110,86,52,0.55)');
  P.r(0, g, L, g + 0.28, TRIM);
  const fh = Math.min(6.0, top - g - 1.2), n = Math.max(1, Math.round(L / 3.4));
  for (let k = 0; k < n; k++) {
    const x = (k + 0.5) * L / n;
    if (L < 2.2) break;
    P.win(x - 0.55, 1.2, x + 0.55, g - 0.6, { glass: GLASS, frame: TRIM, surround: 0.12, sc: TRIM, bars: 1, rails: 1 });
    const w = 0.6, hi = g + fh - 0.9;
    P.r(x - w - 0.12, g + 1.0, x + w + 0.12, hi - w, TRIM); P.arc(x, hi - w, w + 0.12, TRIM, Math.PI, Math.PI * 2);
    P.r(x - w, g + 1.1, x + w, hi - w, GLASS); P.arc(x, hi - w, w, GLASS, Math.PI, Math.PI * 2);
  }
  darkRoof(P, L, g + fh, top);
}

// A front from a few figures read off the street photographs (Mapillary, 2017 to 2021) and the building register
// (Ryhti: floors, year, wall material): the cladding and its colour, a shop floor of glass under a fascia, the floors
// over it with their windows (ribbons for the sixties' offices), a parapet or a dark roof, a frieze.
//   n floors in all (the register's); shop { h, fascia, glass }; ribbon: windows into one band a floor; roof: metres of
//   dark roof at the top; parapet: metres of plain band at the top; frieze: a darker band under it
function front(P, W, d) {
  const top = W.eaves, roof = Math.min(d.roof || 0, Math.max(0, top - 6));
  const g0 = d.shop ? d.shop.h : (d.plinth?.h ?? 0.6), n = Math.max(1, d.n - (d.shop ? 1 : 0));
  const head = top - roof - (d.parapet ?? 0.7), sh = Math.max(2.6, (head - g0) / n);
  const wh = Math.min(d.winH ?? 1.6, sh - 0.9), win = { pitch: 2.6, w: 1.1, ...d.win };
  if (d.ribbon) { win.w = win.pitch - 0.22; win.T = false; win.bars = Math.max(1, Math.round(win.w / 1.4)); win.rails = 0; win.surround = 0; }
  const floors = [];
  for (let k = 0; k < n; k++) { const sill = g0 + k * sh + (sh - wh) * 0.45; if (sill + wh < head + 0.1) floors.push({ sill, h: wh }); }
  const spec = { kind: d.kind || 'plaster', wall: d.wall, trim: d.trim || '#f1ede4', plinth: d.plinth || { h: 0.6, type: 'plaster', col: '#8f8b88' }, win, weather: d.weather ?? 0.4, corners: d.corners ?? false, eaves: false, attic: null, lit: 0.1 };
  paintWall(P, W, spec, { floors, draw: (P, W) => {
    const L = W.len;
    if (d.ribbon) for (const f of floors) { P.r(0, f.sill - 0.5, L, f.sill - 0.06, d.ribbon); P.r(0, f.sill + f.h + 0.06, L, f.sill + f.h + 0.22, d.ribbon); }
    if (d.shop) {
      const sp = d.shop, h = sp.h;
      P.r(0, 0, L, h, sp.wall || '#7d7772');
      const m = Math.max(1, Math.round(L / (sp.pitch || 3.4)));
      for (let k = 0; k < m; k++) {
        const x0 = k * L / m + 0.3, x1 = (k + 1) * L / m - 0.3;
        if (x1 - x0 < 0.8) continue;
        P.r(x0, 0.25, x1, h - 0.9, sp.glass || '#4b5a6e');
        P.r(x0, 0.25, x1, 0.4, '#3a3a3e'); P.r(x0 + (x1 - x0) * 0.5 - 0.03, 0.25, x0 + (x1 - x0) * 0.5 + 0.03, h - 0.9, '#3a3a3e');
        P.r(x0 + 0.2, 0.9, x1 - 0.2, h - 1.3, 'rgba(255,236,200,0.18)');      // the shop lit inside
      }
      if (sp.fascia) P.r(0, h - 0.8, L, h - 0.2, sp.fascia);
      if (sp.awnings) for (let k = 0; k < m; k++) { const x0 = k * L / m + 0.4, x1 = (k + 1) * L / m - 0.4; if (x1 - x0 > 1) P.poly([[x0, h - 0.95], [x1, h - 0.95], [x1, h - 1.6], [x0, h - 1.6]], sp.awnings); }
    }
    if (d.bands) {                     // horizontal bands of a darker render over the upper floor (Jugend, Skogster's)
      const b = d.bands, y1 = head - (b.under ?? 0.2);
      for (let k = 0; k < (b.n ?? 4); k++) { const y = y1 - k * (b.pitch ?? 0.5); P.r(0, y - (b.w ?? 0.24), L, y, b.col); }
    }
    if (d.frieze) P.r(0, head + 0.12, L, head + 0.5, d.frieze);
    if (d.belt && floors.length > 1) {   // a corbelled brick belt between the ground floor and the first (Wetterhoff's)
      const t = d.belt, y = floors[1].sill - 0.95;
      P.r(0, y, L, y + 0.62, t.col);
      for (let x = 0.2; x < L - 0.3; x += 0.62) P.r(x, y + 0.08, x + 0.34, y + 0.5, t.block);
      P.r(0, y + 0.62, L, y + 0.7, t.block);
    }
    if (d.banners) for (const f of d.banners.at) {   // long cloth banners hung down the front between the windows
      const x = f * L, b = d.banners, y1 = head - 0.3, y0 = Math.max(g0 + 1.2, y1 - b.h);
      P.r(x - 0.32, y0, x + 0.32, y1, b.cloth);
      for (let k = 0; k < 3; k++) P.r(x - 0.32, y0 + 0.12 + k * 0.22, x + 0.32, y0 + 0.2 + k * 0.22, b.mark);
      P.r(x - 0.06, y0 + 1.3, x + 0.06, y1 - 0.5, b.mark);
    }
    if (roof > 0.4) darkRoof(P, L, top - roof, top, { cornice: d.trim || TRIM, col: d.roofCol });
    else P.r(0, top - 0.25, L, top, d.cap || 'rgba(40,40,44,0.55)');
  } });
}


// the fronts with something of their own, from the street photographs; the centre's other houses are drawn by their kind
// (houses.js), in the colours and with the shops tools/fin/houses.py LOOKS gives them
const STREETS = [
  // Wetterhoff's house (Palokunnankatu, Martin's street pictures of 22 Dec 2026): brick painted salmon pink, three floors
  // of tall dark-framed windows, a corbelled belt over the ground floor, the green and white WETTERHOFFIN TALO banners
  { at: [2752, 962], r: 30, d: { n: 3, kind: 'brick', wall: [196, 152, 136], trim: '#d6b4a4', plinth: { h: 0.7, type: 'plaster', col: '#8a7a72' }, win: { w: 1.15, pitch: 2.9, glass: '#2d3538', frame: '#3a3634' }, winH: 2.0, belt: { col: '#c69a88', block: '#a87c6c' }, banners: { at: [0.3, 0.62], h: 6, cloth: '#e8e4d4', mark: '#6aa84a' }, parapet: 0.8, cap: '#5a4a46' } }, // 1928 brick, Wetterhoff
  // Raatihuoneenkatu 11 (Skogster, Jugend): cream render, a grey granite base, the ground floor in tall shop windows,
  // dark grey-green bands over the upper floor, a plain cap; its round corner tower is a shape of its own (TOWERS)
  { at: [2712, 858], r: 40, d: { n: 3, kind: 'plaster', wall: [234, 230, 212], trim: '#f4f1e6', plinth: { h: 0.9, type: 'plaster', col: '#8e8580' }, shop: { h: 4.6, wall: '#e6e1d0', glass: '#3c4656', pitch: 3.2 }, win: { w: 1.2, pitch: 2.6, glass: '#4f5d74', frame: '#f4f1e6', surround: 0.12 }, winH: 1.9, bands: { col: 'rgba(78,92,84,0.85)', n: 4, pitch: 0.55, w: 0.26 }, parapet: 1.1, cap: '#d8d2c0' } },
];

// round corner towers with a copper dome: [x, z, radius, metres over the eaves to the dome's foot] (Skogster's at
// Kirkkorinne, read off the footprint's bevelled corner and the street photograph's proportions)
const TOWERS = [{ at: [2684.3, 871.6], r: 3.2, rise: 3.4, house: [2712, 858] }];

function towerShape(x, y0, eaves, z, t) {
  const cream = new THREE.Color(0xeeead8), band = new THREE.Color(0x56635a), copper = new THREE.Color(0x6f9c82), dark = new THREE.Color(0x3f5a4c);
  const parts = [], col = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g.toNonIndexed ? g : g; };
  const cyl = (r0, r1, h, y, c, open = true) => { const g = new THREE.CylinderGeometry(r1, r0, h, 20, 1, open).translate(x, y + h / 2, z); parts.push(col(g.index ? g.toNonIndexed() : g, c)); };
  const top = eaves + t.rise;
  cyl(t.r, t.r, top - y0, y0, cream);
  for (let k = 0; k < 4; k++) cyl(t.r + 0.04, t.r + 0.04, 0.28, eaves - 2.2 + k * 0.55, band);       // the bands, as on the walls
  cyl(t.r + 0.25, t.r + 0.25, 0.3, top - 0.3, cream, false);                                           // the cornice
  // the dome: a bell of copper on a short drum, a lantern of eight posts and a small cap
  const prof = [];
  for (let k = 0; k <= 10; k++) { const a = k / 10; prof.push(new THREE.Vector2((t.r + 0.1) * Math.cos(a * Math.PI / 2) ** 0.8 + 0.01, top + 2.4 * Math.sin(a * Math.PI / 2))); }
  const dome = new THREE.LatheGeometry(prof, 20).translate(x, 0, z);
  parts.push(col(dome.index ? dome.toNonIndexed() : dome, copper));
  const ly = top + 2.1;
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, g = new THREE.BoxGeometry(0.22, 1.4, 0.22).translate(x + Math.cos(a) * 1.05, ly + 0.7, z + Math.sin(a) * 1.05); parts.push(col(g.toNonIndexed(), dark)); }
  cyl(0.8, 0.8, 1.3, ly, dark);
  const cap = [];
  for (let k = 0; k <= 6; k++) { const a = k / 6; cap.push(new THREE.Vector2(1.3 * Math.cos(a * Math.PI / 2) + 0.01, ly + 1.4 + 0.9 * Math.sin(a * Math.PI / 2))); }
  cap.push(new THREE.Vector2(0.06, ly + 2.3), new THREE.Vector2(0.01, ly + 3.0));
  const cg = new THREE.LatheGeometry(cap, 16).translate(x, 0, z);
  parts.push(col(cg.index ? cg.toNonIndexed() : cg, copper));
  for (const g of parts) { if (g.attributes.uv) g.deleteAttribute('uv'); if (g.attributes.normal) g.deleteAttribute('normal'); }
  const g = mergeGeometries(parts);
  g.computeVertexNormals();
  return metreUV(g, 'plaster');
}

// the top of a house (its highest wall corner) by its base in its map square
function houseTop(world, secKey, b) {
  const [sx, sz] = secKey.split('_').map(Number);
  const s = world.sectors.get((sx + 512) * 4096 + (sz + 512));
  if (!s || !s.buildings || !s.buildings.nv) return null;
  const { nv, buf, offset } = s.buildings;
  const pq = new Int16Array(buf.slice(offset, offset + nv * 6)), base = new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15));
  let top = -1e9;
  for (let v = 0; v < nv; v++) if (base[v - (v % 3)] === b) top = Math.max(top, pq[v * 3 + 1] * 0.01);
  return top > -1e9 ? top : null;
}


export function createHmlTown(scene, world, { shadows = true } = {}) {
  const done = new Set(), claimed = new Set();     // (a house painted by one set is left alone by the others)
  const sets = new Map();
  for (const S of SITES) { const l = sets.get(S.set) || []; l.push(S); sets.set(S.set, l); }
  sets.set('streets', [{ name: 'hml streets centre', at: [2560, 930], skip: true }, ...STREETS.map((q, k) => ({ name: `hml street ${k}`, ...q, draw: 'front' }))]);
  const PPM = { square: 18, station: 18, streets: 12 };
  const wallsOf = (S) => {
    if (S.draw === 'hall') {
      const [a, b] = S.face, fm = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      return [{ near: fm, within: 8, only: (P, W) => hallFace(P, W) }, { near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: (P, W) => hallSide(P, W) }];
    }
    if (S.draw === 'station') {
      // the short walls of the rounded middle on the forecourt (south-west) side, then all the rest
      return [{ near: S.mid, within: 3.2, only: (P, W) => stationWall(P, W, true) },
        { near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: (P, W) => stationWall(P, W, false) }];
    }
    return [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: (P, W) => front(P, W, S.d) }];
  };
  return {
    info: () => ({ built: [...done] }),
    painted: (sec, base) => claimed.has(`${sec}/${base}`),     // (a house with a painted front of its own: no parts are set on it)
    update(car) {
      if (!car) return;
      for (const [name, list] of sets) {
        const at = list[0].at;
        if (done.has(name) || Math.hypot(car.x - at[0], car.z - at[1]) > 450 || !list.every((S) => world.ready(...S.at))) continue;
        done.add(name);
        // one call for a set: one atlas of pages for all its houses
        const houses = [];
        for (const S of list) {
          if (S.skip) continue;
          const sec = keyOf(...S.at), base = baseNear(world, sec, ...S.at);
          if (base === null || claimed.has(`${sec}/${base}`)) continue;
          claimed.add(`${sec}/${base}`);
          houses.push({ name: S.name, sec, base, at: S.at, r: Math.max(S.r, 90), spec: {}, walls: wallsOf(S) });
        }
        if (!houses.length) continue;
        const group = still(new THREE.Group());
        group.name = `hml ${name}`;
        scene.add(group);
        skinHouses(world, group, houses, { label: `hml ${name}`, shadows, ppm: PPM[name] || (name.startsWith('timber') ? 12 : 18), far: 12 });
        if (name === 'streets') for (const t of TOWERS) {
          const sec = keyOf(...t.house), b = baseNear(world, sec, ...t.house), top = b === null ? null : houseTop(world, sec, b);
          if (top === null) continue;
          const [x, z] = t.at, y0 = world.heightAt(x, z) - 0.5;
          const m = new THREE.Mesh(towerShape(x, y0, top, z, t), grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'plaster'));
          m.name = 'hml corner tower'; m.castShadow = shadows; m.receiveShadow = shadows;
          group.add(m);
        }
      }
    },
  };
}
