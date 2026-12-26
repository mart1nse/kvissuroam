// Dust in the low sun and a few leaves drifting down, round the camera at Rapla's kart track (Martin, 14 Dec 2026, of
// the options for the richer look there: "3. Dust and drifting leaves in the sunlight, cheap ... all of these seem
// needed too").
//
// Two pieces (a few hundred points of dust, sixty leaves of two triangles each), and nothing worked out on the page: each point has a place of its own in a box of
// 26 x 9 x 26 m that goes with the camera, and the graphics card moves it by the clock (the wind, a slow weave; a leaf
// falls and comes in again at the top). Dust is a soft speck that lights up when seen towards the sun, as real dust
// does, and is hardly there looking away from it; a leaf is a small sheet in a leaf's shape that tumbles as it falls.
// Nothing is built, loaded or held while driving; the count follows the graphics level (`detail`).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { sunDirection } from '../sky.js';

const BOX = [26, 9, 26], TRACK = [60, -22];      // the box (m); the middle of the kart track
const MASK_N = 64, MASK_M = 384;                   // the picture of where the trees are: pixels a side, metres a side
const MASK_BOX = [[-95, -200], [220, -200], [-95, 160], [220, 160], [60, -20]];
// (a place in the box round the camera for a thing that began at `p`: the box reaches from 2 m under it to 7 m over)
const WRAP = /* glsl */ `
vec3 inBox(vec3 p, vec3 cam, vec3 box) {
  vec3 mid = cam + vec3(0.0, 2.5, 0.0);
  return mid + (fract((p - mid) / box) - 0.5) * box;
}`;
const VERT = /* glsl */ `
attribute float aRand;
uniform float uTime, uHalfH, uAmount, uSpeck;
uniform vec3 uCam, uSun, uBox;
varying float vAlpha;
${WRAP}
void main() {
  vec3 p = position * uBox;
  float t = uTime;
  // (the wind for all, then each its own slow weave)
  p.xz += vec2(0.55, 0.22) * t * (0.6 + 0.8 * aRand);
  p += vec3(sin(t * 0.31 + aRand * 40.0), sin(t * 0.23 + aRand * 71.0) * 0.6, cos(t * 0.27 + aRand * 55.0)) * 0.5;
  vec3 w = inBox(p, uCam, uBox);
  vec4 mv = viewMatrix * vec4(w, 1.0);
  gl_Position = projectionMatrix * mv;
  float d = length(w - uCam);
  float px = (0.025 + 0.035 * aRand) * uSpeck * uHalfH * projectionMatrix[1][1] / max(0.1, -mv.z);
  gl_PointSize = max(px, 1.2);
  // (thinning out towards the box's sides and right before the camera; a speck under a pixel is drawn a pixel and
  // fainter, but never under a third: fine dust is seen as points of light, not as discs)
  float toSun = max(dot((w - uCam) / max(d, 0.001), uSun), 0.0);
  vAlpha = smoothstep(12.5, 8.0, d) * smoothstep(0.8, 2.6, d) * max(0.35, min(1.0, px / 1.2)) * uAmount * (0.2 + 0.8 * toSun * toSun);
}`;
const FRAG = /* glsl */ `
varying float vAlpha;
void main() {
  vec2 p = gl_PointCoord * 2.0 - 1.0;
  float a = (1.0 - smoothstep(0.1, 1.0, dot(p, p))) * vAlpha;
  if (a < 0.01) discard;
  gl_FragColor = vec4(1.0, 0.86, 0.72, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  // (dust is light added to what is behind it)
  gl_FragColor = vec4(gl_FragColor.rgb * a, 0.0);
}`;
// A leaf: a small sheet that falls, swings and tumbles over two axes, so it shows its face, its edge and its back by
// turns (Martin, 14 Dec 2026, of the first ones, round dots: "currently they look fairly one dimensional"). Its
// outline, stalk and midrib are worked out per pixel; the side towards the sun is the bright one and a leaf seen
// against the sun glows through.
const LEAF_VERT = /* glsl */ `
attribute vec3 aSeed;
attribute float aRand;
uniform float uTime, uLeaves;
uniform vec3 uCam, uSun, uBox, uTreeRect;
uniform sampler2D uTrees;
varying vec2 vUv;
varying float vAlpha, vRand, vLit;
${WRAP}
void main() {
  float t = uTime;
  vec3 p = aSeed * uBox;
  p.xz += vec2(0.55, 0.22) * t * (0.6 + 0.8 * aRand);
  p.y -= t * (0.5 + 0.45 * aRand);
  p.xz += vec2(sin(t * 1.3 + aRand * 30.0), cos(t * 1.1 + aRand * 47.0)) * 0.4;
  vec3 c = inBox(p, uCam, uBox);
  float a1 = t * (2.2 + 2.6 * aRand) + aRand * 50.0, a2 = t * (1.1 + 1.7 * fract(aRand * 7.3)) + aRand * 90.0;
  float size = 0.07 + 0.045 * aRand;
  // (the sheet lying flat, tipped over its long axis, then turned round the upright one)
  vec3 q = vec3(position.x * size * 0.62, 0.0, position.y * size), n = vec3(0.0, 1.0, 0.0);
  float c1 = cos(a1), s1 = sin(a1), c2 = cos(a2), s2 = sin(a2);
  q = vec3(q.x * c1, q.x * s1, q.z); n = vec3(-s1, c1, 0.0);
  q = vec3(q.x * c2 + q.z * s2, q.y, q.z * c2 - q.x * s2); n = vec3(n.x * c2, n.y, -n.x * s2);
  vec3 w = c + q;
  gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
  float d = length(c - uCam);
  vec3 toEye = (uCam - c) / max(d, 0.001);
  if (dot(n, toEye) < 0.0) n = -n;                       // (the side that is seen)
  float sun = dot(n, uSun);
  vLit = 0.5 + 0.5 * max(sun, 0.0) + 0.45 * max(-sun, 0.0) * max(dot(-toEye, uSun), 0.0);
  vUv = position.xy;
  vRand = aRand;
  // (leaves fall where trees stand: the small picture of where the track's trees are, 1 under a crown)
  vAlpha = smoothstep(12.5, 8.0, d) * smoothstep(0.6, 1.8, d) * min(1.0, uLeaves) * smoothstep(0.12, 0.4, texture2D(uTrees, (c.xz - uTreeRect.xy) * uTreeRect.z).r);
  // (fewer of them under 1: those whose number is over the amount are put off the screen)
  if (fract(aRand * 13.7) > uLeaves) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const LEAF_FRAG = /* glsl */ `
varying vec2 vUv;
varying float vAlpha, vRand, vLit;
void main() {
  // (y from the stalk's end, -0.5, to the tip, 0.5: a stalk, then a blade widest a third up, drawn to a point)
  float y = vUv.y + 0.5, x = abs(vUv.x) * 2.0;
  float blade = y < 0.14 ? 0.0 : pow(sin(3.14159 * pow((y - 0.14) / 0.86, 0.62)), 0.8);
  float inside = y < 0.14 ? step(x, 0.07) : 1.0 - smoothstep(blade - 0.12, blade, x);
  float a = inside * vAlpha;
  if (a < 0.3) discard;
  vec3 col = vRand < 0.45 ? vec3(0.55, 0.66, 0.3) : vRand < 0.8 ? vec3(0.86, 0.74, 0.34) : vec3(0.84, 0.52, 0.34);
  col *= (1.0 - 0.3 * (1.0 - smoothstep(0.0, 0.1, x)) * step(0.14, y)) * (0.85 + 0.3 * y) * vLit;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// scene; phone: fewer of them. Returns { update(camera, elapsed), detail (0 to 1, the graphics level's), amount (the
// look's `dust`: 1 as made, 0 none), speck (the look's `speck`: the dust's size, 1 specks of 3 to 6 cm, 0.35 as made:
// Martin, the same afternoon, "if dust could be a lot smaller specks then perhaps it would be good"), leaves (the look's
// `leaves`, 1 as made, under 1 fewer of them; they were made again with the trees, see LEAF_VERT), points }.
// (at, reach: the track's middle and how far round it they are, Rapla's kart track by default; the Audru circuit's
// trial of the richer look gives its own, Martin 14 Dec 2026; mask: the picture of where the trees are, { n pixels,
// m metres } a side, 64 over 384 m for the kart track, more for a lap that reaches further)
export function createRaplaMotes(scene, { phone = false, at = TRACK, reach = 450, mask: MK = { n: MASK_N, m: MASK_M }, spots = 0 } = {}) {
  const MN = MK.n, MM = MK.m, mh = Math.min(300, MM * 0.39);
  const TRACK_AT = at, MASK_AT = at === TRACK ? MASK_BOX : [[at[0] - mh, at[1] - mh], [at[0] + mh, at[1] - mh], [at[0] - mh, at[1] + mh], [at[0] + mh, at[1] + mh], at];
  // (`spots`: a lap over many map squares, looked at every so many metres: whenever more of them are there than at the last picture the trees of those are put in too)
  const LOOK_AT = []; if (spots) for (let a = -MM / 2; a <= MM / 2; a += spots) for (let b = -MM / 2; b <= MM / 2; b += spots) LOOK_AT.push(at[0] + a, at[1] + b);
  let had = 0, wait = 0;
  const more = (world) => { let k = 0; for (let i = 0; i < LOOK_AT.length; i += 2) if (world.ready(LOOK_AT[i], LOOK_AT[i + 1])) k++; const m = k > had; had = k; return m; };
  const n = phone ? 150 : 380, leafN = phone ? 24 : 60;
  let seed = 77;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  const pos = new Float32Array(n * 3), rand = new Float32Array(n);
  for (let i = 0; i < n; i++) { pos[i * 3] = rnd(); pos[i * 3 + 1] = rnd(); pos[i * 3 + 2] = rnd(); rand[i] = rnd(); }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('aRand', new THREE.BufferAttribute(rand, 1));
  const U = { uTime: { value: 0 }, uHalfH: { value: 400 }, uAmount: { value: 1 }, uLeaves: { value: 1 }, uSpeck: { value: 0.35 }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunDirection() }, uBox: { value: new THREE.Vector3(...BOX) }, uTrees: { value: null }, uTreeRect: { value: new THREE.Vector3(TRACK_AT[0] - MM / 2, TRACK_AT[1] - MM / 2, 1 / MM) } };
  const mat = new THREE.ShaderMaterial({ name: 'motes', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false });
  const points = new THREE.Points(geo, mat);
  points.name = 'dust';
  points.frustumCulled = false;          // (they are wherever the camera is)
  points.renderOrder = 3;
  const size = new THREE.Vector2();
  points.onBeforeRender = (renderer) => { const rt = renderer.getRenderTarget(); U.uHalfH.value = (rt ? rt.height : renderer.getDrawingBufferSize(size).y) / 2; };
  haze.inAside(points, false);           // (not in the small looks round the car that its paint mirrors)
  scene.add(points);
  // the leaves: one sheet of two triangles, drawn as many times as there are leaves
  const lg = new THREE.InstancedBufferGeometry();
  lg.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, -0.5, 0.5, 0, 0.5, 0.5, 0], 3));
  lg.setIndex([0, 1, 2, 1, 3, 2]);
  const ls = new Float32Array(leafN * 3), lr = new Float32Array(leafN);
  for (let i = 0; i < leafN; i++) { ls[i * 3] = rnd(); ls[i * 3 + 1] = rnd(); ls[i * 3 + 2] = rnd(); lr[i] = rnd(); }
  lg.setAttribute('aSeed', new THREE.InstancedBufferAttribute(ls, 3));
  lg.setAttribute('aRand', new THREE.InstancedBufferAttribute(lr, 1));
  lg.instanceCount = leafN;
  const leafMat = new THREE.ShaderMaterial({ name: 'leaves', uniforms: U, vertexShader: LEAF_VERT, fragmentShader: LEAF_FRAG, side: THREE.DoubleSide, fog: false });
  const leafMesh = new THREE.Mesh(lg, leafMat);
  leafMesh.name = 'drifting leaves';
  leafMesh.frustumCulled = false;
  haze.inAside(leafMesh, false);
  scene.add(leafMesh);
  // Where the trees are (Martin, the same evening: "make the falling leaves happen only near trees"): a picture of 64
  // pixels over 384 m round the track, a soft spot of 9 m at every tree, made once in the work queue when the track's
  // map squares are there and the leaves are wanted. Until then no leaf shows.
  const mask = new THREE.DataTexture(new Uint8Array(MN * MN), MN, MN, THREE.RedFormat);
  mask.minFilter = mask.magFilter = THREE.LinearFilter;
  mask.needsUpdate = true;
  U.uTrees.value = mask;
  let masked = false, job = null;
  function* treeMask(world) {
    const d = mask.image.data, x0 = U.uTreeRect.value.x, z0 = U.uTreeRect.value.y, px = MM / MN, R = 9 / px;
    const at = [];
    world.treesNear(TRACK_AT[0], TRACK_AT[1], MM * 0.72, (sq, i) => at.push((sq.trees[i * 6] - x0) / px, (sq.trees[i * 6 + 2] - z0) / px));
    for (let t = 0; t < at.length; t += 2) {
      const cx = at[t], cz = at[t + 1];
      for (let j = Math.max(0, Math.floor(cz - R)); j <= Math.min(MN - 1, Math.ceil(cz + R)); j++) for (let i = Math.max(0, Math.floor(cx - R)); i <= Math.min(MN - 1, Math.ceil(cx + R)); i++) {
        const v = 255 * Math.max(0, 1 - Math.hypot(i + 0.5 - cx, j + 0.5 - cz) / R);
        if (v > d[j * MN + i]) d[j * MN + i] = v;
      }
      if (jobs.late()) yield;
    }
    mask.needsUpdate = true;
  }
  let detail = 1, amount = 1, leavesAmount = 1;
  return {
    points, leaves3d: leafMesh,
    get detail() { return detail; },
    set detail(k) { detail = Math.min(1, Math.max(0, k)); geo.setDrawRange(0, Math.round(n * detail)); lg.instanceCount = Math.round(leafN * detail); },
    get amount() { return amount; }, set amount(v) { amount = Math.max(0, v); },
    get leaves() { return leavesAmount; }, set leaves(v) { leavesAmount = Math.max(0, v); },
    get speck() { return U.uSpeck.value; }, set speck(v) { U.uSpeck.value = Math.max(0.05, v); },
    // once a frame: where the camera is and the clock; only round the kart track (fading out from 300 to 450 m off)
    update(camera, elapsed, world) {
      const c = camera.position, off = Math.hypot(c.x - TRACK_AT[0], c.z - TRACK_AT[1]);
      const near = Math.min(1, Math.max(0, (reach - off) / 150));
      points.visible = amount * near > 0.01 && detail > 0;
      leafMesh.visible = leavesAmount * near > 0.01 && detail > 0;
      if (!points.visible && !leafMesh.visible) return;
      if (spots) { if (--wait < 0 && leafMesh.visible && world && !(job && !job.done)) { wait = 90; if (more(world)) job = jobs.add(function* () { yield* treeMask(world); }, 'leaves near trees'); } }
      else if (!masked && leafMesh.visible && world && MASK_AT.every((q) => world.ready(q[0], q[1]))) { masked = true; jobs.add(function* () { yield* treeMask(world); }, 'rapla leaves near trees'); }
      U.uAmount.value = amount * near; U.uLeaves.value = leavesAmount * near; U.uCam.value.copy(c); U.uTime.value = elapsed % 3600;
    },
  };
}
