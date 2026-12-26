// What stands beside Ahvenisto's rallycross (src/race/ahvrx.json; Martin, 25 Dec 2026, of three recordings of rallycross there in the 1990s: "I think
// the 1995 has some nice glimpses into the track edges and tyres and tapes and posts etcetc. with 1999 giving some more visibility perhaps on
// the short gravel section right after start"): painted lorry tyres along the gravel, stacks of them at the long part's mouth and in the short
// part's bend, tall orange posts in a yellow foot at the bends' insides, heaps of dark earth, a white tape low over the grass, the island's white
// edge, and at both turns a board that says which way the gravel is. All of it by metres along the course and metres off its gravel's edge.
//  - A tyre and a post are small bodies a car shoves (src/cars/tyrewall.js), put back by the garage: copies, one piece a stretch, their near shape
//    from the car's surroundings on. The rest is laid into the weekend's merged pieces (life.js `put`).
//  - Nothing that a car meets stands on the gravel, within 3 m of the timed lap's edge or on the drift course: `clear`, for whatever the lists say.
import * as THREE from 'three';
import COURSE from '../../race/ahvrx.json';
import AHVENISTO from '../../race/ahvenisto.json';
import DRIFT from './ahvenisto-drift.json';
import { addTyreWall, mendTyreWalls, tickTyreWalls } from '../../cars/tyrewall.js';
import { haze } from '../../still.js';
import { jobs } from '../../jobs.js';
import { PIECE_FX } from '../rpl/grassfx.js';
import { slim } from '../slim.js';
import { within } from './rxground.js';

const Y = 0xecca62, C = 0xefe7cc, R = 0xe08d74, K = 0x43444b, LEFT = 1, RIGHT = -1;
// stacks: [the course's metre, side, off, how many high, colour]
const STACKS = [
  // the short gravel's bend, round the post at its inside
  [144, RIGHT, 1.2, 2, R], [147.5, RIGHT, 1.7, 3, K], [156.5, RIGHT, 1.7, 3, K], [160, RIGHT, 1.2, 2, R],
  // the long one's mouth: a slanting row
  [484, LEFT, 0.8, 3, Y], [487, LEFT, 1.0, 2, Y], [490, LEFT, 1.2, 3, R], [493, LEFT, 1.4, 2, Y], [496, LEFT, 1.7, 3, Y], [499, LEFT, 2.0, 2, K],
];
// single ones lying: [side, from, to, a step, how far it strays, off, strays, colours to draw from, one in so many stands on its tread]
const SINGLES = [
  [RIGHT, 100, 140, 6.2, 0.7, 0.85, 0.2, [C, Y, C]], [RIGHT, 163, 172, 5, 0.6, 0.9, 0.2, [C, R]],
  [RIGHT, 513, 574, 5, 0.8, 0.85, 0.25, [C, Y, C, C, Y]], [RIGHT, 576, 642, 5, 0.8, 0.85, 0.25, [R, R, R, K, C]],
  [LEFT, 506, 645, 8.6, 2.6, 1.0, 0.35, [R, R, C, Y, R, K], 7],
];
const POSTS = [[111, RIGHT, 0.8], [152, RIGHT, 1.0], [514, RIGHT, 0.9], [529, RIGHT, 0.9], [560, LEFT, 0.8], [601, RIGHT, 0.8], [641, LEFT, 0.9]];
// what stays: heaps [metre, side, off, size, low], the tape's runs [side, from, to, off], the white edge's, the boards [metre, side, off]
const HEAPS = [[152, RIGHT, 3.4, 0.8, 1], [534, LEFT, 4.6, 1, 0], [571, LEFT, 4.9, 1.1, 0], [590, RIGHT, 4.2, 0.9, 1], [606, LEFT, 4.4, 0.85, 1], [638, LEFT, 4.6, 0.95, 0]];
const TAPES = [[LEFT, 505, 636, 3.1], [RIGHT, 108, 142, 3.0]], EDGES = [[RIGHT, 84, 100, 0.35], [RIGHT, 163, 176, 0.35]], BOARDS = [[96, RIGHT, 1.6], [522, RIGHT, 1.6]];
const TYRE = { r: 0.5, h: 0.28, mass: 85, bounce: 0.12, slide: 9, most: 2.6, side: 0.4, rock: 0.45, take: 0.7, fly: 1e9, pop: 1e9 }, POST = { r: 0.3, h: 0.47, mass: 16, bounce: 0.05, slide: 6, most: 4, side: 0.3, rock: 0, take: 0.9, fly: 1e9, pop: 1e9 };

const P = COURSE.pts, n = P.length, frac = (v) => v - Math.floor(v), hash = (a, b) => frac(Math.sin(a * 127.1 + b * 311.7) * 43758.5453);
// the place `off` metres outside the gravel's edge at metre `m`: [x, z, outwards x, z, along x, z]
function at(m, side, off) {
  const i = Math.floor(m) % n, f = m - Math.floor(m), j = (i + 1) % n, E = side > 0 ? COURSE.L : COURSE.R, mix = (a, b) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
  const e = mix(E[i], E[j]), c = mix(P[i], P[j]), l = Math.hypot(e[0] - c[0], e[1] - c[1]) || 1, ux = (e[0] - c[0]) / l, uz = (e[1] - c[1]) / l, t = [P[j][0] - P[i][0], P[j][1] - P[i][1]], q = Math.hypot(t[0], t[1]) || 1;
  return [e[0] + ux * off, e[1] + uz * off, ux, uz, t[0] / q, t[1] / q];
}
function toLine(x, z, pts, half, close) {
  let best = 1e9;
  for (let k = 0, m = pts.length; k < m - (close ? 0 : 1); k++) {
    const a = pts[k], b = pts[(k + 1) % m], dx = b[0] - a[0], dz = b[1] - a[1], f = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1)));
    best = Math.min(best, Math.hypot(x - a[0] - dx * f, z - a[1] - dz * f) - (half ? half[k] : 0));
  }
  return best;
}
const gravel = [within(COURSE.always), within(COURSE.both)], onIt = (x, z) => gravel[0](x, z) || gravel[1](x, z);
function overIt(x, z, r) { if (onIt(x, z)) return true; for (let k = 0; k < 8; k++) if (onIt(x + r * Math.cos(k * 0.785), z + r * Math.sin(k * 0.785))) return true; return false; }
const clear = (x, z, r) => !overIt(x, z, r + 0.15) && toLine(x, z, AHVENISTO.pts, AHVENISTO.hw, true) - r > 3 && toLine(x, z, DRIFT.mid, null, false) - r > 7;

// every body: { x, z, bx, bz, m, high, c, stand, yaw, lean, tone, W, k }
function bodies() {
  const tyres = [], posts = [];
  const add = (list, m, side, off, r, more) => { const [x, z, bx, bz] = at(m, side, off); if (clear(x, z, r)) list.push({ x, z, bx, bz, m, yaw: 6.283 * hash(m, 1), lean: [(hash(m, 2) - 0.5) * 0.16, (hash(m, 3) - 0.5) * 0.16], tone: 0.86 + 0.26 * hash(m, 4), ...more }); };
  for (const [m, side, off, high, c] of STACKS) add(tyres, m, side, off, 0.5, { high, c, room: 1.6 });
  for (const [side, a, b, step, along, off, across, cols, up] of SINGLES) for (let q = a, k = 0; q <= b; q += step, k++) {
    const m = q + (hash(q, 5) - 0.5) * 2 * along;
    if (STACKS.concat(POSTS).some((s) => s[1] === side && Math.abs(s[0] - m) < 1.6)) continue;
    add(tyres, m, side, off + (hash(q, 6) - 0.5) * 2 * across, 0.5, { high: 1, c: cols[Math.floor(hash(q, 7) * 0.999 * cols.length)], room: 2.4, stand: !!up && k % up === 3 });
  }
  for (const [m, side, off] of POSTS) add(posts, m, side, off, 0.3, { high: 1, c: 0xffffff, room: 3.6 });
  return [tyres, posts];
}

const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _t = new THREE.Quaternion(), _s = new THREE.Vector3(), _n = new THREE.Vector3(), _e = new THREE.Euler(), _c = new THREE.Color(), UP = new THREE.Vector3(0, 1, 0);

// the bodies as the circuit is set up; `lay` draws all of it (from life.js, with its units), `tick` every frame, `mend` in the garage
export function rallycrossSide(world) {
  const [tyres, posts] = bodies(), runs = [];
  for (const [list, from, to, post] of [[tyres, 0, 300], [tyres, 300, 565], [tyres, 565, n], [posts, 0, 300, 1], [posts, 300, n, 1]]) {
    const of = list.filter((T) => T.m >= from && T.m < to);
    if (!of.length) continue;
    const W = addTyreWall(world, of.map((T) => ({ x: T.x, z: T.z, bx: T.bx, bz: T.bz, room: T.room, tyres: T.high })), { name: 'rallycross', ...(post ? POST : TYRE) });
    const x = of.reduce((s, T) => s + T.x, 0) / of.length, z = of.reduce((s, T) => s + T.z, 0) / of.length;
    runs.push({ W, of, post: !!post, x, z, far: Math.max(...of.map((T) => Math.hypot(T.x - x, T.z - z))), im: null, near: null, away: null });
  }
  // body k's j-th tyre now: on its ground, as far as it has been shoved; a post goes over with the first metre
  function pose(R, k, j) {
    const T = R.of[k], W = R.W, dx = W.dx[k], dz = W.dz[k], x = T.x + dx + (j ? (hash(T.m, j + 8) - 0.5) * 0.08 : 0), z = T.z + dz + (j ? (hash(T.m, j + 11) - 0.5) * 0.08 : 0), e = 0.4, h = world.heightAt(x, z);
    _n.set((world.heightAt(x - e, z) - world.heightAt(x + e, z)) / (2 * e) + (R.post ? 0 : T.lean[0] / T.high), 1, (world.heightAt(x, z - e) - world.heightAt(x, z + e)) / (2 * e) + (R.post ? 0 : T.lean[1] / T.high)).normalize();
    _q.setFromUnitVectors(UP, _n);
    let up = j * 0.275 - (R.post ? 0 : 0.03);
    if (R.post) { const go = Math.sqrt(dx * dx + dz * dz), a = Math.min(1.42, go * 1.5); if (a > 0.02) { _q.premultiply(_t.setFromAxisAngle(_n.set(dz / go, 0, -dx / go), a)); up += 0.24 * Math.sin(a); } }
    _q.multiply(_t.setFromAxisAngle(UP, T.yaw + j * 1.3));
    if (T.stand) { _q.multiply(_t.setFromEuler(_e.set(Math.PI / 2 - 0.16, 0, 0))); up = 0.3; }          // (on its tread, two fifths of it sunk into the ground)
    return _m.compose(_p.set(x, h + up, z), _q, _s.setScalar(1));
  }
  function moved(R) {
    R.W.anyDirty = false;
    for (let k = 0, i = 0; k < R.of.length; k++) {
      const high = R.of[k].high;
      if (R.W.dirty[k]) { R.W.dirty[k] = 0; for (let j = 0; j < high; j++) R.im.setMatrixAt(i + j, pose(R, k, j)); }
      i += high;
    }
    R.im.instanceMatrix.needsUpdate = true;
  }
  let clock = 0, thump = -1, bounce = -1, lx = 1e9, lz = 1e9;
  return {
    runs, tyres, posts,
    * lay({ units, put, tip, solid, group, shadows, phone }) {
      if (!units.has('tyre')) return;
      const H = (x, z) => world.heightAt(x, z), mat = new THREE.MeshLambertMaterial({ vertexColors: true }), geo = new Map();
      const shape = (name) => { let g = geo.get(name); if (!g) geo.set(name, (g = plain(units.get(name)))); return g; };
      for (const R of runs) {
        R.away = shape(R.post ? 'whip' : 'tyrefar'); R.near = R.post || phone ? R.away : shape('tyre');
        const im = new THREE.InstancedMesh(R.away, mat, R.of.reduce((s, T) => s + T.high, 0));
        for (let k = 0, i = 0; k < R.of.length; k++) {
          const T = R.of[k];
          for (let j = 0; j < T.high; j++, i++) { im.setMatrixAt(i, pose(R, k, j)); im.setColorAt(i, _c.setHex(T.c).multiplyScalar(R.post ? 1 : T.tone * (0.94 + 0.1 * hash(T.m, j + 14)))); }
          if (jobs.late()) yield;
        }
        im.boundingSphere = new THREE.Sphere(new THREE.Vector3(R.x, H(R.x, R.z) + 0.5, R.z), R.far + 5);
        im.castShadow = shadows; im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = `rallycross ${R.post ? 'posts' : 'tyres'}`;
        im.userData.within = phone ? 130 : R.post ? 260 : 220; im.userData.ahead = true; im.userData.shadowStill = 'now'; haze.inAside(im, false);      // (shoved by a car: its shadow with it at once)
        R.im = im; R.W.anyDirty = true; group.add(im);
        yield;
      }
      lx = 1e9;
      const face = (x, z) => Math.atan2(x, z);                              // (a unit's front looks along it)
      for (const [m, side, off, s, low] of HEAPS) {
        const [x, z, , , tx, tz] = at(m, side, off);
        if (!clear(x, z, 1.6 * s)) continue;
        const yaw = face(-tz, tx) + (hash(m, 1) - 0.5) * 0.7;
        put(low ? 'heaplow' : 'heap', x, z, yaw, 0xffffff, 0, H(x, z) - 0.05, { s, on: (a, b) => H(a, b) - 0.05 });
        solid.push({ x, z, yaw, hx: (low ? 0.9 : 0.75) * s, hz: 0.55 * s });
      }
      // (stakes 3 m apart along the grass, the tape between them; a bay that would come near anything is left out)
      for (const [side, a, b, off] of TAPES) for (let m = a; m + 3 <= b; m += 3) {
        const [x, z] = at(m, side, off), [x1, z1] = at(m + 3, side, off);
        if (![[x, z], [(x + x1) / 2, (z + z1) / 2], [x1, z1]].every((q) => clear(q[0], q[1], 0.1))) continue;
        put('tapebay', x, z, Math.atan2(-(z1 - z), x1 - x), 0xffffff, 0, H(x, z), { tip: [(H(x1, z1) - H(x, z)) * (x1 - x) / 9, (H(x1, z1) - H(x, z)) * (z1 - z) / 9] });
        if (jobs.late()) yield;
      }
      for (const [side, a, b, off] of EDGES) for (let m = a; m + 2 <= b; m += 2) {
        const [x, z] = at(m, side, off), [x1, z1] = at(m + 2, side, off);
        if (toLine((x + x1) / 2, (z + z1) / 2, AHVENISTO.pts, AHVENISTO.hw, true) < 0.9) continue;
        put('whiteedge', x, z, Math.atan2(-(z1 - z), x1 - x), 0xffffff, 0, H(x, z) - 0.02, { tip: [(H(x1, z1) - H(x, z)) * (x1 - x) / 4, (H(x1, z1) - H(x, z)) * (z1 - z) / 4] });
      }
      // (a board looks at who comes along the circuit)
      for (const [m, side, off] of BOARDS) { const [x, z, , , tx, tz] = at(m, side, off); if (clear(x, z, 0.9)) { const yaw = face(-tx, -tz); put('wayboard', x, z, yaw); solid.push({ x, z, yaw, hx: 1.05, hz: 0.06 }); } }
      yield;
    },
    // car: the one that is met; own: the player's (tyrewall.js notes its hits there); sound: src/audio.js
    tick(car, dt, sound, own) {
      if (car.x < -160 || car.x > 260 || car.z < -60 || car.z > 330) return;
      clock += dt;
      const r = tickTyreWalls(world, car, dt), hit = own.tyreWallHit || 0;
      own.tyreWallHit = 0;
      const dx = car.x - lx, dz = car.z - lz, look = dx * dx + dz * dz > 16;
      if (look) { lx = car.x; lz = car.z; }
      for (let k = 0; k < runs.length; k++) {
        const R = runs[k];
        if (!R.im) continue;
        if (R.W.anyDirty) moved(R);
        if (look && R.near !== R.away) { const ox = R.x - lx, oz = R.z - lz; R.im.geometry = Math.sqrt(ox * ox + oz * oz) - R.far < 34 * PIECE_FX.value ? R.near : R.away; }
      }
      if (!sound?.rubber) return;
      if (hit > 1.2 && clock - thump > 0.15) { thump = clock; sound.rubber('thump', Math.min(1.3, 0.2 + hit / 9)); }
      if (r.kicked && clock - bounce > 0.1) { bounce = clock; sound.rubber('bounce', Math.min(0.8, r.kicked / 25)); }
    },
    mend() { mendTyreWalls(world); },
    info: () => ({ tyres: tyres.length, posts: posts.length, drawn: runs.map((R) => R.im?.count || 0), moved: runs.reduce((s, R) => s + R.of.filter((_, k) => R.W.dx[k] || R.W.dz[k]).length, 0) }),
  };
}

// a unit of the file (life.js) as a shape of its own, for copies
function plain(g) {
  const out = new THREE.BufferGeometry(), at = new Float32Array(g.n * 3), nor = new Float32Array(g.n * 3), col = new Float32Array(g.n * 3), lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
  for (let i = 0; i < g.n; i++) for (let k = 0; k < 3; k++) { at[i * 3 + k] = g.at[i * 8 + k] / 200; nor[i * 3 + k] = g.nor[i * 16 + 8 + k] / 127; col[i * 3 + k] = lin(g.col[i * 16 + 12 + k]); }
  out.setAttribute('position', new THREE.BufferAttribute(at, 3)); out.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); out.setAttribute('color', new THREE.BufferAttribute(col, 3)); out.setIndex(new THREE.BufferAttribute(g.idx, 1));
  out.attributes.color.userData = { pastel: true };                        // (its colours are chosen here: src/world/pastel.js leaves them)
  return slim(out);
}
