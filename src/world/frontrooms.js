// Rooms behind the windows of the houses made by hand (27 Dec 2026, Martin, of the lit windows one looks into: "go over all the hand built
// houses in all cities but yes especially tartu and tallinn. make sure the toomemäe lap houses get them too, this addsa lot of reality").
// Such a house's windows are paint, or panes laid before the paint. Whoever paints one notes where it is (relief.js), and that is all this
// takes: a sheet of glass a finger before each window that may be lit, a room behind it as the recipe houses have (rooms.js). Its corners ask the
// clock whether the window is lit just now; where it is not they fall together, nothing is drawn and the paint stands as it was, so seven windows in ten
// cost no pixel. Where the bars are paint too the sheet is cut between them. One piece a CELL of the street, one program for all of them
// (made behind the first bar), no picture; a phone has them nearer by. Nothing of it is solid or known to the world.
import * as THREE from 'three';
import { bytes3, cardOnly } from './cardonly.js';
import { ROOMS, hash } from './rooms.js';
import { STEPS, SPLIT, SHOP, landGlass, placeRooms, roomGlass } from './landrooms.js';
import { openingsOf, paneSteps } from './prn/frontfine.js';
import { HEL, HML, RIGA } from '../city.js';
import { addKindProbe } from '../warmkinds.js';
import { TOUCH } from '../touch.js';
import { PANES } from '../race/landmarks.js';
import { jobs } from '../jobs.js';

const CHURCH = /kirik|church|elisabeth/i;                              // (nobody lives there)
const LANDS = !HEL && !HML && !RIGA;                                       // (the cities with landmarks of tartu/landmarks.js)
const CELL = 48, FAR = TOUCH ? 110 : 230, ON = 4096;                 // (ON: a window painted with its lamp lit, always so)
let material = null;
const glass = () => {
  if (material) return material;
  material = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  material.userData.glassWin = 1;
  return roomGlass(material, 'fronts', { lone: true, far: FAR });
};

// a front's notes where it gets no shapes (a wall all of glass, a side): for its rooms alone
export const bareRelief = () => (ROOMS ? { bare: true, thin: [], wins: [], belts: [], doors: [], shops: [], panes: [], strokes: [], arcs: [], texts: [], grids: [], w: 0, wall: null, plinth: 0, wood: false, brick: false } : null);

const typed = (n) => ({ pos: new Float32Array(n * 3), nor: new Int8Array(n * 4), col: new Uint8Array(n * 4), pane: new Int16Array(n * 4), room: new Uint16Array(n * 2), idx: new Uint16Array(n * 3), nv: 0, ni: 0, cap: n, shops: [] });
let SPARE = null;
function more(G) {
  const B = typed(G.cap * 2);
  for (const k of ['pos', 'nor', 'col', 'pane', 'room', 'idx']) { B[k].set(G[k]); G[k] = B[k]; }
  G.cap = B.cap;
}
const C = new THREE.Color(), byte = (v) => Math.max(0, Math.min(255, Math.round(v * 255)));

// one flat piece of glass, its points [s, y] going round it the way the front is seen, before the room of middle (u, v) and half sizes (hu, hv)
function piece(G, F, pts, u, v, hu, hv, win, about, col) {
  if (G.nv + pts.length > G.cap) more(G);
  const at = G.nv, r = byte(col.r), g = byte(col.g), b = byte(col.b);
  for (const [s, y] of pts) {
    const i = G.nv++, o = F.out + (F.on ? F.on[0] * s + F.on[1] * y + F.on[2] : 0);
    G.pos[i * 3] = F.x + F.ux * s + F.nx * o; G.pos[i * 3 + 1] = F.y + (F.lay ? F.lay.y(s, y) : y); G.pos[i * 3 + 2] = F.z + F.uz * s + F.nz * o;
    G.nor[i * 4] = Math.round(F.nx * 127); G.nor[i * 4 + 2] = Math.round(F.nz * 127);
    G.col[i * 4] = r; G.col[i * 4 + 1] = g; G.col[i * 4 + 2] = b; G.col[i * 4 + 3] = 255;
    G.pane[i * 4] = (s - u) * F.hand * STEPS; G.pane[i * 4 + 1] = (y - v) * STEPS; G.pane[i * 4 + 2] = hu * STEPS; G.pane[i * 4 + 3] = hv * STEPS;
    G.room[i * 2] = win; G.room[i * 2 + 1] = about;
  }
  for (let k = 2; k < pts.length; k++) { G.idx[G.ni++] = at; G.idx[G.ni++] = at + (F.hand > 0 ? k - 1 : k); G.idx[G.ni++] = at + (F.hand > 0 ? k : k - 1); }
}
// a window from x0 to x1 and ya to yb: as many rooms side by side as fit, each drawn in the `cells` between the bars ([x0, y0, x1, y1])
function rooms(G, F, x0, ya, x1, yb, cells, kind, col, lit) {
  const w = x1 - x0, h = yb - ya, nx = Math.max(1, Math.floor(w / 2 / (kind === 3 ? SHOP : SPLIT) + 0.5)), ny = h > 5.2 ? Math.max(1, Math.floor(h / 3.6 + 0.5)) : 1;
  const win = hash(Math.round((F.x + F.ux * (x0 + x1) / 2) * 5) + Math.round((F.z + F.uz * (x0 + x1) / 2) * 3), Math.round((F.y + ya) * 4) + 400), about = (lit ? ON : 0) + F.house * 4 + kind;
  C.set(typeof col === 'string' && !col.startsWith('rgba') ? col : '#5d6f8c');
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = x0 + w * i / nx, b = a + w / nx, c = ya + h * j / ny, d = c + h / ny, n = win + i * 37 + j * 101;
    for (const q of cells) {
      const s0 = Math.max(a, q[0]), s1 = Math.min(b, q[2]), y0 = Math.max(c, q[1]), y1 = Math.min(d, q[3]);
      if (s1 - s0 > 0.04 && y1 - y0 > 0.04) piece(G, F, [[s0, y0], [s1, y0], [s1, y1], [s0, y1]], (a + b) / 2, (c + d) / 2, (b - a) / 2, (d - c) / 2, n, about, C);
    }
  }
  if (kind === 3) { const m = (x0 + x1) / 2, o = F.on ? F.on[0] * m + F.on[1] * ya + F.on[2] : 0; G.shops.push([F.x + F.ux * m + F.nx * o, F.y + (F.lay ? F.lay.y(m, ya) : ya), F.z + F.uz * m + F.nz * o, Math.atan2(F.nx, F.nz), w, win, F.house]); }
}
// what the painted bars of a window leave free
function between({ x0, ya, x1, yb, fw = 0.07, bars = 0, rails = 0, T }) {
  const l = x0 + fw, r = x1 - fw, b = ya + fw, t = yb - fw, k = fw / 2, out = [];
  if (T) {
    const y = yb - (yb - ya) * 0.3, m = (x0 + x1) / 2;
    return [[l, y + k, r, t], [l, b, m - k, y - k], [m + k, b, r, y - k]];
  }
  for (let i = 0; i <= bars; i++) for (let j = 0; j <= rails; j++) out.push([
    i ? x0 + (x1 - x0) * i / (bars + 1) + k : l, j ? ya + (yb - ya) * j / (rails + 1) + k : b,
    i < bars ? x0 + (x1 - x0) * (i + 1) / (bars + 1) - k : r, j < rails ? ya + (yb - ya) * (j + 1) / (rails + 1) - k : t]);
  return out;
}

// the same for a pane that was painted with plain strokes: the thin ones that go across it, from side to side or from foot to head
function cutBy(thin, x0, y0, x1, y1) {
  const xs = [], ys = [], E = 0.06;
  for (const t of thin) {
    if (t[0] >= x1 || t[2] <= x0 || t[1] >= y1 || t[3] <= y0) continue;
    const w = Math.min(t[2], x1) - Math.max(t[0], x0), h = Math.min(t[3], y1) - Math.max(t[1], y0);
    if (t[2] - t[0] <= 0.3 && h > (y1 - y0) * 0.55 && t[0] > x0 + E && t[2] < x1 - E) xs.push([t[0], t[2]]);
    else if (t[3] - t[1] <= 0.3 && w > (x1 - x0) * 0.55 && t[1] > y0 + E && t[3] < y1 - E) ys.push([t[1], t[3]]);
  }
  if (!xs.length && !ys.length || xs.length > 12 || ys.length > 12) return null;
  const gaps = (l, a, b) => { const o = []; l.sort((p, q) => p[0] - q[0]); for (const [p, q] of l) { if (p > a) o.push([a, p]); a = Math.max(a, q); } if (b > a) o.push([a, b]); return o; };
  const H = gaps(ys, y0, y1);
  return gaps(xs, x0, x1).flatMap(([a, b]) => H.map(([c, d]) => [a, c, b, d]));
}

// The rooms of a place's fronts, in the place's own job after their shapes: `fronts` as addRelief has them. `fine`: panes and sashes stand
// before the paint there (Blender's, prn/frontfine.js), else `sashes(front, window)` says where one does
export function* layRooms(group, fronts, late, fine, sashes = () => false) {
  if (!ROOMS) return;
  const by = new Map(), modern = new Map(), numbers = new Map();
  for (const f of fronts) {
    const R = f.relief;
    if (!R || f.spec?.rooms === false || CHURCH.test(f.of?.name || '')) continue;
    // (Tartu's own notes stay as they are: what a plain stroke painted as a pane is one for its room alone)
    f.seen = fine && !R.bare ? R : { ...R, wins: R.wins.slice(), doors: R.doors.slice() };
    yield* paneSteps(f.seen, late);
    const o = f.of || f.spec || f, g = modern.get(o) || [0, 0];
    for (const w of f.seen.wins) if (w.hid !== true) { const l = w.x1 - w.x0; g[1] += l; if (l > 2.2) g[0] += l; }
    if (R.bare && R.grids.length) g[0] = 1e6;
    modern.set(o, g);
    if (!numbers.has(o)) numbers.set(o, hash(Math.round(f.x / 3) + 5000, Math.round(f.z / 3) + 5000));
    const k = `${Math.round((f.x + f.ux * f.len / 2) / CELL)},${Math.round((f.z + f.uz * f.len / 2) / CELL)}`, l = by.get(k);
    if (l) l.push(f); else by.set(k, [f]);
    if (late()) yield;
  }
  for (const list of by.values()) {
    const G = SPARE || typed(2048);
    SPARE = null; G.nv = G.ni = 0; G.shops = [];
    for (const f of list) {
      const R = f.seen, o = f.of || f.spec || f, wide = modern.get(o), office = !R.wood && f.spec?.kind !== 'wood' && wide[0] > wide[1] * 0.45, blender = fine && !R.bare;
      const F = { x: f.x, y: f.y, z: f.z, ux: f.ux, uz: f.uz, nx: f.nx, nz: f.nz, hand: f.uz * f.nx - f.ux * f.nz > 0 ? -1 : 1, lay: f.lay || null, on: null, out: 0, house: numbers.get(o) };
      delete f.seen;
      // (where the wall under a window steps, or none is there, it has no room)
      const stand = (x0, y0, x1, y1) => {
        if (x0 < -0.02 || x1 > f.len + 0.02) return false;
        F.on = null;
        if (!f.lay) return true;
        const m = (x0 + x1) / 2, y = (y0 + y1) / 2, p = f.lay.at(m, y);
        if (!p) return false;
        const at = (s, h) => { const q = f.lay.at(s, h); return q ? q[0] * s + q[1] * h + q[2] : 1e3; }, here = p[0] * m + p[1] * y + p[2], e = Math.min(0.12, (x1 - x0) / 4);
        if (Math.abs(at(x0 + e, y) - here) > 0.09 || Math.abs(at(x1 - e, y) - here) > 0.09) return false;
        F.on = blender ? [0, 0, here] : p;
        return true;
      };
      let nth = 0;
      for (const w of R.wins) {
        const plain = nth++ >= f.relief.wins.length && f.relief.thin?.length;
        const l = w.x1 - w.x0, h = w.yb - w.ya, own = w.own || w;
        if (w.hid === true || l < 0.45 || h < 0.55 || l > 60 || !stand(w.x0, w.ya, w.x1, w.yb)) continue;
        const sash = blender || sashes(f, w), fw = w.fw || 0.07, shop = !R.wood && w.ya < 1.3 && (l > 1.7 && h > 1.7 || l > 1 && h > 2.2);
        F.out = blender ? 0.018 : sash ? 0.014 : 0.008;
        rooms(G, F, w.x0 + fw, w.ya + fw, w.x1 - fw, w.yb - fw, sash ? [[w.x0 + fw * 0.6, w.ya + fw * 0.6, w.x1 - fw * 0.6, w.yb - fw * 0.6]] : plain && cutBy(f.relief.thin, w.x0 + fw, w.ya + fw, w.x1 - fw, w.yb - fw) || between({ ...w, ...own, fw }), shop ? 3 : office ? 1 : 0, own.glass, w.lit);
        if (late()) yield;
      }
      for (const s of R.shops) {
        if (s.x1 - s.x0 < 0.6 || !stand(s.x0, s.y0, s.x1, s.y1)) continue;
        F.out = blender ? 0.02 : 0.008;
        rooms(G, F, s.x0 + 0.05, s.y0 + 0.05, s.x1 - 0.05, s.y1 - 0.05, blender ? [[s.x0 + 0.04, s.y0 + 0.04, s.x1 - 0.04, s.y1 - 0.04]] : between({ x0: s.x0, ya: s.y0, x1: s.x1, yb: s.y1, bars: s.bars || 0 }), 3, '#5a6b7c', false);
      }
      // (a wall of glass: its panes in rooms of some 3 m, storey by storey)
      for (const g of R.grids || []) {
        if (!stand(g.x0, g.ya, g.x1, g.yb)) continue;
        F.out = 0.008;
        const cells = [];
        for (let j = 0; j < g.ny; j++) for (let i = 0; i < g.nx; i++) cells.push([g.x0 + (g.x1 - g.x0) * i / g.nx + 0.035, g.ya + (g.yb - g.ya) * j / g.ny + 0.035, g.x0 + (g.x1 - g.x0) * (i + 1) / g.nx - 0.035, g.ya + (g.yb - g.ya) * (j + 1) / g.ny - 0.035]);
        const kx = Math.max(1, Math.round(3 / ((g.x1 - g.x0) / g.nx))), ky = Math.max(1, Math.round(3.2 / ((g.yb - g.ya) / g.ny)));
        for (let j = 0; j < g.ny; j += ky) for (let i = 0; i < g.nx; i += kx) {
          const mine = [];
          for (let b = j; b < Math.min(g.ny, j + ky); b++) for (let a = i; a < Math.min(g.nx, i + kx); a++) mine.push(cells[b * g.nx + a]);
          const z = mine[mine.length - 1];
          rooms(G, F, mine[0][0], mine[0][1], z[2], z[3], mine, 1, g.col, false);
          if (late()) yield;
        }
      }
      // (an arched one is one room, its head a half circle)
      if (blender) for (const a of openingsOf(R)) {
        if (a.kind !== 'win' || a.r < 0.3 || a.y - a.ya < 0.3 || !stand(a.x - a.r, a.ya, a.x + a.r, a.y)) continue;
        F.out = 0.018;
        const r = a.r - 0.05, pts = [[a.x - r, a.ya + 0.05], [a.x + r, a.ya + 0.05]], h = (a.y + r - a.ya) / 2;
        for (let k = 0; k <= 8; k++) pts.push([a.x + r * Math.cos(Math.PI * k / 8), a.y + r * Math.sin(Math.PI * k / 8)]);
        C.set('#5d6f8c');
        piece(G, F, pts, a.x, a.ya + h, r, h, hash(Math.round((F.x + F.ux * a.x) * 5) + Math.round((F.z + F.uz * a.x) * 3), Math.round(a.ya * 4) + 400), F.house * 4 + (office ? 1 : 0), C);
      }
      if (late()) yield;
    }
    const mesh = G.ni ? sheetOf(G) : null;
    SPARE = G;
    if (!mesh) continue;
    group.add(mesh);
    yield;
  }
}
function sheetOf(G) {
  const g = new THREE.BufferGeometry(), nv = G.nv;
  g.setAttribute('position', new THREE.BufferAttribute(G.pos.slice(0, nv * 3), 3));
  g.setAttribute('normal', bytes3(G.nor.slice(0, nv * 4)));
  g.setAttribute('color', bytes3(G.col.slice(0, nv * 4)));
  g.setAttribute('aPane', new THREE.BufferAttribute(G.pane.slice(0, nv * 4), 4)); g.setAttribute('aRoom', new THREE.BufferAttribute(G.room.slice(0, nv * 2), 2));
  g.setIndex(new THREE.BufferAttribute(G.idx.slice(0, G.ni), 1));
  g.computeBoundingSphere();
  g.userData.shops = G.shops;
  placeRooms(g, 0, 0, 0, 0);
  const m = new THREE.Mesh(cardOnly(g), glass());
  m.name = 'front rooms';
  m.receiveShadow = true;
  m.userData.within = FAR;
  return m;
}
// the same for the panes among a place's plain boxes (Parts, src/race/landmarks.js): [w, h, d, colour, x, y, z, yaw] each. Only one that stands in
// a house's wall, the map's roof over the ground behind it and none over the ground before it: a shelter's side or a rail of glass has no room
let WORLD = null;
const blue = new Map();
function isPane(hex) {
  let k = blue.get(hex);
  if (k === undefined) { const v = C.set(hex).getHex(), r = v >> 16, g = (v >> 8) & 255, b = v & 255, l = 0.3 * r + 0.59 * g + 0.11 * b; blue.set(hex, k = b - r >= 14 && b - r < 70 && b >= g - 6 && l > 38 && l < 130); }
  return k;
}
function* layBoxes(mesh, list) {
  const by = new Map(), under = (x, z, y) => WORLD.roofTop(x, z) > y;
  for (const [w, h, d, hex, x, y, z, yaw] of list) {
    if (jobs.late()) yield;
    const wide = d < 0.6, l = wide ? w : d, half = (wide ? d : w) / 2, a = wide ? yaw : yaw + Math.PI / 2, nx = Math.sin(a), nz = Math.cos(a), ux = nz, uz = -nx;
    let one = false, two = false;
    for (let q = half + 0.8; q < half + 2 && !one && !two; q += 1) { one = under(x + nx * q, z + nz * q, y); two = under(x - nx * q, z - nz * q, y); }   // (a front stands up to 1.8 m before the map's wall)
    if (one === two) continue;
    const s = one ? -1 : 1, k = `${Math.round(x / CELL)},${Math.round(z / CELL)}`;
    let G = by.get(k);
    if (!G) by.set(k, G = typed(256));
    const F = { x: x + nx * half * s - ux * l / 2, y: y - h / 2, z: z + nz * half * s - uz * l / 2, ux, uz, nx: nx * s, nz: nz * s, hand: uz * nx * s - ux * nz * s > 0 ? -1 : 1, lay: null, on: null, out: 0.02, house: hash(Math.round(x / 12) + 5000, Math.round(z / 12) + 5000) };
    const low = y - h / 2 - WORLD.heightAt(F.x + F.nx, F.z + F.nz);
    rooms(G, F, 0.03, 0.03, l - 0.03, h - 0.03, [[0.03, 0.03, l - 0.03, h - 0.03]], low < 1.3 && l > 1.4 && h > 1.7 ? 3 : l > 2.2 ? 1 : 0, C.set(hex).getStyle(), false);
  }
  for (const G of by.values()) if (G.ni) { mesh.add(sheetOf(G)); yield; }
}
// their program behind the first loading bar
export function askFrontRooms(world) {
  if (!ROOMS) return;
  WORLD = world;
  PANES.isPane = isPane; PANES.lay = layBoxes;
  const G = typed(8), F = { x: 0, y: 0, z: 0, ux: 1, uz: 0, nx: 0, nz: 1, hand: 1, lay: null, on: null, out: 0, house: 1 };
  rooms(G, F, 0, 0, 1, 1, [[0, 0, 1, 1]], 0, '#5d6f8c', true);
  const m = sheetOf(G);
  delete m.userData.within;
  addKindProbe(m);
  if (LANDS) { const l = new THREE.Mesh(m.geometry, landGlass()); l.receiveShadow = true; addKindProbe(l); }
}
