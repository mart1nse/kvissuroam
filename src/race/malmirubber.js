// The rubber worn into the start of Malmi's drag strip (Martin, 26 Dec 2026: "Perhaps add some worn in tyre marks to the start"), made and laid as the
// black on Ahvenisto's drift course is, which he likes (src/world/hml/driftrubber.js): broad soft streaks over each other, blackest from where the driven wheels
// stand to some 20 m past the line, fraying up both lanes, and the tyres warmed behind it. One grey picture of both lanes laid out straight
// (tools/hel/malmi-rubber.py; 18 KB, 0.7 MB on the card), on one piece that lies on the runway and darkens what is there, so the tarmac
// keeps its stones, its light and its shadows, and the painted lines wear with it. One layer however many starts lie in it. Only to look
// at: nothing here is asked by the physics. `?dragrubber=0`.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze } from '../still.js';
import { TOUCH } from '../touch.js';
import { cardOnly } from '../world/cardonly.js';
import { DATA } from '../city.js';
import { slopeLift } from '../world/tln/multiply.js';

const D0 = -20, LONG = 128, WIDE = 12.8;    // m: where the picture begins, its way along and across (as the tool)
const STEP = 2, COLS = 6;                   // m between two rows of corners, squares across
const BLACK = [0.34, 0.34, 0.37];           // what is left of the runway's colour where the rubber is thickest

const VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
varying vec2 vUv;
varying float vD;
void main() {
  vUv = uv;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vD = length(mvPosition.xyz);
  #include <fog_vertex>
${slopeLift(0.02)}  gl_Position = projectionMatrix * mvPosition;
}`;
const FRAG = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
varying vec2 vUv;
varying float vD;
uniform sampler2D uRub;
uniform vec3 uBlack;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + 1.0), f.x), f.y);
}
void main() {
  float w = texture2D(uRub, vUv).r;
  if (w < 0.01) discard;
  #ifdef GRAIN
    // near the camera the picture's streaks have the finer ones of a tyre's own ribs in them, drawn out along the way
    if (vD < 24.0) {
      vec2 q = vec2(vUv.x * ${(LONG * 0.7).toFixed(1)}, vUv.y * ${(WIDE * 24).toFixed(1)});
      w += (1.0 - smoothstep(8.0, 24.0, vD)) * w * (1.15 - w) * (vn(q) + 0.6 * vn(q * vec2(2.3, 2.9)) - 0.8);
    }
  #endif
  vec3 f = mix(vec3(1.0), uBlack, clamp(w, 0.0, 1.0));
  #ifdef USE_FOG
    f = mix(f, vec3(1.0), smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  float al = clamp(max(max(1.0 - f.r, 1.0 - f.g), 1.0 - f.b), 0.0, 1.0);
  gl_FragColor = vec4(max(f - 1.0 + al, 0.0), al);
}`;

// D: the strip's frame (src/race/dragcourse.js); h(x, z): the runway's height
export function* malmiRubber(group, { D, h }) {
  if (/[?&]dragrubber=0/.test(location.search)) return;
  let bmp = null, gone = false;
  fetch(`${DATA}malmi-rubber.webp`).then((r) => { if (!r.ok) throw new Error(`malmi rubber ${r.status}`); return r.blob(); })
    .then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' })).then((b) => { bmp = b; }, (err) => { gone = true; console.warn('malmi rubber', err); });
  while (!bmp && !gone) yield 'wait';
  if (gone) return;
  // (one byte a dot on the card; its rows go from the strip's left to its right)
  const t = new THREE.Texture(bmp);
  t.format = THREE.RedFormat; t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = TOUCH ? 4 : 8;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  jobs.upload(t);
  yield;
  const n = LONG / STEP, pos = new Float32Array((n + 1) * (COLS + 1) * 3), uv = new Float32Array((n + 1) * (COLS + 1) * 2), idx = [];
  for (let i = 0, k = 0; i <= n; i++) {
    for (let j = 0; j <= COLS; j++, k++) {
      const [x, z] = D.at(D0 + i * STEP, (j / COLS - 0.5) * WIDE);
      pos[k * 3] = x; pos[k * 3 + 1] = h(x, z) + 0.02; pos[k * 3 + 2] = z;
      uv[k * 2] = i / n; uv[k * 2 + 1] = j / COLS;
      if (i < n && j < COLS) idx.push(k, k + 1, k + COLS + 1, k + 1, k + COLS + 2, k + COLS + 1);
    }
    if (jobs.late()) yield;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeBoundingSphere();
  const m = new THREE.Mesh(cardOnly(g), new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), uRub: { value: t }, uBlack: { value: new THREE.Vector3(...BLACK) } },
    vertexShader: VERT, fragmentShader: FRAG, defines: TOUCH ? {} : { GRAIN: 1 }, fog: true, transparent: true, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4,
  }));
  // (over the painted lines, order 1, and under the halos, 5)
  m.name = 'malmi drag rubber'; m.renderOrder = 1.6; m.matrixAutoUpdate = false; m.userData.within = 320;
  haze.inAside(m, false);
  group.add(m);
}
