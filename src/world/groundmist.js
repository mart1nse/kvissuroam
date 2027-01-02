// Low mist drifting over the ground (Martin, 17 Dec 2026, with two clips of ground fog rolling low over a floor: "some
// lower level hazy-misty-cloud-like formations above the ground. moving around, with great detail but totally cheap.
// size wise from like a smaller car to half a bus or so with varying sizes ... 1 slider for amount, 1 slider for size
// (or how long it reaches from the lower level of the road/grass). let the fog or haze color existing slider impact
// this similarly").
//
// One piece of copies of one upright sheet (two triangles each), turned about its upright to face the camera, in a box
// that goes with the camera. Each patch drifts with the wind and a slow weave of its own; the page works out where
// each stands (a few dozen, a handful of multiplications and the ground's height each, nothing made) and sends their
// places as one small list a frame (1 KB). The billows are drawn per pixel from a cheap hashed noise (no picture),
// rolling and rising slowly inside each patch, denser at its foot, its top torn into wisps. The colour is the haze's
// own (scene.fog.color: FOG DARKNESS, FOG COLOUR and the sky's warmth all reach it), lit a little towards the sun.
// Not in the looks the car's paint and the water mirror; none inside a house (`roofAt`), none seen from high above.
// The count follows the graphics level (`detail`). One program, made with the rest at the start.
import * as THREE from 'three';
import { haze } from '../still.js';
import { thickens } from '../thickair.js';
import { dried } from '../wetalpha.js';
import { sunDirection } from './sky.js';
import { MIST_LIGHT, MIST_LIGHT_VERT, MIST_LIGHT_FRAG, mistLightAt } from './mistlight.js';

const VERT = /* glsl */ `
${MIST_LIGHT_VERT}
attribute vec4 aInst;      // where the patch's foot stands (xyz) and how much of it shows (w)
attribute vec4 aShape;     // its width and height (m), and two numbers of its own
attribute vec4 aFoot;      // the ground under its quarters across (m, from the foot's middle): -0.5, -0.25, 0.25, 0.5
uniform vec3 uCam;
varying vec2 vUv;
varying vec4 vShape;
varying float vA, vSun, vNear;
varying vec3 vView;
uniform vec3 uSun;
void main() {
  vA = aInst.w;
  vShape = aShape;
  vUv = position.xy;
  if (aInst.w <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }      // (nothing of it: no pixels)
  vec2 to = uCam.xz - aInst.xz;
  float l = max(length(to), 0.001);
  vec3 right = vec3(-to.y / l, 0.0, to.x / l);
  // (the sheet's columns stand on the ground under each, so up and down a slope it lies along the road, Martin 17 Dec:
  // "let the low mist be attached to the road/bottom layer. currently if i drive up or down it gets a bit off")
  float c = position.z;
  float g = c < 0.5 ? aFoot.x : c < 1.5 ? aFoot.y : c < 2.5 ? 0.0 : c < 3.5 ? aFoot.z : aFoot.w;
  vec3 w = aInst.xyz + right * position.x * aShape.x + vec3(0.0, g + position.y * aShape.y, 0.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
  // (towards the sun the mist is lit through: the camera looking along the sun's way past the patch)
  vec3 v = w - uCam;
  vSun = max(dot(normalize(v), uSun), 0.0);
  vView = v;      // (per pixel for the light against the sun: a sheet is wide, and its corners' way to it drew a box)
  // (thinned by its own distance from the camera too, so a car driving through a patch sees it part round it)
  vNear = smoothstep(2.5, 11.0, length(v));
  ${mistLightAt('w')}
}`;
const FRAG = /* glsl */ `
${MIST_LIGHT_FRAG}
uniform float uTime;
uniform vec3 uCol;
uniform float uBack;
varying vec2 vUv;
varying vec4 vShape;
varying float vA, vSun, vNear;
varying vec3 vView;
uniform vec3 uSun;
float mh(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float mn(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mh(i), mh(i + vec2(1.0, 0.0)), f.x), mix(mh(i + vec2(0.0, 1.0)), mh(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float s = 0.5 * mn(p) + 0.25 * mn(p * 2.03 + vec2(1.7, 9.2));
#ifndef MIST_LITE
  s += 0.125 * mn(p * 4.01 + vec2(8.3, 2.8)) + 0.0625 * mn(p * 8.05 + vec2(3.1, 6.4));
  return s / 0.9375;
#else
  return s / 0.75;
#endif
}
void main() {
  float u = vUv.x, y = vUv.y;                         // (u -0.5 to 0.5 across, y 0 at the foot to 1 at the top)
  // (the body: soft across, gone at the sheet's sides and top, and coming in slowly from its foot, which stands on the
  // ground: no hard line where it meets it; nothing read where it is nothing)
  float ex = abs(u) * 2.0 / (1.0 - 0.3 * y);
  float env = exp(-2.2 * ex * ex) * (1.0 - smoothstep(0.7, 1.0, ex)) * smoothstep(0.0, 0.42, y) * (1.0 - smoothstep(0.8, 1.0, y));
  if (env < 0.01) discard;
  // (the billows, in metres so a big patch has as fine a detail as a small one: rolling with the wind and rising
  // slowly, the noise bent by a coarser one so they curl)
  vec2 p = vec2(u * vShape.x, y * vShape.y) * 0.55 + vShape.zw * 37.0;
  float t = uTime;
  vec2 q = p * 0.5 + vec2(t * 0.04, -t * 0.05);
  vec2 warp = vec2(mn(q + vec2(t * 0.03, 0.0)), mn(q + vec2(5.2, 1.3 - t * 0.025))) - 0.5;
  float d = fbm(p + 1.6 * warp + vec2(t * 0.05, -t * 0.08));
  // (the top torn into wisps by the noise, the clumps thicker than the channels between them, the foot densest)
  float top = 1.0 - smoothstep(0.15, 0.95, y + 0.7 * (d - 0.5));
  float a = min(0.9, env * top * (0.35 + 0.65 * smoothstep(0.38, 0.72, d)) * (2.2 - 1.1 * y)) * vA * vNear;
  if (a < 0.004) discard;
  // (the haze's colour, lighter where the billow is thick and towards the sun)
  vec3 col = uCol * (0.8 + 0.4 * d) * (1.0 + 0.45 * vSun * vSun * vSun);
  col = mistRays(col, vSun, d);      // (the sun's rays through the trees light it: src/world/mistlight.js)
  // (the medium mist before the sun seen against the light, as the low clouds: uBack 1 there, 0 the low mist)
  if (uBack > 0.0) { vec4 ba = mistBack(col, a, max(dot(normalize(vView), uSun), 0.0), uBack * smoothstep(0.45, 0.8, d), uBack * smoothstep(0.2, 0.45, d), uCol); col = ba.rgb; a = ba.a; }
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * a, a);
}`;

// scene, fogColor (the scene's fog colour, read as it is each frame); phone: fewer patches, nearer, two sizes of noise.
// Returns { update(camera, elapsed, world), amount (the look's `gmist`, LOW MIST: 0 none, 1 every patch), size (the look's
// `gmsize`, LOW MIST SIZE: 1 a car's length to half a bus's, about a metre to two and a half high), detail }.
// Through the drone's long lens (`far` of update, lensMist in src/longlens.js) they lie round what the lens looks at, not round the camera: Martin, 2 Jan
// 2027, "long drone view shots, perhaps asllow for soem amount of low and medium mist to be shown there?" `least`: at least so much of them there,
// whatever the city's own amount (many have none low down), and `under`: their floor no higher than this (m; the towns' medium mist floats 20 m up, over such a picture).
// The medium mist is the same made again with its floor `lift` metres up and bigger patches (`big`), its own seed.
const LENS_THIN = 0.85;      // (a long lens lays the patches one behind another: each a little thinner there, or a street was gone behind them)
export function createGroundMist(scene, fogColor, { phone = false, lift: lift0 = 0, big = 1, seed: seed0 = 4111, amount: amount0 = 0.45, spread: spread0 = 0, name = 'ground mist', least = 0, under = 1e9, count = phone ? 36 : 100, box = phone ? 64 : 90 } = {}) {
  const N0 = count, N = least > 0 ? count * 2 : count;      // (patches: round the camera, half as many again before the lens, twice as many in its large box)
  let B = box;                                              // (the box they lie in, m a side)
  let seed = seed0;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // each patch: where it began in the box (0 to 1), how fast it drifts, its weave, and its own number
  const base = new Float32Array(N * 2), speed = new Float32Array(N), own = new Float32Array(N), inHouse = new Uint8Array(N);
  const shape = new Float32Array(N * 4), inst = new Float32Array(N * 4), foot = new Float32Array(N * 4), low = new Float32Array(N), full = new Float32Array(N), share = new Float32Array(N).fill(1);      // (share: how much of the mist lies there: dried.mist, src/world/riga/dry.js)
  for (let i = 0; i < N; i++) {
    base[i * 2] = rnd(); base[i * 2 + 1] = rnd(); speed[i] = 0.5 + rnd(); own[i] = rnd();
    const k = rnd();
    shape[i * 4] = 3.2 + 3.6 * k * k;                  // (a small car's length to half a bus's)
    shape[i * 4 + 1] = 1.0 + 1.4 * rnd();
    shape[i * 4 + 2] = rnd(); shape[i * 4 + 3] = rnd();
  }
  const g = new THREE.InstancedBufferGeometry();
  // (five columns, so the foot can follow the ground across; the column's number in z)
  const pos = [], idx = [];
  for (let r = 0; r < 2; r++) for (let j = 0; j < 5; j++) pos.push(-0.5 + j * 0.25, r, j);
  for (let j = 0; j < 4; j++) idx.push(j, j + 1, j + 5, j + 1, j + 6, j + 5);
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  const shapeAttr = new THREE.InstancedBufferAttribute(shape, 4);
  const instAttr = new THREE.InstancedBufferAttribute(inst, 4).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aShape', shapeAttr);
  g.setAttribute('aInst', instAttr);
  const footAttr = new THREE.InstancedBufferAttribute(foot, 4).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aFoot', footAttr);
  const U = { uTime: { value: 0 }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunDirection() }, uCol: { value: fogColor }, uBack: { value: lift0 > 0 ? 1 : 0 }, ...MIST_LIGHT };
  const mat = new THREE.ShaderMaterial({ name: 'ground mist', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, defines: phone ? { MIST_LITE: 1 } : {}, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = name;
  mesh.frustumCulled = false;            // (it is wherever the camera is)
  mesh.renderOrder = 2;
  haze.inAside(mesh, false);             // (not in the small looks round the car, nor the water's mirror)
  scene.add(mesh);

  let spot = null, amount = amount0, floor = lift0, spread = spread0, size = 1, wide = 1, detail = 1, n = N0, next = 0, turn = 0, sizeWas = 1, wideWas = 1;
  let lens = 0, show = 1, was = 0, bx = 0, bz = 0;      // (0 round the camera, else how many of its boxes wide the one before the lens is; how much shows while that changes)
  const sized = () => {
    // (the size slider reaches the height most: "how long it reaches from the lower level"; the width a little less)
    // (the width slider, `gmwide` LOW MIST WIDTH, widens them alone: Martin 17 Dec, "wider diameter ... as an additional tweaking option")
    const w = Math.pow(size, 0.6) * wide * big * (lens > 1 ? 1.35 : 1);
    for (let i = 0; i < N; i++) { const k = own[i]; shape[i * 4] = (3.5 + 4.5 * shape[i * 4 + 2] * shape[i * 4 + 2]) * w; shape[i * 4 + 1] = (1.1 + 1.7 * k) * size * Math.sqrt(big); }
    shapeAttr.needsUpdate = true; sizeWas = size; wideWas = wide;
  };
  const counted = () => { n = Math.round((lens > 1 ? N : lens ? (N + N0) / 2 : N0) * detail); g.instanceCount = n; if (next >= n) next = 0; };
  counted(); sized();
  // once a frame: every patch's place and how much of it shows
  function place(c, t, world) {
    const much = lens ? Math.max(amount, least) : amount, lift = lens ? Math.min(floor, under) : floor, thin = lens ? show * LENS_THIN : show;
    const half = B / 2, edge = B * 0.14;
    turn++;
    // (a few patches a frame are asked whether they stand in a house)
    for (let j = 0; j < 8; j++) {
      const i = next; next = (next + 1) % n;
      const x = inst[i * 4], z = inst[i * 4 + 2];
      const rf = world.roofSoon(x, z), gh = world.heightAt(x, z);
      inHouse[i] = rf === undefined || (rf > gh + 0.5 && rf > gh + lift) || world.litRoom(x, gh, z) ? 1 : 0;      // (the medium mist floats over a low roof; a square's roofs not known yet: not shown; a hall one drives into has no roof of the map's)
      if (lift0 === 0) share[i] = dried.mist(x, z, world);
    }
    for (let i = 0; i < n; i++) {
      const r = own[i], s = speed[i];
      let fx = (base[i * 2] * B + 0.55 * t * s + 3.0 * Math.sin(t * 0.07 + r * 40) - bx) / B + 0.5;
      let fz = (base[i * 2 + 1] * B + 0.22 * t * s + 3.0 * Math.cos(t * 0.06 + r * 55) - bz) / B + 0.5;
      fx -= Math.floor(fx); fz -= Math.floor(fz);
      const qx = (fx - 0.5) * B, qz = (fz - 0.5) * B, x = bx + qx, z = bz + qz, dx = x - c.x, dz = z - c.z;
      const o = i * 4, h = shape[o + 1], hw = shape[o] * 0.5;
      const far = Math.abs(x - inst[o]) + Math.abs(z - inst[o + 2]) > 2;      // (come in again elsewhere: its ground is another)
      inst[o] = x; inst[o + 2] = z;
      // (gone out at the box's faces, where a patch comes in again on the far side; thinning from some 14 m as the
      // camera nears it, a big one sooner, so driving into a patch it is mostly gone, Martin 17 Dec: "if i drive
      // through them make them disappear more"; never inside a sheet)
      const d = Math.sqrt(dx * dx + dz * dz);
      let a = Math.min(1, (half - Math.max(Math.abs(qx), Math.abs(qz))) / edge) * thin;
      // (in drifting stretches, not evenly: a broad slow pattern over the land says how many of them show there)
      const cl = 0.55 + 0.45 * Math.sin(x * 0.019 + 1.3 + t * 0.004) * Math.sin(z * 0.023 - 0.7);
      a *= Math.min(1, Math.max(0, ((much * share[i] + (spot ? spot.add * Math.max(0, 1 - Math.hypot(x - spot.x, z - spot.z) / spot.r) : 0)) * (0.5 + cl) - r) * 6));
      full[i] = inHouse[i] ? 0 : a;                                   // (what lies there, whoever looks: `thickens` below)
      a *= Math.min(1, Math.max(0, (d - 3 - hw * 0.3) / (8 + hw * 0.4)));
      if (a <= 0.01 || inHouse[i]) { inst[o + 3] = 0; continue; }     // (no ground asked for one that does not show)
      // (its foot on the ground under each of its five columns, never in it: a sheet put into the ground was cut by it
      // in a straight line, Martin 17 Dec, "the leading edge ... fairly straight cut"; and one level foot over a slope
      // stood off the road, "if i drive up or down it gets a bit off". Each column the higher of the ground there and
      // half way to the next, so the straight bottom between two columns stays over a hump between them)
      // (past 22 m a patch's ground is asked again every fourth frame, in turn: it drifts and turns by centimetres meanwhile,
      // and nine heights a patch a frame over a kerbed street were 0.25 ms of every frame, 22 Dec 2026)
      if (d > 22 && !far && inst[o + 3] > 0 && ((turn + i) & 3) !== 0) {
        a *= Math.min(1, Math.max(0, 1.6 - 2.2 * (c.y - inst[o + 1] - h * 0.5) / d));
        inst[o + 3] = a > 0.01 ? a : 0;
        continue;
      }
      const ex = -dz / Math.max(d, 0.001) * hw, ez = dx / Math.max(d, 0.001) * hw;
      const g0 = world.heightAt(x - ex, z - ez), g1 = world.heightAt(x - ex * 0.5, z - ez * 0.5), gm = world.heightAt(x, z);
      const g3 = world.heightAt(x + ex * 0.5, z + ez * 0.5), g4 = world.heightAt(x + ex, z + ez);
      const ga = world.heightAt(x - ex * 0.75, z - ez * 0.75), gb = world.heightAt(x - ex * 0.25, z - ez * 0.25);
      const gc = world.heightAt(x + ex * 0.25, z + ez * 0.25), gd = world.heightAt(x + ex * 0.75, z + ez * 0.75);
      // (a floating layer's patches each at a height of their own about its floor, a fifth of it to twice it, and
      // rising and sinking slowly: Martin 17 Dec, of the medium mist, "some patches a bit more higher and some lower")
      const lf = spread > 0 ? lift * Math.max(0.2, 1 + spread * ((shape[o + 3] * 2 - 1) * 0.85 + 0.25 * Math.sin(t * 0.05 + r * 31))) : lift;
      const ym = Math.max(gm, gb, gc), y = ym + 0.03 + lf;
      inst[o + 1] = y; low[i] = ym;
      foot[o] = Math.max(g0, ga) - ym; foot[o + 1] = Math.max(g1, ga, gb) - ym; foot[o + 2] = Math.max(g3, gc, gd) - ym; foot[o + 3] = Math.max(g4, gd) - ym;
      // (none seen from well above)
      a *= Math.min(1, Math.max(0, 1.6 - 2.2 * (c.y - y - h * 0.5) / Math.max(d, 1)));
      inst[o + 3] = a > 0.01 ? a : 0;
    }
    instAttr.needsUpdate = true; footAttr.needsUpdate = true;
  }
  // how thick they lie round a place, for whoever asks (src/thickair.js): what hangs there, not the little of it that a camera close by is let see
  thickens((x, y, z) => {
    if (!mesh.visible) return 0;
    let k = 0;
    for (let i = 0; i < n; i++) {
      if (full[i] < 0.02) continue;
      const o = i * 4, dx = inst[o] - x, dz = inst[o + 2] - z, r = shape[o] * 0.5, q = (dx * dx + dz * dz) / (r * r);
      if (q < 1 && (floor < 1 || Math.abs(inst[o + 1] + shape[o + 1] * 0.5 - y) < shape[o + 1] * 0.6 + 0.5)) k += full[i] * (1 - q);
    }
    return k * 0.6;
  });
  return {
    mesh,
    // (the patches as placed this frame, for the sun's beams under the medium mist: foot xyz and how much shows, width,
    // height and own numbers, the ground under each, how many are in use)
    inst, shape, low, get count() { return n; },
    get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); },
    // (a place that has mist of its own whatever the amount: { x, z, r, add }, add at its middle and none r metres off)
    set spot(v) { spot = v; },
    get size() { return size; }, set size(v) { size = Math.min(3, Math.max(0.3, v)); },
    get spread() { return spread; }, set spread(v) { spread = Math.min(1.2, Math.max(0, v)); },
    get lift() { return floor; }, set lift(v) { floor = Math.min(30, Math.max(0, v)); },
    get wide() { return wide; }, set wide(v) { wide = Math.min(4, Math.max(0.3, v)); },
    get detail() { return detail; },
    set detail(k) { detail = Math.min(1, Math.max(0, k)); counted(); },
    // far: what the drone's long lens looks at (lensMist), on: whether it does
    update(camera, elapsed, world, far = null) {
      const to = far?.on && least > 0 ? far.boxes : 0;
      if (to !== lens || show < 1) {      // (gone out, then in again in the other place)
        const dt = Math.min(0.1, Math.max(0, elapsed - was));
        show = to !== lens ? Math.max(0, show - dt / 0.3) : Math.min(1, show + dt / 0.7);
        if (show === 0 && to !== lens) { lens = to; B = box * (lens || 1); inHouse.fill(1); counted(); sized(); }
      }
      was = elapsed;
      if (!lens) { bx = camera.position.x; bz = camera.position.z; } else if (far.on) { bx = far.x; bz = far.z; }
      mesh.visible = (amount > 0.01 || lens > 0 || (spot !== null && Math.hypot(camera.position.x - spot.x, camera.position.z - spot.z) < spot.r + B / 2)) && n > 0;
      if (!mesh.visible || !world) return;
      if (size !== sizeWas || wide !== wideWas) sized();
      const t = elapsed % 3600;
      U.uTime.value = t; U.uCam.value.copy(camera.position);
      place(camera.position, t, world);
    },
  };
}
