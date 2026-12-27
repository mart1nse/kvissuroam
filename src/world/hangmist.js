// Mist that hangs over water (Martin, 26 Dec 2026, of twenty things for Riga: "18", a mist off the river that rolls under the bridges; and of the northern
// lights' water in Hämeenlinna and Helsinki: "mist off the water"): low banks of it, each on the water itself, drifting down the wind and gone again.
//
//   const m = createHangMist(scene, { water, colour, sunWay, jobs, phone });
//   water(x, z)   the height of the water's face there, NaN where there is none, undefined where the map is not here yet
//   m.update(t, dt, camera, near, far)   once a frame; m.again() as more of the map came; m.amount the slider; m.detail(k) the rung
//
// How: one piece of copies of one upright sheet turned to the camera, its billows read from the mist's small body of noise (src/mistnoise.js): no picture of
// its own, one program. Where the banks stand is a grid of 14 m cells of the map, each with a place and a number of its own, found in the queue as the
// camera goes and remembered: how far the water reaches round each says how wide it is, how high and how far it may drift, so a canal has small ones
// and a river great ones, and none ever comes ashore. A bank lives some 50 s: it comes up, drifts, thins. All of that is worked out in the corners' program.
// - Never into the frame's alpha (src/wetalpha.js), not in the mirrors' looks.
import * as THREE from 'three';
import { haze, roundPlaces } from '../still.js';
import { MIST_NOISE } from '../mistnoise.js';
import { WIND, WIND_GLSL } from './wind.js';

const CELL = 14, AROUND = [0, 1, 0.7071, 0.7071, 1, 0, 0.7071, -0.7071, 0, -1, -0.7071, -0.7071, -1, 0, -0.7071, 0.7071];
const ROOM = [4, 7, 12, 20, 32];
export const HANG_VERT = /* glsl */ `
attribute vec4 aAt;       // the middle of its way (its foot on the water); its number
attribute vec4 aLook;     // half its width, its height, how far it drifts to each side (m), how thick
uniform vec3 uCam, uSun;
uniform float uTime, uAmt, uReach;
varying vec3 vP;          // across (-1 to 1), up (0 to 1), half its width (m)
varying vec4 vK;          // how much of it, its number, towards the sun, its height (m)
varying float vFar;
${WIND_GLSL}
void main() {
  float life = 46.0 + 26.0 * fract(aAt.w * 7.13), a = fract(uTime / life + aAt.w), n = floor(uTime / life + aAt.w);
  float own = fract(sin((aAt.w + n * 0.37) * 91.7) * 437.5);      // (another bank each time)
  vec3 p = aAt.xyz;
  p.xz += uWind.xy * (a - 0.5) * 2.0 * aLook.z;
  vec2 to = uCam.xz - p.xz;
  float l = max(length(to), 0.01), h = aLook.y * (0.7 + 0.6 * own);
  float k = uAmt * aLook.w * smoothstep(0.0, 0.3, a) * (1.0 - smoothstep(0.65, 1.0, a)) * (0.5 + 0.5 * own);
  // (gone near the camera, from high above, and at the end of its reach)
  k *= smoothstep(4.0, 26.0, l) * (1.0 - smoothstep(0.30, 0.75, (uCam.y - p.y - h) / l)) * (1.0 - smoothstep(0.75, 1.0, l / uReach));
  vP = vec3(position.x, position.y, aLook.x); vK = vec4(k, fract(aAt.w + n * 0.618), 0.0, h); vFar = l;
  if (k < 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  p += vec3(-to.y, 0.0, to.x) / l * position.x * aLook.x;
  p.y += position.y * h - 0.05 * h;
  float s = max(dot(normalize(p - uCam), uSun), 0.0);
  vK.z = s * s * s;
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;
export const HANG_FRAG = /* glsl */ `
precision highp sampler3D;
uniform sampler3D tNoise;
uniform vec3 uCol, uSunCol;
uniform float uTime;
uniform vec2 uHaze;
varying vec3 vP;
varying vec4 vK;
varying float vFar;
void main() {
  float x = vP.x * vP.z, y = vP.y, h = y * vK.w;
  float a = texture(tNoise, vec3(x * 0.021 + vK.y * 5.0, h * 0.035 - uTime * 0.004, vK.y * 3.0 + uTime * 0.010)).r;
#ifdef HANG_LITE
  float n = a;
#else
  float b = texture(tNoise, vec3(x * 0.062 + (a - 0.5) * 0.5 - uTime * 0.012, h * 0.11 - uTime * 0.018, vK.y * 7.0 + uTime * 0.021)).r;
  float n = 0.58 * a + 0.42 * b;
#endif
  // (lowest and thickest at the water, its top a line of billows, its ends drawn out thin)
  float side = 1.0 - smoothstep(0.35, 1.0, abs(vP.x)), top = 0.18 + 1.25 * side * smoothstep(0.30, 0.75, n);
  float o = (1.0 - smoothstep(top * 0.35, top, y)) * (1.0 - smoothstep(0.72, 1.0, y)) * smoothstep(-0.05, 0.30 + 0.25 * (1.0 - n), y) * side * (0.45 + 1.1 * smoothstep(0.38, 0.72, n)) * vK.x;
  o = 0.80 * (1.0 - exp(-1.9 * o)) * (1.0 - 0.94 * smoothstep(uHaze.x, uHaze.y, vFar));
  if (o < 0.004) discard;
  vec3 c = uCol * (0.74 + 0.48 * n + 0.14 * y) + uSunCol * vK.z * (0.7 + 0.8 * n);
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * o, o);
}`;

export function createHangMist(scene, { water, colour, sunWay, jobs, phone = false, many = phone ? 40 : 170, reach = phone ? 240 : 560, sunCol = [0.42, 0.22, 0.18], name = 'mist on the water' } = {}) {
  const at = new Float32Array(many * 4), look = new Float32Array(many * 4);
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3));
  g.setIndex([0, 1, 2, 1, 3, 2]);
  const bAt = new THREE.InstancedBufferAttribute(at, 4).setUsage(THREE.DynamicDrawUsage), bLook = new THREE.InstancedBufferAttribute(look, 4).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aAt', bAt); g.setAttribute('aLook', bLook);
  g.instanceCount = 0;
  const U = { tNoise: MIST_NOISE, uWind: WIND, uTime: { value: 0 }, uAmt: { value: 1 }, uReach: { value: reach }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunWay }, uCol: { value: new THREE.Color() }, uSunCol: { value: new THREE.Color(...sunCol) }, uHaze: { value: new THREE.Vector2(100, 1000) } };
  const mat = new THREE.ShaderMaterial({ name, uniforms: U, vertexShader: HANG_VERT, fragmentShader: HANG_FRAG, defines: phone ? { HANG_LITE: 1 } : {}, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  const mesh = new THREE.Mesh(g, mat);
  roundPlaces(g, at, 4, 0);
  mesh.name = name; mesh.renderOrder = 3; mesh.visible = false;
  haze.inAside(mesh, false);
  scene.add(mesh);

  // a cell of the map: [x, the water's height, z, how far it is water all round, its number] or null; not kept where the map is not here
  const cells = new Map();
  let unsure = false;
  const wet = (x, z) => { const l = water(x, z); if (l === undefined) { unsure = true; return false; } return l === l; };
  function cell(i, j) {
    const key = i * 65536 + j;
    let c = cells.get(key);
    if (c !== undefined) return c;
    const r = Math.sin(i * 127.1 + j * 311.7) * 43758.5453, q = Math.sin(i * 269.5 + j * 183.3) * 43758.5453, u = r - Math.floor(r), v = q - Math.floor(q);
    const x = (i + 0.2 + 0.6 * u) * CELL, z = (j + 0.2 + 0.6 * v) * CELL, y = water(x, z);
    if (y === undefined) return null;
    c = null;
    if (y === y) {
      let room = 0;
      unsure = false;
      for (let k = 0; k < ROOM.length && room === k; k++) {
        let all = true;
        for (let a = 0; a < 16 && all; a += 2) all = wet(x + AROUND[a] * ROOM[k], z + AROUND[a + 1] * ROOM[k]);
        if (all) room = k + 1;
      }
      if (room) c = [x, y, z, ROOM[room - 1], (u * 7.7 + v) % 1];
      if (unsure) return c;
    }
    cells.set(key, c);
    return c;
  }
  let fx = Infinity, fz = Infinity, filling = false, stale = true, amount = 1, detail = 1;
  function* fill() {
    const X = fx, Z = fz, i0 = Math.floor(X / CELL), j0 = Math.floor(Z / CELL), R = Math.ceil(reach / CELL), found = [];
    if (cells.size > 60000) cells.clear();
    for (let j = -R; j <= R; j++) {
      for (let i = -R; i <= R; i++) {
        const d2 = (i * i + j * j) * CELL * CELL;
        if (d2 > reach * reach) continue;
        const c = cell(i0 + i, j0 + j);
        if (!c) continue;
        // (on open water fewer and greater ones, the farther the fewer)
        const wide = c[3] / 32, d = Math.sqrt(d2);
        if (((c[4] * 13.7) % 1) > (1 - 0.72 * wide) * (1 - 0.55 * d / reach)) continue;
        found.push([d, c]);
      }
      if (jobs.late()) yield;
    }
    found.sort((a, b) => a[0] - b[0]);
    const n = Math.min(many, found.length), step = found.length > many ? found.length / many : 1;      // (more than there is room for: every so many-th, near and far alike)
    for (let k = 0; k < n; k++) {
      const [d, c] = found[Math.floor(k * step)], half = Math.min(46, c[3] * 1.25) * (0.85 + 0.3 * c[4]) * (1 + 0.35 * d / reach);
      at[k * 4] = c[0]; at[k * 4 + 1] = c[1]; at[k * 4 + 2] = c[2]; at[k * 4 + 3] = c[4];
      look[k * 4] = half; look[k * 4 + 1] = 1.2 + half * 0.15; look[k * 4 + 2] = Math.min(20, c[3] * 0.55); look[k * 4 + 3] = c[3] < 8 ? 0.8 : 1;
    }
    g.instanceCount = n;
    roundPlaces(g, at, 4, n, 95);            // (the widest bank is 70 m to each side and drifts 20)
    bAt.needsUpdate = bLook.needsUpdate = true;
    filling = false;
  }
  const lift = (c) => { const l = (0.3 * c.r + 0.59 * c.g + 0.11 * c.b); c.r += (l - c.r) * 0.45; c.g += (l - c.g) * 0.45; c.b += (l - c.b) * 0.45; };
  return {
    mesh, uniforms: U, get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); }, detail(k) { detail = k; }, again() { stale = true; },
    update(t, dt, camera, near, far) {
      const on = amount > 0.01 && MIST_NOISE.value && detail > 0, p = camera.position;
      if (on && !filling && ((p.x - fx) ** 2 + (p.z - fz) ** 2 > 2500 || stale)) { fx = p.x; fz = p.z; stale = false; filling = true; jobs.add(fill, name); }
      mesh.visible = on && g.instanceCount > 0;
      if (!mesh.visible) return;
      U.uTime.value = t % 36000; U.uAmt.value = amount * (detail < 1 ? 0.85 : 1); U.uCam.value.copy(p); U.uHaze.value.set(near, far);
      U.uCol.value.copy(colour).multiplyScalar(1.18); lift(U.uCol.value);
    },
    info: () => ({ shown: g.instanceCount, cells: cells.size }),
  };
}
