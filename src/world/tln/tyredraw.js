// The Pirita lap's tyre walls as they give (src/cars/tyrewall.js does the shoving, Martin 1 Dec 2026): each wall's
// stacks laid out in rows behind its front row, the hard back behind the last row that stops a car, and every frame
// the stacks that moved and the tyres in the air put into their meshes. One instanced mesh a wall (as before), one more
// for all the loose tyres, drawn with the walls' own material: no new pictures and no new shader.
import * as THREE from 'three';
import { addTyreWall, tickTyreWalls, mendTyreWalls, flying, STACK_R, TYRE_H } from '../../cars/tyrewall.js';
import { tyreMaterial, tyreOne, tyreWallMesh, WHITE, WALL_SEEN } from './tyrewear.js';
import { Parts } from '../../race/landmarks.js';

export const ROW = 0.6;                 // m: a row behind the one in front of it
const GAP = 0.66;                       // m: between stacks along a row (the walls' own spacing)
const BACK = 0.05;                      // m: from the last row's tyres to the wall's hard back

// The rows of a wall: front, its front row's places [x, z] in order along it; back(k), the way from stack k away from
// the road (unit [x, z]); deep(k), how many rows deep the wall is at stack k (1 = only the front row). Every row behind
// sits ROW further back, each other one half a stack along, so the rows lock together as stacks are laid. Returns
// { stacks: [{ x, z, row, k, bx, bz, room }], depth: [the wall's depth behind stack k, to its hard back] }.
export function wallRows(front, back, deep) {
  const out = [], seen = new Map(), key = (x, z) => Math.floor(x / 0.5) * 100003 + Math.floor(z / 0.5);
  const free = (x, z) => {
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) {
      const l = seen.get(key(x + a * 0.5, z + b * 0.5));
      if (l) for (const [px, pz] of l) if (Math.hypot(px - x, pz - z) < 0.56) return false;
    }
    return true;
  };
  const put = (x, z, row, k, bx, bz, D) => {
    const kk = key(x, z);
    (seen.get(kk) || seen.set(kk, []).get(kk)).push([x, z]);
    out.push({ x, z, row, k, bx, bz, room: (D - 1 - row) * ROW + BACK });
  };
  const depth = [];
  for (let k = 0; k < front.length; k++) {
    const D = deep(k), [bx, bz] = back(k);
    depth.push((D - 1) * ROW + STACK_R + BACK);
    put(front[k][0], front[k][1], 0, k, bx, bz, D);
  }
  for (let k = 0; k < front.length; k++) {
    const D = deep(k), [bx, bz] = back(k);
    // along the wall here (towards the next stack)
    const a = front[Math.max(0, k - 1)], b = front[Math.min(front.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l;
    for (let r = 1; r < D; r++) {
      const s = r % 2 ? GAP / 2 : 0;
      const x = front[k][0] + bx * r * ROW + ux * s, z = front[k][1] + bz * r * ROW + uz * s;
      // (the odd rows' last stack would hang past the wall's end)
      if (s && k === front.length - 1) continue;
      if (free(x, z)) put(x, z, r, k, bx, bz, D);
    }
  }
  return { stacks: out, depth };
}

// the hard back: boxes 1.3 m thick behind the wall, their faces depth[k] behind the front row's middles, a box every
// `every` stacks (thicker than the cars' field of solid things' half-metre cells, or a car goes through)
export function wallBack(front, back, depth, every = 6) {
  const solids = [];
  for (let k = 0; k + 1 < front.length; k += every) {
    const k2 = Math.min(front.length - 1, k + every), a = front[k], b = front[k2];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
    let D = 0;
    for (let j = k; j <= k2; j++) D = Math.max(D, depth[j]);
    // (the way back: across the line from a to b, on the side the stacks' own way back is)
    const [bx0, bz0] = back(k);
    const sgn = Math.sign(-uz * bx0 + ux * bz0) || 1, nx = -uz * sgn, nz = ux * sgn;
    solids.push({ x: (a[0] + b[0]) / 2 + nx * (D + 0.65), z: (a[1] + b[1]) / 2 + nz * (D + 0.65), yaw: Math.atan2(-uz, ux), hx: len / 2 + 0.3, hz: 0.65 });
  }
  return solids;
}

// The boarding behind a wall (Martin 1 Dec 2026: "perhaps add a wooden board/barrier at the backside of the tyre walls, in
// this case it is more natural that the stop happens in the end"): weathered grey planks on posts along the wall's hard
// back (wallBack's faces), a little higher than the stacks, so the car is seen to stop on it. One mesh a wall, made in
// the wall's queued job. y(x, z): the ground.
const BOARD_H = 1.15, PLANK = 0.24, PLANKS = 4;
let boardMat = null;
// chunk: wallBack's `every` for this wall (the board stands on the face of the hard back's box that holds stack k)
export function backBoards(front, back, depth, y, every = 3, chunk = 6) {
  const p = new Parts();
  const deepAt = (k) => {
    const c0 = Math.min(Math.floor(k / chunk) * chunk, Math.max(0, front.length - 1 - chunk));
    let D = 0;
    for (let j = c0; j <= Math.min(front.length - 1, c0 + chunk); j++) D = Math.max(D, depth[j]);
    return D;
  };
  const at = (k) => { const [bx, bz] = back(k), d = deepAt(k) + 0.04; return [front[k][0] + bx * d, front[k][1] + bz * d]; };
  const ks = [];
  for (let k = 0; k < front.length; k += every) ks.push(k);
  if (ks[ks.length - 1] !== front.length - 1) ks.push(front.length - 1);
  let seed = front.length * 7 + 3;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (let j = 0; j < ks.length; j++) {
    const a = at(ks[j]), ya = y(a[0], a[1]);
    // a post at each joint, its foot a little in the ground
    p.box(0.11, BOARD_H + 0.15, 0.11, 0x6e6259, a[0], ya + (BOARD_H - 0.15) / 2, a[1], rnd());
    if (j + 1 === ks.length) break;
    const b = at(ks[j + 1]), yb = y(b[0], b[1]), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (l < 0.05) continue;
    const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, yaw = Math.atan2(-uz, ux);
    const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, my = (ya + yb) / 2;
    // the planks, each its own shade of sun-bleached grey-brown, a gap between them
    for (let q = 0; q < PLANKS; q++) {
      const c = new THREE.Color(0xa99b8d).multiplyScalar(0.86 + rnd() * 0.22).getHex();
      p.box(l + 0.08, PLANK - 0.03, 0.045, c, mx, my + 0.1 + q * ((BOARD_H - 0.1) / PLANKS) + PLANK / 2, mz, yaw);
    }
  }
  const m = p.mesh(boardMat ||= new THREE.MeshLambertMaterial({ vertexColors: true }));
  if (!m) return null;
  m.name = 'tyre wall boards';
  m.userData.within = WALL_SEEN;
  m.castShadow = true; m.receiveShadow = true;
  m.matrixAutoUpdate = false;
  return m;
}

// A wall that gives: its stacks to the physics (tyrewall.js) at once, so the cars meet them before they are drawn;
// mesh(list) makes its instanced mesh (in the place's queued job), list: the stacks as tyreWallMesh takes them, in the
// order of `stacks`.
// opts: addTyreWall's (the tyres' size and weight; tyres: how many high a stack is, 5 by default)
export function givingWall(world, stacks, name, opts = {}) {
  const high = opts.tyres || 5;
  const W = addTyreWall(world, stacks.map((s) => ({ x: s.x, z: s.z, bx: s.bx, bz: s.bz, room: s.room, ins: s.ins, foot: s.foot, tyres: s.short ? high - 1 : s.top === false ? high - 1 : high })), { name, ...opts });
  return {
    W,
    mesh(list, seed, shape, mat) {
      const im = tyreWallMesh(list, seed, shape, mat);
      // (its stacks may slide a few metres: the bounds take that in)
      im.boundingSphere.radius += 4;
      walls.push({ W, im, base: list.map((s) => ({ x: s.x, y: s.y, z: s.z, yaw: s.yaw, sy: s.short ? (high - 1) / high : 1 })) });
      W.anyDirty = true;
      W.dirty.fill(1);
      return im;
    },
  };
}

const walls = [];
let loose = null;
const LOOSE_N = 72;
const _m = new THREE.Matrix4(), _a = new THREE.Matrix4(), _s = new THREE.Matrix4(), _ax = new THREE.Vector3(), _c = new THREE.Color();

// the loose tyres' mesh: made with the first wall (in its job), added to the scene there
export function looseTyres(scene) {
  if (loose) return loose;
  const g = new THREE.BufferGeometry(), base = tyreOne();
  g.setIndex(base.index);
  for (const a in base.attributes) g.setAttribute(a, base.attributes[a]);
  const wear = new THREE.InstancedBufferAttribute(new Float32Array(LOOSE_N * 4), 4);
  for (let k = 0; k < LOOSE_N; k++) { const a = k * 2.4; wear.setXYZW(k, Math.cos(a), Math.sin(a), 0.6, 0.7); }
  g.setAttribute('aWear', wear);
  g.setAttribute('aLean', new THREE.InstancedBufferAttribute(new Float32Array(LOOSE_N * 2), 2));
  loose = new THREE.InstancedMesh(g, tyreMaterial(), LOOSE_N);
  for (let k = 0; k < LOOSE_N; k++) loose.setColorAt(k, WHITE);
  loose.count = 0;
  loose.frustumCulled = false;
  loose.castShadow = true;
  loose.matrixAutoUpdate = false;
  loose.name = 'loose tyres';
  scene.add(loose);
  return loose;
}

function stackMatrix(W, i, b) {
  // turned as it stood, a stack of four a little lower; pressed in along the way it was squeezed (and a little wider
  // across it); leaning the way it was shoved; as many tyres high as it has left (the rest under the ground)
  _m.makeRotationY(b.yaw);
  _m.scale(_ax.set(1, b.sy, 1));
  const s = W.sq[i];
  if (s < 1) {
    const ux = W.sqx[i], uz = W.sqz[i], wx = -uz, wz = ux, q = 1 + (1 - s) * 0.45;
    _s.set(1 + (s - 1) * ux * ux + (q - 1) * wx * wx, 0, (s - 1) * ux * uz + (q - 1) * wx * wz, 0,
      0, 1, 0, 0,
      (s - 1) * ux * uz + (q - 1) * wx * wz, 0, 1 + (s - 1) * uz * uz + (q - 1) * wz * wz, 0,
      0, 0, 0, 1);
    _m.premultiply(_s);
  }
  const lx = W.lx[i], lz = W.lz[i], la = Math.hypot(lx, lz);
  if (la > 1e-4) _m.premultiply(_a.makeRotationAxis(_ax.set(lz / la, 0, -lx / la), la));
  const sink = (W.tyres0[i] - W.tyres[i]) * W.H * b.sy;
  _m.setPosition(b.x + W.dx[i], b.y - sink, b.z + W.dz[i]);
  return _m;
}

// every frame (after the car has moved): the stacks' and the loose tyres' sliding, and what is drawn of it. car: the
// own car. Returns tickTyreWalls' { shoved, landed, kicked } for the sound.
export function tickWalls(world, car, dt) {
  const r = tickTyreWalls(world, car, dt);
  for (const w of walls) {
    const W = w.W;
    if (!W.anyDirty) continue;
    W.anyDirty = false;
    for (let i = 0; i < W.n; i++) {
      if (!W.dirty[i]) continue;
      W.dirty[i] = 0;
      w.im.setMatrixAt(i, stackMatrix(W, i, w.base[i]));
    }
    w.im.instanceMatrix.needsUpdate = true;
  }
  if (loose) {
    const n = Math.min(LOOSE_N, flying.length);
    let moved = n !== loose.count;
    for (let k = 0; k < n; k++) {
      const T = flying[k];
      if (T.drawn === T.t && T.slot === k && !moved) continue;
      T.drawn = T.t;
      if (T.slot !== k) {
        T.slot = k;
        // its paint: the stack's it came off
        const w = walls.find((q) => q.W === T.wall);
        if (w) { w.im.getColorAt(T.stack, _c); loose.setColorAt(k, _c); loose.instanceColor.needsUpdate = true; }
      }
      // (a tyre of another size than Pirita's: the one shape scaled to it)
      const W = T.wall, sr = W.R / STACK_R;
      _m.makeScale(sr, W.H / TYRE_H, sr);
      _m.premultiply(_a.makeRotationY(T.yaw));
      _m.premultiply(_a.makeRotationAxis(_ax.set(T.ax, 0, T.az), T.ang));
      _m.setPosition(T.x, T.y, T.z);
      loose.setMatrixAt(k, _m);
      moved = true;
    }
    if (moved) { loose.count = n; loose.instanceMatrix.needsUpdate = true; }
  }
  return r;
}

// the garage: the walls stood up again and the loose tyres picked up
export function mendWalls(world) {
  mendTyreWalls(world);
  if (loose) loose.count = 0;
}
