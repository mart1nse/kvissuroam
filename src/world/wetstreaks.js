// The street lamps' light on wet stones (Martin, 25 Dec 2026, of Riga's AFTER RAIN: "bring out some street lights to make use of the
// wet look"): under every lamp a long streak that runs over the ground towards the eye, as on any wet street at dusk. A lamp hangs over
// the frame's top or is a few pixels wide, so the frame's own mirror (src/wetmirror.js) has hardly anything of it; here it is worked out.
//
// - One piece of quads, one a lamp for the nearest of them (`N`), lying on the ground along the line from the lamp to the eye. In the pixel: how
//   far a stone there would have to lean to throw this lamp into this eye, how many stones do (they lean a tenth or two of a radian), and
//   how much water gives back at that angle. That alone makes the streak long and narrow, its brightest spot where a still mirror's would be.
// - It lies on the stones' tops and in the puddles, not in the joints nor on what is dry: the ground says in the frame's alpha how wet
//   each pixel is (WETA), and the card lays the light by that (`OneMinusDstAlpha`). So it needs no picture, and phones have it too;
//   and no depth is asked: whatever stands before the ground is dry there, and a phone's coarser ground cut the streaks off.
// - A lamp round the corner throws none: the way from it to the eye is asked for houses, a few lamps a frame, and its streak comes and goes
//   over a quarter of a second. Nothing of it while it is dry.
import * as THREE from 'three';
import { haze } from '../still.js';
import { LAMPS } from './lightrays.js';

const VERT = /* glsl */ `
attribute vec4 aLamp;          // where the lamp hangs, from the piece's own middle; the ground's height under the mirrored spot
attribute vec4 aTint;          // its colour, how much of it
uniform float uLean;
varying vec2 vP;               // along the line from the lamp to the eye, and across it (m)
flat varying vec4 vK;          // the eye's distance, the lamp's height, the eye's height, how much
flat varying vec3 vTint;
varying float vFogDepth;
// (how far a stone at s along the line leans to throw the lamp into the eye, as a slope)
float lean(float s, float D, float H, float h) { float a = inversesqrt(s * s + H * H), b = inversesqrt((D - s) * (D - s) + h * h); return ((D - s) * b - s * a) / (H * a + h * b); }
float cross_(float s, float D, float H, float h) { float a = inversesqrt(s * s + H * H), b = inversesqrt((D - s) * (D - s) + h * h); return (H * a + h * b) / (a + b); }
float where_(float want, float D, float H, float h) { float a = 0.0, b = D; for (int i = 0; i < 7; i++) { float m = 0.5 * (a + b); if (lean(m, D, H, h) > want) a = m; else b = m; } return 0.5 * (a + b); }
void main() {
  vec3 eye = cameraPosition - modelMatrix[3].xyz;
  vec2 to = eye.xz - aLamp.xz;
  float D = max(0.5, length(to)), H = max(0.4, aLamp.y - aLamp.w), h = max(0.35, eye.y - aLamp.w);
  gl_Position = vec4(0.0, 0.0, 2.0, 1.0);
  vP = vec2(0.0); vK = vec4(D, H, h, aTint.a); vTint = aTint.rgb; vFogDepth = 0.0;
  if (aTint.a <= 0.002) return;
  vec2 u = to / D;
  float cut = 2.3 * uLean, s0 = where_(cut, D, H, h), s1 = where_(-cut, D, H, h), sm = 0.5 * (s0 + s1);
  float wide = cut * max(cross_(sm, D, H, h), max(cross_(s0, D, H, h), cross_(s1, D, H, h)));
  vP = vec2(mix(s0, min(s1, D - 0.05), position.y), position.x * wide);
  vec2 g = aLamp.xz + u * vP.x + vec2(-u.y, u.x) * vP.y;
  vec4 mv = viewMatrix * (modelMatrix * vec4(g.x, aLamp.w, g.y, 1.0));
  vFogDepth = -mv.z;
  gl_Position = projectionMatrix * mv;
}`;
const FRAG = /* glsl */ `
uniform float uLean, uK, uFar;
varying vec2 vP;
flat varying vec4 vK;
flat varying vec3 vTint;
varying float vFogDepth;
void main() {
  float s = vP.x, q = vP.y, D = vK.x, H = vK.y, h = vK.z;
  float r1 = sqrt(s * s + q * q + H * H), r2 = sqrt((D - s) * (D - s) + q * q + h * h), a = 1.0 / r1, b = 1.0 / r2;
  // (the half way between lamp and eye, as the stone's own upright would have to stand)
  vec3 m = vec3((D - s) * b - s * a, H * a + h * b, -q * (a + b));
  float t2 = (m.x * m.x + m.z * m.z) / (m.y * m.y), k = 1.0 / (uLean * uLean);
  float many = exp(-t2 * k) * k * 0.3183;
  float f = 1.0 - 0.5 * length(m), F = 0.03 + 0.97 * f * f * f * f * f;
  float l = many * F * a * a * r2 / h * uK;
  l = l / (1.0 + 0.55 * l) * (1.0 - smoothstep(0.55 * uFar, 0.95 * uFar, vFogDepth)) * smoothstep(0.5, 2.5, r2);
  gl_FragColor = vec4(vTint * (l * vK.w), 1.0);
}`;

export function createWetStreaks(scene, { phone = false } = {}) {
  const N = phone ? 14 : 30, R = phone ? 60 : 90;
  const lamp = new Float32Array(N * 4), tint = new Float32Array(N * 4);
  const geo = new THREE.InstancedBufferGeometry(), aLamp = new THREE.InstancedBufferAttribute(lamp, 4), aTint = new THREE.InstancedBufferAttribute(tint, 4);
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 0, 0, 1, 1, 0, -1, 1, 0]), 3));
  for (const a of [aLamp, aTint]) a.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('aLamp', aLamp); geo.setAttribute('aTint', aTint);
  geo.instanceCount = N;
  const U = { uLean: { value: 0.16 }, uK: { value: 0 }, uFar: { value: 400 } };
  const mat = new THREE.ShaderMaterial({ name: 'lamps on wet stones', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthTest: false, depthWrite: false, fog: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneMinusDstAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'lamps on wet stones';
  mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 1; mesh.visible = false;
  haze.inAside(mesh, false);
  scene.add(mesh);

  // the lamps picked: where each hangs (the map's metres), whether it is in sight, how much of it shows
  const X = new Float64Array(N), Y = new Float64Array(N), Z = new Float64Array(N), G = new Float64Array(N).fill(NaN), far = new Float64Array(N), sees = new Uint8Array(N), shown = new Float32Array(N), used = new Uint8Array(N), kept = new Uint8Array(N);
  const nx = new Float64Array(N), ny = new Float64Array(N), nz = new Float64Array(N), nd = new Float64Array(N);
  let gx = 1e9, gz = 1e9, wait = 0, turn = 0, ox = 0, oz = 0;
  // the nearest N within R of the eye; one that was picked keeps its place and its light
  function pick(c, lists) {
    let n = 0, worst = R * R;
    for (const l of lists) for (let i = 0; i < l.length; i += 3) {
      const dx = l[i] - c.x, dz = l[i + 2] - c.z, d = dx * dx + dz * dz;
      if (d >= worst || l[i + 1] < -900) continue;
      let j = n < N ? n++ : N - 1;
      for (; j > 0 && nd[j - 1] > d; j--) { nd[j] = nd[j - 1]; nx[j] = nx[j - 1]; ny[j] = ny[j - 1]; nz[j] = nz[j - 1]; }
      nd[j] = d; nx[j] = l[i]; ny[j] = l[i + 1]; nz[j] = l[i + 2];
      if (n === N) worst = nd[N - 1];
    }
    kept.fill(0);
    for (let j = 0; j < n; j++) for (let i = 0; i < N; i++) if (used[i] && !kept[i] && X[i] === nx[j] && Z[i] === nz[j] && Y[i] === ny[j]) { kept[i] = 1; nd[j] = -1; break; }
    for (let i = 0; i < N; i++) if (!kept[i]) { used[i] = 0; if (shown[i] > 0.02) kept[i] = 2; }      // (one that goes is let go out first)
    for (let j = 0, i = 0; j < n; j++) {
      if (nd[j] < 0) continue;
      while (i < N && kept[i]) i++;
      if (i >= N) break;
      kept[i] = 1; used[i] = 1; X[i] = nx[j]; Y[i] = ny[j]; Z[i] = nz[j]; G[i] = NaN; shown[i] = 0; sees[i] = 0;
    }
  }
  // is the way from lamp i to the eye clear of houses? And the ground's height where a still mirror would show it
  function ask(i, c, world) {
    const dx = c.x - X[i], dz = c.z - Z[i], d = Math.sqrt(dx * dx + dz * dz), g0 = world.heightAt(X[i], Z[i]), H = Math.max(0.5, Y[i] - g0), h = Math.max(0.4, c.y - world.heightAt(c.x, c.z));
    let clear = 1;
    for (let s = 1.6; s < d - 0.5; s += 1.7) if (world.sdfAt(X[i] + dx * s / d, Z[i] + dz * s / d) < -0.7) { clear = 0; break; }
    sees[i] = clear;
    const m = H / (H + h), g = world.topAt ? world.topAt(X[i] + dx * m, Z[i] + dz * m) : world.heightAt(X[i] + dx * m, Z[i] + dz * m);
    G[i] = G[i] !== G[i] || shown[i] < 0.02 ? g : G[i] + (g - G[i]) * 0.35;
  }
  return {
    mesh, uniforms: U,
    // the lamps picked, for whoever lights the air by them too (src/streetair.js): `keep` on, they are picked in a dry street as well
    lamps: { N, X, Y, Z, shown }, keep: false,
    info: () => ({ used: used.reduce((a, b) => a + b, 0), sees: sees.reduce((a, b) => a + b, 0) }),
    // k: how strongly (the look's rain by its WET STREAKS), c: the eye, lists: () => the lamps' places near it (src/world/props.js), reach: the haze's end
    update(k, c, world, lists, reach, dt) {
      if (!(k > 0.01 || this.keep) || !world) { mesh.visible = false; return; }
      wait -= dt;
      if (wait <= 0 || (c.x - gx) * (c.x - gx) + (c.z - gz) * (c.z - gz) > 64) { wait = 0.7; gx = c.x; gz = c.z; pick(c, lists()); }
      for (let j = 0, left = N; j < 4 && left > 0; left--) { turn = (turn + 1) % N; if (used[turn]) { ask(turn, c, world); j++; } }
      ox = Math.round(c.x / 64) * 64; oz = Math.round(c.z / 64) * 64;
      mesh.matrixWorld.makeTranslation(ox, 0, oz); mesh.matrix.copy(mesh.matrixWorld);
      const ease = Math.min(1, dt * 5);
      let any = false;
      for (let i = 0, o = 0; i < N; i++, o += 4) {
        shown[i] += ((used[i] && sees[i] ? 1 : 0) - shown[i]) * ease;
        if (shown[i] < 0.01 && !(used[i] && sees[i])) shown[i] = 0;
        const dx = X[i] - c.x, dz = Z[i] - c.z, e = Math.min(1, Math.max(0, (R - Math.sqrt(dx * dx + dz * dz)) / 15)), a = G[i] === G[i] ? shown[i] * e : 0;
        lamp[o] = X[i] - ox; lamp[o + 1] = Y[i]; lamp[o + 2] = Z[i] - oz; lamp[o + 3] = G[i] === G[i] ? G[i] : 0;
        tint[o] = 1; tint[o + 1] = 0.72; tint[o + 2] = 0.40; tint[o + 3] = a;
        if (a > 0.002) any = true;
      }
      aLamp.needsUpdate = aTint.needsUpdate = true;
      U.uK.value = 9 * k * LAMPS.value; U.uFar.value = reach;
      mesh.visible = any && k > 0.01;
    },
  };
}
