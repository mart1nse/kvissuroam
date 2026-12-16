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

let shared = null;
export function rayMaterial() {
  if (shared) return shared;
  shared = keepAlpha(new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog]),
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
      uniform float fogNear, fogFar;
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
        a *= vC.z < 0.5 ? 0.75 : 0.5;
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

// the piece for the lamps in `arr`
export function rayMesh(arr, name) {
  const all = new Float32Array(arr), n = all.length / STRIDE;
  const pos = new Float32Array(n * 3), cor = new Float32Array(n * 4), tint = new Float32Array(n * 4);
  for (let v = 0; v < n; v++) {
    const o = v * STRIDE;
    pos.set(all.subarray(o, o + 3), v * 3); cor.set(all.subarray(o + 3, o + 7), v * 4); tint.set(all.subarray(o + 7, o + 11), v * 4);
  }
  // how many other lamps of this piece stand within 45 m of each (a lamp is its head's place, halo and ray alike)
  const heads = new Map();
  for (let v = 0; v < n; v++) heads.set(`${Math.round(pos[v * 3] * 10)},${Math.round(pos[v * 3 + 2] * 10)}`, [pos[v * 3], pos[v * 3 + 2]]);
  const pts = [...heads.values()], near = new Map();
  for (const [key, [x, z]] of heads) { let c = 0; for (const [ox, oz] of pts) if ((ox - x) ** 2 + (oz - z) ** 2 < 2025 && (ox !== x || oz !== z)) c++; near.set(key, c); }
  const crowd = new Float32Array(n);
  for (let v = 0; v < n; v++) crowd[v] = near.get(`${Math.round(pos[v * 3] * 10)},${Math.round(pos[v * 3 + 2] * 10)}`);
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
