// Generic vehicles, containers and crates in rows on the big paved yards south of Tapa (Martin, 23 Dec 2026: "adding some blendered
// vehicles etc"; `?army=0` without them). The models are tools/tapa/blender/army.py, kinds of things with no make, number or badge; where they
// stand is tools/tapa/yards.py's own rule, not any place's real parking. A row comes as the car comes near and goes when it has
// left: fine within some 60 m, a few faces each past that. Solid to a car, as any parked thing.
import * as THREE from 'three';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { bakedCopies, bakedModels } from '../tln/bake.js';

const PAINTS = [0x8a5a4a, 0x5f6f7a, 0x7d8262, 0xa39a86];          // (the containers')
export const YARDS = !/[?&]army=0/.test(typeof location === 'undefined' ? '' : location.search);

export function createYards(scene, world, { phone = false, shadows = true } = {}) {
  const NEAR = phone ? 200 : 320, FINE = phone ? 28 : 60;
  let asked = false, models = null, rows = null, at = 0;

  function* load() {
    let d;
    fetch('/data/tapa/yards.json').then((r) => (r.ok ? r.json() : null)).then((j) => { d = j; }, () => { d = null; });
    while (d === undefined) yield 'wait';
    if (!d) return;
    models = yield* bakedModels('army');
    if (!models) return;
    const solids = [], list = [];
    let row = null;
    for (const [k, x10, z10, w, c] of d.at) {
      const x = x10 / 10, z = z10 / 10, yaw = w / 1000, [wide, long] = d.size[k];
      if (!row || Math.abs(x - row.x) + Math.abs(z - row.z) > 60) list.push(row = { x, z, kinds: new Map(), group: null, built: false });
      if (!row.kinds.has(d.kinds[k])) row.kinds.set(d.kinds[k], []);
      row.kinds.get(d.kinds[k]).push([x, z, yaw, c]);
      solids.push({ x, z, yaw, hx: wide / 2, hz: long / 2 });
    }
    yield* world.addSolidsSteps(solids);
    rows = list;
  }

  function* build(r) {
    const group = still(new THREE.Group());
    group.name = 'tapa yards';
    for (const [k, l] of r.kinds) {
      const list = l.map(([x, z, yaw, c]) => [x, world.heightAt(x, z), z, yaw, k === 'container' ? new THREE.Color(PAINTS[c]) : null]);
      const fine = bakedCopies(models[k], list, { shadows, within: FINE, name: k }), far = bakedCopies(models[`${k}-far`], list, { shadows, beyond: FINE, within: NEAR, name: k });
      for (const im of far) im.boundingSphere = fine[0].boundingSphere.clone();              // (one ball for both, so one of the two is always drawn)
      group.add(...fine, ...far);
      yield;
    }
    scene.add(group);
    r.group = group;
  }

  function drop(r) {
    scene.remove(r.group);
    r.group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); });
    r.group = null; r.built = false;
  }

  return {
    // (a car elsewhere costs one comparison a frame, one here a look at the rows when it goes into another 20 m)
    update(car) {
      if (car.x < 13500 || car.z < 3700) { if (at && rows) { for (const r of rows) if (r.group) drop(r); at = 0; } return; }
      if (!asked) { asked = true; jobs.add(load, 'tapa yards'); }
      if (!rows) return;
      const here = Math.floor(car.x / 20) * 4096 + Math.floor(car.z / 20);
      if (here === at && !this.missing) return;
      at = here; this.missing = false;
      for (const r of rows) {
        const dx = r.x - car.x, dz = r.z - car.z, d = Math.sqrt(dx * dx + dz * dz);
        if (r.group && d > NEAR + 120) drop(r);
        else if (!r.built && d < NEAR + 20) {
          if (!world.ready(r.x, r.z)) { this.missing = true; continue; }          // (they stand on the real ground)
          r.built = true;
          jobs.add(function* () { yield* build(r); }, 'tapa yards');
        }
      }
    },
    missing: false,
    info: () => (rows ? { rows: rows.length, asked: rows.filter((r) => r.built).length, built: rows.filter((r) => r.group).length, missing: rows.filter((r) => !world.ready(r.x, r.z)).length } : null),
  };
}
