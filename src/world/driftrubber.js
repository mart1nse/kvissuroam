// The black on a drift course, there whoever drives (Martin, 26 Dec 2026, of Ahvenisto's: "bake heavy driftin lines to the drift track, shown at all
// times ... reference the drift build thread pics and videos on how the line exactly looks"; Biķernieki's since 1 Jan 2027): hundreds of broad soft
// streaks lying over each other from the first bend to the finish, fraying into single tyre marks at the sides. One grey picture, laid out straight along
// the course (tools/fin/ahvenisto-drift-rubber.py; 33 KB, 0.7 MB on the card), on a strip that lies on the road and darkens what is there, so the road
// keeps its stones, its light and its shadows. Under the white paint, so the zones stay to be read; under the rallycross's gravel where that goes over
// it (src/world/rxfront.js). Only to look at: nothing here is asked by the physics. `?driftlines=0`.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze } from '../still.js';
import { TOUCH } from '../touch.js';
import { cardOnly } from './cardonly.js';
import { DATA } from '../city.js';
import { slopeLift } from './tln/multiply.js';
import { RX_FRONT, RX_FRONT_GLSL } from './rxfront.js';

const STEP = 2, PIECE = 60;                // m between two rows of corners, rows a piece
const EASE = 6;                            // m: the course's way at a row, over so much to each side
const BLACK = [0.36, 0.36, 0.39];          // what is left of the road's colour where the rubber is thickest
export const DRIFT_LINES = !/[?&]driftlines=0/.test(location.search);

const VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute float aBoth;
varying vec2 vUv;
varying vec4 vP;
void main() {
  vUv = uv; vP = vec4(position.xz, aBoth, 0.0);
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  vP.w = length(mvPosition.xyz);
  #include <fog_vertex>
${slopeLift(0.08)}  gl_Position = projectionMatrix * mvPosition;
}`;
const frag = (LONG, WIDE) => /* glsl */ `
#include <common>
#include <fog_pars_fragment>
varying vec2 vUv;
varying vec4 vP;
uniform sampler2D uRub;
uniform vec3 uBlack;
uniform float uStrong;
${RX_FRONT_GLSL}float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + 1.0), f.x), f.y);
}
void main() {
  float w = texture2D(uRub, vUv).r * uStrong;
  if (w < 0.01) discard;
  #ifdef GRAIN
    // near the camera the picture's streaks have the finer ones of a tyre's own ribs in them, drawn out along the way
    if (vP.w < 24.0) {
      vec2 q = vec2(vUv.x * ${(LONG * 0.7).toFixed(1)}, vUv.y * ${(WIDE * 21).toFixed(1)});
      w += (1.0 - smoothstep(8.0, 24.0, vP.w)) * w * (1.15 - w) * (vn(q) + 0.6 * vn(q * vec2(2.3, 2.9)) - 0.8);
    }
  #endif
  // (gone under the gravel by the metres to its edge, so it follows the edge's own line: by yes or no a corner it ended in steps of 2 m, Martin, 26 Dec 2026)
  if (vP.z > -1.5 && uRxF.z > -2.2) w *= 1.0 - smoothstep(-0.9, 0.7, vP.z + 1.1 * (vn(vP.xy * 1.9) - 0.5) + 0.5 * (vn(vP.xy * 9.0) - 0.5)) * rxFront(vP.xy, 0.0);
  vec3 f = mix(vec3(1.0), uBlack, clamp(w, 0.0, 1.0));
  #ifdef USE_FOG
    f = mix(f, vec3(1.0), smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  float al = clamp(max(max(1.0 - f.r, 1.0 - f.g), 1.0 - f.b), 0.0, 1.0);
  gl_FragColor = vec4(max(f - 1.0 + al, 0.0), al);
}`;

// (the picture as it is in the file, one byte a pixel on the card; its rows go from the course's left to its right)
async function rubberPicture(LONG, COLS) {
  const r = await fetch(`${DATA}drift-rubber.webp`);
  if (!r.ok) throw new Error(`drift rubber ${r.status}`);
  const bmp = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  // which parts of it have anything on them: a square of 4 by 2 m at a time
  const c = document.createElement('canvas'); c.width = LONG / 4; c.height = COLS;
  const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(bmp, 0, 0, c.width, c.height);
  const d = g.getImageData(0, 0, c.width, c.height).data, some = new Uint8Array(c.width * c.height);
  for (let k = 0; k < some.length; k++) some[k] = d[k * 4] > 1 ? 1 : 0;
  const t = new THREE.Texture(bmp);
  t.format = THREE.RedFormat; t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = TOUCH ? 4 : 8;
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.needsUpdate = true;
  return { t, some, wide: c.width };
}

// mid: the course's middle, [x, z] every few metres; long, wide: m the picture covers along it and across (as the tool that made it); top(x, z, i): the
// road's height by the lap's point i; P: the lap's points, or none; both(x, z): how far inside a rallycross's gravel the place is, m, or none; strong: a
// uniform of the place's own, 1 all of it, 0 none (Biķernieki's goes for whoever drives the rallycross: src/world/riga/bikswitch.js); made: a list its pieces go on
export function* driftRubber(group, { mid: M, long: LONG, wide: WIDE = 16, name, top, P = null, both = () => -9, strong = { value: 1 }, made = null }) {
  const COLS = Math.round(WIDE / 2), S = [0];
  for (let i = 1; i < M.length; i++) S.push(S[i - 1] + Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1]));
  const middle = (s, out) => {
    let i = 0; while (i < S.length - 2 && S[i + 1] < s) i++;
    const t = (s - S[i]) / (S[i + 1] - S[i]);
    out[0] = M[i][0] + (M[i + 1][0] - M[i][0]) * t; out[1] = M[i][1] + (M[i + 1][1] - M[i][1]) * t;
    return out;
  };
  let pic = null, gone = false;
  rubberPicture(LONG, COLS).then((p) => { pic = p; }, (err) => { gone = true; console.warn(name, err); });
  while (!pic && !gone) yield 'wait';
  if (gone) return;
  jobs.upload(pic.t);
  yield;
  const mat = new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), uRub: { value: pic.t }, uBlack: { value: new THREE.Vector3(...BLACK) }, uStrong: strong, uRxF: RX_FRONT },
    vertexShader: VERT, fragmentShader: frag(LONG, WIDE), defines: TOUCH ? {} : { GRAIN: 1 }, fog: true, transparent: true, depthWrite: false, toneMapped: false,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });
  const a = [0, 0], b = [0, 0], c = [0, 0], rows = Math.floor(LONG / STEP) - 4;      // (its last metres are bare: the picture's edge is never drawn)
  const near = (x, z) => { if (!P) return 0; let bi = 0, bd = 1e9; for (let i = 0; i < P.length; i += 2) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  for (let r0 = 0; r0 < rows; r0 += PIECE) {
    const n = Math.min(PIECE, rows - r0), pos = new Float32Array((n + 1) * (COLS + 1) * 3), uv = new Float32Array((n + 1) * (COLS + 1) * 2), on = new Float32Array((n + 1) * (COLS + 1)), idx = [];
    for (let q = 0, k = 0; q <= n; q++) {
      const s = (r0 + q) * STEP;
      middle(s, c); middle(Math.max(0, s - EASE), a); middle(s + EASE, b);
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l, i = near(c[0], c[1]);
      for (let j = 0; j <= COLS; j++, k++) {
        const o = (j / COLS - 0.5) * WIDE, x = c[0] + nx * o, z = c[1] + nz * o;
        pos[k * 3] = x; pos[k * 3 + 1] = top(x, z, i) + 0.02; pos[k * 3 + 2] = z;
        uv[k * 2] = s / LONG; uv[k * 2 + 1] = j / COLS; on[k] = both(x, z);
        if (q < n && j < COLS && pic.some[j * pic.wide + Math.min(pic.wide - 1, Math.floor(s / 4))]) idx.push(k, k + 1, k + COLS + 1, k + 1, k + COLS + 2, k + COLS + 1);
      }
      if (jobs.late()) yield;
    }
    if (!idx.length) continue;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('aBoth', new THREE.BufferAttribute(on, 1)); g.setIndex(idx);
    g.computeBoundingSphere();
    const m = new THREE.Mesh(cardOnly(g), mat);
    m.name = name; m.renderOrder = -0.5; m.matrixAutoUpdate = false; m.userData.within = 420;
    haze.inAside(m, false);
    group.add(m); made?.push(m);
    yield;
  }
}
