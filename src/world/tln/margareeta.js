// Paks Margareeta and the Great Coastal Gate (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air photos
// of May 2024 (from the four sides), Mapillary photos along Rannamäe tee and Põhja puiestee (2024, 2025) and the LOD2
// model, whose drum, gate house and turret keep their walls (limestone rubble: centre.js LANDMARKS 3.4) and lose what
// they have on top, drawn again here:
//   - Fat Margaret, the 25 m drum: the ring of red tiles sloping in from its rim, the museum's roof terrace inside it
//     (grey deck, a glass rail, the blue glazed lantern in the middle, the fan of grey metal slats over half of it),
//     the gun loops and small windows in rows round the side away from the town;
//   - the gate turret west of it: the round stone shaft and its steep red cone with a finial;
//   - the gate between them, on the sea side: the arch in a pale stone frame and the relief over it.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';

const M = { x: -5472.8, z: 2348.0, r: 12.6, eaves: 25.9, deck: 29.3 };      // the drum: middle, radius, its top
const TU = { x: -5495.0, z: 2349.5, r: 3.5, eaves: 25.0, top: 29.4 };        // the gate turret
const GATE = { x: -5488.9, z: 2347.45, foot: 11.8 };                          // the gate's arch, on the north face
const KEY = '-8_4', BASE = 1179, X0 = -5920, Z0 = 1760;
const COL = {
  tile: 0xbf5a3a, tile2: 0xa94c31, tile3: 0xcc6646, deck: 0x8f908e, rail: 0xc9d3d6, glass: 0x3e6fa6, frame: 0x2f3238,
  slat: 0x9a9ea2, hole: 0x2a2830, stone: 0xb3ada0, frame2: 0xd9d3c6, arch: 0x1e1d24, relief: 0xcfc7b6, gold: 0xf0c75e,
};

export function margareetaWalls(walls) {
  // the drum's top and the turret are drawn here: the LOD2 triangles there go; the rest keeps its walls, no generated windows
  const cut = (x, z, top) => (Math.hypot(x - M.x, z - M.z) < M.r + 0.7 && top > M.eaves + 0.15) || Math.hypot(x - TU.x, z - TU.z) < TU.r + 0.8;
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -5476, z: 2358, wall: 0x9e988b, roof: 0xbf5a3a, reach: 60, plain: true, cut }]);
}

function lathe(prof, n, a0 = 0, flat = false) {
  let g = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), n, a0);
  if (flat) { g = g.toNonIndexed(); g.computeVertexNormals(); }
  return g;
}

export function createMargareeta(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  world.addSolids([0, Math.PI / 4].map((yaw) => ({ x: TU.x, z: TU.z, yaw, hx: TU.r * 0.95, hz: TU.r * 0.95 })));

  function* build() {
    const p = new Parts(), glow = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // ---- Fat Margaret's top: a lip of stone, the tiled ring in courses, the inner parapet
    p.add(keep(lathe([[M.r + 0.05, 0], [M.r + 0.05, 0.4], [M.r - 0.4, 0.4]], 48)), COL.stone, M.x, M.eaves - 0.4, M.z);
    const R0 = M.r + 0.55, R1 = 10.0, H = M.deck - 0.35 - M.eaves, N = 7;
    for (let k = 0; k < N; k++) {
      const f0 = k / N, f1 = (k + 1) / N;
      p.add(keep(lathe([[R0 + (R1 - R0) * f0, H * f0], [R0 + (R1 - R0) * f1, H * f1]], 48)), [COL.tile, COL.tile2, COL.tile3][k % 3], M.x, M.eaves, M.z);
    }
    p.add(keep(lathe([[R1, 0], [R1, 0.75], [R1 - 0.3, 0.75], [R1 - 0.3, 0]], 48)), COL.frame2, M.x, M.deck - 0.35, M.z);
    p.add(keep(new THREE.CircleGeometry(R1 - 0.25, 40).rotateX(-Math.PI / 2)), COL.deck, M.x, M.deck, M.z);
    yield;
    // the glass rail round the deck: posts and a top rail
    for (let k = 0; k < 40; k++) {
      const a = (k / 40) * Math.PI * 2, r = R1 - 0.45;
      p.box(0.06, 1.0, 0.06, COL.frame, M.x + Math.sin(a) * r, M.deck + 0.5, M.z + Math.cos(a) * r);
    }
    p.add(keep(lathe([[R1 - 0.42, 0], [R1 - 0.42, 0.08], [R1 - 0.48, 0.08], [R1 - 0.48, 0]], 48)), COL.frame, M.x, M.deck + 1.0, M.z);
    p.add(keep(lathe([[R1 - 0.45, 0], [R1 - 0.45, 0.95]], 48)), COL.rail, M.x, M.deck + 0.03, M.z);
    // the blue glazed lantern in the middle: eight panes in dark frames, a low cap
    const LR = 3.0, LH = 2.3;
    p.add(keep(lathe([[LR + 0.2, 0], [LR + 0.2, 0.35], [LR, 0.35]], 8, Math.PI / 8, true)), COL.frame, M.x, M.deck, M.z);
    glow.add(keep(lathe([[LR, 0], [LR, LH]], 8, Math.PI / 8, true)), COL.glass, M.x, M.deck + 0.35, M.z);
    for (let k = 0; k < 8; k++) {
      const a = Math.PI / 8 + (k * Math.PI) / 4, r = LR + 0.02;
      p.box(0.12, LH, 0.12, COL.frame, M.x + Math.sin(a) * r, M.deck + 0.35 + LH / 2, M.z + Math.cos(a) * r);
    }
    p.add(keep(lathe([[LR + 0.25, 0], [LR + 0.25, 0.2], [1.2, 0.75], [0.0, 0.85]], 8, Math.PI / 8, true)), COL.frame, M.x, M.deck + 0.35 + LH, M.z);
    yield;
    // the fan of grey slats over the deck's town side, rising outwards
    const A0 = 0.6, A1 = 0.6 + Math.PI * 0.95;
    for (let k = 0; k <= 44; k++) {
      const a = A0 + ((A1 - A0) * k) / 44, r0 = LR + 0.6, r1 = R1 - 1.3, len = r1 - r0, rise = 0.6;
      const cx = M.x + Math.sin(a) * (r0 + len / 2), cz = M.z + Math.cos(a) * (r0 + len / 2);
      const g = keep(new THREE.BoxGeometry(0.42, 0.05, len).rotateX(-Math.atan2(rise, len)));
      p.add(g, COL.slat, cx, M.deck + 1.9 + rise / 2, cz, a);
    }
    for (const a of [A0, (A0 + A1) / 2, A1]) for (const r of [LR + 0.8, R1 - 1.5]) p.box(0.1, 2.2, 0.1, COL.frame, M.x + Math.sin(a) * r, M.deck + 1.1, M.z + Math.cos(a) * r);
    // gun loops and small windows round the drum's sea side (the town side meets the gate house and the wall)
    const ground = Math.min(world.heightAt(M.x, M.z - M.r - 2), world.heightAt(M.x + M.r + 2, M.z));
    let n = 0;
    for (const [y, cnt, w, h] of [[ground + 3.5, 9, 0.35, 0.6], [ground + 7.5, 10, 0.5, 0.75], [ground + 11, 11, 0.55, 0.8], [M.eaves - 2.2, 12, 0.7, 0.9]]) {
      for (let k = 0; k < cnt; k++) {
        const a = Math.PI * 0.42 + ((k + 0.5 * (n % 2)) / cnt) * Math.PI * 1.25;       // (east round north to west)
        p.box(w, h, 0.5, COL.hole, M.x + Math.sin(a) * (M.r + 0.2), y, M.z + Math.cos(a) * (M.r + 0.2), a);
      }
      n++;
    }
    yield;
    // ---- the gate turret: its shaft (a little battered), a corbel band, the red cone and a finial
    const tg = Math.min(world.heightAt(TU.x - TU.r - 1, TU.z), world.heightAt(TU.x, TU.z - TU.r - 1)) - 0.4;
    p.add(keep(lathe([[TU.r + 0.25, 0], [TU.r, 2.5], [TU.r, TU.eaves - tg - 0.5], [TU.r + 0.18, TU.eaves - tg - 0.3], [TU.r + 0.18, TU.eaves - tg]], 20)), COL.stone, TU.x, tg, TU.z);
    for (const [a, y] of [[2.6, tg + 5], [3.5, tg + 8.5], [4.3, tg + 5.5], [3.1, TU.eaves - 2.5], [4.0, TU.eaves - 2.6]]) p.box(0.4, 0.7, 0.1, COL.hole, TU.x + Math.sin(a) * (TU.r + 0.01), y, TU.z + Math.cos(a) * (TU.r + 0.01), a);
    const CR = TU.r + 0.5, CN = 6;
    for (let k = 0; k < CN; k++) {
      const f0 = k / CN, f1 = (k + 1) / CN, hh = TU.top - TU.eaves;
      p.add(keep(lathe([[CR * (1 - f0) + 0.02, hh * f0], [CR * (1 - f1) + (k === CN - 1 ? 0.04 : 0.02), hh * f1]], 20)), k % 2 ? COL.tile2 : COL.tile, TU.x, TU.eaves, TU.z);
    }
    p.add(keep(new THREE.CylinderGeometry(0.04, 0.06, 1.6, 6)), COL.frame, TU.x, TU.top + 0.7, TU.z);
    glow.add(keep(new THREE.SphereGeometry(0.14, 8, 6)), COL.gold, TU.x, TU.top + 0.3, TU.z);
    yield;
    // ---- the gate on the sea side: a deep dark arch in a pale stone frame, the relief panel over it
    {
      const a = Math.PI;                                  // (facing north, -z)
      const arch = (w, hh) => { const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(-w / 2, hh - w / 2); s.absarc(0, hh - w / 2, w / 2, Math.PI, 0, true); s.lineTo(w / 2, 0); return keep(new THREE.ShapeGeometry(s, 8)); };
      const f = GATE.foot - 0.1;
      p.add(arch(4.2, 6.0), COL.frame2, GATE.x, f, GATE.z - 0.03, a);
      p.add(arch(3.3, 5.3), COL.arch, GATE.x, f, GATE.z - 0.06, a);
      p.box(3.0, 2.2, 0.15, COL.relief, GATE.x, GATE.foot + 8.2, GATE.z - 0.1, a);
      p.box(1.0, 1.3, 0.08, COL.hole, GATE.x, GATE.foot + 8.2, GATE.z - 0.2, a);
      p.box(3.4, 0.25, 0.3, COL.frame2, GATE.x, GATE.foot + 6.9, GATE.z - 0.12, a);
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: THREE.DoubleSide }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); }
    for (const g of geos) g.dispose();
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - M.x, car.z - M.z) > 450 || !world.ready(M.x, M.z) || !world.ready(M.x - 25, M.z) || !world.ready(M.x + 15, M.z)) return;
      built = true;
      jobs.add(build, 'paks margareeta');
    },
  };
}
