// The ERM seen from far (Martin, 16 Dec 2026: "irregardless of the far trees setting, show the erm building from
// 1000m. possible?"). The hall (erm.js) builds within 850 m, the map's own wedge of it is hidden, and a page with the
// richer look ends its haze at a few hundred metres (FAR TREES KEPT TO), where the camera stops seeing too. So the
// hall stands in its own far form out to 3 km: its roof, walls, the plates at the east end and the court
// between them, 300 triangles in one piece with the shade of the sun in its colours, nothing painted.
//
// Light: no picture, no second drawing, one small program made with the rest at the start. What lies past the
// camera's reach is drawn nearer along its own line of sight (each point pulled towards the camera, which leaves the
// picture as it is: a thing twice as near and twice as small looks the same), so the camera's far end and the depth
// of everything else stay as they were, and whatever stands nearer still covers it. It takes the haze as the far
// rows of trees do (the same lines as three.js's fog with the place's haze, read at its real depth but no further
// than the haze holds), so it stands as a pale shape in the haze, never cut off. Where the hall itself is built and
// in reach it gives way to it (`cut`: nearer than that it is not drawn), so the two meet in the haze.
// Not in the car's mirror looks, the water's mirror or the sun's shadow.
import * as THREE from 'three';
import { S0, SM, SE, V0, V1, SLOT, ROOF, ermAt } from './ermroof.js';
import { KNIFE, SN, canopy } from './ermfront.js';
import { sunDirection } from './sky.js';
import { DOF } from '../look.js';
import { haze } from '../still.js';

const BASE = 20.5;                 // m over the map's zero: under the ground all round the hall (it lies at 21 to 23)
const STEP = 20;                   // m: the roof and walls in pieces this long, so the depth read along them is right
const MID = ermAt((S0 + SE) / 2, 0);
const CLEAR = 0.5;                 // the most haze over it far off (the place's haze holds its far rows at about 0.75)

const VERT = /* glsl */ `
attribute vec3 color;
uniform vec4 uReach;          // x: pulled nearer from this depth, y: to at most this depth, z: not drawn nearer than this, w: the haze held from this depth
varying vec3 vCol;
varying float vDepth;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  float d = -(viewMatrix * wp).z;
  vDepth = d;
  if (d > uReach.x) {
    // (the depth past x eased to at most y, the point slid along its line from the camera: the same place in the picture)
    float k = (uReach.x + (uReach.y - uReach.x) * (1.0 - exp(-(d - uReach.x) / 1200.0))) / d;
    wp.xyz = cameraPosition + (wp.xyz - cameraPosition) * k;
  }
  vCol = color;
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const FRAG = /* glsl */ `
#define CLEAR ${CLEAR.toFixed(2)}
uniform vec4 uReach;
uniform vec3 uFogCol;
uniform vec2 uFog;            // three.js's fogNear and fogFar as the scene has them (the place's haze keeps figures in their fractions)
uniform vec2 uDof;
varying vec3 vCol;
varying float vDepth;
float hazeAt(float d) {
  float f = smoothstep(uFog.x, uFog.y, d);
#ifdef PLACE_HAZE
  // (as fog_fragment in main.js: the thick part's end and the far rows held)
  float knee = fract(uFog.y), hold = fract(uFog.x);
  if (knee > 0.0) {
    float a = smoothstep(uFog.x, knee * uFog.y, d), b = smoothstep(knee * uFog.y, uFog.y, d);
    f = 0.68 * (1.0 - (1.0 - a) * (1.0 - a)) + 0.32 * b * (1.0 - hold);
  }
#ifdef PLAIN_TONE
  else f = mix(f, min(f, smoothstep(uFog.x, uFog.y, 0.7 * uFog.y)), hold);
#endif
#endif
  return f;
}
void main() {
  if (vDepth < uReach.z) discard;
  // (past where the haze holds, eased over 300 m to at most CLEAR of it: a landmark stands out of the haze a little)
  float f = hazeAt(min(vDepth, uReach.w));
  f = mix(f, min(f, CLEAR), smoothstep(uReach.w, uReach.w + 300.0, vDepth));
  // (and gone into the haze from 1.5 to 3 km: seen from the town round it, not from across the whole city)
  f = max(f, smoothstep(1500.0, 3000.0, vDepth));
  if (f > 0.995) discard;
  gl_FragColor = vec4(mix(vCol, uFogCol, f), 1.0 - uDof.x);
  #include <colorspace_fragment>
}`;

// the shape: quads (four points, s v y each) with their colour
// (funnel: the entrance as it is, ermfront.js; else the plain page's flat front, a dark mouth the hall's whole width)
function shape(funnel) {
  const P = [], C = [], sun = sunDirection(), col = new THREE.Color(), n = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  const pt = (s, v, y) => { const [x, z] = ermAt(s, v); return new THREE.Vector3(x - MID[0], y, z - MID[1]); };
  // (ref: a point (s, v) inside, so the side faces away from it; none: a roof, facing up)
  const quad = (q, hex, lit = 1, ref = null) => {
    const [p0, p1, p2, p3] = q.map(([s, v, y]) => pt(s, v, y));
    n.crossVectors(a.subVectors(p1, p0), b.subVectors(p3, p0)).normalize();
    if (ref) { const r = pt(ref[0], ref[1], p0.y); if (n.dot(a.subVectors(p0, r).add(b.subVectors(p2, p0).multiplyScalar(0.5))) < 0) n.negate(); } else if (n.y < 0) n.negate();
    // (the sun's light on that side and the sky's over all: the hall in the evening as its own materials are lit)
    const k = lit * (0.58 + 0.5 * Math.max(0, n.dot(sun)) + 0.12 * Math.max(0, n.y));
    col.set(hex).multiplyScalar(k);
    for (const p of [p0, p1, p2, p0, p2, p3]) { P.push(p.x, p.y, p.z); C.push(col.r, col.g, col.b); }
  };
  const roof = (s0, s1, v0, v1, hex) => { for (let s = s0; s < s1 - 0.01; s += STEP) { const e = Math.min(s1, s + STEP); quad([[s, v0, ROOF(s)], [s, v1, ROOF(s)], [e, v1, ROOF(e)], [e, v0, ROOF(e)]], hex); } };
  const wall = (s0, s1, v, top, hex, lit, rv) => { for (let s = s0; s < s1 - 0.01; s += STEP) { const e = Math.min(s1, s + STEP); quad([[s, v, BASE], [e, v, BASE], [e, v, top(e)], [s, v, top(s)]], hex, lit, [(s + e) / 2, rv]); } };
  // the roof: the main part, then the two wings beside the court, then the plates down to the runway
  roof(S0, SLOT.s, V0, V1, 0xd2d5d6);
  roof(SLOT.s, SM, V0, SLOT.v0, 0xd2d5d6); roof(SLOT.s, SM, SLOT.v1, V1, 0xd2d5d6);
  const top = (s) => (s <= SM ? ROOF(s) : ROOF(SM) + (BASE + 1 - ROOF(SM)) * (s - SM) / (SE - SM));
  for (const [v0, v1] of [[V0, SLOT.v0], [SLOT.v1, V1]]) quad([[SM, v0, ROOF(SM)], [SM, v1, ROOF(SM)], [SE, v1, BASE + 1], [SE, v0, BASE + 1]], 0xc4c7c8);
  // the long glass walls (pale printed glass) and the court's sides, the plates' concrete sides
  const pale = funnel ? 0xb7c5c4 : 0xd9e1e3;
  wall(funnel ? SN : S0, SM, V0, ROOF, pale, 0.9, 0); wall(S0, SM, V1, ROOF, pale, 0.9, 0);
  wall(SM, SE, V0, top, 0xcfcfc9, 0.9, -25); wall(SM, SE, V1, top, 0xcfcfc9, 0.9, 25);
  wall(SLOT.s, SE, SLOT.v0, top, 0xcfcfc9, 0.8, -25); wall(SLOT.s, SE, SLOT.v1, top, 0xcfcfc9, 0.8, 25);
  quad([[SLOT.s, SLOT.v0, BASE], [SLOT.s, SLOT.v1, BASE], [SLOT.s, SLOT.v1, ROOF(SLOT.s)], [SLOT.s, SLOT.v0, ROOF(SLOT.s)]], pale, 0.8, [SLOT.s - 20, 0]);
  if (funnel) {
    // the west end: the north wall's wedge over the open side, the funnel's two walls and the doors, the dark ceiling over them
    const A = [SN, V0], B = [-119.6, -2.5], D = [-118.6, 8], E = [-168.4, V1], line = (a, b, hex, lit, ref) => { for (let i = 0; i < 3; i++) { const p = [0, 1].map((k) => { const f = (i + k) / 3, s = a[0] + (b[0] - a[0]) * f; return [s, a[1] + (b[1] - a[1]) * f]; }); quad([[...p[0], BASE], [...p[1], BASE], [...p[1], canopy(p[1][0])], [...p[0], canopy(p[0][0])]], hex, lit, ref); } };
    quad([[KNIFE, V0, canopy(KNIFE)], [SN, V0, canopy(SN)], [SN, V0, ROOF(SN)], [KNIFE, V0, ROOF(KNIFE)]], pale, 0.9, [SN, 0]);
    line(A, B, pale, 0.62, [-110, -30]); line(D, E, pale, 0.66, [-110, 30]); line(B, D, 0xb59a74, 0.8, [-100, 0]);
    for (const q of [[[S0, V0], A, B, [S0, 0]], [[S0, 0], B, D, [S0, V1]], [[S0, V1], D, E, E]]) quad(q.map(([s, v]) => [s, v, canopy(s)]), 0x3b3431, 0.8);
  } else {
    // the west end: the roof's edge over the dark canopy and its ceiling
    quad([[S0, V0, ROOF(S0) - 1.4], [S0, V1, ROOF(S0) - 1.4], [S0, V1, ROOF(S0)], [S0, V0, ROOF(S0)]], 0xd6dadb, 1, [S0 + 40, 0]);
    quad([[S0, V0, BASE], [S0, V1, BASE], [S0, V1, ROOF(S0) - 1.4], [S0, V0, ROOF(S0) - 1.4]], 0x4a4540, 0.8, [S0 + 40, 0]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3));
  return g;
}

// scene: where it stands; fog: scene.fog; placeHaze: the page has a place's haze (main.js HAZE), plainTone: its PLAIN_TONE;
// cut(camera): how near the hall itself is drawn (m along the view, 0 while it is not built)
export function createErmFar(scene, { placeHaze = false, plainTone = true, funnel = false, cut = () => 0 } = {}) {
  const defines = {};
  if (placeHaze) defines.PLACE_HAZE = '';
  if (placeHaze && plainTone) defines.PLAIN_TONE = '';
  const u = { uReach: { value: new THREE.Vector4() }, uFogCol: { value: new THREE.Color() }, uFog: { value: new THREE.Vector2() }, uDof: { value: DOF } };
  const mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: u, defines, side: THREE.DoubleSide, fog: false });
  const mesh = new THREE.Mesh(shape(funnel), mat);
  mesh.name = 'erm-far';
  mesh.position.set(MID[0], 0, MID[1]);
  mesh.frustumCulled = false;            // (its bounds lie past the camera's far end: drawn nearer, see the top)
  mesh.matrixAutoUpdate = false; mesh.updateMatrix();
  mesh.castShadow = mesh.receiveShadow = false;
  // (always in the scene, so its one small program is made with the rest when the page starts: a piece of 300
  // triangles, cheaper than a program made the moment the car first comes within reach)
  mesh.onBeforeRender = (r, sc, camera) => {
    const fog = sc.fog, far = camera.far;
    if (fog) { u.uFogCol.value.copy(fog.color); u.uFog.value.set(fog.near, fog.far); } else u.uFog.value.set(1e6, 1e7);
    const fogEnd = fog ? Math.floor(fog.far) : Infinity;
    const c = cut(camera);
    // (the hall is drawn to the camera's end or the haze's, whichever is nearer: the far form from just before that)
    const k = c > 0 ? Math.min(c, far * 0.9, fogEnd * 0.92) : 0;
    u.uReach.value.set(k > 0 ? k : far * 0.85, far * 0.97, k, placeHaze ? fogEnd * 0.92 : Math.min(fogEnd * 0.7, 1000));
  };
  haze.inAside(mesh, false);
  scene.add(mesh);
  return { mesh };
}
