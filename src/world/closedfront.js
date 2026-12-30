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
// A house gets it by `front` in its line of the city's list (src/world/tartu/malls.js). `?fronts=0` without: the openings as they were.
import * as THREE from 'three';
import { bakedModels } from './tln/bake.js';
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
// how: 1 stands while the door is shut, 0 once it is open. uDoor: its middle (in the model's own metres) and how far it is open
function dissolving(uDoor, shut) {
  const m = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'plaster');
  m.userData.shared = true; m.userData.pastel = true;
  const uShut = { value: shut ? 1 : 0 };
  m.onBeforeCompile = function (sh, r) {
    THREE.MeshLambertMaterial.prototype.onBeforeCompile?.call(this, sh, r);         // (the panes' mirror, the walls' pools of light: what every plain wall has)
    sh.uniforms.uDoor = uDoor; sh.uniforms.uShut = uShut;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 uDoor;\nvarying float vOut;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOut = length(position - uDoor.xyz);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uDoor;\nuniform float uShut;\nvarying float vOut;')
      .replace('#include <map_fragment>', `{ float gone = uDoor.w * 1.6 - min(vOut, 2.4) * 0.25; if ((${PATTERN} < gone) == (uShut > 0.5)) discard; }\n#include <map_fragment>`);
  };
  m.customProgramCacheKey = () => 'closed front';
  return m;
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

// front: { file, at: [x, y, z] where its models are measured from, sign: how high over the floor its middle stands (m) }
export function createClosedFront(PLAN, front, { X, Z, group, busy, entered, ready, others = () => [], touch = false }) {
  const doors = PLAN.doors.map((d) => {
    const u = d.a[0] + d.d[0] * d.w / 2, v = d.a[1] + d.d[1] * d.w / 2, nx = X(d.n[0], d.n[1]) - X(0, 0), nz = Z(d.n[0], d.n[1]) - Z(0, 0);
    return { x: X(u, v), z: Z(u, v), y: d.y, nx, nz, uDoor: { value: new THREE.Vector4() }, show: { value: 1 }, k: 0, want: false, shut: null, open: null, sign: null };
  });
  let there = false, t0 = 0, px = 0, pz = 0, shown = null;

  // its models, in a queued job
  function* build() {
    const M = yield* bakedModels(front.file);
    if (!M) return;
    const [x, y, z] = front.at;
    for (let i = 0; i < doors.length; i++) {
      const D = doors[i], put = (model, shut) => {
        const geo = M[model]?.[0].geo;
        if (!geo) return null;
        const m = new THREE.Mesh(geo, dissolving(D.uDoor, shut));
        m.position.set(x, y, z); m.receiveShadow = true; m.name = `${PLAN.name} ${model}`; m.userData.ahead = true;
        if (shut) { geo.computeBoundingBox(); const b = geo.boundingBox; D.uDoor.value.set(D.x - x, (b.min.y + b.max.y) / 2, D.z - z, D.k); }
        cardOnlyAttrs(geo, ['position', 'normal', 'color', 'uv']); cardOnlyIndex(geo);
        haze.inAside(m, false);
        return m;
      };
      D.shut = put(`shut${i}`, true); D.open = put(`open${i}`, false);
      if (D.shut) {
        D.sign = sign(D.show);
        D.sign.position.set(D.x + D.nx * 0.3, D.y + (front.sign ?? 1.6), D.z + D.nz * 0.3);
        haze.inAside(D.sign, false);
      }
      for (const o of [D.shut, D.open, D.sign]) if (o) group.add(o);
      yield;
    }
    there = true;
  }

  const V = { out: 0, along: 0, v: 0, was: false, guest: Infinity, inside: false, busy: false };
  return {
    build,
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
        if (D.shut) D.shut.visible = D.k < 1;
        if (D.open) D.open.visible = D.k > 0;
        if (D.sign) D.sign.visible = D.show.value > 0;
        if (D.k > 0) any = true;
      }
      if (shown !== any || room.length !== this.n) { shown = any; this.n = room.length; for (let i = 0; i < room.length; i++) room[i].userData.within = any ? (touch ? 60 : SEEN) : 0.01; }
    },
    n: 0,
  };
}
