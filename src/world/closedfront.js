// An old house one can drive into shows its own front until somebody comes (Martin, 28 Dec 2026: "make the large added entrances to the insides of old
// buildings ... pop up with a fade only when arriving near to them? show the original facade from far with a small icon"; Tartu's town hall first: "start w
// town hall yes as a tryout"). Its opening is there all the time, for the wheels and in the house's own model: what stands in it, the real door and the wall
// round it, is a small bake beside that (tools/tartu/blender/raekodafront.py: `shut<n>` and `open<n>`, n the plan's door), and only that changes.
// - It dissolves over FADE s by one pattern fixed on the screen, from its middle outwards, the wide opening's white case coming where it goes: no
//   see-through pass, one program for all of them, a drawing a door while it is shut and none but the case's once it is open.
// - It opens for our car within NEAR m before the door, sooner at speed; for any other car right at it; at once for a car already in the house or put down
//   beside it. Never before the hall behind it is there, and not on a lap or in a race (`busy`), but for a car that drives in all the same.
// - While all of a house's doors are shut its hall is not drawn at all: a town hall one passes costs less than it did.
// - On a shut door stands a neon sign as wide as the door, a doorway with an arrow into it (one picture, one program for all), from FAR m on; gone as the
//   door opens (over the door and small until 30 Dec 2026, Martin: "change the icon to be bigger and on the door").
// - What was laid before such a door for a car, a ramp up to its floor, comes and goes with the opening too (`rampsOf`: out of the house's own shape); the shut
//   door has steps there. The wheels have the ramp at all times.
// A house gets it by `front: [n ...]`, its doors that are shut from afar, in its line of the city's list (src/world/tartu/malls.js); the doors themselves are
// tools/tartu/blender/closedfronts.py. A house whose opening is its own arch or portal has none (30 Dec 2026, Martin: "if at all the car fits through the house then have it stay open"). `?fronts=0` without: the openings as they were.
import * as THREE from 'three';
import { bakedModels, bakeMat } from './tln/bake.js';
import { cardOnlyAttrs, cardOnlyIndex } from './cardonly.js';
import { grainy } from './grain.js';
import { haze } from '../still.js';
import { sharpSign } from './neonpill.js';

export const FRONTS = !(typeof location !== 'undefined' && /[?&]fronts=0/.test(location.search));
export const RULE = { NEAR: 40, MOST: 90, AHEAD: 1.3, KEEP: 14, GUEST: 14 };
const FADE = 0.55, FAR = 170, SEEN = 100, SIGN = 1.7;      // s; m the sign is seen from; m from the camera an open house's hall is drawn from; the sign's width (m)

// Is the door to stand open? out: m from the door, along: m straight out before its wall (under 0: on the other side of it), v: our car's speed (m/s),
// was: it is open now, guest: another car's m from it
export function wantsOpen({ out, along, v, was, guest = Infinity, inside = false, busy = false }) {
  if (inside) return true;
  if (busy) return false;
  if (guest < RULE.GUEST) return true;
  if (along < -2) return false;
  return out < Math.min(RULE.MOST, RULE.NEAR + v * RULE.AHEAD) + (was ? RULE.KEEP : 0);
}

const PATTERN = 'fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))))';
// base: the paint it is; shut: it stands while the door is shut (else once it is open). uDoor: its middle (in the model's own metres) and how far it is open
function dissolving(uDoor, shut, base) {
  const m = base.clone(), under = base.onBeforeCompile, key = base.customProgramCacheKey();
  m.userData = { ...base.userData, shared: true, pastel: true };
  const uShut = { value: shut ? 1 : 0 };
  m.onBeforeCompile = function (sh, r) {
    under.call(this, sh, r);                               // (the panes' mirror, the walls' pools of light: what every plain wall has)
    sh.uniforms.uDoor = uDoor; sh.uniforms.uShut = uShut;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 uDoor;\nvarying float vOut;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOut = length(position - uDoor.xyz);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uDoor;\nuniform float uShut;\nvarying float vOut;')
      .replace('#include <map_fragment>', `{ float gone = uDoor.w * 1.6 - min(vOut, 2.4) * 0.25; if ((${PATTERN} < gone) == (uShut > 0.5)) discard; }\n#include <map_fragment>`);
  };
  m.customProgramCacheKey = () => `closed front ${key}`;
  return m;
}
const paint = (part) => (part === 'plaster' ? grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'plaster') : bakeMat(part));

// a house's ramps out of its own shape: the triangles outside its wall, no higher than its floor, in front of a door that is shut from afar (its case, its walls
// and all else stay). doors: the plan's; which: [n ...]. Gives { n: the ramp's list of triangles } and leaves the shape without them
export function rampsOf(geo, doors, which, u0 = 0, v0 = 0) {
  const P = geo.attributes.position, I = geo.index?.array, out = {};
  if (!I) return out;
  const keep = [], of = (i, d) => { const a = P.getX(i) + u0 - d.a[0], b = P.getZ(i) + v0 - d.a[1]; return [a * d.d[0] + b * d.d[1], a * d.n[0] + b * d.n[1], P.getY(i)]; };
  for (let t = 0; t < I.length; t += 3) {
    let to = null;
    for (const n of which) {
      const d = doors[n], q = [of(I[t], d), of(I[t + 1], d), of(I[t + 2], d)];
      if (q.every(([s, o, y]) => s > -0.6 && s < d.w + 0.6 && o > -0.05 && o < d.far + 0.6 && y < d.y + 0.06) && (q[0][1] + q[1][1] + q[2][1]) / 3 > 0.12) { to = n; break; }
    }
    if (to === null) keep.push(I[t], I[t + 1], I[t + 2]); else (out[to] ||= []).push(I[t], I[t + 1], I[t + 2]);
  }
  if (keep.length < I.length) geo.setIndex(new THREE.BufferAttribute(new I.constructor(keep), 1));
  for (const n of Object.keys(out)) out[n] = new I.constructor(out[n]);
  return out;
}

// the sign: a rounded plate with a doorway drawn in light and an arrow going in
let signPic = null, signShape = null;
function picture() {
  if (signPic) return signPic;
  const N = 128, cv = document.createElement('canvas'), g = cv.getContext('2d');
  cv.width = cv.height = N;
  const bg = g.createLinearGradient(0, 0, 0, N);
  bg.addColorStop(0, 'rgba(36,22,70,0.9)'); bg.addColorStop(1, 'rgba(66,30,92,0.9)');
  g.fillStyle = bg; g.beginPath(); g.roundRect(6, 6, N - 12, N - 12, 30); g.fill();
  g.lineCap = g.lineJoin = 'round';
  const door = () => { g.beginPath(); g.moveTo(34, 98); g.lineTo(34, 54); g.arc(64, 54, 30, Math.PI, 0); g.lineTo(94, 98); g.stroke(); };
  const arrow = () => { g.beginPath(); g.moveTo(64, 102); g.lineTo(64, 62); g.moveTo(50, 75); g.lineTo(64, 60); g.lineTo(78, 75); g.stroke(); };
  for (const [draw, glow, white] of [[door, '#ff7ccf', '#ffe3f4'], [arrow, '#6fe3ea', '#e8feff']]) {
    g.shadowColor = glow; g.shadowBlur = 12; g.strokeStyle = glow; g.lineWidth = 9; draw();
    g.shadowBlur = 0; g.strokeStyle = white; g.lineWidth = 4; draw();
  }
  signPic = new THREE.CanvasTexture(cv);
  signPic.colorSpace = THREE.SRGBColorSpace; signPic.name = 'drive in sign'; signPic.userData.keepImage = true;
  return signPic;
}
function sign(uShow) {
  signShape ||= new THREE.PlaneGeometry(1, 1);
  const m = sharpSign(new THREE.MeshBasicMaterial({ map: picture(), transparent: true, depthWrite: false, alphaTest: 0.04, toneMapped: false }));
  const sharp = m.onBeforeCompile;
  m.userData.shared = true;
  m.onBeforeCompile = (sh, r) => {
    sharp(sh, r);
    sh.uniforms.uShow = uShow;
    // (it faces the camera, and grows with distance so that it stays a small sign and not a dot)
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform float uShow;\nvarying float vShow;')
      .replace('#include <project_vertex>', `vec4 mvPosition = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
        // (its depth is that of a point 1.6 m nearer: seen from the side it does not sink into the wall)
        float dSign = -mvPosition.z;
        vShow = uShow * (1.0 - smoothstep(${(FAR * 0.82).toFixed(1)}, ${FAR.toFixed(1)}, dSign));
        mvPosition.xy += position.xy * clamp(dSign * 0.032, ${SIGN.toFixed(1)}, 3.4) * (0.7 + 0.3 * uShow);
        gl_Position = projectionMatrix * mvPosition;
        vec4 nearSign = projectionMatrix * vec4(mvPosition.xy, mvPosition.z + 1.6, 1.0);
        gl_Position.z = nearSign.z / nearSign.w * gl_Position.w;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vShow;').replace('#include <alphatest_fragment>', 'diffuseColor.a *= vShow;\n#include <alphatest_fragment>');
  };
  m.customProgramCacheKey = () => 'drive in sign';
  const o = new THREE.Mesh(signShape, m);
  o.renderOrder = 6; o.name = 'drive in sign'; o.userData.within = FAR;
  return o;
}

// front: { file, at: [x, y, z] where its models are measured from (none: the plan's own frame), doors: [n ...] those that have one (none: all), sign: how high over
// the floor its middle stands (m) }
export function createClosedFront(PLAN, front, { X, Z, group, busy, entered, ready, others = () => [], touch = false }) {
  const doors = PLAN.doors.map((d) => {
    const u = d.a[0] + d.d[0] * d.w / 2, v = d.a[1] + d.d[1] * d.w / 2, nx = X(d.n[0], d.n[1]) - X(0, 0), nz = Z(d.n[0], d.n[1]) - Z(0, 0);
    return { x: X(u, v), z: Z(u, v), y: d.y, nx, nz, uDoor: { value: new THREE.Vector4() }, show: { value: 1 }, k: 0, want: false, shut: [], open: [], sign: null };
  });
  let there = false, t0 = 0, px = 0, pz = 0, shown = null;

  // its models, in a queued job
  function* build() {
    const M = yield* bakedModels(front.file);
    if (!M) return;
    // (the town hall's stand by the map; the others in their plan's own frame, turned with the house)
    const [x, y, z] = front.at || [PLAN.o[0], 0, PLAN.o[1]], yaw = front.at ? 0 : PLAN.yaw, S = Math.sin(yaw), C = Math.cos(yaw);
    for (let i = 0; i < doors.length; i++) {
      const D = doors[i], dx = D.x - x, dz = D.z - z, put = (model, shut) => (M[model] || []).map(({ part, geo }) => {
        const m = new THREE.Mesh(geo, dissolving(D.uDoor, shut, paint(part)));
        m.position.set(x, model.startsWith('shut') ? y + 0.025 : y, z); m.rotation.y = yaw; m.receiveShadow = true; m.name = `${PLAN.name} ${model} ${part}`;       // (a finger up: its step and its head lie in no face of the house's)
        m.userData.ahead = true;
        cardOnlyAttrs(geo, ['position', 'normal', 'color', 'uv']); cardOnlyIndex(geo);
        haze.inAside(m, false);
        return m;
      });
      // (how far out its shut door stands from the doorway's own line: one under a porch metres in; the opening spreads from there and the sign hangs there)
      const nu = D.nx * C - D.nz * S, nv = D.nx * S + D.nz * C, u = dx * C - dz * S, v = dx * S + dz * C;
      let t = front.at ? 0 : -9;
      if (!front.at) for (const { geo } of M[`shut${i}`] || []) { const P = geo.attributes.position; for (let j = 0; j < P.count; j++) if (P.getY(j) + y > D.y + 1.2) t = Math.max(t, (P.getX(j) - u) * nu + (P.getZ(j) - v) * nv); }
      D.uDoor.value.set(u + nu * t, D.y + 1.5 - y, v + nv * t, D.k);
      D.shut = put(`shut${i}`, true); D.open.push(...put(`open${i}`, false));
      if (D.shut.length) {
        D.sign = sign(D.show);
        D.sign.position.set(D.x + D.nx * (t + 0.3), D.y + (front.sign ?? 1.6), D.z + D.nz * (t + 0.3));
        haze.inAside(D.sign, false);
      }
      for (const o of [...D.shut, ...D.open, D.sign]) if (o) group.add(o);
      yield;
    }
    there = true;
  }

  const V = { out: 0, along: 0, v: 0, was: false, guest: Infinity, inside: false, busy: false };
  return {
    build,
    // what stands before a door only while it is open: the ramp that was laid there for a car (geo: a shape in the plan's frame, its place on the map the mesh's own)
    shuts: () => front.doors || doors.map((_, i) => i),
    ramp(i, geo, part, like) {
      const D = doors[i], m = new THREE.Mesh(geo, dissolving(D.uDoor, false, paint(part)));
      m.position.copy(like.position); m.rotation.copy(like.rotation); m.receiveShadow = true; m.name = `${PLAN.name} ramp ${i}`; m.userData.ahead = true; m.visible = D.k > 0;
      cardOnlyAttrs(geo, ['position', 'normal', 'color', 'uv']); cardOnlyIndex(geo);
      D.open.push(m); group.add(m);
    },
    info: () => doors.map((d) => ({ open: d.k, want: d.want, sign: d.show.value })),
    // room: the hall's own pieces, drawn only while a door stands open
    update(car, room) {
      if (!there) return;
      const now = performance.now(), dt = Math.min(0.1, (now - t0) / 1000), jumped = now - t0 > 1500 || Math.abs(car.x - px) + Math.abs(car.z - pz) > 40;
      t0 = now; px = car.x; pz = car.z;
      const had = ready(); let l = null;
      V.inside = entered(car.x, car.z, car.y); V.busy = busy(car); V.v = Math.sqrt((car.vx || 0) ** 2 + (car.vy || 0) ** 2);
      let any = V.inside;
      for (let i = 0; i < doors.length; i++) {
        const D = doors[i], dx = car.x - D.x, dz = car.z - D.z;
        V.out = Math.sqrt(dx * dx + dz * dz); V.along = dx * D.nx + dz * D.nz; V.was = D.want; V.guest = Infinity;
        if (V.out < 160) l ||= others();
        if (V.out < 160) for (let j = 0; j < l.length; j++) { const o = l[j], a = o.x - D.x, b = o.z - D.z, q = Math.sqrt(a * a + b * b); if (q < V.guest && Math.abs((o.y ?? D.y) - D.y) < 3) V.guest = q; }
        D.want = wantsOpen(V) && (had || V.inside);
        const to = D.want ? 1 : 0, lit = D.want || V.busy ? 0 : 1, step = jumped ? 1 : dt / FADE;
        D.k += Math.max(-step, Math.min(step, to - D.k)); D.show.value += Math.max(-step, Math.min(step, lit - D.show.value));
        D.uDoor.value.w = D.k;
        for (let j = 0; j < D.shut.length; j++) D.shut[j].visible = D.k < 1;
        for (let j = 0; j < D.open.length; j++) D.open[j].visible = D.k > 0;
        if (D.sign) D.sign.visible = D.show.value > 0;
        if (D.k > 0 || !D.shut.length) any = true;          // (a doorway of the house's own that has no front stands open always)
      }
      if (shown !== any || room.length !== this.n) { shown = any; this.n = room.length; for (let i = 0; i < room.length; i++) room[i].userData.within = any ? (touch ? 60 : SEEN) : 0.01; }
    },
    n: 0,
  };
}
