// The Audru rallycross track (Pärnu, ?audru=1; Martin 7 Dec 2026: "lets build the rallycross track ... pink is asphalt
// and blue is gravel ... make a smoothe transition like around 10m from tarmac to gravel and back later. also make sure
// that the road is gravel between the blue and yellow lines ... tires will need to be bumpable into"). The course is
// src/race/audrurx.json (tools/race/audru-rx.py: his painted borders), its lap src/race/rxlap.js + rxrules.js.
//  - the gravel: the ground's own loose gravel (src/world/terrain.js, the road texture's blue: world.vectors.overPaint)
//    between his blue and yellow lines; over BLEND metres at each end it comes onto the tarmac in patches, fewer and
//    smaller towards the tarmac. Under the car the same (world.gravelAt, eased over the same metres, over tarmac too:
//    world.gravelOverPaved, src/cars/physics.js gravelEdge), so its grip, sound and dust are gravel's.
//  - the tyres: rows of black tyres on the inside of the gravel's bends, and the barrier on the hairpin's inside, as the
//    photos show them; each a stack the car's wheels ride onto and its body meets (src/cars/tyrestacks.js: up to 20 cm a
//    kerb, deeper a barrier that throws the car). Known to the physics from the start, drawn when the car comes near.
//  - the finish line: a white line across the course at point 0.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyrePile, instanced } from '../tln/culture.js';
import { addTyreStacks } from '../../cars/tyrestacks.js';
import RX from '../../race/audrurx.json';

const P = RX.pts, N = P.length, [G0, G1] = RX.gravel, BLEND = RX.blend;
const TYRE_R = 0.31, TYRE = [0x232228, 0x2b2a31, 0x1f1e24];
const CENTRE = [210, 20], NEAR = 650;
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// how much gravel at metre s along the course: 1 on his gravel, easing to 0 over BLEND metres centred on each end
export const gravelShare = (s) => smooth((s - (G0 - BLEND / 2)) / BLEND) * smooth(((G1 + BLEND / 2) - s) / BLEND);

// The ground's paint (at load, before the map's road textures are painted): one shape for the whole gravel, and the
// two blends. The ground's shader (src/world/terrain.js) lays gravel by the cover's blue and tarmac by its red, each
// through a smoothstep: across a blend, strips half a metre long turn the one into the other by the same ease as under
// the wheels (gravelShare). At the hairpin the tarmac is the map's own painted road (red), so the strips take its red
// away as they add the gravel; the link road after the gravel is the photo's own tarmac (no red), so they only add
// the blue. Over them patches of gravel, as thrown out onto the tarmac by the cars, more and bigger towards the gravel.
const ease = (y) => 0.5 - Math.sin(Math.asin(1 - 2 * Math.min(1, Math.max(0, y))) / 3);     // (smoothstep's inverse)
export function rxVectors(vectors) {
  const over = (vectors.overPaint ||= []);
  const a = Math.ceil(G0 + BLEND / 2), b = Math.floor(G1 - BLEND / 2);
  const ring = [];
  for (let i = a; i <= b; i++) ring.push(RX.L[i]);
  for (let i = b; i >= a; i--) ring.push(RX.R[i]);
  over.push({ cover: '#00f', outer: ring, rx: 1 });
  const side = (B, s) => { const i = Math.max(0, Math.min(N - 2, Math.floor(s))); return lerp(B[i], B[i + 1], s - i); };
  for (const [s0, dir, road] of [[G0 - BLEND / 2, 1, true], [G1 + BLEND / 2, -1, false]]) {
    for (let u = 0; u < BLEND; u += 0.5) {
      const sa = s0 + dir * u, sb = s0 + dir * (u + 0.5), share = gravelShare((sa + sb) / 2);
      const cover = road ? `rgb(${Math.round(255 * (0.4 + 0.2 * ease(1 - share)))},0,255)` : `rgb(0,0,${Math.round(255 * (0.44 + 0.12 * ease(share)))})`;
      over.push({ cover, outer: [side(RX.L, sa), side(RX.L, sb), side(RX.R, sb), side(RX.R, sa)], rx: 1 });
    }
  }
  let seed = 41;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  for (const [s0, dir] of [[G0 - BLEND / 2, 1], [G1 + BLEND / 2, -1]]) {
    for (let k = 0; k < 200; k++) {
      const u = rnd() * BLEND, s = s0 + dir * u, share = gravelShare(s);
      if (rnd() > share * 1.15) continue;
      const l = side(RX.L, s), r = side(RX.R, s), w = rnd();
      const [cx, cz] = lerp(r, l, 0.04 + w * 0.92);
      const rad = 0.3 + share * 0.7 + rnd() * 0.35, sides = 7, rot = rnd() * 6.28, blob = [];
      for (let j = 0; j < sides; j++) { const t = rot + (j / sides) * Math.PI * 2, rr = rad * (0.7 + rnd() * 0.5); blob.push([cx + Math.cos(t) * rr, cz + Math.sin(t) * rr]); }
      over.push({ cover: '#00f', outer: blob, rx: 1 });
    }
  }
}

// What the car meets, at load: the gravel under its wheels, the tarmac of the course where the map has grass (the link
// road after the gravel, light old asphalt on the photo that the map's own roads leave out) and the tyre stacks
export function rxWorld(world) {
  // the middle points near each place, by 4 m squares
  const CELL = 4, grid = new Map(), key = (c, r) => c * 100003 + r;
  const WL = new Float32Array(N), WR = new Float32Array(N), NX = new Float32Array(N), NZ = new Float32Array(N);
  let reach = 0;
  for (let i = 0; i < N; i++) {
    const p = P[(i + N - 1) % N], q = P[(i + 1) % N], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
    NX[i] = (q[1] - p[1]) / l; NZ[i] = -(q[0] - p[0]) / l;
    WL[i] = Math.hypot(RX.L[i][0] - P[i][0], RX.L[i][1] - P[i][1]); WR[i] = Math.hypot(RX.R[i][0] - P[i][0], RX.R[i][1] - P[i][1]);
    reach = Math.max(reach, WL[i], WR[i]);
  }
  const R = Math.ceil((reach + 2) / CELL);
  for (let i = 0; i < N; i++) {
    const c = Math.floor(P[i][0] / CELL), r = Math.floor(P[i][1] / CELL);
    for (let dc = -R; dc <= R; dc++) for (let dr = -R; dr <= R; dr++) { const k = key(c + dc, r + dr); let a = grid.get(k); if (!a) grid.set(k, (a = [])); a.push(i); }
  }
  // the nearest middle point (its index), how far past the nearer border (m, <= 0 inside) and how far along from it
  const near = { i: -1, out: 0, along: 0 };
  const find = (x, z) => {
    near.i = -1;
    const a = grid.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
    if (!a) return near;
    let best = Infinity, bi = -1;
    for (const i of a) { const dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } }
    const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
    near.i = bi; near.out = off >= 0 ? off - WL[bi] : -off - WR[bi];
    const nb = bi + 1 < N ? bi + 1 : bi;
    near.along = Math.max(-0.5, Math.min(0.5, (x - P[bi][0]) * (P[nb][0] - P[bi][0]) + (z - P[bi][1]) * (P[nb][1] - P[bi][1])));
    return near;
  };
  const lo = G0 - BLEND, hi = G1 + BLEND;
  const EDGE = 0.35;              // m either side of a border over which the gravel eases into what is beside it
  world.gravelOverPaved = true;
  world.gravelAt = (x, z) => {
    const w = find(x, z);
    if (w.i < lo || w.i > hi || w.out > EDGE) return 0;
    return gravelShare(w.i + w.along) * smooth((EDGE - w.out) / (2 * EDGE));
  };
  // (grass in the map's surface classes inside the course's borders off the gravel: tarmac)
  const surfaceAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = surfaceAt.call(this, x, z, y);
    if (s !== 0) return s;
    const w = find(x, z);
    return w.i >= 0 && w.out < 0 && (w.i < lo || w.i > hi) ? 1 : s;
  };
  addTyreStacks(world, RX.tyres.flat().map(([x, z]) => [x, z, TYRE_R]));
}

export function createRallycross(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'rallycross';
  scene.add(group);
  let built = false, done = false;
  function* build() {
    // (the ground without the tyres' own edges, which are in the heights for the wheels)
    const h = (x, z) => world.heightAt(x, z) - world.kerbAt(x, z);
    let seed = 23;
    const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
    const cols = TYRE.map((c) => new THREE.Color(c)), list = [];
    for (const row of RX.tyres) {
      for (const [x, z] of row) list.push([x + (rnd() - 0.5) * 0.05, h(x, z) - 0.03, z + (rnd() - 0.5) * 0.05, rnd() * 6.283, rnd() < 0.25 ? 0.55 : 1, cols[(rnd() * cols.length) | 0]]);
      if (jobs.late()) yield;
    }
    const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 420; group.add(im); yield; }
    // the finish line: white, 40 cm wide, across the course from border to border, laid in pieces on the ground
    {
      const pos = [], idx = [];
      const i = 0, a = RX.L[i], b = RX.R[i], tx = P[1][0] - P[0][0], tz = P[1][1] - P[0][1], tl = Math.hypot(tx, tz), ux = (tx / tl) * 0.2, uz = (tz / tl) * 0.2;
      const n = 12;
      for (let k = 0; k <= n; k++) {
        const [x, z] = lerp(a, b, k / n);
        pos.push(x - ux, h(x - ux, z - uz) + 0.03, z - uz, x + ux, h(x + ux, z + uz) + 0.03, z + uz);
        if (k) { const o = (k - 1) * 2; idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ color: 0xe9e6df, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
      m.receiveShadow = true; m.matrixAutoUpdate = false;
      group.add(m);
    }
    done = true;
  }
  return {
    info: () => ({ built, done, tyres: RX.tyres.reduce((t, r) => t + r.length, 0), rows: RX.tyres.length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'audru rallycross');
    },
  };
}
