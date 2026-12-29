import { pastel, softHex } from './pastel.js';
import * as THREE from 'three';
import { createRealTrees, TIER_NEAR, IMPOSTORS, IMP_LEAFY, DISSOLVE_OUT } from './realtrees.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { overSquares } from './oversquares.js';
import { jobs } from '../jobs.js';
import { cardOnly } from './cardonly.js';
import { upNormals } from './slim.js';
import { fadeInto } from '../reflect.js';
import { CITY, TALLINN, RAPLA, RICH_LOOK, RICH_TOWN, NEW_TREES, NORTH } from '../city.js';
import { parts } from '../cities/parts.js';
import { lapBeside } from './tln/lapnear.js';
import { treeBags } from './tln/treebags.js';
import { trimTree } from './tln/treetrim.js';
import { ringIndex } from './ringindex.js';
import { copies } from './packcopies.js';
import { keepOrder, dropOrder, orderTrees, nearFirst } from '../trees/hull.js';
import { nearby } from '../still.js';
import { hollowIn, doorsOf, cutPlain, ROOM } from './tartu/hollow.js';

// ---------------------------------------------------------------- buildings
// The bake gives walls, roofs and one base height per building, but no building ids. Triangles that share
// a base height are one building, which is enough to measure it and pick a facade style for it:
//   0 detached house (boards or plaster)   1 apartment block (panels or brick)   2 shop, hall or shed (cladding)
// Real wall colours come from public/data/walls.json (tools/realism/colours.py): per sector a list of
// base, x, z, colour for each building. Two buildings that share a base height by chance are told apart by it.
// buildings Martin pointed out as red brick (a point inside each, game x, z)
const BRICK = [
  [1314, 2187],        // Kroonuaia / Emajõe corner
  [1458, 3075],        // Vallikraavi 4, the red brick house with the statue
];

// Tallinn's Old Town and Toompea (src/world/tln/centre.js sets the test, game x, z): their houses get style 3, the
// medieval town house (plaster in the Old Town's colours, small deep windows with white frames, a limestone plinth,
// clay tile roofs) and their churches, towers and halls (eaves 14 m up or more) style 3.4, limestone
let oldTown = null;
export function setOldTown(test) { oldTown = test; }
// landmarks in their own colours: [{ x, z, style, rgb, roof }] (game x, z inside the building; style as above, 3.6 for
// whitewashed stone; rgb and roof as 0xrrggbb), src/world/tln/centre.js
let looks = [];
export function setTownLooks(list) { looks = list; }
// what a town's houses are built of (src/world/tln/centre.js: grid(sx, sz) -> a square's points, find(grid, x0, x1, z0,
// z1) -> [x, z, kind, rgb] of the house in that box): kind 1 wood (style 0.3), 2 industrial limestone (3.25), 3
// brick (1.3), 4 glass, 0 only a colour; rgb its wall colour where OpenStreetMap has one (-1 not), used where no photo did
let facades = null;
export function setFacades(grid, find) { facades = { grid, find }; }

// what three.js makes of each of the 256 steps of a colour channel
const LIN = Float64Array.from({ length: 256 }, (_, v) => new THREE.Color().setRGB(v / 255, 0, 0, THREE.SRGBColorSpace).r);
// (in steps: a square of the centre is 60 to 100 thousand corners, 20 ms on a fast processor and 100 on an
// old one. The loops are plain functions over a range: inside a generator the browser runs them at half speed.)
// The posts under carports and canopies (the bake's roofed areas, tools/bake/buildings.py) stand on the roofed
// area's own lowest point, a metre or more above the ground under most of them (29 Nov: Tallinn's porch canopies on
// posts that stop halfway down). Their feet go down to the terrain here; a post whose canopy is so high that it hangs
// off a house's upper floor or roof is left out.
const POST_SINK = 0.3, POST_TALL = 7.5;
function groundIn(sector, hg, x, z) {
  const H = sector.H, n = hg.n;
  let fx = Math.min(Math.max(x / hg.res, 0), n - 1.001), fz = Math.min(Math.max(z / hg.res, 0), n - 1.001);
  const c = Math.floor(fx), r = Math.floor(fz), k = r * n + c;
  fx -= c; fz -= r;
  return ((H[k] * (1 - fx) + H[k + 1] * fx) * (1 - fz) + (H[k + n] * (1 - fx) + H[k + n + 1] * fx) * fz) * hg.scale + hg.offset;
}
function* buildingGeometrySteps(sector, walls, hg) {
  const { nv, buf, offset } = sector.buildings;
  const feet = !!(hg && sector.H);
  let o = offset;
  const pq = new Int16Array(buf.slice(o, o + nv * 6)); o += nv * 6;
  const nq = new Int8Array(buf, o, nv * 3); o += nv * 3;
  const cq = new Uint8Array(buf, o, nv * 3); o += nv * 3;
  const kind = new Uint8Array(buf, o, nv); o += nv;
  const base = new Int16Array(buf.slice(o, o + nv * 2));

  const known = new Map();          // base -> [{x, z, rgb, key}]
  const own = sector.vec && sector.vec.colours, whole = walls && walls.sectors[`${sector.sx}_${sector.sz}`];     // (own: a map square's, src/world/data.js sv files)
  const extra = (walls && walls.extra && walls.extra[`${sector.sx}_${sector.sz}`]) || {};     // hand-set houses: roof colour, reach
  let list = own || whole, off = 0;
  if (own && whole && whole.length) {
    // a square's own survey and the houses set by hand there (addHouseColours puts them in walls.sectors, with their
    // extras by place in that list): the hand-set entry wins over the survey's for its house (same base, within 30 m)
    const keep = [];
    for (let i = 0; i < own.length; i += 4) {
      let hand = false;
      for (let j = 0; j < whole.length && !hand; j += 4) hand = whole[j] === own[i] && Math.hypot(whole[j + 1] - own[i + 1], whole[j + 2] - own[i + 2]) < 300;
      if (!hand) keep.push(own[i], own[i + 1], own[i + 2], own[i + 3]);
    }
    off = keep.length / 4;
    list = keep.concat(whole);
  }
  if (list) {
    for (let i = 0; i < list.length; i += 4) {
      let a = known.get(list[i]);
      if (!a) known.set(list[i], (a = []));
      const ex = extra[i / 4 - off];
      // (a house given its colours by hand in Tallinn: in pastel, as the places' own paint, src/world/pastel.js)
      if (ex && pastel.city && i / 4 >= off) {
        const rgb = list[i + 3];
        a.push({ x: list[i + 1] * 0.1, z: list[i + 2] * 0.1, rgb: rgb - (rgb % 0x1000000) + softHex(rgb % 0x1000000), key: list[i] * 64 + a.length + 1, ...ex, ...(typeof ex.roof === 'number' ? { roof: softHex(ex.roof) } : {}) });
        continue;
      }
      a.push({ x: list[i + 1] * 0.1, z: list[i + 2] * 0.1, rgb: list[i + 3], key: list[i] * 64 + a.length + 1, ...extra[i / 4 - off] });
    }
  }

  const ways = doorsOf(sector.x0, sector.z0, 640), all = nv + (ways ? ROOM : 0);      // (doorways cut into its walls: tartu/hollow.js)
  const pos = new Float32Array(all * 3), nor = new Float32Array(all * 3), col = new Float32Array(all * 3);
  const aKind = new Float32Array(all), aBase = new Float32Array(all), aInfo = new Float32Array(all * 3);
  const gkey = new Float64Array(nv);
  const c = new THREE.Color();
  const groups = new Map();
  const gone = hollowIn(sector);        // (a place stands in for part of a house: tartu/hollow.js)
  const corners = (t0, t1) => { for (let t = t0; t < t1; t += 3) {
    // one building per triangle: the known building with this base whose centre is nearest
    let e = null;
    const a = known.get(base[t]);
    const shelter = cq[t * 3] === cq[t * 3 + 1] && (cq[t * 3] === 70 || cq[t * 3] === 60);     // carports and their posts
    if (a) {
      const tx = (pq[t * 3] + pq[t * 3 + 3] + pq[t * 3 + 6]) * 0.05 / 3, tz = (pq[t * 3 + 2] + pq[t * 3 + 5] + pq[t * 3 + 8]) * 0.05 / 3;
      let best = 1e18;
      for (const k of a) { if (shelter !== !!k.shelter) continue; const d = (k.x - tx) ** 2 + (k.z - tz) ** 2; if (d < best && !(k.reach && d > k.reach * k.reach)) { best = d; e = k; } }
    }
    const key = e ? e.key : base[t] * 64;
    let g = groups.get(key);
    if (!g) groups.set(key, (g = { b: base[t], x0: 1e9, x1: -1e9, z0: 1e9, z1: -1e9, top: -1e9, eaves: 1e9, real: e ? 1 : 0, plain: !!(e && e.plain), stone: !!(e && e.stone), fix: e && e.style !== undefined ? e.style : -1 }));
    // cut: part of a house is modelled by hand (the triangles whose middle the test picks, given their top, foot and kind: 1 the roof)
    const mx = sector.x0 + (pq[t * 3] + pq[t * 3 + 3] + pq[t * 3 + 6]) * 0.05 / 3, mz = sector.z0 + (pq[t * 3 + 2] + pq[t * 3 + 5] + pq[t * 3 + 8]) * 0.05 / 3;
    const cut = (gone !== null && gone(base[t], mx, mz)) || !!(e && e.cut && e.cut(mx, mz,
      Math.max(pq[t * 3 + 1], pq[t * 3 + 4], pq[t * 3 + 7]) * 0.01, Math.min(pq[t * 3 + 1], pq[t * 3 + 4], pq[t * 3 + 7]) * 0.01, kind[t]));
    // a post (one of its sides' triangles: two corners at its foot, one at its top or the other way round)
    const post = feet && kind[t] === 0 && cq[t * 3] === 60 && cq[t * 3 + 2] === 64;
    const pTop = post ? Math.max(pq[t * 3 + 1], pq[t * 3 + 4], pq[t * 3 + 7]) * 0.01 : 0;
    const pGround = post ? groundIn(sector, hg, (pq[t * 3] + pq[t * 3 + 3] + pq[t * 3 + 6]) * 0.05 / 3, (pq[t * 3 + 2] + pq[t * 3 + 5] + pq[t * 3 + 8]) * 0.05 / 3) : 0;
    const pGone = post && pTop - pGround > POST_TALL;
    for (let i = t; i < t + 3; i++) {
      const x = pq[i * 3] * 0.05, z = pq[i * 3 + 2] * 0.05;
      let y = pq[i * 3 + 1] * 0.01;
      if (post && y < pTop - 0.05 && y > pGround - POST_SINK) y = pGround - POST_SINK;                 // its foot onto the ground
      if (!(e && e.hide) && !cut && !pGone) { pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z; }       // a hidden house keeps no triangles
      nor[i * 3] = nq[i * 3] / 127; nor[i * 3 + 1] = nq[i * 3 + 1] / 127; nor[i * 3 + 2] = nq[i * 3 + 2] / 127;
      // (colours from a table of the 256 steps: converting each corner's colour was a third of this function)
      if (e && kind[i] === 1 && e.roof !== undefined) { col[i * 3] = LIN[(e.roof >> 16) & 255]; col[i * 3 + 1] = LIN[(e.roof >> 8) & 255]; col[i * 3 + 2] = LIN[e.roof & 255]; }
      else if (e && kind[i] !== 1) { col[i * 3] = LIN[(e.rgb >> 16) & 255]; col[i * 3 + 1] = LIN[(e.rgb >> 8) & 255]; col[i * 3 + 2] = LIN[e.rgb & 255]; }
      else { col[i * 3] = LIN[cq[i * 3]]; col[i * 3 + 1] = LIN[cq[i * 3 + 1]]; col[i * 3 + 2] = LIN[cq[i * 3 + 2]]; }
      aKind[i] = e && e.plain && kind[i] === 2 ? 0 : kind[i]; aBase[i] = base[i] * 0.01; gkey[i] = key;
      if (x < g.x0) g.x0 = x; if (x > g.x1) g.x1 = x;
      if (z < g.z0) g.z0 = z; if (z > g.z1) g.z1 = z;
      if (y > g.top) g.top = y;
      if (kind[i] === 1 && y < g.eaves) g.eaves = y;       // lowest roof point
    }
  } };
  if (jobs.late(3)) yield;
  const PART = 1500;
  for (let t = 0; t < nv; t += PART) { corners(t, Math.min(nv, t + PART)); if (jobs.late()) yield; }
  const fgrid = facades && facades.grid(sector.sx, sector.sz, sector.vec && sector.vec.facades);     // (a map square's own: src/world/data.js sv files)
  for (const g of groups.values()) {
    const b = g.b;
    g.brick = BRICK.some(([x, z]) => x - sector.x0 > g.x0 && x - sector.x0 < g.x1 && z - sector.z0 > g.z0 && z - sector.z0 < g.z1);     // vertices are sector-relative
    const h = g.top - b * 0.01, area = (g.x1 - g.x0) * (g.z1 - g.z0);
    g.eavesH = Math.min(h, g.eaves > 1e8 ? h : g.eaves - b * 0.01);
    g.style = (h >= 10.5 ? 1 : area > 420 ? 2 : 0) + g.real * 4;      // +4: the wall colour is the real one
    if (g.brick) g.style = 5;                                           // red brick with a real colour
    if (g.plain) g.style = 4;                                           // smooth render in its real colour, windows added by hand
    if (g.plain && g.stone) g.style = 7.25;                             // (or limestone courses in its real colour, no windows: Linnahall)
    if (oldTown && !g.plain && oldTown(sector.x0 + (g.x0 + g.x1) / 2, sector.z0 + (g.z0 + g.z1) / 2)) g.style = (h >= 24 && g.eavesH >= 12 ? 3.4 : 3) + g.real * 4;     // (24 m: the churches, towers and the town hall, not the tall 19th-century houses)
    if (TALLINN && h >= 45 && !g.plain && !(g.style >= 3 && g.style < 4) && !(g.style >= 7)) {
      g.style = 2.3 + g.real * 4;                                       // (Tallinn's high-rises: glass)
      g.eavesH = h;                                                     // (glass the whole height, not only up to a podium's roof)
    }
    const F = fgrid && !g.plain && !(g.style >= 3 && g.style < 4) && facades.find(fgrid, sector.x0 + g.x0, sector.x0 + g.x1, sector.z0 + g.z0, sector.z0 + g.z1);
    if (F) {
      const [, , k, rgb] = F, area2 = (g.x1 - g.x0) * (g.z1 - g.z0);
      const real = rgb >= 0 && !g.real ? 1 : g.real;
      if (k === 1 && h >= 4 && h <= 14 && area2 < 900) g.style = 0.3 + real * 4;                  // (a tall one is not wood)
      else if (k === 2) g.style = 3.25 + real * 4;
      else if (k === 3) g.style = 1.3 + real * 4;                                                // (brick laid in the photo's colour: Mustamäe's is white)
      else if (k === 4 && h >= 8) { g.style = 2.3 + real * 4; g.eavesH = h; }
      // (a kind that does not fit the house keeps only the colour)
      if (rgb >= 0 && !g.real) { g.look = { rgb }; if (g.style < 4) g.style += 4; }
    }
    for (const L of looks) {
      if (L.x - sector.x0 > g.x0 && L.x - sector.x0 < g.x1 && L.z - sector.z0 > g.z0 && L.z - sector.z0 < g.z1) { g.look = L; g.style = L.style + 4; break; }
    }
    if (g.fix >= 0) g.style = g.fix + 4;                                // (a look set by hand: style as above, the real colour; plain still means no windows)
    g.seed = g.plain ? 0 : Math.round(((Math.abs(Math.sin(b * 12.9898 + g.x0 * 78.233 + g.z0 * 37.719) * 43758.5453)) % 1) * 1023) / 1023;
  }
  const brick = new THREE.Color().setRGB(0.55, 0.25, 0.18, THREE.SRGBColorSpace);
  const styles = (i0, i1) => { for (let i = i0; i < i1; i++) {
    const g = groups.get(gkey[i]);
    if (g.brick && kind[i] !== 1) { col[i * 3] = brick.r; col[i * 3 + 1] = brick.g; col[i * 3 + 2] = brick.b; }
    const L = g.look;
    // a spire or a tower's cone (the Old Town's: Oleviste, Niguliste, Pikk Hermann, the gate towers) comes in the 3D
    // houses as walls that lean in: drawn as roof, in the landmark's roof colour or copper (stone) or tiles (houses)
    const st = g.style % 4;
    const spire = kind[i] !== 1 && st > 2.9 && st < 3.8 && nq[i * 3 + 1] > 6;
    if (spire) aKind[i] = 1;
    const hex = spire ? (L && L.roof !== undefined ? L.roof : st > 3.2 ? 0x3e4a44 : 0x8a4430) : L && (kind[i] === 1 ? L.roof : L.rgb);
    if (hex !== undefined && hex !== null && (L || spire)) { col[i * 3] = LIN[(hex >> 16) & 255]; col[i * 3 + 1] = LIN[(hex >> 8) & 255]; col[i * 3 + 2] = LIN[hex & 255]; }
    aInfo[i * 3] = g.eavesH; aInfo[i * 3 + 1] = g.style; aInfo[i * 3 + 2] = g.seed;
  } };
  if (jobs.late()) yield;
  for (let i = 0; i < nv; i += PART * 2) { styles(i, Math.min(nv, i + PART * 2)); if (jobs.late()) yield; }
  if (ways) cutPlain(ways, pos, nor, aKind, nv, sector.x0, sector.z0, (from, to) => {
    for (const a of [nor, col, aInfo]) a.copyWithin(to * 3, from * 3, from * 3 + 3);
    aKind[to] = aKind[from]; aBase[to] = aBase[from];
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setAttribute('aKind', new THREE.BufferAttribute(aKind, 1));
  geo.setAttribute('aBase', new THREE.BufferAttribute(aBase, 1));
  geo.setAttribute('aInfo', new THREE.BufferAttribute(aInfo, 3));
  return geo;
}

// Returns build(sector) -> mesh of that sector's buildings (or null).
// hg: the terrain's height grid as meta.json gives it ({ n, res, scale, offset }), for the posts' feet
export function createBuildings(walls, hg) {
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0.0 });
  mat.onBeforeCompile = (sh) => {
    fadeInto(sh);           // (the windows mirror the place: the fade between the mirror's rounds, src/reflect.js)
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute float aKind; attribute float aBase; attribute vec3 aInfo;
        varying float vKind; varying float vBase; varying vec3 vInfo; varying vec3 vWP; varying vec3 vWN;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vKind = aKind; vBase = aBase; vInfo = aInfo; vWP = position; vWN = normal;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying float vKind; varying float vBase; varying vec3 vInfo; varying vec3 vWP; varying vec3 vWN;
        float bHash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
        // 1 inside [a, b], with edges softened by e
        float bBox(float x, float a, float b, float e) { return smoothstep(a - e, a + e, x) * (1.0 - smoothstep(b - e, b + e, x)); }
        // thin dark line every "period", fading out before it turns into noise in the distance
        float bLine(float x, float period, float width) {
          float w = fwidth(x) / period, f = abs(fract(x / period) - 0.5);
          return (1.0 - smoothstep(width, width + w * 1.5 + 0.01, 0.5 - f)) * (1.0 - smoothstep(0.15, 0.45, w));
        }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float kWin = 0.0; float kLit = 0.0; float kRough = 0.0; float kGlass = 0.0;
        vec3 wn = normalize(vWN);
        float h = vWP.y - vBase;
        float real = step(3.5, vInfo.y);
        float seed = vInfo.z, style = vInfo.y - 4.0 * real, eaves = max(vInfo.x, 2.4);
        float sq = floor(seed * 1023.0 + 0.5);      // exact per building, safe to hash
        if (vKind > 0.5 && vKind < 1.5) {
          // ---- roof: seams or tiles running down the slope, plain felt when flat
          if (wn.y < 0.985) {
            vec2 across = normalize(vec2(-wn.z, wn.x) + vec2(1e-5));
            float old = step(2.9, style) * step(style, 3.2);           // (an Old Town house: clay tiles)
            float tile = max(step(0.5, seed), old);
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.42, 0.13, 0.07) * (0.85 + 0.3 * seed), old * 0.55);
            float seam = bLine(dot(vWP.xz, across), mix(0.48, 0.24, tile), 0.06);
            float rows = bLine(vWP.y / max(1.0 - wn.y * wn.y, 0.05), 0.34, 0.07) * tile;
            diffuseColor.rgb *= 1.0 - 0.28 * max(seam, rows);
            kRough = mix(-0.35, 0.0, tile);
          }
          diffuseColor.rgb *= 0.9 + 0.2 * bHash(floor(vWP.xz * 0.7) + mod(sq, 13.0));
        } else if (abs(wn.y) < 0.35) {
          vec2 tg = normalize(vec2(-wn.z, wn.x) + vec2(1e-5));
          float u = dot(vWP.xz, tg);
          vec3 wall = diffuseColor.rgb;
          // wall material
          if (style > 3.2) {
            // limestone: courses of grey-beige blocks, each a little different, weathered darker low down
            // (rubble laid in rough courses: each course its own height, each stone its own length and shade)
            float row = floor(h / 0.36);
            float rh = 0.75 + 0.5 * bHash(vec2(row, mod(sq, 5.0)));
            float r2 = floor(h / (0.36 * rh));
            float sl = 0.45 + 0.5 * bHash(vec2(r2, 3.0));
            float blk = floor((u + r2 * 0.61) / sl);
            float n = bHash(vec2(blk, r2) + mod(sq, 7.0));
            vec3 stone = mix(vec3(0.55, 0.55, 0.52), vec3(0.66, 0.63, 0.55), n) * (0.9 + 0.12 * bHash(floor(vec2(u, h) * 3.0)));
            float white = step(3.5, style);                         // (3.6: whitewashed, the stones only just showing)
            wall = mix(stone, wall * 1.05, real * mix(0.25, 0.92, white));
            wall *= 1.0 - mix(0.13, 0.04, white) * max(bLine(h, 0.36 * rh, 0.05), bLine(u + r2 * 0.61, sl, 0.04));
            wall *= 0.86 + 0.14 * smoothstep(0.0, 6.0, h);
          } else if (style > 2.5) {
            // plaster in the Old Town's colours (the real one where Mapillary saw it), patchy with age
            float pick = floor(seed * 8.0);
            vec3 pal = pick < 1.0 ? vec3(0.86, 0.72, 0.46) : pick < 2.0 ? vec3(0.9, 0.86, 0.74) : pick < 3.0 ? vec3(0.86, 0.62, 0.52)
              : pick < 4.0 ? vec3(0.72, 0.78, 0.62) : pick < 5.0 ? vec3(0.7, 0.77, 0.82) : pick < 6.0 ? vec3(0.92, 0.9, 0.85)
              : pick < 7.0 ? vec3(0.93, 0.8, 0.46) : vec3(0.78, 0.55, 0.42);
            wall = mix(pal, wall, real * 0.85);
            wall *= 0.93 + 0.1 * bHash(floor(vec2(u, h) * 1.3) + mod(sq, 11.0)) - 0.05 * bHash(floor(vec2(u, h) * 0.4));
          } else if (style > 2.2) {
            // a glass tower (Tallinn's high-rises): dark blue-green glass, tinted by the real colour where it is known
            // (each its own tint: blue, green or bronze)
            vec3 tint = seed < 0.4 ? vec3(0.13, 0.19, 0.26) : seed < 0.7 ? vec3(0.14, 0.22, 0.21) : vec3(0.22, 0.19, 0.16);
            wall = mix(tint, wall, 0.3 * real);
            kRough = -0.35;
          } else if (style < 0.5) {
            // houses: pastel paint over boards, or plaster
            float woodS = step(0.2, style);                   // (0.3: a wooden town house, Kalamaja's and Kadriorg's)
            vec3 tint = 0.5 + 0.5 * cos(6.2831 * (seed * 3.0 + vec3(0.0, 0.33, 0.67)));
            wall = mix(wall, mix(wall, tint, 0.55) * vec3(1.0, 0.94, 0.9), step(0.35, seed) * 0.6 * (1.0 - real) * (1.0 - woodS));
            // (their paints in the street photos: ochre, pale yellow, sage, grey-blue, salmon, cream, ox red, brown)
            float wp = floor(seed * 8.0);
            vec3 wpal = wp < 1.0 ? vec3(0.84, 0.66, 0.36) : wp < 2.0 ? vec3(0.9, 0.82, 0.56) : wp < 3.0 ? vec3(0.64, 0.72, 0.56)
              : wp < 4.0 ? vec3(0.6, 0.68, 0.74) : wp < 5.0 ? vec3(0.84, 0.6, 0.5) : wp < 6.0 ? vec3(0.9, 0.88, 0.8)
              : wp < 7.0 ? vec3(0.86, 0.72, 0.4) : vec3(0.52, 0.36, 0.26);
            wall = mix(wall, wpal, woodS * (1.0 - real * 0.8));
            float boards = woodS > 0.5 ? (seed < 0.75 ? bLine(h, 0.13, 0.08) : bLine(u, 0.14, 0.07))
              : seed > 0.7 ? bLine(u, 0.16, 0.05) : seed > 0.35 ? bLine(h, 0.15, 0.06) : 0.0;
            wall *= 1.0 - mix(0.22, 0.3, woodS) * boards;
            // a band of boards between the storeys, and the tall ones on a ground floor of plastered stone
            wall = mix(wall, vec3(0.92, 0.9, 0.85), woodS * bBox(fract((h - 0.45) / 2.8), 0.93, 0.99, 0.01) * step(1.5, h) * step(h, eaves - 0.5) * 0.8);
            wall = mix(wall, mix(vec3(0.74, 0.71, 0.64), wall, 0.25) * (0.94 + 0.08 * bHash(floor(vec2(u, h) * 2.0))), woodS * step(9.0, eaves) * (1.0 - step(3.1, h)));
          } else if (style < 0.7) {
            // 0.6: white sandwich panels (the Audru pit garages, Martin 9 Dec 2026: "add some texture to the white walls"):
            // a joint every metre up and every six along, each panel its own faint shade, rain streaks down from the
            // eaves and a grey wash of road dirt up from the ground
            float pr = floor(h / 1.0), pc = floor(u / 6.0);
            wall *= 1.0 - 0.13 * max(bLine(h, 1.0, 0.012), bLine(u, 6.0, 0.006));
            wall *= 0.965 + 0.05 * bHash(vec2(pc, pr) + mod(sq, 19.0));
            float streak = bHash(vec2(floor(u * 2.3), mod(sq, 7.0)));
            float run = smoothstep(eaves - 0.2 - (0.6 + 2.2 * streak), eaves - 0.25, h) * step(h, eaves);
            wall *= 1.0 - 0.1 * run * step(0.55, streak) * (0.6 + 0.4 * bHash(vec2(floor(u * 9.0), floor(h * 3.0))));
            wall = mix(wall, wall * vec3(0.82, 0.81, 0.8), (1.0 - smoothstep(0.1, 1.1, h)) * (0.55 + 0.45 * bHash(vec2(floor(u * 1.7), 3.0))));
          } else if (style < 1.5) {
            // a real colour decides between brick and panels: brick is clearly red-brown
            float bricky = style > 1.2 ? 1.0 : real > 0.5 ? step(0.05, wall.r - wall.b) * step(wall.g, wall.r * 0.8) * step(wall.r, 0.45) : step(0.55, seed);
            if (bricky > 0.5) {
              // brick
              float row = floor(h / 0.085);
              float mortar = max(bLine(h, 0.085, 0.08), bLine(u + mod(row, 2.0) * 0.13, 0.26, 0.04));
              vec3 brick = mix(vec3(0.42, 0.2, 0.15), wall, real);
              wall = mix(wall, brick * (0.85 + 0.3 * bHash(vec2(floor((u + mod(row, 2.0) * 0.13) / 0.26), row))), 0.75);
              wall = mix(wall, vec3(0.62, 0.58, 0.55), mortar * mix(0.6, 0.35, real));
            } else {
              // concrete panels
              wall *= 1.0 - 0.3 * max(bLine(u, 3.0, 0.012), bLine(h, 2.8, 0.012));
              wall *= 0.93 + 0.1 * bHash(vec2(floor(u / 3.0), floor(h / 2.8)) + mod(sq, 29.0));
            }
          } else {
            // halls and shops: ribbed metal cladding with a coloured band under the eaves
            wall *= 1.0 - 0.16 * bLine(u, 0.3, 0.1);
            vec3 band = 0.5 + 0.5 * cos(6.2831 * (seed * 5.0 + vec3(0.1, 0.45, 0.8)));
            wall = mix(wall, band * 0.8, step(eaves - 0.9, h) * step(h, eaves - 0.15) * step(0.4, seed) * 0.8);
            kRough = -0.3;
          }
          // plinth, grime at the ground, shade under the eaves
          float oldT = step(2.5, style);
          wall = mix(wall, mix(vec3(0.3, 0.29, 0.3), vec3(0.58, 0.56, 0.5), oldT), (1.0 - smoothstep(mix(0.42, 0.72, oldT), mix(0.46, 0.76, oldT), h)) * 0.75);
          // a cornice under the eaves of an Old Town house
          wall = mix(wall, vec3(0.9, 0.88, 0.82), oldT * step(style, 3.2) * bBox(h, eaves - 0.55, eaves - 0.2, 0.02) * 0.7);
          wall *= 0.8 + 0.2 * smoothstep(0.0, 1.6, h);
          wall *= 0.86 + 0.14 * (1.0 - smoothstep(eaves - 0.5, eaves - 0.05, h) * step(h, eaves));
          diffuseColor.rgb = wall;

          if (vKind > 1.5) {
            // ---- windows and doors on a grid that follows the storeys
            float old = step(2.5, style), stoneW = step(3.2, style);
            float tower = step(2.2, style) * (1.0 - old);
            kGlass = tower;
            // (a tower's panes mirror as sharply as a window does: rough 0.2 before, a blur of the sky; Martin, 17 Dec 2026,
            // of Tallinn's centre: "make all the tall glassy bulding glass")
            float woodW = step(0.2, style) * step(style, 0.5);
            vec2 size = style > 3.3 ? vec2(4.5, 5.0) : style > 3.2 ? vec2(2.3, 3.2) : style > 2.5 ? vec2(2.2 + 0.5 * seed, 3.1) : style > 2.2 ? vec2(1.5, 3.6) : style < 0.5 ? vec2(2.5, 2.8) : style < 1.5 ? vec2(3.0, 2.8) : vec2(4.2, 3.6);
            vec2 cell = vec2(floor(u / size.x), floor((h - 0.45) / size.y));
            vec2 f = vec2(fract(u / size.x), fract((h - 0.45) / size.y)) * size;      // metres inside the cell
            float rnd = bHash(cell + mod(sq, 61.0));
            vec2 e = vec2(fwidth(u), fwidth(h)) + 0.004;
            vec2 wc = vec2(size.x * 0.5, style > 3.3 ? 2.6 : style > 3.2 ? 1.75 : style > 2.5 ? 1.75 : style > 2.2 ? 1.8 : style < 1.5 ? 1.6 : 1.9);                   // window centre
            vec2 wh = style > 3.3 ? vec2(0.22, 1.1) : style > 3.2 ? vec2(0.46, 0.62) : style > 2.5 ? vec2(0.42, 0.68) : style > 2.2 ? vec2(0.66, 1.3) : style < 0.5 ? mix(vec2(0.55, 0.65), vec2(0.5, 0.78), woodW) : style < 1.5 ? vec2(0.85, 0.7) : vec2(1.75, 0.75);
            float have = style > 3.3 ? step(0.55, rnd) : style > 3.2 ? step(0.05, rnd) : style > 2.5 ? step(0.08, rnd) : style > 2.2 ? 1.0 : style < 0.5 ? step(mix(0.3, 0.1, woodW), rnd) : style < 1.5 ? step(0.06, rnd) : step(0.45, rnd);
            float inWall = step(0.45, h) * step(h + 0.25, floor((eaves - 0.45) / size.y + 0.35) * size.y + 0.45);
            have *= inWall;
            float door = step(cell.y, 0.5) * step(0.5, cell.y + 1.0) * step(0.88, rnd) * inWall;
            // door: taller opening that starts at the plinth
            vec2 dc = vec2(size.x * 0.5, 1.05), dh = vec2(style > 1.5 && style < 2.5 ? 1.1 : 0.5, 1.05);
            door *= 1.0 - stoneW;
            vec2 c0 = mix(wc, dc, door), hs = mix(wh, dh, door);
            float tr = 0.07 + 0.06 * woodW;
            float frame = bBox(f.x, c0.x - hs.x - tr, c0.x + hs.x + tr, e.x) * bBox(f.y, c0.y - hs.y - tr, c0.y + hs.y + tr * 1.8, e.y);
            float glass = bBox(f.x, c0.x - hs.x, c0.x + hs.x, e.x) * bBox(f.y, c0.y - hs.y, c0.y + hs.y, e.y);
            float sill = bBox(f.x, c0.x - hs.x - 0.14, c0.x + hs.x + 0.14, e.x) * bBox(f.y, c0.y - hs.y - 0.13, c0.y - hs.y - 0.06, e.y) * (1.0 - door);
            // glazing bars
            float bars = max(1.0 - smoothstep(0.0, 0.025 + e.x, abs(f.x - c0.x)), (1.0 - smoothstep(0.0, 0.025 + e.y, abs(f.y - c0.y - hs.y * 0.35))) * max(step(style, 0.5), old));
            bars = max(bars, (1.0 - smoothstep(0.0, 0.022 + e.y, abs(f.y - c0.y + hs.y * 0.33))) * old * (1.0 - stoneW));
            frame *= have; glass *= have; sill *= have;
            vec3 frameCol = mix(mix(mix(mix(vec3(0.93, 0.92, 0.9), vec3(0.2, 0.19, 0.2), step(0.6, fract(seed * 7.3))), vec3(0.93, 0.92, 0.88), woodW), vec3(0.5, 0.54, 0.58), tower), mix(vec3(0.94, 0.93, 0.88), vec3(0.45, 0.47, 0.44), stoneW), old);
            vec3 doorCol = mix(0.35 + 0.3 * cos(6.2831 * (seed * 9.0 + vec3(0.0, 0.2, 0.5))), vec3(0.32, 0.2, 0.12) * (0.8 + 0.4 * rnd), old);     // (old doors: oak)
            diffuseColor.rgb = mix(diffuseColor.rgb, frameCol, max(frame, sill));
            float pane = glass * (1.0 - bars * (1.0 - door));
            float solidDoor = door * step(fract(rnd * 31.0), 0.6) * max(step(style, 1.5), old);
            diffuseColor.rgb = mix(diffuseColor.rgb, doorCol, glass * solidDoor);
            kWin = pane * (1.0 - solidDoor);
            // balconies on some columns of apartment blocks
            if (style > 0.5 && style < 1.5) {
              float col2 = bHash(vec2(cell.x, mod(sq, 17.0)));
              float rail = step(0.62, col2) * inWall * step(0.5, cell.y) * bBox(f.y, 0.25, 1.25, e.y) * bBox(f.x, 0.25, size.x - 0.25, e.x);
              vec3 railCol = mix(vec3(0.8, 0.8, 0.82), 0.5 + 0.5 * cos(6.2831 * (seed * 4.0 + vec3(0.0, 0.33, 0.67))), 0.45);
              diffuseColor.rgb = mix(diffuseColor.rgb, railCol * (0.9 - 0.25 * bLine(u, 0.12, 0.12)), rail);
              kWin *= 1.0 - rail;
            }
            float litRnd = bHash(cell * 1.7 + mod(sq, 23.0));
            kLit = step(mix(0.74, 0.82, tower), litRnd) * (1.0 - door);
            vec3 glassCol = mix(mix(vec3(0.04, 0.05, 0.09), vec3(0.10, 0.07, 0.16), f.y / size.y), mix(vec3(0.06, 0.1, 0.14), vec3(0.12, 0.16, 0.22), f.y / size.y), tower);
            // a hint of curtains and rooms in lit windows
            float curtain = step(0.5, bHash(cell + 5.0)) * (1.0 - bBox(f.x, c0.x - hs.x * 0.5, c0.x + hs.x * 0.5, 0.02));
            diffuseColor.rgb = mix(diffuseColor.rgb, glassCol, kWin);
            kLit *= 1.0 - 0.45 * curtain;
            vLitTint = mix(vec3(1.0, 0.62, 0.38), mix(vec3(1.0, 0.82, 0.55), vec3(0.55, 0.7, 1.0), step(0.93, litRnd)), step(0.84, litRnd));
          }
        }`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = mix(clamp(roughnessFactor + kRough, 0.05, 1.0), mix(0.06, 0.08, kGlass), kWin);`)
      .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
        metalnessFactor = mix(metalnessFactor, mix(0.85, 0.5, kGlass), kWin * (1.0 - kLit));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += kWin * kLit * vLitTint * 1.5;`);
    sh.fragmentShader = sh.fragmentShader.replace('float bHash(vec2 p)', 'vec3 vLitTint = vec3(1.0, 0.62, 0.38);\n        float bHash(vec2 p)');
  };
  // build.steps(sector): the same as a job's steps (`yield*` it); the sector's own data is only read
  function* steps(sector) {
    if (!sector.buildings.nv) return null;
    const mesh = new THREE.Mesh(cardOnly(yield* buildingGeometrySteps(sector, walls, hg)), mat);   // (its own copy let go once on the graphics card, phones: cardonly.js)
    mesh.position.set(sector.x0, 0, sector.z0);      // vertices are sector-relative
    mesh.updateMatrix();
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    return mesh;
  }
  const build = (sector) => jobs.run(steps(sector));
  build.steps = steps;
  build.material = mat;          // (for walls made elsewhere in the same look: src/world/tln/citywalls.js)
  return build;
}

// ---------------------------------------------------------------- trees
function paint(geo, hex) {
  const c = new THREE.Color(hex);
  const n = geo.attributes.position.count;
  const a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b; }
  geo.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return geo.index ? geo.toNonIndexed() : geo;
}

// Unit trees (height 1, crown diameter 1), one per species. Trees 0-3 are broadleaved, 4-5 conifers.
function treeGeometries(detail) {
  const trunk = (h, r, hex) => paint(new THREE.CylinderGeometry(r * 0.7, r, h, 5, 1, true).translate(0, h / 2, 0), hex);
  const blob = (r, sy, x, y, z, hex) => paint(new THREE.IcosahedronGeometry(r, detail).scale(1, sy, 1).translate(x, y, z), hex);
  const sides = detail ? 8 : 6;
  const cone = (r, h, y, hex) => paint(new THREE.ConeGeometry(r, h, sides, 1, true).translate(0, y, 0), hex);
  const out = [
    // 0 lime or maple: full round crown
    mergeGeometries([trunk(0.45, 0.05, 0x4a3528), blob(0.5, 0.62, 0, 0.67, 0, 0x4f8f3a), blob(0.34, 0.7, 0.12, 0.5, 0.08, 0x3f7a34)]),
    // 1 birch: white stem, light airy crown
    mergeGeometries([trunk(0.62, 0.03, 0xd9d6cf), blob(0.3, 1.05, 0, 0.68, 0, 0x7fae4a), blob(0.22, 0.9, -0.1, 0.5, 0.06, 0x8dba55)]),
    // 2 oak: low and wide, several lobes
    mergeGeometries([trunk(0.36, 0.07, 0x3d2c22), blob(0.36, 0.7, 0.16, 0.6, 0.05, 0x3f7434), blob(0.34, 0.72, -0.15, 0.62, -0.1, 0x47803a),
      blob(0.3, 0.75, 0.0, 0.76, 0.12, 0x4f8b3f)]),
    // 3 poplar: a tall column
    mergeGeometries([trunk(0.3, 0.045, 0x574636), blob(0.24, 1.7, 0, 0.6, 0, 0x4c8640)]),
    // 4 spruce: stacked cones to the ground
    mergeGeometries([trunk(0.3, 0.04, 0x4a3528), cone(0.5, 0.5, 0.43, 0x2c5f3a), cone(0.38, 0.42, 0.67, 0x2f6a3e), cone(0.24, 0.34, 0.83, 0x357444)]),
    // 5 pine: long bare reddish stem, flat crown at the top
    mergeGeometries([trunk(0.72, 0.04, 0x9a5a3c), blob(0.42, 0.45, 0, 0.82, 0, 0x2f6642), blob(0.26, 0.5, 0.14, 0.7, -0.05, 0x37714a)]),
    // 6 a spruce by the road (ROADSIDE): the stem bare below, the cones slimmer
    mergeGeometries([trunk(0.45, 0.04, 0x4a3528), cone(0.36, 0.38, 0.56, 0x2c5f3a), cone(0.3, 0.36, 0.72, 0x2f6a3e), cone(0.2, 0.3, 0.86, 0x357444)]),
  ];
  for (const g of out) g.computeVertexNormals();
  return out;
}

const ROADSIDE = 6;              // the spruce by the lap's road (Tallinn): see build() below and realtrees.js
// The woods round Rapla's kart track as a wood there is (Martin, 14 Dec 2026, with two pictures of a forest road: "you
// also mentioned better more realistic elements like trees"). The Land Board's single trees end south of the track
// (north of N 6542400, z under 600), so the bake made these up (tools/bake/synth_trees.py): crowns of 2.2 to 3.6 m on
// conifers of 14 to 24 m and 3.2 to 5.2 m on broadleaves, which squeezed every model to a narrow column and made two
// in five broadleaves a poplar. Here each gets the width its kind has for its height and the mix of an Estonian
// wood: pine and spruce half and half, and of the broadleaves seven in ten a birch, a quarter a full round crown
// (the lime's: an aspen or alder from the track), a few oaks. The record is changed in place, as Tallinn's trimmed
// trees are, so the leafy tree, its flat picture, its trunk and its depth in the wood agree; the stems come out as
// thick as such trees have them, because a model's stem widens with its crown. ?woods=0 (or ?rich=0) leaves them.
const WOODS = RAPLA && !(typeof location !== 'undefined' && /[?&](woods|rich)=0/.test(location.search));
function woodTree(rec, o, pick) {
  if (!WOODS || rec[o + 2] >= 600 || (rec[o + 5] | 0) >= 16) return -1;
  const h = rec[o + 3], r2 = Math.abs(Math.sin(rec[o] * 39.3468 + rec[o + 2] * 11.135) * 43758.5453) % 1;
  let type, wide;
  if ((rec[o + 5] | 0) === 1) { type = pick < 0.5 ? 5 : 4; wide = type === 5 ? 0.3 + 0.1 * r2 : 0.26 + 0.08 * r2; }
  else if (pick < 0.7) { type = 1; wide = 0.36 + 0.14 * r2; }
  else if (pick < 0.95) { type = NEW_TREES ? 3 : 0; wide = 0.48 + 0.16 * r2; }      // (an aspen where the page has one: src/trees/)
  else { type = 2; wide = 0.62 + 0.14 * r2; }
  rec[o + 4] = Math.max(rec[o + 4], Math.min(11, h * wide));
  rec[o + 5] = 16 + type;
  return type;
}
// species from what the lidar tells us: conifer or not, height, and how slim the crown is
function treeSpecies(type, h, crown, r) {
  // a tree whose species was settled before it was reshaped (tln/treetrim.js), or is written down in a city's own register
  // (Helsinki, tools/hel: 7 maple and chestnut, 8 rowan and the small street trees, 9 elm, alder and ash, drawn as the
  // lime and the birch until they have models of their own)
  if (type >= 16) { const k = type - 16; return k === 7 || k === 9 ? 0 : k === 8 ? 1 : k; }
  // (Tallinn: the conifers round Pirita, Kose and Kloostrimetsa are Scots pines, a spruce here and there: Martin's
  // Street View shots along the lap, 28 Nov 2026)
  if (type === 1) return TALLINN ? (h > 8 && r < 0.85 ? 5 : 4) : h > 13 && r < 0.45 ? 5 : 4;
  const slim = crown / h;
  if (slim < 0.3) return r < 0.4 ? 3 : 1;
  if (slim > 0.62 && h > 9) return 2;
  return r < 0.28 ? 1 : 0;
}

// How deep in a wood each tree stands (Martin, 30 Nov 2026, the Pirita lap's woods at full speed: "reduce the detail of
// the trees that are like 3 trees deep and going on from deeper and deeper to not painting at all"). A tree's depth is
// how many rows of trees stand between it and the nearest open ground it could be seen from: a road (paved or gravel),
// water, or open ground at the edge of the grid. Worked out on a grid of 4 m cells over the map square and 96 m round
// it: each cell costs the rows of trees its neighbourhood holds over its width, and the cheapest way in from open
// ground (a bucket queue) is each cell's depth. A field between the road and a wood costs nothing, so the wood's edge across it stays a front row; a map square next door not yet loaded counts as open.
// The tier from the depth: 0 the first three rows, drawn as before; 1 leafy only half as far; 2 a flat picture until
// the camera is quite near; 3 not drawn at all seen from the ground, past a few dozen metres (realtrees.js TIER_NEAR).
// Every tree is still drawn when the car comes near it (driving into a wood: no invisible trunks).
const DEPTH_CELL = 4, DEPTH_EDGE = 96, DEPTH_Q = 8;
const TIER_AT = [3.5, 5.5, 8.5];          // rows in front of a tree from which it is tier 1, 2, 3
// (the two loops of treeDepths that go over every cell: plain functions, or the first woods of a drive ran them
// unoptimized inside the generator, 21 ms in one frame of the old town in Pärnu, 22 Dec 2026)
function sumRound(cnt, sum, nc, B) {        // first along the rows, then down the columns
  for (let r = 0; r < nc; r++) {
    let acc = 0;
    for (let c = -B; c < nc; c++) {
      if (c + B < nc) acc += cnt[r * nc + c + B];
      if (c - B - 1 >= 0) acc -= cnt[r * nc + c - B - 1];
      if (c >= 0) sum[r * nc + c] = acc;
    }
  }
  for (let c = 0; c < nc; c++) {
    let acc = 0;
    for (let r = -B; r < nc; r++) {
      if (r + B < nc) acc += sum[(r + B) * nc + c];
      if (r - B - 1 >= 0) acc -= sum[(r - B - 1) * nc + c];
      if (r >= 0) cnt[r * nc + c] = acc;
    }
  }
}
// (from the k-th cell of its bucket on, 2,000 of them; gives back where it stopped)
function spreadFrom(d, k, MAX, buckets, dist, cost, nc) {
  const b = buckets[d], end = Math.min(b.length, k + 2000);
  for (; k < end; k++) {
    const i = b[k];
    if (dist[i] !== d) continue;
    const r = (i / nc) | 0, c = i - r * nc;
    for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
      if (!dr && !dc) continue;
      const rr = r + dr, cc = c + dc;
      if (rr < 0 || cc < 0 || rr >= nc || cc >= nc) continue;
      const j = rr * nc + cc, nd = d + (dr && dc ? Math.round(cost[j] * 1.414) : cost[j]);
      if (nd < dist[j] && nd <= MAX) { dist[j] = nd; buckets[nd].push(j); }
    }
  }
  return k;
}
// (what each cell costs to cross, and the open ground the ways start from: cells i0 to i1)
function crossings(i0, i1, nc, area, trees, open, cost, dist, from) {
  for (let i = i0; i < i1; i++) {
    cost[i] = Math.min(255, Math.round(DEPTH_CELL * Math.sqrt(trees[i] / area) * DEPTH_Q));
    const r = (i / nc) | 0, c = i - r * nc;
    const edge = r === 0 || c === 0 || r === nc - 1 || c === nc - 1;
    if (open[i] !== 0 || (edge && cost[i] === 0)) { dist[i] = 0; from.push(i); }
  }
}
export function* treeDepths(world, sector, n) {
  const tier = new Uint8Array(n);
  if (!world.openGround || n < 50) return tier;
  const x0 = sector.x0 - DEPTH_EDGE, z0 = sector.z0 - DEPTH_EDGE;
  const nc = Math.ceil((sector.x1 - sector.x0 + 2 * DEPTH_EDGE) / DEPTH_CELL), N = nc * nc;
  const open = new Uint8Array(N);
  for (let r = 0; r < nc; r += 16) { world.openGround(x0, z0, DEPTH_CELL, nc, open, r, Math.min(nc, r + 16)); if (jobs.late()) yield; }
  // how many trees stand round each cell (this square's and those round it that are loaded), as rows: in a wood of
  // one tree to every A square metres the rows are sqrt(A) apart, so crossing a cell is DEPTH_CELL / sqrt(A) of a
  // row. (Counting the crowns a way passes through was tried first: the cheapest way then weaves between crowns,
  // and a pine wood of one tree to 65 m2 read hardly a row deep 100 m in. A driver's look is a straight line, and
  // from the road mostly a slanting one.)
  const cnt = new Float32Array(N), sum = new Float32Array(N), x1 = x0 + nc * DEPTH_CELL, z1 = z0 + nc * DEPTH_CELL;
  world.treesIn(x0, z0, x1, z1, (s, i) => {
    const a = Math.floor((s.trees[i * 6] - x0) / DEPTH_CELL), b = Math.floor((s.trees[i * 6 + 2] - z0) / DEPTH_CELL);
    cnt[b * nc + a]++;
  });
  if (jobs.late()) yield;
  // over 5 x 5 cells (20 m square)
  const B = 2;
  sumRound(cnt, sum, nc, B);
  const AREA = (2 * B + 1) * (2 * B + 1) * DEPTH_CELL * DEPTH_CELL;
  if (jobs.late()) yield;
  // the cheapest way in from open ground, in 1/DEPTH_Q of a row; past the deepest tier nothing more is needed
  const MAX = Math.ceil(TIER_AT[2] * DEPTH_Q), cost = new Uint8Array(N), dist = new Uint8Array(N).fill(255);
  const buckets = [];
  for (let d = 0; d <= MAX; d++) buckets.push([]);
  for (let i = 0; i < N; i += 8192) { crossings(i, Math.min(N, i + 8192), nc, AREA, cnt, open, cost, dist, buckets[0]); if (jobs.late()) yield; }
  // (2,000 cells at a time in a plain function: a wood's edge is one bucket of 20 thousand, a step of up to 27 ms, 22 Dec 2026)
  for (let d = 0; d <= MAX; d++) {
    const b = buckets[d];
    for (let k = 0; k < b.length;) { k = spreadFrom(d, k, MAX, buckets, dist, cost, nc); if (jobs.late()) yield; }
    buckets[d] = null;
  }
  const rec = sector.trees;
  for (let i = 0; i < n; i++) {
    const a = Math.floor((rec[i * 6] - x0) / DEPTH_CELL), b = Math.floor((rec[i * 6 + 2] - z0) / DEPTH_CELL);
    const d = a >= 0 && a < nc && b >= 0 && b < nc ? dist[b * nc + a] / DEPTH_Q : 0;
    tier[i] = d >= TIER_AT[2] ? 3 : d >= TIER_AT[1] ? 2 : d >= TIER_AT[0] ? 1 : 0;
  }
  return tier;
}

// Realistic trees. Far off, a tree is a flat picture in its sector's mesh. The leafy trees close
// to the camera are drawn from one small pool per species, refilled as the camera moves, so only
// the few hundred trees that can be seen as such cost their full geometry.
let realTrees = null, pools = null;
let nearTrees = 150;            // m: the flat picture gives way to the leafy tree (the shaders switch at exactly this)
// the realistic tree kit for hand-placed greenery (null with ?trees=old or before createTrees)
export function realTreeKit() { return realTrees; }
export function updateTrees(time, cam) {
  if (!realTrees) return;
  realTrees.update(time);
  easeLeafy(time);
  if (pools && cam) pools.update(cam);
  if (cam) orderTrees(cam.x, cam.z);
}
// A device that struggles gets fewer leafy trees: returns false once there is nothing left to give.
// The distance where the flat picture gives way to the leafy tree, set by the graphics quality
// (src/quality.js): nearer is cheaper. Before the trees are built it only sets where they start.
let treeDistanceSet = false;
export function setTreeDistance(m) {
  treeDistanceSet = true;
  if (m === nearTrees) return;
  nearTrees = m;
  leafyNow();
}
// At speed the leafy trees come nearer still (src/speedcut.js; Martin, 30 Nov 2026: "from 120 km/h onwards it's all a
// blur anyway"): k of the distance above, never under 35 m (nor over the distance itself). Only the shaders' uniform
// and the pool's next fill change: nothing is built anew. Past the leafy distance the tree is its flat picture.
let speedK = 1, leafy = nearTrees;
export function setTreeSpeed(k) {
  if (k === speedK) return;
  speedK = k;
  leafyNow();
}
// The distance the shaders switch at slides to a new one at LEAFY_EASE m a second, it does not jump (Martin, 17 Dec
// 2026, with a recording of the Toomemägi lap: "the tree shades etc and trees changing is failry quick and I would say a
// bit too sudden steps"): at each step of the speed cut a whole ring of trees, 20 m deep, turned from leafy to far in one
// frame. Sliding, they turn one by one as the ring passes them (each over its own few metres, realtrees.js DISSOLVE).
// The pool holds the trees out to the farther of the two meanwhile. Nothing built; a uniform a frame while it slides.
const LEAFY_EASE = 14;
let leafyShown = -1, easeAt = NaN;
function leafyNow() {
  // (far trees from every side, realtrees.js IMPOSTORS: the leafy ones give way nearer)
  const top = realTrees && realTrees.imp ? Math.min(nearTrees, realTrees.leafy || IMP_LEAFY) : nearTrees;
  const m = Math.max(Math.min(top, 35), Math.round(top * speedK));
  if (m === leafy) return;
  leafy = m;
  if (leafyShown < 0) leafyShown = leafy;           // (the first: as it is, nothing to slide from)
  if (realTrees) realTrees.setLod(leafyShown);
  if (pools) pools.touch();
}
function easeLeafy(time) {
  const dt = easeAt === easeAt ? Math.min(0.1, Math.max(0, time - easeAt)) : 0;
  easeAt = time;
  if (leafyShown === leafy || leafyShown < 0) return;
  const step = LEAFY_EASE * dt;
  leafyShown = Math.abs(leafy - leafyShown) <= step ? leafy : leafyShown + Math.sign(leafy - leafyShown) * step;
  if (realTrees && !flatNow) realTrees.setLod(leafyShown);
}
// (how far the pool reaches: the farther of the distance shown and the one it goes to)
const leafyReach = () => Math.max(leafy, leafyShown);

// Every tree as its flat picture, or back as they were, for a small look at the scene inside a frame (the car's
// reflections, src/reflect.js: the leafy trees are most of a wood's triangles, and that look is a few hundred pixels a
// side). Only the shaders' distance and the pool's being drawn change: nothing is built, the pool is not filled anew.
let flatNow = false;
export function treesFlat(on) {
  flatNow = on;
  if (realTrees) realTrees.setLod(on ? 0 : leafyShown);
  if (pools) pools.group.visible = !on;
}

// The pool of a species is in pieces by where its trees stand round the camera, the eight ways of the compass (14 Dec
// 2026, Rapla, a frame's parts timed: one piece a species held every leafy tree within 160 m all round, so the frame
// drew those behind the camera as well, and the sun's shadow pass drew every one of them into the shadow, 250
// thousand of a frame's triangles, though its box is 70 m to each side of the sun's line through the car).
// - Each piece has the ball that holds its trees, so three.js leaves out the pieces the camera does not face.
// - The pieces cast no shadows. A species' trees that can stand in the shadow's box are written once more into ONE
//   piece of its own that casts for them (`treeShadowBox`, told by main.js where the box stands): it holds no tree in the
//   frame itself (count 0, nothing drawn) and its trees in the shadow pass alone, so that pass draws a piece a species,
//   as it did, and not one for each way.
// The same trees are drawn where they are seen and shade what they shaded.
const WAYS = 8, SHADE_MARGIN = 16;
// The piece that casts casts from the tree's flat picture (Martin's Mac in fullscreen at Rapla, 15 Dec 2026: the leafy
// trees' shadows were 130 thousand of a frame's triangles, to a shadow whose texels are 7 cm): the flat tree's sheets,
// cut by the picture's cover, the same matrices. On the rich look's pages (Rapla, Audru's trial); `?treeshade=leafy`
// the leafy trees' own.
const FLAT_SHADE = (RICH_LOOK || RICH_TOWN) && !/[?&]treeshade=leafy/.test(typeof location === 'undefined' ? '' : location.search);
// The trees that cast are every tree of a species in the shadow's box, not only the leafy pool's (Martin, 17 Dec 2026,
// a second recording of the Toomemägi lap: "still a bit sudden in places"): the pool holds a tree deep in a wood only
// within 18 to 25 m (TIER_NEAR) and the rest within the leafy distance, which the speed cut pulls in to 50 m, while the
// box reaches 70 m to the side and further along the sun's way, so a tree's shadow on the road or a wall ahead came in
// whole at a fill, 20 to 50 m off. Cast from the box, a tree's shadow is there from the box's edge, where the shadow
// fades in (main.js, `?shadowedge=0`). Only where the casters are flat pictures (FLAT_SHADE): a few triangles a tree,
// drawn into the kept shadow (src/shadowcache.js) when its box moves. `?boxcast=0` the pool's trees.
// They are gathered when the box has stepped (src/sunbox.js) or a map square's trees came or went, not with the leafy trees every
// 6 or 10 m: each of those fills had the kept shadow drawn again (26 Dec 2026, driving round Helsinki).
const BOX_CAST = !/[?&]boxcast=0/.test(typeof location === 'undefined' ? '' : location.search);
let shadeBox = null;            // { x, z, offset, half, no }: where the sun's line through the box's middle meets the ground, the sun from there, half the box's width, which place this is
export function treeShadowBox(at, offset, half = 70) {
  const b = shadeBox || (shadeBox = { x: NaN, z: NaN, offset, half, up: 0, no: 0 });
  if (b.x !== at.x || b.z !== at.z || b.offset !== offset || b.up !== offset.y || b.half !== half) { b.x = at.x; b.z = at.z; b.offset = offset; b.up = offset.y; b.half = half; b.no++; }
  if (pools) pools.cast();
}
function shadowOnlyNear() { this.count = this.userData.shade; }
function shadowDone() { this.count = 0; }
// What a fill sends to the graphics card (Martin's Mac in fullscreen at Rapla, 15 Dec 2026: stutter that neither the
// page's clock nor the card's timer saw, with the card at 11 ms of 16.7; counted over two drawn laps here, the second
// lap sent nothing new and 14 MB of these pieces' places, a dozen buffers written whole every 6 m, each one a buffer
// the card had drawn from in the frame before). Only the trees filled go, into buffers marked as changing, and a
// piece whose trees are those it had at the last fill sends nothing. ?treesend=0 the old way.
const SEND_LESS = !/[?&]treesend=0/.test(typeof location === 'undefined' ? '' : location.search);
function sendFilled(im, n, key) {
  if (!SEND_LESS) { im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true; return; }
  if (im.userData.key === key) return;
  im.userData.key = key;
  im.instanceMatrix.clearUpdateRanges(); im.instanceMatrix.addUpdateRange(0, n * 16); im.instanceMatrix.needsUpdate = true;
  im.instanceColor.clearUpdateRanges(); im.instanceColor.addUpdateRange(0, n * 3); im.instanceColor.needsUpdate = true;
}
// (casts: by a kind's number, the sheet it throws its shade with as the sun sees it, src/trees/shade.js; else its flat picture's)
function treePools(real, world, opts, casts) {
  const group = new THREE.Group();
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  // (phones: leafy trees only right round the car and no shadows of them: one piece a species, as it was)
  const BINS = opts.treeShadows ? WAYS : 1;
  const pool = {};                     // species -> its pieces, and after them (at BINS) the piece that casts its shadows
  const make = (type, b, cap) => {
    const sp = real[type], old = pool[type][b], shade = b === BINS, sheet = casts?.[type] || sp;
    if (old) { group.remove(old); old.dispose(); }
    const flat = shade && FLAT_SHADE && sheet.far;
    const im = new THREE.InstancedMesh(flat ? sheet.far : sp.near, flat ? sheet.farMat : sp.nearMat, cap);
    im.count = 0;
    im.castShadow = BINS > 1 ? shade : opts.treeShadows;
    im.frustumCulled = !shade;       // (one piece a kind too: its ball is made at each fill, and of a kind with a few trees near the car all may stand behind it)
    im.boundingSphere = new THREE.Sphere();
    im.matrixAutoUpdate = false;
    im.setColorAt(0, col.setRGB(1, 1, 1));
    // (a piece's places are written again as the car goes, a few times a second: buffers the card is told will
    // change, of which only the trees filled are sent, and none when a fill finds the trees it had; see `sendFilled`)
    if (SEND_LESS) { im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    im.userData.key = NaN;
    im.userData.shade = 0;
    im.userData.flat = !!flat;
    // (the picture's smaller copies, which the shadow reads, average its boughs with the air between them: cut lower,
    // so the sheet's shadow is as full as the leafy crown's was)
    if (flat) im.customDepthMaterial = sheet.farDepth ||= new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: sheet.farMat.map, alphaTest: 0.1, side: THREE.DoubleSide });
    if (shade) { im.onBeforeShadow = shadowOnlyNear; im.onAfterShadow = shadowDone; im.name = 'tree shadows'; im.userData.shadowStill = true; }
    // (how far the model reaches for a tree of height 1 and width 1: up, and out from its stem, with the wind's sway)
    if (!sp.near.boundingBox) sp.near.computeBoundingBox();
    const bb = sp.near.boundingBox;
    im.userData.tall = Math.max(1, bb.max.y) + 0.05;
    im.userData.wide = Math.max(Math.abs(bb.min.x), Math.abs(bb.max.x), Math.abs(bb.min.z), Math.abs(bb.max.z)) + 0.1;
    im.visible = false;
    group.add(im);
    return (pool[type][b] = im);
  };
  // (every piece is made here, nobody driving, with room for a wood's trees one way, 128 of them at 76 bytes each: a
  // piece grows when its trees outgrow it, as the one pool did, but a piece that grows is a new piece in a drawing,
  // and pieces of 24 grew nine times on Rapla's first lap and once on its second, tools/pirita-audit.cjs)
  for (const type in real) if (real[type].near) {
    pool[type] = new Array(BINS).fill(null);
    for (let b = 0; b < BINS; b++) make(type, b, BINS === 1 ? 256 : 128);
    if (BINS > 1) make(type, BINS, 256);
  }
  let lx = Infinity, lz = Infinity, dirty = true, castStale = true, castNo = -1;
  const found = {}, boxFound = {};
  // (the shadow's box on the map: 70 m to each side of the sun's line through its middle, and along that line as
  // far as the box's low and high sides meet the ground, further for a tall tree towards the sun; `up`: for ground
  // that stands higher or lower than the box's middle does)
  function shadeArea() {
    if (BINS === 1 || !shadeBox) return null;
    const o = shadeBox.offset, hor = Math.hypot(o.x, o.z), len = Math.hypot(hor, o.y);
    return hor > 1 && o.y > 1 ? { x: shadeBox.x, z: shadeBox.z, ax: o.x / hor, az: o.z / hor, half: shadeBox.half, reach: shadeBox.half * len / o.y + 12 * hor / o.y, cot: hor / o.y, up: 12 } : null;
  }
  // The trees that cast, straight from the shadow's box and not from the leafy pool: see BOX_CAST
  function fillCasters(SB) {
    const spare = 2;
    for (const type in pool) (boxFound[type] ||= []).length = 0;
    const wideR = SB.half + 30 + spare, longR = SB.reach + (45 + SB.up) * SB.cot + spare;
    world.treesNear(SB.x, SB.z, Math.hypot(wideR, longR), (s, i) => {
      const list = s.treeKind && boxFound[s.treeKind[i]];
      if (!list) return;
      const cu = pool[s.treeKind[i]][BINS].userData, rec = s.trees;
      if (!cu.flat) return;
      const x = rec[i * 6], z = rec[i * 6 + 2], h = rec[i * 6 + 3], w = rec[i * 6 + 4];
      const dx = x - SB.x, dz = z - SB.z, lat = Math.abs(dz * SB.ax - dx * SB.az), along = dx * SB.ax + dz * SB.az, top = h * cu.tall + SB.up;
      if (lat > SB.half + w * cu.wide + spare || along < -SB.reach - spare || along > SB.reach + top * SB.cot + spare) return;
      list.push(s, i);
    });
    const toSun = Math.atan2(SB.ax, SB.az);
    for (const type in pool) {
      let cast = pool[type][BINS];
      if (!cast.userData.flat) continue;
      const list = boxFound[type], n = list.length / 2, sides = casts?.[type]?.sides || 0;
      if (n > cast.instanceMatrix.count) cast = make(type, BINS, Math.max(n, cast.instanceMatrix.count * 2));
      let key = 0;
      q.setFromAxisAngle(up, toSun);
      for (let k = 0; k < n; k++) {
        const s = list[k * 2], i = list[k * 2 + 1], rec = s.trees;
        p.set(rec[i * 6], rec[i * 6 + 1] - 0.15, rec[i * 6 + 2]);
        sc.set(rec[i * 6 + 4], rec[i * 6 + 3], rec[i * 6 + 4]);
        m.compose(p, q, sc);
        if (sides) m.elements[3] = ((Math.round((s.treeLook[i * 4] - toSun) * sides / (Math.PI * 2)) % sides) + sides) % sides;      // (which side of the tree the sun sees: src/trees/shade.js)
        cast.setMatrixAt(k, m);
        key = (Math.imul(key, 31) + i + Math.imul(p.x * 8 | 0, 7) + Math.imul(p.z * 8 | 0, 13)) | 0;
      }
      list.length = 0;                   // do not hold on to sectors
      cast.userData.shade = n;
      cast.visible = n > 0;
      if (n) sendFilled(cast, n, (key + n) | 0);
    }
  }
  return {
    group,
    touch() { dirty = castStale = true; },         // a sector came or went
    // the casters anew, when the shadow's box stands elsewhere or other trees do (in the very frame of its step: it is drawn from then)
    cast() {
      if (!BOX_CAST || !FLAT_SHADE || BINS === 1 || (!castStale && castNo === shadeBox.no)) return;
      const SB = shadeArea();
      if (!SB) return;
      castNo = shadeBox.no; castStale = false;
      fillCasters(SB);
    },
    update(cam) {
      // (filled anew every 6 m the camera moves; at speed, with the leafy distance pulled in, every 10 m: the fill is
      // most of the trees' work in a frame, and 50 m/s asked for it every seventh frame)
      if (!dirty && Math.hypot(cam.x - lx, cam.z - lz) < (speedK < 1 ? 10 : 6)) return;
      lx = cam.x; lz = cam.z; dirty = false;
      for (const type in pool) { const f = (found[type] ||= []); for (let b = 0; b < BINS; b++) (f[b] ||= []).length = 0; }
      const reach = leafyReach() * DISSOLVE_OUT;
      world.treesNear(cam.x, cam.z, reach + 10, (s, i) => {
        const bins = s.treeKind && found[s.treeKind[i]];
        if (!bins) return;
        const dx = s.trees[i * 6] - cam.x, dz = s.trees[i * 6 + 2] - cam.z, d2 = dx * dx + dz * dz;
        // (a tree deeper in a wood is leafy only nearer: treeDepths)
        const t = s.treeTier ? s.treeTier[i] : 0;
        if (t) { const r = reach * TIER_NEAR[t] + 10; if (d2 > r * r) return; }
        bins[BINS === 1 ? 0 : Math.floor((Math.atan2(dz, dx) + Math.PI) * (WAYS / (2 * Math.PI))) % WAYS].push(s, i);
      });
      const SB = shadeArea(), boxCast = BOX_CAST && SB && FLAT_SHADE;        // (casting from the shadow's box itself: fillCasters)
      for (const type in pool) {
        // (the piece that casts this species' shadows: big enough for all its trees found, written as they come)
        let cast = BINS > 1 ? pool[type][BINS] : null, shaded = 0, castKey = 0;
        if (cast && boxCast && cast.userData.flat) cast = null;      // (the pool's bins below write no casters)
        if (cast) {
          let all = 0;
          for (let b = 0; b < BINS; b++) all += found[type][b].length / 2;
          if (all > cast.instanceMatrix.count) cast = make(type, BINS, Math.max(all, cast.instanceMatrix.count * 2));
        }
        for (let b = 0; b < BINS; b++) {
          const list = found[type][b], n = list.length / 2;
          let im = pool[type][b];
          if (!n) { im.count = 0; im.visible = false; continue; }
          if (n > 1) nearFirst(list, cam.x, cam.z);
          if (n > im.instanceMatrix.count) im = make(type, b, Math.max(n, im.instanceMatrix.count * 2));
          let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity, wide = 0, key = n;
          for (let k = 0; k < n; k++) {
            const s = list[k * 2], i = list[k * 2 + 1], rec = s.trees, look = s.treeLook;
            const x = rec[i * 6], y = rec[i * 6 + 1] - 0.15, z = rec[i * 6 + 2], h = rec[i * 6 + 3], w = rec[i * 6 + 4];
            p.set(x, y, z);
            q.setFromAxisAngle(up, look[i * 4]);
            sc.set(w, h, w);
            im.setMatrixAt(k, m.compose(p, q, sc));
            im.setColorAt(k, col.setRGB(look[i * 4 + 1] + (s.treeTier ? s.treeTier[i] * 4 : 0), look[i * 4 + 2], look[i * 4 + 3]));
            // (in the shadow's box, or with no box known: it casts)
            let casts = !!cast;
            if (cast && SB) {
              const dx = x - SB.x, dz = z - SB.z, lat = Math.abs(dz * SB.ax - dx * SB.az), along = dx * SB.ax + dz * SB.az, top = h * im.userData.tall + SB.up;
              if (lat > SB.half + w * im.userData.wide + SHADE_MARGIN || along < -SB.reach - SHADE_MARGIN || along > SB.reach + top * SB.cot + SHADE_MARGIN) casts = false;
            }
            key = (Math.imul(key, 31) + i + Math.imul(x * 8 | 0, 7) + Math.imul(z * 8 | 0, 13)) | 0;
            // (a flat tree casts with its first sheet broadside to the sun: its shadow is then the tree's side picture, where
            // turned as the tree stands a sheet edge on cast a line)
            if (casts && SB && cast.userData.flat) { q.setFromAxisAngle(up, Math.atan2(SB.ax, SB.az)); m.compose(p, q, sc); }
            if (casts) { cast.setMatrixAt(shaded, m); cast.setColorAt(shaded, col); shaded++; castKey = (Math.imul(castKey, 31) + i + Math.imul(x * 8 | 0, 7) + Math.imul(z * 8 | 0, 13)) | 0; }
            if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z;
            if (y < y0) y0 = y; if (y + h * im.userData.tall > y1) y1 = y + h * im.userData.tall;
            if (w * im.userData.wide > wide) wide = w * im.userData.wide;
          }
          // (the ball round this piece's trees: their feet's box up to the tallest crown, and the widest crown past it)
          im.boundingSphere.center.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
          im.boundingSphere.radius = Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2 + wide + 1;          // (and a metre for the wind)
          im.count = n;
          im.visible = true;
          sendFilled(im, n, key);
          list.length = 0;               // do not hold on to sectors
        }
        if (cast) {
          cast.userData.shade = shaded;
          cast.visible = shaded > 0;
          if (shaded) sendFilled(cast, shaded, (castKey + shaded) | 0);
        }
      }
    },
  };
}

// Returns build(sector) -> { group, setNear(bool) } with that sector's trees.
// build.near is the group with the leafy close trees, if any: add it to the scene.
// shade: under the new rays, what gives painted trees their shade as the sun sees it (src/trees/index.js shadePainted)
export function createTrees(opts, renderer, world, shade = null) {
  if (!treeDistanceSet) nearTrees = opts.treeDetail > 0 ? 150 : 70;          // phones: leafy trees only right around the car
  leafy = Math.max(Math.min(nearTrees, 35), Math.round(nearTrees * speedK));
  // (the trees grown leaf by leaf by their kind, src/trees/, where the page has them)
  realTrees = opts.realTrees ? (NEW_TREES && parts[CITY].createNewTrees(renderer, { lod: leafy })) || createRealTrees(renderer, { cards: true, lod: leafy, imp: IMPOSTORS && opts.treeDetail > 0, px: opts.treePics || 1 }) : null;
  if (realTrees && !realTrees.casts) shade?.(realTrees);
  leafyShown = leafy;
  if (realTrees && realTrees.imp) { leafy = -1; leafyShown = -1; leafyNow(); }
  const real = realTrees ? realTrees.species : {};
  pools = realTrees ? treePools(real, world, opts, realTrees.casts) : null;
  const near = treeGeometries(opts.treeDetail);
  const far = treeGeometries(0);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  function* steps(sector) {
    const rec = sector.trees;
    const n = rec.length / 6;
    if (!n) return null;
    // (how deep in a wood each tree stands: only for the textured trees, whose shaders read it)
    const tier = pools ? yield* treeDepths(world, sector, n) : null;
    if (sector.trees !== rec) return null;          // (unloaded meanwhile)
    const group = new THREE.Group();
    const nearMeshes = [], farMeshes = [], alwaysMeshes = [];
    let seed = (sector.sx * 73856093) ^ (sector.sz * 19349663) ^ 99;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    const lists = Array.from({ length: Math.max(near.length, 10, ...Object.keys(real).map((k) => +k + 1)) }, () => []), vary = realTrees?.vary;
    // what the close-tree pool needs to draw tree i exactly as its flat picture stands: species, turn, tint
    const kind = pools ? new Uint8Array(n).fill(255) : null, look = pools ? new Float32Array(n * 4) : null;
    const roadTurn = TALLINN ? new Float32Array(n) : null;
    // (Tallinn: each tree's species and turn, for the straw sacks to sit round the stem as it is drawn)
    const bagKind = TALLINN ? (kind || new Uint8Array(n).fill(255)) : null, bagTurn = TALLINN ? new Float32Array(n) : null;
    for (let i = 0; i < n; i++) {
      if (opts.thinTrees && rec[i * 6 + 3] < 9 && (i % 3) === 0) continue;
      const pick = Math.abs(Math.sin(rec[i * 6] * 12.9898 + rec[i * 6 + 2] * 78.233) * 43758.5453) % 1;
      let type = woodTree(rec, i * 6, pick);
      if (type < 0) type = treeSpecies(rec[i * 6 + 5] | 0, rec[i * 6 + 3], rec[i * 6 + 4], pick);
      // (Tallinn: the wide trees that hide the lap where it turns onto Kloostrimetsa tee, slimmer and lifted; the
      // record changed in place, its species kept, so the leafy tree, the sacks and the trunk agree)
      let slim = 0;
      if (TALLINN && (rec[i * 6 + 5] | 0) < 16) {
        const t = trimTree(rec[i * 6], rec[i * 6 + 2], rec[i * 6 + 3], rec[i * 6 + 4], type);
        if (t) { rec[i * 6 + 3] = t[0]; slim = rec[i * 6 + 4] = t[1]; rec[i * 6 + 5] = 16 + type; }
      }
      if (vary) { type = vary(type, rec, i * 6, tier ? tier[i] : 0); if (slim) rec[i * 6 + 4] = slim; }
      if (type > 6 && !real[type]) type = type === 8 || type === 21 ? 1 : 0;          // (a maple, a rowan or an elm where only the painted trees are; Riga's lilacs as its rowans)
      // A spruce whose boughs would reach over the lap's road (Tallinn; Martin 28 Nov 2026: "a few spruces are in the
      // road. for these who go over the road, make the branches start a bit higher up and perhaps more reduced on
      // the side of the road"): the roadside spruce, its cut side turned to the road (16: the fuller spruce of src/trees/kinds.js)
      if (roadTurn) {
        roadTurn[i] = NaN;
        const by = type === 4 || type === 16 ? lapBeside(rec[i * 6], rec[i * 6 + 2]) : null;
        if (by && by[0] < rec[i * 6 + 4] / 2 + 0.8) { type = ROADSIDE; roadTurn[i] = Math.atan2(-by[2], by[1]); }
      }
      lists[type].push(i);
      if (kind) kind[i] = type;
      if (bagKind) bagKind[i] = type;
    }
    sector.treeKind = kind; sector.treeLook = look; sector.treeTier = tier;
    if (pools) pools.touch();
    // (the new look's far trees are one piece whatever their kinds: src/trees/views.js)
    const mixed = realTrees?.oneFar ? copies(n) : null;
    for (let type = 0; type < lists.length; type++) {
      const list = lists[type];
      if (!list.length) continue;
      const sp = real[type];
      // (a textured tree's place in 16 bytes: src/world/packcopies.js)
      const all = sp ? mixed || copies(list.length) : null;
      let im = sp ? null : new THREE.InstancedMesh(far[type], mat, list.length);
      list.forEach((i, k) => {
        const h = rec[i * 6 + 3], c = rec[i * 6 + 4];
        let turn = rnd() * 6.283;
        if (type === ROADSIDE && roadTurn[i] === roadTurn[i]) turn = roadTurn[i];
        if (bagTurn) bagTurn[i] = turn;
        const v = 0.78 + rnd() * 0.4, warm = type < 4 && rnd() < 0.12 ? 0.25 + rnd() * 0.3 : 0;   // a few already turning
        // (a textured tree carries its own colour: only a light tint on top)
        if (sp) { const t = 0.86 + (v - 0.78) * 0.7; col.setRGB(t * (1 + warm * 0.9), t * (0.97 + rnd() * 0.06), t * (0.94 - warm * 0.8)); }
        else col.setRGB(v * (1 + warm), v * (0.95 + rnd() * 0.1), v * (0.9 - warm * 0.6));
        if (look) { look[i * 4] = turn; look[i * 4 + 1] = col.r; look[i * 4 + 2] = col.g; look[i * 4 + 3] = col.b; }
        if (sp && tier) col.r += tier[i] * 4;           // (the tier rides in the tint: realtrees.js)
        if (all) { all.put(rec[i * 6], rec[i * 6 + 1] - 0.15, rec[i * 6 + 2], turn, c, h, col.r, col.g, col.b, mixed ? sp.layer : 0); return; }
        im.setMatrixAt(k, m.compose(p.set(rec[i * 6], rec[i * 6 + 1] - 0.15, rec[i * 6 + 2]), q.setFromAxisAngle(up, turn), s.set(c, h, c)));
        im.setColorAt(k, col);
      });
      if (all && all === mixed) continue;
      if (all) im = all.mesh(sp.imp ? sp.imp.geo : sp.far, sp.imp ? sp.imp.mat : sp.farMat, { kept: true });
      else { im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); }
      im.matrixAutoUpdate = false;
      group.add(im);
      if (sp) {
        // the flat tree stays on; close to the camera the pool draws the leafy tree in its place
        alwaysMeshes.push(im); keepOrder(im);
        continue;
      }
      farMeshes.push(im);
      if (near[type] !== far[type] && opts.treeDetail) {
        // same instances, detailed geometry: shown instead of the far mesh when close
        const im2 = new THREE.InstancedMesh(near[type], mat, list.length);
        im2.instanceMatrix = im.instanceMatrix;
        im2.instanceColor = im.instanceColor;
        im2.boundingSphere = im.boundingSphere;
        im2.castShadow = opts.treeShadows;
        im2.matrixAutoUpdate = false;
        im2.visible = false;
        group.add(im2);
        nearMeshes.push(im2);
      }
    }
    if (mixed?.n) { const im = mixed.mesh(realTrees.oneFar.geometry, realTrees.oneFar.material, { kept: true }); group.add(im); alwaysMeshes.push(im); keepOrder(im); }
    // (Tallinn: the trees by the lap stand in straw sacks, as for the races of the 2000s: tln/treebags.js)
    if (TALLINN) {
      const bags = treeBags(rec, n, (i) => bagKind[i] !== 255, (i) => (real[bagKind[i]] && real[bagKind[i]].stem) || null, bagTurn);
      if (bags) { group.add(bags); alwaysMeshes.push(bags); }
    }
    let isNear = false;
    return {
      group,
      setNear(v) {
        if (v === isNear || !nearMeshes.length) return;
        isNear = v;
        for (const x of nearMeshes) x.visible = v;
        for (const x of farMeshes) x.visible = !v;
      },
      dispose() { for (const x of farMeshes) x.dispose(); for (const x of alwaysMeshes) { dropOrder(x); x.dispose(); } sector.treeKind = sector.treeLook = sector.treeTier = null; if (pools) pools.touch(); },
    };
  }
  const build = (sector) => jobs.run(steps(sector));
  build.steps = steps;
  build.near = pools ? pools.group : null;
  return build;
}

// ---------------------------------------------------------------- hedges, bushes and fences
// Bushes and hedges are leafy: each laser-scan cell is a soft round lump, and the lumps of a hedge overlap
// into one body. A tileable picture of small leaves is laid on them in world space from three sides, so the
// leaves do not stretch over tall lumps, and the foot of every lump is shaded where light does not reach.
function bushLeafTexture() {
  const n = 256, cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const g = cv.getContext('2d');
  g.fillStyle = 'hsl(112,38%,15%)'; g.fillRect(0, 0, n, n);
  let sd = 917;
  const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  // dark depths first, lit leaves last; each leaf drawn again across the edges so the picture tiles
  for (let layer = 0; layer < 3; layer++) {
    for (let i = 0; i < 520; i++) {
      const x = r() * n, y = r() * n, a = r() * 6.283, L = 5 + r() * 6, W = L * (0.42 + r() * 0.16);
      const light = [19, 28, 38][layer] + r() * 10, hue = 96 + r() * 26, sat = 36 + r() * 18;
      for (const ox of [-n, 0, n]) for (const oy of [-n, 0, n]) {
        if (x + ox < -12 || x + ox > n + 12 || y + oy < -12 || y + oy > n + 12) continue;
        g.save(); g.translate(x + ox, y + oy); g.rotate(a);
        g.fillStyle = `hsl(${hue},${sat}%,${light}%)`;
        g.beginPath(); g.ellipse(0, 0, L, W, 0, 0, 6.283); g.fill();
        g.strokeStyle = `hsla(${hue + 10},${sat}%,${light + 12}%,0.45)`; g.lineWidth = 0.8;
        g.beginPath(); g.moveTo(-L * 0.8, 0); g.lineTo(L * 0.8, 0); g.stroke();
        g.restore();
      }
    }
  }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 4;
  return t;
}

function bushMaterial() {
  const mat = new THREE.MeshLambertMaterial({ map: bushLeafTexture() });
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWp;\nvarying vec3 vWn;\nvarying float vFoot;')
      .replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
        vec4 bw = vec4(transformed, 1.0);
        vec3 bn = objectNormal;
        #ifdef USE_INSTANCING
          bw = instanceMatrix * bw; bn = mat3(instanceMatrix) * bn;
        #endif
        vWp = (modelMatrix * bw).xyz;
        vWn = normalize(mat3(modelMatrix) * bn);
        vFoot = position.y;`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWp;\nvarying vec3 vWn;\nvarying float vFoot;')
      .replace('#include <map_fragment>', `
        vec3 bwt = pow(abs(vWn), vec3(4.0)); bwt /= bwt.x + bwt.y + bwt.z;
        const float K = 0.55;                              // one picture covers 1.8 m
        vec4 leaf = texture2D(map, vWp.zy * K) * bwt.x + texture2D(map, vWp.xz * K + 0.37) * bwt.y + texture2D(map, vWp.xy * K + 0.71) * bwt.z;
        diffuseColor *= leaf;
        diffuseColor.rgb *= mix(0.45, 1.0, smoothstep(0.0, 0.55, vFoot));      // dark at the foot`);
  };
  mat.customProgramCacheKey = () => 'bush-leaves';
  return mat;
}

// Returns build(sector) -> group (or null). Cells come from laser-scan data on a 0.5 m grid.
export function createLowObjects(world, opts) {
  const res = world.meta.lowres || 0.5;
  // a soft lump from the ground up to height 1: a round body on a slightly narrower foot
  const bushGeo = new THREE.IcosahedronGeometry(0.5, 0);
  {
    const q = bushGeo.attributes.position;
    for (let i = 0; i < q.count; i++) {
      const y = q.getY(i) + 0.5;
      q.setXYZ(i, q.getX(i) * (y < 0.2 ? 0.8 : 1), Math.max(0, y), q.getZ(i) * (y < 0.2 ? 0.8 : 1));
    }
    bushGeo.computeVertexNormals();
  }
  const fenceGeo = new THREE.BoxGeometry(res * 1.25, 1, 0.07).translate(0, 0.5, 0);
  const bushMat = bushMaterial();
  const fenceMat = new THREE.MeshLambertMaterial();
  const FENCE = [0x4a3b30, 0x5d5f66, 0x8a7257, 0x2e2f35, 0x9a9690];
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), p = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  return (sector) => {
    const nb = sector.bushes.length / 3, nf = sector.fences.length / 3;
    if (!nb && !nf) return null;
    const group = new THREE.Group();
    let seed = (sector.sx * 9176 + sector.sz * 31337 + 7) >>> 0;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    if (nb) {
      const B = sector.bushes;
      const step = opts.thinTrees ? 2 : 1;        // phones: every other cell, drawn fatter
      // leafy lumps in the realistic trees' foliage, or the plain green lumps when the simple trees are on
      const leafy = realTrees && realTrees.lump ? realTrees.lump() : null;
      const all = copies(Math.ceil(nb / step));       // (each lump in 16 bytes: src/world/packcopies.js)
      for (let i = 0; i < nb; i += step) {
        const x = sector.x0 + (B[i * 3] + 0.5) * res, z = sector.z0 + (B[i * 3 + 1] + 0.5) * res;
        const h = (B[i * 3 + 2] & 255) / 10;
        const px = x + (rnd() - 0.5) * 0.15, pz = z + (rnd() - 0.5) * 0.15, turn = rnd() * 6.283;
        const w = (1.2 + rnd() * 0.45) * (step === 2 ? 1.45 : 1) * (res / 0.5);
        const wide = w * (0.85 + rnd() * 0.3), high = h * (0.95 + rnd() * 0.14) + 0.25, deep = w * (0.85 + rnd() * 0.3);
        // one tint per few metres, so a hedge keeps its kind of green, plus a little per lump
        const hsh = Math.abs((Math.floor(x / 6) * 73856093) ^ (Math.floor(z / 6) * 19349663)) % 997 / 997;
        const v = 0.82 + rnd() * 0.3;
        if (leafy) col.setRGB((0.8 + hsh * 0.22) * v * 0.92, (0.9 + hsh * 0.08) * v * 0.92, (0.74 + (1 - hsh) * 0.2) * v * 0.92);
        else col.setRGB((0.78 + hsh * 0.3) * v, (0.95 + hsh * 0.1) * v, (0.7 + (1 - hsh) * 0.25) * v);
        all.put(px, world.heightAt(x, z) - 0.1, pz, turn, wide, high, col.r, col.g, col.b, 0, 0, deep);
      }
      const im = all.mesh(leafy ? leafy.geometry : bushGeo, leafy ? leafy.material : bushMat, { shadows: opts.treeShadows });
      im.receiveShadow = true;
      group.add(im);
    }
    if (nf) {
      const F = sector.fences;
      const im = new THREE.InstancedMesh(fenceGeo, fenceMat, nf);
      for (let i = 0; i < nf; i++) {
        const x = sector.x0 + (F[i * 3] + 0.5) * res, z = sector.z0 + (F[i * 3 + 1] + 0.5) * res;
        const h = (F[i * 3 + 2] & 255) / 10, ang = ((F[i * 3 + 2] >> 8) / 255) * Math.PI;
        p.set(x, world.heightAt(x, z) - 0.05, z);
        q.setFromAxisAngle(up, -ang);
        sc.set(1, h, 1);
        m.compose(p, q, sc);
        im.setMatrixAt(i, m);
        // one colour per plot-sized patch, so a fence keeps its colour along a garden
        const hsh = (Math.floor(x / 28) * 73856093) ^ (Math.floor(z / 28) * 19349663);
        col.setHex(FENCE[Math.abs(hsh) % FENCE.length]);
        im.setColorAt(i, col);
      }
      im.castShadow = opts.treeShadows;
      im.computeBoundingSphere();
      im.matrixAutoUpdate = false;
      group.add(im);
    }
    group.userData.dispose = () => { for (const c of group.children) c.dispose(); };
    return group;
  };
}

// ---------------------------------------------------------------- water
function ripplesTexture() {
  const n = 256;
  const cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const ctx = cv.getContext('2d');
  const img = ctx.createImageData(n, n);
  const hgt = (x, y) => {
    let v = 0;
    const k = (Math.PI * 2) / n;
    v += Math.sin(x * k * 3 + y * k * 5) + Math.sin(x * k * 7 - y * k * 4 + 1.3) * 0.6;
    v += Math.sin(x * k * 13 + y * k * 11 + 0.7) * 0.3 + Math.sin(-x * k * 17 + y * k * 9 + 2.1) * 0.25;
    return v;
  };
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const dx = hgt(x + 1, y) - hgt(x - 1, y), dy = hgt(x, y + 1) - hgt(x, y - 1);
      const i = (y * n + x) * 4;
      img.data[i] = 128 + dx * 60; img.data[i + 1] = 128 + dy * 60; img.data[i + 2] = 255; img.data[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

// Clear water (Martin, 15 Dec 2026: "the vaporwave water was one of the main highlights initially, but perhaps this would
// be a great option to add immersion and realism as it is essentially a mirror. some rivers and flowy things might have
// some texture and very light chop, but mainly looking for the mirrory clear look"; ?water=1 for now, every city).
//  - Water, not violet metal: no metalness (that tinted all it gave back), the index of water, nearly no roughness, a
//    dark clear body. So it is a window from above and a mirror seen along it, as three.js's own Fresnel goes, and it
//    is drawn whole where it mirrors (the cover rises to 1 with the same Fresnel).
//  - It reads the one environment the cars' paint reads: the sky everywhere, and where the car's look round is kept up
//    (src/reflect.js) the trees, houses and banks round the car. That picture is taken from the car, so a water
//    pixel 80 m away would see the banks as the car does; the way it reads it is moved (`envAt`): what it gives back
//    is taken to stand on a ring round the car at least 30 m past the water pixel, and the picture is read towards
//    where the ray meets that ring. A ray that goes up steeply meets it far up and reads the sky as before.
//  - Each kind its own surface, one program for all three: ponds and streams nearly glassy, the river a fine ripple
//    over the slow one, the sea and the big lakes a light chop. A second read of the same ripple picture, smaller,
//    turned and drifting the other way (the even sines of one picture made a check pattern), nothing more. The ripples calm with distance (half at 50 m), as far water reads glassy
//    and a ripple picture repeated to the horizon shimmers in a check pattern.
const WATER_KINDS = {
  pond: { rough: 0.035, scale: 0.05, chop: 0.25, fine: 3.1, drift: [0.003, -0.002] },
  river: { rough: 0.05, scale: 0.08, chop: 0.6, fine: 3.7, drift: [-0.009, 0.006] },
  sea: { rough: 0.07, scale: 0.16, chop: 1, fine: 2.3, drift: [0.012, 0.009] },
};
const WATER_AT = { value: new THREE.Vector4(0, 0, 0, 0) }, WATER_WAS = { value: new THREE.Vector4(0, 0, 0, 0) };
// what the environment is given (1 / the look's `mirror` where the look round writes it that much brighter for the
// cars' paint, as the pools' DAMP.gain), and the true mirror's picture (watermirror.js puts its own in, `useMirror`)
export const WATER_GAIN = { value: 1 };
const WATER_MIRROR = { tex: { value: null }, mat: { value: new THREE.Matrix4() }, on: { value: new THREE.Vector4() }, tex2: { value: null }, mat2: { value: new THREE.Matrix4() }, fade: { value: new THREE.Vector4(1, 0, 0, 0) }, rect: { value: new THREE.Vector4(0, 0, 1, 1) }, rect2: { value: new THREE.Vector4(0, 0, 1, 1) } };
export function useMirror(U) { Object.assign(WATER_MIRROR, { tex: U.tex, mat: U.mat, on: U.on, tex2: U.tex2, mat2: U.mat2, fade: U.fade, rect: U.rect, rect2: U.rect2 }); }
// The clear water's ripples (Martin, the same night, of the first ?water=1: "this kind of woven look to it? like squares
// ... increase the real life look of the swirls, they should be less even in places and some parts are really still"):
// the vaporwave ripples are a few even sines, which read as a weave on a mirror. These are noise, swirled by a broader
// noise first, with no line of their own; and in the cover a third, broad noise that says how stirred the water is
// there (read over 190 m, `still` in the program): glassy patches, ruffled ones, and the rest between. 256 pixels,
// every part repeating with the picture so it tiles; made once at start (a few milliseconds).
function swirlTexture() {
  const n = 256, hash = (x, y, s) => { let h = (x * 374761393 + y * 668265263 + s * 2147483647) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
  // tileable value noise: `p` cells across the picture
  const noise = (x, y, p, s) => {
    const fx = (x / n) * p, fy = (y / n) * p, ix = Math.floor(fx), iy = Math.floor(fy), tx = fx - ix, ty = fy - iy;
    const ux = tx * tx * (3 - 2 * tx), uy = ty * ty * (3 - 2 * ty), m = (v) => ((v % p) + p) % p;
    const a = hash(m(ix), m(iy), s), b = hash(m(ix + 1), m(iy), s), c = hash(m(ix), m(iy + 1), s), d = hash(m(ix + 1), m(iy + 1), s);
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy;
  };
  const H = new Float32Array(n * n);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    // swirled: the fine noise read where a broad one pushes it
    const wx = x + (noise(x, y, 4, 7) - 0.5) * 70, wy = y + (noise(x, y, 4, 9) - 0.5) * 70;
    H[y * n + x] = noise(wx, wy, 8, 1) * 0.55 + noise(wx, wy, 16, 2) * 0.3 + noise(wx * 1.0, wy, 32, 3) * 0.16 + noise(x, y, 64, 4) * 0.06;
  }
  const data = new Uint8Array(n * n * 4), at = (x, y) => H[(((y + n) % n) * n) + ((x + n) % n)];
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const dx = at(x + 1, y) - at(x - 1, y), dy = at(x, y + 1) - at(x, y - 1), i = (y * n + x) * 4;
    data[i] = Math.max(0, Math.min(255, 128 + dx * 900)); data[i + 1] = Math.max(0, Math.min(255, 128 + dy * 900)); data[i + 2] = 255;
    const st = noise(x, y, 3, 11) * 0.65 + noise(x, y, 6, 12) * 0.35;
    data[i + 3] = Math.round(Math.max(0, Math.min(1, (st - 0.3) / 0.4)) * 255);
  }
  const t = new THREE.DataTexture(data, n, n, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}
function clearWater(normalMap, kind) {
  const K = WATER_KINDS[kind];
  const mat = new THREE.MeshPhysicalMaterial({
    color: 0x0b1416, roughness: K.rough, metalness: 0, ior: 1.33, transparent: true, opacity: 0.82,
    normalMap, normalScale: new THREE.Vector2(K.scale, K.scale), envMapIntensity: 1,
  });
  mat.userData.fine = { value: new THREE.Vector4(K.fine, 0, 0, K.chop) };
  // (the bank's distances of the sector the piece lies in, terrain.js SHORE: its ground mask and where it lies; w 0 none)
  mat.userData.shore = { tex: { value: null }, at: { value: new THREE.Vector4(0, 0, 1, 0) } };
  mat.userData.drift = K.drift;
  // (none of the car's road in its back: CAR_ROAD in src/reflect.js)
  mat.userData.notCar = true;
  mat.onBeforeCompile = waterHook;
  return mat;
}
// (one function for all three, so they share one program; the shared hook of every physical material first)
function waterHook(shader) {
  THREE.MeshPhysicalMaterial.prototype.onBeforeCompile?.call(this, shader);
  shader.uniforms.uWaterFine = this.userData.fine;
  shader.uniforms.uWaterAt = WATER_AT; shader.uniforms.uWaterWas = WATER_WAS;
  shader.uniforms.uWaterGain = WATER_GAIN;
  shader.uniforms.tWaterMirror = WATER_MIRROR.tex; shader.uniforms.uWaterMirrorM = WATER_MIRROR.mat; shader.uniforms.uWaterMirror = WATER_MIRROR.on;
  shader.uniforms.tWaterMirror2 = WATER_MIRROR.tex2; shader.uniforms.uWaterMirrorM2 = WATER_MIRROR.mat2; shader.uniforms.uWaterFade = WATER_MIRROR.fade;
  shader.uniforms.uWaterRect = WATER_MIRROR.rect; shader.uniforms.uWaterRect2 = WATER_MIRROR.rect2;
  shader.uniforms.tShore = this.userData.shore.tex; shader.uniforms.uShoreAt = this.userData.shore.at;
  // (three.js puts its chunks in after this hook: the two changed here are put in first, as they stand now, the
  // fade of src/reflect.js in them)
  const C = THREE.ShaderChunk;
  let f = shader.fragmentShader
    .replace('#include <envmap_physical_pars_fragment>', C.envmap_physical_pars_fragment)
    .replace('#include <normal_fragment_maps>', C.normal_fragment_maps);
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vWaterW;\nuniform vec4 uShoreAt;\nvarying vec2 vShoreUv;')
    .replace('#include <project_vertex>', '#include <project_vertex>\nvWaterW = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;\nvShoreUv = ( vWaterW.xz - uShoreAt.xy ) / uShoreAt.z;');
  const want = [];
  const put = (a, b) => { if (!f.includes(a)) want.push(a.slice(0, 40)); f = f.replace(a, b); return put; };
  put('#include <common>', `#include <common>
varying vec3 vWaterW;
varying vec2 vShoreUv;
uniform sampler2D tShore;
uniform vec4 uShoreAt;
uniform vec4 uWaterFine;
uniform vec4 uWaterAt;
uniform vec4 uWaterWas;
vec3 waterPar( vec3 rv, vec4 at ) {
	vec2 o = vWaterW.xz - at.xz, d = rv.xz;
	float dd = dot( d, d );
	if ( at.w <= 0.0 || dd < 1e-4 ) return rv;
	float r = max( at.w, length( o ) + 30.0 ), b = dot( o, d ), c = dot( o, o ) - r * r;
	float t = ( - b + sqrt( max( b * b - dd * c, 0.0 ) ) ) / dd;
	return normalize( vWaterW + rv * t - at.xyz );
}
uniform float uWaterGain;
uniform sampler2D tWaterMirror;
uniform mat4 uWaterMirrorM;
uniform vec4 uWaterMirror;
uniform sampler2D tWaterMirror2;
uniform mat4 uWaterMirrorM2;
uniform vec4 uWaterFade;
uniform vec4 uWaterRect;
uniform vec4 uWaterRect2;
// (r: the part of the picture that was drawn, see watermirror.js; the read fades out at its edges)
vec4 waterMirrorRead( sampler2D t, mat4 m, vec2 bend, vec4 r ) {
	vec4 mp = m * vec4( vWaterW, 1.0 );
	vec2 mu = mp.xy / mp.w + bend;
	vec2 edge = min( mu - r.xy, r.zw - mu );
	return texture2D( t, mu ) * smoothstep( 0.0, 0.03, min( edge.x, edge.y ) );
}
vec4 gWaterMirror = vec4( 0.0 );
// the true mirror's picture back to light (as src/reflect.js's \`light\`: sRGB steps, ACES's curve run backwards)
vec3 waterLight( vec4 t ) {
	vec3 c = clamp( t.rgb / max( t.a, 0.004 ), 0.0, 1.0 );
	c = mix( c / 12.92, pow( ( c + 0.055 ) / 1.055, vec3( 2.4 ) ), step( 0.04045, c ) );
	const mat3 OUT_INV = mat3( 0.643038, 0.059269, 0.005962, 0.311187, 0.931436, 0.063929, 0.045775, 0.009295, 0.930118 );
	const mat3 IN_INV = mat3( 1.764741, -0.147028, -0.036337, -0.675778, 1.160252, -0.162436, -0.088963, -0.013224, 1.198773 );
	vec3 y = clamp( OUT_INV * c, 0.0, 0.97 );
	vec3 A = 0.983729 * y - 1.0, B = 0.432951 * y - 0.0245786, C = 0.238081 * y + 0.000090537;
	vec3 v = ( - B - sqrt( max( B * B - 4.0 * A * C, 0.0 ) ) ) / ( 2.0 * A );
	return max( IN_INV * v, 0.0 ) * uWaterMirror.w;
}`);
  put('return envMapColor.rgb * envMapIntensity;', `envMapColor.rgb *= uWaterGain;
			envMapColor.rgb = mix( envMapColor.rgb, waterLight( gWaterMirror ), gWaterMirror.a );
			return envMapColor.rgb * envMapIntensity;`)
  put('reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', `reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			vec3 reflectWas = waterPar( reflectVec, uWaterWas );
			reflectVec = waterPar( reflectVec, uWaterAt );`)
  // the picture faded from was taken elsewhere: its banks are read as from there, or they jump at each change
  if (f.includes('envMapPrev')) put('textureLod( envMapPrev, envMapRotation * ENV_PREV_DIR,', 'textureLod( envMapPrev, envMapRotation * reflectWas,');
  put('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;',
      `vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	mapN.xy += ( texture2D( normalMap, mat2( 0.8, -0.6, 0.6, 0.8 ) * vNormalMapUv * uWaterFine.x + uWaterFine.yz ).xy * 2.0 - 1.0 ) * uWaterFine.w;
	float still = smoothstep( 0.15, 0.85, texture2D( normalMap, mat2( 0.6, 0.8, -0.8, 0.6 ) * vNormalMapUv * 0.088 + uWaterFine.yz * 0.07 ).a );
	mapN.xy *= mix( 0.06, 1.5, still ) / ( 1.0 + length( vViewPosition ) * 0.02 );`);
  // the true mirror (src/world/watermirror.js): read through the matrix it was drawn by, bent a little by the
  // ripples, only on water of the plane it was drawn for and inside its picture
  put('#include <clearcoat_normal_fragment_begin>', `#include <clearcoat_normal_fragment_begin>
	if ( uWaterMirror.x > 0.0 && abs( vWaterW.y - uWaterMirror.z ) < 0.3 ) {
		vec2 bend = ( normal.xy - nonPerturbedNormal.xy ) * uWaterMirror.y * 0.1;
		gWaterMirror = waterMirrorRead( tWaterMirror, uWaterMirrorM, bend, uWaterRect );
		// faded from the picture before (or in over the cube when there was none on this plane)
		if ( uWaterFade.x < 0.999 ) {
			vec4 was = uWaterFade.y > 0.0 && abs( vWaterW.y - uWaterFade.z ) < 0.3 ? waterMirrorRead( tWaterMirror2, uWaterMirrorM2, bend, uWaterRect2 ) : vec4( 0.0 );
			gWaterMirror = mix( was, gWaterMirror, uWaterFade.x );
		}
	}`);
  put('#include <opaque_fragment>', `#include <opaque_fragment>
	gl_FragColor.a = mix( gl_FragColor.a, 1.0, pow( 1.0 - saturate( dot( nonPerturbedNormal, normalize( vViewPosition ) ) ), 4.0 ) );
	// the bank (terrain.js SHORE): metres into the water from its line. Shallow at the line, so the dark silt under it
	// shows and the cut goes; darker and greener out to some 4 m, as if the bank and its grass stood in it
	if ( uShoreAt.w > 0.0 ) {
		float shM = ( texture2D( tShore, vShoreUv ).b - 0.5 ) * 8.0;
		float shWig = ( normal.x - nonPerturbedNormal.x ) * 2.0;
		float shGo = smoothstep( 0.0, 1.5, shM + 0.15 + shWig );
		float shNear = 1.0 - smoothstep( 0.3, 4.0, shM + shWig );
		gl_FragColor.rgb = mix( gl_FragColor.rgb, gl_FragColor.rgb * vec3( 0.42, 0.55, 0.34 ) + vec3( 0.006, 0.011, 0.004 ), 0.75 * shNear * uShoreAt.w );
		gl_FragColor.a *= mix( 1.0, mix( 0.12, 1.0, shGo ), uShoreAt.w );
	}`);
  if (NORTH) {
    // (Finland's two cities under the northern lights: the water's sky is the live one, src/north/water.js)
    const { NORTH_WATER: W, NORTH_WATER_GLSL, NORTH_WATER_BODY, LIVE_SKY } = parts[CITY];
    Object.assign(shader.uniforms, { tLiveSky: LIVE_SKY, uMoonWay: W.way, uMoonLight: W.light, uNorthWater: W.is });
    put('vec4 gWaterMirror = vec4( 0.0 );', `vec4 gWaterMirror = vec4( 0.0 );\n${NORTH_WATER_GLSL}`);
    put('#include <normalmap_pars_fragment>', `#include <normalmap_pars_fragment>\n${NORTH_WATER_BODY}`);
    put('vec3 reflectWas = waterPar( reflectVec, uWaterWas );', 'gWaterWay = reflectVec;\n\t\t\tvec3 reflectWas = waterPar( reflectVec, uWaterWas );');
    put('envMapColor.rgb *= uWaterGain;', 'envMapColor.rgb = northWater( envMapColor.rgb * uWaterGain );');
  }
  if (want.length) console.warn('clear water: lines not found', want);
  shader.fragmentShader = f;
}

// clear: the clear water above (?water=1), else the vaporwave water as it was
// A flat water's triangles (positions x, y, z; an index) cut into squares of TILE m: a geometry for each square that
// holds any, up-facing, its uv in metres as the whole one had.
const TILE = 320, SEA_TILE = 1600, MAX_TILES = 160;
// o: where the squares start (the map's sector grid, so a square lies in one sector); a triangle keeps its own height
function waterTiles(P, I, level, TILE = 320, o = 0) {
  const out = new Map();
  const put = (k) => { let t = out.get(k); if (!t) out.set(k, t = []); return t; };
  // (a convex polygon, [x, z, x, z, ...], clipped to one side of a line: keep where s * (v[a] - c) <= 0)
  const clip = (poly, a, c, s) => {
    const r = [];
    for (let i = 0, n = poly.length / 2; i < n; i++) {
      const j = (i + 1) % n, pa = poly[i * 2 + a], pb = poly[j * 2 + a];
      const ina = s * (pa - c) <= 0, inb = s * (pb - c) <= 0;
      if (ina) r.push(poly[i * 2], poly[i * 2 + 1]);
      if (ina !== inb) {
        const t = (c - pa) / (pb - pa);
        r.push(poly[i * 2] + (poly[j * 2] - poly[i * 2]) * t, poly[i * 2 + 1] + (poly[j * 2 + 1] - poly[i * 2 + 1]) * t);
      }
    }
    return r;
  };
  for (let i = 0; i < I.length; i += 3) {
    const tri = [P[I[i] * 3], P[I[i] * 3 + 2], P[I[i + 1] * 3], P[I[i + 1] * 3 + 2], P[I[i + 2] * 3], P[I[i + 2] * 3 + 2]];
    const y = P[I[i] * 3 + 1];
    tri.y = y;
    const x0 = Math.floor((Math.min(tri[0], tri[2], tri[4]) - o) / TILE), x1 = Math.floor((Math.max(tri[0], tri[2], tri[4]) - o) / TILE);
    const z0 = Math.floor((Math.min(tri[1], tri[3], tri[5]) - o) / TILE), z1 = Math.floor((Math.max(tri[1], tri[3], tri[5]) - o) / TILE);
    if (x0 === x1 && z0 === z1) { put(x0 + ',' + z0).push(tri); continue; }
    for (let tx = x0; tx <= x1; tx++) for (let tz = z0; tz <= z1; tz++) {
      let p = clip(tri, 0, o + tx * TILE, -1);
      if (p.length >= 6) p = clip(p, 0, o + (tx + 1) * TILE, 1);
      if (p.length >= 6) p = clip(p, 1, o + tz * TILE, -1);
      if (p.length >= 6) p = clip(p, 1, o + (tz + 1) * TILE, 1);
      if (p.length >= 6) { p.y = y; put(tx + ',' + tz).push(p); }
    }
  }
  const geos = new Map();
  for (const [k, polys] of out) {
    let nv = 0, ni = 0;
    for (const p of polys) { nv += p.length / 2; ni += (p.length / 2 - 2) * 3; }
    const pos = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), idx = new (nv > 65535 ? Uint32Array : Uint16Array)(ni);
    let v = 0, o = 0;
    for (const p of polys) {
      const n = p.length / 2;
      for (let j = 0; j < n; j++) {
        pos[(v + j) * 3] = p[j * 2]; pos[(v + j) * 3 + 1] = p.y; pos[(v + j) * 3 + 2] = p[j * 2 + 1];
        uv[(v + j) * 2] = p[j * 2]; uv[(v + j) * 2 + 1] = p[j * 2 + 1];
      }
      // (a fan, wound as the triangle it came from: clipping keeps a polygon's turn)
      for (let j = 1; j < n - 1; j++) { idx[o++] = v; idx[o++] = v + j; idx[o++] = v + j + 1; }
      v += n;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', upNormals(nv));
    geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.computeBoundingSphere();
    geos.set(k, geo);
  }
  return geos;
}

export function createWater(world, { clear = false, shore = false } = {}) {
  const group = nearby(new THREE.Group(), true);      // (a city's water is 600 pieces and more, all but a few behind the haze)
  group.name = 'water';
  const normalMap = clear ? swirlTexture() : ripplesTexture();
  normalMap.repeat.set(0.06, 0.06);
  const mat = clear ? null : new THREE.MeshPhysicalMaterial({
    color: 0x24305e, roughness: 0.12, metalness: 0.55, transparent: true, opacity: 0.9,
    normalMap, normalScale: new THREE.Vector2(0.35, 0.35), envMapIntensity: 1.4,
  });
  const kinds = clear ? { pond: clearWater(normalMap, 'pond'), river: clearWater(normalMap, 'river'), sea: clearWater(normalMap, 'sea') } : null;
  const ponds = [], cells = new Map();
  for (const w of world.vectors.water) {
    for (const poly of w.polys) {
      if (poly.outer.length < 4) continue;
      const shape = new THREE.Shape(poly.outer.map(([x, z]) => new THREE.Vector2(x, z)));
      for (const hole of poly.holes) shape.holes.push(new THREE.Path(hole.map(([x, z]) => new THREE.Vector2(x, z))));
      const geo = new THREE.ShapeGeometry(shape);
      // shape is in (x, z): lay it flat; UVs in metres for the ripple map
      const pos = geo.attributes.position;
      const uv = geo.attributes.uv;
      for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), z = pos.getY(i);
        pos.setXYZ(i, x, w.level, z);
        uv.setXY(i, x, z);
      }
      // ShapeGeometry faces +z of the 2D plane, which is now -y: flip the winding
      const idx = geo.index.array;
      for (let i = 0; i < idx.length; i += 3) { const t = idx[i + 1]; idx[i + 1] = idx[i + 2]; idx[i + 2] = t; }
      geo.computeVertexNormals();
      // the ponds and streams of one 1.5 km square become one mesh (there are nearly a thousand of them,
      // and each used to be looked at and drawn by itself in every frame); the river stays its own, and so does the
      // sea (Tallinn: its squares of 4 km, tools/bake/sea.py, are one mesh, not one each)
      geo.computeBoundingSphere();
      const c = geo.boundingSphere.center, key = w.river ? 'river' : w.moat ? 'moat' : geo.boundingSphere.radius > 600 ? `own${cells.size}` : `${Math.floor(c.x / 1500)},${Math.floor(c.z / 1500)}`;
      let cell = cells.get(key);
      if (!cell) cells.set(key, cell = { pos: [], nor: [], uv: [], idx: [], n: 0, lo: Infinity, hi: -Infinity });
      cell.lo = Math.min(cell.lo, w.level); cell.hi = Math.max(cell.hi, w.level);
      const gi = geo.index.array, base = cell.n;
      cell.pos.push(geo.attributes.position.array); cell.nor.push(geo.attributes.normal.array); cell.uv.push(geo.attributes.uv.array);
      const shifted = new Uint32Array(gi.length);
      for (let i = 0; i < gi.length; i++) shifted[i] = gi[i] + base;
      cell.idx.push(shifted);
      cell.n += pos.count;
      geo.dispose();
      if (!w.river) {
        let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
        for (const [x, z] of poly.outer) { minX = Math.min(minX, x); maxX = Math.max(maxX, x); minZ = Math.min(minZ, z); maxZ = Math.max(maxZ, z); }
        ponds.push({ minX, maxX, minZ, maxZ, level: w.level, ring: poly.outer });
      }
    }
  }
  const join = (parts, n) => { const out = new (parts[0].constructor)(n); let o = 0; for (const q of parts) { out.set(q, o); o += q.length; } return out; };
  // (a piece inside one of the map's sectors reads that sector's banks, terrain.js SHORE: while the sector's ground mask is there it wears
  // a material of its own that shares the kind's ripples and program, else the kind's. The materials go from square to square: one for each
  // of them from the start was 675 in Tallinn and 479 in Tartu, each with three.js's own copy of all 148 values, 28 Dec 2026)
  const SEC = world.meta.sector.size, G0 = world.meta.sector.grid0, bySec = new Map(), spare = { pond: [], river: [], sea: [] };
  const shoreWater = (kind) => { const m = clearWater(normalMap, kind); m.userData.fine = kinds[kind].userData.fine; return m; };
  const shoreAt = (sx, sz, mask) => {
    const list = bySec.get(sx + '_' + sz);
    if (list) for (const w of list) {
      const m = w.material || (mask ? spare[w.kind].pop() || shoreWater(w.kind) : null);
      if (!m) continue;
      const u = m.userData.shore;
      u.tex.value = mask ? mask.tex : null; u.at.value.set(mask ? mask.x0 : 0, mask ? mask.z0 : 0, mask ? mask.size : 1, mask ? 1 : 0);
      if (!mask) spare[w.kind].push(m);
      w.material = mask ? m : null;
      for (const mesh of w.meshes) mesh.material = w.material || kinds[w.kind];
    }
  };
  const addMesh = (geo, key, level, sec = null) => {
    const kind = key === 'river' ? 'river' : key.startsWith('own') ? 'sea' : 'pond';
    const mesh = new THREE.Mesh(cardOnly(geo), kinds ? kinds[kind] : mat);
    if (kinds && shore && sec) {
      let list = bySec.get(sec);
      if (!list) bySec.set(sec, list = []);
      const w = list.find((q) => q.kind === kind);
      if (w) w.meshes.push(mesh); else list.push({ kind, meshes: [mesh], material: null });
    }
    mesh.matrixAutoUpdate = false;
    mesh.renderOrder = 2;
    // (the water's level, for the true mirror; a square's ponds at several levels have none)
    mesh.userData.level = level;
    group.add(mesh);
  };
  const sea = new Map(), pondSec = new Map();
  // (a square of t m from waterTiles with G0 as its start: the sector it lies in, if it lies in one)
  const secOf = (k, t) => {
    if (t > SEC || SEC % t) return null;
    const [tx, tz] = k.split(',').map(Number), per = SEC / t;
    return Math.floor(tx / per) + '_' + Math.floor(tz / per);
  };
  for (const [key, cell] of cells) {
    const P = join(cell.pos, cell.n * 3), I = join(cell.idx, cell.idx.reduce((a, q) => a + q.length, 0));
    const level = cell.hi - cell.lo < 0.05 ? cell.lo : NaN;
    // The river and the sea in squares of TILE m (16 Dec 2026, the night's optimizations): as one piece the Emajõgi's
    // bounds were 11 km across, so it was never left out of a frame however far or hidden it lay, and the water's true
    // mirror (watermirror.js) took it as in view within 600 m everywhere in Tartu. Each triangle is cut along the squares'
    // lines (the river's triangles run to 1.4 km), so a square holds only what lies inside it.
    if (key === 'river') {
      // (squares twice as wide until there are at most MAX_TILES: Tallinn's 'river' is the sea, 4,900 squares of 320 m
      // that were 45 MB more on a phone's page at DRIVE and a piece each to draw, the nightly check of 17 Dec 2026)
      let tiles = null;
      for (let t = TILE; ; t *= 2) {
        if (tiles) for (const g of tiles.values()) g.dispose();
        tiles = waterTiles(P, I, level, t, G0);
        tiles.tile = t;
        if (tiles.size <= MAX_TILES || t >= 5120) break;
      }
      for (const [k, geo] of tiles) addMesh(geo, key, level, secOf(k, tiles.tile));
      continue;
    }
    // (the sea: all its big pieces cut together in squares of SEA_TILE m, a square's parts at one level one piece.
    // Cut each on its own in 320 m squares, Tallinn's sea was 4,900 pieces: 45 MB more on a phone's page at DRIVE, the
    // nightly check of 17 Dec 2026)
    if (key.startsWith('own')) {
      for (const [k, geo] of waterTiles(P, I, level, SEA_TILE)) {
        const kk = k + '|' + level;
        let t = sea.get(kk);
        if (!t) sea.set(kk, t = { level, geos: [] });
        t.geos.push(geo);
      }
      continue;
    }
    // (a moat between walls of stone, Häme Castle's, is a piece of its own: no shallow bank along its edges, and its own level for the true mirror)
    // (the ponds of a square cut along the sectors' lines when their banks are read: a piece a sector. The square's
    // level stays the pieces' own, as the true mirror took it)
    if (kinds && shore && key !== 'moat') {
      for (const [k, geo] of waterTiles(P, I, level, SEC, G0)) {
        const sec = secOf(k, SEC);
        let t = pondSec.get(sec);
        if (!t) pondSec.set(sec, t = { geos: [], level });
        t.geos.push(geo);
        if (!(t.level === level)) t.level = NaN;
      }
      continue;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(P, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(join(cell.nor, cell.n * 3), 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(join(cell.uv, cell.n * 2), 2));
    geo.setIndex(new THREE.BufferAttribute(I, 1));
    addMesh(geo, key, level);
  }
  // (a sector's ponds from every square one piece; its level the squares' own where they agree, as before)
  for (const [sec, { geos, level }] of pondSec) {
    const geo = geos.length === 1 ? geos[0] : mergeGeometries(geos);
    if (geos.length > 1) { for (const g of geos) g.dispose(); geo.computeBoundingSphere(); }
    addMesh(geo, 'pond', level, sec);
  }
  if (bySec.size) { world.onGroundMask = shoreAt; world.eachGroundMask?.(shoreAt); }
  for (const { level, geos } of sea.values()) {
    const geo = geos.length === 1 ? geos[0] : mergeGeometries(geos);
    if (geos.length > 1) { for (const g of geos) g.dispose(); geo.computeBoundingSphere(); }
    addMesh(geo, 'own', level);
  }
  // water level lookup used by the physics, twice a frame and more: the pond or stream under the point, else the river
  // (the ponds by the squares of ground they lie over, their boxes 2 m wider; each one's shore sorted once, when the car is
  // first in its box)
  const pondsOver = overSquares(ponds, (p, o) => { o[0] = p.minX - 2; o[1] = p.minZ - 2; o[2] = p.maxX + 2; o[3] = p.maxZ + 2; }), hasPoint = new Map();
  world.waterLevelAt = (x, z) => {
    const over = pondsOver(x, z);
    let near = null;
    for (let i = 0; i < over.length; i++) {
      const p = over[i];
      if (x < p.minX - 2 || x > p.maxX + 2 || z < p.minZ - 2 || z > p.maxZ + 2) continue;
      let has = hasPoint.get(p);
      if (has === undefined) hasPoint.set(p, has = ringIndex(p.ring));
      if (has(x, z)) return p.level;
      near = near || p;
    }
    if (near) { const h = world.heightAt(x, z); if (Math.abs(h - near.level) < Math.abs(h - world.meta.riverLevel)) return near.level; }
    return world.meta.riverLevel;
  };
  const update = (t) => {
    normalMap.offset.set(t * 0.004, t * 0.012);
    if (kinds) for (const m of Object.values(kinds)) { const f = m.userData.fine.value, d = m.userData.drift; f.y = t * d[0]; f.z = t * d[1]; }
  };
  // where the environment's look round was taken from (x, y, z) and the ring's least radius, or null: the sky alone
  const envAt = (at, r = 60, was = null) => {
    if (at) WATER_AT.value.set(at.x, at.y, at.z, r); else WATER_AT.value.w = 0;
    if (at) { const w = was && was.lengthSq() > 0 ? was : at; WATER_WAS.value.set(w.x, w.y, w.z, r); } else WATER_WAS.value.w = 0;
  };
  // a place's own water (a fountain's basin, a garden's pool: Kadriorg's, 17 Dec 2026) as a piece of the city's water:
  // the ponds' material and program, the look round and the true mirror on it as on any pond. geo: flat, up-facing,
  // its uv in metres (x, z); level: its height. The piece is the place's to dispose of.
  const addPiece = (geo, level) => {
    const mesh = new THREE.Mesh(geo, kinds ? kinds.pond : mat);
    mesh.matrixAutoUpdate = false;
    mesh.renderOrder = 2;
    mesh.userData.level = level;
    group.add(mesh);
    return mesh;
  };
  return { group, update, envAt, addPiece };
}

// ---------------------------------------------------------------- map edge
export function createEdgeGrid(world) {
  const ring = world.meta.boundary;
  const h = 40;
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
    uniforms: { uCam: { value: new THREE.Vector3() }, uTime: { value: 0 } },
    vertexShader: /* glsl */ `attribute float aAlong; varying vec3 vP; varying float vAlong; void main() { vP = position; vAlong = aAlong; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: /* glsl */ `
      varying vec3 vP; varying float vAlong; uniform vec3 uCam; uniform float uTime;
      void main() {
        vec2 g = vec2(vAlong, vP.y - uTime * 1.5) / 4.0;
        vec2 f = abs(fract(g) - 0.5);
        float line = smoothstep(0.47, 0.5, max(f.x, f.y));
        float d = distance(vP.xz, uCam.xz);
        float a = (1.0 - smoothstep(25.0, 130.0, d)) * (line * 0.9 + 0.06) * (1.0 - smoothstep(0.0, 40.0, vP.y - uCam.y + 12.0));
        vec3 col = mix(vec3(0.1, 0.95, 1.0), vec3(1.0, 0.2, 0.8), smoothstep(-5.0, 25.0, vP.y - uCam.y));
        gl_FragColor = vec4(col, a);
      }`,
  });
  // one tall quad per boundary segment, following the terrain
  const n = ring.length - 1;
  const pos = new Float32Array(n * 12), along = new Float32Array(n * 4), idx = new Uint32Array(n * 6);
  let d = 0;
  for (let i = 0; i < n; i++) {
    const [x0, z0] = ring[i], [x1, z1] = ring[i + 1];
    const y0 = world.coarseHeight(x0, z0) - 12, y1 = world.coarseHeight(x1, z1) - 12;
    const len = Math.hypot(x1 - x0, z1 - z0);
    pos.set([x0, y0, z0, x1, y1, z1, x0, y0 + h, z0, x1, y1 + h, z1], i * 12);
    along.set([d, d + len, d, d + len], i * 4);
    d += len;
    idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('aAlong', new THREE.BufferAttribute(along, 1));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const mesh = new THREE.Mesh(geo, mat);
  mesh.matrixAutoUpdate = false;
  mesh.frustumCulled = false;
  mesh.renderOrder = 5;
  return { group: mesh, mat };
}
