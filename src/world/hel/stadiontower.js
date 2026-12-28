// The lift up the Olympic Stadium's tower and the jump off it (stadiontowersite.js: where; src/world/towerlift.js, towerjump.js: how). The deck itself is a place of
// the recipes' (tools/hel/blender/stadiontower.py), drawn and let go as any landmark (src/world/hel/marks.js); what a car meets of it is made here.
import { jobs } from '../../jobs.js';
import { createTowerJump } from '../towerjump.js';
import { createTowerLift } from '../towerlift.js';
import { SITE } from './stadiontowersite.js';

const NEAR = 900;                                              // (m: the column of light is seen from about there)

export function createStadiumTower(scene, world, { shadows = true, note, busy = () => false } = {}) {
  const lift = createTowerLift(SITE, scene, world, { shadows, note });
  const jump = createTowerJump(SITE, scene, world, { shadows, note });
  const { at: C, target: T, lift: L } = SITE;
  const there = () => world.ready(C[0], C[1]) && world.ready(L[0], L[1]) && world.ready(T[0], T[1]);
  let built = false;
  return {
    lift, jump,
    update(car) {
      if (!car) return;
      jump.update(car, busy());
      if (built || busy() || Math.abs(car.x - C[0]) > NEAR || Math.abs(car.z - C[1]) > NEAR || !there()) return;
      built = true;
      jobs.add(function* () { yield* lift.build(); yield 'frame'; yield* jump.build(); }, 'stadium tower lift', there);
    },
  };
}
