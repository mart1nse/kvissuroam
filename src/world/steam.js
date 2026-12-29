// Steam (Martin, 26 Dec 2026, of twenty things for Riga: "17 (BIG YES, try to add ato as many places as possible)", and of Helsinki and Hämeenlinna under the
// northern lights: "i especially like" steam from drains and chimneys): what rises out of a street's drains and iron covers, a house's chimney, a
// kitchen's vent, a stall's kettle, a market hall's ridge. A city says where; this file draws it.
//
//   const steam = createSteam(scene, { ask, colour, sunWay, phone, warmer, jobs });
//   ask(x, z, r, put)  a generator (`if (jobs.late()) yield;` in its long loops) that hands over what steams within r metres: put(x, y, z, kind, strength = 1, room = 1),
//                      kind one of KIND, room how far it may lean (0: a wall stands close down the wind). Its heights are asked once, when it is handed over.
//   steam.update(t, dt, camera, car)  once a frame; steam.again() where the places have changed; steam.amount the slider; steam.detail(k) the rung
//   colour: a THREE.Color the page may change each frame (the mists' own)
//   rise: another look in its place (src/world/steamrise.js, Finland's); sunCol: what the light behind it adds
//
// How: one piece of copies of one strip, two corners across and six up (Finland's fourteen), turned about its upright to the camera and bent down the wind (src/world/wind.js)
// more the higher it is. What it looks like is read twice a pixel from the mist's small body of noise (src/mistnoise.js), wound up the strip, wider and more
// torn the higher; no picture of its own, one program. Each place breathes by itself: some twenty seconds thick, then thin. The nearest of a kind's reach are
// kept (`MANY`), filled again in the queue as the camera goes, so nothing is worked out a frame but a car's own wind, which tears what it passes.
// - What of a wet street stands behind it is hidden by it, its mirror too: in a frame whose alpha says how wet the street is (src/wetalpha.js) it takes its
//   share of that (until 27 Dec 2026 the wet stones' mirror was laid over the steam, which cut it in bands: Martin, "the riga manhole cover steams do not
//   look so nice"). In any other frame the alpha stays as it is. Not in the mirrors' looks, no shadow.
import * as THREE from 'three';
import { haze, roundPlaces } from '../still.js';
import { MIST_NOISE } from '../mistnoise.js';
import { WETA } from '../wetalpha.js';
import { thickens } from '../thickair.js';
import { WIND, WIND_GLSL } from './wind.js';

export const KIND = { cover: 0, drain: 1, chimney: 2, vent: 3, stall: 4, hall: 5 };
// how far it is seen (m), a phone's; how high it rises, how wide at its foot and its head (m), how far it leans, how thick
const LOOK = [
  [95, 48, 4.6, 0.42, 1.5, 1.7, 0.62], [85, 44, 3.6, 0.36, 1.2, 1.4, 0.55], [340, 190, 9.5, 0.42, 3.4, 7.0, 1.10], [70, 0, 2.2, 0.20, 1.0, 1.2, 0.80], [130, 70, 3.8, 0.22, 1.3, 1.8, 1.00], [520, 320, 18.0, 1.6, 6.5, 12.0, 1.80],
];
// what share of the copies a kind may have (a hundred chimneys over the roofs left the street under them none)
const SHARE = [0.34, 0.22, 0.42, 0.12, 0.10, 0.08];
export const STEAM_VERT = /* glsl */ `
attribute vec4 aAt;       // where its foot is; how strongly
attribute vec4 aLook;     // how high, how wide at the foot and the head (m), how far it leans
attribute vec4 aOwn;      // its own number, how thick, how much lamplight falls on it, its kind
attribute float aTorn;    // how much a car has just torn it
uniform vec3 uCam, uSun;
uniform float uTime, uReach[${LOOK.length}], uAmt;
uniform vec2 uCarWay;
varying vec3 vP;          // across (-1 to 1), up (0 to 1), how wide here (m)
varying vec4 vK;          // how much of it, its number, its lamplight, towards the sun
varying float vH, vFar;
${WIND_GLSL}
void main() {
  float y = position.y, far = distance(uCam, aAt.xyz), s = aOwn.x * 6.283;
  // (thick for some twenty seconds, then thin, each in its own time)
  float breath = 0.42 + 0.58 * smoothstep(-0.5, 0.55, sin(uTime * (0.20 + 0.11 * aOwn.x) + s * 5.0) + 0.35 * sin(uTime * 0.61 + s * 3.0));
  float k = uAmt * aAt.w * breath * aOwn.y * (1.0 - smoothstep(0.6, 1.0, far / (uReach[int(aOwn.w)]))) * smoothstep(1.2, 5.0, far) * (1.0 - 0.75 * aTorn);
  vK = vec4(k, aOwn.x, aOwn.z, 0.0); vP = vec3(position.x, y, 1.0); vH = aLook.x; vFar = far;
  if (k < 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float gust = 0.45 + 0.75 * gustAt(aAt.xz);
  float w = mix(aLook.y, aLook.z, pow(y, 0.8)) * (1.0 + 0.5 * aTorn);
  vec2 lean = uWind.xy * aLook.w * gust * pow(y, 1.45) + vec2(-uWind.y, uWind.x) * w * 0.35 * sin(uTime * 0.8 + s + y * 3.1) * y;
  lean += uCarWay * aTorn * (0.6 + 1.6 * y);
  vec3 p = aAt.xyz + vec3(lean.x, y * aLook.x * (1.0 - 0.16 * gust * y * step(4.0, aLook.w)), lean.y);
  vec2 to = uCam.xz - p.xz;
  float l = max(length(to), 0.01);
  p += vec3(-to.y, 0.0, to.x) / l * position.x * w;
  vP.z = w;
  vec3 v = normalize(p - uCam);
  float a = max(dot(v, uSun), 0.0);
  vK.w = a * a * a;
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;
export const STEAM_FRAG = /* glsl */ `
precision highp sampler3D;
uniform sampler3D tNoise;
uniform vec3 uCol, uLamp, uSunCol;
uniform float uTime;
uniform vec2 uHaze;
varying vec3 vP;
varying vec4 vK;
varying float vH, vFar;
void main() {
  float x = vP.x, y = vP.y;
  // (metres, finer near the foot; it climbs quicker there than where it hangs)
  float m = 0.34 / (0.5 + 0.42 * vP.z), h = pow(y, 0.72) * vH;
  vec3 p = vec3(x * vP.z * m, (h - uTime * 0.95) * m * 0.55, vK.y * 7.0 + uTime * 0.025);
  float a = texture(tNoise, p).r;
  // (its middle wanders, the more the higher)
  x += (a - 0.5) * 1.5 * smoothstep(0.05, 0.6, y);
  float env = exp(-3.0 * x * x) * (1.0 - smoothstep(0.75, 1.0, abs(vP.x))) * smoothstep(0.0, 0.06, y) * (1.0 - 0.62 * y);
  if (env < 0.008) discard;
#ifdef STEAM_LITE
  float n = a;
#else
  float b = texture(tNoise, vec3(p.x * 2.7 + (a - 0.5) * 0.5, p.y * 2.3, p.z + 0.37)).r;
  float n = 0.40 * a + 0.36 * b + 0.24 * texture(tNoise, vec3(p.x * 6.1 + (b - 0.5) * 0.4, p.y * 4.9, p.z + 0.71)).r;
#endif
  // (a full body near its foot, eaten by the noise from its edges in and up its height: wisps at its head)
  float o = smoothstep(0.0, 0.62, env + 2.6 * n - 1.72) * min(1.0, env * 2.2) * pow(1.0 - y, 0.7) * vK.x * (1.0 - 0.94 * smoothstep(uHaze.x, uHaze.y, vFar));
  o = 0.72 * (1.0 - exp(-4.2 * o));
  if (o < 0.004) discard;
  vec3 c = uCol * (0.55 + 0.70 * n) + uSunCol * vK.w * (1.0 - 0.5 * o) + uLamp * vK.z * (0.75 + 0.5 * n) * (1.0 - 0.45 * y);
  gl_FragColor = vec4(c, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * o, o);
}`;

export function createSteam(scene, { ask, colour, sunWay, jobs, warmer, lamps = null, phone = false, many = phone ? 70 : 260, name = 'steam', rise = null, sunCol = [0.30, 0.17, 0.15] } = {}) {
  const N = many, ROWS = rise?.rows || 6;
  const at = new Float32Array(N * 4), look = new Float32Array(N * 4), own = new Float32Array(N * 4), torn = new Float32Array(N);
  const g = new THREE.InstancedBufferGeometry(), pos = [], idx = [];
  for (let r = 0; r < ROWS; r++) { const y = (r / (ROWS - 1)) ** 1.25; pos.push(-1, y, 0, 1, y, 0); if (r) { const o = r * 2 - 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  const put = (n, a, w) => { const b = new THREE.InstancedBufferAttribute(a, w).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; };
  const bAt = put('aAt', at, 4), bLook = put('aLook', look, 4), bOwn = put('aOwn', own, 4), bTorn = put('aTorn', torn, 1);
  g.instanceCount = 0;
  const U = {
    tNoise: MIST_NOISE, uWind: WIND, uTime: { value: 0 }, uReach: { value: LOOK.map((l) => l[phone ? 1 : 0]) }, uAmt: { value: 1 }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunWay }, uCarWay: { value: new THREE.Vector2() },
    uCol: { value: new THREE.Color() }, uLamp: { value: new THREE.Color(0.95, 0.62, 0.34) }, uSunCol: { value: new THREE.Color(...sunCol) }, uHaze: { value: new THREE.Vector2(100, 1000) },
  };
  const mat = new THREE.ShaderMaterial({ name: 'steam', uniforms: U, vertexShader: rise?.vert(LOOK.length) || STEAM_VERT, fragmentShader: rise?.frag || STEAM_FRAG, defines: phone ? { STEAM_LITE: 1 } : {}, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  const mesh = new THREE.Mesh(g, mat);
  roundPlaces(g, at, 4, 0);
  mesh.name = name; mesh.renderOrder = 3; mesh.visible = false;
  // (by the material, not the piece: the stand-in that is drawn ahead, src/firstdraw.js, has to blend as the steam will, or the driver builds it again out on the road)
  mat.onBeforeRender = () => { const wet = WETA.value.x > 0; mat.blendSrcAlpha = wet ? THREE.OneFactor : THREE.ZeroFactor; mat.blendDstAlpha = wet ? THREE.OneMinusSrcAlphaFactor : THREE.OneFactor; };
  haze.inAside(mesh, false);
  scene.add(mesh);

  // ------------------------------------------------------------------ the nearest, found again as the camera goes
  const FAR = phone ? 1 : 0, REACH = Math.max(...LOOK.map((l) => l[FAR]));
  const mine = [1, 0];      // (a cover's own share and form, where `rise` says them)
  let list = new Float32Array(7 * 512), found = 0, fx = Infinity, fz = Infinity, filling = false, filled = 0, amount = 1, detail = 1, stale = true;
  const cx = { x: 0, z: 0 }, KINDS = LOOK.length, left = new Float64Array(KINDS), edges = new Float64Array(KINDS).fill(1);
  function add(x, y, z, kind, k = 1, room = 1) {
    const r = LOOK[kind][FAR];
    if (!r || k <= 0) return;
    const d = Math.sqrt((x - cx.x) ** 2 + (z - cx.z) ** 2) / r;
    if (d >= 1) return;
    if (found * 7 >= list.length) { const l = new Float32Array(list.length * 2); l.set(list); list = l; }
    const o = found++ * 7;
    list[o] = x; list[o + 1] = y; list[o + 2] = z; list[o + 3] = kind; list[o + 4] = k; list[o + 5] = room; list[o + 6] = d;
  }
  function* fill() {
    found = 0;
    yield* ask(cx.x, cx.z, REACH, add);
    yield;
    const order = new Uint32Array(found);
    for (let i = 0; i < found; i++) order[i] = i;
    if (found > N * 0.08) order.sort((a, b) => list[a * 7 + 6] - list[b * 7 + 6]);
    yield;
    let n = 0;
    for (let k = 0; k < KINDS; k++) { left[k] = SHARE[k] * N; edges[k] = 1; }
    for (let j = 0; j < found && n < N; j++) {
      const o = order[j] * 7, kind = list[o + 3];
      if (left[kind]-- < 1) { edges[kind] = Math.min(edges[kind], list[o + 6]); continue; }
      const x = list[o], z = list[o + 2];
      mine[0] = list[o + 4]; mine[1] = 0;
      if (rise && kind <= KIND.drain) rise.share(x, z, mine[0], mine);
      const i = n++, l = LOOK[kind], h = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453, r = h - Math.floor(h), s = (0.75 + 0.5 * r) * Math.min(1.15, 0.45 + 0.75 * mine[0]);      // (a faint one is a low one)
      at[i * 4] = x; at[i * 4 + 1] = list[o + 1]; at[i * 4 + 2] = z; at[i * 4 + 3] = mine[0];
      look[i * 4] = l[2] * s; look[i * 4 + 1] = l[3]; look[i * 4 + 2] = l[4] * s; look[i * 4 + 3] = l[5] * s * list[o + 5];
      own[i * 4] = r; own[i * 4 + 1] = l[6]; own[i * 4 + 2] = lit(x, list[o + 1], z); own[i * 4 + 3] = kind + 8 * mine[1];
      torn[i] = 0;
    }
    g.instanceCount = n;
    roundPlaces(g, at, 4, n, 48);            // (the market halls' steam: 26 m high, leaning as far, 10 m to each side)
    bAt.needsUpdate = bLook.needsUpdate = bOwn.needsUpdate = bTorn.needsUpdate = true;
    filling = false; filled++;
  }
  // the lamplight on one: how near the lamps in sight hang (what lamps() hands over: { N, X, Y, Z })
  function lit(x, y, z) {
    const L = lamps?.();
    if (!L) return 0;
    let s = 0;
    for (let i = 0; i < L.N; i++) { const a = L.X[i] - x, b = L.Y[i] - y - 1, c = L.Z[i] - z, d = a * a + b * b + c * c; if (d < 400) s += 1 / (1 + d * 0.09); }
    return Math.min(0.55, s * 0.8);
  }
  // (steam is whiter than the haze it stands in: most of the way to a light of its own brightness)
  const lift = (c) => { const l = (0.3 * c.r + 0.59 * c.g + 0.11 * c.b) * 1.25; c.r += (l - c.r) * 0.75; c.g += (l - c.g) * 0.75; c.b += (l - c.b) * 0.75; };
  let tears = false;
  // how thick it stands round a place, for whoever asks (src/thickair.js)
  thickens((x, y, z) => {
    if (!mesh.visible) return 0;
    let k = 0;
    for (let i = 0, n = g.instanceCount; i < n; i++) {
      const o = i * 4, dx = at[o] - x, dz = at[o + 2] - z, q = (dx * dx + dz * dz) / 8;
      if (q < 1 && y > at[o + 1] - 0.5 && y < at[o + 1] + look[o]) k += at[o + 3] * own[o + 1] * (1 - q);
    }
    return k * Math.min(1, amount);
  });
  return {
    mesh, get filled() { return filled; }, get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); }, again() { stale = true; }, detail(k) { detail = k; }, uniforms: U,
    update(t, dt, camera, car, near, far) {
      const on = amount > 0.01 && MIST_NOISE.value && detail > 0;
      if (on && !filling && (stale || (camera.position.x - fx) ** 2 + (camera.position.z - fz) ** 2 > 100)) {
        cx.x = fx = camera.position.x; cx.z = fz = camera.position.z; stale = false; filling = true;
        jobs.add(fill, 'steam');
      }
      mesh.visible = on && g.instanceCount > 0;
      if (!mesh.visible) return;
      U.uTime.value = t % 3600; U.uCam.value.copy(camera.position); U.uHaze.value.set(near, far); U.uAmt.value = amount;
      for (let k = 0; k < KINDS; k++) U.uReach.value[k] += (LOOK[k][FAR] * Math.max(0.2, edges[k] * (detail < 1 ? 0.75 : 1)) - U.uReach.value[k]) * Math.min(1, dt * 2);
      U.uCol.value.copy(colour).multiplyScalar(1.25); lift(U.uCol.value);
      // a car's own wind: what it passes is torn away along its way and stands again within two seconds
      const v = car ? Math.abs(car.vx) : 0;
      let any = false;
      if (v > 2) U.uCarWay.value.set(Math.sin(car.yaw), -Math.cos(car.yaw)).multiplyScalar(Math.sign(car.vx));
      if (v > 2 || tears) {
        const fade = Math.exp(-dt * 1.3), pull = Math.min(1, v / 14);
        for (let i = 0, n = g.instanceCount; i < n; i++) {
          let k = torn[i] * fade;
          if (v > 2) { const a = at[i * 4] - car.x, b = at[i * 4 + 2] - car.z, d = a * a + b * b; if (d < 16 && Math.abs(at[i * 4 + 1] - car.y) < 3) k = Math.max(k, pull * (1 - d / 16)); }
          if (k < 0.01) k = 0; else any = true;
          torn[i] = k;
        }
        if (any || tears) bTorn.needsUpdate = true;
        tears = any;
      }
    },
    info: () => ({ found, shown: g.instanceCount, edges: [...edges] }),
  };
}
