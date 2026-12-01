// The jump off the TV tower (Martin, 1 Dec 2026: "in the viewing platform on the tower, create some kind of a cool jump
// options if i decide to jump off it").
//
// - The board: a ski jump's lip out over the edge, through a gap of its own in the terrace's rail on the east side (at
//   the private houses on Põdrakanepi tee). Flat from the rail, then a kicker of 6 m up to 23 degrees at its
//   end, 1.3 m over the terrace; glass sides, neon edges, chevrons and JUMP over the gap. Drive off it, or off anywhere.
// - The parachute: a car that goes off the terrace (the board or not) gets one, open by itself once it has fallen 12 m,
//   unless BRAKE is held then (free fall, the whole 173 m). Under it the car comes down at 8 m/s, glides on the way it
//   faces at 6 m/s (GAS: 9, BRAKE: 1.5, to hang over the target) and turns with the steering: about 20 s down, enough
//   to steer to the target.
// - The target: rings on Põdrakanepi tee 168 m east, among the houses, a pink beacon in their middle to aim for from up there. Where the
//   car touches down is measured from the middle; the best is kept in this browser.
// Not the Rocket's: it has its own way down (the FLIP's landing on its thrusters, src/cars/thrust.js), and no parachute.
// Nothing of this while a race, a stage or a hotlap runs. The board is a vehicle top (world.setTops, its kicker a `rise`
// along it: a slab there let the podium's walls in the map's field stop the car) with walls at its sides that stop
// only cars up there (world.addLedges with `low`), as the lift's bridge. Built in a job of its own after the tower's and the
// lift (teletorn.js), in steps, once nobody races or hotlaps (it went up mid-lap on the Pirita-Kose lap before); the
// canopy is built hidden there and only moved and shown after.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { flatPaint } from './culture.js';
import { offTop } from './chuterule.js';
import { TOWER, TERRACE, TER_OUT, JUMP_ANG, JUMP_HW, JUMP_D0, SIDE0 } from './teletornlift.js';

const J = [Math.cos(JUMP_ANG), Math.sin(JUMP_ANG)], K = [-J[1], J[0]];      // out along the board, and across it
const yawOf = (ex, ez) => Math.atan2(-ez, ex);
const YAW_J = yawOf(J[0], J[1]);
const D0 = JUMP_D0, D1 = 30.5, KICK = 6, LIP = 0.42;   // the board from and to (m from the middle), its kicker, the slope at the lip
const KH = (LIP * KICK) / 2;                                 // the lip over the terrace
export const kickAt = (s) => (s <= D1 - KICK ? 0 : s >= D1 ? KH : (LIP / (2 * KICK)) * (s - (D1 - KICK)) ** 2);
// (on Põdrakanepi tee among the private houses east of the tower, out along the board)
export const TARGET = [TOWER[0] + 168, TOWER[1] + 6];
const RINGS = [2, 5, 9, 14, 15.5];
const OPEN_BELOW = 12, V_DESC = 8, GLIDE = 6, TURN = 0.75, OPEN_S = 0.9;
const BEST_KEY = 'kvissuroam.towerJumpEast.tallinn';   // (a new key since the target moved east)
const COL = {
  white: 0xf2f2ee, deck: 0x2a2140, under: 0x9da2ab, glass: 0x8fb4cc, rail: 0xd9dde4,
  cyan: 0x2ff3ff, pink: 0xff2bd6, violet: 0x9b5cff, ringW: 0xf4f1ea, ringP: 0xe0369c, ringC: 0x2bb8d0,
};
// JUMP in blocks (5 rows, top first)
const FONT = {
  J: ['00111', '00010', '00010', '10010', '01100'],
  U: ['10001', '10001', '10001', '10001', '01110'],
  M: ['10001', '11011', '10101', '10001', '10001'],
  P: ['11110', '10001', '11110', '10000', '10000'],
};

// the canopy: a shallow dome in stripes, drawn from both sides, and its lines down to the car's roof (local: x right,
// -z forward, the car's ground at y 0)
function canopy() {
  // (Parts colours a geometry with one colour: a geometry for each stripe)
  const p = new Parts(), N = 16, M = 4, R = 4.6, Y = 11, DEEP = 1.9;
  const stripe = [COL.pink, COL.white, COL.cyan, COL.white];
  for (let i = 0; i < N; i++) {
    const pos = [], idx = [];
    const v = (x, y, z) => { pos.push(x, y, z); return pos.length / 3 - 1; };
    const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
    for (let j = 0; j < M; j++) {
      const t0 = j / M, t1 = (j + 1) / M, r0 = R * Math.sin((t0 * Math.PI) / 2), r1 = R * Math.sin((t1 * Math.PI) / 2);
      const y0 = Y + DEEP * Math.cos((t0 * Math.PI) / 2), y1 = Y + DEEP * Math.cos((t1 * Math.PI) / 2);
      const pts = [[Math.cos(a0) * r0, y0, Math.sin(a0) * r0], [Math.cos(a1) * r0, y0, Math.sin(a1) * r0], [Math.cos(a1) * r1, y1, Math.sin(a1) * r1], [Math.cos(a0) * r1, y1, Math.sin(a0) * r1]];
      const o = pts.map((q) => v(...q)), u = pts.map((q) => v(...q));   // (its own corners for each side, for the light)
      idx.push(o[0], o[2], o[1], o[0], o[3], o[2]);          // (out and up)
      idx.push(u[0], u[1], u[2], u[0], u[2], u[3]);          // (in, seen from under it)
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx); g.computeVertexNormals();
    p.add(g, stripe[i % 4], 0, 0, 0);
    g.dispose();
  }
  // the lines: from 8 points of the rim to the roof's corners, thin boxes turned to lie between them
  const up = new THREE.Vector3(0, 1, 0), m = new THREE.Matrix4(), qn = new THREE.Quaternion();
  for (let i = 0; i < 8; i++) {
    const a = ((i + 0.5) / 8) * Math.PI * 2, rx = Math.cos(a) * R * 0.98, rz = Math.sin(a) * R * 0.98;
    const end = new THREE.Vector3(Math.sign(rx) * 0.7, 1.35, Math.sign(rz) * 1.2), top = new THREE.Vector3(rx, Y, rz);
    const d = top.clone().sub(end), L = d.length();
    qn.setFromUnitVectors(up, d.normalize());
    const b = new THREE.BoxGeometry(0.04, L, 0.04).applyMatrix4(m.compose(end.clone().lerp(top, 0.5), qn, new THREE.Vector3(1, 1, 1)));
    p.add(b, 0x30333a, 0, 0, 0);
    b.dispose();
  }
  return p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
}

export function createTeletornJump(scene, world, { shadows = true, note = () => {} } = {}) {
  let ready = false, TOP = 0, g = 0, targetGroup = null, chuteMesh = null;
  let best = null;
  try { const b = +localStorage.getItem(BEST_KEY); if (b > 0) best = b; } catch { /* private mode */ }
  // the car's way down: 'none', 'fall' (off the top, the parachute shut), 'open', 'down' (touched down, the canopy falling)
  const jump = { st: 'none', topAt: -1e9, topCar: null, car: null, k: 0, t: 0, x: 0, z: 0, y: 0, yaw: 0, said: false, free: false, downT: 0 };
  const at = (s, b) => [TOWER[0] + J[0] * s + K[0] * b, TOWER[1] + J[1] * s + K[1] * b];
  // (its yaw: a car's heading out along it, so that `l` of tops.js runs out along the board)
  const board = { x: 0, z: 0, y: 0, yaw: Math.atan2(J[0], -J[1]), hl: 0, hw: 0, h: 0.15, flat: true, paved: true, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0, rise: null };
  const BOARD = [board], NONE = [];
  let boardOn = false;

  // the board's field is freed with the lift's (the outline inside the podium) out past the podium's edge, at the start:
  // a car on it is then never half in the map's outline of the tower (src/world/tln/teletornlift.js)
  world.addFree([{ x: TOWER[0] + J[0] * 26, z: TOWER[1] + J[1] * 26, yaw: YAW_J, hx: 6.5, hz: JUMP_HW + 1.4 }]);

  function* build() {
    g = world.heightAt(TOWER[0], TOWER[1]);
    TOP = g + TERRACE;
    // ---- physics: the board is a vehicle top (src/cars/tops.js), flat at the terrace's height and then rising up the
    // kicker, as the lift's bridge is a top: a top is no floor to what the map and the podium's wall stand on, and a car
    // on it is up over them (a slab here would have made walls of them, world.solidTop and wallTop measuring from it).
    // Its sides are walls up there only.
    {
      const sm = (D0 + D1) / 2, [x, z] = at(sm, 0);
      Object.assign(board, { x, z, y: TOP - 0.15, hl: (D1 - D0) / 2, hw: JUMP_HW + 0.15, rise: (l) => kickAt(sm + l) });
      // (from 1.7 m out past the rail's line: further in they stood across the way of a car on the terrace's outer line,
      // which drifts out over a gap, and stopped it dead; the rail's flared ends hold that stretch, teletornlift.js)
      const a0 = SIDE0, am = (a0 + D1) / 2, L = [];
      for (const s of [-1, 1]) {
        const [x, z] = at(am, s * (JUMP_HW + 0.6));
        L.push({ x, z, yaw: s > 0 ? YAW_J : YAW_J + Math.PI, hx: (D1 - a0) / 2, hz: 0.3, top: TOP + KH + 1.6, low: TOP - 3 });
      }
      world.addLedges(L);
    }
    yield;
    // ---- the board: a white deck in steps up the kicker, dark top, glass sides, a truss under it; neon edges, chevrons
    const p = new Parts(), n = new Parts(), SEG = 14;
    for (let i = 0; i < SEG; i++) {
      const s0 = D0 + ((D1 - D0) * i) / SEG, s1 = D0 + ((D1 - D0) * (i + 1)) / SEG, y0 = TOP + kickAt(s0), y1 = TOP + kickAt(s1);
      const len = Math.hypot(s1 - s0, y1 - y0), pitch = Math.atan2(y1 - y0, s1 - s0), [x, z] = at((s0 + s1) / 2, 0), ym = (y0 + y1) / 2;
      const deck = new THREE.BoxGeometry(len + 0.04, 0.45, 2 * JUMP_HW).rotateZ(pitch).translate(0, -0.225, 0);
      p.add(deck, COL.white, x, ym, z, YAW_J);
      const top = new THREE.BoxGeometry(len + 0.04, 0.03, 2 * JUMP_HW - 0.5).rotateZ(pitch);
      p.add(top, COL.deck, x, ym + 0.005, z, YAW_J);
      // (the sides from where their walls start, past the rail's flared ends: inside that, the terrace's outer line)
      if (s0 >= SIDE0 - 0.4) for (const sd of [-1, 1]) {
        const [ex, ez] = at((s0 + s1) / 2, sd * (JUMP_HW + 0.02));
        const edge = new THREE.BoxGeometry(len + 0.04, 0.06, 0.08).rotateZ(pitch);
        n.add(edge, COL.cyan, ex, ym - 0.04, ez, YAW_J);
        const [gx, gz] = at((s0 + s1) / 2, sd * (JUMP_HW + 0.1));
        const glass = new THREE.BoxGeometry(len + 0.02, 1.0, 0.05).rotateZ(pitch);
        p.add(glass, COL.glass, gx, ym + 0.5, gz, YAW_J);
        const bar = new THREE.BoxGeometry(len + 0.04, 0.08, 0.14).rotateZ(pitch);
        p.add(bar, COL.rail, gx, ym + 1.02, gz, YAW_J);
        edge.dispose(); glass.dispose(); bar.dispose();
        if (i % 2 === 0) { const [px, pz] = at(s0, sd * (JUMP_HW + 0.1)); p.box(0.1, 1.05, 0.1, COL.rail, px, y0 + 0.5, pz); }
      }
      // (a chevron pointing out every other step on the flat, pink)
      if (s1 <= D1 - KICK && i % 2 === 1) for (const sd of [-1, 1]) { const [cx, cz] = at((s0 + s1) / 2, sd * 0.55); n.box(1.4, 0.02, 0.16, COL.pink, cx, ym + 0.03, cz, YAW_J - sd * 0.75); }
      deck.dispose(); top.dispose();
    }
    { const [x, z] = at(D1 - 0.08, 0); n.box(0.14, 0.08, 2 * JUMP_HW, COL.pink, x, TOP + KH + 0.02, z, YAW_J); }     // the lip
    // the truss under the board, back to the terrace's edge
    for (const sd of [-1, 1]) {
      const [x0, z0] = at(TER_OUT - 0.5, sd * (JUMP_HW - 0.4)), [x1, z1] = at(D1 - 0.5, sd * (JUMP_HW - 0.4));
      const run = Math.hypot(x1 - x0, z1 - z0), drop = 4.2, ang = Math.atan2(drop, run);
      const strut = new THREE.BoxGeometry(Math.hypot(run, drop), 0.28, 0.28).rotateZ(ang);
      p.add(strut, COL.under, (x0 + x1) / 2, TOP - 0.45 - drop / 2, (z0 + z1) / 2, YAW_J);
      strut.dispose();
    }
    yield;
    // the arch over the gap with JUMP on it in neon blocks, facing the terrace
    {
      const s = SIDE0 + 0.1, AH = 4.2;
      for (const sd of [-1, 1]) { const [x, z] = at(s, sd * (JUMP_HW + 0.35)); p.box(0.3, AH, 0.3, COL.white, x, TOP + AH / 2, z); n.box(0.06, AH - 0.4, 0.34, COL.pink, x, TOP + AH / 2, z, YAW_J); }
      { const [x, z] = at(s, 0); p.box(0.35, 0.9, 2 * JUMP_HW + 1.0, COL.deck, x, TOP + AH - 0.2, z, YAW_J); }
      const B = 0.15, word = 'JUMP', wW = (word.length * 6 - 1) * B;
      for (let li = 0; li < word.length; li++) {
        const rows = FONT[word[li]];
        for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) {
          if (rows[r][c] !== '1') continue;
          // (read from the terrace looking out: its left is -K)
          const b = -wW / 2 + (li * 6 + c) * B + B / 2, [x, z] = at(s - 0.2, b), y = TOP + AH - 0.2 + 0.3 - r * B;
          n.box(0.04, B * 0.86, B * 0.86, COL.cyan, x, y, z, YAW_J);
        }
      }
    }
    const group = still(new THREE.Group());
    const lit = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true })), glow = n.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
    if (lit) { lit.castShadow = shadows; lit.receiveShadow = true; lit.matrixAutoUpdate = false; group.add(lit); }
    if (glow) { glow.matrixAutoUpdate = false; group.add(glow); }
    scene.add(group);
    yield;
    // ---- the target on the grass below: rings, and a beacon in its middle
    {
      const h = (x, z) => world.heightAt(x, z), F = flatPaint(h, 0.06), NS = 40;
      const cols = [COL.ringP, COL.ringW, COL.ringC, COL.ringW, COL.ringP];
      for (let ri = 0; ri < RINGS.length; ri++) {
        const r0 = ri ? RINGS[ri - 1] : 0, r1 = RINGS[ri];
        for (let k = 0; k < NS; k++) {
          const a0 = (k / NS) * Math.PI * 2, a1 = ((k + 1) / NS) * Math.PI * 2;
          const P = (r, a) => [TARGET[0] + Math.cos(a) * r, TARGET[1] + Math.sin(a) * r];
          F.quad(P(r0, a0), P(r0, a1), P(r1, a1), P(r1, a0), cols[ri], ri > 1 ? 2 : 1);
        }
        if (jobs.late()) yield;
      }
      targetGroup = still(new THREE.Group());
      const fm = F.mesh();
      targetGroup.add(fm);
      const b = new Parts(), gy = h(TARGET[0], TARGET[1]);
      b.box(0.7, 36, 0.7, COL.pink, TARGET[0], gy + 18, TARGET[1]);
      for (let k = 1; k <= 3; k++) b.box(2.4, 0.25, 2.4, COL.cyan, TARGET[0], gy + k * 12, TARGET[1], (k * Math.PI) / 8);
      const bm = b.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
      if (bm) { bm.matrixAutoUpdate = false; targetGroup.add(bm); }
      scene.add(targetGroup);
    }
    yield;
    // ---- the canopy, hidden until a car needs it
    chuteMesh = canopy();
    chuteMesh.castShadow = shadows;
    chuteMesh.visible = false;
    scene.add(chuteMesh);
    ready = true;
  }

  const showChute = (car, k, y = car.y) => {
    chuteMesh.visible = k > 0.01;
    chuteMesh.position.set(car.x, y, car.z);
    chuteMesh.rotation.set(0, -car.yaw, 0);
    chuteMesh.scale.set(Math.max(0.05, k), Math.max(0.05, k), Math.max(0.05, k));
  };
  const reset = () => { jump.st = 'none'; jump.k = 0; jump.said = false; if (chuteMesh) chuteMesh.visible = false; };

  return {
    build,
    info: () => ({ ready, st: jump.st, k: jump.k, best, target: TARGET, top: TOP, lip: D1, kick: KH }),
    // after the car's physics step (main.js, after the lift's): the parachute and the touchdown
    after(car, dt, ctl, busy = false) {
      if (!ready || !car) return;
      const r = Math.hypot(car.x - TOWER[0], car.z - TOWER[1]);
      const want = r < 70;
      if (want !== boardOn) { boardOn = want; world.setTops('jump', want ? BOARD : NONE); }
      const moved = Math.hypot(car.x - jump.x, car.z - jump.z) > 6;     // (put somewhere: the jump is over)
      jump.x = car.x; jump.z = car.z;
      if ((moved || jump.car !== car) && jump.st !== 'none') reset();
      const now = car.time ?? 0;
      // up there, on the terrace or the board
      if (!car.airborne && r < D1 + 1 && Math.abs(car.y - TOP) < KH + 1) { jump.topAt = now; jump.topCar = car; if (jump.st !== 'none') reset(); return; }
      if (jump.st === 'none') {
        if (busy || car.rocket || car.crash || !car.airborne || !offTop(jump, car, now, TOP, r)) return;
        jump.st = 'fall'; jump.t = 0; jump.free = false; jump.car = car;
        note('JUMP! · THE PARACHUTE OPENS BY ITSELF · HOLD BRAKE TO FREE FALL', 2600);
      }
      jump.t += dt;
      if (jump.st === 'fall') {
        if (!car.airborne) { jump.st = 'none'; landed(car); return; }
        if (ctl?.down) jump.free = true;
        if (!jump.free && car.y < TOP - OPEN_BELOW && !busy) { jump.st = 'open'; jump.k = 0; note('PARACHUTE · STEER FOR THE TARGET · BRAKE TO HANG OVER IT', 2600); }
        return;
      }
      if (jump.st === 'open') {
        jump.k = Math.min(1, jump.k + dt / OPEN_S);
        const k = jump.k * jump.k;
        if (car.airborne) {
          // down at V_DESC, on at GLIDE the way it faces, turned by the steering; level, no spin
          car.vyUp += 9.81 * dt * k;                                     // (held up by it: gravity's pull taken out)
          car.vyUp += (-V_DESC - car.vyUp) * Math.min(1, dt * 2.6 * k);
          car.yaw += ((ctl?.right || 0) - (ctl?.left || 0)) * TURN * dt * k;
          const e = Math.min(1, dt * 0.9 * k);                              // (vx is the car's own forward speed, vy its sideways)
          const pace = GLIDE + (ctl?.up || 0) * 3 - (ctl?.down || 0) * 4.5;
          car.vx += (pace - car.vx) * e; car.vy += (0 - car.vy) * e;
          car.yawRate = 0; car.pitchRate *= 1 - e; car.rollRate *= 1 - e;
          car.pitch += (0 - car.pitch) * e; car.roll += (0 - car.roll) * e;
          showChute(car, jump.k);
        } else {
          jump.st = 'down'; jump.downT = 0; jump.y = car.y; jump.yaw = car.yaw;
          jump.lx = car.x; jump.lz = car.z;
          landed(car);
        }
        return;
      }
      if (jump.st === 'down') {
        // (the canopy settles down onto the ground behind the car, and goes)
        jump.downT += dt;
        const f = Math.min(1, jump.downT / 1.6), sink = f * 10.5;
        chuteMesh.visible = f < 1;
        chuteMesh.position.set(jump.lx - Math.sin(jump.yaw) * 4 * f, jump.y - sink, jump.lz + Math.cos(jump.yaw) * 4 * f);
        chuteMesh.scale.set(1 + 0.2 * f, Math.max(0.08, 1 - f * 0.9), 1 + 0.2 * f);
        if (f >= 1) jump.st = 'none';
      }
    },
    // far from it, the target and its beacon are not drawn, nor while a lap or race runs (busy: nobody jumps then)
    update(car, busy = false) {
      if (!ready || !car || !targetGroup) return;
      targetGroup.visible = !busy && Math.hypot(car.x - TARGET[0], car.z - TARGET[1]) < 1600;
    },
  };

  function landed(car) {
    const d = Math.hypot(car.x - TARGET[0], car.z - TARGET[1]), air = jump.t;
    if (d > 60) { note(`TOUCHDOWN · ${air.toFixed(1)} S IN THE AIR · ${Math.round(d)} M OFF THE TARGET`, 3200); return; }
    const isBest = !best || d < best;
    if (isBest) { best = d; try { localStorage.setItem(BEST_KEY, d.toFixed(2)); } catch { /* private mode */ } }
    note(`TOUCHDOWN ${d.toFixed(1)} M FROM THE MIDDLE${isBest ? ' · BEST!' : ` · BEST ${best.toFixed(1)} M`}`, 3600);
  }
}
