// The sun's rays and the shade they come through, made anew (NEW_RAYS in src/city.js; Martin, 24 Dec 2026: "revamp the sun rays as a whole"): the
// crowns as the sun sees them, one picture that goes along with the car (canopy.js), the gaps in them (gaps.js), and the rays in the air (light.js).
// The ground, the cars and the grass read the same picture (src/world/treeshade.js), so a ray, the gap it comes through and the patch of sun
// it ends on are one thing. It stands in the place of the sheets of light of src/world/sunrays.js and takes the same sliders.
import { RAYS, RAYS_DECL, RAYS_KEPT, raysEye, raysPut } from './light.js';
import { createCanopy } from './canopy.js';

export const RAYS_LIGHT = { decl: RAYS_DECL, uniforms: RAYS, kept: RAYS_KEPT, eye: raysEye };      // (what the finish's light pass takes: `rays` of createLook in src/look.js)

const WHOLE = 2.75;      // (SUN RAYS as the towns' line has it: the rays at their own strength)
export function createRays({ phone = false, tight = false, sunOffset } = {}) {
  let canopy = null, reach = 100, steps = 24;
  const api = {
    indoors: 0,          // (1 while the camera is in a hall one drives into: no rays fall through its roof)
    amount: WHOLE, light: 1, cloudAmount: 0, mistAmount: 0, air: null,          // (SUN RAYS, the share of it that is in the air, and what the old sheets had beside it; the light's colour is the finish's own, by the sky's style)
    get canopy() { return canopy; },
    // the level's share of the effects: how far the rays are looked for, in how many steps at most
    set detail(k) { reach = phone ? (k < 0.6 ? 70 : 85) : k < 0.6 ? 80 : 110; steps = phone ? (k === 1 ? 24 : k >= 0.6 ? 20 : 16) : k === 1 ? 32 : k >= 0.6 ? 24 : 18; },
    fast: 0,          // (0 to 1: at speed fewer steps, down to six tenths of them; what goes by quicker than the eye follows is an even light there anyway, `uRaySweep`)
    // once the map is there. kit, houses, cast: see canopy.js
    start(renderer, world, opts) { canopy = createCanopy(renderer, world, { phone, tight, sunOffset, ...opts }); },
    // each frame, the camera as it will be drawn; at: what the light is wanted round (x, z); live: somebody drives and sees the road
    update(camera, world, at, live) {
      if (!canopy) return;
      canopy.update(at.x, world.heightAt(at.x, at.z), at.z, live, performance.now());
      raysPut(camera, api.amount / WHOLE * api.light * (1 - api.indoors), reach, Math.round(steps * (1 - 0.4 * api.fast)));
    },
    cloudBeams() {},
  };
  api.detail = 1;
  return api;
}
