// Hämeenlinna's houses (22 Dec 2026, Martin: "go all in on the city aswell and start doing the whole city, use blender
// for immersion"). tools/fin/houses.py gives every house its real roof, its storeys and what kind of house it is, a
// recipe: a wooden villa, a rintamamiestalo of the forties, a brick house of the seventies, a rendered block, a block of
// concrete elements... This file draws them, a merged piece a map square, one program for all:
//  - a wall knows its own length and storeys, so its windows stand in whole columns between its corners (the generic
//    houses' grid ran on through the corners and cut them)
//  - a window is a hole: the pane and its frame lie D metres inside the wall, the jambs and the sill show as the
//    camera moves past (worked out in the pixel, no corners more)
//  - boards, bricks, render and concrete panels at their real sizes, a stone foot, the shade under the eaves, streaks
// Where the windows and doors are is said once, in `cellOf` below and in the program's `cell` (whole numbers only, so the
// page and the card agree to the last one): the parts made in Blender (houseparts.js) are set on the same places.
import * as THREE from 'three';
import { RIGA } from '../../city.js';
import { jobs } from '../../jobs.js';
import { fadeInto } from '../../reflect.js';
import { ROOM, ROOMS, ROOM_GLSL, WEAR_GLSL } from '../rooms.js';
import { LOWLIGHT, LOW_GLSL, LOW_UNIFORMS } from '../lowlight.js';
import { ALONG, ALONG_GLSL, ALONG_VERTEX, WALL_ALONG } from '../alongwall.js';
import { cardOnly } from '../cardonly.js';
import { hollowIn } from '../tartu/hollow.js';
import { SC, MID, cellPlaces, sortCells, cellBounds, createHouseCells } from '../housecells.js';

// by recipe (tools/fin/houses.py RECIPES): shed, villa, rinta, brick, modern, mbrick, oldblock, fifties, element, eighties,
// newblock, hall, public, church, office; and the houses built since 1990 (23 Dec 2026, Martin: "check perhaps
// detailplaneerings ... and let that guide the architecture", "same approach could be done for other cities as well"): board
// and batten (level and upright boards, white casings), boardd and battend (the same with slim dark frames, tall panes and
// low ones under the eaves), rend and rendd (render), mbrickd (brick with dark frames; white-framed brick is mbrick)
export const REC = { shed: 0, villa: 1, rinta: 2, brick: 3, modern: 4, mbrick: 5, oldblock: 6, fifties: 7, element: 8, eighties: 9, newblock: 10, hall: 11, public: 12, church: 13, office: 14, board: 15, batten: 16, boardd: 17, battend: 18, rend: 19, rendd: 20, mbrickd: 21 };
export const HOUSE = {
  //        shed  vil  rin  bri  mod  mbr  old  fif  ele  eig  new  hal  pub  chu  off  boa  bat  boD  baD  ren  reD  mbD
  pitch:  [2.6, 2.5, 3.0, 3.3, 2.9, 3.1, 2.5, 2.9, 3.3, 3.1, 3.1, 5.2, 2.7, 3.6, 1.9, 2.9, 2.9, 3.1, 3.1, 3.0, 3.1, 3.1],
  w0:     [0.6, 0.95, 1.2, 1.9, 1.15, 1.3, 1.15, 1.45, 2.4, 1.7, 1.5, 3.6, 1.9, 1.0, 1.78, 1.2, 1.2, 1.0, 1.0, 1.25, 1.05, 1.05],
  w1:     [0.6, 0.95, 1.2, 1.2, 1.5, 1.7, 1.15, 1.45, 1.6, 1.3, 1.9, 3.6, 1.9, 1.0, 1.78, 1.6, 1.6, 2.3, 2.3, 1.75, 2.3, 2.2],
  w2:     [0.6, 0.7, 0.7, 0.65, 0.55, 0.6, 1.15, 0.9, 1.6, 0.9, 0.8, 3.6, 1.9, 1.0, 1.78, 0.6, 0.6, 1.7, 1.7, 0.6, 1.7, 1.6],
  h:      [0.6, 1.5, 1.25, 1.2, 1.35, 1.35, 1.75, 1.4, 1.35, 1.4, 1.95, 0.9, 1.6, 3.2, 1.75, 1.35, 1.35, 1.9, 1.9, 1.35, 1.95, 1.9],
  sill:   [1.1, 0.8, 0.85, 0.95, 0.8, 0.8, 0.85, 0.85, 0.9, 0.85, 0.45, 3.0, 0.9, 1.6, 0.85, 0.8, 0.8, 0.3, 0.3, 0.8, 0.25, 0.3],
  deep:   [0.05, 0.07, 0.07, 0.11, 0.08, 0.12, 0.16, 0.13, 0.1, 0.13, 0.12, 0.06, 0.11, 0.3, 0.08, 0.07, 0.07, 0.08, 0.08, 0.11, 0.12, 0.12],
  blank:  [12, 3, 3, 5, 5, 5, 1, 1, 2, 2, 2, 7, 1, 0, 0, 5, 5, 4, 4, 5, 4, 4],          // of 16 columns on a wall without a door, how many are bare
  storey: [2.4, 3.0, 2.7, 2.75, 2.8, 2.8, 3.4, 2.9, 2.8, 2.9, 3.0, 5.0, 3.5, 6.0, 3.4, 2.8, 2.8, 2.85, 2.85, 2.8, 2.9, 2.85],
  plinth: [0.12, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.12, 0.45, 0.45, 0.3, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45],
};
// a wall's second colour by its number (0 none), as tools/fin/houses.py has them (TWO)
const TWO = [0, 0xecece8, 0xece4d0, 0xd8bc98, 0xd6ac6c, 0xdcb85c, 0xc0896e, 0xae8858, 0xa0805a, 0xa07a64, 0x96695a, 0x8e4e46, 0x7e5a4c, 0x6a4a42, 0x75604c, 0x66574a, 0x4c423c, 0xa8a46c, 0xa0a2a4, 0x9cb2c8, 0x929088, 0x706e6a, 0x444444, 0x2e2d2c, 0x363e4c, 0xd0d8d6, 0x8e7466, 0x5a4e46, 0x7a604c];
export const EDGE = 0.6;             // no window nearer a wall's end than this
export const PARTS = { value: 0 };    // (m) within this the balconies are Blender's (houseparts.js) and the painted ones go; 0 none laid
const hh = (a, b) => { let x = (a * 73 + b * 151 + 17) | 0; x ^= x >> 5; x = (x * 61) & 1023; x ^= x >> 3; return x & 1023; };

// the columns of a wall Lc centimetres long: [columns, doors every so many columns (0 none), the first of them]
export function columnsOf(rec, part, Lc, seed) {
  const L = Lc / 100;
  if (L < 1.7) return [0, 0, 0];
  const n = Math.max(1, Math.min(120, Math.floor((L - 2 * EDGE) / HOUSE.pitch[rec] + 0.5)));
  if (part !== 5 && !(part === 7 && rec >= 6)) return [n, 0, 0];
  const block = rec >= REC.oldblock && rec <= REC.newblock;
  // a block's stairs every 17 m or so; a row of small houses' doors every 7.5; a hall's gates every other opening
  const every = block ? Math.max(4, Math.round(17 / HOUSE.pitch[rec])) : rec === REC.hall ? 2 : ((rec >= REC.brick && rec <= REC.mbrick) || rec >= REC.board) && L > 17 ? Math.max(2, Math.round(7.5 / HOUSE.pitch[rec])) : n;
  const off = block ? Math.min(n - 1, every >> 1) : hh(Lc, seed) % Math.min(n, every);
  return [n, every, off];
}
// what stands in column i of a wall: { t: 0 nothing, 1 window, 2 door, 3 a stair's windows over a door; x, w: middle and width }
export function cellOf(rec, part, Lc, seed, n, every, off, i) {
  const L = Lc / 100, cw = (L - 2 * EDGE) / n, x = EDGE + (i + 0.5) * cw;
  const k = hh(i, seed) % 8, w = Math.min(k < 4 ? HOUSE.w0[rec] : k < 6 ? HOUSE.w1[rec] : HOUSE.w2[rec], cw - (rec === 14 ? 0.1 : 0.44));
  const door = every > 0 && i % every === off;
  if (door) return { t: 2, x, w, cw };
  if (part === 2 && hh(i + 31, (seed * 3 + Lc) & 1023) % 16 < HOUSE.blank[rec]) return { t: 0, x, w, cw };
  return { t: w > 0.3 ? 1 : 0, x, w, cw };
}

// a wall's storeys: the register's, one more where they would come out taller than such a house's are
export function storeysOf(rec, given, top) { const nf = Math.max(1, given); return nf > 1 && top / nf > HOUSE.storey[rec] * 1.32 ? nf + 1 : nf; }

// a house's floor line (the corners i0 to i1 of a square's houses) and the figure its colours and columns are drawn by:
// the highest ground round it (all but a fifth of its corners); a block in a street on a slope the middle of them, or
// its shops stood on a blank wall two metres high; shops on the street in front of them
const feet = [], foot = { y0: 0, seed: 0 };
export function footOf({ pq, kq, bq }, { H }, hg, i0, i1) {
  const hn = hg.n, res = hg.res, rec = kq[i0] >> 3, tall = rec >= REC.oldblock && rec < REC.board && rec !== REC.church;
  const ground = (x, z) => H[Math.min(hn - 1, Math.max(0, Math.round(z / res))) * hn + Math.min(hn - 1, Math.max(0, Math.round(x / res)))] * hg.scale + hg.offset;
  feet.length = 0;
  let shops = false;
  for (let i = i0; i < i1; i += 6) { const p = kq[i] & 7; if (p === 7) { shops = true; break; } if (p === 1 || p === 3 || p === 4) break; }
  for (let i = i0; i < i1; i += 6) { const p = kq[i] & 7; if (p === 1 || p === 3 || p === 4) break; if (!shops || p === 7) feet.push(ground((pq[i * 3] + pq[i * 3 + 3]) * 0.025, (pq[i * 3 + 2] + pq[i * 3 + 5]) * 0.025)); }
  feet.sort((a, b) => a - b);
  foot.seed = Math.abs((pq[i0 * 3] * 7) ^ (pq[i0 * 3 + 2] * 13)) & 127;
  foot.y0 = (feet.length ? feet[Math.min(feet.length - 1, Math.floor(feet.length * (tall ? 0.35 : 0.8)))] : bq[i0] * 0.01) + (tall ? shops ? 0.12 : 0.3 : HOUSE.plinth[rec] || 0.45);
  return foot;
}

function* geometrySteps(sector, hg) {
  const { nv, buf, offset } = sector.buildings;
  const pq = new Int16Array(buf.slice(offset, offset + nv * 6)), nq = new Int8Array(buf, offset + nv * 6, nv * 3);
  const cq = new Uint8Array(buf, offset + nv * 9, nv * 3), kq = new Uint8Array(buf, offset + nv * 12, nv), bq = new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15));
  // (a wall's two triangles share their corners, a roof's those of one plane: 28 bytes a corner and 6 or 12 a triangle where
  // every triangle had three of 36, about half of it; 1.25 cm steps from the square's middle, src/world/housecells.js)
  const G = { n: 0, k: 0, pos: new Int16Array(nv * 4), nor: new Int8Array(nv * 4), col: new Uint8Array(nv * 4), aW: new Int16Array(nv * 4), aN: new Uint16Array(nv * 4), idx: new (nv > 65535 ? Uint32Array : Uint16Array)(nv) };
  const { pos, nor, col, aW, aN } = G, D = { pq, kq, bq };
  const clamp = (v) => Math.max(-32767, Math.min(32767, Math.round(v))), gone = hollowIn(sector);        // (a place stands in for part of a house: tartu/hollow.js)
  const house = (i0, i1) => {
    const rec = kq[i0] >> 3, { y0, seed } = footOf(D, sector, hg, i0, i1), first = G.n;
    for (let i = i0; i < i1;) {
      const from = G.n, part = kq[i] & 7, wall = part !== 1 && part !== 3, quad = wall && part !== 4, m = Math.min(i1 - i, quad ? 6 : 3), a = i * 3, b = a + 3;
      if (gone !== null && gone(bq[i], sector.x0 + (pq[a] + pq[b] + pq[a + 6]) * 0.05 / 3, sector.z0 + (pq[a + 2] + pq[b + 2] + pq[a + 8]) * 0.05 / 3)) { i += m; continue; }
      let ux = 0, uz = 0, Lc = 0, top = 0, n = 0, every = 0, off = 0, nf = 1, two = 0;
      if (wall) {
        ux = (pq[b] - pq[a]) * 0.05; uz = (pq[b + 2] - pq[a + 2]) * 0.05;
        const L = Math.hypot(ux, uz) || 1;
        ux /= L; uz /= L; Lc = Math.min(32000, Math.round(L * 100));
        nf = Math.max(1, nq[a + 1]);
        if (quad) { top = pq[a + 7] * 0.01 - y0; nf = storeysOf(rec, nf, top); const t = nq[a + 10]; two = t > 0 ? t : -t | 32; if (!t) two = 0; }
        else top = pq[a + 1] * 0.01 - y0;                                   // (a gable: its foot, the eaves)
        if (part && part !== 4) [n, every, off] = columnsOf(rec, part, Lc, seed);
        else if (part === 4) { const ap = ((pq[a + 6] - pq[a]) * 0.05 * ux + (pq[a + 8] - pq[a + 2]) * 0.05 * uz) / L; n = Math.abs(ap - 0.5) < 0.12 && pq[a + 7] * 0.01 - y0 - top > 1.9 && nq[a + 1] > 0 ? (L > 9 && pq[a + 7] * 0.01 - y0 - top > 3 ? 2 : 1) : 0; }
      }
      for (let k = i; k < i + m; k++) {
        const q = k * 3, px = pq[q] * 4 - MID * SC, py = Math.round(pq[q + 1] * 0.8), pz = pq[q + 2] * 4 - MID * SC, nx = nq[q], ny = wall ? 0 : nq[q + 1], nz = nq[q + 2], c0 = cq[q], c1 = cq[q + 1], c2 = cq[q + 2], c3 = kq[k];
        let v = -1;
        for (let j = wall ? from : Math.max(first, G.n - 24), r = j * 4; j < G.n; j++, r += 4) {
          if (pos[r] === px && pos[r + 1] === py && pos[r + 2] === pz && nor[r] === nx && nor[r + 1] === ny && nor[r + 2] === nz && col[r] === c0 && col[r + 1] === c1 && col[r + 2] === c2 && col[r + 3] === c3) { v = j; break; }
        }
        if (v < 0) {
          const r = (v = G.n++) * 4, x = pq[q] * 0.05, z = pq[q + 2] * 0.05;
          pos[r] = px; pos[r + 1] = py; pos[r + 2] = pz;
          nor[r] = nx; nor[r + 1] = ny; nor[r + 2] = nz;
          col[r] = c0; col[r + 1] = c1; col[r + 2] = c2; col[r + 3] = c3;
          aW[r] = wall ? clamp(((x - pq[a] * 0.05) * ux + (z - pq[a + 2] * 0.05) * uz) * 100) : 0;
          aW[r + 1] = clamp((pq[q + 1] * 0.01 - y0) * 100); aW[r + 2] = Lc; aW[r + 3] = clamp(top * 100);
          aN[r] = n | two << 7; aN[r + 1] = nf | seed << 8; aN[r + 2] = every; aN[r + 3] = off;
        }
        G.idx[G.k++] = v;
      }
      i += m;
    }
  };
  for (let i = 0; i < nv;) {
    let e = i + 3;
    while (e < nv && bq[e] === bq[i]) e += 3;
    house(i, e);
    i = e;
    if (jobs.late()) yield;
  }
  yield;
  const g = new THREE.BufferGeometry(), own = (list, unit) => new THREE.BufferAttribute(list.slice(0, G.n * 4), 4, unit);
  g.setAttribute('position', own(pos));
  g.setAttribute('normal', own(nor, true));
  g.setAttribute('aCol', own(col, true));
  g.setAttribute('aW', own(aW));
  g.setAttribute('aN', own(aN));
  yield;
  const sorted = new (G.n > 65535 ? Uint32Array : Uint16Array)(G.k), of = new Uint8Array(G.k / 3), at0 = cellPlaces();
  sortCells(G, sorted, of, at0);
  g.setIndex(new THREE.BufferAttribute(sorted, 1));
  yield;
  g.userData.cells = cellBounds(G, sorted, at0, 9000);
  return g;
}

const N = HOUSE.pitch.length, list = (a) => `float[${N}](${a.map((v) => (+v).toFixed(3)).join(', ')})`;
const light = (h) => [h >> 16, h >> 8 & 255, h & 255].map((v) => ((v / 255) ** 2 * (0.68 + 0.32 * v / 255)).toFixed(3)).join(', ');       // (as the walls' own colour is taken to light)
// what a wall's pixel is worked out with, Tartu's houses too (src/world/tartu/houses.js)
// (`uLit`: how many more windows are lit and how strongly, LIT in src/wetalpha.js; Riga alone)
export const HOUSE_GLSL = `
  int hHash(int a, int b) { int x = a * 73 + b * 151 + 17; x ^= x >> 5; x = (x * 61) & 1023; x ^= x >> 3; return x & 1023; }
  float hR(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float hNo(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); return mix(mix(hR(i), hR(i + vec2(1.0, 0.0)), f.x), mix(hR(i + vec2(0.0, 1.0)), hR(i + 1.0), f.x), f.y); }
  // 1 inside [a, b], its edges as soft as a pixel is wide
  float hBox(float x, float a, float b, float e) { return clamp((x - a) / e + 0.5, 0.0, 1.0) * clamp((b - x) / e + 0.5, 0.0, 1.0); }
  // a dark line every p metres, w of p wide, gone before it is under a pixel
  float hLine(float x, float p, float w, float e) { float d = e / p, f = abs(fract(x / p) - 0.5); return (1.0 - smoothstep(w, w + d + 0.02, 0.5 - f)) * (1.0 - smoothstep(0.2, 0.55, d)); }
  float kGlass = 0.0, kRough = 0.0; vec3 kGlow = vec3(0.0);${RIGA ? ' uniform float uLit;' : ''}${ROOMS ? ROOM_GLSL + WEAR_GLSL : ''}${ALONG ? ALONG_GLSL : ''}${LOW_GLSL}

  // an opening hx by hy (halves) round the middle: p from its middle, d the way of the eye per metre inwards
  // style: 0 one pane, 1 two lights, 2 two lights under a transom, 3 a vent at one side, 4 lights of 0.9 m, 5 six small panes
  vec3 hWindow(vec3 wall, vec2 p, vec2 hf, vec2 d, float deep, int style, vec3 frame, float r1, float r2, float px, inout float cover) {
    float e = max(px, 0.004);
    float hole = hBox(p.x, -hf.x, hf.x, e) * hBox(p.y, -hf.y, hf.y, e);
    if (hole <= 0.0) return wall;
    vec2 q = p + d * deep;
    vec2 o = abs(q) - hf;
    vec3 c;
    if (max(o.x, o.y) > 0.0) {
      // the jambs, the head (dark) and the sill's flashing (light)
      c = wall * (o.y > o.x ? (q.y > 0.0 ? 0.42 : 0.95) : 0.66);
      if (o.y > o.x && q.y < 0.0) c = mix(c, vec3(0.5, 0.51, 0.52), 0.6);${ROOMS ? `
      kGlow = hole * (c + 0.02) * vec3(1.0, 0.58, 0.26) * (r2 > 8.0 ? 0.5 : 0.34) * kLit;      // (the room's light on them)` : ''}
    } else {
      float fr = 1.0 - hBox(q.x, -hf.x + 0.055, hf.x - 0.055, e) * hBox(q.y, -hf.y + 0.06, hf.y - 0.055, e);
      float bar = 0.0, b2 = 0.045;
      if (style == 1) bar = hBox(q.x, -b2, b2, e);
      else if (style == 2) { float tr = hf.y * 0.36; bar = max(hBox(q.y, tr - b2, tr + b2, e), hBox(q.x, -b2, b2, e) * (1.0 - step(tr, q.y) * 0.0)); }
      else if (style == 3) { float vx = hf.x > 0.5 ? hf.x - 0.42 : 9.0; if (r1 > 0.5) vx = -vx; bar = hBox(q.x, vx - b2, vx + b2, e); if (hf.x > 0.85) bar = max(bar, hBox(q.x, -vx * 0.25 - b2, -vx * 0.25 + b2, e)); }
      else if (style == 4) { float n = max(1.0, floor(hf.x * 2.0 / 0.95 + 0.5)), s = (q.x + hf.x) / (hf.x * 2.0) * n, f = abs(fract(s) - 0.5) * hf.x * 2.0 / n; bar = clamp((f - (hf.x / n - b2)) / e + 0.5, 0.0, 1.0); }
      else if (style == 5) bar = max(hBox(q.x, -b2, b2, e), hBox(abs(q.y), hf.y * 0.33 - 0.018, hf.y * 0.33 + 0.018, e));
      fr = max(fr, bar);
      ${ROOMS ? `vec3 room, glow = roomBehind(q, hf, d, px, room);` : `// the room behind the glass: curtains to the sides, a blind, or dark; now and then a lamp
      vec2 rm = q + d * 0.3;
      float cur = r2 < 0.55 ? smoothstep(hf.x * (0.5 + 0.3 * r1), hf.x * (0.55 + 0.32 * r1) + 0.02, abs(rm.x)) : r2 < 0.75 ? step(hf.y * (0.9 - 1.5 * r1), rm.y) : 0.0;
      cur *= step(abs(rm.x), hf.x) * step(abs(rm.y), hf.y);
      float fold = 0.8 + 0.2 * sin(rm.x * 46.0 + r1 * 9.0) * (1.0 - smoothstep(0.01, 0.05, px));
      vec3 room = mix(vec3(0.028, 0.032, 0.04), vec3(0.3, 0.285, 0.26) * fold, cur * 0.75);
      vec3 glow = vec3(1.0, 0.66, 0.36) * (0.34 + 0.3 * cur) * step(0.86, r1 * 0.5 + r2 * 0.5 + 0.04);${RIGA ? `
      // (more of them at dusk after rain: a lamp somewhere in the room, amber to straw from house to house, its light falling off to the corners and through the curtains' folds)
      float lit = hR(vec2(r1 * 91.7 + 3.1, r2 * 53.3 + 1.7));
      if (uLit > 0.0 && lit < 0.5 * uLit) {
        vec2 lp = rm / hf - vec2(0.9 * r1 - 0.45, 0.35 + 0.3 * r2);
        glow = mix(vec3(1.0, 0.46, 0.13), vec3(1.0, 0.62, 0.27), fract(lit * 37.0)) * (0.26 + 1.05 * exp(-1.1 * dot(lp, lp))) * mix(1.0, 0.75 * fold, cur) * (0.6 + 0.7 * fract(lit * 91.0));
      }` : ''}
      if (r2 > 8.0) {
        // a shop: the room behind it, 4 m deep, 2.7 high: its floor, its lit ceiling, shelves along the back
        float t = 4.0, yt = d.y > 0.0 ? (hf.y + 0.15 - q.y) / max(d.y, 1e-3) : (-hf.y - 0.2 - q.y) / min(d.y, -1e-3);
        t = min(t, yt);
        vec2 b = q + d * t;
        float dim = 1.0 - 0.15 * t;
        vec3 rc = yt < 4.0 ? (d.y > 0.0 ? vec3(0.5, 0.47, 0.42) + 1.2 * step(0.8, fract(t * 0.8)) : vec3(0.17, 0.15, 0.13))
          : mix(vec3(0.34, 0.31, 0.27), 0.1 + 0.4 * hR(floor(b * vec2(3.1, 3.4)) + r1) * mix(vec3(1.0, 0.82, 0.6), vec3(0.62, 0.72, 0.86), hR(floor(b * vec2(1.1, 3.4)) + 7.0)), step(b.y, 0.35) * step(0.16, fract(b.y * 3.4)));
        room = vec3(0.02); glow = rc * dim * vec3(1.0, 0.86, 0.66) * 0.42${RIGA ? ' * mix(vec3(1.0), vec3(5.4, 3.7, 1.9), uLit)' : ''};
      }`}
      room *= 0.55 + 0.45 * smoothstep(hf.y, -hf.y, q.y);
      c = mix(room + vec3(0.05, 0.058, 0.066), frame, fr);
      kGlass = hole * (1.0 - fr);
      kGlow = glow * kGlass;
      // the shade the head throws on the pane
      c *= 1.0 - 0.45 * smoothstep(hf.y - deep * 1.6, hf.y, q.y) * (1.0 - kGlass * 0.4);
    }
    cover = max(cover, hole);
    return mix(wall, c, hole);
  }`;
const HEAD = `
  flat varying vec4 vCol; flat varying vec4 vN; ${ALONG ? 'flat varying highp vec2 vSeedA;\n#define vSeed vSeedA.x\n' : 'flat varying float vSeed;'} varying vec4 vW; varying vec3 vLP; varying vec3 vLN; varying vec3 vCam;
  const float hPitch[${N}] = ${list(HOUSE.pitch)}; const float hW0[${N}] = ${list(HOUSE.w0)}; const float hW1[${N}] = ${list(HOUSE.w1)}; const float hW2[${N}] = ${list(HOUSE.w2)};
  const float hH[${N}] = ${list(HOUSE.h)}; const float hSill[${N}] = ${list(HOUSE.sill)}; const float hDeep[${N}] = ${list(HOUSE.deep)}; const float hBlank[${N}] = ${list(HOUSE.blank)}; const float hPl[${N}] = ${list(HOUSE.plinth)};
  const vec3 hTwo[${TWO.length}] = vec3[${TWO.length}](${TWO.map((c) => `vec3(${light(c)})`).join(', ')});
  uniform float uParts;
  ${HOUSE_GLSL}`;
const BODY = `
  {
    int kd = int(vCol.a * 255.0 + 0.5), part = kd & 7, rec = min(kd >> 3, ${N - 1}), sd = int(vSeed * 127.0 + 0.5);
    float seed = vSeed, s7 = fract(seed * 7.31), s3 = fract(seed * 3.77);
    vec3 wn = normalize(vLN), base = vCol.rgb * vCol.rgb * (0.68 + 0.32 * vCol.rgb), c = base;     // (sRGB to light, near enough)
    vec3 dv = vLP - vCam;
    // (the one opening a point can lie in is only picked under here and drawn once at the end: hWindow is a long function, and
    // each call of it is another copy of it in the program the card gets)
    bool win = false; vec2 wp = vec2(0.0), wf = vec2(1.0), wr = vec2(0.0), way = vec2(0.0); float wd = 0.1, px = 0.01, cover = 0.0, shaded = 0.0, railed = 0.0; int ws = 0; vec3 wc = vec3(0.0), rail = vec3(0.0);
    if (part == 1) {
      // ---- roofs
      float g = hNo(vLP.xz * 0.55 + seed * 90.0) * 0.6 + hNo(vLP.xz * 2.3) * 0.4;
      if (wn.y < 0.985) {
        vec2 ac = normalize(vec2(-wn.z, wn.x) + vec2(1e-5));
        float a = dot(vLP.xz, ac), s = vLP.y / max(sqrt(1.0 - wn.y * wn.y), 0.05), ea = max(fwidth(a), 0.004), es = max(fwidth(s), 0.004);
        // tiles, standing seams or felt: by the kind of house and the house
        float tile = rec == 7 || rec == 5 || rec == 9 ? step(0.15, s7) : rec == 2 || rec == 4 ? step(0.4, s7) : rec == 3 ? step(0.6, s7) : rec == 1 ? step(0.8, s7) : rec >= 15 ? step(0.35, s7) : 0.0;
        float seam = (1.0 - tile) * (rec == 1 || rec == 6 || (rec >= 11 && rec < 15) || rec == 0 ? step(0.3, s3) : rec >= 15 ? 1.0 : step(0.75, s3));
        if (tile > 0.5) {
          float row = floor(s / 0.34), fs = fract(s / 0.34), wv = sin(6.2831 * a / 0.3);
          float k = (1.0 - smoothstep(0.06, 0.16, ea)) ;
          c *= 1.0 + k * (0.16 * wv + 0.1 * (hR(vec2(floor(a / 0.3), row)) - 0.5));
          c *= 1.0 - 0.42 * (1.0 - smoothstep(0.0, 0.16 + es * 2.0, fs)) * (1.0 - smoothstep(0.1, 0.26, es));
          c = mix(c, c * vec3(0.8, 0.86, 0.72), smoothstep(0.55, 0.85, g) * 0.5);               // (moss and age)
        } else if (seam > 0.5) {
          float l = hLine(a, 0.6, 0.035, ea);
          c *= 1.0 - 0.3 * l; c *= 1.0 + 0.16 * hLine(a + 0.035, 0.6, 0.03, ea);
          c *= 0.93 + 0.1 * hR(vec2(floor(a / 0.6), floor(s / 3.1)));
          kRough = -0.42;${ROOMS ? `
          if ((rec == 6 || rec == 12 || rec == 13) && s7 < 0.5) { c = wCopper(c, a, s, g, seed, ea) * (1.0 - 0.3 * l); kRough = -0.25; }` : ''}
        } else {
          c *= 1.0 - 0.14 * hLine(s, 1.0, 0.02, es);
          c *= 0.95 + 0.1 * hR(floor(vec2(a, s) * 11.0)) * (1.0 - smoothstep(0.03, 0.1, ea));
        }
        c *= 0.86 + 0.24 * g;
      } else c *= 0.82 + 0.3 * g;
      c *= 0.86;
    } else if (part == 3) {
      c *= 0.93 + 0.1 * hNo(vec2(vLP.x + vLP.z, vLP.y * 3.0) * 2.0);
      if (wn.y < -0.3) c *= 0.62;                                                                 // (the eaves' underside)
    } else {
      // ---- walls: u along, h over the ground floor, top the eaves
      float u = vW.x * 0.01, h = vW.y * 0.01, L = vW.z * 0.01, top = vW.w * 0.01;
      int Lc = int(vW.z + 0.5), nx = int(vN.x + 0.5), nc = nx & 127, tw = nx >> 7, nf = max(1, int(vN.y + 0.5)), every = int(vN.z + 0.5), off = int(vN.w + 0.5);
      float eu = max(fwidth(u), 0.002), eh = max(fwidth(h), 0.002);
      px = max(eu, eh);
      float mo = hNo(vec2(u, h) * 0.6 + seed * 50.0) * 0.55 + hNo(vec2(u, h) * 2.7 + seed * 9.0) * 0.3 + hNo(vec2(u, h) * 11.0) * 0.15;
      // (since 1990: slim, dark frames set in the wall and no casings)
      bool slim = rec == 17 || rec == 18 || rec >= 20, small = rec <= 5 || rec >= 15;
      // which column and storey this is, and whether the wall has its second colour here: over the ground floor, or in the
      // fields by the door and round some windows (a block's from the ground to the eaves)
      float cw = nc > 0 ? (L - ${(EDGE * 2).toFixed(1)}) / float(nc) : L, sh = top / float(nf);
      int ci = clamp(int(floor((u - ${EDGE.toFixed(1)}) / cw)), 0, max(nc - 1, 0)), fj = clamp(int(floor(h / sh)), 0, nf - 1);
      float x = u - ${EDGE.toFixed(1)} - (float(ci) + 0.5) * cw, y = h - float(fj) * sh;
      bool door = every > 0 && ci % every == off, second = tw > 0 && part != 4 && ((tw & 32) == 0 ? h > sh - 0.12 : h > (small ? 0.0 : -0.3) && nc > 0 && ((door && small) || hHash(ci + 5, sd) % (small ? 4 : 3) == 0) && u > ${EDGE.toFixed(1)} && u < L - ${EDGE.toFixed(1)});
      if (second) c = base = hTwo[min(tw & 31, ${TWO.length - 1})];
      bool wood = rec == 0 || rec == 1 || rec == 2 || rec == 4 || (rec >= 15 && rec <= 18) || (second && small), cased = wood && !slim && !second;
      bool brick = !second && (rec == 3 || rec == 5 || rec == 9 || rec == 21 || ((rec == 12 || rec == 11 || rec == 6 || rec == 10) && base.r > base.g * 1.75));
      vec3 trim = wood ? (rec == 0 ? base * 1.25 : slim ? base * 0.9 : rec >= 15 ? vec3(0.86, 0.855, 0.82) : vec3(0.78, 0.76, 0.7)) : rec == 6 || rec == 7 || rec == 13 ? min(base * 1.25 + 0.04, vec3(0.86)) : base;
      if (rec == 2 && s3 > 0.7) trim = base * 1.12;
      if (wood && rec < 15 && base.g > 0.66) trim = mix(trim, vec3(0.3, 0.27, 0.25), step(0.72, s7));          // (a white house's darker boards)
      float near = 1.0 - smoothstep(0.03, 0.1, px);
      if (wood) {
        bool up = rec == 0 || rec == 2 || rec == 16 || rec == 18 || (rec == 4 && s7 > 0.55);
        float t = up ? u : h, w = up ? 0.125 : 0.145, e = up ? eu : eh;
        float bd = floor(t / w);
        c *= 0.95 + 0.1 * hR(vec2(bd, up ? floor(h / 3.1) : floor(u / 4.3))) * near;
        c *= 1.0 - (up ? 0.3 : 0.26) * hLine(t, w, up ? 0.07 : 0.06, e);
        if (rec == 2 || rec == 0) c *= 1.0 + 0.09 * hBox(fract(t / w), 0.62, 0.92, 0.1) * near;     // (the batten over the joint)
        c *= 0.97 + 0.06 * hNo(up ? vec2(u * 40.0, h * 1.4) : vec2(u * 1.4, h * 40.0)) * near;
      } else if (brick) {
        float row = floor(h / 0.075), x = u / 0.27 + mod(row, 2.0) * 0.5, id = hR(vec2(floor(x), row));
        c *= mix(1.0, 0.74 + 0.42 * id, 1.0 - smoothstep(0.03, 0.11, px));
        float j = max(hLine(h, 0.075, 0.075, eh), hLine(x * 0.27, 0.27, 0.022, eu));
        c = mix(c, mix(vec3(0.42, 0.4, 0.37), base, 0.25), j * 0.62);
      } else if (rec == 11) {
        c *= 1.0 - 0.17 * hLine(u, 0.2, 0.16, eu); c *= 1.0 - 0.12 * hLine(u, 6.0, 0.006, eu);
        kRough = -0.25;
      } else if (rec == 8) {
        // concrete elements: a joint at each storey and between the columns, each panel its own shade, exposed stone
        if (nc == 0) cw = 3.0;
        vec2 id = vec2(floor((u - 0.6) / cw), floor(h / sh));
        c *= 0.96 + 0.08 * hR(id + seed * 31.0);
        c *= 1.0 - 0.45 * max(hLine(u - 0.6, cw, 0.012 / cw, eu), hLine(h, sh, 0.012 / sh, eh));
        c *= 0.95 + 0.12 * (hR(floor(vec2(u, h) * 55.0)) - 0.3) * near;
      } else {
        c *= 0.97 + 0.07 * (hNo(vec2(u, h) * 26.0) - 0.4) * near;
      }
      c *= 0.88 + 0.22 * mo;${ROOMS ? ' c *= wFall(h, top);' : ''}
      if (part != 4) {
        // the shade under the eaves, rain down from them, a grey splash at the foot
        float reach = rec == 8 || (rec >= 10 && rec < 15) ? 0.16 : slim ? 0.3 : rec == 3 ? 0.7 : 0.5;
        c *= mix(0.6, 1.0, smoothstep(0.0, reach * 1.7, top - h + 0.05));
        c *= 1.0 - 0.13 * smoothstep(0.55, 0.9, hNo(vec2(u * 2.6 + seed * 20.0, h * 0.22))) * (wood ? 0.6 : 1.0);
      } else c *= 0.8;
      c *= 1.0 - 0.2 * exp(-max(h + hPl[rec], 0.0) * 2.4);${LOWLIGHT ? ' c *= lowFoot(h + hPl[rec]);' : ''}
      if (wood && !slim && !second && part != 4) {
        float cb = max(hBox(u, -1.0, 0.11, eu), hBox(u, L - 0.11, L + 1.0, eu));
        if (rec == 1 && nf > 1) cb = max(cb, hBox(h, top / float(nf) - 0.16, top / float(nf) - 0.02, eh));
        c = mix(c, trim * (0.94 + 0.08 * mo), cb * (rec == 0 ? 0.5 : 0.92));
      }
      if (rec == 6 && part != 4) {
        // an old block: a rusticated ground floor, a belt over it, a cornice
        float sh = top / float(nf);
        if (nf > 1 && h < sh - 0.25) c *= 1.0 - 0.22 * hLine(h, 0.42, 0.06, eh);
        float bl = max(nf > 1 ? hBox(h, sh - 0.25, sh - 0.05, eh) : 0.0, hBox(h, top - 0.42, top + 1.0, eh));
        c = mix(c, trim, bl * 0.8); c *= 1.0 - 0.25 * hBox(h, top - 0.5, top - 0.42, eh);
      }
      // the stone or concrete foot
      float pl = clamp(-h / eh + 0.5, 0.0, 1.0);
      vec3 stone = rec == 1 || rec == 6 ? vec3(0.27, 0.255, 0.245) * (0.75 + 0.5 * hR(floor(vec2(u / 0.9 + floor(h / 0.4) * 0.37, h / 0.4)))) : vec3(0.33, 0.325, 0.315);
      // (a second colour's joint against the wall's own)
      if (tw > 0 && (tw & 32) == 0 && part != 4) c *= 1.0 - 0.45 * hBox(h, sh - 0.15, sh - 0.12, eh);
      if (rec != 11 && rec != 0) c = mix(c, stone * (0.8 + 0.35 * mo), pl);

${ROOMS ? `      if (part != 4) c = wWall(c, base, u, L, h, top - h, h + hPl[rec], seed, px, rec == 11 ? 3 : wood ? 2 : brick || rec == 8 ? 1 : 0, (rec == 6 || rec == 12 || rec == 13) && s7 < 0.5);
` : ''}${ALONG ? `      c = wAlong(c, u, L, mo, dv, wn, seed, vSeedA.y, HAZE_AT);
` : ''}      // ---- openings
      vec3 T = vec3(wn.z, 0.0, -wn.x);
      float dn = max(-dot(dv, wn), 0.02 * length(dv));
      way = vec2(dot(dv, T), dv.y) / dn;
      vec3 frame = slim ? vec3(0.055, 0.06, 0.065) : rec >= 15 ? vec3(0.84, 0.835, 0.81) : rec == 3 ? (s3 > 0.5 ? vec3(0.16, 0.1, 0.07) : vec3(0.72)) : rec == 8 ? (s3 > 0.4 ? vec3(0.66) : vec3(0.2, 0.13, 0.09)) : rec == 10 || rec == 12 || rec == 11 || rec == 14 ? (s3 > 0.5 ? vec3(0.09, 0.095, 0.1) : vec3(0.68)) : vec3(0.76, 0.75, 0.71);
      int st = rec == 1 || rec == 6 ? 2 : rec == 2 || rec == 7 ? 1 : rec == 12 || rec == 11 || rec == 13 ? 4 : rec == 14 || slim ? 0 : rec >= 15 ? (s7 < 0.4 ? 5 : s7 < 0.75 ? 1 : 3) : 3;
      if (part == 4) {
        if (nc > 0) {
          // an attic's window (or two) in the gable
          float x = nc == 1 ? u - L * 0.5 : abs(u - L * 0.5) - 1.15;
          vec2 hf = vec2(rec == 1 || rec == 0 ? 0.42 : 0.55, 0.55), p = vec2(x, h - top - 1.05);
          float cs = hBox(p.x, -hf.x - 0.1, hf.x + 0.1, eu) * hBox(p.y, -hf.y - 0.1, hf.y + 0.1, eh);
          if (cased) c = mix(c, trim, cs);
          win = true; wp = p; wf = hf; wd = hDeep[rec]; ws = slim ? 0 : 1; wc = frame; wr = vec2(s7, s3);
        }
      } else if (nc > 0 && h > -0.1 && u > ${EDGE.toFixed(1)} && u < L - ${EDGE.toFixed(1)} && h < top) {
        int k8 = hHash(ci, sd) % 8;
        float w = min(k8 < 4 ? hW0[rec] : k8 < 6 ? hW1[rec] : hW2[rec], cw - (rec == 14 ? 0.1 : 0.44));
        bool blank = !door && part == 2 && float(hHash(ci + 31, (sd * 3 + Lc) & 1023) % 16) < hBlank[rec];
        bool block = rec >= 6 && rec <= 10;
        float r1 = hR(vec2(float(ci) * 3.1 + seed * 77.0, float(fj) * 7.7)), r2 = hR(vec2(float(ci) * 5.3, float(fj) * 2.9 + seed * 41.0));
        float sill = hSill[rec], hw = hH[rec];
        if (slim) {
          // tall panes to the floor, a living room's wide one, a low one under the eaves; upstairs a sill over them
          // (towards the street, beside the door, no wide ones: they look on the garden)
          bool wide = k8 == 4 || k8 == 5;
          if (k8 >= 6) { sill = 1.5; hw = 0.65; } else if (part == 5) { sill = wide ? 0.95 : 0.55; hw = wide ? 1.2 : 1.65; w = wide ? 1.3 : 0.8; } else if (fj > 0) { sill = 0.6; hw = 1.55; }
          st = wide ? 3 : 0;
        }
        float hy = min(hw, sh - sill - 0.4) * 0.5, yc = sill + hy;
        if (part == 7 && fj == 0 && !(door && block)) {
          // shop windows under a fascia
          float y1 = min(sh - 0.75, 2.75);
          vec3 fas = hR(vec2(floor(float(ci) / 3.0), seed * 9.0)) > 0.5 ? c * 0.55 : vec3(0.1, 0.12, 0.16) + 0.2 * vec3(s3, s7, 0.6);
          c = mix(c, fas, hBox(y, y1 + 0.12, y1 + 0.62, eh));
          win = true; wp = vec2(x, y - (y1 + 0.3) * 0.5); wf = vec2(cw * 0.5 - 0.16, (y1 - 0.3) * 0.5); wd = 0.14; ws = 4; wc = vec3(0.1); wr = vec2(r1, 9.0);
        } else if (door) {
          float dw = block ? 0.85 : rec == 11 ? min(1.7, cw * 0.5 - 0.3) : rec == 0 ? min(0.5 + step(0.6, s7) * 0.75, cw * 0.5) : 0.5, dh = block ? 2.35 : rec == 11 ? min(3.6, top - 0.5) : min(2.1, top - 0.15);
          if (fj == 0) {
            vec2 p = vec2(x, y - dh * 0.5), hf = vec2(dw, dh * 0.5), q = p + way * 0.09;
            float hole = hBox(p.x, -dw, dw, eu) * hBox(p.y, -hf.y, hf.y, eh);
            if (cased) c = mix(c, trim, hBox(p.x, -dw - 0.11, dw + 0.11, eu) * hBox(p.y, -hf.y, hf.y + 0.11, eh));
            vec3 leaf = rec == 0 || rec == 11 ? base * (s3 > 0.5 ? 0.6 : 1.25) : s7 < 0.35 ? vec3(0.17, 0.085, 0.045) : s7 < 0.6 ? vec3(0.62, 0.61, 0.58) : s7 < 0.8 ? vec3(0.05, 0.1, 0.09) : vec3(0.09, 0.095, 0.11);
            leaf *= 1.0 - 0.3 * (rec == 11 ? hLine(q.y, 0.45, 0.04, eh) : hLine(q.x, block ? 0.85 : 0.17, 0.05, eu));
            float gl = block ? hBox(abs(q.x), 0.1, 0.74, eu) * hBox(q.y, -0.85, hf.y - 0.14, eh) : rec == 0 || rec == 11 ? 0.0 : hBox(q.x, -0.24, 0.24, eu) * hBox(q.y, 0.18, hf.y - 0.2, eh);
            vec3 dc = max(abs(q.x) - dw, abs(q.y) - hf.y) > 0.0 ? c * 0.55 : mix(leaf, vec3(0.07, 0.075, 0.08), gl);
            if (max(abs(q.x) - dw, abs(q.y) - hf.y) <= 0.0) { kGlass = gl * hole; kGlow = vec3(1.0, 0.75, 0.45) * gl * hole * (block ? 0.25 : 0.1); }
            c = mix(c, dc, hole);
            // a canopy's shade over it
            c *= 1.0 - 0.3 * hBox(p.x, -dw - 0.4, dw + 0.4, 0.3) * hBox(p.y, hf.y - 0.1, hf.y + 0.25, 0.15);
          } else if (block) {
            // the stairs' windows, half a storey off the rooms'
            float y2 = h - (float(nf) * 0.0 + floor(h / sh - 0.5) + 0.5) * sh;
            if (h > sh * 0.98 && h < top - sh * 0.3) { win = true; wp = vec2(x, y2 - sh * 0.5); wf = vec2(min(0.65, cw * 0.4), sh * 0.27); wd = hDeep[rec]; ws = 1; wc = frame; wr = vec2(0.1, 0.9);${ROOMS ? ' kKind = 2; kWin = ci + int(floor(h / sh - 0.5)) * 64 + 777;' : ''} }
          } else { win = true; wp = vec2(x, y - yc); wf = vec2(w * 0.5, hy); wd = hDeep[rec]; ws = st; wc = frame; wr = vec2(r1, r2); }
        } else if (!blank && w > 0.3 && !(rec == 11 && sh < 4.0) && !(rec == 0 && fj > 0)) {
          vec2 p = vec2(x, y - yc), hf = vec2(w * 0.5, hy);
          bool balc = part == 6 && block && fj > 0 && ((ci + (sd & 1)) % 2 == 0 || rec == 10);
          if (balc) { p.y = y - 1.12; hf = vec2(min(cw * 0.5 - 0.35, 1.25), 1.08); r2 = 0.9; }
          if (cased && !balc) {
            float cs = hBox(p.x, -hf.x - 0.12, hf.x + 0.12, eu) * hBox(p.y, -hf.y - 0.12, hf.y + (rec == 1 ? 0.2 : 0.12), eh);
            c = mix(c, trim * (0.95 + 0.06 * mo), cs);
            c *= 1.0 - 0.25 * hBox(p.x, -hf.x - 0.12, hf.x + 0.12, eu) * hBox(p.y, -hf.y - 0.17, -hf.y - 0.12, eh);
          } else if (!balc) {
            if (rec == 6 || rec == 13) { float cs = hBox(p.x, -hf.x - 0.14, hf.x + 0.14, eu) * hBox(p.y, -hf.y - 0.1, hf.y + 0.16, eh); c = mix(c, trim, cs * 0.75); }
            // the sill's flashing and the damp under its ends
            float un = hBox(p.x, -hf.x - 0.05, hf.x + 0.05, eu);
            c = mix(c, vec3(0.42, 0.43, 0.44), un * hBox(p.y, -hf.y - 0.05, -hf.y, eh));
            c *= 1.0 - 0.22 * un * hBox(p.y, -hf.y - 0.16, -hf.y - 0.05, 0.05);
            c *= 1.0 - 0.1 * (hBox(abs(p.x), hf.x - 0.05, hf.x + 0.09, 0.05)) * smoothstep(-hf.y - 1.0, -hf.y, p.y) * step(p.y, -hf.y);
          }
          // brick houses of the seventies: dark boards between the windows of a storey
          if (rec == 3 && s7 > 0.45 && w > 1.0) c = mix(c, vec3(0.1, 0.06, 0.04) * (0.8 + 0.4 * hR(vec2(floor(u / 0.12), 3.0))), hBox(p.y, -hf.y, hf.y, eh) * hBox(abs(p.x), hf.x, hf.x + 0.5, eu));
          win = true; wp = p; wf = hf; wd = hDeep[rec]; ws = balc ? 4 : st; wc = frame; wr = vec2(r1, r2);
          if (balc) {
            // a balcony seen from afar: its shade, its floor's edge and its parapet
            float bw = cw * 0.5 - 0.12, inx = hBox(x, -bw, bw, eu);
            shaded = 0.35 * inx * step(1.0, y);
            rail = rec == 8 ? mix(vec3(0.62, 0.61, 0.58), vec3(0.36, 0.17, 0.1), step(0.75, s7)) : rec == 10 ? vec3(0.3, 0.34, 0.37) : mix(base, vec3(0.55), 0.4);
            float pr = inx * hBox(y, -0.02, 1.05, eh) * (uParts > 0.0 ? smoothstep(uParts * 0.86, uParts, length(dv)) : 1.0);
            rail *= (0.86 + 0.2 * mo) * (1.0 - 0.18 * hLine(u, 0.12, 0.1, eu) * step(9.0, float(rec))); railed = pr;
          }
        }
      }${ROOMS ? `
      // (which window it is, whose and what kind of room is behind it: src/world/rooms.js)
      kHouse = sd * 977 + rec; if (kKind == 0) { kWin = ci + fj * 64; kKind = wr.y > 8.0 ? 3 : rec >= 11 && rec <= 13 ? 1 : 0; }
      kWin += Lc * 1024; if (win) { kLit = roomLit(kWin, kHouse, kKind); if (kKind != 3) c = wSill(c, wp, wf, float(kWin & 1023) + seed * 61.0, px); }` : ''}
    }
    if (win) {
      c = hWindow(c, wp, wf, way, wd, ws, wc, wr.x, wr.y, px, cover);
      c = mix(c * (1.0 - shaded), rail, railed); kGlass *= 1.0 - railed; kGlow *= 1.0 - railed;
    }
    diffuseColor.rgb = c${LOWLIGHT ? ' * mix(lowLamps(dv, wn), vec3(1.0), kGlass)' : ''};
  }`;

export function createHouses(world, hg) {
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.88, metalness: 0 });
  mat.onBeforeCompile = (sh) => {
    fadeInto(sh);
    sh.uniforms.uParts = PARTS;
    if (LOWLIGHT) Object.assign(sh.uniforms, LOW_UNIFORMS);
    if (ROOMS) Object.assign(sh.uniforms, ROOM);
    if (ALONG) sh.uniforms.uAlong = WALL_ALONG;
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aCol; attribute vec4 aW; attribute vec4 aN;
        flat varying vec4 vCol; flat varying vec4 vN; ${ALONG ? 'flat varying highp vec2 vSeedA;\n#define vSeed vSeedA.x\n' : 'flat varying float vSeed;'} varying vec4 vW; varying vec3 vLP; varying vec3 vLN; varying vec3 vCam;${ALONG ? ALONG_VERTEX : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vCol = aCol; vW = aW; vN = vec4(aN.x, mod(aN.y, 256.0), aN.zw); vLP = position * ${(1 / SC).toFixed(5)} + vec3(${MID}.0, 0.0, ${MID}.0); vLN = normal; vCam = cameraPosition - modelMatrix[3].xyz + vec3(${MID}.0, 0.0, ${MID}.0); vSeed = floor(aN.y / 256.0) / 127.0;${ALONG ? ' vSeedA.y = aPools((modelMatrix * vec4(position, 1.0)).xyz, normal, aW.x * 0.01, aW.z * 0.01);' : ''}`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${HEAD}`)
      .replace('#include <color_fragment>', BODY)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = mix(clamp(roughnessFactor + kRough, 0.05, 1.0), 0.06, kGlass);`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        metalnessFactor = mix(metalnessFactor, 0.55, kGlass);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += kGlow;`);
  };
  const cells = createHouseCells({ houses: true });
  function* steps(sector) {
    if (!sector.buildings.nv) return null;
    const mesh = new THREE.Mesh(cardOnly(yield* geometrySteps(sector, hg)), mat);
    mesh.position.set(sector.x0 + MID, 0, sector.z0 + MID);
    mesh.scale.setScalar(1 / SC);
    mesh.updateMatrix();
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    mesh.name = 'hml houses'; mesh.userData.ahead = true;      // (up to 2 MB: sent before it is let in, src/warm.js)
    return cells.kept(mesh, mesh, sector);
  }
  const build = (sector) => jobs.run(steps(sector));
  build.steps = steps;
  build.material = mat;
  build.nearer = cells.nearer;      // (asked every frame: the squares near the car as their cells)
  return build;
}
