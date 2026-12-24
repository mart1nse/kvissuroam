// The sky of a page with the new look (src/city.js NEW_SKY: Finland's cities behind ?fin=1; Martin, 24 Dec 2026, for Helsinki:
// "more photorealistic and stunning, actually cloudy like real clouds ... in addition to the low clouds add medium clouds based on
// actual cloud type and heigths they are seen. Also high clouds can be revamped", and of the whole look "somthign between tartu and
// rapla ... exepctional pohtorealistc immersion, but still keepin a bit of an artsy-film like touch").
//
// The air first: a low sun's sky as film sees it, gold and peach towards the sun, rose and lilac away from it, a clear blue lilac
// overhead (`skyTone`, which the clouds of realclouds.js fade into by distance too). Over it two layers at the heights the WMO's
// atlas gives them, each a picture that repeats, seen in its true perspective from the ground on a round earth: cirrus 8.5 km up,
// threads of falling ice, and altocumulus 3.6 km up, flocks of small rounded heads, their light walked through their water for a
// sun at this height (tools/sky/layers.py). Five picture reads for a pixel of the sky and no noise worked out in it: less than the
// sky before took. The sun is the game's own big low one, its slits now thin bars of cloud lying across it.
//
// The uniforms have sky.js's names, so main.js sets both alike.
import * as THREE from 'three';
import { DOF } from '../look.js';
import { sunDirection, SKY_RAYS_GLSL } from '../world/sky.js';
import { LOW, LOW_AT, LOW_SAT } from '../lowcloud.js';

// what the air looks like that way (d: a way out of the eye, s: the way to the sun), as the screen has it; warm: the look's amber
export const SKY_TONE = /* glsl */ `
vec3 skyTone(vec3 d, vec3 s, float warm) {
  float h = max(d.y, 0.0), mu = max(dot(d, s), 0.0);
  float c = 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), normalize(s.xz)), sunny = c * c;
  vec3 zen = vec3(0.235, 0.275, 0.52), mid = mix(vec3(0.40, 0.42, 0.68), vec3(0.50, 0.50, 0.72), sunny);
  vec3 low = mix(vec3(0.70, 0.58, 0.76), vec3(0.98, 0.72, 0.58), sunny), hor = mix(vec3(0.76, 0.60, 0.70), vec3(1.0, 0.80, 0.56), sunny);
  low = mix(low, low * vec3(1.04, 1.0, 0.86), warm); hor = mix(hor, hor * vec3(1.03, 1.0, 0.84), warm);
  vec3 col = mix(hor, low, smoothstep(0.0, 0.13, h));
  col = mix(col, mid, smoothstep(0.05, 0.42, h));
  col = mix(col, zen, smoothstep(0.32, 1.0, h));
  float m2 = mu * mu, m8 = m2 * m2 * m2 * m2;
  return col + vec3(1.0, 0.66, 0.34) * (0.16 * m8 + 0.26 * m8 * m8 * m8 * m8);
}`;

const VERT = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  vec4 p = modelViewMatrix * vec4(position, 0.0);
  gl_Position = projectionMatrix * vec4(p.xyz, 1.0);
  gl_Position.z = gl_Position.w;
}`;

const FRAG = /* glsl */ `
precision highp float;
varying vec3 vDir;
uniform vec3 uSun;
uniform float uTime, uEnv, uAmber;
uniform vec2 uDof;
uniform sampler2D tL, tM;      // the layers: how solid the altocumulus and the sun's light on it; the cirrus and the sky's light on the altocumulus
uniform vec4 uLay;             // how much altocumulus, how much cirrus, how far both have come in (0 until the pictures are there), a phone's 1
${SKY_TONE}
${SKY_RAYS_GLSL}
// how far a way that climbs by y goes to a layer h km up over a round earth (km)
float reach(float y, float h) { float b = 6371.0 * y; return sqrt(b * b + 12742.0 * h + h * h) - b; }

void main() {
  vec3 d = normalize(vDir);
  float h = d.y, mu = max(dot(d, uSun), 0.0);
  vec3 col = skyTone(d, uSun, uAmber);
  vec2 sw = normalize(uSun.xz);
  float veil = 0.0;            // (how much stands before the sun)
  if (h > 0.012 && uLay.z > 0.0) {
    // cirrus: 8.5 km up, a square of 24 km, read twice at sizes that never fall together, so no square is seen again
    float t = reach(h, 8.5);
    vec2 p = d.xz * t + vec2(uTime * 0.012, uTime * 0.004);
    float ice = texture2D(tM, p * 0.0417).r * (0.25 + 1.5 * texture2D(tM, p * 0.0113 + 0.37, 4.0).r);      // (a blurred second read: where there is more of it)
    ice = clamp(ice * ice * 0.80, 0.0, 1.0) * uLay.y * uLay.z * smoothstep(0.012, 0.10, h);
    float fw = mu * mu * mu; fw *= fw;
    vec3 lit = mix(vec3(0.93, 0.84, 0.90), vec3(1.0, 0.90, 0.78), 0.5 + 0.5 * dot(normalize(d.xz + 1e-5), sw));
    col = mix(col, lit + vec3(0.30, 0.20, 0.08) * fw, min(0.72, ice * (0.60 + 0.5 * fw)));
    // altocumulus: 3.6 km up, a square of 5 km turned so that its light comes from where the sun stands; in flocks: a broad
    // slow read of its own cover says where they are
    t = reach(h, 3.6);
    p = d.xz * t + vec2(uTime * 0.009, uTime * 0.002);
    vec2 q = vec2(dot(p, sw), dot(p, vec2(-sw.y, sw.x))) * 0.2;
    float flock = texture2D(tL, q * 0.105 + 0.21, 3.0).r;
    float some = smoothstep(0.86 - 0.62 * uLay.x, 1.30 - 0.62 * uLay.x, flock + 0.16);
    if (some > 0.0) {
      vec2 a = texture2D(tL, q).rg;
      // (a thin milk between the heads, more of it high up where each is seen large, and light from one to the next)
      vec2 wide = texture2D(tL, q, 3.0).rg;
      a = mix(a, wide, 0.50 + 0.20 * smoothstep(0.15, 0.55, h));
      a.x = 1.0 - (1.0 - a.x) * (1.0 - 0.55 * wide.x * wide.x);
      float sky = texture2D(tM, q).g, solid = a.x * some * uLay.z * smoothstep(0.02, 0.09, h);
      float thin = 1.0 - a.x * a.x, f4 = mu * mu * mu * mu;
      vec3 c = vec3(3.0, 2.15, 1.45) * a.y * a.y * (0.75 + 2.4 * f4 * thin) + mix(vec3(0.60, 0.58, 0.80), vec3(0.95, 0.74, 0.62), 0.25 + 0.5 * f4) * sky * sky + vec3(0.05, 0.045, 0.07);
      c = pow(1.0 - exp(-1.3 * c), vec3(0.4545));
      c = mix(c, col, 1.0 - exp(-t * 0.022));          // (the air between)
      col = mix(col, c, 0.78 * solid);
      veil = solid;
    }
  }
  // the sun: big and low, as a long lens has it, gold above and rose below, with thin bars of cloud across its lower half
  float ang = acos(clamp(dot(d, uSun), -1.0, 1.0)), R = 0.088;
  if (ang < R * 3.2) {
    float y = (d.y - uSun.y) / R;
    vec3 sunCol = mix(vec3(1.0, 0.50, 0.42), vec3(1.0, 0.93, 0.66), smoothstep(-0.95, 0.55, y));
    float disc = 1.0 - smoothstep(R * 0.93, R * 1.01, ang), bar = 1.0;
    if (y < 0.25 && uLay.w < 0.5) {
      float k = (0.25 - y) / 1.25, wob = texture2D(tM, vec2(dot(d.xz, vec2(-sw.y, sw.x)) * 1.7, y * 0.09)).r;
      bar = 1.0 - 0.85 * smoothstep(0.42, 0.62 + 0.2 * (1.0 - k), abs(fract(k * 4.6 + 0.35 * wob) - 0.5) + 0.30 * k) * smoothstep(0.0, 0.25, k);
    }
    disc *= bar * (1.0 - 0.8 * veil);
    col = mix(col, sunCol * 1.22, disc);
    float r = ang / R, halo = exp(-1.6 * max(r - 0.9, 0.0));
    col += vec3(1.0, 0.58, 0.36) * 0.34 * halo * (1.0 - disc) * (1.0 - 0.5 * veil);
  }
  // below the horizon: dark haze so the edge of the world never shows
  col = mix(col, vec3(0.34, 0.22, 0.34), smoothstep(0.0, -0.08, h));
  #ifdef FSKY
  if (fsSky.x > 0.0 && uEnv < 0.5) col = skyRays(col, d);
  #endif
  // (the alpha: 0, the farthest, for the lens blur while the frame is drawn with it, src/look.js's DOF; 1 otherwise)
  gl_FragColor = vec4(col, 1.0 - uDof.x);
}`;

const CLEAR = (() => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return t; })();
// (one set for every sky of the page: the frame's and the one the cars' paint begins with)
export const LAYERS = { tL: { value: CLEAR }, tM: { value: CLEAR }, uLay: { value: new THREE.Vector4(0.62, 0.75, 0, 0) } };

export function createRealSky({ amber = 0, rays = false } = {}) {
  const mat = new THREE.ShaderMaterial({
    name: 'real sky', vertexShader: VERT, fragmentShader: FRAG, defines: rays ? { FSKY: '' } : {},
    uniforms: { uSun: { value: sunDirection() }, uTime: { value: 0 }, uEnv: { value: 0 }, uCloud: { value: 0 }, uAmber: { value: amber }, uDof: { value: DOF }, lowCloud: { value: LOW }, lowAt: { value: LOW_AT }, lowSat: LOW_SAT, fsSky: { value: new THREE.Vector4() }, fsCol: { value: new THREE.Color() }, fsPatch: { value: { x: 0, y: 0, z: 0 } }, fsMat: { value: new THREE.Matrix4() }, fsMap: { value: null }, ...LAYERS },
    side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false, toneMapped: false,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 24), mat);
  mesh.frustumCulled = false;
  mesh.renderOrder = -10;
  return mesh;
}
