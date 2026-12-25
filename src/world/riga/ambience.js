// Riga's air and light (Martin, 26 Dec 2026, of twenty things "that would add ambience, richness, fullness, interest, stunningness to the city",
// and of his picture of a narrow street after rain: "some kind of a dampness, mist flowing or haning around? Think of 5 ways"): what drifts, steams and
// shines here in one place, so src/main.js makes it once, asks it once a frame, and knows its sliders by their names alone.
//   src/streetair.js        the five ways of the mist in a street (computers)
//   src/world/wind.js       the one wind all of it drifts by
//   src/world/steam.js      what rises out of drains, covers, chimneys, vents and the market (where: steamplaces.js), src/world/irons.js the covers themselves
//   src/world/hangmist.js   banks of mist on the Daugava, the canal and the harbour basins
import * as THREE from 'three';
import { mistNoiseSteps } from '../../mistnoise.js';
import { windTick } from '../wind.js';
import { createSteam } from '../steam.js';
import { createIrons } from '../irons.js';
import { createHangMist } from '../hangmist.js';
import { SURFACE } from '../data.js';
import { createSteamPlaces } from './steamplaces.js';

// air: createStreetAir's, made before the finish; mist: the mists' colour; sunWay: the way to the sun; streaks: the wet stones' lamps
export function createAmbience(scene, { air, jobs, warmer, mist, sunWay, streaks, phone = false }) {
  const names = new Map();       // a slider's name: [read, write]
  const sunCol = [0.10, 0.045, 0.045];
  warmer.scope(() => jobs.add(mistNoiseSteps, 'the mist\'s noise'));
  if (air) {
    air.give({ mist, sunWay, sunCol });
    for (const k of Object.keys(air.values)) names.set(k, [() => air.values[k], (v) => { air.values[k] = Math.max(0, v); }]);
  }
  let steam = null, irons = null, turn = 0, steamK = 0.7;
  names.set('steam', [() => steamK, (v) => { steamK = Math.max(0, v); if (steam) steam.amount = steamK; }]);
  let river = null, riverK = 0.45;
  names.set('river', [() => riverK, (v) => { riverK = Math.max(0, v); if (river) river.amount = riverK; }]);
  // once the map is there: what needs its houses and its ground
  function build(world, houses) {
    const places = createSteamPlaces(world, { houses });
    steam = createSteam(scene, { ask: places.ask, colour: mist, sunWay, jobs, warmer, phone, lamps: () => streaks?.lamps });
    irons = createIrons(scene, { irons: places.irons, phone });
    places.came = () => { steam.again(); turn++; };
    // (the water's face there: src/world/data.js knows what is water, src/world/scenery.js how high it stands)
    let sq = null;
    const water = (x, z) => {
      if (!sq || x < sq.x0 || x >= sq.x1 || z < sq.z0 || z >= sq.z1) { sq = null; for (const s of world.sectors.values()) if (x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1) { sq = s; break; } }
      return sq?.state !== 'ready' ? undefined : world.surfaceAt(x, z) === SURFACE.WATER ? world.waterLevelAt(x, z) : NaN;
    };
    river = createHangMist(scene, { water, colour: mist, sunWay, jobs, phone });
    river.amount = riverK;
    world.onSectorLoad(() => { steam.again(); river.again(); });
    steam.amount = steamK;
  }
  const box = [0.9, 1.4, 2.2];
  return {
    has: (k) => names.has(k), get: (k) => names.get(k)[0](), put: (k, v) => names.get(k)[1](v),
    // the rung's measure of the effects (applyFx)
    build,
    detail(k) { steam?.detail(k); river?.detail(k); if (air) { air.on = k >= 0.6; air.div = k === 1 ? 2 : 3; } },
    // once a frame before it is drawn. own: the car we drive, its drawn group and whether it brakes (null: none in the picture)
    update(t, dt, camera, world, own, near, reach, lamps) {
      windTick(t);
      if (streaks) streaks.keep = !!air?.active;
      steam?.update(t, dt, camera, own?.car, near, reach);
      river?.update(t, dt, camera, near, reach);
      irons?.update(camera, world, turn + (steam ? steam.filled : 0));
      if (air) {
        if (own) { box[0] = own.car.halfWid; box[1] = 1.4; box[2] = own.car.halfLen; }
        air.update(t, dt, camera, world, { lamps: streaks?.lamps, car: own?.car, group: own?.group, box, brake: own?.brake, reach, k: lamps });
      }
    },
    info: () => [steam?.info(), river?.info()],
  };
}
