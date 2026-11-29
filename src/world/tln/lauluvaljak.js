// Lauluväljak, the song festival grounds (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air photos of
// May 2024 (from the four sides) and the LOD2 model. The model has the arch as a closed hump (base 1068 in '-3_4'),
// its open mouth walled up; it is hidden and drawn again here:
//   - the shell: its surface measured on the LOD2 roof (a fit within 0.4 m), high at the front lip over the field and
//     low at the back, pale sheet metal on top, warm boards underneath, a white rim;
//   - the glazed back wall under the shell's back edge, white mullions in front of the glass;
//   - the singers' tiers rising inside towards the back, a ramp over their steps for the cars (the hump's footprint is
//     freed of the map's wall, the back wall stands in for it);
//   - the fire tower beside the north tip: a white square shaft, its platform and the bowl on top.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

// the shell's frame: O the north tip, E along the mouth to the south tip (L long), N out of the mouth to the field
const O = [-2226.1, 2032.8], E = [-0.4006, 0.9163], N = [0.9163, 0.4006], L = 93.9;
// the shell's front lip and back edge, v (metres back from the tips' line, minus = in front) along u
const VF = [[0, 0], [8, -1], [15.6, -2.5], [23.5, -8.5], [31.3, -11.5], [39.1, -12.5], [47, -14.5], [54.8, -14.5], [62.6, -12], [70.4, -8.5], [78.2, -5.5], [86, -2.5], [93.9, 0]];
const VB = [[0, 0], [8, 2], [15.6, 9.5], [23.5, 15.5], [31.3, 18.5], [39.1, 21.5], [47, 21.5], [54.8, 19], [62.6, 18.5], [70.4, 15.5], [78.2, 9.5], [86, 2], [93.9, 0]];
const C = [33.389, -0.876, -8.684, -15.281, 4.237, 0.829, -0.127, 7.2, -2.458];   // the shell's height, fitted on the LOD2 roof
const TOWER = { x: -2184.5, z: 2038.0, h: 41 };
const KEY = '-3_4', BASE = 1068, X0 = -2720, Z0 = 1760;
const COL = { top: 0xc6dbe9, under: 0xcfae84, rim: 0xeeeeea, wall: 0xe4e2dc, glass: 0x41505c, tier: 0xa9a7a2, tier2: 0x9b9994, tower: 0xecebe6, slit: 0x3a3f46, bowl: 0x3a3c40 };

const lerpT = (T, u) => { for (let i = 1; i < T.length; i++) if (u <= T[i][0]) { const [u0, v0] = T[i - 1], [u1, v1] = T[i]; return v0 + ((v1 - v0) * (u - u0)) / (u1 - u0); } return T[T.length - 1][1]; };
const shellH = (u, v) => { const a = (u - 48) / 45, b = v / 15; return C[0] + C[1] * a + C[2] * b + C[3] * a * a + C[4] * b * b + C[5] * a * b + C[6] * b * b * b + C[7] * a * a * b + C[8] * a ** 4; };
const at = (u, v) => [O[0] + E[0] * u - N[0] * v, O[1] + E[1] * u - N[1] * v];
const YAW = Math.atan2(-E[1], E[0]);                                     // (a box's local x along the mouth)

export function lauluvaljakWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -2245, z: 2075, wall: COL.wall, roof: COL.top, reach: 70, hide: true }]);
}

// a sheet over the shell's plan, `off` metres under its top, facing up or down
function sheet(off, down, nu = 32, nv = 10) {
  const pos = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const u = (L * i) / nu, vf = lerpT(VF, u), vb = lerpT(VB, u);
    for (let j = 0; j <= nv; j++) {
      const v = vf + ((vb - vf) * j) / nv, [x, z] = at(u, v);
      pos.push(x, shellH(u, v) - off, z);
    }
  }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
    const a = i * (nv + 1) + j, b = a + nv + 1;
    if (down) idx.push(a, a + 1, b, b, a + 1, b + 1); else idx.push(a, b, a + 1, a + 1, b, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// the rim: a band round the shell's outline
function rim(h) {
  const pts = [];
  for (let i = 0; i <= 40; i++) { const u = (L * i) / 40; pts.push([u, lerpT(VF, u)]); }
  for (let i = 39; i >= 1; i--) { const u = (L * i) / 40; pts.push([u, lerpT(VB, u)]); }
  pts.push(pts[0]);
  const pos = [], idx = [];
  pts.forEach(([u, v], k) => { const [x, z] = at(u, v), y = shellH(u, v); pos.push(x, y + 0.05, z, x, y - h, z); if (k) { const a = (k - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// the tiers as ground for the cars (Martin, 29 Nov 2026: "let me drive up the stairs under the song festival dome"):
// a ramp over the steps' noses, 0.5 m up for each 2.2 m back (13 degrees), from the field 2.2 m in front of the first
// step to the top of the column's last, and level from there to the back wall; -Infinity off the tiers. (As the tiers are drawn: 14 columns along the mouth, the
// outer two left out, 8 steps from v = -1 back to 2.6 m in front of the back wall.)
const TIER_U0 = L / 14, TIER_U1 = (13 * L) / 14;
function tierRamp(u, v) {
  if (u < TIER_U0 || u > TIER_U1 || v < -3.2) return -Infinity;
  const k = Math.min(13, Math.floor((u * 14) / L)), ua = (L * k) / 14, ub = (L * (k + 1)) / 14;
  const vb = Math.min(lerpT(VB, ua), lerpT(VB, ub)) - 2.6;
  // (behind the column's last step, on to the back wall at its top's height: no hole between the two for a wheel to
  // drop into beside the next column's steps)
  if (v > lerpT(VB, u) - 2.45) return -Infinity;
  let n = 0;
  for (let t = 0; t < 8; t++) if (vb - (-1 + 2.2 * t) >= 1.2) n = t + 1;
  return Math.max(0, Math.min((0.5 * (v + 3.2)) / 2.2 - 0.1, 0.5 * n));
}

export function createLauluvaljak(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the hump the map has here is hidden: its footprint is freed of the map's wall (the back wall drawn here is the
  // solid), and the tiers are a ramp (the ground's height read as it is asked: the map may not be there yet)
  world.addFree([{ x: at(47, 3.5)[0], z: at(47, 3.5)[1], yaw: YAW, hx: 48.5, hz: 19.5 }]);      // (from in front of the lip to behind the back wall)
  // (the hump's own roofs are left out of the roof grid: low at its back edges, unseen, they caught a car coming off
  // the tiers; the shell drawn here is the roof to land on instead)
  world.dropRoofs?.([{ base: BASE, x0: -2290, z0: 2010, x1: -2170, z1: 2140 }]);
  world.addSlab({
    x0: -2290, x1: -2170, z0: 2010, z1: 2140,
    at(x, z) {
      const dx = x - O[0], dz = z - O[1], u = dx * E[0] + dz * E[1], v = -(dx * N[0] + dz * N[1]);
      return u < 0 || u > L || v < lerpT(VF, u) || v > lerpT(VB, u) ? -Infinity : shellH(u, v);
    },
  });
  {
    const cs = [[TIER_U0, -3.2], [TIER_U1, -3.2], [TIER_U0, 20], [TIER_U1, 20]].map(([u, v]) => at(u, v));
    world.addSlab({
      x0: Math.min(...cs.map((c) => c[0])), x1: Math.max(...cs.map((c) => c[0])), z0: Math.min(...cs.map((c) => c[1])), z1: Math.max(...cs.map((c) => c[1])),
      at(x, z) {
        const dx = x - O[0], dz = z - O[1], r = tierRamp(dx * E[0] + dz * E[1], -(dx * N[0] + dz * N[1]));
        return r === -Infinity ? r : world.heightAt(x, z) + r;
      },
    });
  }

  function* build() {
    const p = new Parts(), geos = [], solids = [];
    const keep = (g) => (geos.push(g), g);
    // ---- the shell
    p.add(keep(sheet(0, false)), COL.top, 0, 0, 0);
    p.add(keep(sheet(0.4, true)), COL.under, 0, 0, 0);
    p.add(keep(rim(0.45)), COL.rim, 0, 0, 0);
    yield;
    // ---- the back wall under the shell's back edge: white, glazed, mullions in front
    const n = 26, u0 = 9, u1 = L - 9, CEN = at(47, 2);
    for (let k = 0; k < n; k++) {
      const ua = u0 + ((u1 - u0) * k) / n, ub = u0 + ((u1 - u0) * (k + 1)) / n, um = (ua + ub) / 2;
      const va = lerpT(VB, ua) - 2.2, vb = lerpT(VB, ub) - 2.2, vm = (va + vb) / 2;
      const [xa, za] = at(ua, va), [xb, zb] = at(ub, vb), [x, z] = at(um, vm);
      const len = Math.hypot(xb - xa, zb - za) + 0.08, yaw = Math.atan2(-(zb - za), xb - xa);
      const g = Math.min(world.heightAt(xa, za), world.heightAt(xb, zb)) - 0.4, top = shellH(um, vm) - 0.35;
      p.box(len, top - g, 0.5, COL.wall, x, (top + g) / 2, z, yaw);
      const out = [Math.sin(yaw) * 0.32, Math.cos(yaw) * 0.32];               // (local +z: to the back)
      const sgn = (out[0] * (x - CEN[0]) + out[1] * (z - CEN[1])) > 0 ? 1 : -1;   // (whichever side faces away from the stage)
      const gl = g + 4.4, gt = top - 1.2;
      if (gt > gl + 1) {
        p.box(len, gt - gl, 0.1, COL.glass, x + out[0] * sgn, (gl + gt) / 2, z + out[1] * sgn, yaw);
        p.box(0.28, gt - gl + 0.4, 0.3, COL.rim, x + out[0] * sgn * 1.2, (gl + gt) / 2, z + out[1] * sgn * 1.2, yaw);
      }
      solids.push({ x, z, yaw, hx: len / 2, hz: 0.4, tall: top - world.heightAt(x, z) });
      if (jobs.late()) yield;
    }
    yield;
    // ---- the singers' tiers, rising to the back
    for (let t = 0; t < 8; t++) {
      const vk = -1 + 2.2 * t, m = 14;
      for (let k = 0; k < m; k++) {
        const ua = (L * k) / m, ub = (L * (k + 1)) / m, um = (ua + ub) / 2, vb = Math.min(lerpT(VB, ua), lerpT(VB, ub)) - 2.6;
        if (vb - vk < 1.2 || um < 6 || um > L - 6) continue;
        const vm = (vk + vb) / 2, [x, z] = at(um, vm), g = world.heightAt(x, z), y = g + 0.5 * (t + 1);
        p.box(ub - ua + 0.04, 0.5 * (t + 1) + 0.3, vb - vk, t % 2 ? COL.tier2 : COL.tier, x, y - (0.5 * (t + 1) + 0.3) / 2, z, YAW);
      }
      if (jobs.late()) yield;
    }
    yield;
    // ---- the fire tower: a white square shaft with slits, the platform and the bowl
    {
      const g = world.heightAt(TOWER.x, TOWER.z), H = TOWER.h - 4;
      p.box(3.6, H + 0.5, 3.6, COL.tower, TOWER.x, g + (H - 0.5) / 2, TOWER.z, YAW);
      for (let y = g + 4; y < g + H - 3; y += 4.2) for (const s of [-1, 1]) p.box(0.3, 2.2, 0.08, COL.slit, TOWER.x + E[0] * s * 0.9 + N[0] * 1.82, y, TOWER.z + E[1] * s * 0.9 + N[1] * 1.82, YAW);
      p.box(5.2, 0.5, 5.2, COL.tower, TOWER.x, g + H + 0.25, TOWER.z, YAW);
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) p.box(a ? 0.1 : 5.2, 1.0, a ? 5.2 : 0.1, COL.slit, TOWER.x + (E[0] * a + N[0] * b) * 2.55, g + H + 1.0, TOWER.z + (E[1] * a + N[1] * b) * 2.55, YAW);
      p.add(keep(new THREE.CylinderGeometry(1.6, 0.9, 1.6, 16)), COL.bowl, TOWER.x, g + H + 1.6, TOWER.z);
      p.add(keep(new THREE.CylinderGeometry(0.5, 0.6, 2.4, 10)), COL.tower, TOWER.x, g + H + 0.9 - 0.5, TOWER.z);
      solids.push({ x: TOWER.x, z: TOWER.z, yaw: YAW, hx: 1.8, hz: 1.8 });
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 40) { world.addSolids(solids.slice(i, i + 40)); yield; }
  }

  let built = false;
  const MID = at(47, 4);
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID) || !world.ready(...O) || !world.ready(...at(L, 0)) || !world.ready(TOWER.x, TOWER.z)) return;
      built = true;
      jobs.add(build, 'lauluvaljak');
    },
  };
}
