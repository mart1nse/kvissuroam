// What drifts, steams and shines in Estonia's four cities where they have what came later (EE_MORE in src/city.js; Martin, 26 Dec 2026, of the table of all cities' effects: steam, mist on the
// water, landmarks lit from below and clunking covers "all"): the steam, the covers and the mist are src/north/air.js as Finland has them, in the light of a pink evening and less of it;
// the landmarks' light is src/floodlight.js, laid on the frame by src/floodpass.js. src/main.js knows it as Riga's own (src/world/riga/ambience.js), by its sliders' names.
import { CITY, DATA } from '../../city.js';
import { parts } from '../../cities/parts.js';
import { createFloods } from '../../floodlight.js';
import { createNorthAir } from '../../north/air.js';
import { FLOODS_EE } from './floods.js';

const TILES = [['lida', 'lidc'], ['grate', 'grate', 'grater']];      // (the lid with a city's name in it is Helsinki's)

export function createAmbience(scene, { air, ...page }) {
  const all = createNorthAir(scene, page, { base: DATA.replace(/\/$/, ''), own: parts[CITY].STEAM_OWN, tiles: TILES, share: 0.4, glow: [0.02, 0.012, 0.016], steamSun: [0.26, 0.17, 0.15], riverSun: [0.34, 0.2, 0.18] });
  all.put('steam', 0.55); all.put('river', 0.5);
  const floods = createFloods(scene, FLOODS_EE, { phone: page.phone });
  floods.amount = 0.6;
  if (air) air.floods = floods;
  return {
    has: (k) => k === 'flood' || all.has(k), get: (k) => (k === 'flood' ? floods.amount : all.get(k)), put: (k, v) => { if (k === 'flood') floods.amount = v; else all.put(k, v); },
    get gust() { return all.gust; }, build: all.build, floods, info: all.info, held: false,
    detail(k) { all.detail(k); if (air) air.on = k >= 0.6; },
    update(t, dt, camera, world, own, near, reach) {
      floods.update(camera, reach);
      air?.haze(Math.min(near, reach - 1), reach);
      all.update(t, dt, camera, world, own, near, reach, 1);
    },
  };
}
