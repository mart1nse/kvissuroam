// The seaplane harbour from Blender on a page with TLN_PREVIEW (live since 24 Dec 2026): the hangar's three concrete domes with their lanterns,
// the arches and what fills them, the towers, the great steel doors that lean out over the square (the middle one folded up over
// the museum's glass), the café on its terrace, and what stands round it (tools/tln/blender/lennusadam.py, laid out on the Land
// Board's laser model; Martin, 22 Dec 2026: "go over all the POI points and all what has been created by hand previously").
// and the harbour before it (tools/tln/blender/harbour.py): the icebreaker Suur Tõll, the ships on land, the quay and its pier,
// the buoys, masts, flags and the playground's things. lennusadam.js draws nothing of that itself then and keeps the square's ring
// paving; the map's block (base 282) keeps no triangle but stops a car as it did.
import * as THREE from 'three';
import { RICH_TOWN, TLN_PREVIEW } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';
import { thinFade } from '../thinfade.js';
import PLAN from './harbourplan.json';

export const LS_BLEND = TLN_PREVIEW;
const YAW = -0.01792, O = [-6114.577, 1331.524];          // (the middle dome's middle; the recipe's own frame)
const SN = Math.sin(YAW), CS = Math.cos(YAW);
const xz = (u, v) => [O[0] + CS * u + SN * v, O[1] - SN * u + CS * v];
const NEAR = RICH_TOWN ? 700 : 1500, ASK = NEAR + 600;    // m: as remaster.js has them (the haze hides what is farther)

// is (x, z) inside the outline Q ([[x, z], ...])
function inside(Q, x, z) {
  let c = false;
  for (let i = 0, j = Q.length - 1; i < Q.length; j = i++) {
    const zi = Q[i][1], zj = Q[j][1];
    if (zi > z !== zj > z && x < Q[i][0] + ((Q[j][0] - Q[i][0]) * (z - zi)) / (zj - zi)) c = !c;
  }
  return c;
}

const QUAY = PLAN.quay, TOP = PLAN.top;
const QB = { x0: Math.min(...QUAY.map((p) => p[0])), x1: Math.max(...QUAY.map((p) => p[0])), z0: Math.min(...QUAY.map((p) => p[1])), z1: Math.max(...QUAY.map((p) => p[1])) };

// the quay's wall (z at x), the pier's west and east walls (x at z)
const EDGE = (x) => PLAN.edge[1] + (x - PLAN.edge[0]) * PLAN.edge[2];
const WEST = (z) => PLAN.west[0] + (z - PLAN.west[1]) * PLAN.west[2];
const EAST = (z) => PLAN.east[0] + Math.max(0, z - PLAN.east[1]) * PLAN.east[2];
const DEEP = -1.6, UNDER = TOP - 0.3;

// The height the map's ground gets at a node by the quay, `h` where it stays as it is. The map runs down into the water over 4 to
// 6 m where the quay has a wall: under the setts the ground lies 0.3 m deeper than they do, and from 1.2 m inside a wall outwards it
// is under water (the slope between two nodes then lies under the granite).
function quayGround(x, z, h) {
  if (x < QB.x0 || x > QB.x1 + 12 || z < QB.z0 - 6 || z > QB.z1) return h;
  const pier = x > PLAN.west[0] - 1, corner = EDGE(PLAN.west[0]) + 1.2;
  if (!pier || (x < WEST(z) + 1.2 && z < corner)) return z < EDGE(Math.min(x, PLAN.west[0])) + 1.2 ? Math.min(h, DEEP) : z < 1206 ? UNDER : h;
  if (x > EAST(z) - 1.2 || z < QB.z0 + 0.5) return Math.min(h, DEEP);
  return z < 1206 || (x > -6049 && z < QB.z1 - 1) ? UNDER : h;
}

// The same, and the playground level: its corner hangs into a building pit in the map.
function levelGround(world, play) {
  const { n, res, scale, offset } = world.meta.height, raw = (y) => Math.round((y - offset) / scale), px = play.map((p) => p[0]), pz = play.map((p) => p[1]);
  const x0 = Math.min(...px), x1 = Math.max(...px), z0 = Math.min(...pz), z1 = Math.max(...pz), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
  const wide = play.map(([x, z]) => { const l = Math.sqrt((x - mx) ** 2 + (z - mz) ** 2); return [x + ((x - mx) / l) * 1.9, z + ((z - mz) / l) * 1.9]; });
  world.onSectorGround((s) => {
    const H = s.H, span = (n - 1) * res;
    if (!H || s.x0 > QB.x1 + 12 || s.x0 + span < QB.x0 || s.z0 > z1 + 2 || s.z0 + span < QB.z0 - 6) return;
    for (let r = 0; r < n; r++) {
      const z = s.z0 + r * res;
      if (z < QB.z0 - 6 || z > z1 + 2) continue;
      for (let c = 0; c < n; c++) {
        const x = s.x0 + c * res, i = r * n + c;
        const h = H[i] * scale + offset;
        if (z <= QB.z1) { const y = quayGround(x, z, h); if (y !== h) H[i] = raw(y); }
        else if (h < 2.9 && x > x0 - 2 && x < x1 + 2 && inside(wide, x, z)) H[i] = raw(2.9);
      }
    }
  });
}

// The harbour railway's rails let into the setts: along the quay, and along the pier's sea side.
function rails() {
  const pos = [], idx = [], y = TOP + 0.015;
  const strip = (a, b, w) => {
    const l = Math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), nx = (-(b[1] - a[1]) / l) * w, nz = ((b[0] - a[0]) / l) * w, o = pos.length / 3;
    pos.push(a[0] - nx, y, a[1] - nz, a[0] + nx, y, a[1] + nz, b[0] + nx, y, b[1] + nz, b[0] - nx, y, b[1] - nz);
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  for (const e of [2.9, 6.7, 12.2, 21.6]) for (let x = QB.x0; x < -6090; x += 28) { const q = Math.min(-6087, x + 28); strip([x, EDGE(x) + e], [q, EDGE(q) + e], 0.05); }
  for (const e of [2.2, 3.7]) for (let z = QB.z0 + 1; z < 1206; z += 29) strip([EAST(z) - e, z], [EAST(z + 29) - e, Math.min(1208, z + 29)], 0.05);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  g.setIndex(idx); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, thinFade(new THREE.MeshLambertMaterial({ color: 0x6b6058, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })));
  m.receiveShadow = true; m.name = 'lennusadam rails'; haze.inAside(m, false);
  return m;
}

export function createLennusadamBlend(world, group, { shadows = true, ground, clear, play } = {}) {
  let asked = false, built = false, done = false, solid = false;
  levelGround(world, play);
  world.addSlab({ ...QB, at: (x, z) => (inside(QUAY, x, z) ? TOP : -Infinity) });          // (what the wheels stand on: the setts)

  function* lay(name, at, near) {
    const M = yield* bakedModels(name);
    if (!M) return false;
    for (const [id, parts] of Object.entries(M)) {
      const fine = id.endsWith('_fine'), o = at(id.replace('_fine', ''));
      for (const { part, geo } of parts) {
        const m = bakedMesh(part, geo, { ...o, shadows: shadows && !fine, within: fine ? near : 0, name: `lennusadam ${id}` });
        if (fine) haze.inAside(m, false);
        group.add(m);
        yield;
      }
    }
    return true;
  }

  function* build() {
    const hangar = yield* lay('lennusadam', () => ({ x: O[0], z: O[1], yaw: YAW }), shadows ? 230 : 120);
    const harbour = yield* lay('harbour', (id) => ({ x: PLAN.at[id][0], z: PLAN.at[id][1], yaw: 0 }), shadows ? 170 : 90);
    group.add(rails());
    done = hangar && harbour;
  }

  function* walls() {
    const box = (u, v, hu, hv, tall) => { const [x, z] = xz(u, v); return { x, z, yaw: YAW, hx: hu, hz: hv, ...(tall ? { tall } : {}) }; };
    // the feet of the doors that are shut: the harbour end's, and the outer two of the west side's
    world.addSolids([box(0, -62.9, 17.4, 0.95), box(-26.2, -36.4, 0.95, 17.4), box(-26.2, 36.4, 0.95, 17.4)]);
    yield;
    const list = PLAN.solids.map(([x, z, yaw, hx, hz, top]) => ({ x, z, yaw, hx, hz, tall: top - (inside(QUAY, x, z) ? TOP : world.heightAt(x, z)) }));
    for (let i = 0; i < list.length; i += 8) { world.addSolids(list.slice(i, i + 8)); yield; }
    yield* ground(group);
  }

  return {
    info: () => ({ built, done, solid }),
    update(car) {
      if (!car || (built && solid)) return;
      const d = Math.hypot(car.x - O[0], car.z - O[1]);
      if (d > ASK) return;
      if (!asked) { asked = true; askBake('lennusadam'); }
      if (!built && d < NEAR) { built = true; jobs.add(build, 'lennusadam blender'); }
      if (!solid && d < 500 && clear.every(([x, z]) => world.ready(x, z))) { solid = true; jobs.add(walls, 'lennusadam square'); }
    },
  };
}
