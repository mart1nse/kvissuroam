// The air of Finland's two cities under the northern lights (Martin, 26 Dec 2026, of ten elements for them: mist off the water, steam out of drains and
// chimneys, "i especially like 5 (if we have info on the drains and street sewage top caps opoenings etc)"; "add also to the racetracks which might apply"):
//   src/world/steam.js        what rises out of covers, drains, chimneys, kitchens' vents (where: src/world/steamplaces.js)
//   src/world/lids.js         the iron lids and grates it rises out of
//   src/world/hangmist.js     banks of mist on the harbour, the bays, the lake and Ahvenisto's pond, faintly the colour of the lights over them
//   src/world/groundmist.js   the low mist the page has: thicker where water lies near, so it comes ashore over quays and lawns
//   src/world/wind.js         the one wind all of it drifts by
// The same figures, by name, as Riga's own air (src/world/riga/ambience.js), so src/main.js has one line for either.
import * as THREE from 'three';
import { mistNoiseSteps } from '../mistnoise.js';
import { gustAt } from '../world/wind.js';
import { createSteam } from '../world/steam.js';
import { STEAM_RISE } from '../world/steamrise.js';
import { createLids } from '../world/lids.js';
import { createHangMist } from '../world/hangmist.js';
import { createSteamPlaces } from '../world/steamplaces.js';
import { createStreetClunk } from '../world/ironclunk.js';
import { SURFACE } from '../world/data.js';

const GLOW = [0.035, 0.105, 0.115];      // (what the curtains' light leaves in what hangs in the air)

// mist: the mists' colour; sunWay: the way to the light that stands for the moon. What a city says of itself: base its files, own its places by
// hand (steamplaces.js), tiles its lids (lids.js), chimneys where its houses are no recipes, hollows [x, z, radius, how much] where low mist lies without water,
// share how many of its chimneys smoke; and the light it hangs in: glow the sky's own in it, steamSun and riverSun what the sun or the moon adds towards itself
export function createNorthAir(scene, { jobs, warmer, mist, sunWay, phone = false, clunk = null }, { base, own = [], tiles, chimneys = null, hollows = [], share, glow = GLOW, steamSun = [0.15, 0.17, 0.19], riverSun = [0.20, 0.26, 0.28] }) {
  const names = new Map(), pale = new THREE.Color(), shore = { x: 0, z: 0, r: 85, add: 0 };
  let steam = null, lids = null, river = null, wheels = null, low = [], turn = 0, steamK = 0.8, riverK = 0.6, breath = 1, gust = 1, look = 0, want = 0;
  names.set('steam', [() => steamK, (v) => { steamK = Math.max(0, v); if (steam) steam.amount = steamK; }]);
  names.set('river', [() => riverK, (v) => { riverK = Math.max(0, v); if (river) river.amount = riverK; look = 0; }]);
  warmer.scope(() => jobs.add(mistNoiseSteps, 'the mist\'s noise'));
  // where the low mist lies thicker: a hollow the camera is in, else the nearest bank on the water (asked for twice a second)
  function ashore(c) {
    let x = 0, z = 0, r = 85, k = 0, best = 1e9;
    for (let i = 0; i < hollows.length; i++) { const h = hollows[i], d = Math.sqrt((h[0] - c.x) ** 2 + (h[1] - c.z) ** 2); if (d < h[2] + 45) { x = h[0]; z = h[1]; r = h[2]; k = h[3]; best = 0; } }
    if (best > 0) {
      const P = river.mesh.geometry.getAttribute('aAt').array, n = river.mesh.geometry.instanceCount;
      for (let i = 0; i < n * 4; i += 4) { const d = (P[i] - c.x) ** 2 + (P[i + 2] - c.z) ** 2; if (d < best) { best = d; x = P[i]; z = P[i + 2]; } }
      if (best < 22500) k = 0.55;
    }
    want = k * Math.min(1.6, riverK / 0.6);
    // (it goes where the car goes, never in a jump: out first, then in at the new place)
    if ((x - shore.x) ** 2 + (z - shore.z) ** 2 > 900 && shore.add > 0.02) want = 0;
    else if (k > 0) { shore.x = x; shore.z = z; shore.r = r; }
  }
  return {
    has: (k) => names.has(k), get: (k) => names.get(k)[0](), put: (k, v) => names.get(k)[1](v),
    // how hard the wind blows where the camera stands (0 a lull, 1 a gust's middle)
    get gust() { return gust; },
    // once the map is there. houses: its recipe houses, whose chimneys smoke; lamps: () => the street lamps near the eye, { N, X, Y, Z } (null: none told);
    // mists: the page's own low mists
    build(world, houses, lamps = null, mists = []) {
      const places = createSteamPlaces(world, { houses, chimneys, base, own, share });
      low = mists.filter(Boolean);
      warmer.scope(() => {
        steam = createSteam(scene, { ask: places.ask, colour: pale, sunWay, jobs, warmer, phone, lamps, rise: STEAM_RISE, sunCol: steamSun });
        lids = createLids(scene, { irons: places.irons, jobs, tiles, phone });
        // (the water's face there: src/world/data.js knows what is water, src/world/scenery.js how high it stands)
        let sq = null;
        const water = (x, z) => {
          if (!sq || x < sq.x0 || x >= sq.x1 || z < sq.z0 || z >= sq.z1) { sq = null; for (const s of world.sectors.values()) if (x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1) { sq = s; break; } }
          return sq?.state !== 'ready' ? undefined : world.surfaceAt(x, z) === SURFACE.WATER ? world.waterLevelAt(x, z) : NaN;
        };
        river = createHangMist(scene, { water, colour: pale, sunWay, jobs, phone, sunCol: riverSun });
      });
      if (clunk) wheels = createStreetClunk({ irons: places.irons, clunk });      // (a wheel over one of them is heard)
      places.came = () => { steam.again(); turn++; };
      steam.amount = steamK; river.amount = riverK;
      for (const m of low) m.spot = shore;
      world.onSectorLoad(() => { steam.again(); river.again(); });
    },
    // the rung's measure of the effects (applyFx)
    detail(k) { steam?.detail(k); river?.detail(k); },
    // once a frame before it is drawn. own: the car we drive ({ car }, null: none in the picture); lights: how bright the curtains stand (1 their usual)
    update(t, dt, camera, world, own, near, reach, lights = 1) {
      // (the wind's clock is set once a frame by src/world/fin/nature.js; a second one here, from another clock, had every plant jump)
      gust = gustAt(camera.position.x, camera.position.z);
      if (!steam) return;
      // (what hangs in the air takes the lights' own colour a little, and breathes with them)
      breath += (lights - breath) * Math.min(1, dt * 1.5);
      pale.copy(mist); pale.r += glow[0] * breath; pale.g += glow[1] * breath; pale.b += glow[2] * breath;
      steam.update(t, dt, camera, own?.car, near, reach);
      river.update(t, dt, camera, near, reach);
      lids.update(camera, world, turn + steam.filled);
      wheels?.update(own?.car, turn + steam.filled);
      if (low.length) {
        if ((look -= dt) <= 0) { look = 0.5; ashore(camera.position); }
        shore.add += (want - shore.add) * Math.min(1, dt * 0.8);
      }
    },
    info: () => [steam?.info(), river?.info(), lids?.shown, { ...shore }],
  };
}
