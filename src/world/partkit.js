// Copies of parts made in Blender, set on the houses near the car: Hämeenlinna's (hml/houseparts.js) and those of Tartu's
// centre and Karlova (tartu/houseparts.js). A city says what a square's houses are and which parts stand on one of them;
// here is what they share: the baked file, the one material, the filling. Nothing is kept a house but its list of
// figures, worked out when the car comes near; all parts of a kind are one piece of copies, filled again every STEP metres
// driven, in the work queue. A part fades out by a screen pattern at its own reach.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze, roundPlaces } from '../still.js';
import { WINDY, WIND, WIND_GLSL } from './wind.js';
import { NEAR_REACH } from './nearreach.js';

const STEP = 9;                                  // m driven between two fillings
const SHADE = 105;                               // (m from the car: further off no part's shadow falls into the sun's shadow box, 70 m to each side)
const GONE = 255;                                // (a unit no kit has)
const N = 11;                                    // figures an item: unit, x, y, z, yaw, pitch, sx, sy, sz, colour (-1 plain white), how far out it is solid

// ------------------------------------------------------------------ the one material
const VERT = `
  attribute vec4 aCol; attribute vec4 aIn; attribute vec2 aShade;
  attribute vec4 aBar;
  flat varying vec3 vPCol; flat varying vec3 vBar; varying vec2 vShadeAt; varying float vGone; varying vec4 vPP;
  #define vLit vBar.z
`;
// A sheet of netting or of thin bars (tools/prn/blender/fences.py WEAVES), for a kit that says `weave`: the wires' share of
// each pixel (each line drawn at least a pixel wide and as much fainter), left out by a screen pattern, gone by 60 m
export const WIRE = `
        float wire(float p, float period, float w) {
          float d = max(fwidth(p), 1e-5), dw = min(max(w, d), period * 0.5), g = abs(fract(p / period + 0.5) - 0.5) * period;
          return mix(1.0 - smoothstep(dw * 0.5 - d * 0.5, dw * 0.5 + d * 0.5, g), 1.0, smoothstep(0.5, 1.0, d / period)) * clamp(w / dw, 0.0, 1.0);
        }`;
const WEAVE = `
        flat varying float vWeave;${WIRE}`;
const WOVEN = `
        if (vWeave > 0.5) {
          float wv = vWeave > 2.5 ? wire(vPP.x, 0.125, 0.018) : vWeave > 1.5 ? max(wire(vPP.x + vPP.y, 0.075, 0.0045), wire(vPP.x - vPP.y, 0.075, 0.0045)) : max(wire(vPP.x, 0.05, 0.005), wire(vPP.y, 0.2, 0.009));
          if (wv * (1.0 - smoothstep(28.0, 60.0, vWeaveD)) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 0.94 + 0.04) discard;
        }`;
// The upright bars of a balcony's or a window's railing are one sheet too, in every kit (29 Dec 2026, Martin: "some flickering in riga"): bars of 14 mm a hand
// apart, seen along the street, stand a pixel from one another, so each frame hit them in other places and dark stripes ran over the railing. The program works out
// how much of a pixel is bar, and as they close up goes over to their mean. By the unit's name, in m of it: along x ('x') or z, the first bar's middle,
// the way to the next, how many, how wide and how deep a bar is, the plane they stand in, from and to what height. The baked bars themselves are left out (`sheeted`).
const BARS = {
  rail: [['x', -0.47, 0.94 / 9, 10, 0.014, 0.014, 0.07, 0.09, 0.98]],
  balcRail: [['x', -1.48, 2.96 / 23, 24, 0.018, 0.005, 1.1175, 0.1, 1.0]],
  balcony: [['x', -1.195, 2.39 / 16, 17, 0.02, 0.01, 0.895, 0.1, 0.94], ['z', 0.06, 0.145, 6, 0.02, 0.01, -1.195, 0.1, 0.94], ['z', 0.06, 0.145, 6, 0.02, 0.01, 1.195, 0.1, 0.94]],
};
const BARRED = `
        if (vBar.x != 0.0) {
          float bp = (vBar.x > 0.0 ? vPP.x : vPP.z) - vBar.y, bt = abs(vBar.x), bd = max(fwidth(bp), 1e-5), bw = min(vPP.w, bt), bg = abs(bp - bt * floor(bp / bt + 0.5));
          float bs = clamp(min(bg + bd * 0.5, bw * 0.5) - max(bg - bd * 0.5, -bw * 0.5), 0.0, bd) / bd;
          if (mix(bs, bw / bt, smoothstep(0.3, 0.65, bd / bt)) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 0.94 + 0.04) discard;
        }`;
// (a unit's corners with its bars taken out and a sheet in their place, both sides of it; `from` the first corner of the sheets)
function sheeted(list, { pos, nor, col, at }, n) {
  const drop = new Uint8Array(n / 3), sheets = [], M = 0.005;
  for (const [axis, first, step, count, wide, deep, plane, y0, y1] of list) {
    const a = axis === 'x' ? 0 : 2, c = 2 - a;
    let one = -1;
    for (let t = 0; t < n; t += 3) {
      let lo = 1e9, hi = -1e9, bot = 1e9, top = -1e9, off = 0;
      for (let i = t * 4; i < t * 4 + 12; i += 4) { const p = pos[i + a] * M, y = pos[i + 1] * M; lo = Math.min(lo, p); hi = Math.max(hi, p); bot = Math.min(bot, y); top = Math.max(top, y); off = Math.max(off, Math.abs(pos[i + c] * M - plane)); }
      const mid = ((lo + hi) / 2 - first) / step;
      if (top - bot > 0.5 && bot > y0 - 0.02 && top < y1 + 0.02 && hi - lo < wide + 0.006 && off < deep / 2 + 0.006 && Math.abs(mid - Math.round(mid)) * step < wide / 2 + 0.004) { drop[t / 3] = 1; if (one < 0) one = t; }
    }
    if (one >= 0) sheets.push({ a, c, one, first, step, wide, deep, plane, y0, y1, p0: first - wide / 2, p1: first + step * (count - 1) + wide / 2 });
  }
  if (!sheets.length) return null;
  const from = (n / 3 - drop.reduce((q, v) => q + v, 0)) * 3, N = from + sheets.length * 12;
  const out = { pos: new Int16Array(N * 4), nor: new Int8Array(N * 4), col: new Uint8Array(N * 4), at: new at.constructor(N * 2) }, bar = new Float32Array(N * 4);
  const take = (i, o) => { for (let q = 0; q < 4; q++) { out.pos[o * 4 + q] = pos[i * 4 + q]; out.nor[o * 4 + q] = nor[i * 4 + q]; out.col[o * 4 + q] = col[i * 4 + q]; } out.at[o * 2] = at[i * 2]; out.at[o * 2 + 1] = at[i * 2 + 1]; };
  let o = 0;
  for (let i = 0; i < n; i++) if (!drop[(i / 3) | 0]) take(i, o++);
  for (const s of sheets) for (const side of [1, -1]) {
    // (round the side it is seen from: x to z goes the other way about y than z to x)
    const turn = (s.a === 0 ? 1 : -1) * side;
    for (const [e, y] of turn > 0 ? [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]] : [[0, 0], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1]]) {
      take(s.one, o);
      out.pos[o * 4 + s.a] = Math.round((e ? s.p1 : s.p0) / M); out.pos[o * 4 + 1] = Math.round((y ? s.y1 : s.y0) / M); out.pos[o * 4 + s.c] = Math.round(s.plane / M);
      out.nor[o * 4 + s.a] = out.nor[o * 4 + 1] = 0; out.nor[o * 4 + s.c] = 127 * side;
      bar.set([s.a === 0 ? s.step : -s.step, s.first, s.wide, s.deep], o * 4);
      o++;
    }
  }
  return { ...out, bar, n: N, from };
}
// What hangs in the street moves with the page's one wind (src/world/wind.js; Martin, 26 Dec 2026, of twenty things for Riga: "5", one wind through
// trees, flags, awnings and leaves): the strip of cloth along an awning's edge ripples, a shop sign swings on its bracket. A byte a corner says how
// far, made as the unit is read; the other units have none, and an attribute that is not there is 0. By the unit's name, or
// by the word a kit's own list gives it (its eighth: `hung`, the Old Town's iron signs); in m of the unit.
const SWAY = {
  awning: (x, y, z) => (z > 1.07 && y < 2.4 ? 1 : 0),
  sign: (x, y, z) => (z > 0.2 && y < -0.04 ? 0.5 * Math.min(1, (-0.02 - y) / 0.7) : 0),      // (under a half: it swings)
  hung: (x, y, z) => (z > 0.27 && y < -0.12 ? 0.5 * Math.min(1, (-0.04 - y) / 0.7) : 0),
};
const SWAYS = `
        if (aSway > 0.0) {
          vec2 at = instanceMatrix[3].xz;
          float g = 0.2 + 1.1 * gustAt(at), own = fract(at.x * 0.37 + at.y * 0.61) * 6.283, l = position.x * length(instanceMatrix[0].xyz);
          float v = sin(uWind.z * 2.25 + own + l * 0.8), w = sin(uWind.z * 5.1 + own * 2.0 + l * 4.2);
          if (aSway > 0.75) transformed += vec3(0.0, 4.0 + 5.0 * v, 9.0 + 9.0 * v + 7.0 * w) * g;
          else transformed.x += aSway * 2.0 * g * (14.0 * v + 3.0 * w);
        }`;                                       // (in the unit's own steps, 200 to a metre; each wave a whole number of times into the wind's clock)
function swayOf(f, pos, n) {
  const out = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) out[i * 4] = Math.round(255 * f(pos[i * 4] * 0.005, pos[i * 4 + 1] * 0.005, pos[i * 4 + 2] * 0.005));
  return out;
}
function material(ao, weave, neon) {
  const m = new THREE.MeshLambertMaterial();
  m.onBeforeCompile = (sh) => {
    sh.uniforms.tShade = { value: ao };
    if (WINDY) sh.uniforms.uWind = WIND;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>${VERT}${WINDY ? `attribute float aSway;${WIND_GLSL}` : ''}${weave ? 'flat varying float vWeave; varying float vWeaveD;' : ''}${neon ? 'flat varying float vNeon;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vec3 pc = mix(aIn.rgb, aCol.rgb, step(0.5, aCol.a));
        vBar = vec3(aBar.xy, step(0.5, aCol.a) * step(aCol.a, 0.998));
        vPCol = pc * pc * (0.68 + 0.32 * pc); vShadeAt = aShade; vPP = vec4(position * 0.005, 0.0);      // (aShade under nothing: a far form's corner, its own light)
        ${neon ? 'vNeon = step(0.3, aCol.a) * step(aCol.a, 0.5);' : ''}
        if (aBar.x != 0.0) {                                                    // (how wide a bar stands before the eye: its side is seen too, the more the flatter one looks along the railing)
          vec3 bv = cameraPosition - (instanceMatrix * vec4(position, 1.0)).xyz;
          bv = vec3(dot(instanceMatrix[0].xyz, bv) / dot(instanceMatrix[0].xyz, instanceMatrix[0].xyz), 0.0, dot(instanceMatrix[2].xyz, bv) / dot(instanceMatrix[2].xyz, instanceMatrix[2].xyz));
          bv.xz = abs(aBar.x > 0.0 ? bv.xz : bv.zx);
          vPP.w = aBar.z + aBar.w * min(bv.x / max(bv.z, 1e-4), 20.0);
        }
        float rch = aIn.a * 510.0;
        vGone = smoothstep(rch * 0.86, rch, distance(instanceMatrix[3].xyz, cameraPosition));
        ${weave ? 'vWeave = aCol.a < 0.5 && aCol.r < 0.5 ? floor(aCol.r * 255.0 + 0.5) : 0.0; vWeaveD = distance((instanceMatrix * vec4(position.xyz, 1.0)).xyz, cameraPosition);' : ''}${WINDY ? SWAYS : ''}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
        flat varying vec3 vPCol; flat varying vec3 vBar; varying vec2 vShadeAt; varying float vGone; varying vec4 vPP;
        #define vLit vBar.z
        uniform sampler2D tShade;${neon ? 'flat varying float vNeon;' : ''}${weave ? `${WEAVE} varying float vWeaveD;` : ''}
        float pR(vec3 p) { p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }`)
      .replace('#include <color_fragment>', `
        if (vGone > 0.0 && fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) < vGone) discard;${BARRED}${weave ? WOVEN : ''}
        diffuseColor.rgb = vPCol * (0.93 + 0.1 * pR(floor(vPP.xyz * 23.0)) * (1.0 - smoothstep(0.0, 0.05, fwidth(vPP.x) + fwidth(vPP.y))));
        ${ao ? 'diffuseColor.rgb *= vShadeAt.x < 0.0 ? -vShadeAt.x : mix(0.28, 1.0, texture2D(tShade, vShadeAt).r);' : ''}`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        totalEmissiveRadiance += vPCol * vec3(0.95, 0.72, 0.42) * vLit;${neon ? '\n        totalEmissiveRadiance += vPCol * 1.7 * vNeon;' : ''}`);      // (a lantern's glass; a neon's tube)
  };
  m.customProgramCacheKey = () => `house parts${ao ? '' : ' plain'}${weave ? ' woven' : ''}${neon ? ' neon' : ''}`;
  return m;
}

// A part's far form (tools/tartu/partsfar.mjs; Martin, 23 Dec 2026: "Do 1 2 3 4 5 6 7 8 10", the seventh simpler balconies and glass
// porches past 60 m): the same corners in a third of the triangles, nothing moved more than 5 cm, their shade their own; past
// 80 m (a phone 45), as nearer the ribs of a balcony's sheets still show. The file says which near file it was made from;
// another bake's is left alone, and its parts stay whole at any distance. `?farparts=0` whole everywhere.
const farOn = typeof location === 'undefined' || !/[?&]farparts=0\b/.test(location.search);
function farForms(buf, size) {
  const out = new Map();
  if (!buf || buf.byteLength < 8) return out;
  const dv = new DataView(buf);
  if (dv.getUint32(0, true) !== size) return out;
  for (let q = 0, o = 8; q < dv.getUint32(4, true); q++) { const n = dv.getUint32(o + 4, true); out.set(dv.getUint32(o, true), { dv, o: o + 8, n }); o += 8 + n * 20; }
  return out;
}
// (how far a unit's corners lie from its own foot, in its own steps; and the greatest size its copies are laid to, that step's metres in it)
function farthest(pos, n) {
  let d = 0;
  for (let i = 0; i < n * 4; i += 4) d = Math.max(d, pos[i] * pos[i] + pos[i + 1] * pos[i + 1] + pos[i + 2] * pos[i + 2]);
  return Math.sqrt(d);
}
function greatest(M, n) {
  let d = 0;
  for (let i = 0; i < n * 16; i += 16) for (let k = i; k < i + 12; k += 4) d = Math.max(d, M[k] * M[k] + M[k + 1] * M[k + 1] + M[k + 2] * M[k + 2]);
  return Math.sqrt(d);
}
function corners(dv, o, n, far) {
  const pos = new Int16Array(n * 4), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), at = far ? new Int16Array(n * 2) : new Uint16Array(n * 2);
  for (let i = 0; i < n; i++, o += 20) {
    for (let q = 0; q < 3; q++) { pos[i * 4 + q] = dv.getInt16(o + q * 2, true); nor[i * 4 + q] = dv.getInt8(o + 8 + q); }
    for (let q = 0; q < 4; q++) col[i * 4 + q] = dv.getUint8(o + 12 + q);
    at[i * 2] = far ? dv.getInt16(o + 16, true) : dv.getUint16(o + 16, true); at[i * 2 + 1] = far ? 0 : dv.getUint16(o + 18, true);
  }
  return { pos, nor, col, at };
}

// units: a unit [name, how far it is seen (m), room for copies, the same two on a phone (0: none there), whether it casts,
//   half its width as a solid where that is not a porch's], in the file's order; url: the baked file without its ending (<url>.bin, <url>-ao.png); name: the pieces' own
// index(sector): { l: its houses [{ x, z, r, ... }], ... }, or null while it cannot say yet
// items(I, h, sector, out): the parts of one house pushed into `out`, N figures each
// ready(): the parts are in the scene
// neon: some of its corners are tubes of light in the copy's own colour (their colour's last figure 100: tools/riga/blender/oldtownparts.py)
// weave: some of its units are netting or bars (WEAVE); roofs: `items` asks world.roofAt; fars: <url>-far.bin is there
export function createPartCopies(scene, world, { units, url, name, phone = false, shadows = true, index, items, ready = null, weave = false, neon = false, send = null, roofs = false, fars = false }) {
  // (kits: a piece of copies a unit, its far form at `far`; all: both kinds, one after another)
  const R = Math.max(...units.map((u) => u[1])), FAR = phone ? 45 : 80, kits = [], all = [], known = new Map();
  let got = null, state = 0, lx = 1e9, lz = 1e9, filling = false, come = 0, free = 0, gap = 0;     // (free: m the car may go from (lx, lz) before a part comes, goes or changes its form; gap: the same while a filling counts it)
  world.onSectorLoad(() => { come ||= performance.now(); });      // (a square that has come since the last filling)
  const reachOf = (k) => units[k][phone ? 3 : 1] * NEAR_REACH, roomOf = (k) => units[k][phone ? 4 : 2];

  function* load() {
    const t0 = performance.now();
    while (got.buf === undefined && performance.now() - t0 < 120000) yield 'wait';
    if (!got.buf) return;
    if (got.tex) { got.tex.flipY = true; got.tex.colorSpace = THREE.NoColorSpace; got.tex.anisotropy = 4; send?.(got.tex); yield 'frame'; }       // (to the card now, not in the drawing that first shows a part)
    const dv = new DataView(got.buf), mat = material(got.tex, weave, neon), fars = farForms(got.far, got.buf.byteLength);
    // (one unit's corners from byte `o` of a file, as a piece of copies with room for `cap`)
    const piece = (dv, o, n, k, cap, far) => {
      const got = corners(dv, o, n, far), bars = BARS[units[k][0]] && !far ? sheeted(BARS[units[k][0]], got, n) : null, { pos, nor, col, at } = bars || got;
      if (bars) n = bars.n;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 4));
      g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
      g.setAttribute('aCol', new THREE.BufferAttribute(col, 4, true));
      g.setAttribute('aShade', new THREE.BufferAttribute(at, 2, true));
      const sway = WINDY && SWAY[units[k][7] ?? units[k][0]];
      if (sway) g.setAttribute('aSway', new THREE.BufferAttribute(swayOf(sway, pos, n), 4, true));
      if (bars) g.setAttribute('aBar', new THREE.BufferAttribute(bars.bar, 4));
      const inst = new THREE.InstancedBufferAttribute(new Uint8Array(cap * 4), 4, true);
      inst.setUsage(THREE.DynamicDrawUsage);
      g.setAttribute('aIn', inst);
      const m = new THREE.InstancedMesh(g, mat, cap);
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      m.count = 0;
      m.name = `${name} part ${units[k][0]}${far ? ' far' : ''}`;
      const places = m.instanceMatrix.array.subarray(12);
      roundPlaces(m, places, 16, 0);
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
      m.castShadow = shadows && units[k][5]; m.receiveShadow = shadows;
      m.matrixAutoUpdate = false;
      m.userData.shadowStill = true;                    // (filled again as the car goes: that is no moving thing)
      haze.inAside(m, false);
      // (the houses go into a piece of copies the nearest first, so the ones that can cast into the shadow box lead it: the
      // shadow pass draws those alone. All balconies within 190 m were 49 thousand triangles in it at Mai, Pärnu, 22 Dec 2026)
      const kit = { m, cap, inst, places, reach: farthest(pos, n), n: 0, lead: 0, shade: 0, all: 0, far: null, bars: !!bars };
      if (m.castShadow) {
        m.onBeforeShadow = () => { kit.all = m.count; m.count = Math.min(kit.all, kit.shade); if (bars) g.setDrawRange(0, bars.from); };      // (a sheet's shade would be a board's)
        m.onAfterShadow = () => { m.count = kit.all; if (bars) g.setDrawRange(0, Infinity); };
      }
      all.push(kit);
      return kit;
    };
    for (let k = 0, o = 4; k < dv.getUint32(0, true); k++) {
      const n = dv.getUint32(o, true), cap = roomOf(k), far = fars.get(k);
      o += 4;
      const kit = cap ? piece(dv, o, n, k, cap, false) : null;
      if (kit && far && !kit.bars) kit.far = piece(far.dv, far.o, far.n, k, cap, true);
      kits.push(kit);
      o += n * 20;
      if (jobs.late()) yield;
    }
    for (const kit of all) scene.add(kit.m);
    ready?.();
    state = 2;
  }

  const near = [], solids = [], leadEnds = () => { for (const kit of all) kit.lead = kit.n; };
  // (a square's thousands of houses gone over in a plain function: those near are known, or want their parts made)
  const wants = [];
  function within(l, cx, cz, far) {
    wants.length = 0;
    for (let i = 0; i < l.length; i++) {
      const h = l[i], x = h.x - cx, z = h.z - cz, d = Math.sqrt(x * x + z * z) - h.r;
      if (d > far) { if (d > far * 2 && h.items !== null) h.items = null; if (d - far < gap) gap = d - far; continue; }
      h.d = d;
      if (h.items === null) wants.push(h); else if (h.items.length) near.push(h);
    }
  }
  function* fill(cx, cz) {
    const S = world.meta.sector.size, far = phone ? 130 : R + STEP;
    near.length = 0; gap = 200;
    if (roofs) yield* world.roofSteps(cx, cz, far);
    for (const [k, s] of world.sectors) {
      if (s.state !== 'ready' || !s.buildings?.nv) { known.delete(k); continue; }
      const out = Math.max(s.x0 - cx, cx - s.x0 - S, s.z0 - cz, cz - s.z0 - S);      // (m to the square, negative inside)
      if (out > far) { known.delete(k); if (out - far < gap) gap = out - far; continue; }
      let I = known.get(k);
      if (!I || I.H !== s.H || I.old) {
        const was = I && I.H === s.H ? I.l : null;
        if (!(I = index(s))) { come ||= performance.now(); continue; }
        I.H = s.H;
        // (a house that was there before has its solid steps in the world already)
        for (let i = 0; i < I.l.length; i++) { const h = I.l[i], o = was && was[i]; h.items = null; h.solid = !!o && o.x === h.x && o.z === h.z && o.solid; h.d = 0; }
        known.set(k, I);
        if (jobs.late()) yield;
      }
      within(I.l, cx, cz, far);
      for (let i = 0; i < wants.length; i++) {
        const h = wants[i], a = [];
        items(I, h, s, a);
        h.items = Float32Array.from(a);
        if (h.items.length) near.push(h);
        if (jobs.late()) yield;
      }
    }
    near.sort((a, b) => a.d - b.d);
    for (const kit of all) kit.n = 0;
    solids.length = 0;
    let lead = true;
    for (let q = 0; q < near.length; q++) {
      if (lead && near[q].d > SHADE) { lead = false; leadEnds(); }
      if (gap > STEP) stays(near[q], cx, cz);
      put(near[q], cx, cz);
      if (jobs.late()) yield;
    }
    if (lead) leadEnds();
    for (const kit of all) {
      kit.m.count = kit.n; kit.shade = kit.lead;
      roundPlaces(kit.m, kit.places, 16, kit.n, kit.reach * greatest(kit.m.instanceMatrix.array, kit.n) + 1);
      kit.m.instanceMatrix.clearUpdateRanges(); kit.inst.clearUpdateRanges();
      if (!kit.n) continue;
      kit.m.instanceMatrix.addUpdateRange(0, kit.n * 16); kit.inst.addUpdateRange(0, kit.n * 4);
      kit.m.instanceMatrix.needsUpdate = true; kit.inst.needsUpdate = true;
    }
    if (solids.length) yield* world.addSolidsSteps(solids.slice());
    filling = false; free = gap;
  }
  // how far the car may go before anything of a house comes into reach, wants its near form, its shadow or its solid steps: `gap` is
  // the least of all (what is left behind may stay a while: past its reach it is not seen). Asked only while it is still over STEP:
  // among houses it never is; out on a track it spares most fillings (the laps at Audru and Rapla, 23 Dec 2026: one each 9 m
  // for a few farms)
  function stays(h, cx, cz) {
    const a = h.items;
    if (h.d > SHADE) gap = Math.min(gap, h.d - SHADE);
    if (!h.solid && h.d > 60) gap = Math.min(gap, h.d - 60);
    for (let i = 0; i < a.length; i += N) {
      const kit = kits[a[i]];
      if (!kit) continue;
      if (kit.n >= kit.cap || (kit.far !== null && kit.far.n >= kit.cap)) { gap = 0; return; }
      const x = a[i + 1] - cx, z = a[i + 3] - cz, d = Math.sqrt(x * x + z * z), seen = reachOf(a[i]) + STEP;
      if (d > seen) { if (d - seen < gap) gap = d - seen; } else if (kit.far !== null && d > FAR && d - FAR < gap) gap = d - FAR;
    }
  }
  // one house's items into the pieces of copies (what is within its reach and the metres to the next filling)
  function put(h, cx, cz) {
    const a = h.items;
    for (let i = 0; i < a.length; i += N) {
      const k = a[i];
      let kit = kits[k];
      if (!kit) continue;                                        // (GONE too: a part that is no longer there)
      const x = a[i + 1], z = a[i + 3], rch = reachOf(k), dd = (x - cx) * (x - cx) + (z - cz) * (z - cz);
      if (dd > (rch + STEP) * (rch + STEP)) continue;
      if (kit.far !== null && dd > FAR * FAR) kit = kit.far;
      if (kit.n >= kit.cap) continue;
      const M = kit.m.instanceMatrix.array, o = kit.n * 16, c = Math.cos(a[i + 4]) * 0.005, s = Math.sin(a[i + 4]) * 0.005, cp = Math.cos(a[i + 5]), sp = Math.sin(a[i + 5]), sx = a[i + 6], sy = a[i + 7], sz = a[i + 8];
      M[o] = c * sx; M[o + 1] = 0; M[o + 2] = -s * sx; M[o + 3] = 0;
      M[o + 4] = s * sp * sy; M[o + 5] = 0.005 * cp * sy; M[o + 6] = c * sp * sy; M[o + 7] = 0;
      M[o + 8] = s * cp * sz; M[o + 9] = -0.005 * sp * sz; M[o + 10] = c * cp * sz; M[o + 11] = 0;
      M[o + 12] = x; M[o + 13] = a[i + 2]; M[o + 14] = z; M[o + 15] = 1;
      const C = kit.inst.array, q = kit.n * 4, col = a[i + 9];
      C[q] = col < 0 ? 227 : (col >> 16) & 255; C[q + 1] = col < 0 ? 224 : (col >> 8) & 255; C[q + 2] = col < 0 ? 216 : col & 255; C[q + 3] = Math.round(rch / 2);
      kit.n++;
    }
    if (!h.solid && h.d < 60) {
      h.solid = true;
      for (let i = 0; i < a.length; i += N) if (a[i + 10] > 0) solids.push({ x: a[i + 1] + Math.sin(a[i + 4]) * a[i + 10] * 0.5, z: a[i + 3] + Math.cos(a[i + 4]) * a[i + 10] * 0.5, yaw: a[i + 4], hx: units[a[i]][6] ?? 0.9, hz: a[i + 10] * 0.5 });
    }
  }

  return {
    info: () => ({ state, houses: near.length, parts: Object.fromEntries(kits.map((k, i) => [units[i][0], k ? k.n + (k.far ? k.far.n : 0) : 0])) }),
    near, piece: (k) => kits[k]?.m ?? null,
    // (a part knocked off its place: out of the picture at once, and out of the next filling)
    drop(h, i) {
      const a = h.items, kit = kits[a[i]];
      for (const m of kit ? (kit.far ? [kit.m, kit.far.m] : [kit.m]) : []) for (let k = 0, M = m.instanceMatrix; k < m.count; k++) {
        if (M.array[k * 16 + 12] !== a[i + 1] || M.array[k * 16 + 14] !== a[i + 3]) continue;
        M.array[k * 16 + 13] = -900; M.addUpdateRange(k * 16, 16); M.needsUpdate = true; m.userData.shadowNow = true; break;
      }
      a[i] = GONE;
    },
    // (what stands on the houses has changed: every square's are asked for again)
    again() { lx = 1e9; for (const I of known.values()) I.old = true; },
    update(car) {
      if (!car) return;
      if (state === 0) {
        state = 1; got = {};
        const g = got;
        const file = (name) => fetch(name).then((r) => (r.ok ? r.arrayBuffer() : null));
        Promise.all([file(`${url}.bin`), fars && farOn ? file(`${url}-far.bin`).catch(() => null) : null, phone ? null : new THREE.TextureLoader().loadAsync(`${url}-ao.png`)])
          .then(([buf, far, tex]) => { g.tex = tex; g.far = far; g.buf = buf; }, () => { g.buf = null; });
        jobs.add(load, `${name} house parts`);
        return;
      }
      if (state !== 2 || filling) return;
      const gone = Math.max(Math.abs(car.x - lx), Math.abs(car.z - lz));
      if ((gone < STEP || gone * 1.42 < free) && !(come && performance.now() - come > 900)) return;
      come = 0;
      lx = car.x; lz = car.z; filling = true;
      const x = car.x, z = car.z;
      jobs.add(function* () { yield* fill(x, z); }, `${name} house parts`);
    },
  };
}
