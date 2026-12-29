// What grows, lies and moves outdoors in Hämeenlinna and Helsinki under the northern lights (Martin, 26 Dec 2026, of the ten and ten ideas: leaves that swirl, moss
// in the cracks, reeds, creeper, birds, "visible wind", "Start builing, use blender. add also to the racetracks which might apply"):
// this file only holds them together. `?nature=0` without all of it. Each has a file of its own beside this one. And of Estonia's four cities behind ?fin=1
// (EE_MORE, src/city.js; Martin, the same day, of a numbered table: "17, 18, 19 ... 21"), all but the reeds: their waters are asked only for the gulls' posts.
import * as THREE from 'three';
import { EE_MORE, FIN_LOOK, NEW_LOOK } from '../../city.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { createLitter } from '../../race/litter.js';
import { WIND, gustAt, windTick } from '../wind.js';
import { createCreeper } from './creeper.js';
import { createShore, outlines } from './shore.js';
import { createFlocks } from './flocks.js';
import { FALLEN, LEAVES, MOSS, createFallen } from './fallen.js';
import * as EE from '../ee/birds.js';
import { LAP_BITS, LAP_KINDS, LAP_ROOM, createLapBits } from '../ee/lapbits.js';

export const NATURE = typeof location === 'undefined' || !/[?&]nature=0/.test(location.search);
// (whether the whole map has its fallen leaves from here: Ahvenisto's own then stay away)
export const FALLEN_EVERYWHERE = NATURE && LEAVES && FIN_LOOK && NEW_LOOK;

/** sun: the light's way (lights.sunOffset); sound(kind, level): what is heard under the car, or null. */
export function createNature(scene, world, { phone = false, sun, sound = null, send = null, road = null, scare = null, keep = null }) {
  if (!NATURE) return { update() {}, frame() { windTick(performance.now() / 1000); }, info: () => null };
  const group = still(new THREE.Group()); group.name = 'nature'; scene.add(group);
  const wind = WIND.value;
  const laps = EE_MORE && LAP_BITS;                                                // (rubber and stones on the timed laps there go with the leaves: one engine)
  const litter = LEAVES || MOSS ? createLitter({ world, phone, sun, kinds: laps ? { ...FALLEN, ...LAP_KINDS } : FALLEN, units: laps ? ['data/nature/ground.bin', 'data/litter/units.bin'] : ['data/nature/ground.bin'], room: (phone ? 2600 : 9000) + (laps ? LAP_ROOM(phone) : 0), most: phone ? 24 : 60, sound }) : null;
  const fallen = litter ? createFallen(litter, world, { phone, wind, keepOut: EE_MORE ? EE.bare : null }) : null;
  const loose = litter && laps ? createLapBits(litter, world, phone, group) : null;
  const creeper = createCreeper(group, world, { phone, send, road, keep }), shore = EE_MORE ? null : createShore(group, world, { phone, send });
  let waters = null;
  if (EE_MORE) jobs.add(function* () { waters = yield* outlines(world); }, 'shores');
  const flocks = createFlocks(group, world, EE_MORE ? { phone, rings: () => waters, road, scare, keep, places: EE.places(phone), water: EE.over(phone, world.meta.riverLevel || 0), tracks: EE.TRACKS } : { phone, rings: shore ? shore.rings : null, road, scare, keep });
  let ready = false;
  if (litter) jobs.add(function* () { yield* litter.build(group, litter.list()); ready = true; }, 'fallen leaves, shapes');
  let last = 0;
  return {
    group,
    // among the places that build as the car comes near
    update(car) { if (ready) { fallen.update(car); loose?.update(car); } creeper?.update(car); shore?.update(car); flocks?.update(car); },
    // once a frame: round whom, the player's own car or null, the time since the last, the other cars
    frame(at, own, dt, others) {
      const now = performance.now() / 1000;
      windTick(now); flocks?.frame(now, own, others);
      if (!ready || !at) return;
      litter.update(at, own, dt, others);
      if (dt > 0 && now - last < 1) { litter.breeze(gustAt, wind.x, wind.y); if (LEAVES) fallen.shed(gustAt, now, at.x, at.z); }
      last = now;
    },
    info: () => ({ ready, ...fallen?.info(), litter: litter?.info(), loose: loose?.info(), creeper: creeper?.info(), shore: shore?.info(), birds: flocks?.info() }),
    litter, fallen, creeper, shore, flocks,
  };
}
