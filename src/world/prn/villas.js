// Pärnu's villa quarter (Martin, 5 Dec 2026: "high definition replicas of the top10"), from the Land
// Board's oblique air photos of 2023 and 2024 (measured, never pasted).
//   - Ammende villa (Mere pst 7): every wall painted, red-brown brick below and ochre render above with white belts,
//     tall windows in white surrounds, round-headed ones upstairs, the tower's open arcade under its roof; the white
//     picket fence on white posts along Mere puiestee and the park side, open at the two drives (a car knocks it down).
//   - The round fountain basin at the east end of the beach promenade (its benches and lamps are the map's own).
// Each part is built when the car comes within 420 m, through the work queue. Window counts are fitted to each wall.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { Parts } from '../../race/landmarks.js';
import { skinHouses } from '../houseskin.js';
import { breakableFence } from '../breakfence.js';

// ------------------------------------------------------------------------------------------------ Ammende
const BRICK = [152, 88, 70], OCHRE = '#dcb673', WHITE = '#f4f1e8', GLASS = '#56657a';
function round(P, x, y0, y1, w) {
  P.r(x - w / 2 - 0.12, y0 - 0.12, x + w / 2 + 0.12, y1, WHITE); P.arc(x, y1, w / 2 + 0.12, WHITE, Math.PI, Math.PI * 2);
  P.r(x - w / 2, y0, x + w / 2, y1, GLASS); P.arc(x, y1, w / 2, GLASS, Math.PI, Math.PI * 2);
  P.r(x - 0.03, y0, x + 0.03, y1 + w / 2, WHITE); P.r(x - w / 2, y1 - 0.03, x + w / 2, y1 + 0.03, WHITE);
}
function ammende(P, W) {
  const len = W.len, top = Math.min(P.y1, W.eaves), raised = W.foot > 3;
  P.r(0, P.y0, len, P.y1, OCHRE);
  if (!raised) {
    P.brick(0, P.y0, len, 4.3, BRICK, 180);
    P.r(0, P.y0, len, 0.7, '#8f8a84');
    P.r(0, 4.2, len, 4.42, WHITE);
  }
  P.weather(0, P.y0, len, P.y1, 0.1, 180);
  P.r(0, top - 0.3, len, top, WHITE); P.r(0, top - 0.38, len, top - 0.3, 'rgba(0,0,0,0.14)');
  if (len < 2.2) return;
  const n = Math.max(1, Math.round((len - 0.6) / 2.7));
  for (let k = 0; k < n; k++) {
    const x = ((k + 0.5) * len) / n;
    if (!raised && top > 3.6) P.win(x - 0.6, 1.35, x + 0.6, 3.45, { frame: WHITE, glass: GLASS, T: true, bars: 1, surround: 0.14, sc: WHITE, sill: 0.08 });
    const y = raised ? W.foot + 0.9 : 5.5;
    if (top - y > 2.6) round(P, x, y, Math.min(y + 1.5, top - 1.3), 1.0);
  }
  // the tower: the open arcade under its roof
  if (top > 13 && len < 9) for (const f of [0.3, 0.7]) { const x = len * f; P.r(x - 0.7, top - 3.2, x + 0.7, top - 1.6, '#4b4640'); P.arc(x, top - 1.6, 0.7, '#4b4640', Math.PI, Math.PI * 2); P.r(x - 0.8, top - 3.3, x + 0.8, top - 3.2, WHITE); }
}
// the fence: [from, to] runs, open at the drives
const FENCE = [
  [[2507.2, 2496], [2507.75, 2557.6]], [[2507.85, 2565.2], [2508.15, 2596.2]], [[2508.25, 2604], [2508.8, 2660]],
  [[2503.4, 2494.9], [2452.2, 2545.5]],
];
function picket(P, w, h) {
  P.r(0, 0.28, w, 0.36, '#f1f0ea'); P.r(0, h - 0.34, w, h - 0.26, '#f1f0ea');
  for (let x = 0.06; x < w - 0.05; x += 0.15) { P.r(x, 0.12, x + 0.085, h - 0.08, '#f6f5f0'); P.poly([[x, h - 0.08], [x + 0.085, h - 0.08], [x + 0.0425, h]], '#f6f5f0'); }
}
function* ammendeSite(world, group, shadows) {
  skinHouses(world, group, [{ name: 'ammende', sec: '5_5', base: 180, at: [2476, 2580], r: 34, spec: {},
    pick: (x, z) => x > 2452 && x < 2500 && z > 2561 && z < 2598,
    walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: ammende }] }], { label: 'prn ammende', shadows, ppm: 18, far: 18 });
  yield;
  const p = new Parts();
  for (const [a, b] of FENCE) {
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(len / 2.6)), pts = [];
    for (let k = 0; k <= n; k++) {
      const x = a[0] + ((b[0] - a[0]) * k) / n, z = a[1] + ((b[1] - a[1]) * k) / n;
      pts.push([x, z]);
      p.box(0.28, 1.55, 0.28, 0xf1efe8, x, world.heightAt(x, z) + 0.775, z, Math.atan2(-(b[1] - a[1]), b[0] - a[0]));
      p.box(0.36, 0.1, 0.36, 0xe4e2da, x, world.heightAt(x, z) + 1.6, z, Math.atan2(-(b[1] - a[1]), b[0] - a[0]));
    }
    breakableFence(world, group, pts, { h: 1.3, ppm: 64, label: 'prn ammende fence', draw: picket });
    yield;
  }
  const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
  if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = 500; group.add(m); }
}

// ------------------------------------------------------------------------------------------------ the fountain
// the fountain at the promenade's east end: a low round basin, water in it
function fountain(p, world) {
  const [x, z] = [3423.9, 3566.0], y = world.heightAt(x, z);
  const ring = new THREE.CylinderGeometry(4.2, 4.4, 0.5, 20), water = new THREE.CylinderGeometry(3.8, 3.8, 0.06, 20), mid = new THREE.CylinderGeometry(0.5, 0.7, 0.9, 10);
  p.add(ring, 0xcfcac0, x, y + 0.25, z); p.add(water, 0x8fc3d6, x, y + 0.52, z); p.add(mid, 0xbdb8ae, x, y + 0.7, z);
  ring.dispose(); water.dispose(); mid.dispose();
}
function* fountainSite(world, group, shadows) {
  const p = new Parts();
  fountain(p, world);
  world.addSolids([{ x: 3423.9, z: 3566.0, yaw: 0, hx: 3.7, hz: 3.7, tall: 0.6 }]);
  yield;
  const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
  if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; m.userData.within = 500; group.add(m); }
}

const SITES = [
  { name: 'ammende', at: [2476, 2580], need: [[2508, 2500], [2508, 2655]], build: ammendeSite },
  { name: 'promenade fountain', at: [3424, 3566], need: [], build: fountainSite },
];

export function createVillas(scene, world, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    update(car) {
      if (!car) return;
      for (const [i, s] of SITES.entries()) {
        if (built[i] || Math.hypot(car.x - s.at[0], car.z - s.at[1]) > 420 || !world.ready(...s.at) || !s.need.every((q) => world.ready(...q))) continue;
        built[i] = true;
        const group = still(new THREE.Group());
        scene.add(group);
        jobs.add(function* () { yield* s.build(world, group, shadows); }, 'prn ' + s.name);
      }
    },
  };
}
