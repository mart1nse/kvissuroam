// The soft shade under every car, on the ground it stands on (Martin, 22 Dec 2026, of the six ideas taken from a browser
// game he admired: "Do 1 2 5 6 7 8 ... under fin=1"; `CAR_SHADE` in src/city.js, ?carshadow=0 without).
//
// A phone has no sun's shadow on most of its graphics levels, so its cars stood on the road without touching it, and
// where a tree's or a house's shade takes the sun away a computer's did too: the sky's own light still reached the road
// right under them. This is that light taken away, worked out, not drawn as a picture: how much of the sky the car's body
// hides from a point of the road (nearly all of it between the wheels, half at the sill's edge, falling off beside it as a
// wall of the car's height hides it), and, on the levels without the sun's shadow (`sun` 1), how the body and the
// cabin over it stand in the low sun's way: a soft shadow lying away from the sun, its edge softer the higher what
// throws it.
//
// One piece of flat quads on the ground, one a car, drawn after the ground's own marks: a program, two triangles a
// car, no picture, nothing read, and only the road round a car pays for it. A quad lies in the plane of the ground
// under the car's four corners (a deck, a roof, a banked track alike), a decimetre nearer as far as depth goes, as
// the tyre marks are. A car in the air has its shade under it on the ground, fainter and wider the higher it is.
import * as THREE from 'three';
import { haze } from '../still.js';

const LIFT = 0.1;                 // m nearer for the depth test (as the tyre marks: over the hand-laid ground)
const VERT = /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute vec4 aAt;      // the car's middle on the ground (xyz) and its yaw
attribute vec4 aBox;     // its half width and half length, its height, how strong
attribute vec4 aTilt;    // the ground's slope along the car and across it, how high the car is over it, and whether
                         // its shadow from the sun is drawn here (1) or is in the sun's shadow picture (0)
uniform vec3 uSun;       // the way a shadow falls over the ground (x, z) and how far for a metre of height
varying vec2 vQ;
varying vec4 vBox;
varying vec4 vSun;       // the shadow's way in the car's own frame (across, along) a metre of height, the car's height over the ground, and aTilt's last
void main() {
  float s = sin(aAt.w), c = cos(aAt.w);
  vec2 f = vec2(s, -c), r = vec2(c, s);                    // (forward and to the right, over the ground)
  vec2 way = vec2(dot(uSun.xy, r), dot(uSun.xy, f)) * uSun.z;
  vSun = vec4(way, aTilt.zw);
  vBox = aBox;
  // the quad: the box and what is shaded round it, drawn out the way the shadow falls
  vec2 lo = -aBox.xy - 1.6, hi = aBox.xy + 1.6;
  if (aTilt.w > 0.0) {
    vec2 far = way * (aBox.z + aTilt.z), near = way * aTilt.z;
    lo = min(lo, min(far, near) - aBox.xy - 0.6); hi = max(hi, max(far, near) + aBox.xy + 0.6);
  }
  vec2 q = mix(lo, hi, position.xy);
  vQ = q;
  vec3 w = vec3(aAt.x + f.x * q.y + r.x * q.x, aAt.y + aTilt.x * q.y + aTilt.y * q.x, aAt.z + f.y * q.y + r.y * q.x);
  vec4 mvPosition = viewMatrix * vec4(w, 1.0);
  #include <fog_vertex>
  vec3 ray = normalize(mvPosition.xyz);
  mvPosition.xyz -= ray * (${LIFT.toFixed(2)} / max(abs(dot(ray, normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz))), 0.04));
  gl_Position = projectionMatrix * mvPosition;
}`;
const FRAG = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
uniform float uK;
varying vec2 vQ;
varying vec4 vBox;
varying vec4 vSun;
const float SUN = 0.43;                 // the sun's part of the light on level ground (createLights: 2.6 at some 26 degrees beside 1.5)
float box(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
// How far inside (under 0) or outside the shadow of a box of b that stands from h0 to h1 a point is: the height
// whose shadow comes nearest to it is the middle of the stretch of heights whose own shadows hold it.
vec2 swept(vec2 p, vec2 way, vec2 b, float h0, float h1) {
  vec2 v = vec2(abs(way.x) < 0.02 ? 0.02 : way.x, abs(way.y) < 0.02 ? 0.02 : way.y);
  vec2 a = (p - b) / v, c = (p + b) / v;
  vec2 lo = min(a, c), hi = max(a, c);
  float h = clamp(0.5 * (max(max(lo.x, lo.y), h0) + min(min(hi.x, hi.y), h1)), h0, h1);
  return vec2(box(p - way * h, b, 0.3), h);
}
void main() {
  vec2 b = vBox.xy;
  float up = vSun.z, d = box(vQ, b, 0.42);
  // the sky hidden from here: beside the car by a wall of its body's height, under it all but what comes in through the
  // gap under the sill
  float H = 0.5 * vBox.z, hid = d > 0.0 ? 0.5 * (1.0 - d / sqrt(d * d + H * H)) : 1.0 - 0.5 * (1.0 + d / sqrt(d * d + 0.035));
  hid *= smoothstep(1.6, 0.9, d) / (1.0 + up * up * 1.5);
  float f = 1.0 - SUN - (1.0 - SUN) * hid * 0.98, sun = SUN;
  // the sun hidden by the body and by the cabin over it. Where the sun's own shadow is drawn (vSun.w 0) only how
  // much of the light here was the sun's is asked, so that the shade beside the car is as deep as it should be
  float h = vBox.z, belt = min(h * 0.62, 1.1 + 0.4 * step(2.2, h));
  vec2 e = swept(vQ, vSun.xy, b - 0.05, up, up + belt), g = swept(vQ, vSun.xy, h > 2.2 ? b - 0.05 : b * vec2(0.8, 0.52), up + belt, up + h);
  float pe = 0.06 + 0.09 * e.y, pg = 0.06 + 0.09 * g.y;
  float dark = max(smoothstep(pe, -pe, e.x), smoothstep(pg, -pg, g.x));
  float was = 1.0;
  if (vSun.w > 0.0) f += sun * (1.0 - dark * 0.9 / (1.0 + 0.25 * up));
  else { f += sun * (1.0 - dark); was -= sun * dark; }
  // (over the frame as the screen shows it: the screen's curve and the film curve's toe before it together, about this power)
  float a = 1.0 - pow(clamp(f / was, 0.0, 1.0), 0.68);
  a *= vBox.w * uK;
  #ifdef USE_FOG
    a *= 1.0 - smoothstep(fogNear, fogFar, vFogDepth);
  #endif
  if (a < 0.004) discard;
  gl_FragColor = vec4(vec3(0.03, 0.018, 0.05) * a, a);          // (the deep shade leans to violet, as the sky over it)
}`;

const QUAD = new Float32Array([0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0]);

export function createCarShade(scene, { phone = false } = {}) {
  const MAX = phone ? 26 : 44, PARKED = phone ? 14 : 26, REACH = phone ? 55 : 85;
  const at = new Float32Array(MAX * 4), box = new Float32Array(MAX * 4), tilt = new Float32Array(MAX * 4);
  const geo = new THREE.InstancedBufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(QUAD, 3));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  const attrs = [['aAt', at, 4], ['aBox', box, 4], ['aTilt', tilt, 4]].map(([n, arr, k]) => { const a = new THREE.InstancedBufferAttribute(arr, k); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(n, a); return a; });
  geo.instanceCount = 0;
  const mat = new THREE.ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, fog: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false,
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { uSun: { value: new THREE.Vector3(0, 1, 2) }, uK: { value: 1 } }]),
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    polygonOffset: true, polygonOffsetFactor: -7, polygonOffsetUnits: -8,
  });
  mat.forceSinglePass = true;
  const mesh = new THREE.Mesh(geo, mat);
  mesh.name = 'car shade';
  mesh.frustumCulled = false; mesh.matrixAutoUpdate = false;
  mesh.renderOrder = 2.5;                 // (after the ground's paint and the tyre marks, before smoke and rays)
  haze.inAside(mesh, false);              // (not in the small looks round the car that its paint mirrors)
  scene.add(mesh);

  let n = 0, tick = 0;
  const near = [];                        // the parked cars nearest the camera, looked for again a few times a second
  // One car: its middle, its yaw, its half sizes and height, how strong, over the ground its four corners stand over
  function put(world, x, y, z, yaw, hw, hl, h, k, own) {
    if (n >= MAX || !(k > 0.01)) return;
    const s = Math.sin(yaw), c = Math.cos(yaw), l = hl * 0.72, t = hw * 0.86;
    const a = world.groundAt(x + s * l - c * t, z - c * l - s * t, y), b = world.groundAt(x + s * l + c * t, z - c * l + s * t, y);
    const d = world.groundAt(x - s * l - c * t, z + c * l - s * t, y), e = world.groundAt(x - s * l + c * t, z + c * l + s * t, y);
    const g = (a + b + d + e) / 4;
    if (!Number.isFinite(g)) return;
    const up = Math.max(0, y - g - 0.06);
    if (up < 25) set(n++, x, g, z, yaw, hw, hl, h, k * (1 - up / 25), (a + b - d - e) / (4 * l), (b + e - a - d) / (4 * t), up, own);
  }
  function set(i, x, g, z, yaw, hw, hl, h, k, along, across, up, own) {
    at[i * 4] = x; at[i * 4 + 1] = g; at[i * 4 + 2] = z; at[i * 4 + 3] = yaw;
    box[i * 4] = hw; box[i * 4 + 1] = hl; box[i * 4 + 2] = h; box[i * 4 + 3] = k;
    tilt[i * 4] = along; tilt[i * 4 + 1] = across; tilt[i * 4 + 2] = up; tilt[i * 4 + 3] = own ? 1 : 0;
  }
  const fade = (d) => Math.min(1, Math.max(0, (REACH - d) / (REACH * 0.25)));
  const byD = (a, b) => a.shadeD - b.shadeD;
  function parkedPut(world, parked, cam, own) {
    if (tick++ % 10 === 0) {
      near.length = 0;
      const list = parked.bodies;
      for (let i = 0; i < list.length; i++) {
        const b = list[i], d = Math.hypot(b.x - cam.x, b.z - cam.z);
        if (d < REACH) { b.shadeD = d; near.push(b); }
      }
      if (near.length > PARKED) { near.sort(byD); near.length = PARKED; }
    }
    for (let i = 0; i < near.length; i++) {
      const b = near[i];
      if (!b.g.visible) continue;
      // (a parked car's ground is asked once where it stands, again only when it has been pushed)
      if (b.moving || b.shade === undefined || b.shadeX !== b.x || b.shadeZ !== b.z) {
        const from = n;
        put(world, b.x, b.y + b.lift, b.z, b.yaw, b.hw, b.hl, b.s.bus ? 3 : 1.45, 1, own);
        if (n === from) continue;
        b.shadeX = b.x; b.shadeZ = b.z;
        const s = b.shade || (b.shade = new Float32Array(4));
        s[0] = at[from * 4 + 1]; s[1] = tilt[from * 4]; s[2] = tilt[from * 4 + 1]; s[3] = tilt[from * 4 + 2];
        box[from * 4 + 3] = fade(Math.hypot(b.x - cam.x, b.z - cam.z));
      } else if (n < MAX) { const s = b.shade; set(n++, b.x, s[0], b.z, b.yaw, b.hw, b.hl, b.s.bus ? 3 : 1.45, fade(Math.hypot(b.x - cam.x, b.z - cam.z)), s[1], s[2], s[3], own); }
    }
  }
  return {
    mesh,
    // how strong (the look's cshadow; 0: nothing drawn)
    get k() { return mat.uniforms.uK.value; }, set k(v) { mat.uniforms.uK.value = Math.min(1, Math.max(0, v)); },
    // each frame: our car (null: not drawn), the others (src/net/multiplayer.js remotes()), the parked cars; `offset` the way
    // to the sun, `mapped` whether the sun's own shadow is drawn, `parkedCast` whether the parked cars are in it (a phone's are not)
    update(world, car, others, parked, cam, offset, mapped, parkedCast) {
      n = 0;
      if (!(mat.uniforms.uK.value > 0) || !world) { geo.instanceCount = 0; mesh.visible = false; return; }
      const o = Math.hypot(offset.x, offset.z) || 1;
      mat.uniforms.uSun.value.set(-offset.x / o, -offset.z / o, o / Math.max(1, offset.y));
      if (car && !car.inWater) {
        const s = car.spec, off = car.a - s.wheelbase / 2;
        put(world, car.x + Math.sin(car.yaw) * off, car.y, car.z - Math.cos(car.yaw) * off, car.yaw, car.halfWid, car.halfLen, car.topH || 1.4, 1, !mapped);
      }
      for (let i = 0; i < others.length; i++) {
        const r = others[i], d = Math.hypot(r.x - cam.x, r.z - cam.z);
        if (d > REACH || r.inWater) continue;
        const off = r.a - r.spec.wheelbase / 2;
        put(world, r.x + Math.sin(r.yaw) * off, r.y, r.z - Math.cos(r.yaw) * off, r.yaw, r.hw, r.hl, r.spec.halfLen > 4 ? 3.1 : 1.4, fade(d) * (r.fa ?? 1), !mapped);
      }
      if (parked) parkedPut(world, parked, cam, !(mapped && parkedCast));
      geo.instanceCount = n;
      mesh.visible = n > 0;
      if (!n) return;
      for (let i = 0; i < 3; i++) { const a = attrs[i]; a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
    },
    get count() { return n; },
  };
}
