// The dream clouds: formations no weather makes, for Riga's skies out of this world (Martin, 29 Dec 2026: "draw some alternative stunningly
// beautiful, ethereal and a bit out of this world cloud formations and sky color theme"). What each is and how it is grown:
// tools/sky/dreams.py. Here is only where they stand; greatclouds.js draws them, with its own program and their own three pictures
// (dream.bin), and only a page under a sky that has some (styles.js `dream`, a figure each in the order of KINDS) makes or fetches any of it.
// The heights go with a sun 20 degrees up (`sunh` in those skies): the gate stands round it, the wings open from under it.
const KINDS = ['gate', 'wing', 'silk', 'pillar', 'isle', '', ''];
// (as greatclouds.js has them: how frayed, how fine that is, mother of pearl, to and fro with the wind in m, light, taller by)
const NONE = [0, 1, 0, 0, 1];
const HOW = [[0, 1, 0, 0, 1.2], [0, 1, 0.12, 0, 3.6], [0, 1, 0.8, 500, 1.2], [0, 1, 0, 0, 1.1], [0, 1, 0, 250, 1.2], NONE, NONE];
// (its picture, degrees round from the sun, km off, its foot in km, how wide in km, its own number)
const LIST = [
  ['gate0', 0, 40, -13.4, 56, 0.2], ['gate0', -128, 48, -4.0, 38, -0.5], ['gate0', 122, 50, -5.0, 36, 0.6],
  ['wing0', 29, 34, -0.8, 42, 0.2], ['wing0', -29, 34, -0.8, 42, -0.2], ['wing0', 112, 38, 1.5, 34, 0.4], ['wing0', -112, 38, 1.5, 34, -0.4], ['wing0', 186, 36, 0, 38, 0.5], ['wing0', 154, 36, 0, 38, -0.5],
  ['silk0', 6, 30, 3.6, 40, 0.1], ['silk0', -52, 34, 3.0, 44, -0.2], ['silk0', 64, 36, 2.6, 46, -0.3], ['silk0', -112, 30, 3.4, 42, 0.4], ['silk0', 124, 31, 3.2, 42, 0.5], ['silk0', 180, 33, 3.0, 46, -0.6],
  ['pillar0', -17, 27, -2.6, 14.0, 0.1], ['pillar1', 15, 31, -2.6, 14.6, 0.15], ['pillar1', -44, 34, -2.6, 13.4, -0.3], ['pillar0', 49, 33, -2.6, 13.4, -0.4], ['pillar0', 96, 29, -2.6, 14.6, 0.2], ['pillar1', 119, 34, -2.6, 13.4, -0.5],
  ['pillar1', -92, 28, -2.6, 14.6, 0.25], ['pillar0', -116, 34, -2.6, 13.4, -0.6], ['pillar0', 163, 30, -2.6, 14.6, 0.35], ['pillar1', -164, 33, -2.6, 14.6, -0.7],
  ['isle1', 25, 16, -4.7, 10.5, 0.1], ['isle0', -18, 28, -1.7, 10.5, 0.15], ['isle1', 7, 46, 0.7, 9, 0.3], ['isle0', -45, 18, -6.4, 12, -0.4], ['isle0', -6, 52, 1.0, 7, -0.25], ['isle0', 52, 34, -2.6, 10, -0.2], ['isle1', 77, 18, -5.5, 11, 0.5],
  ['isle1', -72, 38, -2.1, 10, 0.25], ['isle0', -98, 18, -6.5, 11.5, 0.6], ['isle0', 101, 34, -2.6, 9.5, 0.35], ['isle1', 124, 17, -6.2, 11.5, -0.7], ['isle1', -134, 30, -3.2, 10, -0.45], ['isle0', 156, 38, -2.8, 9.5, 0.55], ['isle0', -166, 18, -6.5, 11.5, -0.8],
];
export const DREAM = { name: 'dream clouds', KINDS, HOW, LIST };
