// Dust in the low sun and a few leaves drifting down, round the camera at Rapla's kart track (Martin, 14 Dec 2026, of
// the options for the richer look there: "3. Dust and drifting leaves in the sunlight, cheap ... all of these seem
// needed too").
//
// One piece of a few hundred points, and nothing worked out on the page: each point has a place of its own in a box of
// 26 x 9 x 26 m that goes with the camera, and the graphics card moves it by the clock (the wind, a slow weave; a leaf
// falls and comes in again at the top). Dust is a soft speck that lights up when seen towards the sun, as real dust
// does, and is hardly there looking away from it; a leaf is a small turning oval in the wood's autumn colours.
// Nothing is built, loaded or held while driving; the count follows the graphics level (`detail`).
import * as THREE from 'three';
import { haze } from '../../still.js';
import { sunDirection } from '../sky.js';

const BOX = [26, 9, 26], TRACK = [60, -22];      // the box (m); the middle of the kart track
const VERT = /* glsl */ `
attribute float aKind;      // 0: dust, 1: a leaf
attribute float aRand;
uniform float uTime, uHalfH, uAmount, uLeaves, uSpeck;
uniform vec3 uCam, uSun, uBox;
varying float vAlpha, vKind, vRand, vTurn;
void main() {
  vec3 p = position * uBox;
  float t = uTime;
  // (the wind for all, then each its own way: dust weaves, a leaf falls and swings)
  p.xz += vec2(0.55, 0.22) * t * (0.6 + 0.8 * aRand);
  if (aKind < 0.5) {
    p += vec3(sin(t * 0.31 + aRand * 40.0), sin(t * 0.23 + aRand * 71.0) * 0.6, cos(t * 0.27 + aRand * 55.0)) * 0.5;
  } else {
    p.y -= t * (0.45 + 0.4 * aRand);
    p.xz += vec2(sin(t * 1.3 + aRand * 30.0), cos(t * 1.1 + aRand * 47.0)) * 0.35;
  }
  // (into the box round the camera, which reaches from 2 m under it to 7 m over)
  vec3 mid = uCam + vec3(0.0, 2.5, 0.0);
  vec3 w = mid + (fract((p - mid) / uBox) - 0.5) * uBox;
  vec4 mv = viewMatrix * vec4(w, 1.0);
  gl_Position = projectionMatrix * mv;
  float d = length(w - uCam);
  float size = aKind < 0.5 ? (0.025 + 0.035 * aRand) * uSpeck : 0.13 + 0.08 * aRand;
  float px = size * uHalfH * projectionMatrix[1][1] / max(0.1, -mv.z);
  gl_PointSize = max(px, 1.2);
  // (thinning out towards the box's sides and right before the camera; a speck under a pixel is drawn a pixel and
  // fainter, but never under a third: fine dust is seen as points of light, not as discs)
  float a = smoothstep(12.5, 8.0, d) * smoothstep(0.8, 2.6, d) * max(0.35, min(1.0, px / 1.2)) * (aKind < 0.5 ? uAmount : uLeaves);
  if (aKind < 0.5) {
    float toSun = max(dot((w - uCam) / max(d, 0.001), uSun), 0.0);
    a *= 0.2 + 0.8 * toSun * toSun;
  }
  vAlpha = a; vKind = aKind; vRand = aRand;
  vTurn = t * (1.5 + 2.0 * aRand) + aRand * 60.0;
}`;
const FRAG = /* glsl */ `
varying float vAlpha, vKind, vRand, vTurn;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  vec3 col; float a;
  if (vKind < 0.5) {
    a = 1.0 - smoothstep(0.1, 1.0, dot(p, p));
    col = vec3(1.0, 0.86, 0.72);
  } else {
    // (an oval that turns, and shows its narrow side as it tumbles)
    float c = cos(vTurn), s = sin(vTurn);
    vec2 q = vec2(c * p.x + s * p.y, (c * p.y - s * p.x) / (0.3 + 0.5 * abs(sin(vTurn * 0.63))));
    a = 1.0 - smoothstep(0.75, 1.0, dot(q, q));
    col = vRand < 0.4 ? vec3(0.93, 0.74, 0.36) : vRand < 0.75 ? vec3(0.9, 0.56, 0.38) : vec3(0.62, 0.66, 0.36);
    col *= 0.8 + 0.25 * q.x;
  }
  a *= vAlpha;
  if (a < 0.01) discard;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  // (dust is light added to what is behind it, a leaf covers it: both in the one piece, colours times their cover)
  gl_FragColor = vec4(gl_FragColor.rgb * a, vKind < 0.5 ? 0.0 : a);
}`;

// scene; phone: fewer of them. Returns { update(camera, elapsed), detail (0 to 1, the graphics level's), amount (the
// look's `dust`: 1 as made, 0 none), speck (the look's `speck`: the dust's size, 1 specks of 3 to 6 cm, 0.35 as made:
// Martin, the same afternoon, "if dust could be a lot smaller specks then perhaps it would be good"), leaves (the look's
// `leaves`, 0 as made: "perhaps revisit the leaves part when the more realistic trees will be created? currently they
// look fairly one dimensional"), points }.
export function createRaplaMotes(scene, { phone = false } = {}) {
  const dust = phone ? 150 : 380, leaves = phone ? 16 : 40, n = dust + leaves;
  let seed = 77;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  const pos = new Float32Array(n * 3), kind = new Float32Array(n), rand = new Float32Array(n);
  // (the leaves spread through the list, so that drawing a part of it has its share of both)
  const every = Math.round(n / leaves);
  for (let i = 0; i < n; i++) { pos[i * 3] = rnd(); pos[i * 3 + 1] = rnd(); pos[i * 3 + 2] = rnd(); kind[i] = i % every === every - 1 ? 1 : 0; rand[i] = rnd(); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('aKind', new THREE.BufferAttribute(kind, 1));
  geo.setAttribute('aRand', new THREE.BufferAttribute(rand, 1));
  const U = { uTime: { value: 0 }, uHalfH: { value: 400 }, uAmount: { value: 1 }, uLeaves: { value: 0 }, uSpeck: { value: 0.35 }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunDirection() }, uBox: { value: new THREE.Vector3(...BOX) } };
  const mat = new THREE.ShaderMaterial({ name: 'motes', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false });
  const points = new THREE.Points(geo, mat);
  points.name = 'dust and leaves';
  points.frustumCulled = false;          // (they are wherever the camera is)
  points.renderOrder = 3;
  const size = new THREE.Vector2();
  points.onBeforeRender = (renderer) => { const rt = renderer.getRenderTarget(); U.uHalfH.value = (rt ? rt.height : renderer.getDrawingBufferSize(size).y) / 2; };
  haze.inAside(points, false);           // (not in the small looks round the car that its paint mirrors)
  scene.add(points);
  let detail = 1, amount = 1, leavesAmount = 0;
  return {
    points,
    get detail() { return detail; },
    set detail(k) { detail = Math.min(1, Math.max(0, k)); geo.setDrawRange(0, Math.round(n * detail)); },
    get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); },
    get leaves() { return leavesAmount; }, set leaves(v) { leavesAmount = Math.max(0, v); },
    get speck() { return U.uSpeck.value; }, set speck(v) { U.uSpeck.value = Math.max(0.05, v); },
    // once a frame: where the camera is and the clock; only round the kart track (fading out from 300 to 450 m off)
    update(camera, elapsed) {
      const c = camera.position, off = Math.hypot(c.x - TRACK[0], c.z - TRACK[1]);
      const near = Math.min(1, Math.max(0, (450 - off) / 150));
      points.visible = (amount + leavesAmount) * near > 0.01 && detail > 0;
      if (!points.visible) return;
      U.uAmount.value = amount * near; U.uLeaves.value = leavesAmount * near; U.uCam.value.copy(c); U.uTime.value = elapsed % 3600;
    },
  };
}
