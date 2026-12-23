// The portal over the highway where a city's map ends and a town further off begins (23 Dec 2026, Martin, of Rõngu at the end of
// Tartu's Valga maantee: "would it be possible to create a "portal" (also visually cool, with some nice portal effect when going in
// and coming out to rõngu) which takes you to just before rõngu on the same highway"). Nobody is moved: the town lies right behind it
// (tools/attach), so the road runs through and other players are seen through it.
//
// A ring of dark plates with neon along their edges stands across the road, its feet in two blocks beside the tarmac. In it hangs a
// thin film of light that turns like water going down a drain, with the road seen through it; streaks of light run along the road into
// it from both sides, sparks spiral in, and its light lies on the tarmac. A car going through throws rings out from where it went,
// the film flares over the whole view as the camera follows it, the streaks rush, and the speed's own streaks (src/look.js) are drawn
// out for a moment (`kick`), with a short sweep of sound. Pink and peach towards the town, cyan and violet on the way back.
//
// Light: everything that glows is one piece of quads with one program, shaped on the card from the clock and the car's place (four
// uniforms a frame); the plates, the tubes and the blocks are plain merged pieces of kinds every page has, the sign one small
// picture. Built in the work queue as the car comes within BUILD.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { still } from '../still.js';
import { keepAlpha, LED_LOOK } from '../fogblack.js';
import { cardOnly } from './cardonly.js';
import { grainy, metreUV } from './grain.js';
import { paintScale } from './paintscale.js';
import { sharpSign } from './neonpill.js';

const R = 9.2, MID = 5.0;                         // the film's radius, its middle over the road: 7.7 m clear to each side at the road
const REACH = 75;                                 // (m) how far along the road the streaks run
const BUILD = 900, SEEN = 440;
const PINK = [1, 0.13, 0.46], CYAN = [0.07, 0.62, 1];          // (linear)

const VERT = /* glsl */ `
  attribute vec4 aC;              // across, up (-1..1, or in radii), a number of its own (0..1), kind: 0 film, 1 glow, 2 streak, 3 spark, 4 on the road
  attribute vec4 aS;
  uniform float uT, uKick, uNear;
  varying vec4 vC;
  varying vec3 vL;                // the light's colour
  varying float vK;
  varying float vFar;
  const vec3 PINK = vec3(1.0, 0.22, 0.6), PEACH = vec3(1.0, 0.55, 0.32), CYAN = vec3(0.16, 0.78, 1.0), VIOLET = vec3(0.45, 0.28, 1.0);
  void main() {
    vC = aC;
    vec3 p = position;
    vec3 eye = (inverse(modelMatrix) * vec4(cameraPosition, 1.0)).xyz;
    float town = step(0.0, -eye.z);                 // (1: seen from the town's side)
    vL = town > 0.5 ? CYAN : PINK;
    vK = 1.0;
    if (aC.w > 1.5 && aC.w < 2.5) {                 // a streak: aS length, width, metres a second, side
      float q = fract(aC.z + uT * aS.z / ${REACH.toFixed(1)});
      float n = ${REACH.toFixed(1)} * (1.0 - q);
      float len = aS.x * (1.0 + 2.0 * uKick);
      vec3 a = vec3(position.xy, n * aS.w), side = normalize(cross(vec3(0.0, 0.0, 1.0), eye - a) + vec3(1e-4, 0.0, 0.0));
      p = a + vec3(0.0, 0.0, aC.y * len * 0.5) + side * aC.x * aS.y * (1.0 + uKick);
      vK = smoothstep(0.0, 0.25, q) * smoothstep(1.0, 0.94, q) * (0.22 + 0.55 * uNear + 1.2 * uKick);
      vL = mix(aS.w < 0.0 ? CYAN : PINK, VIOLET, fract(aC.z * 7.3) * 0.7);
    } else if (aC.w > 2.5 && aC.w < 3.5) {          // a spark: aS its size, its angle, turns a second, side
      float q = fract(aC.z + uT * aS.z), r = ${R.toFixed(1)} * mix(1.35, 0.12, q * q), g = aS.y + q * 5.5;
      vec3 c = vec3(cos(g) * r, ${MID.toFixed(1)} + sin(g) * r, aS.w * (1.0 - q) * 7.0);
      vec3 to = normalize(eye - c), rt = normalize(vec3(to.z, 0.0, -to.x) + vec3(1e-4, 0.0, 0.0)), up = cross(to, rt);
      p = c + (rt * aC.x + up * aC.y) * aS.x * (1.0 + 1.5 * uKick);
      vK = smoothstep(0.0, 0.15, q) * smoothstep(1.0, 0.8, q) * 1.5;
      vL = mix(vL, PEACH, fract(aC.z * 5.1));
    }
    vec4 mv = modelViewMatrix * vec4(p, 1.0);
    vFar = 1.0 - smoothstep(${(SEEN * 0.55).toFixed(1)}, ${(SEEN * 0.95).toFixed(1)}, -mv.z);
    gl_Position = projectionMatrix * mv;
  }`;
const FRAG = /* glsl */ `
  uniform float uT, uKick, uNear, uAge, uLed;
  uniform vec2 uHit;              // where the last car went through, in radii from the film's middle
  varying vec4 vC;
  varying vec3 vL;
  varying float vK;
  varying float vFar;
  float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
  // smooth noise that closes on itself across the turn (n cells round)
  float no(vec2 p, float n) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    float x0 = mod(i.x, n), x1 = mod(i.x + 1.0, n);
    return mix(mix(h2(vec2(x0, i.y)), h2(vec2(x1, i.y)), f.x), mix(h2(vec2(x0, i.y + 1.0)), h2(vec2(x1, i.y + 1.0)), f.x), f.y);
  }
  void main() {
    if (vFar <= 0.0) discard;
    float a = 0.0;
    vec3 c = vL;
    vec2 p = vC.xy;
    float r = length(p);
    if (vC.w < 0.5) {
      if (r > 1.0) discard;
      float g = atan(p.y, p.x) / 6.2831853 + 0.5, l = log(r + 0.09);
      // (the turn: the nearer the middle the further round, and all of it going in)
      float s = g + l * 0.42 + uT * 0.035;
      float w = no(vec2(s * 7.0, l * 2.6 + uT * 0.5), 7.0) * 0.6 + no(vec2(s * 17.0, l * 5.5 + uT * 0.9), 17.0) * 0.4;
      float arm = smoothstep(0.42, 0.9, w), rim = smoothstep(0.72, 1.0, r);
      a = 0.055 + 0.42 * arm * (0.35 + 0.65 * smoothstep(0.1, 0.6, r)) + 0.55 * rim * rim * (0.6 + 0.4 * w);
      c = mix(c, vec3(1.0, 0.86, 0.95), arm * arm * 0.55);
      c = mix(c, vec3(0.5, 0.3, 1.0), (1.0 - r) * 0.55 * (1.0 - arm));
      // rings out from where the car went, for a second and a half
      float d = distance(p, uHit), front = uAge * 1.1;
      float wave = sin((d - front) * 46.0) * exp(-abs(d - front) * 7.0) * exp(-uAge * 2.2);
      a += max(0.0, wave) * 0.9 + uKick * uKick * (0.16 + 0.34 * w);
    } else if (vC.w < 1.5) {
      float e = r - 1.02;
      a = (e > 0.0 ? exp(-e * 5.5) : exp(e * 16.0)) * (0.30 + 0.25 * uKick) * (1.0 - smoothstep(1.35, 1.75, r));
      a *= 0.85 + 0.15 * sin(uT * 1.7);
    } else if (vC.w < 2.5) {
      a = (1.0 - p.x * p.x) * (1.0 - p.y * p.y) * vK;
    } else if (vC.w < 3.5) {
      a = pow(max(0.0, 1.0 - r), 2.0) * vK;
    } else {
      float x = 1.0 - p.x * p.x, n = abs(p.y);
      a = max(0.0, x) * exp(-n * n * 5.0) * (1.0 - n) * (0.24 + 0.10 * sin(uT * 2.3 + p.y * 9.0) + 0.28 * uKick);
      a += max(0.0, x) * pow(0.5 + 0.5 * sin(n * 26.0 - uT * 5.0), 8.0) * (1.0 - n) * (0.10 * uNear + 0.3 * uKick);
      c = p.y > 0.0 ? vec3(1.0, 0.24, 0.62) : vec3(0.2, 0.7, 0.95);
    }
    gl_FragColor = vec4(c * (a * vFar * uLed), 1.0);
  }`;

function glowGeometry(phone, groundAt) {
  const pos = [], C = [], S = [];
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const quad = (at, kind, num, s, k = 1) => {
    for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { pos.push(...at(i, j)); C.push(i * k, j * k, num, kind); S.push(...s); }
  };
  quad((i, j) => [i * R, MID + j * R, 0], 0, 0, [0, 0, 0, 0]);
  quad((i, j) => [i * R * 1.75, MID + j * R * 1.75, 0], 1, 0, [0, 0, 0, 0], 1.75);
  for (let i = 0; i < (phone ? 44 : 110); i++) {
    // (round the road, over it and beside it, none in a driver's face)
    const g = -0.35 + rnd() * (Math.PI + 0.7), r = R * (0.86 + 0.42 * rnd());
    quad(() => [Math.cos(g) * r, Math.max(0.35, MID + Math.sin(g) * r * 0.95), 0], 2, rnd(), [4 + rnd() * 9, 0.03 + rnd() * 0.05, 14 + rnd() * 16, i % 2 ? 1 : -1]);
  }
  for (let i = 0; i < (phone ? 50 : 130); i++) quad(() => [0, MID, 0], 3, rnd(), [0.07 + rnd() * 0.13, rnd() * 6.283, 0.09 + rnd() * 0.14, i % 2 ? 1 : -1]);
  // its light on the road, laid along the ground
  const nu = 4, nn = 12, U = 7.4, N = 17, at = (i, j) => { const u = (i / nu * 2 - 1) * U, n = (j / nn * 2 - 1) * N; return [u, groundAt(u, n) + 0.045, n]; };
  for (let j = 0; j < nn; j++) for (let i = 0; i < nu; i++) for (const [a, b] of [[0, 0], [0, 1], [1, 1], [0, 0], [1, 1], [1, 0]]) {
    const p = at(i + a, j + b);
    pos.push(...p); C.push(p[0] / U, p[2] / N, 0, 4); S.push(0, 0, 0, 0);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 4));
  g.setAttribute('aS', new THREE.Float32BufferAttribute(S, 4));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, MID, 0), REACH);
  g.boundingBox = new THREE.Box3(new THREE.Vector3(-17, -8, -REACH), new THREE.Vector3(17, 22, REACH));
  g.userData.boxed = true;
  return g;
}

// ---- the ring: pieces bent round it, each a run of cross sections
class Bent {
  constructor() { this.p = []; this.n = []; this.c = []; }
  tri(a, b, c, col) {
    const u = new THREE.Vector3().subVectors(b, a), v = new THREE.Vector3().subVectors(c, a), m = u.cross(v).normalize();
    for (const q of [a, b, c]) { this.p.push(q.x, q.y, q.z); this.n.push(m.x, m.y, m.z); this.c.push(...col); }
  }
  face(a, b, c, d, col) { this.tri(a, b, c, col); this.tri(a, c, d, col); }
  // a closed outline of [radius, n] swept from one angle to the other
  sweep(line, a0, a1, steps, colour, ends = true) {
    const at = (g, [r, n]) => new THREE.Vector3(Math.cos(g) * r, MID + Math.sin(g) * r, n);
    for (let i = 0; i < steps; i++) {
      const g0 = a0 + (a1 - a0) * (i / steps), g1 = a0 + (a1 - a0) * ((i + 1) / steps);
      for (let k = 0; k < line.length; k++) {
        const e = line[k], f = line[(k + 1) % line.length];
        this.face(at(g0, e), at(g0, f), at(g1, f), at(g1, e), colour(k, (g0 + g1) / 2));
      }
    }
    if (ends) for (const [g, turn] of [[a0, 1], [a1, -1]]) for (let k = 1; k + 1 < line.length; k++) {
      const q = [line[0], line[k], line[k + 1]].map((e) => at(g, e));
      if (turn > 0) this.tri(q[0], q[2], q[1], colour(-1, g)); else this.tri(q[0], q[1], q[2], colour(-1, g));
    }
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    return g;
  }
}
const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
const neon = (g, side) => { const k = 0.5 + 0.5 * Math.sin(g + side * 1.2); return mix(PINK, CYAN, k); };

function plates() {
  const B = new Bent(), N = 20, full = (Math.PI * 2) / N;
  const dark = [0.085, 0.066, 0.14], edge = [0.2, 0.16, 0.31];
  // (the hoop that holds them)
  B.sweep([[9.72, -0.42], [10.05, -0.42], [10.05, 0.42], [9.72, 0.42]], -0.78, Math.PI + 0.78, 60, (k) => (k === 3 ? mix(dark, [0.42, 0.16, 0.4], 0.6) : dark), false);
  for (let i = 0; i < N; i++) {
    const g = i * full + full / 2, big = i % 2 === 0, w = full * (big ? 0.92 : 0.74), r1 = big ? 11.9 : 11.2, d = big ? 0.95 : 0.7;
    if (MID + Math.sin(g) * 9.4 < -1.6) continue;          // (under the ground)
    // (an outline with its corners broken, the broken edges paler, as worn steel shows them)
    const line = [[9.62, -d + 0.18], [9.8, -d], [r1 - 0.28, -d], [r1, -d + 0.28], [r1, d - 0.28], [r1 - 0.28, d], [9.8, d], [9.62, d - 0.18]];
    B.sweep(line, g - w / 2, g + w / 2, 4, (k) => (k === 0 || k === 2 || k === 4 || k === 6 ? edge : k === 7 ? mix(dark, [0.3, 0.12, 0.3], 0.5) : dark));
    if (big) for (const s of [-1, 1]) {                       // a raised plate on each face
      const f = (r, n) => [r, s * (d + n)];
      const inset = [f(10.25, 0), f(10.32, 0.07), f(r1 - 0.62, 0.07), f(r1 - 0.55, 0)];
      B.sweep(s > 0 ? inset : inset.slice().reverse(), g - w * 0.34, g + w * 0.34, 3, (k) => (k === 1 ? mix(dark, edge, 0.45) : edge));
    }
  }
  return B.geometry();
}
function tubes() {
  const B = new Bent();
  const round = (r, n, t) => [0, 1, 2, 3, 4, 5].map((k) => [r + Math.cos(k * 1.0472) * t, n - Math.sin(k * 1.0472) * t]);
  // two rings of neon on the ring's inner edge, one to each side, and a short bar on every other plate
  for (const s of [-1, 1]) B.sweep(round(9.5, s * 0.5, 0.075), -0.75, Math.PI + 0.75, 64, (k, g) => neon(g, s), false);
  for (let i = 0; i < 20; i += 2) {
    const g = (i + 0.5) * (Math.PI * 2 / 20);
    if (MID + Math.sin(g) * 9.4 < -1.6) continue;
    for (const s of [-1, 1]) B.sweep(round(11.42, s * 0.99, 0.045), g - 0.1, g + 0.1, 4, () => neon(g, s));
  }
  return B.geometry();
}

// one name a row
function signTexture(names) {
  const k = paintScale(), W = 1024, H = 200, cv = document.createElement('canvas');
  cv.width = Math.round(W * k); cv.height = Math.round(H * 2 * k);
  const c = cv.getContext('2d');
  c.scale(k, k);
  c.textAlign = 'center'; c.textBaseline = 'middle'; c.lineJoin = 'round';
  names.forEach((name, i) => {
    const y = i * H + H / 2, col = i ? '#7fe6ff' : '#ff86c8';
    let size = 150;
    do { c.font = `600 ${size}px Futura, "Century Gothic", "Avenir Next", system-ui, sans-serif`; size -= 6; } while (c.measureText(name).width > W - 120);
    c.save();
    c.shadowColor = col; c.shadowBlur = 30 * k; c.strokeStyle = col; c.lineWidth = 15;
    c.strokeText(name, W / 2, y + 6); c.strokeText(name, W / 2, y + 6);
    c.restore();
    c.fillStyle = i ? '#eefcff' : '#fff0f7'; c.fillText(name, W / 2, y + 6);
  });
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// at: { x, z, yaw } on the road's middle, yaw towards the town (atan2(forward x, -forward z)); names: [the town, the city];
// through(metres a second): said once as the car goes through
export function createPortal(scene, world, { at, names, phone = false, shadows = true, through = null }) {
  const fx = Math.sin(at.yaw), fz = -Math.cos(at.yaw), rx = -fz, rz = fx;
  const uni = { uT: { value: 0 }, uKick: { value: 0 }, uNear: { value: 0 }, uAge: { value: 9 }, uHit: { value: new THREE.Vector2(0, -0.5) }, uLed: LED_LOOK };
  const group = still(new THREE.Group());
  group.name = 'portal';
  let built = false, was = 0, kick = 0, age = 9;

  function* build() {
    const y = world.heightAt(at.x, at.z);
    group.position.set(at.x, y, at.z);
    group.rotation.y = -at.yaw;                              // (local -z: towards the town)
    group.updateMatrixWorld(true);
    const groundAt = (u, n) => world.heightAt(at.x + rx * u - fx * n, at.z + rz * u - fz * n) - y;
    const put = (g, m, within, o = {}) => {
      const it = new THREE.Mesh(g, m);
      it.name = 'portal'; it.userData.within = within; m.userData.pastel = true;        // (its neon as it is, in a city whose places go pastel)
      it.castShadow = !!o.casts; it.receiveShadow = !!o.takes; it.renderOrder = o.order || 0;
      group.add(it);
      return it;
    };
    const steel = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'metal');
    const ring = metreUV(plates(), 'metal');
    yield;
    put(ring, steel, SEEN, { casts: shadows, takes: shadows }); cardOnly(ring);
    const lit = tubes();
    put(lit, new THREE.MeshBasicMaterial({ vertexColors: true }), SEEN); cardOnly(lit);
    yield;
    // the two blocks the ring stands in, down into the ditch
    const feet = [];
    const stone = new THREE.BufferGeometry(), P = [], Nn = [], Cc = [];
    for (const s of [-1, 1]) {
      const u0 = s * 7.75, u1 = s * 12.3, low = Math.min(groundAt(u0, 0), groundAt(u1, 0), groundAt(u1, 2), groundAt(u1, -2)) - 0.6;
      const b = new THREE.BoxGeometry(4.55, 1.35 - low, 4.2).toNonIndexed(), q = b.attributes.position;
      b.translate((u0 + u1) / 2, (1.35 + low) / 2, 0);
      for (let i = 0; i < q.count; i++) {
        const top = q.getY(i) > 1;
        if (top) q.setXYZ(i, (u0 + u1) / 2 + (q.getX(i) - (u0 + u1) / 2) * 0.88, q.getY(i), q.getZ(i) * 0.84);        // (its sides lean in)
        const k = top ? 1 : 0.62;
        Cc.push(0.42 * k, 0.37 * k, 0.5 * k);
      }
      b.computeVertexNormals();
      P.push(...q.array); Nn.push(...b.attributes.normal.array);
      b.dispose();
      feet.push({ x: at.x + rx * ((u0 + u1) / 2), z: at.z + rz * ((u0 + u1) / 2), yaw: Math.atan2(-rz, rx), hx: 2.27, hz: 2.1 });
    }
    stone.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    stone.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3));
    stone.setAttribute('color', new THREE.Float32BufferAttribute(Cc, 3));
    put(metreUV(stone, 'concrete'), grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete'), SEEN, { casts: shadows, takes: shadows });
    world.addSolids(feet);
    yield;
    const glow = glowGeometry(phone, groundAt);
    yield;
    put(glow, keepAlpha(new THREE.ShaderMaterial({ uniforms: uni, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide })), SEEN, { order: 6 });
    // the names over it: the town's towards the city, the city's towards the town
    const mat = sharpSign(new THREE.MeshBasicMaterial({ map: signTexture(names), transparent: true, alphaTest: 0.03, toneMapped: false, side: THREE.FrontSide }));
    yield 'frame';
    const two = new THREE.BufferGeometry(), SW = 16.4, SH = 3.2, sy = MID + 13.9;
    const sp = [], su = [];
    for (const s of [1, -1]) for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) {
      sp.push(i * s * SW / 2, sy + j * SH / 2, s * 0.05);
      su.push(0.5 + i / 2, (s > 0 ? 0.5 : 0) + (0.5 + j / 2) * 0.5);
    }
    two.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
    two.setAttribute('uv', new THREE.Float32BufferAttribute(su, 2));
    put(two, mat, SEEN, { order: 7 });
    scene.add(group);
  }

  return {
    info: () => ({ built, pieces: group.children.length, uni }),
    // 1 as the car goes through, gone within a second: the speed's streaks are drawn out by it (lookFlow in main.js)
    get kick() { return kick; },
    // asked with the places: builds itself as the car comes near
    update(car) {
      if (built || !car) return;
      const dx = car.x - at.x, dz = car.z - at.z;
      if (dx * dx + dz * dz > BUILD * BUILD || !world.ready(at.x, at.z)) return;
      built = true;
      jobs.add(build, 'portal');
    },
    // every frame: the clock, and the car going through
    frame(car, dt) {
      if (!built || !car) return;
      const dx = car.x - at.x, dz = car.z - at.z, d = Math.sqrt(dx * dx + dz * dz);
      if (d > SEEN + 60) { was = 0; kick = 0; return; }
      uni.uT.value = (uni.uT.value + dt * (1 + kick)) % 3600;
      const n = dx * fx + dz * fz, u = dx * rx + dz * rz;      // (how far past it, and to the right)
      if (was * n < 0 && u < R && u > -R && n < 12 && n > -12) {
        kick = 1; age = 0;
        uni.uHit.value.set(u / R, (0.8 - MID) / R);
        through?.(Math.sqrt((car.vx || 0) ** 2 + (car.vz || 0) ** 2));
      }
      if (n > 0.05 || n < -0.05) was = n;
      kick = Math.max(0, kick - dt / 0.9); age = Math.min(9, age + dt);
      uni.uKick.value = kick * kick * (3 - 2 * kick); uni.uAge.value = age;
      uni.uNear.value = Math.max(0, 1 - d / 110);
    },
  };
}
