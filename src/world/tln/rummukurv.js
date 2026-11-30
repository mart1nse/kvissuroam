// The left corner from Pirita tee onto Rummu tee as it was raced (Martin, 28 Nov 2026, with frames of the 2002 Kalevi
// Suursõit, Street View and the air photo: "there is a kerb all the way ... also the kerb extends into the first corner,
// making cutting more difficult. add the kerb. also there are two sturdier posts in the inside, add them but hitting
// them results them in bending but not really breaking. every additional hit bends a bit more. also on the outside of
// the corner there are tyre stacks ... also the trees seem to be more towards the apex of the corner").
//
//  - A granite kerb, 12 cm, along the inside (left) edge of the inner carriageway from the Kloostrimetsa lights to
//    this corner, round the corner's own curve (the slip road's inner edge, traced on the air photo) and a little way
//    up Rummu tee. Open on the bridge, where a road joins and at the crossing. The cars feel it (world.addBump).
//  - Two concrete lamp posts at that kerb, padded white for the race as in the 2002 frames. Solid; a car that hits one
//    leans it a little further each time, up to about 35 degrees. It never comes down.
//  - A wall of tyre stacks along the outer (right) edge for the last 160 m to the corner, its first 40 m on the white
//    edge line, then on the median island's kerb, on to the junction's edge (Martin's lines, 30 Nov 2026). Solid.
//  - Seven more pines on the lawn inside the corner, 3 to 5 m behind the kerb (the map's own begin 13 m back).
//
// Built as the car comes near, in steps through the work queue; the posts and the trees' places are known from the start.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { createKerb } from './kerb.js';
import { RUMMU_IN, rummuBend } from '../../race/piritaedge.js';

const H = 0.12;                                              // the kerb's height
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// (the corner's own curve, traced on the air photo, is RUMMU_IN in src/race/piritaedge.js: the lap's glow follows it too)
const I_FROM = 2218, I_ARC = RUMMU_IN.from, I_RUMMU = RUMMU_IN.rummu, I_END = RUMMU_IN.end;      // lap points: the kerb's start, where the curve takes over, Rummu tee
const ZEBRA = [-763.7, -366.7];                                        // the crossing by the bridge: the kerb is down there
// (the onboard lap of the 2005 race shows the wall from just past the Pirita bridge's end: 150 m, Martin 28 Nov 2026)
const WALL_I = 2566, WALL_LEN = 150;                                   // the tyre wall ends at this lap point
// d (metres from WALL_LEN before WALL_I): the start on the grass; onto the edge line; off it; the diagonal across the
// median's opening; the island's kerb, metres past the road's edge; and straight on past WALL_I
const WALL_START = -9, WALL_LINE = -3, WALL_BACK = 37, WALL_JOG = [40, 44], WALL_ISLE = 1.4, WALL_PAST = 13;
// the pines inside the corner: [x, z, height, crown]
const PINES = [[-1088.4, -4.4, 19, 6.5], [-1088.0, 0.5, 21, 7.5], [-1085.5, -6.5, 18, 6], [-1083.5, -1.5, 20, 7], [-1084.5, 8.2, 19, 6.5], [-1080.0, 9.5, 21, 7], [-1079.0, -4.0, 18, 6]];
// (a conifer here is a pine or, one in seven, a spruce, by its place: scenery.js treeSpecies. These are pines.)
const isPine = (x, z) => Math.abs(Math.sin(x * 12.9898 + z * 78.233) * 43758.5453) % 1 < 0.85;

// a stack of five tyres, a metre high: one shape, drawn once per stack. Its colours are a white stack's; paintStacks
// makes every other stack black (Martin 30 Nov 2026: "change the all black tirewalls all over the track to black-white
// alternating tires")
const LIT = 14;                          // how much lighter a white stack is than a black one
export function tyreStack() {
  const pos = [], col = [], idx = [];
  const SIDES = 10, R = 0.31, HOLE = 0.17, T = 0.2;
  const ring = (y, r, c) => { const o = pos.length / 3; for (let k = 0; k < SIDES; k++) { const a = (k / SIDES) * Math.PI * 2; pos.push(Math.cos(a) * r, y, Math.sin(a) * r); col.push(Math.min(1, c * LIT), Math.min(1, c * LIT), Math.min(1, c * 1.06 * LIT)); } return o; };
  const band = (a, b) => { for (let k = 0; k < SIDES; k++) { const k2 = (k + 1) % SIDES; idx.push(a + k, a + k2, b + k, b + k, a + k2, b + k2); } };
  for (let t = 0; t < 5; t++) {
    const y = t * T, tread = 0.055 + (t % 2) * 0.012;
    // the shoulder, the tread, the shoulder: a tyre's side seen from the road
    const a = ring(y + 0.01, R - 0.05, 0.03), b = ring(y + 0.05, R, tread), c = ring(y + T - 0.05, R, tread), d = ring(y + T - 0.01, R - 0.05, 0.03);
    band(a, b); band(b, c); band(c, d);
    if (t === 4) { const e = ring(y + T - 0.01, HOLE, 0.02), f = ring(y + T - 0.12, HOLE, 0.008); band(d, e); band(e, f); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// a wall's stacks white and black in turn along it, the first white
const BLACK = new THREE.Color(1 / LIT, 1 / LIT, 1 / LIT), WHITE = new THREE.Color(1, 1, 1);
export function paintStacks(im) {
  for (let k = 0; k < im.count; k++) im.setColorAt(k, k % 2 ? BLACK : WHITE);
  im.instanceColor.needsUpdate = true;
}

// The padded concrete lamp posts that lean when hit (here and at the Raiduri bend, raidurikurv.js). A post: { x, z,
// yaw (its arm's way), tx: 0, tz: 0, hitT: -9, obj: null }; it is solid (the caller adds it, 0.17 m each way).
let KIT = null;
function postKit() {
  return (KIT ||= {
    concrete: new THREE.MeshLambertMaterial({ color: 0x9c9a94 }), pad: new THREE.MeshLambertMaterial({ color: 0xe8e6de }), strap: new THREE.MeshLambertMaterial({ color: 0x2a2b30 }),
    gPole: new THREE.CylinderGeometry(0.085, 0.13, 8, 8).translate(0, 4, 0),
    gPad: new THREE.CylinderGeometry(0.3, 0.32, 1.5, 10).translate(0, 0.85, 0),
    gStrap: new THREE.CylinderGeometry(0.325, 0.325, 0.05, 10),
    gArm: new THREE.BoxGeometry(1.6, 0.07, 0.07).translate(0.8, 7.9, 0), gHead: new THREE.BoxGeometry(0.5, 0.09, 0.22).translate(1.75, 7.86, 0),
  });
}
export function postObject(world, post) {
  const K = postKit(), o = new THREE.Group();
  o.add(new THREE.Mesh(K.gPole, K.concrete), new THREE.Mesh(K.gPad, K.pad), new THREE.Mesh(K.gArm, K.concrete), new THREE.Mesh(K.gHead, K.concrete));
  for (const y of [0.45, 1.25]) { const b = new THREE.Mesh(K.gStrap, K.strap); b.position.y = y; o.add(b); }
  o.position.set(post.x, world.heightAt(post.x, post.z) - 0.05, post.z);
  o.rotation.set(0, post.yaw, 0);
  o.children[0].castShadow = true;
  post.obj = o;
  return o;
}
// a post leans: tx, tz the lean as a vector along the ground (radians, towards where it was pushed)
const qY = new THREE.Quaternion(), qT = new THREE.Quaternion(), axis = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
function lean(post) {
  const a = Math.hypot(post.tx, post.tz);
  qY.setFromAxisAngle(UP, post.yaw);
  if (a > 1e-4) { axis.set(post.tz / a, 0, -post.tx / a); qT.setFromAxisAngle(axis, a); post.obj.quaternion.copy(qT).multiply(qY); } else post.obj.quaternion.copy(qY);
}
const MAX_LEAN = 0.62;
// a car into a post (the post is solid: the car's own knock against it, car.hit, says it was hit): it leans a little
// further away from the car, more for a harder hit. clock: seconds, the caller's own
export function knockPosts(posts, car, clock) {
  if (!(car.hit > 0.8)) return;
  const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
  for (const post of posts) {
    if (!post.obj || clock - post.hitT < 0.7) continue;
    const dx = post.x - car.x, dz = post.z - car.z, d = Math.hypot(dx, dz) || 1;
    if (Math.abs(dx * fx + dz * fz) > (car.halfLen || 2.2) + 1.0 || Math.abs(dx * rx + dz * rz) > (car.halfWid || 0.9) + 0.75) continue;
    post.hitT = clock;
    const add = 0.03 + Math.min(0.07, car.hit / 180);
    post.tx += (dx / d) * add; post.tz += (dz / d) * add;
    const a = Math.hypot(post.tx, post.tz);
    if (a > MAX_LEAN) { post.tx *= MAX_LEAN / a; post.tz *= MAX_LEAN / a; }
    lean(post);
  }
}

// lap: { at(s, o), SS, iOf } of pirita.js; L: its lay() (road widths, bridge levels, joins)
export function createRummuKurv(scene, world, lap, L) {
  const { at, SS } = lap;
  const half = (i) => L.W[i] / 2;

  // ---- the kerb's runs: polylines in the lap's direction, the lawn on their left
  const runs = [];
  {
    let run = null;
    const flush = () => { if (run && run.length > 2) runs.push(run); run = null; };
    for (let s = SS[I_FROM]; s <= SS[I_ARC]; s += 2) {
      const q = at(s), i = q[4], h = half(i), p = at(s, -h);
      if (L.LV[i] === 1 || L.joins(s, -(h + 0.6), 1.5) || Math.hypot(p[0] - ZEBRA[0], p[1] - ZEBRA[1]) < 6) { flush(); continue; }
      (run ||= []).push([p[0], p[1]]);
    }
    // round the corner: the traced curve between the carriageway's edge and Rummu tee's, its bends rounded twice
    const before = (run || []).splice(-2), after = [];
    for (let s = SS[I_RUMMU]; s <= SS[I_END]; s += 2) { const p = at(s, -half(at(s)[4])); after.push([p[0], p[1]]); }
    run = [...(run || []), ...rummuBend(before, after)];
    flush();
  }

  // ---- the trees and the solid things, known before the map squares come
  world.addTrees(PINES.map(([x, z, h, c]) => { while (!isPine(x, z)) x += 0.1; return [x, z, h, c, 1]; }));
  // the posts: 1.6 m behind the kerb, where the curve begins and two thirds of the way round
  const bendRun = runs[runs.length - 1];
  const onKerb = (x, z, back) => {
    let bj = 0, bd = Infinity;
    for (let j = 0; j < bendRun.length - 1; j++) { const d = Math.hypot(bendRun[j][0] - x, bendRun[j][1] - z); if (d < bd) { bd = d; bj = j; } }
    const a = bendRun[bj], b = bendRun[bj + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [a[0] + ((b[1] - a[1]) / l) * back, a[1] - ((b[0] - a[0]) / l) * back];
  };
  const posts = [onKerb(-1092.4, -3.4, 1.6), onKerb(-1090.4, 7.0, 1.6)].map(([x, z]) => ({ x, z, tx: 0, tz: 0, hitT: -9, obj: null }));
  world.addSolids(posts.map((p) => ({ x: p.x, z: p.z, yaw: 0, hx: 0.17, hz: 0.17 })));
  // the tyre wall's line (Martin 30 Nov 2026, a blue line on a picture from above, then three pictures with lines that
  // evening), d metres from WALL_LEN before the corner's lap point: it starts out on the grass, bends in onto the solid
  // white edge line (the stacks' face on it) 3 m before that and runs on it along the median's long island and past
  // the path across it, swings out where the median opens for the turning road and across the opening onto the next
  // island's kerb, and stays on that kerb to the corner, then straight on past the crossing to the junction's edge
  const wall = [];
  {
    const s0 = SS[WALL_I] - WALL_LEN, line = [];
    const off = (s) => {
      const i = at(s)[4], d = s - s0, h = half(i), out = h + 0.5, onLine = Math.max(3.25, h - 1.2) + 0.33;
      if (d < WALL_LINE) return onLine + 1.5 * ((WALL_LINE - d) / (WALL_LINE - WALL_START)) ** 1.3;
      const back = (q) => onLine + (out - onLine) * smooth((q - WALL_BACK) / 8);
      if (d <= WALL_JOG[0]) return back(d);
      const t = Math.min(1, (d - WALL_JOG[0]) / (WALL_JOG[1] - WALL_JOG[0]));
      return back(WALL_JOG[0]) + (h + WALL_ISLE - back(WALL_JOG[0])) * t;
    };
    for (let s = s0 + WALL_START; s <= SS[WALL_I] + 1e-6; s += 0.25) line.push(at(s, off(s)));
    // past the corner's lap point straight on, the way the wall ran there
    const e = line[line.length - 1], e0 = line[line.length - 9], el = Math.hypot(e[0] - e0[0], e[1] - e0[1]) || 1;
    for (let k = 1; k * 0.25 <= WALL_PAST; k++) line.push([e[0] + ((e[0] - e0[0]) / el) * k * 0.25, e[1] + ((e[1] - e0[1]) / el) * k * 0.25]);
    // a stack every 0.66 m along the wall's own line (it bends, so not along the lap's)
    let need = 0;
    for (let j = 1; j < line.length; j++) {
      const a = line[j - 1], b = line[j], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      while (need <= l) { const f = need / (l || 1); wall.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(b[1] - a[1], b[0] - a[0])]); need += 0.66; }
      need -= l;
    }
  }
  {
    const solids = [];
    for (let k = 0; k + 1 < wall.length; k += 5) {
      const a = wall[k], b = wall[Math.min(wall.length - 1, k + 5)], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      // (half a metre thick, its face at the tyres' and the rest behind them: the cars' field of solid things is in
      // half-metre cells, and a wall as thin as the tyres let a car through at 50 km/h)
      const ux = (b[0] - a[0]) / (len || 1), uz = (b[1] - a[1]) / (len || 1);
      solids.push({ x: (a[0] + b[0]) / 2 - uz * 0.2, z: (a[1] + b[1]) / 2 + ux * 0.2, yaw: Math.atan2(-uz, ux), hx: len / 2 + 0.3, hz: 0.52 });
    }
    world.addSolids(solids);
  }

  // ---- what is drawn
  const group = still(new THREE.Group());
  scene.add(group);
  const moving = new THREE.Group();          // the posts: they lean
  scene.add(moving);
  const kerb = createKerb(world, group, runs, { H, name: 'rummu kerb' }), pieces = kerb.pieces;


  function* buildWall() {
    const im = new THREE.InstancedMesh(tyreStack(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), wall.length);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    let seed = 7;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    wall.forEach(([x, z], k) => {
      const jx = (rnd() - 0.5) * 0.06, jz = (rnd() - 0.5) * 0.06;
      p.set(x + jx, world.heightAt(x, z) - 0.02, z + jz);
      q.setFromAxisAngle(up, rnd() * 6.283);
      s.set(1, rnd() < 0.12 ? 0.8 : 1, 1);                    // a stack of four here and there
      im.setMatrixAt(k, m.compose(p, q, s));
    });
    im.instanceMatrix.needsUpdate = true;
    paintStacks(im);
    im.computeBoundingSphere();
    im.castShadow = true;
    im.matrixAutoUpdate = false;
    yield;
    group.add(im);
  }
  function buildPosts() {
    for (const post of posts) {
      // (the lamp's arm out over the road: away from the lawn)
      const q = onKerb(post.x, post.z, 0);
      post.yaw = Math.atan2(-(q[1] - post.z), q[0] - post.x);
      moving.add(postObject(world, post));
    }
  }

  const C = RUMMU_IN.arc[3];
  let cornerBuilt = false, clock = 0, last = 0;
  return {
    info: () => ({ runs: runs.length, kerb: pieces.filter((p) => p.built).length, of: pieces.length, corner: cornerBuilt, lean: posts.map((p) => +Math.hypot(p.tx, p.tz).toFixed(2)), wall: wall.length }),
    posts, wall,
    update(car) {
      if (!car) return;
      const now = performance.now(), dt = Math.min(0.1, (now - (last || now)) / 1000);
      last = now; clock += dt;
      kerb.update(car);
      const dC = Math.hypot(C[0] - car.x, C[1] - car.z);
      if (!cornerBuilt && dC < 340 && world.ready(C[0], C[1]) && world.ready(wall[0][0], wall[0][1])) {
        cornerBuilt = true;
        jobs.add(function* rummuCorner() { buildPosts(); yield; yield* buildWall(); }, 'rummu corner');
      }
      if (dC < 40) knockPosts(posts, car, clock);            // a car into a post: it leans a little further
    },
  };
}
