// Light falling from a lamp through the haze as rays (Martin, 15 Dec 2026, at Rapla, of the street lamps' soft cone:
// "perhaps make the more directional so that light up as a gradient to more far away as a ray of light, like sun
// shafts?"). Under each lamp a sheet that turns about the upright to face the camera, from the lamp's own width at
// its head spreading to the ground, bright at the head and fading down, cut into rays that part from a point over the
// lamp, each lamp's rays its own; and round the head a soft glow facing the camera (a street lamp's; a neon tube has
// the finish's glow). Stronger where the haze round the lamp is thicker and gone where the haze hides the lamp, so a
// lamp near by is a lamp and one down the street a glow in the mist. Added light that fades towards black in the haze
// (as `fogBlack`): no pale box. One program for every lamp kind; a piece of quads, shaped on the graphics card, no
// picture. Pages with the richer look only (`src/world/props.js` the town's lamps, `src/world/rpl/lamps.js` the kart
// track's neon).
import * as THREE from 'three';
import { keepAlpha } from '../fogblack.js';

// how strongly the lamps shine, the look's `lamps` (STREET LAMPS; 1 as they were; Riga's WHITE NIGHT has them stronger than its pale sky:
// Martin, 25 Dec 2026): the glows and rays here by a uniform, a lit head's and its light on the ground's by their own materials' colour (`lampMat`)
export const LAMPS = { value: 1 };
const lampMats = [];
export function lampMat(m) { const c = m.color.clone(); lampMats.push([m, c]); m.color.copy(c).multiplyScalar(LAMPS.value); return m; }
export function lampsPut(v) { LAMPS.value = Math.min(4, Math.max(0, v)); for (const [m, c] of lampMats) m.color.copy(c).multiplyScalar(LAMPS.value); }

// (the round spots of light under the lamps draw back within so many metres of the eye, where the lamps' own light over the frame has their place:
// src/lamplight.js; 0 they lie as ever)
export const POOLS_NEAR = { value: 0 };
export function poolsBack(m) {
  const was = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => {
    was?.call(m, s, r);
    s.uniforms.uPoolsNear = POOLS_NEAR;
    s.fragmentShader = 'uniform float uPoolsNear;\n' + s.fragmentShader.replace('gl_FragColor.rgb *= uLed;', 'gl_FragColor.rgb *= uLed * (uPoolsNear > 0.0 ? smoothstep(uPoolsNear * 0.72, uPoolsNear + 8.0, vFogDepth) : 1.0);');
  };
  m.customProgramCacheKey = () => 'fog-black, back near by';
  return m;
}

let shared = null;
export function rayMaterial() {
  if (shared) return shared;
  shared = keepAlpha(new THREE.ShaderMaterial({
    uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), uLamps: LAMPS },
    fog: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: /* glsl */ `
      attribute vec4 corner;          // across (-1..1), down (halo: -1..1; ray: 0 at the head to 1 at the ground), length (0: the halo), half width at the head
      attribute vec4 tint;            // colour, strength
      attribute float crowd;          // other lamps of the piece within 45 m
      varying float vFade;
      varying vec4 vC;
      varying vec4 vT;
      varying float vW;
      varying float vSeed;
      varying float vFogDepth;
      varying float vAcross;
      void main() {
        vec4 w = modelMatrix * vec4(position, 1.0);
        vC = corner; vT = tint;
        // (a row of lamps seen far along a street piled up into a second sun: a lamp with others near it fades out with
        // distance, all of it from three neighbours on, and a lone lamp stays)
        vFade = 1.0 - smoothstep(50.0, 240.0, distance(cameraPosition, w.xyz)) * min(1.0, crowd * 0.4);
        vSeed = fract(sin(dot(w.xz, vec2(12.9898, 78.233))) * 43758.5453) * 40.0;
        if (corner.z < 0.5) {
          vec4 mv = viewMatrix * w;
          mv.xy += corner.xy * 1.5;
          vFogDepth = -mv.z;
          vW = 1.0; vAcross = 0.0;
          gl_Position = projectionMatrix * mv;
        } else {
          vec3 to = cameraPosition - w.xyz;
          vec3 side = normalize(vec3(to.z, 0.0, -to.x) + vec3(1e-4, 0.0, 0.0));
          vW = mix(corner.w, corner.w + 0.55 * corner.z, corner.y);
          vAcross = corner.x * vW;
          w.xyz += side * vAcross - vec3(0.0, corner.y * corner.z, 0.0);
          vec4 mv = viewMatrix * w;
          vFogDepth = -mv.z;
          gl_Position = projectionMatrix * mv;
        }
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 fogColor;
      uniform float fogNear, fogFar, uLamps;
      varying vec4 vC;
      varying vec4 vT;
      varying float vW;
      varying float vSeed;
      varying float vFogDepth;
      varying float vAcross;
      varying float vFade;
      void main() {
        float f = smoothstep(fogNear, floor(fogFar), vFogDepth);
        // (more of it where the haze is thicker round the lamp, none where the haze has the lamp)
        float k = (0.55 + 0.45 * smoothstep(0.05, 0.35, f)) * (1.0 - smoothstep(0.55, 0.85, f));
        float a;
        if (vC.z < 0.5) a = exp(-dot(vC.xy, vC.xy) * 4.0) * 0.45;
        else {
          // (the rays part from a point over the head: across over the distance from it is the ray's angle). Metres across
          // come from the vertices (exact in the sheet's plane) and the share across is worked out here: the sheet is a
          // trapezoid of two triangles, and the share interpolated over each of them leant every ray to one side.
          float apex = vC.w / 0.55;
          float s = vAcross / (vC.y * vC.z + apex);
          float xs = clamp(vAcross / (vC.w + 0.55 * vC.z * vC.y), -1.0, 1.0);
          float ray = 0.35 + 0.65 * smoothstep(0.15, 0.9, 0.5 + 0.5 * sin(s * 19.0 + vSeed) * sin(s * 7.3 + vSeed * 0.37 + 1.7));
          a = pow(1.0 - vC.y, 1.25) * (1.0 - xs * xs) * smoothstep(0.0, 0.06, vC.y) * ray * 0.4;
        }
        // (all of it softer since 16 Dec 2026, he: "reduce the lamp rays effects globally": the rays a half, the glow round
        // the head three quarters)
        a *= (vC.z < 0.5 ? 0.75 : 0.5) * uLamps;
        gl_FragColor = vec4(vT.rgb * (a * k * vT.a * vFade), 1.0);
      }`,
  }));
  return shared;
}

// a lamp's glow (`halo`) and its ray down `len` m from a head `w` m across, into `arr` (eight numbers a point)
export function addRay(arr, x, y, z, len, { halo = true, w = 0.2, r = 1, g = 0.9, b = 0.76, k = 1 } = {}) {
  if (halo) for (const [cx, cy] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) arr.push(x, y, z, cx, cy, 0, w, r, g, b, k);
  if (len > 0.3) for (const [cx, cy] of [[-1, 0], [1, 0], [1, 1], [-1, 0], [1, 1], [-1, 1]]) arr.push(x, y, z, cx, cy, len, w, r, g, b, k);
}
const STRIDE = 11;
export const rayCount = (arr) => arr.length / STRIDE;

// (a plain function over numbers alone: with a string a point it was 15 ms at once for a square of the Old Town)
function sortRays(arr, n, pos, cor, tint, crowd) {
  // how many other lamps of this piece stand within 45 m of each (a lamp is its head's place, halo and ray alike)
  const heads = new Map(), which = new Uint32Array(n), hx = [], hz = [];
  for (let v = 0; v < n; v++) {
    const o = v * STRIDE, p = v * 3, q = v * 4, x = arr[o], z = arr[o + 2], key = Math.round(x * 10) * 1048576 + Math.round(z * 10);
    pos[p] = x; pos[p + 1] = arr[o + 1]; pos[p + 2] = z;
    cor[q] = arr[o + 3]; cor[q + 1] = arr[o + 4]; cor[q + 2] = arr[o + 5]; cor[q + 3] = arr[o + 6];
    tint[q] = arr[o + 7]; tint[q + 1] = arr[o + 8]; tint[q + 2] = arr[o + 9]; tint[q + 3] = arr[o + 10];
    let h = heads.get(key);
    if (h === undefined) { heads.set(key, h = hx.length); hx.push(x); hz.push(z); }
    which[v] = h;
  }
  const m = hx.length, X = Float64Array.from(hx), Z = Float64Array.from(hz), near = new Uint16Array(m);
  for (let i = 0; i < m; i++) for (let j = i + 1; j < m; j++) { const dx = X[i] - X[j], dz = Z[i] - Z[j]; if (dx * dx + dz * dz < 2025) { near[i]++; near[j]++; } }
  for (let v = 0; v < n; v++) crowd[v] = near[which[v]];
}
// the piece for the lamps in `arr`
export function rayMesh(arr, name) {
  const n = arr.length / STRIDE, pos = new Float32Array(n * 3), cor = new Float32Array(n * 4), tint = new Float32Array(n * 4), crowd = new Float32Array(n);
  sortRays(arr, n, pos, cor, tint, crowd);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('crowd', new THREE.BufferAttribute(crowd, 1));
  g.setAttribute('corner', new THREE.BufferAttribute(cor, 4));
  g.setAttribute('tint', new THREE.BufferAttribute(tint, 4));
  g.computeBoundingSphere();
  g.boundingSphere.radius += 12;
  const m = new THREE.Mesh(g, rayMaterial());
  m.matrixAutoUpdate = false; m.renderOrder = 3; m.name = name;
  return m;
}
