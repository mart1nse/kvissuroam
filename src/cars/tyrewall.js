// Tyre walls that give (Martin, 1 Dec 2026, of the Pirita lap's walls: "make an animation and car reaction for hitting
// the tire walls. Some tires can fly away, the tires slightly displace, car pops up and or sways to the side etc."; the
// Kloostrimetsa and Merivälja walls made deeper "so there is room for it to deform"; the garage puts them back).
//
// Each stack of tyres is a small body of its own: a circle STACK_R round on the ground that a car's outline shoves
// about. A car that meets a stack hands it some of its speed (as one body meeting a much lighter one), the stack slides
// back and into the stacks behind it, which pass the shove on, and every stack slides to a stop on the ground. A stack
// can only go so far back (`room`: the wall's back, where a hard stop behind the last row stands, world.addSolids, so
// a car never goes through): stacks pressed against it are squeezed between the car and the back, and from there the
// tyres are a stiff spring that takes the car's speed into them away fast (JAM_A, JAM_K). A stack hit hard loses its
// top tyres, which fly (`flying`), tumble, bounce and lie where they land; a car that comes by kicks them on.
// The hardest knock of a step throws the end or side of the car that met it up (tyrestacks.js tyreThrow: it rocks on its
// springs, a hard one lifts it off the ground) and, met off its middle, the shove turns the car.
//
// Nothing here draws: src/world/tln/tyredraw.js puts the stacks' and the flying tyres' places into the meshes. The car's
// part runs in the physics step (tyreWallContacts); the stacks' own sliding, the flying tyres and the kicks once a
// frame (tickTyreWalls). Nothing runs while no car is near a wall and nothing of it moves. Only the own car moves them
// (the others' cars do not: the walls are each player's own, until the garage).
import { tyreThrow } from './tyrestacks.js';

export const STACK_R = 0.31;            // m: a stack's radius (a tyre 0.62 m across)
export const TYRE_H = 0.2;              // m: one tyre's height in a stack
const MS = 90;                          // kg: a stack of five tyres (bolted together and to the next, sand in the bottom one)
const E = 0.08;                         // how much a stack bounces off the car
const MU = 6.5;                         // m/s²: a stack sliding on the ground slows this fast
const FLY_V = 5;                        // m/s: a stack shoved faster than this loses its top tyre, more the faster
const POP_V = 7;                        // m/s: a car still going this fast into a squeezed stack pops a tyre off its top
const RUBBER = 0.3;                      // the share of a stack's push that rubs along the car
// (and driven into nose first at more than CRASH_V m/s, such a row costs a share of the rest over the next second or two, as physics.js wallSwing's walls do, or it
// was a hairpin's quickest brake: 1.1 s on the road in an LFA, 30 Dec 2026)
const CRASH_V = 6, CRASH_OWE = 0.5, CRASH_MOST = 10;
const SPRING_YAW = 3.2;                  // rad/s: no quicker round than this off a row that springs
const JAM = 0.03;                       // m: a stack pressed this far past its room is squeezed
const JAM_A = 26, JAM_K = 150;          // m/s² (+ per metre squeezed): what a squeezed stack takes off the car's speed into it
const MOST = 3.2;                       // m: no stack goes further than this from where it stood
const FLY_MAX = 72;                     // flying or lying tyres at once (the oldest lying one is taken for a new one)
const LEAP = 0.38;                      // how much of its fall a loose tyre bounces up again with
const CELL = 2;                         // m: the grid the stacks are found in (by where they stood)
const RC = 0.45;                        // m: the car's outline's corners rounded this much
const NEAR = 1.4;                       // m: stacks that stood closer than this can push each other
// a stack's foot (the outer `foot` m of its radius, where only its bottom tyre stands out under the upper ones set back):
// a car whose outline goes no further in than that rubs the bottom tyre only, which is a cushion, not the wall (Martin
// 9 Dec 2026 of Audru's rallycross, "make it even less impactful when hittin the bottom layer tires"): it takes the car's
// speed into it away at FOOT_A + FOOT_K per metre in (m/s²), a fraction FOOT_RUB of that along its side, throws nothing
// up and shoves no stack; only past the foot does the car meet the whole stack (its upper tyres), as before
// (a car going faster than FOOT_V m/s towards the wall's back, a crash rather than a brush along it, meets the whole stack at
// once, as before: it is stopped as it was. A nose clipping a stack in a bend meets it faster than that along the line
// between them, but not into the wall)
const FOOT_A = 3, FOOT_K = 110, FOOT_RUB = 0.15, FOOT_V = 6;
// A soft wall (`soft`; Martin, 26 Dec 2026, of Ahvenisto's tyre walls under cloth: "make bumping into these kinds of walls soft and make
// them transform"): its bodies are not stacks that part and slide but points of one long thing that gives where it is pushed. A car goes
// into it up to `room`, held back by just what brings it to rest within the room that is left (SOFT_G a little over that), so a hit at any
// speed is a long push and never a stop at once; SOFT_A at least, more the deeper, so a car that only leans on it goes nowhere. It
// rubs along its side (SOFT_RUB of the push, and SOFT_DRAG for the cloth that catches), more than a hard wall does: to lean on it
// through a bend is no way round quicker (tools/soft-wall-test.mjs). A point takes the ones beside it along (`slope` m from one to
// the next at most), comes back a little when the car goes (SOFT_KEEP of it stays, or the wall's own `keep`: the dent), and shakes for a second (`wob`, m).
const SOFT_A = 18, SOFT_K = 1.5, SOFT_G = 1.15, SOFT_RUB = 0.5, SOFT_DRAG = 4, SOFT_KEEP = 0.74, SOFT_BACK = 3.2;
const SOFT_SKIN = 0.03;                 // m: a point this near the car is still held where it is
const SOFT_MOST = 40;                   // points one car touches at once

// stacks: [{ x, z, bx, bz, room, tyres }] where each stood, the way back from the road (unit), how far back it can go
// before it is squeezed, how many tyres high (5, or 4). The order is the wall mesh's (tyredraw.js).
// The tyres: Pirita's (STACK_R round, TYRE_H high, a stack MS kg) unless the wall says otherwise: r, h (m), mass (kg
// a stack), bounce (E), slide (MU, m/s²), most (MOST, m), fly (FLY_V, m/s), pop (POP_V, m/s), side (how much of a car's push along what holds
// it a stack pressed against it still takes: 1, or less for a stack dug into a bank), and `hold` (m/s): a stack too heavy or dug in to be shoved by a
// car going slower into it than that (a big tractor tyre, Audru's rallycross: Martin 7 Dec 2026 "bouncy and will move on
// very hard impact just a bit"): the car bounces off it as off a fixed thing, and only what was over hold moves it,
// `give` of it. rock: how much a light knock throws the car's side up (tyreThrow), 1 as Pirita's; less, the side that
// met it rises less until the hit is a hard one (full at ROCK_FULL m/s). take: how much of the speed a shove hands a
// stack it keeps, 1 as Pirita's; less, the ground holds the rest at once (Rapla's wrapped bundles, which sit on the grass
// in their film: Martin 20 Dec 2026, "do drift around a lot, make them stick more to the ground")
// spring, home, rub: Helsinki Thunder's rows (Martin, 26 Dec 2026: "soft and bouncy and move"). spring: a stack squeezed against the wall behind pushes the car
// off again, up to this many m/s, and `rock` is then its share of every knock; home: how hard its belt pulls a shoved stack back to its place (1/s², against the ground's rub, so a little of the shove stays); rub:
// how much of the push goes into rubbing along the car's side. A stack's own `low`: a street goes over it, so a car that high up is not in it.
// free: stacks bound to nothing, which hop, knock into one another, rock and lose most of their tyres (Martin, 27 Dec 2026, of Biķernieki's: "make tyre
// stacks bounce around, but make them fairly heavy"; tickFree). { hop: how much of a shove's speed goes up, knock: how much two of them bounce off
// each other, back: off a wall, leap: a loose tyre off the ground, most: loose tyres of it at once, boxes: the solid things round it, [x, z, yaw, hx, hz, tall] }.
export function addTyreWall(world, stacks, { name = 'tyre wall', r = STACK_R, h = TYRE_H, mass = MS, bounce = E, slide = MU, most = MOST, fly = FLY_V, pop = POP_V, side = 1, hold = 0, give = 0.1, rock = 1, take = 1, soft = null, spring = 0, home = 0, rub = RUBBER, free = null } = {}) {
  const n = stacks.length;
  const f = () => new Float64Array(n);
  const W = {
    name, n, R: r, H: h, MS: mass, E: bounce, MU: slide, MOST: most, FLY: fly, POP: pop, SIDE: side, hold, give, ROCK: rock, TAKE: take, SPRING: spring, HOME: home, RUBS: rub, low: 0, rx: f(), rz: f(), dx: f(), dz: f(), vx: f(), vz: f(), bx: f(), bz: f(), room: f(), ins: f(), foot: f(),
    lx: f(), lz: f(), tilt: f(), sq: new Float64Array(n).fill(1), sqDent: new Float64Array(n).fill(1), sqx: f(), sqz: f(),
    tyres0: new Int8Array(n), tyres: new Int8Array(n), awake: new Uint8Array(n), dirty: new Uint8Array(n), anyDirty: false,
    wake: [], nbStart: null, nbList: null, gnx: 0, gnz: 0, gstart: null, gitems: null, x0: 0, z0: 0, x1: 0, z1: 0, off: false, touched: false, stamp: 0, seen: new Int32Array(n),
    // (a soft wall's: how far a point may lie from the next, how many times the usual it rubs, what holds which to the next, the shaking, the car against it just now)
    SOFT: soft ? 1 : 0, SKIN: soft ? SOFT_SKIN : 0, SLOPE: soft?.slope || 0, RING: soft?.ring ? 1 : 0, RUB: soft?.rub || 1, KEEP: soft?.keep ?? SOFT_KEEP, link: new Uint8Array(soft ? n : 0), wob: new Float64Array(soft ? n : 0), held: new Uint8Array(soft ? n : 0),
    // (a free one's: how high it is off the ground and how fast it rises, how it is turned, how it rocks)
    FREE: free ? 1 : 0, HOP: free?.hop || 0, KNOCK: free?.knock || 0, BACK: free?.back || 0, LEAP: free?.leap || LEAP, LOOSE: free?.most || FLY_MAX, boxes: boxList(free?.boxes),
    hy: new Float64Array(free ? n : 0), hv: new Float64Array(free ? n : 0), ya: new Float64Array(free ? n : 0), yv: new Float64Array(free ? n : 0), wx: new Float64Array(free ? n : 0), wz: new Float64Array(free ? n : 0),
  };
  let gx0 = Infinity, gz0 = Infinity, gx1 = -Infinity, gz1 = -Infinity;
  stacks.forEach((s, i) => {
    W.rx[i] = s.x; W.rz[i] = s.z; W.bx[i] = s.bx; W.bz[i] = s.bz; W.room[i] = s.room;
    // (ins: how much nearer than the stack's radius a car's outline may come: Audru rallycross's apex stacks, whose upper
    // tyres stand back, let a bumper over the bottom tyre's edge; 0 elsewhere)
    W.ins[i] = s.ins || 0;
    // (foot: how far in from the outline that is left the upper tyres stand, m; 0 (the whole stack at once) elsewhere)
    W.foot[i] = s.foot || 0;
    W.tyres0[i] = W.tyres[i] = s.tyres || 5;
    if (s.low) W.low = 1;
    if (soft) W.link[i] = s.link ? 1 : 0;
    gx0 = Math.min(gx0, s.x); gz0 = Math.min(gz0, s.z); gx1 = Math.max(gx1, s.x); gz1 = Math.max(gz1, s.z);
  });
  W.x0 = gx0; W.z0 = gz0; W.x1 = gx1; W.z1 = gz1;
  // the grid of where they stood
  const nx = Math.floor((gx1 - gx0) / CELL) + 1, nz = Math.floor((gz1 - gz0) / CELL) + 1;
  const start = new Int32Array(nx * nz + 1), cellOf = (i) => Math.floor((W.rz[i] - gz0) / CELL) * nx + Math.floor((W.rx[i] - gx0) / CELL);
  for (let i = 0; i < n; i++) start[cellOf(i) + 1]++;
  for (let k = 0; k < nx * nz; k++) start[k + 1] += start[k];
  const fill = start.slice(0, -1), items = new Int32Array(n);
  for (let i = 0; i < n; i++) items[fill[cellOf(i)]++] = i;
  // (the grid's four values are the wall's own, not an object `{ nx, nz, start, items }` of their own: V8 keeps one
  // shape for every object written with the same first names, and a house front's `{ nx, nz, d, tris }` with fractions
  // in it (houseskin.js), made after a wall, sent `wallContacts` out of its compiled code at every read of `grid.nx`:
  // 7,175 times a lap of Rapla, 2.6 a frame, so the check ran as the slowest code there is and made half of all the
  // new memory of a frame, 15 Dec 2026. What the physics reads every step is a field of a big object of its own or a
  // typed list, never a small object written with names another may begin with. `node tools/fast-code.cjs` holds it.)
  W.gnx = nx; W.gnz = nz; W.gstart = start; W.gitems = items;
  // each stack's neighbours (by where they stood), for the shove passed on
  const nb = [];
  for (let i = 0; i < n; i++) {
    const list = [], c = Math.floor((W.rx[i] - gx0) / CELL), r = Math.floor((W.rz[i] - gz0) / CELL);
    for (let q = Math.max(0, r - 1); q <= Math.min(nz - 1, r + 1); q++) for (let p = Math.max(0, c - 1); p <= Math.min(nx - 1, c + 1); p++) {
      const k = q * nx + p;
      for (let j = start[k]; j < start[k + 1]; j++) { const o = items[j]; if (o !== i && Math.hypot(W.rx[o] - W.rx[i], W.rz[o] - W.rz[i]) < NEAR) list.push(o); }
    }
    nb.push(list);
  }
  W.nbStart = new Int32Array(n + 1);
  for (let i = 0; i < n; i++) W.nbStart[i + 1] = W.nbStart[i] + nb[i].length;
  W.nbList = Int32Array.from(nb.flat());
  (world.tyreWalls ||= []).push(W);
  return W;
}

// solid boxes as one plain list, seven figures each: middle, its way along (cos, sin), half its length and depth, how tall
function boxList(list) {
  const B = new Float64Array(list ? list.length * 7 : 0);
  for (let k = 0, o = 0; o < B.length; k++, o += 7) { const [x, z, yaw, hx, hz, tall] = list[k]; B[o] = x; B[o + 1] = z; B[o + 2] = Math.cos(yaw); B[o + 3] = Math.sin(yaw); B[o + 4] = hx; B[o + 5] = hz; B[o + 6] = tall; }
  return B;
}
// how far (x, z) is from box o of such a list (under 0: in it); (boxX, boxZ) the way out of it
let boxX = 0, boxZ = 0;
function fromBox(B, o, x, z) {
  const ex = x - B[o], ez = z - B[o + 1], c = B[o + 2], s = B[o + 3], u = ex * c - ez * s, v = ex * s + ez * c, ou = Math.abs(u) - B[o + 4], ov = Math.abs(v) - B[o + 5];
  let nu = 0, nv = 0, d;
  if (ou > 0 && ov > 0) { d = Math.sqrt(ou * ou + ov * ov); nu = (u < 0 ? -ou : ou) / d; nv = (v < 0 ? -ov : ov) / d; }
  else if (ou > ov) { d = ou; nu = u < 0 ? -1 : 1; } else { d = ov; nv = v < 0 ? -1 : 1; }
  boxX = nu * c + nv * s; boxZ = -nu * s + nv * c;
  return d;
}
// how far a stack r round at (x, z) can go along (bx, bz) before one of `boxes` stops it, `most` at the furthest
export function roomTo(boxes, x, z, bx, bz, r, most) {
  const B = boxList(boxes);
  let room = most;
  for (let o = 0; o < B.length; o += 7) {
    const d0 = Math.min(r, fromBox(B, o, x, z));               // (one it leans on already: no deeper)
    for (let s = 0.02; s < room; s += 0.02) if (fromBox(B, o, x + bx * s, z + bz * s) < d0 - 0.005) { room = s - 0.02; break; }
  }
  return room;
}

// the tyres in the air or lying about, of every wall: { x, y, z, vx, vy, vz, ax, az (the axis it tumbles round), ang,
// spin, yaw, lying, wall, stack (whose paint it has), t (when it last moved) }
export const flying = [];
let clock = 0;

const wake = (W, i) => { if (!W.awake[i]) { W.awake[i] = 1; W.wake.push(i); } W.dirty[i] = 1; W.anyDirty = true; };

// how far the stack's place is past its room, after a push: the push it could not take
function clampRoom(W, i) {
  const back = W.dx[i] * W.bx[i] + W.dz[i] * W.bz[i];
  let over = 0;
  if (back > W.room[i]) { over = back - W.room[i]; W.dx[i] -= W.bx[i] * over; W.dz[i] -= W.bz[i] * over; }
  const d = Math.hypot(W.dx[i], W.dz[i]);
  if (d > W.MOST) { W.dx[i] *= W.MOST / d; W.dz[i] *= W.MOST / d; }
  return over;
}

// a tyre off the top of stack i, thrown at (vx, vy, vz)
function launch(world, W, i, vx, vy, vz) {
  if (W.tyres[i] <= 1) return false;
  let slot = null;
  if (flying.length >= W.LOOSE) {
    // (the one lying longest goes)
    let old = -1, t = Infinity;
    for (let k = 0; k < flying.length; k++) if (flying[k].lying && flying[k].t < t) { t = flying[k].t; old = k; }
    if (old < 0) return false;
    slot = flying[old];
  }
  const top = W.tyres[i] - 0.5;
  W.tyres[i]--;
  wake(W, i);
  const x = W.rx[i] + W.dx[i], z = W.rz[i] + W.dz[i];
  const a = Math.random() * Math.PI * 2;
  const T = slot || {};
  Object.assign(T, {
    x, y: world.heightAt(x, z) + top * W.H, z, vx, vy, vz, ax: Math.cos(a), az: Math.sin(a), ang: 0,
    spin: (Math.random() < 0.5 ? -1 : 1) * (4 + Math.random() * 8), yaw: Math.random() * 6.283, lying: false, wall: W, stack: i, t: clock, landed: 0, slot: -1, drawn: -1, kickT: undefined,
  });
  if (!slot) flying.push(T);
  return true;
}

// ---- the car against the stacks: in the physics step, after the car has moved and been put clear of the solid things.
// wv: [vx, vz] the car's velocity on the map, changed here; m its mass. (fx, fz) its forward, (rx, rz) its right.
const tmpHit = { v: 0, r: 0, px: 0, py: 0, f: 0, s: 0 };
const ROCK_FULL = 20;
const softI = new Int32Array(SOFT_MOST), softV = new Float64Array(SOFT_MOST * 5);      // (the points of a soft wall the car is in: n, its own point, how deep)
let softN = 0, softHit = 0, softX = 0, softY = 0;
export function tyreWallContacts(world, car, fx, fz, rx, rz, hl, hwid, m, dt, wv) {
  const walls = world.tyreWalls;
  tmpHit.v = 0; tmpHit.r = 0; tmpHit.f = 0; tmpHit.s = 0; softHit = 0;
  for (let k = 0; k < walls.length; k++) {
    if (walls[k].off) continue;
    wallContacts(walls[k], world, car, fx, fz, rx, rz, hl, hwid, m, dt, wv);
    if (softN > 0) softPush(walls[k], car, fx, fz, rx, rz, m, dt, wv);
  }
  if (softHit > 0) softFelt(car, hl, hwid);
  // (a bottom tyre rubbed: felt as a kerb's light knock, heard as a soft thump from a firm one)
  if (tmpHit.f > 0 && tmpHit.v === 0) {
    car.kerbHit = Math.max(car.kerbHit || 0, Math.min(0.4, 0.1 + tmpHit.f * 0.06));
    car.tyreWallHit = Math.max(car.tyreWallHit || 0, tmpHit.f * 0.4);
  }
  if (tmpHit.v > 0) {
    // (the end or side that met them thrown up, as off the FK kart track's rows: softer, tyres give)
    // (off a row that springs once and not at every step it goes on for, or a brush along it lays the car on its side)
    if (tmpHit.s === 0 || !(car.time - car.swungAt < 0.35)) { tyreThrow(car, tmpHit.r * 0.75, tmpHit.px, tmpHit.py, hl, hwid); if (tmpHit.s > 0) { car.swungAt = car.time; car.tyreV = CRASH_V; } }
    if (tmpHit.s > 0 && tmpHit.v > car.tyreV) { car.wallOwe = Math.min(CRASH_MOST, (car.wallOwe || 0) + CRASH_OWE * (tmpHit.v - car.tyreV)); car.tyreV = tmpHit.v; }
    car.hit = Math.max(car.hit || 0, tmpHit.v * 0.45);
    car.tyreWallHit = Math.max(car.tyreWallHit || 0, tmpHit.v);
  }
}
function wallContacts(W, world, car, fx, fz, rx, rz, hl, hwid, m, dt, wv) {
  const R = W.R, reach = hl + hwid + R + W.MOST;
  if (car.x < W.x0 - reach || car.x > W.x1 + reach || car.z < W.z0 - reach || car.z > W.z1 + reach) return;
  const gnx = W.gnx, gstart = W.gstart, gitems = W.gitems;
  const c0 = Math.max(0, Math.floor((car.x - reach - W.x0) / CELL)), c1 = Math.min(gnx - 1, Math.floor((car.x + reach - W.x0) / CELL));
  const r0 = Math.max(0, Math.floor((car.z - reach - W.z0) / CELL)), r1 = Math.min(W.gnz - 1, Math.floor((car.z + reach - W.z0) / CELL));
  if (W.low && car.hy > world.heightAt(car.x, car.z) + 2) return;
  const iz = car.iz;
  for (let q = r0; q <= r1; q++) for (let c = c0; c <= c1; c++) {
    const cell = q * gnx + c;
    for (let j = gstart[cell]; j < gstart[cell + 1]; j++) {
      const i = gitems[j];
      const px = W.rx[i] + W.dx[i], pz = W.rz[i] + W.dz[i];
      const ex = px - car.x, ez = pz - car.z, Ri = R - W.ins[i] + W.SKIN;
      const lx = ex * fx + ez * fz, ly = ex * rx + ez * rz;
      if (Math.abs(lx) >= hl + Ri || Math.abs(ly) >= hwid + Ri) continue;
      // (a car up in the air over the stack passes over it)
      if (car.airborne && car.hy - 0.11 > world.heightAt(px, pz) + W.tyres[i] * W.H) continue;
      // (the car's outline with rounded corners, RC round: a stack at a corner is met across the corner and goes off
      // to the side, where with square corners a car going along a wall at a slant ploughs the row ahead of its nose)
      const hc = hl - RC, wc = hwid - RC, RR = Ri + RC;
      const cx = Math.max(-hc, Math.min(hc, lx)), cy = Math.max(-wc, Math.min(wc, ly));
      let nlx, nly, pen, ox, oy;
      if (cx !== lx || cy !== ly) {
        const ddx = lx - cx, ddy = ly - cy, d = Math.hypot(ddx, ddy);
        if (d >= RR) continue;
        nlx = ddx / d; nly = ddy / d; pen = RR - d;
        ox = cx + nlx * RC; oy = cy + nly * RC;
      } else {
        // (inside the outline, the car having gone on into a squeezed stack: out through the nearest side that faces
        // the way back into the wall, where it can go; failing that the nearest side)
        const ds = [hc - lx + RR, lx + hc + RR, wc - ly + RR, ly + wc + RR];
        const bl = W.bx[i] * fx + W.bz[i] * fz, br = W.bx[i] * rx + W.bz[i] * rz, dir = [bl, -bl, br, -br];
        let face = -1;
        for (let k = 0; k < 4; k++) if (dir[k] > 0.2 && (face < 0 || ds[k] < ds[face])) face = k;
        if (face < 0) face = ds.indexOf(Math.min(...ds));
        pen = ds[face]; ox = lx; oy = ly;
        if (face === 0) { nlx = 1; nly = 0; ox = hl; }
        else if (face === 1) { nlx = -1; nly = 0; ox = -hl; }
        else if (face === 2) { nlx = 0; nly = 1; oy = hwid; }
        else { nlx = 0; nly = -1; oy = -hwid; }
      }
      // n: from the car to the stack, on the map; o: the car's point that met it, from its middle
      const nx = fx * nlx + rx * nly, nz = fz * nlx + rz * nly;
      const wox = fx * ox + rx * oy, woz = fz * ox + rz * oy;
      if (W.SOFT) {
        if (softN < SOFT_MOST) {
          const o = softN * 5;
          softI[softN++] = i;
          // (a wall of cloth goes back before a car and does not catch its nose: the point out of the way straight into the wall, if there is room)
          const bx = W.bx[i], bz = W.bz[i], s = wayOut(lx, ly, bx * fx + bz * fz, bx * rx + bz * rz, hc, wc, RR);
          if (W.dx[i] * bx + W.dz[i] * bz + s < W.room[i] + 0.3) { softV[o] = bx; softV[o + 1] = bz; softV[o + 2] = fx * outX + rx * outY; softV[o + 3] = fz * outX + rz * outY; softV[o + 4] = s; }
          else { softV[o] = nx; softV[o + 1] = nz; softV[o + 2] = wox; softV[o + 3] = woz; softV[o + 4] = pen; }
        }
        continue;
      }
      const ft = W.hold ? 0 : W.foot[i];
      if (ft > 0) {
        const pvx = wv[0] - car.yawRate * woz, pvz = wv[1] + car.yawRate * wox;
        const vn = (pvx - W.vx[i]) * nx + (pvz - W.vz[i]) * nz, vb = pvx * W.bx[i] + pvz * W.bz[i];
        if (pen <= ft && vb < FOOT_V) {
          // over the bottom tyre only: a cushion (the stack stays, leant a touch)
          if (vn <= 0) continue;
          const rn = wox * nz - woz * nx, k = 1 / m + (rn * rn) / iz;
          const J = Math.min(vn / k, m * (FOOT_A + FOOT_K * pen) * dt);
          wv[0] -= (J * nx) / m; wv[1] -= (J * nz) / m;
          car.yawRate -= (rn * J) / iz;
          const tx = -nz, tz = nx, vt = (pvx - W.vx[i]) * tx + (pvz - W.vz[i]) * tz, rt = wox * tz - woz * tx;
          const jt = Math.sign(vt) * Math.min(Math.abs(vt) / (1 / m + (rt * rt) / iz), FOOT_RUB * J);
          wv[0] -= (jt * tx) / m; wv[1] -= (jt * tz) / m;
          car.yawRate -= (rt * jt) / iz;
          W.tilt[i] = Math.max(W.tilt[i], Math.min(0.03, vn * 0.008));
          wake(W, i);
          W.touched = true;
          if (vn > tmpHit.f) tmpHit.f = vn;
          continue;
        }
        pen -= ft;
      }
      // the stack out of the car's way, as far as its room lets it (a stack that holds: the car out of its way)
      let over = 0;
      if (W.hold) { car.x -= nx * pen; car.z -= nz * pen; }
      else {
        W.dx[i] += nx * pen; W.dz[i] += nz * pen; over = clampRoom(W, i);
        // (a stack already against what holds it: its foot squashed, the car meets it where it did without one)
        if (ft > 0 && over > 0) { W.dx[i] += nx * ft; W.dz[i] += nz * ft; over += clampRoom(W, i); }
        // (against what holds it, a stack that is firm (side < 1) hardly slides along it out of the car's way either)
        if (over > 0 && W.SIDE < 1) {
          const bk = nx * W.bx[i] + nz * W.bz[i], k2 = (1 - W.SIDE) * pen;
          W.dx[i] -= (nx - W.bx[i] * bk) * k2; W.dz[i] -= (nz - W.bz[i] * bk) * k2;
        }
      }
      wake(W, i);
      W.touched = true;
      const pvx = wv[0] - car.yawRate * woz, pvz = wv[1] + car.yawRate * wox;
      const vn = (pvx - W.vx[i]) * nx + (pvz - W.vz[i]) * nz;
      if (over > JAM) {
        // squeezed between the car and the wall's back: drawn pressed in along n
        const s = Math.max(0.5, 1 - over / (2 * R));
        if (s < W.sq[i]) { W.sq[i] = s; W.sqx[i] = nx; W.sqz[i] = nz; }
      }
      if (vn <= 0) {
        if (over > JAM && vn > -W.SPRING) springOff(W, car, nx, nz, wox, woz, over, vn, m, dt, wv);
        continue;
      }
      const rn = wox * nz - woz * nx, k = 1 / m + (rn * rn) / iz;
      let J;
      if (over > JAM) {
        // a squeezed stack: the tyres a stiff spring, taking the car's speed into them away (the stack keeps still)
        J = Math.min(vn / k, m * (JAM_A + JAM_K * over) * dt);
        if (vn > W.POP && W.tyres[i] > 2 && Math.random() < 0.25) launch(world, W, i, wv[0] * 0.4 + nx * 2 + (Math.random() - 0.5) * 2, 3 + vn * 0.25 + Math.random() * 2, wv[1] * 0.4 + nz * 2 + (Math.random() - 0.5) * 2);
      } else if (W.hold) {
        // (a stack that holds: the car bounces off it as off a fixed thing; only a hit harder than hold moves it a little)
        J = ((1 + W.E) * vn) / k;
        const dv = Math.max(0, vn - W.hold) * W.give;
        if (dv > 0) { W.vx[i] += nx * dv; W.vz[i] += nz * dv; W.tilt[i] = Math.max(W.tilt[i], Math.min(0.08, dv * 0.04)); }
      } else {
        J = ((1 + W.E) * vn) / (1 / W.MS + k);
        const dv = (J / W.MS) * W.TAKE;
        W.vx[i] += nx * dv; W.vz[i] += nz * dv;
        // (leant over by the shove, and left leaning a little)
        W.tilt[i] = Math.max(W.tilt[i], Math.min(0.16, dv * 0.022));
        if (W.FREE) hop(W, i, nx, nz, dv);
        // shoved hard: its top tyres fly, with it and up
        if (dv > W.FLY) {
          const nfly = W.FREE ? Math.min(4, 1 + Math.floor((dv - W.FLY) / 3)) : Math.min(3, 1 + Math.floor((dv - W.FLY) / 6));
          for (let t = 0; t < nfly; t++) {
            if (t && Math.random() < 0.4) continue;
            const sp = (0.55 + Math.random() * 0.6) * (W.FREE ? Math.min(0.75, 9 / dv) : 1);        // (a free stack's are heavy: a car at 160 throws them some 20 m)
            launch(world, W, i, W.vx[i] * sp + (Math.random() - 0.5) * 2.5, 1.8 + (W.FREE ? Math.min(dv, 16) : dv) * (0.18 + Math.random() * 0.12), W.vz[i] * sp + (Math.random() - 0.5) * 2.5);
          }
        }
      }
      // the push on the car: back along n, through the point that met it (it turns a car met off its middle)
      wv[0] -= (J * nx) / m; wv[1] -= (J * nz) / m;
      car.yawRate -= (rn * J) / iz;
      // the tyres' rubber along the car's side: some of its speed along them
      const tx = -nz, tz = nx, vt = (pvx - W.vx[i]) * tx + (pvz - W.vz[i]) * tz, rt = wox * tz - woz * tx;
      const jt = Math.sign(vt) * Math.min(Math.abs(vt) / (1 / m + (rt * rt) / iz), W.RUBS * J);
      wv[0] -= (jt * tx) / m; wv[1] -= (jt * tz) / m;
      car.yawRate -= (rt * jt) / iz;
      if (W.SPRING > 0) car.yawRate = Math.max(-SPRING_YAW, Math.min(SPRING_YAW, car.yawRate));
      if (over <= JAM && !W.hold) { W.vx[i] += (tx * jt) / W.MS * 0.5 * W.TAKE; W.vz[i] += (tz * jt) / W.MS * 0.5 * W.TAKE; }
      if (vn > tmpHit.v) tmpHit.v = vn;
      const vr = W.SPRING > 0 ? vn * W.ROCK : W.ROCK < 1 ? vn * (W.ROCK + (1 - W.ROCK) * Math.min(1, vn / ROCK_FULL)) : vn;
      if (vr > tmpHit.r) { tmpHit.r = vr; tmpHit.px = ox; tmpHit.py = oy; tmpHit.s = W.SPRING; }
    }
  }
}

// (a squeezed stack that springs back: the car off it again, as much as it is squeezed)
function springOff(W, car, nx, nz, wox, woz, over, vn, m, dt, wv) {
  const rn = wox * nz - woz * nx, J = Math.min((W.SPRING + vn) / (1 / m + (rn * rn) / car.iz), m * JAM_K * over * dt);
  wv[0] -= (J * nx) / m; wv[1] -= (J * nz) / m;
  car.yawRate -= (rn * J) / car.iz;
}

// how far a point at (x, y) in the car's own frame is from out of its outline (hc by wc, rounded by r) along (bx, by); (outX, outY) where it leaves it
let outX = 0, outY = 0;
function wayOut(x, y, bx, by, hc, wc, r) {
  const sx = bx > 1e-6 ? (hc + r - x) / bx : bx < -1e-6 ? (-hc - r - x) / bx : 1e9, sy = by > 1e-6 ? (wc + r - y) / by : by < -1e-6 ? (-wc - r - y) / by : 1e9;
  let s = Math.min(sx, sy), qx = x + bx * s, qy = y + by * s;
  if (Math.abs(qx) > hc && Math.abs(qy) > wc) {
    const ex = x - Math.sign(qx) * hc, ey = y - Math.sign(qy) * wc, e = ex * bx + ey * by, k = e * e - ex * ex - ey * ey + r * r;
    s = k > 0 ? Math.max(0, -e + Math.sqrt(k)) : 0; qx = x + bx * s; qy = y + by * s;
  }
  const cx = Math.max(-hc, Math.min(hc, qx)), cy = Math.max(-wc, Math.min(wc, qy)), l = RC / r;
  outX = cx + (qx - cx) * l; outY = cy + (qy - cy) * l;
  return s;
}
// a soft wall's points the car is in, all together: each out of its way, and the car's push shared among them
function softPush(W, car, fx, fz, rx, rz, m, dt, wv) {
  const n = softN, iz = car.iz;
  softN = 0;
  for (let k = 0; k < n; k++) {
    const i = softI[k], o = k * 5, nx = softV[o], nz = softV[o + 1], wox = softV[o + 2], woz = softV[o + 3], pen = softV[o + 4] - SOFT_SKIN;
    W.held[i] = 3;
    if (pen <= 0) continue;
    W.dx[i] += nx * pen; W.dz[i] += nz * pen;
    const room = W.room[i], d = Math.sqrt(W.dx[i] * W.dx[i] + W.dz[i] * W.dz[i]), over = d - room;
    // (at the end of its room the car goes no further)
    if (over > 0) { W.dx[i] *= room / d; W.dz[i] *= room / d; const q = Math.min(0.04, over * Math.min(1, 2 / n)); car.x -= nx * q; car.z -= nz * q; }
    wake(W, i);
    W.touched = true;
    const pvx = wv[0] - car.yawRate * woz, pvz = wv[1] + car.yawRate * wox, vn = pvx * nx + pvz * nz;
    if (vn <= 0) continue;
    const rn = wox * nz - woz * nx, a = SOFT_A * (1 + SOFT_K * Math.min(1, d / room)) + (vn * vn * SOFT_G) / (2 * Math.max(0.03, room - d));
    const J = (over > 0.02 ? vn : Math.min(vn, (a * dt) / n)) / (1 / m + (rn * rn) / iz);
    wv[0] -= (J * nx) / m; wv[1] -= (J * nz) / m;
    car.yawRate -= (rn * J) / iz;
    const tx = -nz, tz = nx, vt = pvx * tx + pvz * tz, rt = wox * tz - woz * tx, av = Math.abs(vt);
    const jt = Math.sign(vt) * Math.min(av / (1 / m + (rt * rt) / iz), W.RUB * (SOFT_RUB * J + ((m * SOFT_DRAG * dt) / n) * Math.min(1, av / 5)));
    wv[0] -= (jt * tx) / m; wv[1] -= (jt * tz) / m;
    car.yawRate -= (rt * jt) / iz;
    W.wob[i] = Math.max(W.wob[i], Math.min(0.075, vn * 0.006 + av * 0.0012));
    if (vn > softHit) { softHit = vn; softX = wox * fx + woz * fz; softY = wox * rx + woz * rz; }
  }
}
// what the car makes of it: a thump, and as it goes in a light rocking on its springs
function softFelt(car, hl, hwid) {
  car.hit = Math.max(car.hit || 0, softHit * 0.25);
  car.tyreWallHit = Math.max(car.tyreWallHit || 0, softHit * 0.8);
  if (softHit > 2.5 && !(car.time - car.softAt < 0.5)) tyreThrow(car, 1.5 + Math.min(4, softHit * 0.12), softX, softY, hl, hwid);
  if (softHit > 1) car.softAt = car.time;
}

// ---- once a frame: the stacks sliding and pushing each other, the tyres flying, a car kicking the lying ones.
// car: the own car (for the kicks), or null. Returns what happened, for the sound: { shoved (fastest stack set going,
// m/s), landed (hardest landing of a flying tyre, m/s), kicked }.
const out = { shoved: 0, landed: 0, kicked: 0 };
export function tickTyreWalls(world, car, dt) {
  out.shoved = out.landed = out.kicked = 0;
  const walls = world.tyreWalls;
  if (!walls) return out;
  dt = Math.min(dt || 0.016, 0.05);
  clock += dt;
  for (let w = 0; w < walls.length; w++) tickWall(walls[w], dt);
  if (flying.length) tickFlying(world, car, dt);
  return out;
}

// (its belt pulling a shoved stack back; nothing where the ground holds it against that)
function drawHome(W, i, dt) {
  const x = W.dx[i], z = W.dz[i], d = Math.sqrt(x * x + z * z), a = W.HOME * d;
  if (a <= W.MU) return;
  W.vx[i] -= (x / d) * a * dt; W.vz[i] -= (z / d) * a * dt;
}

function tickWall(W, dt) {
  const A = W.wake;
  if (!A.length) return;
  if (W.SOFT) { tickSoft(W, dt); return; }
  if (W.FREE) { tickFree(W, dt); return; }
  const R2 = 2 * W.R;
  // (the ones woken in this pass move from the next frame on)
  let end = A.length;
  for (let a = 0; a < end; a++) {
    const i = A[a];
    if (W.HOME > 0) drawHome(W, i, dt);
    const sp = Math.hypot(W.vx[i], W.vz[i]);
    if (sp > out.shoved) out.shoved = sp;
    if (sp > 0) {
      W.dx[i] += W.vx[i] * dt; W.dz[i] += W.vz[i] * dt;
      const over = clampRoom(W, i);
      // (against the back: its speed back is gone)
      if (over > 0) { const vb = W.vx[i] * W.bx[i] + W.vz[i] * W.bz[i]; if (vb > 0) { W.vx[i] -= W.bx[i] * vb; W.vz[i] -= W.bz[i] * vb; } }
      const s2 = Math.hypot(W.vx[i], W.vz[i]), keep = s2 > 0 ? Math.max(0, s2 - W.MU * dt) / s2 : 0;
      W.vx[i] *= keep; W.vz[i] *= keep;
    }
    // into the stacks round it: they part, and the faster passes its speed on along the line between them
    for (let k = W.nbStart[i]; k < W.nbStart[i + 1]; k++) {
      const j = W.nbList[k];
      const ex = W.rx[j] + W.dx[j] - W.rx[i] - W.dx[i], ez = W.rz[j] + W.dz[j] - W.rz[i] - W.dz[i];
      const d = Math.hypot(ex, ez);
      if (d >= R2 - 0.015 || d < 1e-6) continue;
      const nx = ex / d, nz = ez / d, gap = R2 - 0.01 - d;
      // (each takes half the parting, or all of it when the other is against the back)
      W.dx[j] += nx * gap * 0.5; W.dz[j] += nz * gap * 0.5;
      const oj = clampRoom(W, j);
      const give = gap * 0.5 + oj;
      W.dx[i] -= nx * give; W.dz[i] -= nz * give;
      clampRoom(W, i);
      const vn = (W.vx[i] - W.vx[j]) * nx + (W.vz[i] - W.vz[j]) * nz;
      if (vn > 0) {
        const jv = vn * (oj > 0 ? 1.1 : 0.55);
        W.vx[i] -= nx * jv; W.vz[i] -= nz * jv;
        if (oj <= 0) { W.vx[j] += nx * vn * 0.55; W.vz[j] += nz * vn * 0.55; W.tilt[j] = Math.max(W.tilt[j], Math.min(0.12, vn * 0.02)); }
      }
      if (gap > 0.004 || vn > 0) wake(W, j);
    }
    // the stack leaning the way it slides, a little left over; a squeeze easing back to a dent
    const lt = Math.min(0.3, Math.hypot(W.vx[i], W.vz[i]) * 0.06), sp2 = Math.hypot(W.vx[i], W.vz[i]);
    const wantX = sp2 > 0.01 ? (W.vx[i] / sp2) * Math.max(lt, W.tilt[i]) : W.lx[i] !== 0 || W.lz[i] !== 0 ? (W.lx[i] / Math.hypot(W.lx[i], W.lz[i])) * W.tilt[i] : 0;
    const wantZ = sp2 > 0.01 ? (W.vz[i] / sp2) * Math.max(lt, W.tilt[i]) : W.lx[i] !== 0 || W.lz[i] !== 0 ? (W.lz[i] / Math.hypot(W.lx[i], W.lz[i])) * W.tilt[i] : 0;
    const e = 1 - Math.exp(-dt * 9);
    W.lx[i] += (wantX - W.lx[i]) * e; W.lz[i] += (wantZ - W.lz[i]) * e;
    if (W.sq[i] < 1) {
      const dent = 1 - (1 - W.sq[i]) * 0.35;
      if (dent < W.sqDent[i]) W.sqDent[i] = dent;
      W.sq[i] = Math.min(1, W.sq[i] + dt * 0.8);
      if (W.sq[i] > W.sqDent[i]) W.sq[i] = W.sqDent[i];
    }
    W.dirty[i] = 1; W.anyDirty = true;
    // asleep when it has stopped and settled
    if (sp2 < 0.01 && Math.abs(W.lx[i] - wantX) + Math.abs(W.lz[i] - wantZ) < 0.002 && (W.sq[i] >= 1 || W.sq[i] <= W.sqDent[i] + 1e-4)) {
      W.vx[i] = W.vz[i] = 0; W.awake[i] = 0;
      A[a] = A[end - 1]; A[end - 1] = A[A.length - 1]; A.pop(); end--; a--;
    }
  }
}

// a free stack shoved at dv: up off the ground (one that has lost tyres less: what it lost is drawn under the ground), rocking away from the shove, turning
function hop(W, i, nx, nz, dv) {
  if (dv > 1 && W.hy[i] <= 0) W.hv[i] = Math.max(W.hv[i], Math.min(3.4, (dv - 1) * W.HOP) * (W.tyres[i] < W.tyres0[i] ? 0.4 : 1));
  const k = Math.min(3, dv * 0.35);
  W.wx[i] += nx * k; W.wz[i] += nz * k;
  W.yv[i] = Math.max(-7, Math.min(7, W.yv[i] + (Math.random() - 0.5) * Math.min(10, dv * 1.2)));
}
// free stacks: each slides, hops, comes off walls and off whichever other stack it meets, and rocks till it stands still
function tickFree(W, dt) {
  const A = W.wake, R2 = 2 * W.R, B = W.boxes, turnG = Math.exp(-dt * 3.5), turnA = Math.exp(-dt * 0.3);
  let end = A.length;
  for (let a = 0; a < end; a++) {
    const i = A[a];
    if (W.hv[i] !== 0 || W.hy[i] > 0) {
      W.hv[i] -= 9.81 * dt; W.hy[i] += W.hv[i] * dt;
      if (W.hy[i] <= 0) {
        const v = -W.hv[i];
        W.hy[i] = 0;
        if (v > 0.8) { if (v > out.landed) out.landed = v; W.hv[i] = v * 0.36; W.vx[i] *= 0.82; W.vz[i] *= 0.82; W.wx[i] += (Math.random() - 0.5) * v * 0.8; W.wz[i] += (Math.random() - 0.5) * v * 0.8; }
        else W.hv[i] = 0;
      }
    }
    const up = W.hy[i] > 0;
    let sp = Math.sqrt(W.vx[i] * W.vx[i] + W.vz[i] * W.vz[i]);
    if (sp > out.shoved) out.shoved = sp;
    if (sp > 0) {
      W.dx[i] += W.vx[i] * dt; W.dz[i] += W.vz[i] * dt;
      if (clampRoom(W, i) > 0) { const vb = W.vx[i] * W.bx[i] + W.vz[i] * W.bz[i]; if (vb > 0) offWall(W, i, -W.bx[i], -W.bz[i], vb); }
      for (let o = 0; o < B.length; o += 7) {
        const x = W.rx[i] + W.dx[i], z = W.rz[i] + W.dz[i], far = B[o + 4] + B[o + 5] + W.R;
        if (Math.abs(x - B[o]) > far || Math.abs(z - B[o + 1]) > far || W.hy[i] > B[o + 6]) continue;
        const keep = Math.min(W.R, fromBox(B, o, W.rx[i], W.rz[i])), d = fromBox(B, o, x, z);
        if (d >= keep - 0.005) continue;
        W.dx[i] += boxX * (keep - d); W.dz[i] += boxZ * (keep - d);
        const vb = -(W.vx[i] * boxX + W.vz[i] * boxZ);
        if (vb > 0) offWall(W, i, boxX, boxZ, vb);
      }
      sp = Math.sqrt(W.vx[i] * W.vx[i] + W.vz[i] * W.vz[i]);
      if (!up && sp > 0) { const keep = Math.max(0, sp - W.MU * dt) / sp; W.vx[i] *= keep; W.vz[i] *= keep; sp *= keep; }
    }
    if (sp > 0 || W.touched) for (let j = 0; j < W.n; j++) {
      const ex = W.rx[j] + W.dx[j] - W.rx[i] - W.dx[i], ez = W.rz[j] + W.dz[j] - W.rz[i] - W.dz[i];
      if (j === i || ex > R2 || ex < -R2 || ez > R2 || ez < -R2) continue;
      const d = Math.sqrt(ex * ex + ez * ez);
      if (d >= R2 - 0.015 || d < 1e-6 || Math.abs(W.hy[i] - W.hy[j]) > W.H * 4) continue;
      const nx = ex / d, nz = ez / d, gap = R2 - 0.01 - d;
      W.dx[j] += nx * gap * 0.5; W.dz[j] += nz * gap * 0.5;
      const oj = clampRoom(W, j), give = gap * 0.5 + oj;
      W.dx[i] -= nx * give; W.dz[i] -= nz * give;
      clampRoom(W, i);
      const vn = (W.vx[i] - W.vx[j]) * nx + (W.vz[i] - W.vz[j]) * nz;
      if (vn > 0) {
        // (two as heavy as each other; the one against a wall sends it all back)
        const jv = vn * (1 + W.KNOCK) * (oj > 0 ? 1 : 0.5);
        W.vx[i] -= nx * jv; W.vz[i] -= nz * jv;
        if (oj <= 0) { W.vx[j] += nx * jv; W.vz[j] += nz * jv; hop(W, j, nx, nz, jv); }
        if (vn > 1) hop(W, i, -nx, -nz, jv * 0.5);
      }
      if (gap > 0.004 || vn > 0) wake(W, j);
    }
    // it rocks on its foot, leaning the way it slides
    const lean = up || sp < 0.01 ? 0 : Math.min(0.2, sp * 0.05) / sp;
    W.wx[i] += ((W.vx[i] * lean - W.lx[i]) * 70 - W.wx[i] * (up ? 1 : 5)) * dt; W.wz[i] += ((W.vz[i] * lean - W.lz[i]) * 70 - W.wz[i] * (up ? 1 : 5)) * dt;
    W.lx[i] += W.wx[i] * dt; W.lz[i] += W.wz[i] * dt;
    const l = Math.sqrt(W.lx[i] * W.lx[i] + W.lz[i] * W.lz[i]);
    if (l > 0.42) { W.lx[i] *= 0.42 / l; W.lz[i] *= 0.42 / l; W.wx[i] *= 0.5; W.wz[i] *= 0.5; }
    W.ya[i] += W.yv[i] * dt; W.yv[i] *= up ? turnA : turnG;
    if (W.sq[i] < 1) W.sq[i] = Math.min(1, W.sq[i] + dt * 2.5);
    W.dirty[i] = 1; W.anyDirty = true;
    if (sp < 0.01 && !up && W.hv[i] === 0 && l < 0.006 && Math.abs(W.wx[i]) + Math.abs(W.wz[i]) < 0.05 && Math.abs(W.yv[i]) < 0.05 && W.sq[i] >= 1) {
      W.vx[i] = W.vz[i] = W.lx[i] = W.lz[i] = W.wx[i] = W.wz[i] = W.yv[i] = W.tilt[i] = 0; W.awake[i] = 0;
      A[a] = A[end - 1]; A[end - 1] = A[A.length - 1]; A.pop(); end--; a--;
    }
  }
  W.touched = false;
}
// (off a wall that faces (nx, nz), met at vb)
function offWall(W, i, nx, nz, vb) {
  const k = vb * (1 + (vb > 0.6 ? W.BACK : 0));
  W.vx[i] += nx * k; W.vz[i] += nz * k;
  if (vb > 1) hop(W, i, nx, nz, vb * 0.5);
}

// a soft wall's points: the ones beside a pushed one come along with it, all of it eases back to its dent
function follow(W, j, i) {
  const ex = W.dx[j] - W.dx[i], ez = W.dz[j] - W.dz[i], e = Math.sqrt(ex * ex + ez * ez);
  if (e <= W.SLOPE || W.dx[j] * W.dx[j] + W.dz[j] * W.dz[j] <= W.dx[i] * W.dx[i] + W.dz[i] * W.dz[i]) return false;
  const k = 1 - W.SLOPE / e;
  W.dx[i] += ex * k; W.dz[i] += ez * k;
  const d = Math.sqrt(W.dx[i] * W.dx[i] + W.dz[i] * W.dz[i]);
  if (d > W.room[i]) { W.dx[i] *= W.room[i] / d; W.dz[i] *= W.room[i] / d; }
  W.wob[i] = Math.max(W.wob[i], W.wob[j] * 0.7);
  wake(W, i);
  return true;
}
function tickSoft(W, dt) {
  const A = W.wake;
  let lo = W.n, hi = -1;
  for (let a = 0; a < A.length; a++) { if (A[a] < lo) lo = A[a]; if (A[a] > hi) hi = A[a]; }
  for (let i = lo; i + 1 < W.n; i++) if (!(W.link[i] && follow(W, i, i + 1)) && i >= hi) break;
  for (let i = hi; i > 0; i--) if (!(W.link[i - 1] && follow(W, i, i - 1)) && i <= lo) break;
  // (a wall that gives all round: its last point is its first one's neighbour)
  if (W.RING === 1 && A.length > 0) { follow(W, 0, W.n - 1); follow(W, W.n - 1, 0); }
  const back = 1 - Math.exp(-dt * SOFT_BACK), calm = Math.exp(-dt * 3);
  for (let a = 0; a < A.length; a++) {
    const i = A[a];
    // (lx, lz: where it comes to rest)
    const d2 = W.dx[i] * W.dx[i] + W.dz[i] * W.dz[i], r2 = W.lx[i] * W.lx[i] + W.lz[i] * W.lz[i];
    if (d2 * W.KEEP * W.KEEP > r2) { W.lx[i] = W.dx[i] * W.KEEP; W.lz[i] = W.dz[i] * W.KEEP; }
    W.wob[i] *= calm;
    let rest = false;
    // (a car that stands against it holds it where it is)
    if (W.held[i] > 0) { W.held[i]--; if (W.wob[i] < 0.002) continue; }
    else {
      const ex = W.lx[i] - W.dx[i], ez = W.lz[i] - W.dz[i];
      W.dx[i] += ex * back; W.dz[i] += ez * back;
      rest = ex * ex + ez * ez < 4e-6 && W.wob[i] < 0.002;
    }
    W.dirty[i] = 1; W.anyDirty = true;
    if (rest) { W.dx[i] = W.lx[i]; W.dz[i] = W.lz[i]; W.wob[i] = 0; W.awake[i] = 0; A[a] = A[A.length - 1]; A.pop(); a--; }
  }
}

function tickFlying(world, car, dt) {
  let fxc = 0, fzc = 0, rxc = 0, rzc = 0, cvx = 0, cvz = 0, cs = 0;
  if (car) {
    fxc = Math.sin(car.yaw); fzc = -Math.cos(car.yaw); rxc = Math.cos(car.yaw); rzc = Math.sin(car.yaw);
    cvx = car.vx * fxc + car.vy * rxc; cvz = car.vx * fzc + car.vy * rzc; cs = Math.hypot(cvx, cvz);
  }
  const hl = car ? (car.halfLen || 2.2) + 0.3 : 0, hw = car ? (car.halfWid || 0.9) + 0.3 : 0;
  for (const T of flying) {
    // a car coming through kicks it on (a tyre lying or still low)
    if (car && cs > 1.5) {
      const ex = T.x - car.x, ez = T.z - car.z, ax = ex * fxc + ez * fzc, ay = ex * rxc + ez * rzc;
      if (Math.abs(ax) < hl && Math.abs(ay) < hw && T.y < (car.y ?? T.y) + 0.9 && (T.lying || T.kickT === undefined || clock - T.kickT > 0.3)) {
        const side = ay >= 0 ? 1 : -1, k = 0.7 + Math.random() * 0.4;
        T.vx = cvx * k + rxc * side * (1 + cs * 0.12); T.vz = cvz * k + rzc * side * (1 + cs * 0.12);
        T.vy = 1.2 + Math.min(cs, 25) * 0.12 + Math.random();
        T.spin = (Math.random() < 0.5 ? -1 : 1) * (5 + Math.random() * 8);
        T.lying = false; T.kickT = clock; T.t = clock;
        out.kicked = Math.max(out.kicked, cs);
      }
    }
    if (T.lying) continue;
    T.vy -= 9.81 * dt;
    T.x += T.vx * dt; T.y += T.vy * dt; T.z += T.vz * dt;
    T.ang += T.spin * dt;
    const g = world.heightAt(T.x, T.z) + T.wall.H / 2;
    if (T.wall.FREE) tyreOffWalls(T, g);
    if (T.y < g) {
      T.y = g;
      if (T.vy < -1.4) {
        // a bounce: rubber, it comes up again a little and skids on
        out.landed = Math.max(out.landed, -T.vy);
        T.vy = -T.vy * T.wall.LEAP; T.vx *= 0.72; T.vz *= 0.72; T.spin *= 0.55; T.landed++;
      } else {
        T.vy = 0;
        const s = Math.hypot(T.vx, T.vz), keep = s > 0 ? Math.max(0, s - 5 * dt) / s : 0;
        T.vx *= keep; T.vz *= keep;
        // it falls flat: the nearest flat way round
        const flat = Math.round(T.ang / Math.PI) * Math.PI;
        T.ang += (flat - T.ang) * (1 - Math.exp(-dt * 10));
        T.spin *= Math.exp(-dt * 6);
        if (s < 0.15 && Math.abs(flat - T.ang) < 0.02) { T.ang = flat; T.vx = T.vz = 0; T.lying = true; }
      }
    }
    // (into deep water: gone under)
    if (T.y < -50) { T.lying = true; T.y = -100; }
    T.t = clock;
  }
}

// a loose tyre off the solid things round its stacks, while it is no higher than they are
function tyreOffWalls(T, g) {
  const B = T.wall.boxes, r = 0.28;
  for (let o = 0; o < B.length; o += 7) {
    const far = B[o + 4] + B[o + 5] + r;
    if (Math.abs(T.x - B[o]) > far || Math.abs(T.z - B[o + 1]) > far || T.y - g > B[o + 6]) continue;
    const d = fromBox(B, o, T.x, T.z);
    if (d >= r) continue;
    const q = Math.min(r - d, 0.1), vb = -(T.vx * boxX + T.vz * boxZ);        // (out again a little a frame: one that began in the fence is not thrown)
    T.x += boxX * q; T.z += boxZ * q;
    if (vb > 0) { T.vx += boxX * vb * 1.45; T.vz += boxZ * vb * 1.45; if (vb > 1.5) T.spin = -T.spin; if (vb > out.landed) out.landed = vb; }
  }
}

// the garage: every stack back where it stood, whole, and no tyres about
// (only: one of them alone. A wall that is `off` is not there: no car meets it, Ahvenisto's rows for its rallycross)
export function mendTyreWalls(world, only = null) {
  for (const W of only ? [only] : world.tyreWalls || []) {
    for (let i = 0; i < W.n; i++) {
      if (W.dx[i] === 0 && W.dz[i] === 0 && W.tyres[i] === W.tyres0[i] && W.sq[i] === 1 && W.lx[i] === 0 && W.lz[i] === 0 && W.tilt[i] === 0) continue;
      W.dx[i] = W.dz[i] = W.vx[i] = W.vz[i] = W.lx[i] = W.lz[i] = W.tilt[i] = 0;
      W.sq[i] = W.sqDent[i] = 1; W.tyres[i] = W.tyres0[i]; W.awake[i] = 0;
      W.dirty[i] = 1; W.anyDirty = true;
    }
    W.wake.length = 0;
    if (W.FREE) { W.hy.fill(0); W.hv.fill(0); W.ya.fill(0); W.yv.fill(0); W.wx.fill(0); W.wz.fill(0); W.awake.fill(0); }
    if (W.SOFT) { W.wob.fill(0); W.held.fill(0); W.awake.fill(0); }
  }
  if (!only) flying.length = 0;
}

// the loose tyres `gone(T)` says yes to picked up
export function pickUpTyres(gone) {
  let n = 0;
  for (let k = 0; k < flying.length; k++) if (!gone(flying[k])) flying[n++] = flying[k];
  const had = flying.length - n;
  flying.length = n;
  return had;
}
// A lap's road swept as its clock starts (Martin, 29 Dec 2026, of rallycross tyres on a circuit's start straight: "if circuit timed lap starts remove
// the tires"): loose tyres lying where on(x, z) says yes are picked up, and stacks shoved there stand where they stood again, whole. All else stays as the car left it.
export function sweepTyres(world, on) {
  let n = pickUpTyres((T) => on(T.x, T.z));
  for (const W of world.tyreWalls || []) {
    if (W.off || W.SOFT) continue;
    for (let i = 0; i < W.n; i++) {
      if ((W.dx[i] === 0 && W.dz[i] === 0) || !on(W.rx[i] + W.dx[i], W.rz[i] + W.dz[i]) || on(W.rx[i], W.rz[i])) continue;
      W.dx[i] = W.dz[i] = W.vx[i] = W.vz[i] = W.lx[i] = W.lz[i] = W.tilt[i] = 0;
      W.sq[i] = W.sqDent[i] = 1; W.tyres[i] = W.tyres0[i];
      if (W.FREE) W.hy[i] = W.hv[i] = W.ya[i] = W.yv[i] = W.wx[i] = W.wz[i] = 0;
      W.dirty[i] = 1; W.anyDirty = true; n++;
    }
  }
  return n;
}

// (for the tools)
export function tyreWallInfo(world) {
  return (world.tyreWalls || []).map((W) => {
    let moved = 0, most = 0, lost = 0;
    for (let i = 0; i < W.n; i++) { const d = Math.hypot(W.dx[i], W.dz[i]); if (d > 0.02) moved++; most = Math.max(most, d); lost += W.tyres0[i] - W.tyres[i]; }
    return { name: W.name, stacks: W.n, moved, most: +most.toFixed(2), lost, awake: W.wake.length };
  });
}
export const flyingInfo = () => ({ flying: flying.filter((t) => !t.lying).length, lying: flying.filter((t) => t.lying).length });
