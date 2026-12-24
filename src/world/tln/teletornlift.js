// The car lift up the TV tower (Martin, 29 Nov 2026: "create a lift at the side of it, highlighted in halo column, if
// you drive onto it, it takes you to the top viewing deck of the teletorn. clicking gas makes the lift move quicker and
// brake slower. making it slower to a stop and you can go lower. same vice versa. think of something what happens in
// the top"). Not the real tower's: a platform on the south-west side of the podium, the far side from the entrance
// (Martin, 29 Nov evening: "move it to the other side of the building ... remove the scaffolding ... a lift going up and
// down with nothing holding it"), inside a column of light in the lap's colours, cyan at its foot going pink up high.
// While it carries the car the camera stands back and higher and turns slowly round it for the view (main.js liftCam).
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
// The rail, the bridge's and platform's sides and the platform's outer end up top are walls only up there: boxes standing on the slab
// that is the terrace (world.addSlab), or walls that stop cars only above a height (world.addLedges with `low`).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';

export const TOWER = [2307.2, -940.2];
export const TERRACE = 172.7;              // the terrace's floor over the tower's foot (teletorn.js: its floor disc)
export const TER_IN = 13, TER_OUT = 21.4;  // the terrace between the storey above and the rail
const ANG = Math.PI * 0.75;                // from the tower's middle to the lift: south-west, the far side from the gallery (x = cos, z = sin)
const U = [Math.cos(ANG), Math.sin(ANG)], V = [-U[1], U[0]];   // out from the tower, and across the lift
const R = 32, HL = 4, HW = 3;              // the lift's middle from the tower's, the platform's half length (along U) and width
export const LIFT_AT = [TOWER[0] + U[0] * R, TOWER[1] + U[1] * R];
// the gap in the terrace's rail where the bridge meets it, for teletorn.js (three's cylinder angle: x = sin, z = cos)
export const RAIL_GAP = { at: Math.atan2(U[0], U[1]), half: Math.asin((HW + 0.35) / TER_OUT) };
// the jump off the terrace (src/world/tln/teletornjump.js): its board goes out through a gap of its own in the rail,
// east (x = cos, z = sin), straight at the private houses on Põdrakanepi tee 120 m away (Martin 1 Dec 2026: "directed
// toward the eramajad"; south before), three eighths of the way round from the lift's bridge; its half width
export const JUMP_ANG = 0, JUMP_HW = 2.6, JUMP_D0 = TER_OUT - 1.2;
// (on the board: the terrace's slab leaves it out, the board is a vehicle top of its own)
const onBoard = (x, z) => { const dx = x - TOWER[0], dz = z - TOWER[1]; return dx * Math.cos(JUMP_ANG) + dz * Math.sin(JUMP_ANG) > JUMP_D0 + 0.4 && Math.abs(-dx * Math.sin(JUMP_ANG) + dz * Math.cos(JUMP_ANG)) < JUMP_HW + 0.3; };
// The rail as it runs (1 Dec 2026): round the terrace between the gaps, and at each gap flaring out over its last
// FLARE_L m to FLARE m past the rail's line, with the terrace's floor out to it (byGap). A car on the outer line hangs
// out past the rail's line by its corners and drifts on out across a gap at speed; the rail ending square at the gap
// stopped it dead (45 km/h at the bridge's and the board's sides), now its corner meets a flare's slant and glances
// off. railPieces(r): from each gap to the next, the rail's inner face as points [dx, dz] round the tower's middle,
// going round with the angle; the physics' boxes (below) and the drawn rail (teletornfront.js) follow them.
export const FLARE = 1.6, FLARE_L = 4.5;
const GAPS = [[ANG, HW], [JUMP_ANG, JUMP_HW]];
export function railPieces(r = TER_OUT) {
  const at = (t, rr) => [Math.cos(t) * rr, Math.sin(t) * rr];
  const side = (a, s, lat, rr) => at(a + s * Math.asin(lat / rr), rr);
  const G = GAPS.map(([a, w]) => [((a % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2), w]).sort((p, q) => p[0] - q[0]);
  return G.map(([a, w], i) => {
    const [b, wb] = G[(i + 1) % G.length];
    const t0 = a + Math.asin((w + FLARE_L) / r);
    let t1 = b - Math.asin((wb + FLARE_L) / r);
    while (t1 <= t0) t1 += Math.PI * 2;
    // (each end goes on half a metre out along the bridge's or the board's side: the flare's end is then no end, a
    // car crossing the gap wide meets its slant, not a square end that stops it)
    // (the flare a smooth curve into the rail's line, in short pieces as the ring's: a sharp bend's corner stood out into
    // the outer line and stopped a car at 35 km/h)
    const flare = (g, wg, sg) => Array.from({ length: 7 }, (_, k) => { const u = k / 6; return side(g, sg, wg + 0.45 + u * (FLARE_L - 0.45), r + FLARE * (1 - u) ** 2); });
    const n = Math.max(1, Math.ceil((t1 - t0) / (Math.PI / 24))), P = [side(a, 1, w + 0.45, r + FLARE + 0.5), ...flare(a, w, 1)];
    for (let k = 1; k < n; k++) P.push(at(t0 + ((t1 - t0) * k) / n, r));
    P.push(...flare(b, wb, -1).reverse(), side(b, -1, wb + 0.45, r + FLARE + 0.5));
    return P;
  });
}
// (the bridge's top past the terrace's edge: no floor of the terrace's there, as on the board, or a car on it is not up
// over the podium's wall in the map's field and stops at it)
const onBridge = (x, z) => { const dx = x - TOWER[0], dz = z - TOWER[1]; return dx * Math.cos(ANG) + dz * Math.sin(ANG) > 0 && Math.abs(-dx * Math.sin(ANG) + dz * Math.cos(ANG)) < HW + 0.3; };
// the bridge's and the board's sides (walls, glass) from this far out: the terrace's outer line passes inside
export const SIDE0 = TER_OUT + 1.7;
const byGap = (x, z) => {
  const dx = x - TOWER[0], dz = z - TOWER[1];
  return GAPS.some(([a, w]) => dx * Math.cos(a) + dz * Math.sin(a) > 0 && Math.abs(-dx * Math.sin(a) + dz * Math.cos(a)) < w + FLARE_L + 0.5);
};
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

// the height lines' picture: 17 labels (10 M .. 170 M) in two columns of 128x48 cells, and a white patch for the rings
const LBL_W = 128, LBL_H = 48, ATLAS_W = 256, ATLAS_H = 512;
function linesTex(n) {
  const t = canvasTex(ATLAS_W, ATLAS_H, (c, w, h) => {
    c.fillStyle = '#fff';
    c.fillRect(0, h - 16, 16, 16);
    c.font = 'bold 34px system-ui, Arial, sans-serif';
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.shadowColor = 'rgba(255,255,255,0.9)'; c.shadowBlur = 8;
    for (let k = 1; k <= n; k++) {
      const i = k - 1, x = (i % 2) * LBL_W, y = Math.floor(i / 2) * LBL_H;
      c.fillText(`${k * 10} M`, x + LBL_W / 2, y + LBL_H / 2 + 1);
    }
  });
  t.anisotropy = 4;
  return t;
}
function heightLines(g, gL, rr, top) {
  const n = Math.floor((top - g - 1) / 10);
  if (n < 1) return null;
  const pos = [], uv = [], col = [], idx = [];
  const lo = new THREE.Color(COL.cyan), mid = new THREE.Color(COL.violet), hi = new THREE.Color(COL.pink), c = new THREE.Color();
  const wu = 8 / ATLAS_W, wv = 1 - (ATLAS_H - 8) / ATLAS_H;      // (the white patch's middle, flipY)
  const vert = (x, y, z, u, v) => { pos.push(x, y, z); uv.push(u, v); col.push(c.r, c.g, c.b); return pos.length / 3 - 1; };
  const N = 40;
  for (let k = 1; k <= n; k++) {
    const y = g + k * 10;
    if (y < gL + 0.5) continue;
    const f = k / n;
    if (f < 0.5) c.copy(lo).lerp(mid, f * 2); else c.copy(mid).lerp(hi, (f - 0.5) * 2);
    const big = k % 5 === 0, bh = big ? 0.32 : 0.16;
    // the ring, seen from out and in (both windings: the far side shows through the column)
    const r0 = pos.length / 3;
    for (let i = 0; i <= N; i++) {
      const a = (i / N) * Math.PI * 2, x = Math.cos(a) * rr, z = Math.sin(a) * rr;
      vert(x, y - bh / 2, z, wu, wv); vert(x, y + bh / 2, z, wu, wv);
    }
    for (let i = 0; i < N; i++) {
      const a = r0 + i * 2, b = a + 1, d = a + 2, e = a + 3;
      idx.push(a, d, b, b, d, e, a, b, d, b, e, d);
    }
    // its height on four sides, facing out, standing on the ring
    const i = k - 1, u0 = ((i % 2) * LBL_W) / ATLAS_W, u1 = u0 + LBL_W / ATLAS_W;
    const v1 = 1 - (Math.floor(i / 2) * LBL_H) / ATLAS_H, v0 = v1 - LBL_H / ATLAS_H;
    const lw = big ? 3.4 : 2.6, lh = (lw * LBL_H) / LBL_W, y0 = y + bh / 2 + 0.05, y1 = y0 + lh;
    for (let s = 0; s < 4; s++) {
      const a = ANG + Math.PI / 4 + (s * Math.PI) / 2, ox = Math.cos(a), oz = Math.sin(a), tx = -oz, tz = ox;   // out, and to its left seen from out
      const r = rr + 0.04, cx = ox * r, cz = oz * r, h2 = lw / 2;
      const q0 = vert(cx + tx * h2, y0, cz + tz * h2, u0, v0), q1 = vert(cx - tx * h2, y0, cz - tz * h2, u1, v0);
      const q2 = vert(cx - tx * h2, y1, cz - tz * h2, u1, v1), q3 = vert(cx + tx * h2, y1, cz + tz * h2, u0, v1);
      idx.push(q0, q1, q2, q0, q2, q3);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(idx);
  geo.computeBoundingSphere();
  const mat = new THREE.MeshBasicMaterial({ map: linesTex(n), vertexColors: true, transparent: true, depthWrite: false, fog: false, toneMapped: false });
  const m = new THREE.Mesh(geo, mat);
  m.renderOrder = 3;
  return m;
}

export function createTeletornLift(scene, world, { shadows = true, note = () => {}, onLap = () => {}, onLapStart = () => {}, record = () => null } = {}) {
  const [LX, LZ] = LIFT_AT;
  let g = 0, gL = 0, base = 0, H = 0;      // the tower's foot, the ground under the lift, the platform's lowest top, its travel
  let ready = false;
  let plat = null, others = [], column = null, colMat = null, lines = null;
  // the platform as a vehicle top (tops.js), and its state: h over its lowest, v its pace
  const top = { x: LX, z: LZ, y: 0, yaw: FACE_IN, hl: HL, hw: HW, h: DECK, flat: true, paved: true, bevel: BEVEL, drop: DECK, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 };
  const bridge = { x: 0, z: 0, y: 0, yaw: FACE_IN, hl: 0, hw: 0, h: 0, flat: true, paved: true, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 };
  const NONE = [], TOPS = [top, bridge];
  let h = 0, v = 0, st = 'idle', boardT = 0, from = null, aim = 0, leave = false, topsOn = false;
  let noteAt = 0, noteWas = '';
  const lap = { on: false, t: 0, turn: 0, a: 0, best: null, noteAt: 0, x: 0, z: 0, last: '', lastTill: 0 };
  try { const b = +localStorage.getItem(LAP_KEY); if (b > 0) lap.best = b; } catch { /* private mode */ }

  // The map's baked outline of the tower (the podium's, r 25, with the head's roofs up to 199 m over parts of it, 0.5 to
  // 1.3 m out from the storey's glass) held cars off the glass (Martin 30 Nov: "allow to drive more inside to the wall").
  // Freed only round the glass, it left a pocket in the outline that drew a car in through the storey's wall and held
  // it there (Martin 1 Dec: "got stuck when driving too close to the inner side"). So the whole outline inside the
  // podium's wall is freed (r 23.4: a square in the middle and 16 boxes round it, their corners inside the
  // podium's wall), and the bridge's strip out past the podium to the lift,
  // so nothing up here is in the outline: the storey's wall, the rail and the lift's walls hold the car, and the
  // podium's own wall (teletorn.js) the cars below. Freed here at the start, before the tower's squares are in, so a
  // square pays for it as it loads, in steps (freed inside the build it was a 185 ms stand-still on the Pirita lap).
  world.addFree([
    { x: TOWER[0], z: TOWER[1], yaw: 0, hx: 16.5, hz: 16.5 },
    ...Array.from({ length: 16 }, (_, k) => {
      const t = ((k + 0.5) / 16) * Math.PI * 2, cx = Math.cos(t), cz = Math.sin(t);
      return { x: TOWER[0] + cx * 19.2, z: TOWER[1] + cz * 19.2, yaw: yawOf(-cz, cx), hx: 4.75, hz: 4.2 };   // r 15..23.4
    }),
    { x: TOWER[0] + U[0] * 24.25, z: TOWER[1] + U[1] * 24.25, yaw: YAW_U, hx: 5.25, hz: HW + 1 },
  ]);
  function* build() {
    g = world.heightAt(TOWER[0], TOWER[1]);
    gL = -Infinity;
    for (const a of [-1, 0, 1]) for (const b of [-1, 0, 1]) gL = Math.max(gL, world.heightAt(LX + U[0] * HL * a + V[0] * HW * b, LZ + U[1] * HL * a + V[1] * HW * b));
    base = gL + DECK;
    H = g + TERRACE - base;
    const TOP = g + TERRACE;
    const p = new Parts(), n = new Parts();         // what is lit, and the neon (light of its own)
    const at = (a, b) => [LX + U[0] * a + V[0] * b, LZ + U[1] * a + V[1] * b];   // along U, across V from the lift's middle
    // (nothing holds it up, Martin 29 Nov: "remove the scaffolding ... a lift going up and down with nothing holding
    // it": the platform rides in its column of light; where it rests, a cyan outline on the ground)
    for (const sg of [-1, 1]) {
      const [ax, az] = at(sg * (HL + 0.3), 0), [bx, bz] = at(0, sg * (HW + 0.3));
      n.box(0.12, 0.05, 2 * HW + 0.72, COL.cyan, ax, gL + 0.03, az, YAW_U);
      n.box(2 * HL + 0.72, 0.05, 0.12, COL.cyan, bx, gL + 0.03, bz, YAW_U);
    }
    // ---- the bridge to the terrace, from the rail to the lift's inner side: deck, glass sides, cyan edges
    const b0 = TER_OUT - 1.2, b1 = R - HL, bm = (b0 + b1) / 2, bl = b1 - b0;
    {
      const [x, z] = at(-(R - bm), 0);
      p.box(bl, 0.5, 2 * HW + 0.5, COL.white, x, TOP - 0.25, z, YAW_U);
      p.box(bl - 0.6, 0.9, 2 * HW - 1, COL.under, x, TOP - 0.95, z, YAW_U);
      // (its glass sides from where their walls start, past the rail's flared ends: the terrace's outer line passes inside)
      const g0 = SIDE0, gm = (g0 + b1) / 2, gl = b1 - g0;
      for (const s of [-1, 1]) {
        const [sx, sz] = at(-(R - gm), s * (HW + 0.12));
        p.box(gl, 1.0, 0.06, COL.glass, sx, TOP + 0.55, sz, YAW_U);
        p.box(gl, 0.1, 0.16, COL.rail, sx, TOP + 1.1, sz, YAW_U);
        const [nx, nz] = at(-(R - bm), s * (HW + 0.25));
        n.box(bl, 0.06, 0.08, COL.cyan, nx, TOP - 0.05, nz, YAW_U);
        for (let k = 0; k <= 3; k++) { const [px, pz] = at(-(R - g0) + (gl * k) / 3, s * (HW + 0.12)); p.box(0.12, 1.1, 0.12, COL.rail, px, TOP + 0.55, pz); }
      }
    }
    yield 'frame';
    const lit = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    const neon = n.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
    const group = still(new THREE.Group());
    if (lit) { lit.castShadow = shadows; lit.receiveShadow = true; lit.matrixAutoUpdate = false; group.add(lit); }
    if (neon) { neon.matrixAutoUpdate = false; group.add(neon); }
    scene.add(group);
    yield;
    // ---- the column of light round it all, from the ground to well above the terrace
    {
      const ch = TOP + 22 - gL, cr = Math.hypot(HL, HW) + 1.2;
      colMat = new THREE.MeshBasicMaterial({ map: columnTex(), transparent: true, opacity: 1, depthWrite: false, side: THREE.DoubleSide, fog: false, forceSinglePass: true });
      column = new THREE.Mesh(new THREE.CylinderGeometry(cr, cr, ch, 40, 1, true), colMat);
      column.position.set(LX, gL - 0.3 + ch / 2, LZ);
      column.renderOrder = 2;
      column.updateMatrix(); column.matrixAutoUpdate = false;
      scene.add(column);
    }
    yield;
    // ---- height lines (Martin 30 Nov: "add imaginery neon lines every 10m showin how high you are"): a thin neon ring
    // round the column every 10 m over the tower's foot, thicker every 50, cyan low going pink high as the column does,
    // its height in metres on four sides. One mesh and one small picture (256x512) for all of them.
    lines = heightLines(g, gL, Math.hypot(HL, HW) + 1.28, TOP);
    if (lines) { lines.position.set(LX, 0, LZ); lines.updateMatrix(); lines.matrixAutoUpdate = false; scene.add(lines); }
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
    world.addSlab({ x0: TOWER[0] - TER_OUT - FLARE - 1, x1: TOWER[0] + TER_OUT + FLARE + 1, z0: TOWER[1] - TER_OUT - FLARE - 1, z1: TOWER[1] + TER_OUT + FLARE + 1,
      at: (x, z) => { const r = Math.hypot(x - TOWER[0], z - TOWER[1]); return (r <= TER_OUT + 0.5 || (r <= TER_OUT + FLARE + 0.7 && byGap(x, z) && !onBridge(x, z))) && !onBoard(x, z) ? TOP : -Infinity; } });
    {
      // (the bridge is a flat top as the platform is, not a slab: what the map has under it, the fence round the
      // podium and the podium's own wall, would stand on a slab as walls, world.solidTop and wallTop measuring from
      // the floor; a top is no floor to them)
      const [x, z] = at(-(R - b0 + HL) / 2, 0);
      Object.assign(bridge, { x, z, y: TOP, hl: (R - b0 - HL) / 2 + 0.05, hw: HW + 0.3 });
    }
    const solids = [];
    const ring = (r, n, hz, tall) => {
      for (let k = 0; k < n; k++) {
        const t = ((k + 0.5) / n) * Math.PI * 2, cx = Math.cos(t), cz = Math.sin(t);
        solids.push({ x: TOWER[0] + cx * (r + hz), z: TOWER[1] + cz * (r + hz), yaw: yawOf(-cz, cx), hx: (Math.PI * (r + hz)) / n + 0.15, hz, tall });
      }
    };
    // the rail (from the slab, see world.solidTop): a box behind each stretch of its face, overlapping the next a
    // little so the joins are no ends to catch on (physics.js `joined`)
    for (const P of railPieces()) for (let k = 0; k < P.length - 1; k++) {
      const [x0, z0] = P[k], [x1, z1] = P[k + 1], ex = x1 - x0, ez = z1 - z0, l = Math.hypot(ex, ez);
      let nx = ez / l, nz = -ex / l;
      // (out, away from the middle; the short pieces along a side, away from the gap: the way round the rail goes)
      const end = k === 0 ? 1 : k === P.length - 2 ? -1 : 0;
      if (end) { const [qx, qz] = end > 0 ? P[2] : P[P.length - 3], [sx, sz] = end > 0 ? P[1] : P[P.length - 2]; if (nx * (qx - sx) + nz * (qz - sz) < 0) { nx = -nx; nz = -nz; } }
      else if (nx * (x0 + x1) + nz * (z0 + z1) < 0) { nx = -nx; nz = -nz; }
      solids.push({ x: TOWER[0] + (x0 + x1) / 2 + nx * 0.25, z: TOWER[1] + (z0 + z1) / 2 + nz * 0.25, yaw: yawOf(ex / l, ez / l), hx: l / 2 + 0.15, hz: 0.25, tall: 1.15 });
    }
    ring(TER_IN - 0.55, 48, 0.3, 5.2);         // the storey above: its face at the glass (r 13.05, the glass leans 12.75..13.45)
    yield* world.addSolidsSteps(solids);
    // (walls that stop a car only up there, from the inside: the platform's outer end, where the car comes in below,
    // and the sides of the bridge and the platform, from the rail's gap to the outer end)
    {
      // (from 1.7 m out past the rail's line, as the jump board's: further in they stood across the way of a car on the
      // terrace's outer line, which drifts out over the gap, and stopped it dead; the rail's flared ends hold that stretch)
      const [x, z] = at(HL + 0.3, 0), a0 = -(R - SIDE0) + 0.3, a1 = HL + 0.3, am = (a0 + a1) / 2;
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
    // (a terrace lap on the clock: its time and km go to /stats as run 'tower', Martin 10 Dec 2026)
    lapOn: () => lap.on,
    // (the lap given up without a word: another car picked, main.js setCar)
    lapOff() { lap.on = false; },
    info: () => ({ ready, st, h, v, H, base, top: ready ? base + H : null, at: LIFT_AT, u: U, lapBest: lap.best, lapOn: lap.on, lapT: lap.on ? lap.t : null, others: others.filter((o) => o.visible).length }),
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
        if (Math.abs(d) < RAIL_GAP.half + 0.05 && r > TER_OUT - 3) { lap.on = true; lap.t = 0; lap.turn = 0; lap.a = ang; lap.noteAt = 0; lap.lastTill = 0; onLapStart(); }
        return;
      }
      let d = ang - lap.a; d = Math.atan2(Math.sin(d), Math.cos(d));
      lap.a = ang; lap.turn += d; lap.t += dt;
      const now = performance.now();
      if (Math.abs(lap.turn) >= Math.PI * 2) {
        // a lap done: its time stays up for 3 s beside the next lap's clock, which runs from this moment (Martin 1 Dec)
        const t = lap.t, best = !lap.best || t < lap.best;
        if (best) { lap.best = t; try { localStorage.setItem(LAP_KEY, t.toFixed(2)); } catch { /* private mode */ } }
        // (a best that is not the board's record: its gap to it, Martin 1 Dec 2026 "also show the diff to record")
        const top = best ? record() : null, gap = top > 0 && t >= top ? ` +${(t - top).toFixed(2)} TO RECORD` : '';
        lap.last = `LAP ${t.toFixed(2)} S${best ? ` · BEST!${gap}` : ` · BEST ${lap.best.toFixed(2)}`}`;
        lap.lastTill = now + 3000;
        lap.turn -= Math.sign(lap.turn) * Math.PI * 2; lap.t = 0; lap.noteAt = 0;
        onLap(t); onLapStart();
      }
      if (now > lap.noteAt && (Math.abs(lap.turn) > 0.3 || now < lap.lastTill)) {
        lap.noteAt = now + 100;
        note(now < lap.lastTill ? `${lap.last}  ·  NEXT ${lap.t.toFixed(1)}` : `TERRACE LAP ${lap.t.toFixed(1)}`, 600);
      }
    },
    // the lift has the car (main.js turns the camera round it for the view meanwhile)
    carried: () => st === 'board' || st === 'ride',
    // the heading from (x, z) to the tower's middle
    towerYaw: (x, z) => Math.atan2(TOWER[0] - x, -(TOWER[1] - z)),
    // a camera position kept out of the tower: at least this far from its middle
    clear(p, r0 = 26) {
      const dx = p.x - TOWER[0], dz = p.z - TOWER[1], r = Math.hypot(dx, dz);
      if (r < r0 && r > 0.01) { p.x = TOWER[0] + (dx / r) * r0; p.z = TOWER[1] + (dz / r) * r0; }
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
      if (lines && car) lines.visible = Math.hypot(car.x - LX, car.z - LZ) < 1500;
      const want = st === 'ride' ? 0.25 : 1;
      if (colMat && Math.abs(colMat.opacity - want) > 0.01) colMat.opacity += (want - colMat.opacity) * 0.08;
    },
  };
}
