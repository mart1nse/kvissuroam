// Riga's air and light (Martin, 26 Dec 2026, of twenty things "that would add ambience, richness, fullness, interest, stunningness to the city",
// and of his picture of a narrow street after rain: "some kind of a dampness, mist flowing or haning around? Think of 5 ways"): what drifts, steams and
// shines here in one place, so src/main.js makes it once, asks it once a frame, and knows its sliders by their names alone.
//   src/streetair.js        the five ways of the mist in a street (computers)
//   src/world/wind.js       the one wind all of it drifts by
//   src/world/steam.js      what rises out of drains, covers, chimneys, vents and the market (where: steamplaces.js), src/world/irons.js the covers themselves
//   src/floodlight.js       the landmarks lit from below (which: floods.js), laid on the frame by src/streetair.js
//   src/world/hangmist.js   banks of mist on the Daugava, the canal and the harbour basins
import * as THREE from 'three';
import { mistNoiseSteps } from '../../mistnoise.js';
import { windTick } from '../wind.js';
import { createSteam } from '../steam.js';
import { STEAM_RISE } from '../steamrise.js';
import { createIrons } from '../irons.js';
import { createStreetClunk } from '../ironclunk.js';
import { createHangMist } from '../hangmist.js';
import { SURFACE } from '../data.js';
import { createFloods } from '../../floodlight.js';
import { FLOODS_RIGA } from './floods.js';
import { createSteamPlaces } from './steamplaces.js';

// (the steam of Riga's covers has the Finnish cities' three forms since 27 Dec 2026; Martin: "the riga manhole cover steams do not look so nice". Its streets are
// lighter than theirs, so each cover and drain gives more, or all but the strongest were lost before the lit stones; and the fine jets at the lid are a third, or under a street lamp they
// read as beams of light; ?steamrise=0 the one before)
const STEAM = new URLSearchParams(location.search).get('steamrise') === '0' ? null : {
  ...STEAM_RISE,
  vert: (kinds) => STEAM_RISE.vert(kinds).replace('vMilk = MILK[form];', 'vMilk = MILK[form] * vec4(0.3, 1.25, 1.0, 1.0);'),
  share(x, z, k, out) { STEAM_RISE.share(x, z, k, out); out[0] *= 1.5; },
};

// air: createStreetAir's, made before the finish; mist: the mists' colour; sunWay: the way to the sun; streaks: the wet stones' lamps
export function createAmbience(scene, { air, jobs, warmer, mist, sunWay, streaks, phone = false, clunk = null }) {
  const names = new Map();       // a slider's name: [read, write]
  const sunCol = [0.10, 0.045, 0.045];
  warmer.scope(() => jobs.add(mistNoiseSteps, 'the mist\'s noise'));
  if (air) {
    air.give({ mist, sunWay, sunCol });
    Object.assign(air.values, { airdeep: 0.35, airlight: 0.4, roofmist: 0.55 });      // (a dry evening's own thin haze; the themes have theirs in src/sky/styles.js)
    for (const k of Object.keys(air.values)) names.set(k, [() => air.values[k], (v) => { air.values[k] = Math.max(0, v); }]);
  }
  let fx = 1, held = false;
  let steam = null, irons = null, wheels = null, turn = 0, steamK = 0.7;
  names.set('steam', [() => steamK, (v) => { steamK = Math.max(0, v); if (steam) steam.amount = steamK; }]);
  const floods = createFloods(scene, FLOODS_RIGA, { phone });
  floods.amount = 0.6;
  if (air) air.floods = floods;
  names.set('flood', [() => floods.amount, (v) => { floods.amount = v; }]);
  let river = null, riverK = 0.45;
  names.set('river', [() => riverK, (v) => { riverK = Math.max(0, v); if (river) river.amount = riverK; }]);
  // once the map is there: what needs its houses and its ground
  let places = null;
  const shops = new Float32Array(12);
  function build(world, houses) {
    places = createSteamPlaces(world, { houses });
    steam = createSteam(scene, { ask: places.ask, colour: mist, sunWay, jobs, warmer, phone, lamps: () => streaks?.lamps, rise: STEAM });
    irons = createIrons(scene, { irons: places.irons, phone });
    if (clunk) wheels = createStreetClunk({ irons: places.irons, clunk });      // (a wheel over one of them is heard)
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
    detail(k) { fx = k; steam?.detail(k); river?.detail(k); if (air) { air.on = k >= 0.6; air.div = k === 1 && !held ? 2 : 3; } },
    // (the hold's step for a card at its limit: src/main.js HOLD)
    set held(v) { held = v; this.detail(fx); },
    // once a frame before it is drawn. own: the car we drive, its drawn group and whether it brakes (null: none in the picture)
    update(t, dt, camera, world, own, near, reach, lamps) {
      windTick(t);
      floods.update(camera, reach);
      if (streaks) streaks.keep = !!air?.active;
      steam?.update(t, dt, camera, own?.car, near, reach);
      river?.update(t, dt, camera, near, reach);
      irons?.update(camera, world, turn + (steam ? steam.filled : 0));
      wheels?.update(own?.car, turn + (steam ? steam.filled : 0));
      if (air) {
        if (own) { box[0] = own.car.halfWid; box[1] = 1.4; box[2] = own.car.halfLen; }
        places?.shops(camera.position.x, camera.position.z, 48, shops);
        air.update(t, dt, camera, world, { lamps: streaks?.lamps, shops, car: own?.car, group: own?.group, box, brake: own?.brake, reach, near, k: lamps });
      }
    },
    floods, info: () => [steam?.info(), river?.info()],
  };
}
