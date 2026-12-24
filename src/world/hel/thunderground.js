// What the ground beside the Thunder course is, where the city's registers have no word and its bake took it as paved: the grass bank
// by Itäväylä's bridge, the birches and the gravel fields of Suvilahti, setts along the kerbs (Martin, 24 Dec 2026: "coming out of the
// birdge, the side is tarmacy in the game and under the bridge too"). The outlines are tools/hel/thunder/patches.py's, read off the
// city's air photo of 2026; here they go into the squares' road pictures and into the grid the wheels feel. No picture, piece or
// program more: some 40 outlines filled as their square is painted.
import { SURFACE, surfaceArea } from '../data.js';
import PATCHES from './thunder-patches.json';

// how the ground's program reads each (src/world/roadtex.js: LAWN, LOOSE, TONE0 and PAVER_TONE): [cover, tone, what a wheel feels]
const KIND = {
  tarmac: ['#ff4c00', () => 'rgb(140,132,44)', SURFACE.PAVED],
  gravel: ['#00f', () => null, SURFACE.GRAVEL],
  grass: ['#001400', () => null, SURFACE.GRASS],
  setts: ['#ff4c00', (way) => `rgb(183,${way},255)`, SURFACE.PAVED],
  pavers: ['#ff4c00', (way) => `rgb(60,${way},255)`, SURFACE.PAVED],
  pale: ['#ff4c00', () => 'rgb(212,132,44)', SURFACE.PAVED],
};

// (before the course's own sheet of tarmac: roadOf in thunder.js lies over them)
export function thunderGround(vectors) {
  const over = (vectors.overPaint ||= []), tones = (vectors.toneOver ||= []);
  for (const [kind, [cover, toneOf, feel]] of Object.entries(KIND)) for (const { ring, way } of PATCHES[kind] || []) {
    over.push({ outer: ring, cover });
    const tone = toneOf(way);
    if (tone) tones.push({ outer: ring, tone });
    surfaceArea(ring, feel);
  }
}
