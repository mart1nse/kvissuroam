// The rubber beside a lap's worn line as it is seen on the road ahead (Martin, 29 Dec 2026, of Audru: "teh marbkles appear when you are very close to them, so the road ahead seems without
// marbles, is it possibel to bake them into the picture"). The bits themselves (lapbits.js) are models, drawn some 20 to 40 m from the car; from where they thin out, the same ridge
// lies painted on the road: strips along both sides of the line, one small tiling picture of bits multiplied over the tarmac, as the worn line is.
//
// A bit of 4 cm is under a pixel from some 25 m, and seen along the road a metre of it is one row of pixels: true to scale the ridge would go to nothing. So bits twice as large come in with
// distance, and under them a shade in lumps, which is what a ridge of marbles looks like from a car. One program, one picture, all phones and levels: a few strips of the road, two reads.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { SURFACE } from '../data.js';
import { cardOnlyData, letGo } from '../cardonly.js';
import { slopeLift } from '../tln/multiply.js';

const STRETCH = 48, NEAR = 330, SEEN = 230;         // lap points a mesh; m from the car it is made, and drawn
const TILE = 3;                                     // m of road the picture covers
const OUT = [0.05, 0.5, 1.1, 1.9, 3, 4.6];          // m past the line's side a strip has its corners at
const RIDGE = [0.12, 0.8, 1, 0.7, 0.3, 0];          // how much of the ridge lies there, and of what is strewn wide
const WIDE = [0.1, 0.6, 1, 1, 0.85, 0];

// bits in three thicknesses (r few, g more, b many: each holds the ones before it), joining on to themselves. Read small it is their mean, so nothing blinks
function* paint(px) {
  const data = new Uint8Array(px * px * 4); let seed = 4711;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const bit = (from) => {
    const k = px / TILE, x = rnd() * px, y = rnd() * px, a = (0.012 + 0.03 * rnd() ** 2.2) * k, b = a * (0.4 + 0.5 * rnd()), t = rnd() * 3.1416, c = Math.cos(t), s = Math.sin(t), r = Math.ceil(a + 1);
    for (let v = -r; v <= r; v++) for (let u = -r; u <= r; u++) {
      const p = (c * u + s * v) / a, q = (c * v - s * u) / b, w = Math.min(1, Math.max(0, (1.1 - Math.sqrt(p * p + q * q)) * b));
      if (w <= 0) continue;
      const o = (((Math.floor(y) + v + px) % px) * px + ((Math.floor(x) + u + px) % px)) * 4;
      for (let h = from; h < 3; h++) data[o + h] = Math.max(data[o + h], w * 255);
    }
  };
  for (let i = 0; i < 1500; i++) { bit(i < 170 ? 0 : i < 600 ? 1 : 2); if (jobs.late()) yield; }
  const tex = new THREE.DataTexture(data, px, px);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.generateMipmaps = true; tex.name = 'rubber ahead'; tex.needsUpdate = true;
  return tex;
}

const VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute vec2 lies;
varying vec2 vLies;
varying vec3 vAt;
void main() {
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vLies = lies; vAt = vec3(position.xz, length(mvPosition.xyz));
  #include <fog_vertex>
${slopeLift(0.08)}  gl_Position = projectionMatrix * mvPosition;
}`;
const FRAG = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
uniform sampler2D uBits;
uniform vec4 uFrom;      // (m: it comes in from x to y; z, w: gone from z to w)
varying vec2 vLies;
varying vec3 vAt;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + 1.0), f.x), f.y); }
float thick(vec3 t, float w) { return w < 0.35 ? t.r * w / 0.35 : w < 0.7 ? mix(t.r, t.g, (w - 0.35) / 0.35) : mix(t.g, t.b, min(1.0, (w - 0.7) / 0.35)); }
void main() {
  float there = smoothstep(uFrom.x, uFrom.y, vAt.z) * (1.0 - smoothstep(uFrom.z, uFrom.w, vAt.z));
  vec2 p = vAt.xy / ${TILE.toFixed(1)};
  vec3 fine = texture2D(uBits, p).rgb, big = texture2D(uBits, vec2(p.y, -p.x) * 0.41 + 0.37).rgb;      // (read before any branch: their size on the screen is sure there)
  if (there * (vLies.x + vLies.y) < 0.01) discard;
  float lump = 0.45 + 0.75 * vn(vAt.xy * 0.62) + 0.5 * (vn(vAt.xy * 2.3) - 0.5), off = smoothstep(18.0, 60.0, vAt.z);
  float w = min(pow(vLies.x + 0.5 * vLies.y, 0.65) * lump, 1.1);
  float dark = 0.9 * max(thick(fine, w), thick(big, w) * (0.5 + 0.5 * off)) + w * w * (0.1 + 0.3 * off);
  vec3 f = mix(vec3(1.0), vec3(0.2, 0.19, 0.21), clamp(dark, 0.0, 1.0) * there);
  #ifdef USE_FOG
    f = mix(f, vec3(1.0), smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  float al = clamp(1.0 - min(f.r, min(f.g, f.b)), 0.0, 1.0);
  gl_FragColor = vec4(max(f - 1.0 + al, 0.0), al);
}`;

export function createFarBits(group, world, phone, may = null) {
  let mat = null;
  function* material() {
    const tex = yield* paint(phone ? 256 : 512);
    tex.anisotropy = phone ? 2 : 8; cardOnlyData(tex);
    yield 'frame'; jobs.sendNow(tex); yield;
    mat = new THREE.ShaderMaterial({
      name: 'rubber ahead', uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), uBits: { value: tex }, uFrom: { value: phone ? new THREE.Vector4(7, 16, 130, 200) : new THREE.Vector4(10, 26, 160, SEEN - 10) } },
      vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, fog: true, transparent: true, depthWrite: false, toneMapped: false,
      blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
    });
  }
  const ready = (P, i) => world.ready(P[i][0], P[i][1]);
  return {
    // a lap in pieces: { i, n: lap points, x, z: its middle }
    cut(P, N) { const out = []; for (let i = 0; i < N; i += STRETCH) { const n = Math.min(STRETCH, N - i), m = (i + (n >> 1)) % N; out.push({ i, n, m, e: (i + n) % N, P, x: P[m][0], z: P[m][1], due: false, done: false }); } return out; },
    wants(t, car) {
      if (t.done) return false;
      const dx = t.x - car.x, dz = t.z - car.z;
      return (t.due = dx * dx + dz * dz < NEAR * NEAR && ready(t.P, t.i) && ready(t.P, t.m) && ready(t.P, t.e));
    },
    *build(t, L) {
      t.done = true;
      if (!mat) yield* material();
      const D = L.read, P = L.P, N = L.N, C = OUT.length, V = (t.n + 1) * C * 2, pos = new Float32Array(V * 3), lies = new Uint8Array(V * 4), idx = [], loose = Math.min(1, (L.much.loose || 0) / 32);
      let v = 0;
      // a lap point's corners on one side (s: 1 right of the line); nothing lies off the tarmac, nor on a kerb's edge
      const row = (i, s) => {
        for (let c = 0; c < C; c++, v++) {
          const o = s > 0 ? D.hi[i] + OUT[c] : D.lo[i] - OUT[c], x = P[i][0] + D.nx[i] * o, z = P[i][1] + D.nz[i] * o, y = world.heightAt(x, z), on = world.surfaceAt(x, z) === SURFACE.PAVED && Math.abs(world.heightAt(x + 0.3, z) - y) < 0.04 && Math.abs(world.heightAt(x, z + 0.3) - y) < 0.04;
          pos[v * 3] = x; pos[v * 3 + 1] = y + 0.028; pos[v * 3 + 2] = z;
          const k = on && may ? may(L.l.label, x, z) : 1;
          if (on) { lies[v * 4] = 255 * k * Math.min(1, RIDGE[c] * (s > 0 ? D.R[i] : D.Q[i])); lies[v * 4 + 1] = 255 * k * WIDE[c] * loose; }
        }
      };
      for (let s = 1; s > -2; s -= 2) for (let r = 0; r <= t.n; r++) {
        row((t.i + r) % N, s);
        if (r) for (let c = 0; c < C - 1; c++) { const b = v - C + c, a = b - C; if (lies[a * 4 + 1] + lies[a * 4 + 5] + lies[b * 4 + 1] + lies[b * 4 + 5] + lies[a * 4] + lies[a * 4 + 4] + lies[b * 4] + lies[b * 4 + 4]) idx.push(a, b, a + 1, a + 1, b, b + 1); }
        if (jobs.late()) yield;
      }
      if (!idx.length) return;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('lies', new THREE.BufferAttribute(lies, 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(idx), 1)); g.computeBoundingSphere();
      for (const a of [g.attributes.position, g.attributes.lies, g.index]) a.onUpload(letGo);
      const m = new THREE.Mesh(g, mat);
      m.name = 'rubber ahead'; m.matrixAutoUpdate = false; m.renderOrder = 1.55; m.userData.within = SEEN; haze.inAside(m, false);
      group.add(m); t.mesh = m;
      yield;
    },
  };
}
