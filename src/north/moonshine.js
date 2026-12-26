// The moon's shine on the road, under northern lights (Martin, 26 Dec 2026: "the reflection color from the moon. it is currently yellowish white
// and looks nice. would there be some other pogical options for this color?"). The ground's program has two colours for it (SHINE in
// src/world/terrain.js): `mid` where the glow is brightest and `rim` round that. Until a pick it opens as it was, the evening sun's own orange,
// which the finish's film turns cream; the finish warms all that is bright, so what is to be seen as silver is written well on the blue side.
// The look's `moonc` (MOON SHINE in ?tune=1; &set=moonc:3) goes through them.
import { SHINE } from '../world/terrain.js';

const SUN = [1, 0.6, 0.38], SILVER = [0.45, 0.66, 1.15];
const KINDS = [
  { mid: SUN, rim: SUN },                                                  // warm cream, as it was
  { mid: [0.48, 0.68, 1.15], rim: SILVER },                                // silver white: the moon's light on the houses
  { mid: [0.50, 0.70, 1.05], rim: [0, 0.34, 2.1] },                        // silver, blue round it
  { mid: [0.36, 0.86, 0.98], rim: [0, 1.15, 1.0], breathes: true },        // silver, the curtains' green round it as they brighten
  { mid: [0.72, 0.52, 1.7], rim: [0.36, 0.10, 2.1] },                      // rose silver, violet round it
  { mid: [1.6, 0.50, 0.09], rim: [1.35, 0.28, 0.07] },                     // a low moon's copper and amber
];

export const MOONSHINE = { kind: 0 };

// once a frame. much: how much of the northern lights the sky's style has (another style's sun shines as it did); breath: how bright the curtains
// stand against their usual, 0.8 to 1.2
export function moonshinePut(much, breath) {
  const k = KINDS[Math.min(KINDS.length - 1, Math.max(0, Math.round(MOONSHINE.kind)))], up = k.breathes ? Math.min(1, Math.max(0, (breath - 0.85) / 0.25)) : 1;
  put(SHINE.mid.value, k.mid, much, up); put(SHINE.rim.value, k.rim, much, up);
}
function put(v, c, much, up) {
  const r = SILVER[0] + (c[0] - SILVER[0]) * up, g = SILVER[1] + (c[1] - SILVER[1]) * up, b = SILVER[2] + (c[2] - SILVER[2]) * up;
  v.set(SUN[0] + (r - SUN[0]) * much, SUN[1] + (g - SUN[1]) * much, SUN[2] + (b - SUN[2]) * much);
}
