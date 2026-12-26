// Pärnu's green, and Rapla's, Tallinn's and Tartu's (TOWN_GREEN; `?greens=0` without; Martin, 22 Dec 2026: "greenery aswell, make it rich. use
// blender in all steps if possible"): what grows in the gardens of the wooden houses and along their walls, in the yards,
// on the plots nobody mows, on the dunes, in the coastal meadow and on the river's banks, a vine up a wall here and there,
// and the gardens' hedges where and as high as the laser flight has them (yards.js). Every plant is a cell of one picture made leaf by leaf in Blender
// (tools/prn/blender/greens.py -> public/data/prn/bake/greens.webp).
//  - What grows where: the land's kinds, which come with each map square (tools/prn/greens_zones.py, src/world/tln/greenfile.js), the houses' own walls (their recipe's kind
//    says a cottage's hollyhocks or a block of flats' low hedge), noise for drifts and stretches, and the game's own ground:
//    only on grass, never on a road, a raised walk, before a door. The same plants at every visit.
//  - How it is drawn: three pieces of copies near the car, filled again every few metres in the work queue as the houses'
//    parts are (src/world/partkit.js): upright crossed sheets (grasses, reeds, tall flowers), bushes of a dozen boughs, and
//    flat pieces for a wall. One picture, one program for all three and one for the bushes' shadows. A plant fades out by a
//    screen pattern at a reach of its own, so nothing comes or goes in one frame.
//  - Tallinn's comes from the city's base map (TOWN.cityMap): the land's kinds, the hedges, every single bush and every flower bed in its own outline, planted as such beds are (`bedPlants`).
//  - A flower is painted a magenta no leaf has (KEY in greens.py) and gets each copy's own colour here.
// Only for the eye: a car drives through them, and the world is asked, never changed.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { TOWN_GREEN } from '../../city.js';
import { TOWN } from '../townfine.js';
import { SURFACE } from '../data.js';
import { WALLS } from '../housewalls.js';              // (Finland's walls have a creeper of their own: src/world/fin/creeper.js)
import { WIND, WINDY, WIND_GLSL } from '../wind.js';
import { treeTone } from '../realtrees.js';
import { KIND, EDGE, DORMER, PLATE, further } from '../tartu/houses.js';
import { HEDGE, posts } from './yards.js';
import { CELLS, greenSquares } from '../tln/greenfile.js';

export const GREENS = TOWN_GREEN && !(typeof location !== 'undefined' && /[?&]greens=0/.test(location.search));

// the picture's cells
const [LYME, REEDS, BULRUSH, GOLDENROD, MEADOW, PHLOX, HOLLYHOCK, DAHLIA, HOSTA, ASTER, BORDER, PLUME, ROSE, HYDRANGEA, SHRUB, FINE, BUCKTHORN, VINE, CONIFER, PETUNIA] = Array.from({ length: 20 }, (_, k) => k);
const ROWS = 5;
// a cell's plant: metres wide and high in the picture, how far it is seen (m, a computer), how bright its leaves stand
const PLANT = [
  [1.4, 1.14, 75, 1.2], [1.7, 2.5, 120, 0.85], [1.24, 1.9, 95, 0.8], [1.38, 1.16, 80, 0.85], [1.24, 0.6, 55, 0.95], [0.94, 0.94, 65, 0.62], [0.98, 2.1, 95, 0.62], [1.02, 1.08, 70, 0.56],
  [0.98, 0.52, 50, 0.6], [0.84, 0.6, 55, 0.6], [0.94, 0.33, 50, 0.6], [1.6, 1.84, 95, 0.8], [1, 1, 85, 0.6], [1, 1, 80, 0.56], [1, 1, 110, 0.6], [1, 1, 85, 0.62], [1, 1, 95, 0.8], [1.62, 1.6, 120, 0.55], [1, 1, 105, 0.5], [0.72, 0.66, 70, 0.6],
];
const FRAYED = new Set([0, 1, 3, 4]);               // (grasses whose foot is frayed, tools/fin/blender/plants.py `footless`: set a little into the ground)
const LUMPS = new Set([ROSE, HYDRANGEA, SHRUB, FINE, BUCKTHORN, CONIFER]);      // (the cells a bush is made of, round; the others are sheets)
const SHEET = 0, BUSH = 1, WALL = 2;                 // (the three pieces)
const WET = 1, DUNE = 2, SAND = 3, WILD = 4, HOME = 5, PARK = 6, WOOD = 7, PLOTS = 8, BANK = 9, GRAVES = 11, BUSHES = 12, BOG = 14, PIT = 15, KEPT = 16;      // (tools/prn/greens_zones.py, tools/tln/green.py; PIT: tools/tapa/cross/green.py; KEPT: a hand-made place's or a lap's own ground in Tartu, nothing grows there)
const GC = 4;
const N = 10;                                        // figures a plant: piece, cell, x, y, z, yaw, w, h, leaves' colour, flowers' colour
const STEP = 7, CHUNK = 32;                          // m driven between two fillings; a chunk of open ground

// flowers' colours, muted as everything painted in this city
const WHITE = 0xe9e4da, CREAM = 0xe6d6ae, ROSY = 0xd98aa6, PINK = 0xcf6f95, RED = 0xb8434f, WINE = 0x8e3355, VIOLET = 0x8b6bb8, BLUE = 0x7484c4, LILAC = 0xb094cf, PEACH = 0xe0a27c, ORANGE = 0xd98448, YELLOW = 0xdfc056;
const MIXES = [[WHITE, PINK, WINE], [ROSY, VIOLET, WHITE], [RED, ORANGE, YELLOW], [LILAC, BLUE, WHITE], [PEACH, CREAM, ROSY], [WINE, PINK, LILAC]];

const hash = (a, b, k = 0) => { const s = Math.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi, u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash(xi, zi), b = hash(xi + 1, zi), c = hash(xi, zi + 1), d = hash(xi + 1, zi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const drift = (x, z, m) => 0.62 * vnoise(x / m, z / m) + 0.38 * vnoise(x * 2.3 / m + 7.1, z * 2.3 / m - 3.3);
// a leaf's colour: r, g, b times its own (1 as the picture has it), as a number; hot > 0 towards rust, < 0 towards blue-green
const leaf = (b, hot = 0) => {
  const f = (v) => Math.max(0, Math.min(255, Math.round(v * 127)));
  return (f(b * (1 + hot)) << 16) | (f(b * (1 - 0.25 * Math.abs(hot))) << 8) | f(b * (1 - 0.7 * hot));
};

// (red, green and blue each its own times the picture's: the shader squares what is kept)
const hue = (r, g, b) => { const f = (v) => Math.min(255, Math.round(v * 127)); return (f(r) << 16) | (f(g) << 8) | f(b); };
const CRESS = hue(1.1, 2, 0.8), FRESH = hue(1.02, 2, 0.45), STRAW = hue(1.5, 1.95, 0.8), WILLOW = hue(0.95, 1.8, 0.55), BUTTER = 0xffe640, CHALK = 0xfff9e4;      // (Tapa's meadow in June)

// ------------------------------------------------------------------ shapes
function geometryOf(quads) {
  const pos = [], uv = [], nor = [], idx = [];
  for (const [p, u, n] of quads) {
    const o = pos.length / 3;
    for (let i = 0; i < 4; i++) { pos.push(...p[i]); uv.push(...u[i]); nor.push(...(Array.isArray(n[0]) ? n[i] : n)); }
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx);
  return g;
}
const FULL = [[0, 0], [1, 0], [1, 1], [0, 1]], TURNED = [[1, 0], [0, 0], [0, 1], [1, 1]];
// two upright sheets crossed, a metre wide and high, lit as the ground under them is; the second narrower, lower, set aside and
// not square to the first (as each other's mirror picture they drew a pattern of diamonds seen between the two)
function sheetShape() {
  return geometryOf([[0.3, 1, 1, 0], [1.62, 0.8, 0.86, 0.13]].map(([a, w, h, off], k) => {
    const c = Math.cos(a) * 0.5 * w, s = Math.sin(a) * 0.5 * w, x = -Math.sin(a) * off + Math.cos(a) * off * 0.6, z = Math.cos(a) * off + Math.sin(a) * off * 0.6;
    return [[[x - c, 0, z - s], [x + c, 0, z + s], [x + c, h, z + s], [x - c, h, z - s]], k ? TURNED : FULL, [0, 1, 0]];
  }));
}
// a bush a metre across and high: boughs standing out from its middle all round in three rows, each a sheet with its foot
// in the bush, lit by the way it faces; the lowest hang over the ground
function bushShape() {
  const quads = [], ring = (n, foot, tilt, size, turn) => {
    for (let k = 0; k < n; k++) {
      const a = turn + k * 6.2832 / n + 0.25 * Math.sin(k * 5.1 + n), t = tilt + 0.12 * Math.sin(k * 3.7 + n), dx = Math.cos(a), dz = Math.sin(a), w = size * (0.94 + 0.12 * Math.sin(k * 2.3));
      const up = [dx * Math.sin(t), Math.cos(t), dz * Math.sin(t)], side = [-dz, 0, dx], o = [dx * foot[0], foot[1], dz * foot[0]], q = (s, h) => [o[0] + side[0] * s * w + up[0] * h * w, o[1] + side[1] * s * w + up[1] * h * w, o[2] + side[2] * s * w + up[2] * h * w];
      const nl = [dx * 0.75, 0.62, dz * 0.75], nt = [dx * Math.sin(t) * 0.8, 0.5 + 0.5 * Math.cos(t), dz * Math.sin(t) * 0.8];
      quads.push([[q(-0.5, 0), q(0.5, 0), q(0.5, 1), q(-0.5, 1)], k % 2 ? FULL : TURNED, [nl, nl, nt, nt]]);
    }
  };
  ring(6, [0.1, -0.02], 0.62, 0.58, 0); ring(5, [0.06, 0.24], 0.5, 0.56, 0.5); ring(3, [0.03, 0.42], 0.2, 0.56, 1.1);
  return geometryOf(quads);
}
// a flat piece on a wall, and a second one a little off it, turned over
const wallShape = () => geometryOf([[[[-0.5, 0, 0.02], [0.5, 0, 0.02], [0.5, 1, 0.02], [-0.5, 1, 0.02]], FULL, [0, 0.35, 0.94]], [[[-0.42, 0.03, 0.1], [0.42, 0.03, 0.1], [0.38, 0.9, 0.07], [-0.38, 0.9, 0.07]], TURNED, [0, 0.35, 0.94]]]);

// ------------------------------------------------------------------ the one material
const HEAD = `
  attribute vec4 aP; attribute vec4 aS; attribute vec4 aT; attribute vec4 aF;
  uniform float uGT; uniform vec3 uGEye; varying float vGGone; varying float vGUp;${WINDY ? WIND_GLSL : ''}`;
const PLACE = `
  // (aP: its place and turn; aS: metres wide and high in 1/50, its cell, its reach in 2 m)
  vec3 transformed; {
    float ca = cos(aP.w), sa = sin(aP.w); vec3 q = position * vec3(aS.x, aS.y, aS.x) * 5.1;
${WINDY ? '' : `    float gust = sin(uGT * 1.3 + aP.x * 0.11 + aP.z * 0.07) + 0.5 * sin(uGT * 3.4 + aP.x * 0.7 + position.x * 3.0);
    q.xz += position.y * position.y * aT.a * 0.12 * gust * vec2(0.8, 0.5);
`}    transformed = aP.xyz + vec3(ca * q.x + sa * q.z, q.y, ca * q.z - sa * q.x);
${WINDY ? `    { float g = gustAt(aP.xz); transformed.xz += position.y * position.y * aT.a * (uWind.xy * (0.04 + 0.34 * g) + (0.04 + 0.09 * g) * vec2(sin(uGT * 3.4 + aP.x * 0.7 + position.x * 3.0), sin(uGT * 2.7 + aP.z * 0.9))); }      // (the wind that goes over the map: src/world/wind.js)
` : ''}    float rch = aS.w * 510.0; vGGone = max(smoothstep(rch * 0.8, rch, distance(aP.xyz, uGEye)), 1.0 - smoothstep(0.9, 2.4, distance(transformed, uGEye))); vGUp = position.y;
  }`;                                    // (and nothing hangs right before the camera as it goes past)
const CELL = `
  { float cl = floor(aS.z * 255.0 + 0.5), cx = mod(cl, 4.0), cy = floor(cl * 0.25);
    vMapUv = vec2((cx + 0.006 + 0.988 * uv.x) * 0.25, 1.0 - (cy + 1.0 - 0.006 - 0.988 * uv.y) / ${ROWS.toFixed(1)}); }`;
const GONE = 'if (vGGone > 0.0 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) < vGGone) discard;';
function materials(map, uniforms) {
  const m = new THREE.MeshLambertMaterial({ map, alphaTest: 0.5, side: THREE.DoubleSide });
  const bind = (sh) => { sh.uniforms.uGT = uniforms.time; sh.uniforms.uGEye = uniforms.eye; if (WINDY) sh.uniforms.uWind = WIND; };
  m.onBeforeCompile = (sh) => {
    bind(sh);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>${HEAD} varying vec3 vGT; varying vec3 vGF;`)
      .replace('#include <uv_vertex>', `#include <uv_vertex>${CELL} vGT = aT.rgb * aT.rgb * 4.0; vGF = aF.rgb * aF.rgb * (0.68 + 0.32 * aF.rgb);`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal; { float ca = cos(aP.w), sa = sin(aP.w); objectNormal = vec3(ca * normal.x + sa * normal.z, normal.y, ca * normal.z - sa * normal.x); }')
      .replace('#include <begin_vertex>', PLACE);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vGT; varying vec3 vGF; varying float vGGone; varying float vGUp;')
      .replace('#include <map_fragment>', `${GONE}
        vec4 gp = texture2D(map, vMapUv); float gk = clamp((min(gp.r, gp.b) - gp.g * 1.3) * 14.0, 0.0, 1.0);
        diffuseColor = vec4(mix(gp.rgb * vGT, vGF * max(gp.r, gp.b) * 1.7, gk) * mix(0.66, 1.0, smoothstep(0.0, 0.42, vGUp)), gp.a);`)
      // (a sheet is lit alike from both its sides: it stands for leaves that face every way)
      .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'));
  };
  m.customProgramCacheKey = () => 'town greens';
  treeTone(m, 'greens');
  const d = new THREE.MeshDepthMaterial({ map, alphaTest: 0.5, side: THREE.DoubleSide });
  d.onBeforeCompile = (sh) => {
    bind(sh);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>${HEAD}`).replace('#include <uv_vertex>', `#include <uv_vertex>${CELL}`).replace('#include <begin_vertex>', PLACE);
  };
  d.customProgramCacheKey = () => 'town greens shade';
  return { m, d };
}

// the picture with its own smaller copies under it in the file (tools/fin/blender/plants.py `save`)
async function picture(url, from) {
  const w = 1024, h = 256 * ROWS, file = await fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${url} ${r.status}`)))), list = [];
  for (let k = 0, y = 0; k < 7; y += h >> k, k++) if (k >= from) list.push(createImageBitmap(file, 0, y, w >> k, h >> k, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  const levels = await Promise.all(list), t = new THREE.Texture(levels[0]);
  t.mipmaps = levels; t.generateMipmaps = false; t.flipY = false; t.premultiplyAlpha = false;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true;
  t.userData.keepImage = true;             // (phonetex.js: its copies are its own)
  return t;
}

// ------------------------------------------------------------------ what grows on open ground: a chunk of CHUNK m
function* chunkPlants(world, zoneAt, fenced, X, Z, step, out) {
  const grass = (x, z) => world.surfaceAt(x, z) === SURFACE.GRASS;
  const free = (x, z, r) => grass(x, z) && !(r > 0.7 && fenced(x, z)) && grass(x + r, z) && grass(x - r, z) && grass(x, z + r) && grass(x, z - r) && world.kerbAt(x, z) === 0 && world.roofAt(x, z) < world.heightAt(x, z) + 0.4;
  const put = (piece, cell, x, z, w, h, col, flo = 0) => out.push(piece, cell, x, world.heightAt(x, z) - 0.04 - (FRAYED.has(cell) ? 0.035 * h : 0), z, hash(x, z, 5) * 6.283, w, h, col, flo);
  const one = (cell, x, z, k, hot = 0, flo = 0) => { const P = PLANT[cell], s = k * (0.82 + 0.36 * hash(x, z, 6)); put(SHEET, cell, x, z, P[0] * s, P[1] * s * (0.88 + 0.24 * hash(z, x, 7)), leaf(P[3] * (0.84 + 0.3 * hash(x, z, 8)), hot + 0.12 * (hash(z, x, 9) - 0.5)), flo); };
  const bush = (cell, x, z, w, h, hot = 0, flo = 0) => put(BUSH, cell, x, z, w * 1.05, h * 1.02, leaf(PLANT[cell][3] * (0.85 + 0.3 * hash(x, z, 8)), hot), flo);
  for (let a = 0; a * step < CHUNK; a++) {
    for (let b = 0; b * step < CHUNK; b++) {
      const gx = X + (a + 0.5) * step, gz = Z + (b + 0.5) * step, x = gx + (hash(gx, gz) - 0.5) * step * 1.3, z = gz + (hash(gz, gx) - 0.5) * step * 1.3, q = zoneAt(x, z);
      if (q === 0 || q === SAND) continue;
      const roll = hash(x * 1.37, z * 0.71, 1), near = drift(x, z, 9), broad = drift(x + 400, z - 90, 46);
      if (q === WET) {
        // (inland it is the bog behind the town and the ditches' edges: low tufts, no reeds)
        if (!TOWN.cityMap && z < 2400) { if (near > 0.5 && roll < 0.45 && free(x, z, 0.6)) one(MEADOW, x, z, 1.15, 0.16, WHITE); continue; }
        // the coastal meadow: closed reeds, with lanes of low grass between them and reedmace by the pools
        if (near + 0.5 * broad < 0.52) { if (roll < 0.5 && free(x, z, 0.5)) one(roll < 0.07 ? GOLDENROD : MEADOW, x, z, 1.15, 0.12, MIXES[Math.floor(broad * 6) % 6][0]); continue; }
        if (!free(x, z, 0.9)) continue;
        // (lower towards the stand's edge)
        if (roll < 0.1) one(BULRUSH, x, z, 1.1); else one(REEDS, x, z, (0.72 + 0.4 * broad + 0.2 * near) * (0.6 + 0.4 * Math.min(1, (near + 0.5 * broad - 0.52) / 0.14)), 0.08);
      } else if (q === BANK) {
        if (near < 0.42 || roll > 0.72 || !free(x, z, 0.8)) continue;
        if (roll < 0.34) one(REEDS, x, z, 0.62 + 0.3 * near); else if (roll < 0.5) one(BULRUSH, x, z, 0.85); else one(roll < 0.6 ? GOLDENROD : MEADOW, x, z, 1.1, 0, WHITE);
      } else if (q === DUNE) {
        // lyme grass in tongues out over the sand, dog roses and sea buckthorn in thickets at its back
        if (near > 0.6 && broad > 0.5) { if (roll < 0.62 && free(x, z, 0.7)) { const s = 1.1 + 0.9 * hash(z, x, 2); if (broad > 0.62) bush(BUCKTHORN, x, z, s * 1.3, s * 1.25); else bush(ROSE, x, z, s * 1.15, s * 0.8, 0, roll < 0.5 ? PINK : WHITE); } } else if (near > 0.44 && roll < 0.8 && free(x, z, 0.5)) one(LYME, x, z, 0.55 + 0.75 * near);
      } else if (q === WILD) {
        if (roll < 0.02 && broad > 0.45 && free(x, z, 1.6)) { const s = 1.5 + 1.3 * hash(z, x, 2); bush(SHRUB, x, z, s * 1.2, s, 0.1 * (broad - 0.5)); continue; }
        if (near < 0.4 || !free(x, z, 0.6)) continue;
        if (broad > 0.56 && roll < 0.8) one(GOLDENROD, x, z, 0.85 + 0.35 * near); else if (roll < 0.75) one(MEADOW, x, z, 1.15, 0.1, broad < 0.4 ? VIOLET : roll < 0.3 ? BLUE : PINK); else if (roll < 0.8) one(PLUME, x, z, 0.62, 0.15);
      } else if (q === PLOTS) {
        if (near < 0.45 || roll > 0.5 || !free(x, z, 0.7)) continue;
        const M = MIXES[Math.floor(hash(Math.floor(x / 14), Math.floor(z / 14)) * 6)], f = M[Math.floor(hash(x, z, 3) * 3)];
        if (roll < 0.12) bush(SHRUB, x, z, 1.3, 1.1); else one(roll < 0.24 ? DAHLIA : roll < 0.36 ? PHLOX : roll < 0.42 ? HOLLYHOCK : ASTER, x, z, 0.95, 0, f);
      } else if (q === PIT) {
        // Tapa's autocross track in its old sand pit: rough grass in June, winter cress in yellow drifts, young willows on the heaps
        const own = (piece, cell, k, col, flo = 0) => { const P = PLANT[cell], s = k * (0.82 + 0.36 * hash(x, z, 6)); put(piece, cell, x, z, P[0] * s, P[1] * s * (0.88 + 0.24 * hash(z, x, 7)), col, flo); };
        if (roll < 0.022) { if (broad > 0.42 && free(x, z, 1.2)) own(BUSH, roll < 0.013 ? FINE : SHRUB, 0.9 + 1.5 * hash(z, x, 2), WILLOW); continue; }
        if (near < 0.2 || !free(x, z, 0.45)) continue;
        if (near > 0.54 && broad > 0.48 && roll < 0.72) own(SHEET, roll < 0.42 ? GOLDENROD : MEADOW, 0.62 + 0.4 * near, roll < 0.42 ? CRESS : FRESH, BUTTER);
        else if (roll < 0.66) own(SHEET, MEADOW, 1.05 + 0.6 * near, FRESH, roll < 0.4 ? BUTTER : CHALK);
        else if (roll < 0.86) own(SHEET, LYME, 0.5 + 0.3 * near, STRAW);
        else if (roll < 0.9) own(SHEET, REEDS, 0.34 + 0.1 * near, FRESH);
      } else if (TOWN.inland && q === BOG) {
        // the Emajõgi's flood meadows: tall sedge in broad stands, reeds where it is wettest, low flowers between
        if (near < 0.34 || !free(x, z, 0.6)) continue;
        if (broad > 0.55 && roll < 0.6) one(roll < 0.06 ? BULRUSH : REEDS, x, z, 0.52 + 0.3 * near, 0.1); else if (roll < 0.4) one(LYME, x, z, 0.75 + 0.4 * near, -0.05); else if (roll < 0.66) one(roll < 0.44 ? GOLDENROD : MEADOW, x, z, 1.1, 0.08, roll < 0.55 ? WHITE : PINK);
      } else if (TOWN.cityMap && q === BOG) {
        if (near > 0.44 && roll < 0.55 && free(x, z, 0.6)) one(roll < 0.05 ? BULRUSH : MEADOW, x, z, roll < 0.05 ? 0.8 : 1.2, 0.16, WHITE);
      } else if (TOWN.cityMap && q === BUSHES) {
        // a thicket: one kind over some twenty metres, its height drifting, grass at its open places
        if (near < 0.36) { if (roll < 0.4 && free(x, z, 0.5)) one(MEADOW, x, z, 1.2, 0.08, WHITE); continue; }
        if (roll > 0.66 || !free(x, z, 0.9)) continue;
        const kind = hash(Math.floor(x / 21), Math.floor(z / 21), 4), s = 1.5 + 1.3 * broad + 0.7 * hash(z, x, 2);
        bush(kind < 0.62 ? SHRUB : kind < 0.8 ? FINE : ROSE, x, z, s * 1.2, kind < 0.62 ? s : s * 0.75, 0.16 * (broad - 0.5), kind < 0.8 ? 0 : roll < 0.4 ? PINK : WHITE);
      } else if ((TOWN.cityMap || TOWN.inland) && q === WOOD) {
        // under the trees: young bushes here and there, thin tufts between them
        if (roll < 0.05 && broad > 0.4) { if (free(x, z, 1)) { const s = 0.9 + 1.1 * hash(z, x, 2); bush(roll < 0.036 ? SHRUB : FINE, x, z, s * 1.15, s, 0.05); } } else if (near > 0.56 && roll < 0.3 && free(x, z, 0.5)) one(MEADOW, x, z, 0.95, 0.06, WHITE);
      } else if (q === GRAVES) {
        if (roll < 0.06 && free(x, z, 0.8)) bush(roll < 0.035 ? CONIFER : FINE, x, z, 0.8, 1.2 + hash(z, x, 2)); else if (roll < 0.12 && free(x, z, 0.6)) one(ASTER, x, z, 0.7, 0, MIXES[Math.floor(roll * 97) % 6][0]);
      } else if (q === PARK) {
        // a park's lawn: shrubs in groups of a kind, and a strip left to flower where the noise says so
        if (broad > 0.6 && near > 0.4) { if (roll < 0.9 && free(x, z, 0.6)) one(MEADOW, x, z, 1.15 + 0.35 * near, 0.04, near > 0.62 ? BLUE : PINK); continue; }
        // (Tallinn's lawns run between its blocks of flats: more such groups, and low tufts with white flowers the mower left)
        if (TOWN.cityMap && near > 0.42 && near < 0.6 && roll < 0.16) { if (free(x, z, 0.4)) one(MEADOW, x, z, 0.5, 0.02, WHITE); continue; }
        if (broad < (TOWN.cityMap ? 0.46 : 0.36) && near > (TOWN.cityMap ? 0.62 : 0.66) && roll < 0.55 && free(x, z, 1.1)) { const kind = Math.floor(hash(Math.floor(x / 22), Math.floor(z / 22), 4) * 4), s = 0.9 + 0.8 * hash(z, x, 2); bush([SHRUB, FINE, ROSE, FINE][kind], x, z, s * 1.25, s, kind === 3 ? 0.5 : 0, [0, 0, PINK, 0][kind]); }
      }
    }
    if (jobs.late()) yield;
  }
}

// ------------------------------------------------------------------ a flower bed as the city's map outlines it (Tallinn)
// b: { p: its outline x, z ..., look: a number of its own }. Six ways of planting, in rows along its longest side: roses with a low
// edge, perennials in drifts, clipped shrubs in blocks of colour, annuals in stripes, tall grasses over asters, hydrangeas
function* bedPlants(world, b, phone, out) {
  const { p, look } = b, n = p.length / 2, M = MIXES[(look >> 3) % 6], big = b.area > 220, style = big ? [0, 2, 4, 2][look % 4] : look % 6;
  let ux = 1, uz = 0, most = 0;
  for (let i = 0, j = n - 1; i < n; j = i++) { const dx = p[i * 2] - p[j * 2], dz = p[i * 2 + 1] - p[j * 2 + 1], L = Math.hypot(dx, dz); if (L > most) { most = L; ux = dx / L; uz = dz / L; } }
  // inside its outline: how far from the edge (m), or -1
  const deep = (x, z) => {
    let on = false, d = 1e9;
    for (let i = 0, j = n - 1; i < n; j = i++) {
      const ax = p[j * 2], az = p[j * 2 + 1], ex = p[i * 2] - ax, ez = p[i * 2 + 1] - az, t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))), qx = x - ax - ex * t, qz = z - az - ez * t;
      if ((az > z) !== (p[i * 2 + 1] > z) && x < ax + ex * (z - az) / ez) on = !on;
      d = Math.min(d, qx * qx + qz * qz);
    }
    return on ? Math.sqrt(d) : -1;
  };
  const put = (piece, cell, x, z, w, h, col, flo) => out.push(piece, cell, x, world.heightAt(x, z) - 0.04, z, hash(x, z, 5) * 6.283, w, h, col, flo);
  const sheet = (cell, x, z, k, flo, hot = 0) => { const P = PLANT[cell], s = k * (0.86 + 0.28 * hash(x, z, 6)); put(SHEET, cell, x, z, P[0] * s, P[1] * s, leaf(P[3] * (0.86 + 0.28 * hash(z, x, 8)), hot), flo); };
  const bush = (cell, x, z, w, h, flo = 0, hot = 0) => put(BUSH, cell, x, z, w * (0.95 + 0.14 * hash(x, z, 6)), h * (0.92 + 0.16 * hash(z, x, 7)), leaf(PLANT[cell][3] * (0.86 + 0.24 * hash(x, z, 8)), hot), flo);
  const step = [0.86, 0.56, 0.78, 0.54, 0.62, 0.95][style] * (big ? 1.25 : 1) * (phone ? 1.4 : 1), R = b.r + step;
  for (let v = -R; v < R; v += step) {
    for (let u = -R; u < R; u += step) {
      const j = Math.round(v / step), a = u + (j & 1 ? step / 2 : 0) + (hash(u * 3.1 + b.x, v * 2.7 + b.z) - 0.5) * step * (style === 2 ? 0.25 : 0.6), x = b.x + ux * a - uz * v, z = b.z + uz * a + ux * v, d = deep(x, z);
      if (d < 0.22 || world.kerbAt(x, z) > 0 || world.surfaceAt(x, z) === SURFACE.WATER || world.roofAt(x, z) > world.heightAt(x, z) + 0.4) continue;
      const r = hash(x, z, 4), edge = d < 0.75, own = vnoise(x / 2.4 + look, z / 2.4), band = hash(Math.floor((u + R) / 3.4), look, 2);
      if (style === 0) { if (edge && !big) sheet(BORDER, x, z, 0.95, M[2]); else bush(ROSE, x, z, 1.25, 0.85, own > 0.62 ? M[1] : M[0]); }
      else if (style === 1) {
        const k = Math.floor(own * 6.99);
        if (edge) sheet(r < 0.5 ? ASTER : BORDER, x, z, 0.95, M[k % 3]); else sheet([PHLOX, DAHLIA, ASTER, PLUME, PHLOX, HOSTA, GOLDENROD][k], x, z, k === 3 ? 0.55 : 0.95, M[(k + 1) % 3]);
      } else if (style === 2) { const hot = band < 0.4 ? 0 : band < 0.7 ? 0.6 : -0.12; if (r > 0.965 && !edge) bush(CONIFER, x, z, 0.9, 1.5); else bush(FINE, x, z, 1.4, 0.6 + 0.3 * band + (big ? 0.25 : 0), 0, hot); }
      else if (style === 3) sheet(edge ? ASTER : BORDER, x, z, edge ? 0.8 : 1.05, edge ? WHITE : M[Math.floor((v + R) / 1.3) % 3]);
      else if (style === 4) { if (own > 0.56 && r < 0.5 && !edge) sheet(PLUME, x, z, 0.72, 0, 0.1); else if (r < 0.75) sheet(own > 0.34 ? ASTER : GOLDENROD, x, z, own > 0.34 ? 0.95 : 0.6, own > 0.34 ? M[1] : YELLOW); }
      else if (edge) sheet(HOSTA, x, z, 0.8, WHITE); else bush(HYDRANGEA, x, z, 1.45, 1, own > 0.55 ? (M[1] === ORANGE ? ROSY : M[1]) : M[0] === RED ? WHITE : M[0]);      // (none is orange)
    }
    if (jobs.late()) yield;
  }
}

// ------------------------------------------------------------------ a house's garden
const SC = 80, MID = 320;                        // (a corner's figures: 1.25 cm from the square's middle, as in houses.js)
const GARDEN = new Set([KIND.timber, KIND.cottage, KIND.stonetimber, KIND.modernwood, KIND.modern, KIND.plaster]);
function housePlants(world, zoneAt, fenced, s, D, rows, row0, H, out) {
  const o = (row0 + D.h32[H.h * 3 + 2]) * 32, rec = rows[o + 3], seed = hash(H.x, H.z), modern = rec === KIND.funkis && H.r < 17, home = (GARDEN.has(rec) && H.r < 15) || modern, flats = rec === KIND.block || rec === KIND.silicate || rec === KIND.element, X = s.x0 + MID, Z = s.z0 + MID;
  if ((!home && !flats && rec !== KIND.classic && rec !== KIND.redbrick && rec !== KIND.office) || zoneAt(H.x, H.z) === KEPT) return;
  const y0 = D.h16[H.h * 4] * 0.01, M = MIXES[Math.floor(seed * 5.99)], style = Math.floor(hash(H.z, H.x, 1) * 8), f = (x, z) => M[Math.floor(hash(x, z, 3) * 2.99)];
  const grass = (x, z) => world.surfaceAt(x, z) === SURFACE.GRASS && world.kerbAt(x, z) === 0, clear = (x, z, r) => grass(x, z) && grass(x + r, z) && grass(x - r, z) && grass(x, z + r) && grass(x, z - r);
  const sheet = (cell, x, z, k, yaw, flo = 0, hot = 0) => { const P = PLANT[cell], v = k * (0.86 + 0.28 * hash(x, z, 6)); out.push(SHEET, cell, x, world.heightAt(x, z) - 0.03, z, yaw, P[0] * v, P[1] * v, leaf(P[3] * (0.86 + 0.28 * hash(x, z, 8)), hot), flo); };
  const bush = (cell, x, z, w, h, flo = 0, hot = 0) => out.push(BUSH, cell, x, world.heightAt(x, z) - 0.03, z, hash(x, z, 5) * 6.283, w * 1.05, h * 1.02, leaf(PLANT[cell][3] * (0.86 + 0.28 * hash(x, z, 8)), hot), flo);
  let vines = 0, pl = 0;
  if (modern) while (pl < D.plates && D.p16[pl * 5 + 4] < H.w0) pl++;
  for (let w = H.w0; w < H.w1; w++) {
    const a = w * 7, b = w * 5, st = D.w8[b + 3], p0 = pl;
    if (modern) while (pl < D.plates && D.p16[pl * 5 + 4] === w) pl++;
    if (st & DORMER || D.w16[a + 6] > 90) continue;                       // (a dormer, a wall that stands on another roof)
    const ax = X + D.w16[a] / SC, az = Z + D.w16[a + 1] / SC, dx = (D.w16[a + 2] - D.w16[a]) / SC, dz = (D.w16[a + 3] - D.w16[a + 1]) / SC, L = Math.hypot(dx, dz) || 1, ux = dx / L, uz = dz / L, nx = -uz, nz = ux, yaw = Math.atan2(nx, nz), top = D.w16[a + 4] * 0.01;
    if (L < 1.8 || top < 1.8) continue;
    const nc = D.w8[b], door = D.w8[b + 2], cw = (L - 2 * EDGE) / (nc || 1), h = hash(ax + az, L, 2);
    // how far a place along the wall is from the nearest of its doors
    const toDoor = (u) => { const i = Math.floor((u - EDGE) / cw); let d = 99; for (let k = i - 1; k <= i + 1; k++) if (nc && door < nc && (k === door || (k >= 0 && k < nc && further(k, door, nc, st, rec, cw)))) d = Math.min(d, Math.abs(u - EDGE - (k + 0.5) * cw)); return d; };
    if (modern) {
      // a new house's bed is one plant in a straight row (plumes, clipped balls, low green, dwarf pines), and none before its glass, its doors and its garage
      if (h > 0.6 || L < 2.6) continue;
      const kind = style & 3, gap = kind === 0 ? 0.95 : kind === 3 ? 1.6 : 1.1;
      for (let u = 0.7; u < L - 0.5; u += gap) {
        let shut = false;
        for (let i = p0; i < pl && !shut; i++) { const q = i * 5, c = D.p8[i * 2] & 15; shut = c !== PLATE.panel && (c === PLATE.door || c === PLATE.garage || D.p16[q + 2] < 70) && u > D.p16[q] / 100 - 0.7 && u < D.p16[q + 1] / 100 + 0.7; }
        const x = ax + ux * u + nx * 0.62, z = az + uz * u + nz * 0.62;
        if (shut || zoneAt(x, z) === KEPT || !grass(x, z) || !grass(x + nx * 0.6, z + nz * 0.6) || Math.abs(world.heightAt(x, z) - y0) > 1.6) continue;
        if (kind === 0) sheet(PLUME, x, z, 0.62, yaw + hash(x, z, 4) - 0.5);
        else if (kind === 1) bush(FINE, x, z, 0.85, 0.75, 0, seed > 0.7 ? 0.4 : 0);
        else if (kind === 2) { sheet(HOSTA, x, z, 0.95, yaw, WHITE); sheet(ASTER, x + ux * 0.5, z + uz * 0.5, 0.8, yaw, VIOLET); }
        else bush(CONIFER, x, z, 1.0, 0.8 + 0.3 * hash(x, z, 4));
      }
      continue;
    }
    // a vine up a wall: a bare gable first, the old masonry most
    if (!WALLS.grown && vines < 1 && L > 3 && top > 3 && seed > (rec === KIND.classic || rec === KIND.redbrick ? 0.72 : home ? 0.88 : 0.95) && (nc < 2 || h > 0.8)) {
      vines++;
      const n = Math.max(1, Math.min(3, Math.floor(L / 2.6))), red = hash(H.z, H.x, 7);
      for (let k = 0; k < n; k++) {
        const u = L * (k + 0.5) / n, x = ax + ux * u, z = az + uz * u, hh = Math.min(top - 0.3, (0.62 + 0.38 * hash(k, seed, 1)) * Math.min(top, 6.5)), ww = Math.min(L / n * 1.25, 3.4);
        if (toDoor(u) < ww * 0.5 + 0.4) continue;
        out.push(WALL, VINE, x + nx * 0.03, y0 - 0.1, z + nz * 0.03, yaw, ww, hh, leaf(PLANT[VINE][3], red > 0.5 ? 0.35 : 0), 0);
      }
      continue;
    }
    if (h > (home ? 0.8 : 0.4) || L < 2.2) continue;
    // the bed along the wall: a row 0.6 m off it, before it lower things
    const shade = nz < -0.5, kind = flats || rec === KIND.office ? 6 : shade && style !== 2 ? 5 : style, gap = kind === 1 ? 1.05 : kind === 6 ? 0.8 : kind === 2 ? 1.15 : 0.62;
    for (let u = 0.5 + gap * 0.3; u < L - 0.4; u += gap * (0.9 + 0.2 * hash(u, seed, 2))) {
      if (toDoor(u) < 1.25) continue;
      const off = 0.52 + 0.14 * hash(u, seed, 3), x = ax + ux * u + nx * off, z = az + uz * u + nz * off, r = hash(x, z, 4), fx = x + nx * 0.42, fz = z + nz * 0.42;
      if (zoneAt(x, z) === KEPT || !grass(x, z) || !grass(fx + nx * 0.4, fz + nz * 0.4) || Math.abs(world.heightAt(x, z) - y0) > 1.6) continue;
      if (kind === 1) { bush(HYDRANGEA, x, z, 1.15 + 0.3 * r, 0.9 + 0.35 * r, M[0] === RED ? WHITE : M[Math.floor(seed * 40) % 2]); continue; }
      if (kind === 2) { bush(ROSE, x, z, 1.0 + 0.3 * r, 0.85 + 0.4 * r, f(x, z)); if (r < 0.6) sheet(ASTER, fx + nx * 0.2, fz + nz * 0.2, 0.7, yaw, VIOLET); continue; }
      if (kind === 5) { sheet(HOSTA, x, z, 0.95 + 0.3 * r, yaw, LILAC); if (r < 0.4) sheet(HOSTA, fx, fz, 0.8, yaw + 1, WHITE); continue; }
      if (kind === 6) { if (hash(Math.floor(u / 7), seed) < 0.72) bush(flats && seed < 0.3 ? ROSE : FINE, x + nx * 0.15, z + nz * 0.15, 1.3, 0.75 + 0.35 * seed, ROSY, seed > 0.8 ? 0.45 : 0); continue; }
      if (kind === 7) { if (r < 0.5) bush(r < 0.2 ? CONIFER : FINE, x, z, 0.8, 0.8 + r, 0, r > 0.4 ? 0.4 : 0); else sheet(PLUME, x, z, 0.6 + 0.2 * r, yaw); continue; }
      // a cottage's border: tall ones at the wall, middling and low ones before them
      sheet(r < 0.3 && top > 2.4 ? HOLLYHOCK : r < 0.56 ? PHLOX : r < 0.8 ? DAHLIA : PLUME, x, z, r < 0.3 ? 0.9 : r < 0.8 ? 0.95 : 0.55, yaw + (r - 0.5), f(x, z));
      sheet(hash(x, z, 9) < 0.45 ? ASTER : BORDER, fx, fz, 0.9, yaw + (r - 0.5) * 0.6, f(fx, fz));
    }
  }
  // the yard round a small house: a few shrubs of the garden's own kinds, clear of its walls and its neighbours'
  if (!home) return;
  for (let k = 0; k < 11; k++) {
    const a = 6.283 * hash(seed * 90, k, 1), d = H.r + 1.4 + 7.5 * hash(seed * 90, k, 2), x = H.x + Math.cos(a) * d, z = H.z + Math.sin(a) * d, r = hash(x, z, 4), q = zoneAt(x, z);
    if (q !== HOME && q !== 0 && q !== PLOTS) continue;
    if (!clear(x, z, 1.5) || fenced(x, z) || world.roofAt(x, z) > world.heightAt(x, z) + 0.4 || world.roofAt(x + 1.2, z + 1.2) > world.heightAt(x, z) + 0.4 || world.roofAt(x - 1.2, z - 1.2) > world.heightAt(x, z) + 0.4) continue;
    if (modern) {
      if (k > 6) break;
      if (r < 0.34) bush(CONIFER, x, z, 0.8, 1.2 + 1.5 * hash(z, x, 2)); else if (r < 0.58) sheet(PLUME, x, z, 0.8, a); else if (r < 0.8) bush(FINE, x, z, 1.0, 0.85, 0, r > 0.72 ? 0.45 : 0); else bush(SHRUB, x, z, 1.7, 1.9);
      continue;
    }
    if (r < 0.3) { const v = 1.5 + 1.0 * hash(z, x, 2); bush(SHRUB, x, z, v * 1.1, v, 0, hash(x, z, 7) > 0.82 ? 0.75 : 0); }
    else if (r < 0.5) bush(FINE, x, z, 1.3 + r, 1.0 + r, 0, r > 0.44 ? 0.5 : 0);
    else if (r < 0.64) bush(HYDRANGEA, x, z, 1.35, 1.15, M[0] === RED ? WHITE : M[0]);
    else if (r < 0.76) bush(CONIFER, x, z, 0.85, 1.3 + 1.3 * hash(z, x, 2));
    else if (r < 0.86) bush(ROSE, x, z, 1.2, 1.0, f(x, z));
    else sheet(PLUME, x, z, 0.8, a);
  }
}

// ------------------------------------------------------------------ near the car
// houses: the town's recipes (src/world/tartu/houses.js createTartuHouses: has, ask, rows, first)
// lamps(fn): fn(x, y, z, yaw) for each lamp post of the map squares that are in (props.js), for the baskets of petunias
export function createGreens(scene, world, houses, { phone = false, shadows = true, send = null, lamps = null } = {}) {
  if (!GREENS || typeof createImageBitmap !== 'function') return null;
  greenSquares(world);
  const REACH = phone ? 0.52 : 1, FAR = 120 * REACH, room = phone ? [1500, 420, 40] : [6500, 2100, 160], uniforms = { time: { value: 0 }, eye: { value: new THREE.Vector3() } };
  const chunks = new Map(), known = new Map(), pieces = [];
  let state = 0, got = null, lx = 1e9, lz = 1e9, filling = false, come = 0;
  world.onSectorLoad(() => { come ||= performance.now(); });
  // (the map square at a spot, the last one kept: the land's kinds and the fences are each square's own)
  const SIDE = world.meta.sector.size;
  let here = null, org = null;
  const squareAt = (x, z) => {
    if (here !== null && x >= here.x0 && x < here.x0 + SIDE && z >= here.z0 && z < here.z0 + SIDE) return here;
    if (org === null) { const [o] = world.sectors.values(); org = [o.x0 - o.sx * SIDE, o.z0 - o.sz * SIDE]; }
    return (here = world.sectors.get((Math.floor((x - org[0]) / SIDE) + 512) * 4096 + Math.floor((z - org[1]) / SIDE) + 512) ?? null);      // (data.js `key`)
  };
  const zoneAt = (x, z) => { const s = squareAt(x, z), v = s?.green?.v; return v ? v[Math.floor((z - s.z0) / GC) * CELLS + Math.floor((x - s.x0) / GC)] : 0; };

  function* build() {
    const t0 = performance.now();
    while (got.ok === undefined && performance.now() - t0 < 120000) yield 'wait';
    if (!got.ok) return;
    jobs.upload(got.tex); send?.(got.tex); yield;
    const { m, d } = materials(got.tex, uniforms);
    for (const [k, make] of [sheetShape, bushShape, wallShape].entries()) {
      const g = make(), cap = room[k], aP = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4), bytes = () => new THREE.InstancedBufferAttribute(new Uint8Array(cap * 4), 4, true), aS = bytes(), aT = bytes(), aF = bytes();
      for (const [name, at] of [['aP', aP], ['aS', aS], ['aT', aT], ['aF', aF]]) { at.setUsage(THREE.DynamicDrawUsage); g.setAttribute(name, at); }
      g.instanceCount = 0;
      const mesh = new THREE.Mesh(g, m);
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
      mesh.name = `${TOWN.name} greens ${['sheets', 'bushes', 'walls'][k]}`; mesh.matrixAutoUpdate = false; mesh.receiveShadow = true;
      mesh.castShadow = shadows && k === BUSH; if (mesh.castShadow) mesh.customDepthMaterial = d;
      mesh.userData.shadowStill = true; mesh.userData.noOcc = true;           // (filled again as the car goes: that is no moving thing)
      haze.inAside(mesh, false);
      mesh.onBeforeRender = (r, sc, cam) => { uniforms.eye.value.setFromMatrixPosition(cam.matrixWorld); };
      const p = { mesh, g, cap, aP, aS, aT, aF, n: 0, lead: 0, shade: 0, all: 0 };
      // (the nearest first, so what can cast into the sun's shadow box leads the list: src/world/partkit.js)
      if (mesh.castShadow) { mesh.onBeforeShadow = () => { p.all = g.instanceCount; g.instanceCount = Math.min(p.all, p.shade); }; mesh.onAfterShadow = () => { g.instanceCount = p.all; }; }
      pieces.push(p); scene.add(mesh);
      yield;
    }
    state = 2;
  }

  // the houses of a map square, each with its garden worked out when the car first comes near
  function housesOf(s) {
    const key = `${s.sx}_${s.sz}`;
    if (!houses.has(key) || s.green === null) return { l: [] };
    const f = houses.ask(key);
    if (!f || !f.done || (f.D && !f.own)) return null;
    const D = f.D, l = [];
    if (!D) return { l };
    const first = new Int32Array(D.houses + 1).fill(-1);
    for (let i = D.walls - 1; i >= 0; i--) first[D.w16[i * 7 + 5]] = i;
    first[D.houses] = D.walls;
    for (let h = D.houses - 1; h >= 0; h--) if (first[h] < 0) first[h] = first[h + 1];
    for (let h = 0; h < D.houses; h++) {
      if (f.own[h] || first[h] === first[h + 1]) continue;
      const x = s.x0 + D.h16[h * 4 + 2] * 0.05, z = s.z0 + D.h16[h * 4 + 3] * 0.05;
      let r = 0;
      for (let w = first[h]; w < first[h + 1]; w++) r = Math.max(r, Math.hypot(s.x0 + MID + D.w16[w * 7] / SC - x, s.z0 + MID + D.w16[w * 7 + 1] / SC - z));
      l.push({ x, z, r, h, w0: first[h], w1: first[h + 1], items: null });
    }
    return { l, D, row0: houses.first[key] };
  }
  // (where any fence or hedge runs, in cells of 2 m, a bit each: no shrub is planted into one)
  const fenced = (x, z) => {
    const f = squareAt(x, z)?.green?.grid;
    if (!f) return false;
    for (let k = 0; k < 4; k++) { const a = Math.floor((x - f.x0 + (k & 1 ? 0.8 : -0.8)) / 2), b = Math.floor((z - f.z0 + (k & 2 ? 0.8 : -0.8)) / 2), c = a + b * f.w; if (a >= 0 && b >= 0 && a < f.w && b < f.w && f.on[c >> 3] >> (c & 7) & 1) return true; }
    return false;
  };
  // a square's hedges: each stretch between two of its points in the chunk its middle stands in; its lines into the cells F
  function* hedgesIn(lines, F, hedges) {
    for (const L of lines) {
      for (let i = 0; i + 5 < L.p.length; i += 3) {
        const x = L.p[i], z = L.p[i + 1], n = Math.ceil(Math.hypot(L.p[i + 3] - x, L.p[i + 4] - z));
        for (let k = 0; k <= n; k++) { const a = Math.floor((x + (L.p[i + 3] - x) * k / n - F.x0) / 2), b = Math.floor((z + (L.p[i + 4] - z) * k / n - F.z0) / 2), c = a + b * F.w; if (a >= 0 && b >= 0 && a < F.w && b < F.w) F.on[c >> 3] |= 1 << (c & 7); }
      }
      if (L.kind !== HEDGE) continue;
      const q = posts(L.p, 6), seed = hash(q[0][0], q[0][1], 2);
      for (let i = 0; i + 1 < q.length; i++) {
        const a = q[i], b = q[i + 1], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, key = Math.floor(mx / CHUNK) * 4096 + Math.floor(mz / CHUNK);
        if (mx < F.x0 || mz < F.z0 || mx >= F.x0 + F.w * 2 || mz >= F.z0 + F.w * 2) continue;       // (its neighbour's)
        let l = hedges.get(key); if (!l) hedges.set(key, (l = []));
        l.push(a[0], a[1], a[2], b[0], b[1], b[2], L.x / 50, seed, L.cell === undefined ? -1 : L.cell + (L.sure ? 64 : 0));       // (sure: set by hand where it stands, close to a wall)
      }
      if (jobs.late()) yield;
    }
  }
  // a map square's own: its hedges by chunks, its beds and single bushes with where they stand
  function* ofSquare(s, I) {
    const G = s.green;
    I.hedges = new Map(); I.beds = [];
    if (G.lines.length) { const g = { x0: s.x0, z0: s.z0, w: CELLS * 2, on: new Uint8Array(CELLS * CELLS * 4 >> 3) }; yield* hedgesIn(G.lines, g, I.hedges); G.grid = g; }
    for (const { p, look } of G.beds) {
      let ax = 1e9, az = 1e9, bx = -1e9, bz = -1e9, area = 0;
      for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) { ax = Math.min(ax, p[i]); bx = Math.max(bx, p[i]); az = Math.min(az, p[i + 1]); bz = Math.max(bz, p[i + 1]); area += (p[j] - p[i]) * (p[j + 1] + p[i + 1]) / 2; }
      I.beds.push({ x: (ax + bx) / 2, z: (az + bz) / 2, r: Math.hypot(bx - ax, bz - az) / 2, p, look, area: Math.abs(area), items: null });
    }
    I.single = new Map();
    for (let i = 0, B = G.bushes; i < B.length; i += 4) { const key = Math.floor(B[i] / CHUNK) * 4096 + Math.floor(B[i + 1] / CHUNK); if (!I.single.has(key)) I.single.set(key, []); I.single.get(key).push(i); }
    // (plants set by hand, greenfile.js handGreen)
    if (G.plants) { I.hand = new Map(); for (const p of G.plants) { const key = Math.floor(p[1] / CHUNK) * 4096 + Math.floor(p[2] / CHUNK); if (!I.hand.has(key)) I.hand.set(key, []); I.hand.get(key).push(p); } }
  }
  function handPlants(l, out) {
    for (const [cell, x, z, wide, high, up, flower] of l) {
      const r = hash(x, z, 4);
      out.push(LUMPS.has(cell) ? BUSH : SHEET, cell, x, world.heightAt(x, z) + (up || -0.05), z, r * 6.283, wide, high, leaf(PLANT[cell][3] * (0.86 + 0.28 * r)), flower);
    }
  }
  // the single bushes of a chunk: an evergreen low and wide or a slim one, a leafy one of the kinds people plant alone
  function lonePlants(B, at, out) {
    for (const i of at) {
      const x = B[i], z = B[i + 1], h = B[i + 2], r = hash(x, z, 4), cell = B[i + 3] ? (r < 0.5 ? SHRUB : r < 0.75 ? HYDRANGEA : ROSE) : h > 1.4 || r < 0.4 ? CONIFER : FINE;
      if (world.roofAt(x, z) > world.heightAt(x, z) + 0.4 || world.kerbAt(x, z) > 0) continue;
      out.push(BUSH, cell, x, world.heightAt(x, z) - 0.05, z, r * 6.283, Math.min(5, cell === CONIFER ? 0.7 + h * 0.35 : h * 1.25), Math.min(5, h), leaf(PLANT[cell][3] * (0.86 + 0.28 * r)), cell === ROSE || cell === HYDRANGEA ? MIXES[Math.floor(r * 23) % 6][1] : 0);
    }
  }
  // one chunk's hedges: bushes of one kind side by side, closed as a clipped hedge is, each a little its own
  function hedgePlants(l, out, cityMap) {
    for (let i = 0; i < l.length; i += 9) {
      const ax = l[i], az = l[i + 1], L = Math.hypot(l[i + 3] - ax, l[i + 4] - az), wide = Math.max(0.95, l[i + 6] * 1.25), seed = l[i + 7], tall = Math.max(l[i + 2], l[i + 5]);
      const sure = l[i + 8] > 63, cell = l[i + 8] >= 0 ? l[i + 8] & 63 : tall > 1.9 && seed < 0.45 ? SHRUB : seed < 0.4 ? CONIFER : FINE, hot = seed > 0.9 ? 0.5 : 0, step = Math.min(1.5, wide * 0.62) * (phone ? 1.35 : 1), n = Math.max(1, Math.round(L / step));
      for (let k = 0; k < n; k++) {
        const f = (k + 0.5) / n, x = ax + (l[i + 3] - ax) * f, z = az + (l[i + 4] - az) * f;
        // (Tallinn's stand where the city's map has them, beside its streets and never on one: the grid's metre may be half road)
        if (!sure && ((!cityMap && world.surfaceAt(x, z) === SURFACE.PAVED) || world.roofAt(x, z) > world.heightAt(x, z) + 0.4)) continue;
        out.push(BUSH, cell, x, world.heightAt(x, z) - 0.05, z, hash(x, z, 5) * 6.283, wide * (0.95 + 0.2 * hash(z, x, 3)), Math.min(4.8, l[i + 2] + (l[i + 5] - l[i + 2]) * f + 0.12), leaf(PLANT[cell][3] * (0.8 + 0.2 * hash(x, z, 8)), hot), 0);
      }
    }
  }

  // two balls of petunias on each lamp post of the old town and the resort's streets, 3 m up, as the town hangs them
  const baskets = [], inTown = (x, z) => TOWN.baskets.some(([x0, z0, x1, z1]) => x > x0 && x < x1 && z > z0 && z < z1);
  const basket = (x, y, z, yaw) => {
    const M = MIXES[TOWN.basketMix ?? Math.floor(hash(Math.floor(x / 90), Math.floor(z / 90)) * 5.99)], P = PLANT[PETUNIA], c = Math.cos(yaw + 1.571), n = Math.sin(yaw + 1.571);
    for (const e of [-1, 1]) baskets.push(SHEET, PETUNIA, x + n * 0.42 * e, y + 2.75, z + c * 0.42 * e, hash(x, z, e + 3) * 6.283, P[0] * 0.95, P[1] * 0.95, leaf(P[3]), M[e < 0 ? 0 : 1]);
  };
  const near = [];
  const sectorOf = (x, z) => { const S = world.meta.sector.size; for (const s of world.sectors.values()) if (x >= s.x0 && x < s.x0 + S && z >= s.z0 && z < s.z0 + S) return s; return null; };
  // (a square's thousands of houses gone over in a plain function: how many stand within `far`, in `hits`, their distances in `hitD`)
  const hits = [], hitD = [];
  function within(l, cx, cz, far) {
    let n = 0;
    for (let i = 0; i < l.length; i++) {
      const h = l[i], x = h.x - cx, z = h.z - cz, d = Math.sqrt(x * x + z * z) - h.r;
      if (d > far) { if (d > far * 2 && h.items !== null) h.items = null; continue; }
      hits[n] = h; hitD[n++] = d;
    }
    return n;
  }
  function* fill(cx, cz) {
    const S = world.meta.sector.size, far = FAR + STEP;
    near.length = 0;
    yield* world.roofSteps(cx, cz, far);
    for (const [k, s] of world.sectors) {
      if (s.state !== 'ready' || cx < s.x0 - far || cx > s.x0 + S + far || cz < s.z0 - far || cz > s.z0 + S + far) { known.delete(k); continue; }
      let I = known.get(k);
      if (!I || I.of !== s) { s.greens = k; I = { of: s, houses: null }; known.set(k, I); }
      if (s.green === undefined) { come ||= performance.now(); continue; }
      if (s.green !== null && !I.beds) yield* ofSquare(s, I);
      for (const b of I.beds ?? []) {
        const d = Math.hypot(b.x - cx, b.z - cz) - b.r;
        if (d > far) { if (d > far * 2) b.items = null; continue; }
        if (b.items === null) { const a = []; yield* bedPlants(world, b, phone, a); b.items = Float64Array.from(a); }
        if (b.items.length) near.push([d, b.items]);
      }
      if (!I.houses && s.buildings?.nv) { I.houses = housesOf(s); if (!I.houses) come ||= performance.now(); if (jobs.late()) yield; }
      const hl = I.houses?.l ?? [], hn = hl.length ? within(hl, cx, cz, far) : 0;
      for (let q = 0; q < hn; q++) {
        const h = hits[q], d = hitD[q];
        if (h.items === null) { const a = []; housePlants(world, zoneAt, fenced, s, I.houses.D, houses.rows(), I.houses.row0, h, a); h.items = Float64Array.from(a); if (jobs.late()) yield; }
        if (h.items.length) near.push([d, h.items]);
      }
    }
    const c0 = Math.floor((cx - far) / CHUNK), c1 = Math.floor((cx + far) / CHUNK), d0 = Math.floor((cz - far) / CHUNK), d1 = Math.floor((cz + far) / CHUNK);
    for (const [key, c] of chunks) if (Math.hypot(c.x - cx, c.z - cz) > far * 2 + CHUNK) chunks.delete(key);
    for (let a = c0; a <= c1; a++) {
      for (let b = d0; b <= d1; b++) {
        const X = a * CHUNK, Z = b * CHUNK, d = Math.hypot(Math.max(X - cx, 0, cx - X - CHUNK), Math.max(Z - cz, 0, cz - Z - CHUNK)), key = a * 4096 + b;
        if (d > far) continue;
        let c = chunks.get(key);
        if (!c) {
          const s = sectorOf(X + 16, Z + 16), I = s && known.get(s.greens);
          if (!s || s.state !== 'ready' || !I) { come ||= performance.now(); continue; }
          if (!s.green) { if (s.green === undefined) come ||= performance.now(); continue; }
          const out = [];
          yield* world.roofSteps(X + CHUNK / 2, Z + CHUNK / 2, CHUNK);      // (a square that came in while this one was planted)
          if (s.green.v) yield* chunkPlants(world, zoneAt, fenced, X, Z, phone ? 2.6 : 1.9, out);
          hedgePlants(I.hedges?.get(key) || [], out, TOWN.cityMap && !s.green?.whole);
          if (I.single) lonePlants(s.green.bushes, I.single.get(key) || [], out);
          if (I.hand) handPlants(I.hand.get(key) || [], out);
          c = { x: X + CHUNK / 2, z: Z + CHUNK / 2, items: Float64Array.from(out) };
          chunks.set(key, c);
          yield;
        }
        if (c.items.length) near.push([d, c.items]);
      }
    }
    baskets.length = 0;
    if (lamps) { lamps((x, y, z, yaw) => { if (inTown(x, z)) basket(x, y, z, yaw); }, cx, cz, 70 * REACH + STEP); if (baskets.length) near.push([0, baskets]); if (jobs.late()) yield; }
    near.sort((a, b) => a[0] - b[0]);
    for (const p of pieces) p.n = 0;
    let lead = true;
    for (let q = 0; q < near.length; q++) {
      if (lead && near[q][0] > 80) { lead = false; for (const p of pieces) p.lead = p.n; }
      put(near[q][1], cx, cz);
      if (jobs.late()) yield;
    }
    if (lead) for (const p of pieces) p.lead = p.n;
    for (const p of pieces) {
      p.g.instanceCount = p.n; p.shade = p.lead;
      for (const at of [p.aP, p.aS, p.aT, p.aF]) { at.clearUpdateRanges(); if (p.n) { at.addUpdateRange(0, p.n * 4); at.needsUpdate = true; } }
    }
    filling = false;
  }
  function put(a, cx, cz) {
    for (let i = 0; i < a.length; i += N) {
      const p = pieces[a[i]], cell = a[i + 1], x = a[i + 2], z = a[i + 4], P = PLANT[cell];
      if (p.n >= p.cap) continue;
      // (each its own reach, so a stand thins out before it is gone)
      const rch = P[2] * REACH * (0.6 + 0.4 * hash(x, z, 11)), dx = x - cx, dz = z - cz;
      if (dx * dx + dz * dz > (rch + STEP) * (rch + STEP)) continue;
      const o = p.n * 4, A = p.aP.array, S = p.aS.array, T = p.aT.array, F = p.aF.array, t = a[i + 8], f = a[i + 9];
      A[o] = x; A[o + 1] = a[i + 3]; A[o + 2] = z; A[o + 3] = a[i + 5];
      S[o] = Math.min(255, a[i + 6] * 50); S[o + 1] = Math.min(255, a[i + 7] * 50); S[o + 2] = cell; S[o + 3] = rch / 2;
      // (its colour kept as a square root, so dark leaves keep their steps)
      T[o] = Math.sqrt(((t >> 16) & 255) / 127 / 4) * 255; T[o + 1] = Math.sqrt(((t >> 8) & 255) / 127 / 4) * 255; T[o + 2] = Math.sqrt((t & 255) / 127 / 4) * 255; T[o + 3] = a[i] === SHEET ? (P[1] > 1 ? 255 : 120) : a[i] === BUSH ? 60 : 0;
      F[o] = (f >> 16) & 255; F[o + 1] = (f >> 8) & 255; F[o + 2] = f & 255; F[o + 3] = 0;
      p.n++;
    }
  }

  return {
    info: () => ({ state, chunks: chunks.size, plants: pieces.map((p) => p.n) }),
    update(car) {
      if (!car) return;
      if (state === 0) {
        if (!TOWN.away(car)) return;              // (nothing of it grows at the laps: they ask for none of it)
        state = 1; const g = got = {};
        picture('/data/prn/bake/greens.webp', phone ? 1 : 0).then((tex) => { g.tex = tex; g.ok = true; }, (err) => { console.warn('greens', err); g.ok = false; });
        jobs.add(build, `${TOWN.name} greens`);
        return;
      }
      if (state !== 2) return;
      uniforms.time.value = performance.now() / 1000;
      if (filling || (Math.abs(car.x - lx) < STEP && Math.abs(car.z - lz) < STEP && !(come && performance.now() - come > 900)) || TOWN.rests?.(car)) return;
      come = 0; lx = car.x; lz = car.z; filling = true;
      const x = car.x, z = car.z;
      jobs.add(function* () { yield* fill(x, z); }, `${TOWN.name} greens`);
    },
  };
}
