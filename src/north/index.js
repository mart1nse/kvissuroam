// What the northern lights do to Finland's two cities (NORTH in src/city.js; Martin, 26 Dec 2026: "bring the jaw dropping eye bleach level up
// by a mile in the nrothern light settings of hämeenlinna and helsinki"), as src/main.js asks for it:
//   curtains.js  the lights themselves, for the sky's program and on the page
//   livesky.js   the sky as it stands now, as a picture (shared.js): what the water, the rails and the car's mirror show of it
//   glow.js      the light they throw on the town, breathing with them
//   water.js     the lights and the moon's path in the water
//   moonshine.js the colour of the moon's shine on the road
// How each is weighed and switched off: tools/sky/README.md, "Under the northern lights".
import { createLiveSky } from './livesky.js';
import { createGlow } from './glow.js';
import { NORTH_WATER, NORTH_WATER_GLSL, NORTH_WATER_BODY } from './water.js';
import { LIVE_SKY } from './shared.js';
import { RAIL_SKY } from './rails.js';
import { MOONSHINE, moonshinePut } from './moonshine.js';
import { ROOM } from '../world/rooms.js';
import { TONES } from '../sky/styles.js';
import { LAYERS, STAR_PX } from '../sky/realsky.js';

export { railMirror } from './rails.js';
export { NORTH_WATER, NORTH_WATER_GLSL, NORTH_WATER_BODY, LIVE_SKY };

// the look's values of its own, by the sliders' names (src/main.js reads and puts them here): how much light the curtains throw on the town, how
// much of them and of the moon is in the water; and the play of light and shade (Martin, the same day): `deep` WIDE SHADE and `edges` WORN EDGES
// of src/corner.js, `fall` STREETS DARKER BELOW of src/world/rooms.js
export const NORTH_LOOK = {
  nglow: 1, nwater: 1, deep: 1, edges: 1, soft: 1,
  get nrails() { return RAIL_SKY.value; }, set nrails(v) { RAIL_SKY.value = v; }, get fall() { return ROOM.uFall.value; }, set fall(v) { ROOM.uFall.value = v; },
  get moonc() { return MOONSHINE.kind; }, set moonc(v) { MOONSHINE.kind = v; },
  get moonf() { return LAYERS.uFace.value.y; }, set moonf(v) { LAYERS.uFace.value.y = v; },
  get moonn() { return LAYERS.uFace.value.z; }, set moonn(v) { LAYERS.uFace.value.z = v; },
};

export function createNorth(renderer, scene, sky, { phone = false } = {}) {
  const live = createLiveSky(renderer, sky, { phone }), glow = createGlow(scene);
  live.whole();
  return {
    live, glow,
    // once a frame, after the sky's clock is set. sun: the light that stands for the moon; mirror: the water's true mirror is there; busy: this
    // frame has sent something to the card. Gives what is left of the sky's even light (the hemisphere's): half of it is the curtains' own while
    // they are up, so the town is no lighter for them but goes with them
    frame(dt, elapsed, sun, mirror, busy, camera) {
      STAR_PX.value = camera.fov * 0.01745 / renderer.domElement.height;
      const much = TONES.value[24 * 3 + 2];      // (fxA.z, how much of the northern lights the sky's style has)
      glow.frame(elapsed, NORTH_LOOK.nglow * much, dt);
      moonshinePut(Math.min(1, much), glow.breath);
      const w = NORTH_WATER.is.value; w.x = Math.min(1, NORTH_LOOK.nwater); w.y = mirror ? 1 : 0; w.z = elapsed % 1000;
      NORTH_WATER.light.value.set(sun.color.r, sun.color.g, sun.color.b).multiplyScalar(sun.intensity * 0.5);
      live.frame(busy);
      return 1 - 0.5 * Math.min(1, NORTH_LOOK.nglow * much);
    },
  };
}
