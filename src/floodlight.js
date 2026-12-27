// Landmarks lit from their feet at dusk (Martin, 26 Dec 2026, of twenty things for Riga: "14", floodlit spires, the Freedom Monument, the bridges, the TV
// tower). A real lamp in the scene would cost every surface its light and three.js a program for each of them; so the light is laid on the finished
// frame, where src/streetair.js reads each pixel's place on the map anyway: what of the picture lies inside a landmark's own bounds is lit by what it
// is, from below, its colour kept. Nothing is drawn anew, and a landmark that is out of sight costs nothing.
//
//   const floods = createFloods(scene, LIST, { phone });      // LIST: a city's (src/world/riga/floods.js)
//   floods.amount = 1;                                        // the slider
//   floods.update(camera, far);                               // once a frame: which stand in view
//
// One of LIST: { a: [x, z], b: [x, z] (a long one's other end), r (m round that line), y: [foot, top], feet: [heights its lamps stand at], fall (m the light
// climbs before a third of it is left), low, high: the colour at its foot and its head, k, halo: how much of it hangs in the damp air }
// - FLOOD_GLSL is what the frame's own pass takes in; the light in the damp air round a landmark is one sheet each, turned to the camera, in the water's
//   mirror too and on a phone (which has no such pass: there the sheet alone says that it is lit).
import * as THREE from 'three';
import { keepAlpha } from './fogblack.js';
import { roundPlaces } from './still.js';

export const FLOODS = 6;
export const FLOOD_GLSL = /* glsl */ `
uniform int uFloods;
uniform vec4 uFloodAt[${FLOODS}];     // its line on the map
uniform vec4 uFloodBox[${FLOODS}];    // how far round it, its foot and its top, how strongly
uniform vec4 uFloodFeet[${FLOODS}];   // three heights its lamps stand at, how high the light climbs
uniform vec3 uFloodLow[${FLOODS}], uFloodHigh[${FLOODS}];
uniform vec4 uFloodOn[${FLOODS}];     // where on the screen it can stand: left, foot, right, top (-1 to 1)
// may this pixel show one of them? (the most of a frame does not, and asks nothing more)
bool floodSeen(vec2 s) {
  for (int i = 0; i < ${FLOODS}; i++) {
    if (i >= uFloods) break;
    vec4 R = uFloodOn[i];
    if (s.x > R.x && s.y > R.y && s.x < R.z && s.y < R.w) return true;
  }
  return false;
}
// is anything lit about here at all?
bool floodNear(vec3 p) {
  for (int i = 0; i < ${FLOODS}; i++) {
    if (i >= uFloods) break;
    vec4 B = uFloodBox[i], A = uFloodAt[i];
    vec2 ab = A.zw - A.xy, q = p.xz - A.xy;
    q -= ab * clamp(dot(q, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    if (p.y > B.y && p.y < B.z && dot(q, q) < B.x * B.x) return true;
  }
  return false;
}
// how much light falls at a place of the map whose wall looks along n
vec3 floodAt(vec3 p, vec3 n) {
  vec3 sum = vec3(0.0);
  for (int i = 0; i < ${FLOODS}; i++) {
    if (i >= uFloods) break;
    vec4 B = uFloodBox[i], A = uFloodAt[i], F = uFloodFeet[i];
    if (p.y < B.y || p.y > B.z) continue;
    vec2 ab = A.zw - A.xy, q = p.xz - A.xy;
    q -= ab * clamp(dot(q, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    float r = length(q);
    if (r > B.x) continue;
    // (from each row of lamps up; brightest just over it, in fans of light side by side)
    float e = 0.0, s = dot(p.xz, normalize(vec2(-n.z, n.x) + 1e-4)), fan = 0.5 + 0.5 * cos(s * 1.35);
    for (int k = 0; k < 3; k++) {
      float h = p.y - F[k];
      if (h < 0.0) continue;
      float c = exp(-h / F.w);
      e = max(e, c * mix(1.0, 0.35 + 0.9 * fan, exp(-h / (0.35 * F.w))) * smoothstep(-0.2, 1.5, h));
    }
    float up = (p.y - B.y) / (B.z - B.y);
    sum += mix(uFloodLow[i], uFloodHigh[i], up) * ((0.16 + e) * clamp(0.80 - 0.85 * n.y, 0.06, 1.25) * B.w * (1.0 - smoothstep(0.88, 1.0, r / B.x)) * smoothstep(B.y, B.y + 2.5, p.y));
  }
  return sum;
}
`;

// one pixel of the finished frame with that light on it, for a pass that has the frame's depths (`tDepth`, `uInv`, `uEye`, `uPix`, `uHaze`): src/streetair.js, src/floodpass.js
export const FLOOD_LAY_GLSL = /* glsl */ `
vec3 spot(ivec2 o) {
  float z = texelFetch(tDepth, ivec2(gl_FragCoord.xy) + o, 0).r;
  vec4 e = uInv * vec4((gl_FragCoord.xy + vec2(o)) * uPix * 2.0 - 1.0, z * 2.0 - 1.0, 1.0);
  return e.xyz / e.w;
}
// what the landmarks' own lamps light (src/floodlight.js): the place on the map and the way the surface looks, out of the frame's depths
vec3 flood(vec3 c, float d) {
  if (!floodSeen(gl_FragCoord.xy * uPix * 2.0 - 1.0)) return c;
  vec3 p = spot(ivec2(0)), w = (uEye * vec4(p, 1.0)).xyz;
  if (!floodNear(w)) return c;
  vec3 a = spot(ivec2(1, 0)) - p, a2 = p - spot(ivec2(-1, 0)), b = spot(ivec2(0, 1)) - p, b2 = p - spot(ivec2(0, -1));
  a = abs(a.z) < abs(a2.z) ? a : a2; b = abs(b.z) < abs(b2.z) ? b : b2;
  vec3 n = normalize(mat3(uEye) * cross(a, b));
  vec3 e = floodAt(w, n) * (1.0 - 0.8 * smoothstep(uHaze.x, uHaze.y, d));
  // (the picture is as the eye has it, so the light goes in as its square: on what the wall is, half of the evening's own colour taken off it. Between
  // the lamps the wall is a little darker than it was, or a pale stone in a pale dusk shows none of it; and a bright one takes less, or it would burn white)
  vec3 l = c * c, own = mix(l, vec3(dot(l, vec3(0.3, 0.6, 0.1))), 0.5);
  float most = max(e.r, max(e.g, e.b));
  l = l * mix(1.0, 0.55, min(1.0, 3.0 * most)) + (own + 0.012) * e;
  float top = max(l.r, max(l.g, l.b));
  l *= top > 0.4 ? (0.4 + 0.5 * (1.0 - exp(-(top - 0.4) / 0.5))) / top : 1.0;
  return sqrt(l);
}`;

const some = (T) => ({ value: Array.from({ length: FLOODS }, () => new T()) });
// (one page, one frame: the finish's pass is made before the city's list is, so what it reads stands here)
export const floodUniforms = { uFloods: { value: 0 }, uFloodAt: some(THREE.Vector4), uFloodBox: some(THREE.Vector4), uFloodFeet: some(THREE.Vector4), uFloodLow: some(THREE.Vector3), uFloodHigh: some(THREE.Vector3), uFloodOn: some(THREE.Vector4) };

export const HALO_VERT = /* glsl */ `
attribute vec4 aAt;       // its middle at its foot; how wide its light hangs to each side (m)
attribute vec4 aHow;      // how high; its colour
uniform vec3 uCam;
uniform float uFar, uK;
varying vec2 vP;
varying vec3 vC;
void main() {
  vec2 to = uCam.xz - aAt.xz;
  float l = max(length(to), 0.01), k = uK * (1.0 - smoothstep(0.55, 1.0, l / uFar)) * smoothstep(0.6, 2.0, l / aAt.w);
  vP = position.xy; vC = aHow.yzw * k;
  if (k < 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec3 p = aAt.xyz + vec3(-to.y, 0.0, to.x) / l * position.x * aAt.w;
  p.y += position.y * aHow.x * 1.12;
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;
export const HALO_FRAG = /* glsl */ `
varying vec2 vP;
varying vec3 vC;
void main() {
  float y = vP.y, w = mix(0.62, 0.30, y);
  float o = exp(-pow(vP.x / w, 2.0) * 1.6) * (1.0 - smoothstep(0.7, 1.0, abs(vP.x))) * smoothstep(0.0, 0.05, y) * (1.0 - smoothstep(0.55, 1.0, y)) * (0.55 + 0.45 * exp(-3.0 * y));
  gl_FragColor = vec4(vC * o, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const lin = (hex) => new THREE.Color(hex);
// where on the screen a landmark's bounds lie (m: the camera's whole matrix); all of it where one of their corners is beside the camera or behind it
const V4 = new THREE.Vector4();
function onScreen(f, m, out) {
  const x0 = Math.min(f.a[0], f.b[0]) - f.r, x1 = Math.max(f.a[0], f.b[0]) + f.r, z0 = Math.min(f.a[1], f.b[1]) - f.r, z1 = Math.max(f.a[1], f.b[1]) + f.r;
  out.set(1, 1, -1, -1);
  for (let i = 0; i < 8; i++) {
    V4.set(i & 1 ? x1 : x0, i & 2 ? f.y[1] : f.y[0], i & 4 ? z1 : z0, 1).applyMatrix4(m);
    if (V4.w < 0.5) { out.set(-2, -2, 2, 2); return; }
    const x = V4.x / V4.w, y = V4.y / V4.w;
    if (x < out.x) out.x = x; if (x > out.z) out.z = x; if (y < out.y) out.y = y; if (y > out.w) out.w = y;
  }
  out.x -= 0.01; out.y -= 0.01; out.z += 0.01; out.w += 0.01;      // (the frame is drawn a part of a pixel aside: src/temporal.js)
}
export function createFloods(scene, list, { phone = false, name = 'floodlight in the air' } = {}) {
  const L = list.map((f) => {
    const b = f.b || f.a, x = (f.a[0] + b[0]) / 2, z = (f.a[1] + b[1]) / 2, long = Math.sqrt((b[0] - f.a[0]) ** 2 + (b[1] - f.a[1]) ** 2) / 2;
    return { ...f, b, x, z, reach: long + f.r, ball: new THREE.Sphere(new THREE.Vector3(x, (f.y[0] + f.y[1]) / 2, z), Math.sqrt((long + f.r) ** 2 + ((f.y[1] - f.y[0]) / 2) ** 2)), low: lin(f.low), high: lin(f.high), score: 0 };
  });
  const U = floodUniforms;
  // the light in the air
  const H = L.filter((f) => f.halo > 0), at = new Float32Array(H.length * 4), how = new Float32Array(H.length * 4);
  H.forEach((f, i) => { at.set([f.x, f.y[0], f.z, Math.max(9, f.r * 1.9)], i * 4); how.set([f.y[1] - f.y[0], f.low.r * f.halo, f.low.g * f.halo, f.low.b * f.halo], i * 4); });
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 1, 3, 2]);
  g.setAttribute('aAt', new THREE.InstancedBufferAttribute(at, 4)); g.setAttribute('aHow', new THREE.InstancedBufferAttribute(how, 4));
  g.instanceCount = H.length;
  const V = { uCam: { value: new THREE.Vector3() }, uFar: { value: 900 }, uK: { value: 0 } };
  const mesh = new THREE.Mesh(g, keepAlpha(new THREE.ShaderMaterial({ name, uniforms: V, vertexShader: HALO_VERT, fragmentShader: HALO_FRAG, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending })));
  mesh.name = name; mesh.renderOrder = 4; mesh.visible = false;
  scene.add(mesh);
  const view = new THREE.Frustum(), m = new THREE.Matrix4(), pick = [];
  // (the ball round the light in the air of those near enough to show, so the frame, a look or a mirror that sees none of them does not draw the sheets; none near, and nobody does)
  const some = new Float32Array(H.length * 3); let wide = 0;
  H.forEach((f, i) => { wide = Math.max(wide, at[i * 4 + 3], how[i * 4] * 1.12); });
  const around = (p, far) => {
    let n = 0;
    for (let i = 0; i < H.length; i++) { const f = H[i]; if ((f.x - p.x) ** 2 + (f.z - p.z) ** 2 < far * far) { some[n * 3] = f.x; some[n * 3 + 1] = f.y[0]; some[n * 3 + 2] = f.z; n++; } }
    roundPlaces(g, some, 3, n, wide * 1.5);
  };
  let amount = 0;
  return {
    mesh, list: L, get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); }, get lit() { return amount > 0.01 && U.uFloods.value > 0; },
    update(camera, far) {
      mesh.visible = amount > 0.01;
      V.uCam.value.copy(camera.position); V.uK.value = amount * (phone ? 0.34 : 0.22); V.uFar.value = Math.max(300, far * 1.4);
      if (mesh.visible) around(camera.position, V.uFar.value);
      if (phone || !mesh.visible) { U.uFloods.value = 0; return; }
      // the ones in view, the greatest on the screen first
      camera.updateMatrixWorld();
      view.setFromProjectionMatrix(m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
      const x = camera.position.x, z = camera.position.z;
      pick.length = 0;
      for (let i = 0; i < L.length; i++) {
        const f = L[i], d = Math.max(1, Math.sqrt((f.x - x) ** 2 + (f.z - z) ** 2) - f.reach);
        if (d > far * 1.1 || !view.intersectsSphere(f.ball)) continue;      // (past the haze's end nothing of it is drawn)
        f.score = f.ball.radius / d;
        let k = pick.length < FLOODS ? pick.length : FLOODS;
        while (k > 0 && pick[k - 1].score < f.score) { if (k < FLOODS) pick[k] = pick[k - 1]; k--; }
        if (k < FLOODS) pick[k] = f;
      }
      for (let i = 0; i < pick.length; i++) {
        const f = pick[i], t = f.feet || [f.y[0], f.y[0], f.y[0]];
        onScreen(f, m, U.uFloodOn.value[i]);
        U.uFloodAt.value[i].set(f.a[0], f.a[1], f.b[0], f.b[1]); U.uFloodBox.value[i].set(f.r, f.y[0], f.y[1], f.k * amount);
        U.uFloodFeet.value[i].set(t[0], t[1] ?? t[0], t[2] ?? t[0], f.fall);
        U.uFloodLow.value[i].set(f.low.r, f.low.g, f.low.b); U.uFloodHigh.value[i].set(f.high.r, f.high.g, f.high.b);
      }
      U.uFloods.value = pick.length;
    },
  };
}
