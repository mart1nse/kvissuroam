// The Pirita-Kose lap's tyre walls as they stand after a few race weekends (Martin, 30 Nov 2026: "Make some of them
// just a bit rougher, some show the black tyre colour underneath it where some cars have hit or where they just are
// dirty. So basically add some real life variance and make it photorealistic and blend into the surroundings").
//
// Every wall (Rummu, Merivälja, Raiduri) is one instanced mesh of one stack shape with one shared material: no more
// draw calls and no pictures. What differs from stack to stack is in four numbers each (aWear) and its colour:
//  - the paint: every stack a shade of its own, whites a little aged towards cream, reds faded by the sun towards a
//    soft brick, blacks greyed here and there; each of a stack's five tyres a touch lighter or darker than the next
//  - hits: along the wall, a few places where cars went in, in clusters; there the paint is scraped off in streaks
//    the long way round the tyre, on the side facing the road at bumper height, and the black rubber shows, with
//    smears of other cars' tyres round it
//  - dirt: road grime splashed up from below, blotches, and rain runs down the tyres; on a black tyre it is grey dust
// The scrapes and the dirt are worked out in the shader from the tyre's own surface, so they cost no memory.
import * as THREE from 'three';

// a stack of five tyres, a metre high: one shape, drawn once per stack. Its colours are a white stack's; an instance
// colour of 1/LIT makes a black one (Martin 30 Nov 2026: "change the all black tirewalls all over the track to
// black-white alternating tires")
export const LIT = 14;                   // how much lighter a white stack is than a black one
let GEO = null, MAT = null;
export function tyreStack() {
  return GEO || (GEO = tyreShape(5));
}
// one tyre on its own, its middle at 0 and a hole through it (a tyre off a stack: src/world/tln/tyredraw.js)
let ONE = null;
export function tyreOne() {
  return ONE || (ONE = tyreShape(1, -0.1));
}
// lorry tyres (a metre across, 28 cm wide), three high: the Audru rallycross's walls (Martin 7 Dec 2026: "Triple stack
// the tire walls, use a bit bigger, lorry tyres"), and one lorry tyre on its own (one off such a stack)
let LORRY = null, LORRY_ONE = null;
export const LORRY_R = 0.5, LORRY_T = 0.28;
export function lorryStack() { return LORRY || (LORRY = tyreShape(3, 0, LORRY_R, 0.29, LORRY_T, 14)); }
export function lorryOne() { return LORRY_ONE || (LORRY_ONE = tyreShape(1, -LORRY_T / 2, LORRY_R, 0.29, LORRY_T, 14)); }
// a big tractor tyre lying flat (3 m across, 90 cm high: Martin 9 Dec 2026 "make the tractor tire a lot larger", it was
// 1.8 m), its lugs a ring of blocks round the tread
let TRACTOR = null;
export const TRACTOR_R = 1.5, TRACTOR_T = 0.9;
export function tractorTyre() { return TRACTOR || (TRACTOR = tyreShape(1, 0, TRACTOR_R, 0.88, TRACTOR_T, 32, 0.11)); }
function tyreShape(N, y0 = 0, R = 0.31, HOLE = 0.17, T = 0.2, SIDES = 10, lugs = 0) {
  const pos = [], col = [], idx = [], tier = [];
  let t = 0;
  const ring = (y, r, c) => { const o = pos.length / 3; for (let k = 0; k < SIDES; k++) { const a = (k / SIDES) * Math.PI * 2; pos.push(Math.cos(a) * r, y, Math.sin(a) * r); tier.push(t); col.push(Math.min(1, c * LIT), Math.min(1, c * LIT), Math.min(1, c * 1.06 * LIT)); } return o; };
  const band = (a, b) => { for (let k = 0; k < SIDES; k++) { const k2 = (k + 1) % SIDES; idx.push(a + k, a + k2, b + k, b + k, a + k2, b + k2); } };
  for (t = 0; t < N; t++) {
    const y = y0 + t * T, tread = 0.055 + (t % 2) * 0.012;
    // the shoulder, the tread, the shoulder: a tyre's side seen from the road
    const sh = T / 4;
    const a = ring(y + 0.01, R - sh, 0.03), b = ring(y + sh, R, tread), c = ring(y + T - sh, R, tread), d = ring(y + T - 0.01, R - sh, 0.03);
    band(a, b); band(b, c); band(c, d);
    if (t === N - 1) { const e = ring(y + T - 0.01, HOLE, 0.02), f = ring(y + T - 0.12, HOLE, 0.008); band(d, e); band(e, f); }
    // (a tyre on its own shows its underside too: the hole from below)
    if (N === 1) { const e = ring(y + 0.01, HOLE, 0.02), f = ring(y + 0.12, HOLE, 0.008); band(e, a); band(f, e); }
    // (a tractor tyre's lugs: a block standing out of the tread at every other side, slanted up the tyre)
    if (lugs) for (let k = 0; k < SIDES; k += 2) {
      const a0 = (k / SIDES) * Math.PI * 2, a1 = ((k + 0.7) / SIDES) * Math.PI * 2, o = pos.length / 3;
      for (const [aa, yy] of [[a0, y + sh], [a1, y + T - sh]]) for (const rr of [R - 0.005, R + lugs]) { pos.push(Math.cos(aa) * rr, yy, Math.sin(aa) * rr); tier.push(t); col.push(0.05 * LIT, 0.05 * LIT, 0.053 * LIT); }
      for (const [aa, yy] of [[a0 + 0.12, y + sh], [a1 + 0.12, y + T - sh]]) for (const rr of [R - 0.005, R + lugs]) { pos.push(Math.cos(aa) * rr, yy, Math.sin(aa) * rr); tier.push(t); col.push(0.05 * LIT, 0.05 * LIT, 0.053 * LIT); }
      // (o: one edge's foot in, foot out, top in, top out; o + 4 the other edge's: the outer face and the two edges' sides)
      idx.push(o + 1, o + 3, o + 5, o + 5, o + 3, o + 7, o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 4, o + 6, o + 5, o + 5, o + 6, o + 7);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  // (which tyre of the stack a vertex is on, from the bottom: the upper ones lean back by aLean, see tyreMaterial)
  g.setAttribute('aTier', new THREE.Float32BufferAttribute(tier, 1));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// how near the camera must come to a wall for it to be drawn (m, to the wall's bounding sphere): a metre-high stack 300 m
// off is under two pixels on a phone, and a wall is hundreds of stacks of 340 triangles each
export const WALL_SEEN = 300;

export const BLACK = new THREE.Color(1 / LIT, 1 / LIT, 1 / LIT), WHITE = new THREE.Color(1, 1, 1), RED = new THREE.Color(0.95, 0.07, 0.06);

// the noise is 3D (round the tyre and up it, so no seam), cheap value noise of a hash
const NOISE = `
  float tyHash(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float tyNoise(vec3 x) {
    vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(tyHash(i), tyHash(i + vec3(1, 0, 0)), f.x), mix(tyHash(i + vec3(0, 1, 0)), tyHash(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(tyHash(i + vec3(0, 0, 1)), tyHash(i + vec3(1, 0, 1)), f.x), mix(tyHash(i + vec3(0, 1, 1)), tyHash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
  }
  float tyFbm(vec3 p) { return tyNoise(p) * 0.55 + tyNoise(p * 2.07 + 5.3) * 0.3 + tyNoise(p * 4.13 + 1.7) * 0.15; }`;

// (a stack's 2nd and 3rd tyres set back from the road by aLean.x and aLean.y m: Martin 8 Dec 2026, Audru's lorry stacks,
// "the lowest level of the tires is sort of sticking out ever so slightly more"; 0 for everything else. And off to the side,
// along the wall, by aLean.z and aLean.w m: 9 Dec 15:45, "they do not need to be stacked perfectly when looking at them
// squarly. they can move left and right abit". aLean.y below -0.5: the top tyre is missing ("have one top tyre from here
// and there missing"), its vertices drawn as one point inside the bottom tyre. The shadow's depth material does the same.)
const LEAN_VERTEX = `
        {
          vec2 rd = aWear.xy / max(length(aWear.xy), 1e-4);
          float back = aTier > 1.5 ? aLean.y : aTier > 0.5 ? aLean.x : 0.0;
          float side = aTier > 1.5 ? aLean.w : aTier > 0.5 ? aLean.z : 0.0;
          transformed.xz -= rd * back - vec2(-rd.y, rd.x) * side;
          if (aTier > 1.5 && aLean.y < -0.5) transformed = vec3(0.0, 0.1, 0.0);
        }`;
let DEPTH = null;
function tyreDepthMaterial() {
  if (DEPTH) return DEPTH;
  DEPTH = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
  DEPTH.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aWear;
        attribute float aTier;
        attribute vec4 aLean;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>${LEAN_VERTEX}`);
  };
  DEPTH.customProgramCacheKey = () => 'tyreDepth1';
  return DEPTH;
}

// sectors: painted round in sectors of white and dark blue, scuffed and grainy (the Audru rallycross's tractor tyre: Martin
// 9 Dec 2026, "have the tractor tire painted with sectors of white and darker blue. scuffed and granular"; give it WHITE)
const MATS = {};
export function tyreMaterial(variant = '') {
  if (!variant && MAT) return MAT;
  if (variant && MATS[variant]) return MATS[variant];
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  if (variant === 'sectors') mat.defines = { TY_SECTORS: '' };
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec4 aWear;
        attribute float aTier;
        attribute vec4 aLean;
        attribute float aSeed;
        varying vec3 vTyP;
        varying vec4 vWear;
        varying vec3 vTyRub;
        varying float vTySeed;`)
      // (a stack's 2nd and 3rd tyres set back from the road by aLean.x and aLean.y m: Martin 8 Dec 2026, Audru's lorry
      // stacks, "the lowest level of the tires is sort of sticking out ever so slightly more"; 0 for everything else)
      .replace('#include <begin_vertex>', `#include <begin_vertex>${LEAN_VERTEX}`)
      .replace('#include <color_vertex>', `#include <color_vertex>
        vTyP = position;
        vWear = aWear;
        vTySeed = mod(aSeed * 7.31, 97.0);
        vTyRub = vec3(0.03);
        #ifdef USE_COLOR
          vTyRub = color.rgb / ${LIT.toFixed(1)};
        #endif`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vTyP;
        varying vec4 vWear;
        varying vec3 vTyRub;
        varying float vTySeed;
        ${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        {
          float y = vTyP.y, r = length(vTyP.xz);
          vec2 dir = vTyP.xz / max(r, 1e-4);
          vec3 sd = vec3(vTySeed * 1.37, vTySeed * 0.71, vTySeed * 2.13);
          // this tyre of the stack: its own shade and its own luck
          float t = floor(y / 0.2);
          float own = tyHash(vec3(vTySeed, t * 3.7, 1.3)), luck = tyHash(vec3(t * 5.1, vTySeed, 7.9));
          diffuseColor.rgb *= 0.7 + 0.36 * own;
          // rough paint: a fine mottle over the whole tyre
          diffuseColor.rgb *= 0.8 + 0.26 * tyNoise(vec3(dir * 14.0, y * 40.0) + sd);
          #ifdef TY_SECTORS
          {
            // eight sectors round it, white and dark blue, their edges brushed by hand (a little wavy); the paint grainy
            // (speckles a few millimetres across, some flecks of the other colour) and scuffed in pale streaks
            float a = atan(dir.y, dir.x) / 6.2831853 + 0.5 + 0.012 * (tyNoise(vec3(dir * 6.0, y * 9.0) + 3.1) - 0.5);
            // (Martin 9 Dec 2026 15:42, "it flickers": the 4 mm grain and the sectors' sharp edges were smaller than a pixel
            // a few metres off and shimmered as the car moved. Each now fades by its own size on the screen (fwidth): the
            // edges never sharper than a pixel and a half, the grain and flecks gone to their average where a cell is under
            // a pixel, a coarser mottle carrying the grainy look further off)
            float s = fract(a * 8.0), ew = clamp(fwidth(a * 8.0) * 1.5, 0.012, 0.08);
            float edge = smoothstep(0.0, ew, s) * (1.0 - smoothstep(1.0 - ew, 1.0, s));
            float blue = mod(floor(a * 8.0), 2.0) * edge + (1.0 - edge) * 0.5;
            vec3 gp = vTyP * 200.0, g3 = floor(gp);
            float near = 1.0 - smoothstep(0.35, 0.9, length(fwidth(gp)));
            float grain = mix(0.5, tyHash(g3 + 0.5), near), fleck = step(0.993, tyHash(g3 * 1.7 + 9.1)) * near;
            vec3 mp = vec3(dir * 40.0, y * 60.0);
            float mottle = mix(0.5, tyNoise(mp + 7.7), 1.0 - smoothstep(0.5, 1.2, length(fwidth(mp))));
            grain = grain * 0.6 + mottle * 0.4;
            blue = abs(blue - fleck);
            diffuseColor.rgb *= mix(vec3(1.0), vec3(0.034, 0.08, 0.254) * 1.25, blue);
            diffuseColor.rgb *= 0.82 + 0.3 * grain;
            float scuff = smoothstep(0.62, 0.8, tyFbm(vec3(dir * 4.0, y * 22.0) + sd * 2.3)) * (0.5 + 0.5 * tyNoise(vec3(dir * 30.0, y * 3.0)));
            diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, vec3(0.42, 0.42, 0.44), 0.55) + vec3(0.06), scuff * 0.7);
          }
          #endif
          // hits: on the road's side, at bumper height, in patches; the paint scraped off in streaks round the tyre
          float face = smoothstep(-0.25, 0.8, dot(dir, vWear.xy));
          float band = exp(-pow((y - 0.4) / 0.27, 2.0));
          float spot = smoothstep(0.32, 0.72, tyFbm(vec3(dir * 1.6, y * 3.0) + sd));
          float hit = vWear.z * face * band * spot * (0.5 + luck);
          float streak = tyFbm(vec3(dir * 2.2, y * 30.0) + sd * 1.9);
          float bare = smoothstep(1.0 - hit, 1.2 - hit, streak);
          vec3 rubber = vTyRub * 1.7 + vec3(0.014, 0.013, 0.012);
          // (round the bare rubber, a smear of tyre: darker paint)
          diffuseColor.rgb *= 1.0 - 0.4 * smoothstep(0.0, 0.6, hit) * (1.0 - bare) * tyNoise(vec3(dir * 5.0, y * 12.0) + sd);
          diffuseColor.rgb = mix(diffuseColor.rgb, rubber, bare);
          // dirt: road spray from below, blotches, rain runs down; grey-brown, so on a black tyre it is dust
          float low = 1.0 - smoothstep(0.0, 0.42, y);
          float blot = tyFbm(vec3(dir * 3.1, y * 4.5) + sd * 0.6);
          float runs = tyNoise(vec3(dir * 9.0, y * 1.2) + sd * 1.3);
          float grime = vWear.w * (0.9 * low * (0.55 + 0.7 * blot) + 0.6 * smoothstep(0.45, 0.85, blot) + 0.4 * smoothstep(0.6, 0.9, runs));
          // (the evening light is strong and the tone mapping folds a white tyre's brightness: grime has to take most of it
          // away to show, and it adds dust)
          vec3 dust = vec3(0.05, 0.043, 0.032) * (0.75 + 0.5 * blot);
          diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.13, 0.115, 0.09) + dust, clamp(grime, 0.0, 0.85));
        }`);
  };
  mat.customProgramCacheKey = () => `tyrewear3${variant}`;
  if (variant) return (MATS[variant] = mat);
  return (MAT = mat);
}

// each stack's own number, which its scrapes and dirt come from: its place in its wall, also where it is drawn by another mesh
// (the fine ones near the car, tyredraw.js)
export function seeds(n) {
  const a = new Float32Array(n);
  for (let i = 0; i < n; i++) a[i] = i;
  return new THREE.InstancedBufferAttribute(a, 1);
}

// A wall's mesh. stacks: [{ x, z, y, road: [x, z] (unit, towards the road), colour, hit (0..1: how much it is hit),
// short, yaw }], y the ground under it. A stack with no yaw is turned at random; `short` is a stack of four.
// seed: the wall's own, so each wall is weathered its own way.
export function tyreWallMesh(stacks, seed = 7, shape = tyreStack(), mat = tyreMaterial()) {
  const n = stacks.length;
  const wear = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4);
  // (an instanced mesh's per-instance attributes live on its geometry: each wall gets a geometry of its own over the
  // shape's shared buffers, with its own aWear)
  const base = shape, g = new THREE.BufferGeometry();
  g.setIndex(base.index);
  for (const a in base.attributes) g.setAttribute(a, base.attributes[a]);
  g.setAttribute('aWear', wear);
  const lean = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4);
  g.setAttribute('aLean', lean);
  g.setAttribute('aSeed', seeds(n));
  const im = new THREE.InstancedMesh(g, mat, n);
  // (its shadow from the tyres where they are drawn, only where a stack is drawn off true: the Audru rallycross's; Pirita's
  // walls keep the plain depth program, no new shader for the hotlapped laps)
  if (stacks.some((st) => st.lean || st.top === false)) im.customDepthMaterial = tyreDepthMaterial();
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color();
  let sd = seed >>> 0 || 1;
  const rnd = () => ((sd = (sd * 1103515245 + 12345) >>> 0) / 4294967296);
  // where the cars went in: a slow wave of chance along the wall, sharpened, so the hits come in clusters
  const ph = rnd() * 50, ph2 = rnd() * 50;
  for (let k = 0; k < n; k++) {
    const st = stacks[k];
    const yaw = (st.yaw ??= rnd() * 6.283);
    p.set(st.x, st.y, st.z);
    q.setFromAxisAngle(up, yaw);
    s.set(1, st.short ? 0.8 : 1, 1);
    im.setMatrixAt(k, m.compose(p, q, s));
    // the road's way in the stack's own frame (a turn by yaw about y takes local (x, z) to (x cos + z sin, -x sin + z cos))
    const co = Math.cos(yaw), si = Math.sin(yaw), [rx, rz] = st.road;
    const wave = Math.max(0, Math.sin(k * 0.21 + ph) * 0.6 + Math.sin(k * 0.083 + ph2) * 0.6 - 0.15);
    let hit = Math.min(1, wave * 0.9 + (rnd() < 0.1 ? 0.35 + rnd() * 0.4 : rnd() * 0.15));
    hit *= st.hit ?? 1;
    // (a stack that must look hit at least so much: hitMin; its own dirt: dirt. Audru rallycross's apexes)
    if (st.hitMin) hit = Math.max(hit, st.hitMin);
    let dirt = 0.35 + rnd() * 0.65;
    if (st.dirt != null) dirt = st.dirt;
    wear.setXYZW(k, co * rx - si * rz, si * rx + co * rz, hit, dirt);
    // the paint's own shade: whites aged towards cream, reds faded towards brick, blacks greyed by the sun
    c.copy(st.colour);
    const age = rnd();
    if (st.colour === RED) c.lerp(new THREE.Color(0.62, 0.2, 0.17), age * 0.55);
    else if (st.colour === BLACK) c.multiplyScalar(0.9 + age * 0.55);
    else c.lerp(new THREE.Color(0.93, 0.89, 0.79), age * 0.6);
    c.multiplyScalar(st.colour === BLACK ? 0.9 + rnd() * 0.12 : 0.55 + rnd() * 0.45);
    im.setColorAt(k, c);
    // (lean: [2nd back, 3rd back, 2nd side, 3rd side] m; top: false for a stack whose top tyre is missing)
    if (st.lean || st.top === false) lean.setXYZW(k, st.lean?.[0] || 0, st.top === false ? -1 : st.lean?.[1] || 0, st.lean?.[2] || 0, st.lean?.[3] || 0);
  }
  im.instanceMatrix.needsUpdate = true;
  im.instanceColor.needsUpdate = true;
  im.computeBoundingSphere();
  im.castShadow = true;
  im.matrixAutoUpdate = false;
  im.userData.within = WALL_SEEN;       // (past that a stack is a pixel or two: not drawn, src/still.js)
  im.userData.stacks = stacks;          // (where each stood and how it was turned: tyredraw.js moves them)
  return im;
}

// the way to the road from stack k of a wall along pts ([x, z, ...]), the wall's way (ux, uz): side 1 is (uz, -ux),
// where the Rummu and Merivälja walls have the road; -1 the other side (Raiduri's)
export function roadSideOf(pts, k, side) {
  const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [(side * (b[1] - a[1])) / l, (-side * (b[0] - a[0])) / l];
}
