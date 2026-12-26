// What grows, lies and moves outdoors in Hämeenlinna and Helsinki under the northern lights (Martin, 26 Dec 2026, of the ten and ten ideas: leaves that swirl, moss
// in the cracks, reeds, creeper, birds, "visible wind", "Start builing, use blender. add also to the racetracks which might apply"):
// this file only holds them together. `?nature=0` without all of it. Each has a file of its own beside this one.
import * as THREE from 'three';
import { FIN_LOOK, NEW_LOOK } from '../../city.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { createLitter } from '../../race/litter.js';
import { WIND, gustAt, windTick } from '../wind.js';
import { createCreeper } from './creeper.js';
import { createShore } from './shore.js';
import { createFlocks } from './flocks.js';
import { FALLEN, LEAVES, MOSS, createFallen } from './fallen.js';

export const NATURE = typeof location === 'undefined' || !/[?&]nature=0/.test(location.search);
// (whether the whole map has its fallen leaves from here: Ahvenisto's own then stay away)
export const FALLEN_EVERYWHERE = NATURE && LEAVES && FIN_LOOK && NEW_LOOK;

/** sun: the light's way (lights.sunOffset); sound(kind, level): what is heard under the car, or null. */
export function createNature(scene, world, { phone = false, sun, sound = null, send = null, road = null }) {
  if (!NATURE) return { update() {}, frame() { windTick(performance.now() / 1000); }, info: () => null };
  const group = still(new THREE.Group()); group.name = 'nature'; scene.add(group);
  const wind = WIND.value;
  const litter = LEAVES || MOSS ? createLitter({ world, phone, sun, kinds: FALLEN, units: ['data/nature/ground.bin'], room: phone ? 2600 : 9000, most: phone ? 24 : 60, sound }) : null;
  const fallen = litter ? createFallen(litter, world, { phone, wind }) : null;
  const creeper = createCreeper(group, world, { phone, send, road }), shore = createShore(group, world, { phone, send }), flocks = createFlocks(group, world, { phone, rings: shore ? shore.rings : null, road });
  let ready = false;
  if (litter) jobs.add(function* () { yield* litter.build(group, litter.list()); ready = true; }, 'fallen leaves, shapes');
  let last = 0;
  return {
    group,
    // among the places that build as the car comes near
    update(car) { if (ready) fallen.update(car); creeper?.update(car); shore?.update(car); flocks?.update(car); },
    // once a frame: round whom, the player's own car or null, the time since the last, the other cars
    frame(at, own, dt, others) {
      const now = performance.now() / 1000;
      windTick(now); flocks?.frame(now, own, others);
      if (!ready || !at) return;
      litter.update(at, own, dt, others);
      if (dt > 0 && now - last < 1) { litter.breeze(gustAt, wind.x, wind.y); if (LEAVES) fallen.shed(gustAt, now, at.x, at.z); }
      last = now;
    },
    info: () => ({ ready, ...fallen?.info(), litter: litter?.info(), creeper: creeper?.info(), shore: shore?.info(), birds: flocks?.info() }),
    litter, fallen, creeper, shore, flocks,
  };
}
