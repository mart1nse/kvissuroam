// Rapla's kart track: the undergrowth of the woods round it (Martin, 14 Dec 2026, the richer look tried at Rapla:
// "Better tree and bush models where you look closest, such as along the tracks"). The map's woods are stems standing
// in the air photo's dark floor: from the track one looked in under the crowns at bare ground. Now young growth
// stands at the trees' feet within 75 m of the track, where the eye is: two to five leafy shrubs by every tree (low
// broad ones and taller ones, each its own green, the darker the deeper in), in the lime's foliage.
//
// "Lots of copies of a few models" (Martin the same day): all of it is one model, the map's own leafy lump of 12
// triangles (realtrees.js), drawn in one go as many copies as there are shrubs: about 1400 on a computer (17 thousand
// triangles, one piece), 500 on a phone. No picture of its own, nothing that stops a car, no shadow thrown. Built once
// through the work queue when the car comes within 420 m and the squares it stands in are loaded.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby, haze } from '../../still.js';
import { RAPLA_LAP } from '../../race/circuit.js';
import { realTreeKit } from '../scenery.js';
import { inOpen } from './kart.js';
import { smNear } from './supermoto.js';
import { buildWoodFloor } from './woodfloor.js';
import SM from '../../race/raplasm.json';

// the wood's floor in place of the even shrubs (./woodfloor.js; ?woodfloor=0 the shrubs as before)
const FLOOR = !(typeof location !== 'undefined' && /[?&]woodfloor=0/.test(location.search));

const P = RAPLA_LAP.pts, N = P.length;
const CENTRE = [60, -20], REACH = 75;
// the squares the undergrowth stands in: the track's box and REACH past it
const BOX = [[-95, -230], [220, -230], [-95, 185], [220, 185], [60, -20], [-95, -20], [220, -20], [60, -230], [60, 185]];
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };

export function createRaplaUndergrowth(scene, world, { phone = false, send = null } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'rapla undergrowth';
  scene.add(group);
  let built = false, count = 0, young = 0, floor = null;
  function* build() {
    const lump = realTreeKit()?.lump();
    if (!lump) return;                           // (?trees=old: the simple trees have no foliage to give)
    const at = [];
    // (each tree's distance from the lap's line, the nearest of its points: 2 m apart, near enough for this)
    const trees = [];
    world.treesNear(CENTRE[0], CENTRE[1], 330, (s, i) => trees.push(s.trees[i * 6], s.trees[i * 6 + 2]));
    if (FLOOR) {
      // metres to the nearer lap (KART or SUPERMOTO) on a 4 m grid, looked up by the plants
      const G = 4, HALF = 450, NG = Math.ceil(2 * HALF / G), dist = new Float32Array(NG * NG).fill(1e9);
      const lines = [P, SM.pts];
      for (let gz = 0; gz < NG; gz++) {
        for (let gx = 0; gx < NG; gx++) {
          const x = CENTRE[0] - HALF + gx * G, z = CENTRE[1] - HALF + gz * G;
          let d = Infinity;
          for (const L of lines) for (let i = 0; i < L.length; i += 3) { const q = (x - L[i][0]) ** 2 + (z - L[i][1]) ** 2; if (q < d) d = q; }
          dist[gx + gz * NG] = Math.sqrt(d);
        }
        if (jobs.late()) yield;
      }
      const distTo = (x, z) => { const gx = Math.round((x - CENTRE[0] + HALF) / G), gz = Math.round((z - CENTRE[1] + HALF) / G); return gx < 0 || gz < 0 || gx >= NG || gz >= NG ? 1e9 : dist[gx + gz * NG]; };
      floor = yield* buildWoodFloor(group, world, { trees, kit: realTreeKit(), distTo, ok: (x, z) => !inOpen(x, z) && !smNear(x, z, 1.4), phone, reach: phone ? 55 : REACH, centre: CENTRE, size: 2 * HALF, send });
    }
    for (let t = 0; t < trees.length && !FLOOR; t += 2) {
      const x = trees[t], z = trees[t + 1];
      let d = Infinity;
      for (let i = 0; i < N; i += 2) { const q = (x - P[i][0]) ** 2 + (z - P[i][1]) ** 2; if (q < d) d = q; }
      d = Math.sqrt(d);
      if (d > REACH) continue;
      // (fewer the deeper in: every tree at the edge, one in three at the far end; a phone a third of that)
      if (hash(x, z) > (1.1 - 0.75 * (d / REACH)) * (phone ? 0.36 : 1)) continue;
      const n = 2 + Math.floor(hash(z, x) * 3.6);
      for (let k = 0; k < n; k++) {
        const a = hash(x + k * 3.1, z) * 6.283, r = 0.7 + hash(x, z + k * 5.3) * 3.6;
        const px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r;
        if (inOpen(px, pz)) continue;            // (the track's own grass stays mown)
        if (smNear(px, pz, 1.4)) continue;       // (and none on the SUPERMOTO lap's gravel through the wood, nor reaching over its edge)
        at.push(px, pz, d, hash(px, pz));
      }
      if (jobs.late()) yield;
    }
    count = at.length / 4;
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
    if (count) {
    const im = new THREE.InstancedMesh(lump.geometry, lump.material, count);
    for (let i = 0; i < count; i++) {
      const x = at[i * 4], z = at[i * 4 + 1], deep = at[i * 4 + 2] / REACH, h = at[i * 4 + 3];
      // a low broad shrub, or one in three a taller one
      const tall = hash(z, x) < 0.34, w = tall ? 1.7 + h * 1.4 : 1.4 + h * 1.2, hi = tall ? 1.8 + h * 1.9 : 0.7 + h * 0.9;
      p.set(x, world.heightAt(x, z) - 0.08, z);
      q.setFromAxisAngle(up, h * 6.283);
      im.setMatrixAt(i, m.compose(p, q, sc.set(w, hi, w)));
      // (its own green: darker and bluer deeper in under the crowns, some yellowed)
      const g = 0.6 + 0.28 * hash(x * 1.7, z) - 0.2 * deep, warm = hash(x, z * 2.3);
      im.setColorAt(i, col.setRGB(g * (0.8 + 0.3 * warm), g, g * (0.82 - 0.2 * warm)));
      if (i % 200 === 199 && jobs.late()) yield;
    }
    im.instanceMatrix.needsUpdate = true;
    im.name = 'undergrowth';
    im.matrixAutoUpdate = false;
    haze.inAside(im, false);          // (not in the small looks round the car that its paint mirrors: the flat trees are the wood there)
    yield;
    group.add(im);
    }
    // Young trees at the wood's edge (Martin, the same afternoon, with two pictures of a forest road: "better more
    // realistic elements like trees"; the wood's edge and floor): between the big stems within 55 m of the track, one
    // or two young spruces or birches of 2 to 5.5 m by two trees in three, where a real wood's edge is a wall of them. Each is
    // its species' flat picture as two crossed sheets, 6 triangles, all of one species drawn in one piece.
    const kit = realTreeKit();
    for (const id of [4, 1]) {
      const sap = kit?.sapling?.(id);
      if (!sap) continue;
      const list = [];
      for (let t = 0; t < trees.length; t += 2) {
        const x = trees[t], z = trees[t + 1], r = hash(x * 0.37, z * 0.91);
        if (r > (phone ? 0.25 : 0.66)) continue;
        const kind = hash(z * 1.3, x * 0.7);
        if ((id === 4) !== (kind < 0.6)) continue;
        let d = Infinity;
        for (let i = 0; i < N; i += 4) { const q = (x - P[i][0]) ** 2 + (z - P[i][1]) ** 2; if (q < d) d = q; }
        if (d > 55 * 55) continue;
        for (let k = 0; k < (phone ? 1 : 2); k++) {
          const a = hash(x + k * 7.7, z * 0.53) * 6.283, off = 2.2 + hash(z + k * 3.3, x * 0.29) * 3.2;
          const px = x + Math.cos(a) * off, pz = z + Math.sin(a) * off;
          if (inOpen(px, pz) || smNear(px, pz, 1.6)) continue;
          list.push(px, pz, hash(px, pz));
        }
      }
      if (!list.length) continue;
      const ym = new THREE.InstancedMesh(sap.geometry, sap.material, list.length / 3);
      for (let i = 0; i < list.length / 3; i++) {
        const x = list[i * 3], z = list[i * 3 + 1], h = list[i * 3 + 2];
        const hi = 2 + h * 3.5, w = hi * (id === 4 ? 0.62 : 0.55);
        p.set(x, world.heightAt(x, z) - 0.05, z);
        q.setFromAxisAngle(up, h * 6.283);
        ym.setMatrixAt(i, m.compose(p, q, sc.set(w, hi, w)));
        const g = 0.78 + 0.22 * hash(x * 2.1, z);
        ym.setColorAt(i, col.setRGB(g, g, g * 0.95));
      }
      ym.instanceMatrix.needsUpdate = true;
      ym.name = 'young trees';
      ym.matrixAutoUpdate = false;
      haze.inAside(ym, false);
      young += list.length / 3;
      yield;
      group.add(ym);
    }
  }
  return {
    info: () => ({ built, count, young, floor }),
    own: () => floor?.own ?? null,     // (its floor's mask, for the town's spots' areas: trackwoods.js)
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 420) return;
      if (!BOX.every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'rapla undergrowth');
    },
  };
}
