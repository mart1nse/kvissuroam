// The gate at Biķernieki's start (Martin, 1 Jan 2027: "new spawn spot for bikernieki ... driving straight on just gives a nice lead in to the timed lap. fit also 3 portals", "The one gate look is smart
// ... I would like the gates to be more near ... left be speedway and right be Rx", "keep the speed you are driving through the portal in the next spawn? Old town van start from standstill", and of
// the Old Town's place, after a bay to stop in, "lets chnage the old town one to the gate ... so you can just drive thourgh it"; 2 Jan: "new riga spawn point. move the portal here too. make the portals just a touch less
// birgt"): 15 m ahead of a car put on the circuit's start, across the road and the grass beside it. Its left part leads to the speedway, its right one to the rallycross, the middle is the circuit. A portal of its own on the grass at the right, this side of the gate, leads to the Old Town. All
// of it is light: nothing there is met by a car.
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

export const GATE = 2966;                         // metres along the lap
const LEFT = -9.0, RIGHT = 9.0, MID = 2.55;      // metres to the right of the road's middle: the gate's two ends, and half the circuit's own opening
const HIGH = 4.1;                                 // under the beam (a bus is 3.3)
const CITY = [[2958.0, 11.0], [2962.7, 7.7]], CITY_H = 3;   // the Old Town's: its near post, its far one (metres along, to the right), its height
const SEEN = 320, BUILD = 700, LATE_S = 12;
const DIM = 0.8;                                  // how bright its light is (1 on its first day; "just a touch less birgt")
const COL = { speed: '#3f7bff', rx: '#ff4fc3', city: '#45e6ff', lap: '#ffffff' };
const PILLS = [['speed', 'SPEEDWAY', 'HOTLAP', -0.5, 'R'], ['rx', 'RALLYCROSS', 'HOTLAP', 0.5, 'L'], ['city', 'OLD TOWN', 'BLACKHEADS', 0.9, 'L'], ['lap', 'CIRCUIT', 'HOTLAP', 0, 'L']];
const PW = 1180, PH = 256;
// where a car is put for the circuit, H and its button too: where Martin's car stood in his picture ("new riga spawn point", 2 Jan 2027; worked out from the road's edges and the dial map in it, to some
// 20 cm): lap metre 2952, its left wheels on the edge of the road, turned 14 degrees to the right of it, before the last two bends
export const BIK_START = { x: 7783.4, z: -2090.5, yaw: 2.4086 };

// where the two tracks' portals come out: on the straight before the last bends to each line, as the speed is kept (the speedway 120 m before its H spot, the rallycross 139)
const out = ({ P }, i) => { const a = P[i], b = P[i + 8]; return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }; };
export const GATE_OUT = { speed: () => out(SPEED_RX, 212), rx: () => out(BIKRX_RX, 1020) };

// a place on the lap: its middle, the way along and, to the right of it, q
const P = LAP.pts, N = P.length;
function at(m) {
  const f = m / 2, i = Math.floor(f) % N, k = f - Math.floor(f), a = P[i], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]), tx = (b[0] - a[0]) / l, tz = (b[1] - a[1]) / l;
  return { x: a[0] + (b[0] - a[0]) * k, z: a[1] + (b[1] - a[1]) * k, tx, tz };
}

const VERT = /* glsl */ `
  attribute vec2 aV; attribute vec3 aC; attribute vec2 aK;      // where on its sheet (-1..1), its light, its kind (0 a curtain, 1 on the ground) and strength
  varying vec2 v; varying vec3 vC; varying vec3 vK;
  void main() {
    v = aV; vC = aC;
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    vK = vec3(aK, 1.0 - smoothstep(${(SEEN * 0.6).toFixed(1)}, ${(SEEN * 0.95).toFixed(1)}, -mv.z));
    gl_Position = projectionMatrix * mv;
  }`;
const FRAG = /* glsl */ `
  uniform float uT;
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
    } else a = (1.0 - v.x * v.x) * (1.0 - v.y * v.y);      // light lying on the road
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
const light = (k) => new THREE.Color(COL[k]).lerp(new THREE.Color('#fff'), 0.25).multiplyScalar(DIM);

// off(): is it not there just now (a timed lap, a race, somebody watched); go(which, metres a second): through a portal ('speed', 'rx', 'city')
export function createBikGate(scene, world, { off, go, phone = false }) {
  const g = at(GATE), uni = { uT: { value: 0 } };
  // the Old Town's portal as a frame of its own: its middle, the way through it, half its width
  const [A, B] = CITY.map(([m, q]) => { const a = at(m); return [a.x - a.tz * q, a.z + a.tx * q]; }), cl = Math.hypot(A[0] - B[0], A[1] - B[1]), half = cl / 2;
  const c = { x: (A[0] + B[0]) / 2, z: (A[1] + B[1]) / 2, tx: (A[1] - B[1]) / cl, tz: (B[0] - A[0]) / cl };
  const group = still(new THREE.Group());
  group.name = 'bikernieki gate';
  let built = false, done = false, was = null, wasC = null, late = 0;
  const near = (x, z, r) => (x - g.x) ** 2 + (z - g.z) ** 2 < r * r;
  // metres past a frame's line and to the right of its middle
  const along = (F, x, z) => (x - F.x) * F.tx + (z - F.z) * F.tz, across = (F, x, z) => -(x - F.x) * F.tz + (z - F.z) * F.tx;

  function* build() {
    const y0 = world.heightAt(g.x, g.z);
    group.position.set(g.x, y0, g.z);
    // (a point f metres past a frame, q to its right, up over the ground there; level: up over the gate's own middle)
    const pt = (F, f, q, up) => { const x = F.x + F.tx * f - F.tz * q, z = F.z + F.tz * f + F.tx * q; return [x - g.x, world.heightAt(x, z) - y0 + up, z - g.z]; };
    const level = (f, q, y) => [g.tx * f - g.tz * q, y, g.tz * f + g.tx * q], cy = world.heightAt(c.x, c.z) - y0;
    const levelC = (f, q, y) => [c.x - g.x + c.tx * f - c.tz * q, cy + y, c.z - g.z + c.tz * f + c.tx * q];
    const put = (geo, mat, order = 0) => {
      const it = new THREE.Mesh(geo, mat);
      it.name = 'bikernieki gate'; it.userData.within = SEEN; it.userData.noOcc = true; mat.userData.pastel = true; it.renderOrder = order;
      group.add(it); cardOnly(geo);
      return it;
    };
    // the dark frame: two posts at the walls, the beam over the road
    const D = new Gather(), dark = new THREE.Color('#241a3d'), pale = new THREE.Color('#3a2b5c');
    const box = (q0, q1, lo, hi, d) => {
      const A = level, c = [[-d, q0], [-d, q1], [d, q1], [d, q0]];
      for (let k = 0; k < 4; k++) { const [f, q] = c[k], [e, r] = c[(k + 1) % 4]; D.quad(A(f, q, lo), A(f, q, hi), A(e, r, hi), A(e, r, lo), dark); }
      D.quad(A(-d, q0, hi), A(d, q0, hi), A(d, q1, hi), A(-d, q1, hi), pale); D.quad(A(-d, q0, lo), A(-d, q1, lo), A(d, q1, lo), A(d, q0, lo), dark);
    };
    for (const q of [LEFT, RIGHT]) box(q - 0.16, q + 0.16, pt(g, 0, q, 0)[1] - 0.3, HIGH + 0.5, 0.3);
    box(LEFT - 0.16, RIGHT + 0.16, HIGH + 0.08, HIGH + 0.5, 0.3);
    put(D.geometry(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    yield;
    // the tubes round each part
    // (its light, where from and to, how high, its frame, how far before it its upper tube lies: before the beam)
    const T = new Gather(), parts = [['speed', LEFT + 0.2, -MID, HIGH, g, level, -0.36], ['rx', MID, RIGHT - 0.2, HIGH, g, level, -0.36], ['city', -half, half, CITY_H, c, levelC, 0]];
    for (const [k, q0, q1, top, F, up, f] of parts) {
      const col = light(k), e = f ? 0.1 : 0;
      for (const q of [q0, q1]) T.bar(pt(F, -0.05, q, 0), up(-0.05, q, top), 0.065, col);
      T.bar(up(f, q0, top + e), up(f, q1, top + e), 0.065, col);
      T.bar(pt(F, -0.05, q0, 0.05), pt(F, -0.05, q1, 0.05), 0.05, col, 4);
    }
    T.bar(level(-0.36, -MID, HIGH + 0.1), level(-0.36, MID, HIGH + 0.1), 0.05, light('lap'));
    put(T.geometry(), new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }));
    yield;
    // the films: a curtain in each portal, their light on the road
    const pos = [], V = [], C = [], K = [];
    const sheet = (fn, k, kind, a, nu = 1, nv = 1) => {
      const c = new THREE.Color(COL[k]);
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) for (const [s, t] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) {
        const u = ((i + s) / nu) * 2 - 1, v = ((j + t) / nv) * 2 - 1;
        pos.push(...fn(u, v)); V.push(u, v); C.push(c.r, c.g, c.b); K.push(kind, a * DIM);
      }
    };
    for (const [k, q0, q1, top, F, up] of parts) {
      const m = (q0 + q1) / 2, h = (q1 - q0) / 2;
      sheet((u, v) => (v < 0 ? pt(F, 0, m + u * h, 0.05) : up(0, m + u * h, top)), k, 0, 1, 4);
      sheet((u, v) => pt(F, -2.6 + v * 3.2, m + u * (h + 0.5), 0.06), k, 1, 0.3, 4, 4);
    }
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
    const sp = [], uv = [], st = BIK_START;
    const pill = (i, c, wide) => {                     // (square on to a car at the start)
      const dx = st.x - g.x - c[0], dz = st.z - g.z - c[2], d = Math.hypot(dx, dz), rx = dz / d, rz = -dx / d, W = wide / 2, H = W * PH / PW;
      for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { sp.push(c[0] + rx * u * W, c[1] + v * H, c[2] + rz * u * W); uv.push(0.5 + u / 2, 1 - (i + 0.5 - v / 2) / PILLS.length); }
    };
    // (over the beam; on a phone the lap's clock lies there, so they hang in the openings)
    const up = phone ? HIGH - 0.6 : HIGH + 1.05, side = phone ? HIGH - 1.2 : up, wide = phone ? 4.3 : 4.9;
    pill(0, level(-0.5, phone ? -5.8 : -6.1, side), wide); pill(1, level(-0.5, phone ? 4.9 : 5.6, side), wide); pill(3, level(-0.5, phone ? 0 : -0.2, up), phone ? 3.9 : 4.6);
    pill(2, levelC(-0.1, 0, phone ? CITY_H - 0.6 : CITY_H + 0.65), phone ? 3.1 : 3.9);
    const names = new THREE.BufferGeometry();
    names.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); names.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    put(names, sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.03, toneMapped: false, fog: false })), 9);
    scene.add(group);
    done = true;
  }

  return {
    info: () => ({ built, done, shown: group.visible, pieces: group.children.length }),
    // the car was put somewhere: no lap's leftover keeps it away
    placed() { late = 0; was = wasC = null; },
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
      if (!here || !round || !near(round.x, round.z, SEEN)) { was = wasC = null; return; }
      uni.uT.value = (uni.uT.value + dt) % 600;
      if (!car || car.airborne) { was = wasC = null; return; }
      const f = along(g, car.x, car.z), q = across(g, car.x, car.z), v = Math.sqrt(car.vx * car.vx + car.vy * car.vy);
      const through = was !== null && was < 0 && f >= 0 && f < 12;
      was = f;
      if (through && q > LEFT - 0.5 && q < RIGHT + 0.5 && Math.abs(q) > MID) { was = null; go(q < 0 ? 'speed' : 'rx', v); return; }
      // (the Old Town's by the car's nose: the wall behind it stops a car before its middle is through)
      const nx = car.x + Math.sin(car.yaw) * car.halfLen, nz = car.z - Math.cos(car.yaw) * car.halfLen, e = along(c, nx, nz), side = across(c, nx, nz);
      const into = wasC !== null && wasC < 0 && e >= 0 && Math.abs(side) < half + 0.3;
      wasC = e;
      if (into) { wasC = null; go('city', v); }
    },
  };
}
