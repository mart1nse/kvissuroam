// The car lift up the TV tower (Martin, 29 Nov 2026: "create a lift at the side of it, highlighted in halo column, if
// you drive onto it, it takes you to the top viewing deck of the teletorn. clicking gas makes the lift move quicker and
// brake slower. making it slower to a stop and you can go lower. same vice versa. think of something what happens in
// the top"). Not the real tower's: an open steel frame on the north-east side of the podium, where the TV tower's spot
// on the big map looks, inside a column of light in the lap's colours, cyan at its foot going pink up high.
//
// - Drive onto its platform at either end and it takes the car: the car is drawn to the platform's middle, turned to
//   face the way out at the other end, and carried there. Gas pushes the platform up, brake down, whichever way it
//   is going (so going up, brake slows it to a stop and then takes it down; going down, gas does the same the
//   other way). Nothing pressed: it keeps its pace. It slows by itself before either end, so it never hits one.
// - At the top it stops level with the open terrace round the pod (172.7 m), joined to it by a short bridge through
//   a gap in the rail: the terrace is a ring 8 m wide round the storey above, to drive round with the city and the
//   sea below. One lap of it is timed (the best is kept in this browser), from the bridge's mouth round to it again.
// - Back down the same way: drive onto the platform from the bridge, it takes the car down; hold brake for a drop.
//
// The car on the platform stands on a vehicle top (src/cars/tops.js, world.setTops 'lift'), moved up with it before
// each physics step and held on the spot after it, as a car on a race grid is. Anything that puts the car elsewhere
// (R, H, the map, the garage) takes it off the lift. The others see the car go up because its height is in every
// position it sends; a car of theirs in the shaft gets a platform of its own under it here.
// The rail, the bridge's sides and the lift's outer side up top are walls only up there: boxes standing on the slab
// that is the terrace (world.addSlab), or walls that stop cars only above a height (world.addLedges with `low`).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';

export const TOWER = [2307.2, -940.2];
export const TERRACE = 172.7;              // the terrace's floor over the tower's foot (teletorn.js: its floor disc)
export const TER_IN = 13, TER_OUT = 21.4;  // the terrace between the storey above and the rail
const ANG = -Math.PI / 4;                  // from the tower's middle to the lift: north-east (x = cos, z = sin)
const U = [Math.cos(ANG), Math.sin(ANG)], V = [-U[1], U[0]];   // out from the tower, and across the lift
const R = 32, HL = 4, HW = 3;              // the lift's middle from the tower's, the platform's half length (along U) and width
export const LIFT_AT = [TOWER[0] + U[0] * R, TOWER[1] + U[1] * R];
// the gap in the terrace's rail where the bridge meets it, for teletorn.js (three's cylinder angle: x = sin, z = cos)
export const RAIL_GAP = { at: Math.atan2(U[0], U[1]), half: Math.asin((HW + 0.35) / TER_OUT) };
const yawOf = (ex, ez) => Math.atan2(-ez, ex);     // a box's yaw (Parts, solids) for its local x along (ex, ez)
const YAW_U = yawOf(U[0], U[1]);
const FACE_IN = Math.atan2(-U[0], U[1]), FACE_OUT = Math.atan2(U[0], -U[1]);   // a car's yaw facing the tower, and away

// the ride (m/s, m/s²): its pace when it takes a car, its most up and down, gas and brake, its own braking at the ends
const V0 = 10, V_UP = 24, V_DOWN = 38, ACC = 7, DEC = 9;
const BOARD_S = 0.55;                      // the car drawn to the platform's middle and turned, before it moves
const BEVEL = 0.7, DECK = 0.15;            // the platform at the bottom: its top over the ground, eased to it at its rim
const COL = {
  frame: 0xe6e9f0, deck: 0x2a2140, rail: 0xd9dde4, glass: 0x8fb4cc, white: 0xf2f2ee, under: 0x9da2ab,
  cyan: 0x2ff3ff, pink: 0xff2bd6, violet: 0x9b5cff,
};
const LAP_KEY = 'kvissuroam.towerLap.tallinn';

function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
// the column of light: cyan at its foot, pink up high, gone at its top (1 px = about 0.8 m)
function columnTex() {
  return canvasTex(4, 256, (g, w, h) => {
    const f = g.createLinearGradient(0, h, 0, 0);
    f.addColorStop(0, 'rgba(70,235,255,0.55)'); f.addColorStop(0.06, 'rgba(47,243,255,0.32)'); f.addColorStop(0.45, 'rgba(120,140,255,0.22)');
    f.addColorStop(0.8, 'rgba(255,43,214,0.24)'); f.addColorStop(0.93, 'rgba(255,43,214,0.12)'); f.addColorStop(1, 'rgba(255,43,214,0)');
    g.fillStyle = f; g.fillRect(0, 0, w, h);
  });
}

export function createTeletornLift(scene, world, { shadows = true, note = () => {} } = {}) {
  const [LX, LZ] = LIFT_AT;
  let g = 0, gL = 0, base = 0, H = 0;      // the tower's foot, the ground under the lift, the platform's lowest top, its travel
  let ready = false;
  let plat = null, others = [], column = null, colMat = null;
  // the platform as a vehicle top (tops.js), and its state: h over its lowest, v its pace
  const top = { x: LX, z: LZ, y: 0, yaw: FACE_IN, hl: HL, hw: HW, h: DECK, flat: true, paved: true, bevel: BEVEL, drop: DECK, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 };
  const bridge = { x: 0, z: 0, y: 0, yaw: FACE_IN, hl: 0, hw: 0, h: 0, flat: true, paved: true, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 };
  const NONE = [], TOPS = [top, bridge];
  let h = 0, v = 0, st = 'idle', boardT = 0, from = null, aim = 0, leave = false, topsOn = false;
  let noteAt = 0, noteWas = '';
  const lap = { on: false, t: 0, turn: 0, a: 0, best: null, noteAt: 0, x: 0, z: 0 };
  try { const b = +localStorage.getItem(LAP_KEY); if (b > 0) lap.best = b; } catch { /* private mode */ }

  function* build() {
    g = world.heightAt(TOWER[0], TOWER[1]);
    gL = -Infinity;
    for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) gL = Math.max(gL, world.heightAt(LX + U[0] * HL * a + V[0] * HW * b, LZ + U[1] * HL * a + V[1] * HW * b));
    base = gL + DECK;
    H = g + TERRACE - base;
    const TOP = g + TERRACE;
    const p = new Parts(), n = new Parts();         // the frame (lit), the neon (light of its own)
    const at = (a, b) => [LX + U[0] * a + V[0] * b, LZ + U[1] * a + V[1] * b];   // along U, across V from the lift's middle
    const fh = TOP + 9 - gL;                         // the frame from the ground to its crown
    // ---- the four corner posts, a line of cyan light down the outer edge of each
    const PA = HL + 0.4, PB = HW + 0.4;
    for (const a of [-PA, PA]) for (const b of [-PB, PB]) {
      const [x, z] = at(a, b);
      p.box(0.36, fh, 0.36, COL.frame, x, gL + fh / 2, z, YAW_U);
      const [nx, nz] = at(a + Math.sign(a) * 0.19, b + Math.sign(b) * 0.19);
      n.box(0.07, fh - 0.4, 0.07, COL.cyan, nx, gL + fh / 2, nz, YAW_U);
    }
    yield;
    // ---- the sides (across V): girts every 7.5 m, crossed braces between; inner and outer faces left open where
    // the car comes in and goes out, girts higher up
    const bay = 7.5, len = 2 * PA, tilt = Math.atan2(bay, len), dlen = Math.hypot(bay, len);
    const X = [new THREE.BoxGeometry(dlen, 0.16, 0.16).rotateZ(tilt), new THREE.BoxGeometry(dlen, 0.16, 0.16).rotateZ(-tilt)];
    for (let y = 6; y < fh - 4; y += bay) {
      for (const b of [-PB, PB]) {
        const [x, z] = at(0, b);
        p.box(len, 0.22, 0.22, COL.frame, x, gL + y, z, YAW_U);
        if (y + bay < fh - 4) for (const q of X) p.add(q, COL.frame, x, gL + y + bay / 2, z, YAW_U);
      }
      // (the inner and outer faces: one girt, clear of the car at either end)
      if (y > 8 && y < H - 6) for (const a of [-PA, PA]) { const [x, z] = at(a, 0); p.box(2 * PB, 0.22, 0.22, COL.frame, x, gL + y, z, YAW_U + Math.PI / 2); }
      if (Math.round(y / bay) % 4 === 0) {                // a pink ring of light every 30 m
        for (const b of [-PB - 0.2, PB + 0.2]) { const [x, z] = at(0, b); n.box(len + 0.4, 0.12, 0.08, COL.pink, x, gL + y, z, YAW_U); }
        for (const a of [-PA - 0.2, PA + 0.2]) { const [x, z] = at(a, 0); n.box(2 * PB + 0.4, 0.12, 0.08, COL.pink, x, gL + y, z, YAW_U + Math.PI / 2); }
      }
      if (jobs.late()) yield;
    }
    for (const q of X) q.dispose();
    // ---- the crown over the top, its rim in pink
    {
      const [x, z] = at(0, 0);
      p.box(2 * PA + 0.8, 0.5, 2 * PB + 0.8, COL.frame, x, gL + fh, z, YAW_U);
      for (const sg of [-1, 1]) {
        const [ax, az] = at(sg * (PA + 0.42), 0), [bx, bz] = at(0, sg * (PB + 0.42));
        n.box(0.1, 0.14, 2 * PB + 0.9, COL.pink, ax, gL + fh, az, YAW_U);
        n.box(2 * PA + 0.9, 0.14, 0.1, COL.pink, bx, gL + fh, bz, YAW_U);
      }
    }
    // ---- the outer side up top: a rail (its wall is a ledge, below), and a low glowing kerb at the bottom's inner side
    for (const y of [0.55, 1.1]) { const [x, z] = at(PA - 0.1, 0); p.box(2 * PB, 0.12, 0.12, COL.rail, x, TOP + y, z, YAW_U + Math.PI / 2); }
    {
      const [x, z] = at(-HL - 0.15, 0), [nx, nz] = at(-HL - 0.32, 0);
      p.box(0.3, 0.25, 2 * HW, COL.frame, x, gL + 0.12, z, YAW_U);
      n.box(0.06, 0.06, 2 * HW, COL.cyan, nx, gL + 0.22, nz, YAW_U);
    }
    // ---- the bridge to the terrace, from the rail to the lift's inner side: deck, glass sides, cyan edges
    const b0 = TER_OUT - 1.2, b1 = R - HL, bm = (b0 + b1) / 2, bl = b1 - b0;
    {
      const [x, z] = at(-(R - bm), 0);
      p.box(bl, 0.5, 2 * HW + 0.5, COL.white, x, TOP - 0.25, z, YAW_U);
      p.box(bl - 0.6, 0.9, 2 * HW - 1, COL.under, x, TOP - 0.95, z, YAW_U);
      for (const s of [-1, 1]) {
        const [sx, sz] = at(-(R - bm), s * (HW + 0.12));
        p.box(bl, 1.0, 0.06, COL.glass, sx, TOP + 0.55, sz, YAW_U);
        p.box(bl, 0.1, 0.16, COL.rail, sx, TOP + 1.1, sz, YAW_U);
        const [nx, nz] = at(-(R - bm), s * (HW + 0.25));
        n.box(bl, 0.06, 0.08, COL.cyan, nx, TOP - 0.05, nz, YAW_U);
        for (let k = 0; k <= 3; k++) { const [px, pz] = at(-(R - b0) + (bl * k) / 3, s * (HW + 0.12)); p.box(0.12, 1.1, 0.12, COL.rail, px, TOP + 0.55, pz); }
      }
      // (two struts from under it down to the lift's inner posts)
      const sl = 9, st = new THREE.BoxGeometry(sl, 0.25, 0.25).rotateZ(-Math.atan2(7, bl - 1));
      for (const s of [-1, 1]) { const [sx, sz] = at(-(R - bm) + 0.6, s * (HW - 0.4)); p.add(st, COL.frame, sx, TOP - 4.3, sz, YAW_U + Math.PI); }
      st.dispose();
    }
    yield 'frame';
    const lit = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    const neon = n.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
    const group = still(new THREE.Group());
    if (lit) { lit.castShadow = shadows; lit.receiveShadow = true; lit.matrixAutoUpdate = false; group.add(lit); }
    if (neon) { neon.matrixAutoUpdate = false; group.add(neon); }
    scene.add(group);
    yield;
    // ---- the column of light round it all, from the ground to above the crown
    {
      const ch = fh + 22, cr = Math.hypot(PA, PB) + 0.8;
      colMat = new THREE.MeshBasicMaterial({ map: columnTex(), transparent: true, opacity: 1, depthWrite: false, side: THREE.DoubleSide, fog: false, forceSinglePass: true });
      column = new THREE.Mesh(new THREE.CylinderGeometry(cr, cr, ch, 40, 1, true), colMat);
      column.position.set(LX, gL - 0.3 + ch / 2, LZ);
      column.renderOrder = 2;
      column.updateMatrix(); column.matrixAutoUpdate = false;
      scene.add(column);
    }
    yield;
    // ---- the platform: a dark deck with cyan edges, a rail and pink light on either side (its own small mesh, moved)
    {
      const q = new Parts(), m = new Parts();
      q.box(2 * HL, 0.3, 2 * HW, COL.deck, 0, -0.15, 0, YAW_U);
      q.box(2 * HL - 0.4, 0.5, 2 * HW - 0.4, COL.under, 0, -0.55, 0, YAW_U);
      for (const s of [-1, 1]) {
        const ox = V[0] * s * (HW - 0.05), oz = V[1] * s * (HW - 0.05);
        q.box(2 * HL, 0.1, 0.12, COL.rail, ox, 1.0, oz, YAW_U);
        for (const a of [-HL + 0.1, 0, HL - 0.1]) q.box(0.12, 1.0, 0.12, COL.rail, ox + U[0] * a, 0.5, oz + U[1] * a);
        m.box(2 * HL, 0.06, 0.06, COL.pink, ox, 1.08, oz, YAW_U);
        m.box(2 * HL, 0.05, 0.08, COL.cyan, V[0] * s * (HW + 0.01), -0.02, V[1] * s * (HW + 0.01), YAW_U);
      }
      for (const s of [-1, 1]) m.box(0.08, 0.05, 2 * HW, COL.cyan, U[0] * s * (HL + 0.01), -0.02, U[1] * s * (HL + 0.01), YAW_U);
      // (arrows on the deck pointing in from either end, faint violet)
      for (const s of [-1, 1]) for (const k of [-1, 1]) m.box(1.6, 0.02, 0.18, COL.violet, U[0] * s * 1.7 + V[0] * k * 0.5, 0.005, U[1] * s * 1.7 + V[1] * k * 0.5, YAW_U + s * k * 0.6);
      const solid = q.mesh(new THREE.MeshLambertMaterial({ vertexColors: true })), light = m.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
      const make = () => {
        const o = new THREE.Group();
        const a = new THREE.Mesh(solid.geometry, solid.material), b = new THREE.Mesh(light.geometry, light.material);
        a.castShadow = shadows; a.receiveShadow = true;
        o.add(a, b);
        return o;
      };
      plat = make();
      plat.position.set(LX, base, LZ);
      scene.add(plat);
      for (let k = 0; k < 3; k++) { const o = make(); o.visible = false; scene.add(o); others.push(o); }
    }
    yield;
    // ---- what the car feels up there: the terrace as a slab, the bridge as a top; the rail, the storey above and the
    // bridge's sides as boxes standing on them; the lift's sides all the way up, its outer side up top a ledge
    world.addSlab({ x0: TOWER[0] - TER_OUT - 0.3, x1: TOWER[0] + TER_OUT + 0.3, z0: TOWER[1] - TER_OUT - 0.3, z1: TOWER[1] + TER_OUT + 0.3,
      at: (x, z) => (Math.hypot(x - TOWER[0], z - TOWER[1]) <= TER_OUT + 0.5 ? TOP : -Infinity) });
    {
      // (the bridge is a flat top as the platform is, not a slab: what the map has under it, the fence round the
      // podium and the podium's own wall, would stand on a slab as walls, world.solidTop and wallTop measuring from
      // the floor; a top is no floor to them)
      const [x, z] = at(-(R - b0 + HL) / 2, 0);
      Object.assign(bridge, { x, z, y: TOP, hl: (R - b0 - HL) / 2 + 0.05, hw: HW + 0.3 });
    }
    const solids = [];
    const ring = (r, n, hz, tall, gap) => {
      for (let k = 0; k < n; k++) {
        const t = ((k + 0.5) / n) * Math.PI * 2, cx = Math.cos(t), cz = Math.sin(t);
        if (gap) { let d = Math.abs(t - ANG) % (Math.PI * 2); if (d > Math.PI) d = Math.PI * 2 - d; if (d < RAIL_GAP.half + Math.PI / n) continue; }
        solids.push({ x: TOWER[0] + cx * (r + hz), z: TOWER[1] + cz * (r + hz), yaw: yawOf(-cz, cx), hx: (Math.PI * (r + hz)) / n + 0.15, hz, tall });
      }
    };
    ring(TER_OUT, 48, 0.25, 1.15, true);              // the rail (from the slab, see world.solidTop)
    ring(TER_IN - 0.6, 24, 0.6, 5.2, false);          // the storey above
    for (const s of [-1, 1]) {                         // the lift's sides, the whole way up
      const [x, z] = at(0, s * (HW + 0.35));
      solids.push({ x, z, yaw: YAW_U, hx: HL + 0.6, hz: 0.3, tall: TOP + 1.5 - gL });
    }
    world.addSolids(solids);
    // (walls that stop a car only up there, from the inside: the lift's outer side, where the car comes in below,
    // and the bridge's sides, from the rail's gap to the lift)
    {
      const [x, z] = at(HL + 0.3, 0), a0 = -(R - TER_OUT), a1 = -HL, am = (a0 + a1) / 2;
      const L = [{ x, z, yaw: yawOf(-V[0], -V[1]), hx: HW + 0.4, hz: 0.3, top: TOP + 1.2, low: TOP - 3 }];
      for (const s of [-1, 1]) {
        const [bx, bz] = at(am, s * (HW + 0.6));
        L.push({ x: bx, z: bz, yaw: s > 0 ? YAW_U : YAW_U + Math.PI, hx: (a1 - a0) / 2 + 0.3, hz: 0.3, top: TOP + 1.2, low: TOP - 3 });
      }
      world.addLedges(L);
    }
    setH(0);
    ready = true;
  }

  // the end the platform should wait at for a car this high, when nobody is on it
  const homeFor = (car) => (car.y > base + H / 2 ? H : 0);
  const setH = (to) => { h = Math.max(0, Math.min(H, to)); top.y = base + h - DECK; top.bevel = h < 0.01 ? BEVEL : 0; plat.position.y = base + h; };
  const out = (msg) => { st = 'idle'; v = 0; leave = true; if (msg) note(msg, 1200); };

  return {
    build,
    info: () => ({ ready, st, h, v, H, base, top: ready ? base + H : null, at: LIFT_AT, lapBest: lap.best, lapOn: lap.on, others: others.filter((o) => o.visible).length }),
    // before the car's physics step: the platform moves and takes the car with it. True while the lift has the
    // car (the controls are then the lift's, the car is given none).
    before(car, ctl, dt, busy = false) {
      if (!ready || !car) return false;
      const dx = car.x - LX, dz = car.z - LZ, a = dx * U[0] + dz * U[1], b = dx * V[0] + dz * V[1];
      const platY = base + h;
      if (st !== 'idle') {
        // (put somewhere else since the last frame: R, H, the map, the garage, a race's grid)
        if (Math.hypot(car.x - (st === 'board' ? from.x : LX), car.z - (st === 'board' ? from.z : LZ)) > 0.6 || Math.abs(car.y - platY) > 2) { out(); return false; }
      }
      if (st === 'idle') {
        if (leave && (Math.abs(a) > HL + 0.6 || Math.abs(b) > HW + 0.6 || Math.abs(car.y - platY) > 3)) leave = false;
        const end = h < 0.01 ? 0 : h > H - 0.01 ? H : -1;
        if (!leave && end >= 0 && !busy && !car.crash && !car.tipped && !car.rocket?.flight && Math.abs(a) < HL - 1.4 && Math.abs(b) < HW - 0.7 && Math.abs(car.y - platY) < 0.8) {
          st = 'board'; boardT = 0; from = { x: car.x, z: car.z, yaw: car.yaw };
          aim = end === 0 ? FACE_IN : FACE_OUT;        // (facing the way out at the other end)
          note(end === 0 ? 'TV TOWER LIFT · GAS FASTER · BRAKE SLOWER, THEN DOWN' : 'GOING DOWN · BRAKE FASTER · GAS SLOWER, THEN UP', 2600);
          noteAt = performance.now() + 2600;
        } else if (!(Math.abs(a) < HL + 0.5 && Math.abs(b) < HW + 0.5 && Math.abs(car.y - platY) < 3)) {
          // (nobody on it: it waits at the end nearest the car's height, so that a car on the bridge or at the foot
          // never finds the shaft empty: near the lift it is there at once, from further off it goes at 40 m/s)
          const home = homeFor(car);
          if (h !== home) setH(Math.hypot(a, b) > 20 ? h + Math.sign(home - h) * Math.min(Math.abs(home - h), 40 * dt) : home);
        }
      }
      if (st === 'board') {
        boardT += dt;
        const k = Math.min(1, boardT / BOARD_S), e = k * k * (3 - 2 * k);
        let dy = aim - from.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
        from.px = from.x + (LX - from.x) * e; from.pz = from.z + (LZ - from.z) * e; from.pyaw = from.yaw + dy * e;
        if (k >= 1) { st = 'ride'; v = h < 0.01 ? V0 : -V0; }
      } else if (st === 'ride') {
        const up = ctl?.up || 0, dn = ctl?.down || 0;
        v += (up - dn) * ACC * dt;
        v = Math.max(-V_DOWN, Math.min(V_UP, v));
        // (its own brakes before either end: never faster than it can stop in what is left)
        if (v > 0) v = Math.min(v, Math.sqrt(2 * DEC * (H - h)) + 0.05);
        if (v < 0) v = Math.max(v, -Math.sqrt(2 * DEC * h) - 0.05);
        const h0 = h;
        setH(h + v * dt);
        if ((v > 0 && H - h < 0.04) || (v < 0 && h < 0.04)) { setH(v > 0 ? H : 0); out(v > 0 ? 'THE TERRACE · 172 M · DRIVE ROUND IT' : null); }
        const d = h - h0;
        car.y += d; car.hy += d;
        if (car.lastGround !== null && car.lastGround !== undefined) car.lastGround += d;   // (no bump felt from the floor rising)
        if (car.roofG) for (let i = 0; i < car.roofG.length; i += 3) car.roofG[i] += d;
        const now = performance.now();
        if (st === 'ride' && now > noteAt) {
          noteAt = now + 200;
          const txt = `LIFT ${v > 0.3 ? '▲' : v < -0.3 ? '▼' : '■'} ${Math.round(h + base - g)} M · ${Math.abs(v * 3.6).toFixed(0)} KM/H`;
          if (txt !== noteWas) { noteWas = txt; note(txt, 700); }
        }
      }
      // (the platform's top for the car's wheels, near it only)
      const want = Math.abs(a) < 40 && Math.abs(b) < 40;
      if (want !== topsOn) { topsOn = want; world.setTops('lift', want ? TOPS : NONE); }
      return st !== 'idle';
    },
    // after the physics step: the car held where the lift has it
    after(car, dt) {
      if (!ready || !car) return;
      if (st === 'board' || st === 'ride') {
        const x = st === 'board' ? from.px : LX, z = st === 'board' ? from.pz : LZ, yaw = st === 'board' ? from.pyaw : aim;
        car.x = x; car.z = z; car.yaw = yaw; car.vx = car.vy = car.yawRate = 0;
        if (st === 'board') { from.x = x; from.z = z; from.yaw = yaw; }
        const py = base + h;
        if (Math.abs(car.y - py) > 0.3 || car.airborne) { car.y = car.hy = py; car.vyUp = 0; car.airborne = false; car.airTime = 0; }
      }
      // ---- the terrace's lap: from the bridge's mouth once round to it again, either way
      const jumped = Math.hypot(car.x - lap.x, car.z - lap.z) > 4;          // (put somewhere: no lap)
      lap.x = car.x; lap.z = car.z;
      const tx = car.x - TOWER[0], tz = car.z - TOWER[1], r = Math.hypot(tx, tz);
      const onTer = r > TER_IN - 0.5 && r < TER_OUT + 0.5 && Math.abs(car.y - (g + TERRACE)) < 1.5 && !car.crash;
      if (!onTer || jumped) { lap.on = false; return; }
      const ang = Math.atan2(tz, tx);
      if (!lap.on) {
        // (begins as the car comes off the bridge onto the ring)
        let d = ang - ANG; d = Math.atan2(Math.sin(d), Math.cos(d));
        if (Math.abs(d) < RAIL_GAP.half + 0.05 && r > TER_OUT - 3) { lap.on = true; lap.t = 0; lap.turn = 0; lap.a = ang; lap.noteAt = 0; }
        return;
      }
      let d = ang - lap.a; d = Math.atan2(Math.sin(d), Math.cos(d));
      lap.a = ang; lap.turn += d; lap.t += dt;
      const now = performance.now();
      if (Math.abs(lap.turn) >= Math.PI * 2) {
        const t = lap.t, best = !lap.best || t < lap.best;
        if (best) { lap.best = t; try { localStorage.setItem(LAP_KEY, t.toFixed(2)); } catch { /* private mode */ } }
        note(`TERRACE LAP ${t.toFixed(2)} S${best ? ' · BEST!' : ` · BEST ${lap.best.toFixed(2)}`}`, 3000);
        lap.noteAt = now + 3000;
        lap.turn -= Math.sign(lap.turn) * Math.PI * 2; lap.t = 0;
      } else if (now > lap.noteAt && Math.abs(lap.turn) > 0.3) {
        lap.noteAt = now + 100;
        note(`TERRACE LAP ${lap.t.toFixed(1)}`, 600);
      }
    },
    // the platforms of the others' cars in the shaft, and the column dimmed while ours rides inside it
    show(remotes, car) {
      if (!ready) return;
      let k = 0;
      for (let i = 0; i < remotes.length && k < others.length; i++) {
        const o = remotes[i];
        if (!o || o.y === undefined) continue;
        const dx = o.x - LX, dz = o.z - LZ;
        if (Math.abs(dx * U[0] + dz * U[1]) > HL || Math.abs(dx * V[0] + dz * V[1]) > HW || o.y < base + 0.6 || o.y > base + H + 0.5) continue;
        if (Math.abs(o.y - (base + h)) < 0.5) continue;           // (on ours where it stands)
        const p = others[k++];
        p.position.set(LX, o.y, LZ); p.visible = true;
      }
      for (; k < others.length; k++) others[k].visible = false;
      const want = st === 'ride' ? 0.35 : 1;
      if (colMat && Math.abs(colMat.opacity - want) > 0.01) colMat.opacity += (want - colMat.opacity) * 0.08;
    },
  };
}
