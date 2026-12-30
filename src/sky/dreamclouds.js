// The dream clouds: formations no weather makes, for Riga's skies out of this world (Martin, 29 Dec 2026: "draw some alternative stunningly
// beautiful, ethereal and a bit out of this world cloud formations and sky color theme"). What each is and how it is grown:
// tools/sky/dreams.py, visions.py, galaxies.py. Here is only where they stand; greatclouds.js draws them, with its own program and three pictures a set
// (dream.bin, vision.bin, galaxy.bin), and only a page under a sky that has some (styles.js `dream`, `vision`, `galaxy`, a figure each in the order of
// KINDS) makes or fetches any of it. Of the first twelve skies four are left (he, the next day: "leave only after rain, teal orange, stardrift, storm heart
// and nebula. delete other riga presets"), and with them the clouds they have.
import { STAR_CLOUDS } from './starclouds.js';

const KINDS = ['pillar', '', '', '', '', '', ''];
// (as greatclouds.js has them: how frayed, how fine that is, mother of pearl, to and fro with the wind in m, light, taller by)
const NONE = [0, 1, 0, 0, 1];
const HOW = [[0, 1, 0, 0, 1.1], NONE, NONE, NONE, NONE, NONE, NONE];
// (its picture, degrees round from the sun, km off, its foot in km, how wide in km, its own number)
const LIST = [
  ['pillar0', -17, 27, -2.6, 14.0, 0.1], ['pillar1', 15, 31, -2.6, 14.6, 0.15], ['pillar1', -44, 34, -2.6, 13.4, -0.3], ['pillar0', 49, 33, -2.6, 13.4, -0.4], ['pillar0', 96, 29, -2.6, 14.6, 0.2], ['pillar1', 119, 34, -2.6, 13.4, -0.5],
  ['pillar1', -92, 28, -2.6, 14.6, 0.25], ['pillar0', -116, 34, -2.6, 13.4, -0.6], ['pillar0', 163, 30, -2.6, 14.6, 0.35], ['pillar1', -164, 33, -2.6, 14.6, -0.7],
];
export const DREAM = { name: 'dream clouds', KINDS, HOW, LIST };

// The second set (Martin, 29 Dec 2026, with eleven pictures: "try a few more * ethereal (but somewhat real) cloud types * sky themes and colors ... a touch
// darker too ... "teal and orange""): clouds as they are at their greatest, tools/sky/visions.py (vision.bin; `vision` in a style). HEART is the tower again, lit
// from inside: the same picture, its light in greatclouds.js (VISION_GLSL).
const SEEN = ['tower', 'massif', 'wisp', '', 'bolt', 'heart', ''];
const HOW2 = [[0.10, 5, 0, 0, 1.15], [0.10, 5, 0, 0, 1.15], [0, 1, 0, 900, 2.3], NONE, [0, 1, 0, 0, 1], [0.10, 5, 0, 0, 1.1], NONE];
const TOWERS = [['tower0', -29, 40, -6.8, 33, 0.1], ['tower1', 31, 52, -6.1, 30, -0.3], ['tower1', -74, 46, -5.0, 24, 0.2], ['tower0', 82, 40, -7.0, 34, -0.15], ['tower0', 126, 52, -5.4, 26, 0.4], ['tower1', -120, 40, -5.4, 26, -0.25], ['tower0', 176, 44, -5.4, 26, 0.35], ['tower1', -158, 60, -5.4, 26, 0.6]];
const RANGES = [['massif0', -37, 44, -3.2, 40, 0.1], ['massif1', 38, 46, -3.2, 40, 0.12], ['massif0', -88, 48, -3.2, 38, 0.2], ['massif1', 90, 45, -3.2, 38, -0.25], ['massif0', 138, 48, -3.4, 40, 0.3], ['massif1', -136, 46, -3.4, 40, 0.35], ['massif1', 180, 52, -3.4, 42, -0.4]];
const LIST2 = [
  ...TOWERS, ...RANGES, ...TOWERS.map((v) => [...v, 'heart']),
  ['wisp0', -20, 30, 5.0, 30, 0.1], ['wisp0', 34, 34, 4.6, 32, -0.2], ['wisp0', 84, 30, 4.8, 30, 0.3], ['wisp0', -78, 33, 5.0, 32, -0.15], ['wisp0', -132, 30, 4.8, 30, 0.4], ['wisp0', 138, 33, 4.6, 32, -0.35], ['wisp0', 184, 31, 5.0, 30, 0.45],
  ...TOWERS.map((v, i) => [`bolt${i % 2}`, v[1] + (i % 2 ? 3 : -2), v[2] - 2, 9 + 3 * (i % 3), 14, (i % 4 > 1 ? -1 : 1) * (0.08 + 0.11 * i)]),
];
export const VISION = { name: 'vision clouds', KINDS: SEEN, HOW: HOW2, LIST: LIST2, more: { VISION: 1 } };

// The third set (he, 30 Dec 2026, with two pictures: "galaxy looks nuts. lets build on it further ... change up the clouds. have some movement within the
// cloud formations ... try to recreate these. also combine elements of them to your own look"): walls and banks of cloud lit by Blender, rimmed with silver,
// silk that streams, the Milky Way out of its ember (tools/sky/galaxies.py; how they move and shine: GALAXY in greatclouds.js). The wall stands left of the
// sun, the river goes up to the right of it over the bank, as in the first of the two pictures.
const HOW3 = [[0, 1, 0, 900, 1], [0, 1, 0, 1100, 1], [0, 1, 0, 2600, 1], [0, 1, 0, 2600, 1], [0, 1, 0, 0, 1], NONE, NONE];
const LIST3 = [
  ['river0', 37, 60, 15, 118, 0.1], ['river0', -143, 60, 15, 118, -0.1],
  ['wall0', -37, 40, -4.6, 33, 0.1], ['wall0', -66, 47, -5.0, 36, -0.3], ['wall0', 108, 44, -5.2, 31, -0.2], ['wall0', 140, 52, -5.0, 36, 0.4], ['wall0', -160, 46, -5.0, 32, 0.5],
  ['bank0', 53, 46, -3.6, 58, 0.1], ['bank0', -104, 44, -3.6, 54, -0.2], ['bank0', 172, 48, -3.6, 58, -0.35], ['bank0', -16, 90, -6.5, 96, -0.6],
  ['plume0', -10, 37, 9.5, 27, 0.1], ['plume0', 68, 42, 13, 26, 0.2], ['plume0', -84, 38, 11, 28, -0.3], ['plume0', 128, 40, 11, 28, 0.45], ['plume0', -150, 38, 11, 28, -0.6],
  ['veil0', 30, 36, 2.0, 60, 0.4], ['veil0', -34, 40, 2.4, 56, -0.5], ['veil0', 100, 38, 2.0, 58, 0.55], ['veil0', -102, 38, 2.0, 58, -0.6], ['veil0', 168, 38, 2.0, 60, 0.7],
];
export const GALAXY = { name: 'galaxy clouds', KINDS: ['wall', 'bank', 'veil', 'plume', 'river', '', ''], HOW: HOW3, LIST: LIST3, more: { GALAXY: 1, ...(STAR_CLOUDS ? { STARLIT: 1 } : {}) } };
