// The gate at Biķernieki's start (Martin, 1 Jan 2027: "new spawn spot for bikernieki ... driving straight on just gives a nice lead in to the timed lap. fit also 3 portals", "The one gate look is smart
// ... I would like the gates to be more near ... left be speedway and right be Rx", "keep the speed you are driving through the portal in the next spawn? Old town van start from standstill", and of
// four places for the Old Town "#2"): 16 m ahead of a car put on the circuit's start, across the road from wall to wall. Its left part leads to the speedway, its right one to the rallycross, the
// middle is the circuit. In the grass on the right before it lies a bay of light: who stops in it is taken to the Old Town. All of it is light: nothing there is met by a car.
//
// For whoever drives a timed lap it is not there, nor for LATE_S after one (a lap called off must not throw the car through a portal). Cost: four pieces (dark frame, tubes, films, pills), one program
// more, one picture for the four pills; drawn within SEEN m, built in the queue as the car comes within BUILD m. What a portal does is main.js's (gateGo).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { keepAlpha } from '../../fogblack.js';
import { cardOnly } from '../cardonly.js';
import { paintScale } from '../paintscale.js';
import { paintPill, sharpSign } from '../neonpill.js';
import LAP from '../../race/bikernieki.json';
import { BIKRX_RX } from '../../race/bikrxrules.js';
import { SPEED_RX } from '../../race/speedwayrules.js';

const GATE = 3160, BAY = 3152.5;                  // metres along the lap: the gate, the bay's middle (the start: 3144)
const LEFT = -9.0, RIGHT = 7.55, MID = 2.55;      // metres to the right of the road's middle: the gate's two ends, and half the circuit's own opening
const HIGH = 4.1;                                 // under the beam (a bus is 3.3)
const BAY_Q = 6.1, BAY_W = 3, BAY_L = 7;          // the bay: its middle, its width, its length
const SEEN = 320, BUILD = 700, LATE_S = 12;
const STOP = 1.5, STOP_S = 0.7;                   // (m/s, s) a car has stopped in the bay
const COL = { speed: '#ffc24d', rx: '#ff4fc3', city: '#45e6ff', lap: '#ffffff' };
const PILLS = [['speed', 'SPEEDWAY', 'HOTLAP', -0.5, 'R'], ['rx', 'RALLYCROSS', 'HOTLAP', 0.5, 'L'], ['city', 'OLD TOWN', 'STOP HERE', Math.PI, 'L'], ['lap', 'CIRCUIT', 'HOTLAP', 0, 'L']];
const PW = 1180, PH = 256;

// where the two tracks' portals come out: on the straight before the last bends to each line, as the speed is kept (the speedway 120 m before its H spot, the rallycross 139)
const out = ({ P }, i) => { const a = P[i], b = P[i + 8]; return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }; };
export const GATE_OUT = { speed: () => out(SPEED_RX, 212), rx: () => out(BIKRX_RX, 990) };

// a place on the lap: its middle, the way along and, to the right of it, q
const P = LAP.pts, N = P.length;
function at(m) {
  const f = m / 2, i = Math.floor(f) % N, k = f - Math.floor(f), a = P[i], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l;
  return { x: a[0] + (b[0] - a[0]) * k, z: a[1] + (b[1] - a[1]) * k, tx, tz };
}

const VERT = /* glsl */ `
  attribute vec2 aV; attribute vec3 aC; attribute vec2 aK;      // where on its sheet (-1..1), its light, its kind (0 a curtain, 1 on the ground, 2 the bay's) and strength
  varying vec2 v; varying vec3 vC; varying vec3 vK;
  void main() {
    v = aV; vC = aC;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vK = vec3(aK, 1.0 - smoothstep(${(SEEN * 0.6).toFixed(1)}, ${(SEEN * 0.95).toFixed(1)}, -mv.z));
    gl_Position = projectionMatrix * mv;
  }`;
const FRAG = /* glsl */ `
  uniform float uT, uIn;
  varying vec2 v; varying vec3 vC; varying vec3 vK;
  float h(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
  float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + 1.0), f.x), f.y); }
  void main() {
    float a; vec3 c = vC;
    if (vK.x < 0.5) {                                 // a curtain: light running up it
      vec2 q = v * 0.5 + 0.5;
      float w = n(vec2(q.x * 9.0 + uT * 0.2, q.y * 1.2 - uT * 0.9)) * 0.6 + n(vec2(q.x * 31.0, q.y * 2.5 - uT * 1.6)) * 0.4;
      a = 0.14 + 0.7 * smoothstep(0.35, 0.9, w) * (1.0 - 0.35 * q.y) + 0.8 * max(smoothstep(0.86, 1.0, abs(v.x)), smoothstep(0.88, 1.0, v.y));
      c = mix(c, vec3(1.0), smoothstep(0.7, 1.0, w) * 0.5);
    } else if (vK.x < 1.5) a = (1.0 - v.x * v.x) * (1.0 - v.y * v.y);      // light lying on the road
    else {                                            // the bay: waves towards its middle, full as the car stands in it
      float r = max(abs(v.x), abs(v.y)), w = pow(0.5 + 0.5 * sin(r * 11.0 + uT * 3.0), 6.0);
      a = 0.16 + 0.45 * w * (1.0 - r * 0.5) + 0.7 * smoothstep(0.88, 0.97, r) + uIn * 0.7;
    }
    gl_FragColor = vec4(c * a * vK.y * vK.z, 1.0);
    #include <colorspace_fragment>
  }`;

// flat-coloured triangles gathered into one piece
class Gather {
  constructor() { this.p = []; this.n = []; this.c = []; }
  quad(a, b, c, d, col) {
    const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], m = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...m) || 1;
    for (const q of [a, b, c, a, c, d]) { this.p.push(...q); this.n.push(m[0] / l, m[1] / l, m[2] / l); this.c.push(col.r, col.g, col.b); }
  }
  // a bar of six (or four) sides from a to b, r thick
  bar(a, b, r, col, sides = 6) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A).normalize(), u = new THREE.Vector3(0, 1, 0);
    if (Math.abs(d.y) > 0.9) u.set(1, 0, 0);
    u.cross(d).normalize(); const w = d.clone().cross(u), at = (Q, k) => { const g = ((k + 0.5) / sides) * Math.PI * 2; return Q.clone().addScaledVector(u, Math.cos(g) * r).addScaledVector(w, Math.sin(g) * r).toArray(); };
    for (let k = 0; k < sides; k++) this.quad(at(A, k), at(A, k + 1), at(B, k + 1), at(B, k), col);
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    return g;
  }
}
const light = (k) => new THREE.Color(COL[k]).lerp(new THREE.Color('#fff'), 0.25);

// off(): is it not there just now (a timed lap, a race, somebody watched); go(which, metres a second): through a portal, or stopped in the bay ('city')
export function createBikGate(scene, world, { off, go, phone = false }) {
  const g = at(GATE), b = at(BAY), uni = { uT: { value: 0 }, uIn: { value: 0 } };
  const group = still(new THREE.Group());
  group.name = 'bikernieki gate';
  let built = false, done = false, was = null, late = 0, stood = 0;
  const near = (x, z, r) => (x - g.x) ** 2 + (z - g.z) ** 2 < r * r;
  // metres past a frame's line and to the right of its middle
  const along = (F, x, z) => (x - F.x) * F.tx + (z - F.z) * F.tz, across = (F, x, z) => -(x - F.x) * F.tz + (z - F.z) * F.tx;

  function* build() {
    const y0 = world.heightAt(g.x, g.z);
    group.position.set(g.x, y0, g.z);
    // (a point f metres past a frame, q to its right, up over the ground there; level: up over the gate's own middle)
    const pt = (F, f, q, up) => { const x = F.x + F.tx * f - F.tz * q, z = F.z + F.tz * f + F.tx * q; return [x - g.x, world.heightAt(x, z) - y0 + up, z - g.z]; };
    const level = (f, q, y) => [g.tx * f - g.tz * q, y, g.tz * f + g.tx * q];
    const put = (geo, mat, order = 0) => {
      const it = new THREE.Mesh(geo, mat);
      it.name = 'bikernieki gate'; it.userData.within = SEEN; it.userData.noOcc = true; mat.userData.pastel = true; it.renderOrder = order;
      group.add(it); cardOnly(geo);
      return it;
    };
    // the dark frame: two posts at the walls, the beam over the road
    const D = new Gather(), dark = new THREE.Color('#241a3d'), pale = new THREE.Color('#3a2b5c');
    const box = (q0, q1, lo, hi, d) => {
      const A = (f, q, y) => level(f, q, y), c = [[-d, q0], [-d, q1], [d, q1], [d, q0]];
      for (let k = 0; k < 4; k++) { const [f, q] = c[k], [e, r] = c[(k + 1) % 4]; D.quad(A(f, q, lo), A(f, q, hi), A(e, r, hi), A(e, r, lo), dark); }
      D.quad(A(-d, q0, hi), A(d, q0, hi), A(d, q1, hi), A(-d, q1, hi), pale); D.quad(A(-d, q0, lo), A(-d, q1, lo), A(d, q1, lo), A(d, q0, lo), dark);
    };
    for (const q of [LEFT, RIGHT]) box(q - 0.16, q + 0.16, pt(g, 0, q, 0)[1] - 0.3, HIGH + 0.5, 0.3);
    box(LEFT - 0.16, RIGHT + 0.16, HIGH + 0.08, HIGH + 0.5, 0.3);
    put(D.geometry(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    yield;
    // the tubes round each part, and the bay's edge
    const T = new Gather(), parts = [['speed', LEFT + 0.2, -MID], ['rx', MID, RIGHT - 0.2]];
    for (const [k, q0, q1] of parts) {
      const c = light(k);
      for (const q of [q0, q1]) T.bar(pt(g, -0.05, q, 0), level(-0.05, q, HIGH), 0.065, c);
      T.bar(level(-0.36, q0, HIGH + 0.1), level(-0.36, q1, HIGH + 0.1), 0.065, c);
      T.bar(pt(g, -0.05, q0, 0.05), pt(g, -0.05, q1, 0.05), 0.05, c, 4);
    }
    T.bar(level(-0.36, -MID, HIGH + 0.1), level(-0.36, MID, HIGH + 0.1), 0.05, light('lap'));
    const w = BAY_W / 2, l = BAY_L / 2, edge = [];
    for (const [f0, q0, f1, q1] of [[-l, -w, l, -w], [l, -w, l, w], [l, w, -l, w], [-l, w, -l, -w]]) for (let k = 0; k < 4; k++) edge.push([f0 + (f1 - f0) * k / 4, q0 + (q1 - q0) * k / 4]);
    edge.forEach((e, k) => { const n = edge[(k + 1) % edge.length]; T.bar(pt(b, e[0], BAY_Q + e[1], 0.1), pt(b, n[0], BAY_Q + n[1], 0.1), 0.055, light('city')); });
    put(T.geometry(), new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }));
    yield;
    // the films: a curtain in each portal, their light on the road, the bay and the low glow round it
    const pos = [], V = [], C = [], K = [];
    const sheet = (fn, k, kind, a, nu = 1, nv = 1) => {
      const c = new THREE.Color(COL[k]);
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) for (const [s, t] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) {
        const u = ((i + s) / nu) * 2 - 1, v = ((j + t) / nv) * 2 - 1;
        pos.push(...fn(u, v)); V.push(u, v); C.push(c.r, c.g, c.b); K.push(kind, a);
      }
    };
    for (const [k, q0, q1] of parts) {
      const m = (q0 + q1) / 2, h = (q1 - q0) / 2;
      sheet((u, v) => (v < 0 ? pt(g, 0, m + u * h, 0.05) : level(0, m + u * h, HIGH)), k, 0, 1, 4);
      sheet((u, v) => pt(g, -2.6 + v * 3.2, m + u * (h + 0.5), 0.06), k, 1, 0.3, 4, 4);
    }
    sheet((u, v) => pt(b, v * l, BAY_Q + u * w, 0.08), 'city', 2, 0.85, 3, 5);
    for (const [f, q] of [[l, 0], [0, -w], [0, w]]) sheet((u, v) => pt(b, f || (q ? u * l : 0), BAY_Q + (q || u * w), v < 0 ? 0.1 : 1.1), 'city', 0, 0.22, 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aV', new THREE.Float32BufferAttribute(V, 2));
    geo.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); geo.setAttribute('aK', new THREE.Float32BufferAttribute(K, 2));
    put(geo, keepAlpha(new THREE.ShaderMaterial({ uniforms: uni, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 })), 6);
    yield 'frame';
    // the names
    const s = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(PW * s); cv.height = Math.round(PH * PILLS.length * s);
    const ctx = cv.getContext('2d'); ctx.scale(s, s);
    PILLS.forEach(([k, name, sub, turn, sun], i) => paintPill(ctx, i * PH, PW, COL[k], name, turn, sun, sub));
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    jobs.upload?.(tex);
    yield;
    const sp = [], uv = [], st = at(3144);
    const pill = (i, c, wide) => {                     // (square on to a car at the start)
      const dx = st.x - g.x - c[0], dz = st.z - g.z - c[2], d = Math.hypot(dx, dz), rx = dz / d, rz = -dx / d, W = wide / 2, H = W * PH / PW;
      for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { sp.push(c[0] + rx * u * W, c[1] + v * H, c[2] + rz * u * W); uv.push(0.5 + u / 2, 1 - (i + 0.5 - v / 2) / PILLS.length); }
    };
    // (over the beam; on a phone the lap's clock lies there, so they hang in the openings)
    const up = phone ? HIGH - 0.6 : HIGH + 1.05, side = phone ? HIGH - 1.2 : up, wide = phone ? 4.3 : 4.9;
    pill(0, level(-0.5, phone ? -5.8 : -6.1, side), wide); pill(1, level(-0.5, phone ? 4.9 : 5.6, side), wide); pill(3, level(-0.5, phone ? 0 : -0.2, up), phone ? 3.9 : 4.6);
    pill(2, pt(b, l, BAY_Q, 1.75), 3.3);
    const names = new THREE.BufferGeometry();
    names.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); names.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    put(names, sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.03, toneMapped: false, fog: false })), 9);
    scene.add(group);
    done = true;
  }

  return {
    info: () => ({ built, done, shown: group.visible, stood, pieces: group.children.length }),
    // the car was put somewhere: no lap's leftover keeps it away
    placed() { late = 0; was = null; stood = 0; },
    update(car) {
      if (built || !car || !near(car.x, car.z, BUILD) || !world.ready(g.x, g.z)) return;
      built = true;
      jobs.add(build, 'bikernieki gate', () => world.ready(g.x, g.z));
    },
    // every frame: round what the picture is drawn, our own car while it is driven (else null)
    frame(round, car, dt) {
      if (!done) return;
      late = off() ? LATE_S : Math.max(0, late - dt);
      const here = late <= 0;
      if (group.visible !== here) group.visible = here;
      if (!here || !round || !near(round.x, round.z, SEEN)) { was = null; stood = 0; return; }
      uni.uT.value = (uni.uT.value + dt) % 600;
      if (!car || car.airborne) { was = null; return; }
      const f = along(g, car.x, car.z), q = across(g, car.x, car.z), v = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
      const through = was !== null && was < 0 && f >= 0 && f < 12;
      was = f;
      if (through && q > LEFT - 0.5 && q < RIGHT + 0.5 && Math.abs(q) > MID) { was = null; go(q < 0 ? 'speed' : 'rx', v); return; }
      // stopped with its middle or its nose in the bay
      const nx = car.x + Math.sin(car.yaw) * car.halfLen * 0.8, nz = car.z - Math.cos(car.yaw) * car.halfLen * 0.8;
      const inBay = (x, z) => Math.abs(along(b, x, z)) < BAY_L / 2 && Math.abs(across(b, x, z) - BAY_Q) < BAY_W / 2;
      const inside = inBay(car.x, car.z) || inBay(nx, nz);
      stood = inside && v < STOP ? stood + dt : 0;
      uni.uIn.value += ((inside ? 0.35 + 0.65 * Math.min(1, stood / STOP_S) : 0) - uni.uIn.value) * Math.min(1, dt * 8);
      if (stood > STOP_S) { stood = 0; go('city', 0); }
    },
  };
}
