// The new sky's colours, as a list one can change while the page runs (Martin, 24 Dec 2026, of the new clouds and light: "wow
// amazing! however couold perhaps the old sky colors be borught back to some extent? you can think of some totally new artsy
// styles aswell"). Everything the sky, the clouds in it, the scraps at the treetops, the haze and the lights take their colour
// from stands here under one name each, and a style is one set of them. The programs read the one list `TONES` (27 colours), so a
// change of style is numbers in a list: no program, picture or drawing more, and it goes from one to the next in a second and a
// half before one's eyes.
//
// EVENING is what a page opens with: the new sky as a film would see it, with the old sky's gold, hot pink, violet and indigo
// (src/world/sky.js) brought back into it by the look's `skyold` (OLD SKY COLOURS: 0 none of them, 1 all of them, its slits in
// the sun and its stars too). The others are skies of their own, `sky` 1 and up.
//
// A new style: a line in STYLES. What it leaves out is the natural evening's.
import { SKY_KEPT } from '../city.js';

export const EASE = 1.5;      // (seconds from one style to the next, its look's too: themes.js)
export const N = 27;
const DREAMS = 14;              // (room for the dream clouds' kinds, two sets of seven: dreamclouds.js, `dream` and `vision` in a style)
const AT = {
  zen: 0,                    // overhead
  midA: 1, midS: 2,          // half way up, away from the sun and towards it
  lowA: 3, lowS: 4,          // low
  horA: 5, horS: 6,          // at the horizon
  glow: 7,                   // the light round the sun
  ciA: 8, ciS: 9, ciG: 10,   // cirrus, away and towards; its glint before the sun
  acSun: 11, acA: 12, acS: 13, acB: 14,          // altocumulus: the sun's light, the sky's (away, towards), what is left in its shade
  discL: 15, discH: 16, halo: 17,                // the sun's lower and upper edge, the glow on its rim
  under: 18,                 // below the horizon
  cSun: 19, cOver: 20, cSide: 21, cBase: 22,     // the heaped clouds: the sun's light, the sky's from over, from the side, the rest
  fxD: 23,                   // the ring and the two suns beside the sun that ice crystals make, the hole fallen in the altocumulus, how pale the scraps at the treetops are
  fxA: 24,                   // stars, the sun's slits, northern lights
  fxB: 25,                   // the look's amber taken in, mother of pearl, bars of cloud before the sun left out
  fxC: 26,                   // the moon for the sun, how much of the altocumulus and of the cirrus shows
};

const NATURAL = {
  zen: [0.235, 0.275, 0.52], midA: [0.40, 0.42, 0.68], midS: [0.50, 0.50, 0.72], lowA: [0.70, 0.58, 0.76], lowS: [0.98, 0.72, 0.58],
  horA: [0.76, 0.60, 0.70], horS: [1.0, 0.80, 0.56], glow: [1.0, 0.66, 0.34],
  ciA: [0.93, 0.84, 0.90], ciS: [1.0, 0.90, 0.78], ciG: [0.30, 0.20, 0.08],
  acSun: [3.0, 2.15, 1.45], acA: [0.60, 0.58, 0.80], acS: [0.95, 0.74, 0.62], acB: [0.05, 0.045, 0.07],
  discL: [1.0, 0.50, 0.42], discH: [1.0, 0.93, 0.66], halo: [1.0, 0.58, 0.36], under: [0.34, 0.22, 0.34],
  cSun: [3.5, 2.28, 1.50], cOver: [0.44, 0.49, 0.82], cSide: [0.42, 0.36, 0.44], cBase: [0.050, 0.044, 0.066],
  fxA: [0, 0, 0], fxB: [1, 0, 0], fxC: [0, 1, 1], fxD: [0, 0, 0],
  // how much of each great cloud (greatclouds.js: storm, supercell, breaking waves, rolls, jellyfish, mares' tails, mother of pearl), and of the heaped ones, fewer of which stand before them
  // (no style has the supercell since Martin had the lens clouds out: a pile of plates to the eye, as they were. Its slider brings it)
  great: [0.5, 0, 0.45, 0, 0, 0.5, 0, 0.85],
  // the haze away from the sun and towards it, as the screen has it; what the look's amber draws it to; the scraps' own tint
  hazeA: [0.735, 0.60, 0.735], hazeS: [0.975, 0.745, 0.575], warm: [0.91, 0.627, 0.439], rose: [0.95, 0.66, 0.88],
  // the lights: the sun's colour and strength, the sky's and the ground's; the light the air throws round the sun
  sun: [1.0, 0.851, 0.741], sunK: 1, hemi: [0.886, 0.839, 1.0], ground: [0.604, 0.498, 0.588], hemiK: 1, air: [1, 1, 1],
};
// the sky of every other city, in the same places
const OLD = {
  zen: [0.075, 0.055, 0.30], midA: [0.36, 0.21, 0.74], midS: [0.60, 0.29, 0.76], lowA: [0.74, 0.33, 0.70], lowS: [1.0, 0.46, 0.46],
  horA: [0.95, 0.54, 0.58], horS: [1.0, 0.75, 0.38], glow: [1.0, 0.52, 0.34],
  ciA: [0.92, 0.62, 0.90], ciS: [1.0, 0.78, 0.70], ciG: [0.30, 0.17, 0.10],
  acSun: [3.0, 1.45, 1.15], acA: [0.50, 0.30, 0.90], acS: [1.0, 0.44, 0.50], acB: [0.050, 0.026, 0.085],
  discL: [1.0, 0.27, 0.55], discH: [1.0, 0.92, 0.42], halo: [1.0, 0.46, 0.55], under: [0.30, 0.13, 0.36],
  cSun: [3.6, 1.50, 1.20], cOver: [0.44, 0.27, 0.96], cSide: [0.54, 0.20, 0.46], cBase: [0.050, 0.026, 0.090],
  fxA: [1, 1, 0], hazeA: [0.70, 0.49, 0.78], hazeS: [0.99, 0.67, 0.58], rose: [0.98, 0.60, 0.92],
  sun: [1.0, 0.82, 0.74], hemi: [0.90, 0.80, 1.0], ground: [0.61, 0.48, 0.60],
};
// The new clouds before that sky in Estonia's own cities (SKY_KEPT; Martin, 24 Dec 2026: "sky color remains the same in estonia"): the
// clouds there were peach and rose all round and gave the evening half its colour, so these are rosier than the old sky's mix above.
if (SKY_KEPT) {
  Object.assign(OLD, {
    ciA: [1.0, 0.64, 0.74], ciS: [1.0, 0.76, 0.60], ciG: [0.30, 0.18, 0.08],
    acSun: [3.3, 1.55, 1.05], acA: [1.10, 0.52, 0.70], acS: [1.1, 0.55, 0.48], acB: [0.075, 0.034, 0.070],
    cSun: [3.7, 1.60, 1.12], cOver: [0.92, 0.45, 0.72], cSide: [0.78, 0.30, 0.42], cBase: [0.075, 0.034, 0.075],
  });
  // (no breaking waves there: they stand by the sun, right over the road at Toomemägi's start, and read as a row of curls)
  NATURAL.great = [0.5, 0, 0, 0, 0, 0.6, 0, 0.85];
}
// (what a sky over streets still wet has on the ground and in the air: AFTER RAIN's own, for the skies out of this world)
const WET = { sunh: 20, rain: 1, dof: 0.15, wetk: 1.3, wets: 1, wleaf: 1, litwin: 0.9, lamps: 1, leafy: 0.55, creep: 0.35, airdeep: 0.45, airlight: 0.85, roofmist: 0.5, steam: 0.5, river: 1, flood: 1, glow: 0.35, knee: 0.86, shaft: 1.5, srays: 2.2, airsun: 0.5, film: 0.3, patch: 0.4, rough: 0.7, gloss: 0.7, streak: 2, gmist: 0.15, tsat: 0.7, feet: 0.95, curve: 0.36, dusk: 0.25, vig: 0.6, bgrain: 2, dside: 0.6, mdark: 0.25, wear: 0.05 };

export const STYLES = [
  { name: 'EVENING' },
  // white night: a pale sky of eau de nil and cream, and clouds of mother of pearl, as the polar ones in a northern winter
  { name: 'PEARL',
    zen: [0.42, 0.57, 0.72], midA: [0.60, 0.73, 0.81], midS: [0.66, 0.74, 0.78], lowA: [0.81, 0.79, 0.87], lowS: [0.89, 0.79, 0.74],
    horA: [0.89, 0.78, 0.85], horS: [0.93, 0.80, 0.69], glow: [0.20, 0.14, 0.10],
    ciA: [0.97, 0.95, 0.98], ciS: [1.0, 0.97, 0.93], ciG: [0.20, 0.18, 0.14],
    acSun: [2.7, 2.4, 2.1], acA: [0.76, 0.86, 0.94], acS: [0.98, 0.88, 0.84], acB: [0.09, 0.09, 0.11],
    discL: [0.96, 0.62, 0.62], discH: [0.98, 0.86, 0.70], halo: [0.30, 0.20, 0.15], under: [0.52, 0.50, 0.56],
    cSun: [3.1, 2.65, 2.25], cOver: [0.62, 0.80, 0.90], cSide: [0.60, 0.54, 0.62], cBase: [0.085, 0.085, 0.105],
    great: [0, 0, 0, 0, 0, 0.65, 1, 0.42], fxD: [1, 0, 0],
    fxB: [0.3, 1, 0], hazeA: [0.78, 0.78, 0.86], hazeS: [0.97, 0.87, 0.79], warm: [0.95, 0.86, 0.80], rose: [0.92, 0.86, 0.96],
    sun: [1.0, 0.93, 0.85], sunK: 1.05, hemi: [0.88, 0.94, 1.0], ground: [0.62, 0.59, 0.60], hemiK: 1.1, air: [0.9, 1.0, 1.1] },
  // cinema's two colours: a sky of verdigris over a horizon of copper
  { name: 'COPPER',
    zen: [0.045, 0.19, 0.28], midA: [0.11, 0.39, 0.47], midS: [0.33, 0.53, 0.53], lowA: [0.42, 0.60, 0.59], lowS: [0.97, 0.74, 0.48],
    horA: [0.80, 0.65, 0.50], horS: [1.0, 0.77, 0.42], glow: [1.0, 0.58, 0.22],
    ciA: [0.72, 0.86, 0.84], ciS: [1.0, 0.86, 0.66], ciG: [0.32, 0.18, 0.04],
    acSun: [2.2, 0.98, 0.32], acA: [0.08, 0.34, 0.38], acS: [0.66, 0.36, 0.17], acB: [0.02, 0.05, 0.06],
    discL: [1.0, 0.50, 0.26], discH: [1.0, 0.94, 0.66], halo: [1.0, 0.56, 0.24], under: [0.16, 0.26, 0.28],
    cSun: [3.7, 1.62, 0.58], cOver: [0.12, 0.46, 0.52], cSide: [0.34, 0.25, 0.19], cBase: [0.010, 0.040, 0.050],
    great: [0, 0, 1, 0, 1, 0, 0, 0.4], fxD: [0, 1, 0],
    fxB: [0.4, 0, 0], hazeA: [0.50, 0.63, 0.62], hazeS: [0.97, 0.74, 0.50], warm: [0.88, 0.66, 0.44], rose: [0.80, 0.94, 0.90],
    sun: [1.0, 0.80, 0.58], sunK: 1.05, hemi: [0.72, 0.92, 0.95], ground: [0.56, 0.50, 0.42], air: [1.0, 0.92, 0.75] },
  // the last light under a storm: slate above, a band of fire at the horizon, the clouds' bellies crimson
  { name: 'EMBER',
    zen: [0.10, 0.09, 0.17], midA: [0.21, 0.18, 0.31], midS: [0.42, 0.21, 0.31], lowA: [0.42, 0.25, 0.37], lowS: [0.93, 0.31, 0.20],
    horA: [0.68, 0.33, 0.34], horS: [1.0, 0.60, 0.22], glow: [1.0, 0.42, 0.14],
    ciA: [0.60, 0.28, 0.36], ciS: [1.0, 0.46, 0.27], ciG: [0.30, 0.16, 0.04],
    acSun: [1.5, 0.22, 0.09], acA: [0.12, 0.06, 0.13], acS: [0.48, 0.10, 0.07], acB: [0.012, 0.007, 0.016],
    discL: [1.0, 0.30, 0.16], discH: [1.0, 0.82, 0.40], halo: [1.0, 0.38, 0.16], under: [0.20, 0.12, 0.18],
    cSun: [3.4, 0.56, 0.22], cOver: [0.10, 0.10, 0.19], cSide: [0.24, 0.07, 0.09], cBase: [0.014, 0.010, 0.020],
    great: [1, 0, 0, 1, 0, 0, 0, 0.38],
    fxA: [0.5, 0, 0], fxB: [0.3, 0, 0], hazeA: [0.54, 0.40, 0.50], hazeS: [0.97, 0.52, 0.34], warm: [0.90, 0.45, 0.28], rose: [1.0, 0.60, 0.72],
    sun: [1.0, 0.66, 0.46], sunK: 0.95, hemi: [0.74, 0.68, 0.88], ground: [0.52, 0.38, 0.42], hemiK: 0.8, air: [1.05, 0.72, 0.5] },
  // two inks, magenta and cyan, over ultramarine
  { name: 'NEON',
    zen: [0.03, 0.035, 0.20], midA: [0.12, 0.15, 0.60], midS: [0.38, 0.15, 0.70], lowA: [0.46, 0.22, 0.80], lowS: [1.0, 0.28, 0.62],
    horA: [0.86, 0.38, 0.78], horS: [1.0, 0.64, 0.50], glow: [1.0, 0.34, 0.52],
    ciA: [0.46, 0.80, 1.0], ciS: [1.0, 0.56, 0.86], ciG: [0.30, 0.10, 0.20],
    acSun: [1.7, 0.16, 0.86], acA: [0.03, 0.32, 0.86], acS: [0.70, 0.10, 0.62], acB: [0.02, 0.010, 0.09],
    discL: [1.0, 0.16, 0.62], discH: [1.0, 0.90, 0.46], halo: [1.0, 0.34, 0.66], under: [0.20, 0.08, 0.36],
    cSun: [3.5, 0.34, 1.30], cOver: [0.03, 0.50, 0.98], cSide: [0.24, 0.09, 0.62], cBase: [0.022, 0.012, 0.090],
    great: [0, 0, 0, 0, 1, 0.65, 0, 0.42],
    fxA: [1, 1, 0], fxB: [0.2, 0, 0], hazeA: [0.54, 0.42, 0.86], hazeS: [0.99, 0.54, 0.70], warm: [0.96, 0.46, 0.66], rose: [0.86, 0.70, 1.1],
    sun: [1.0, 0.70, 0.80], hemi: [0.72, 0.80, 1.0], ground: [0.56, 0.42, 0.66], air: [1.0, 0.66, 0.95] },
  // an old woodblock print's three inks: paper, one blue wiped down from the top, one red for the sun and the horizon
  { name: 'RED SUN',
    zen: [0.10, 0.21, 0.40], midA: [0.40, 0.54, 0.62], midS: [0.62, 0.68, 0.65], lowA: [0.87, 0.82, 0.69], lowS: [0.91, 0.82, 0.66],
    horA: [0.93, 0.76, 0.60], horS: [0.95, 0.60, 0.43], glow: [0.0, 0.0, 0.0],
    ciA: [0.93, 0.89, 0.78], ciS: [0.95, 0.90, 0.78], ciG: [0, 0, 0],
    acSun: [1.9, 1.62, 1.12], acA: [0.44, 0.52, 0.56], acS: [0.74, 0.70, 0.58], acB: [0.06, 0.08, 0.10],
    discL: [0.86, 0.22, 0.13], discH: [0.90, 0.27, 0.16], halo: [0, 0, 0], under: [0.36, 0.38, 0.42],
    cSun: [2.9, 2.35, 1.55], cOver: [0.28, 0.42, 0.56], cSide: [0.34, 0.36, 0.38], cBase: [0.030, 0.050, 0.085],
    great: [0, 0, 1, 0.5, 0, 1, 0, 0.34],
    fxB: [0, 0, 1], hazeA: [0.80, 0.78, 0.71], hazeS: [0.93, 0.76, 0.61], warm: [0.93, 0.80, 0.64], rose: [0.94, 0.88, 0.76],
    sun: [1.0, 0.88, 0.74], hemi: [0.88, 0.90, 0.92], ground: [0.62, 0.57, 0.50], air: [0.8, 0.6, 0.5] },
  // night: northern lights, stars and a great moon where the sun stood. (More of the long thin clouds than at first, the cirrus' streaks
  // and mares' tails, and fewer heaps: Martin, 24 Dec 2026, "move the balance of cloud types a bit more to the length thin stuff. but just a little".
  // And lighter, he the same day: "make the scene a touch lighter, with still keeping the vibe and northenr ligths": the moon and the sky's
  // light about two and a half times as strong, the haze and the lower sky lifted with them, the northern lights as they were.
  // He again that evening: "reduce just a touch the greenness in the world (but leave it in the sky etc)": the sky's light on the ground, the
  // trees and the houses and the haze before them bluer by a tenth; it was that light that turned the grass emerald. The great clouds as
  // his own sliders had them. And "whats the dark clouds in the pic? ... as more light/white clouds seem to fit here better": the scraps at the
  // treetops, which nothing lights where the moon is not behind them, stood black before the northern lights: pale here, as thin cloud by a
  // full moon is)
  { name: 'AURORA',
    zen: [0.024, 0.045, 0.128], midA: [0.048, 0.136, 0.264], midS: [0.076, 0.187, 0.323], lowA: [0.085, 0.255, 0.374], lowS: [0.178, 0.365, 0.510],
    horA: [0.145, 0.365, 0.451], horS: [0.340, 0.544, 0.663], glow: [0.26, 0.36, 0.50],
    ciA: [0.15, 0.29, 0.38], ciS: [0.40, 0.52, 0.64], ciG: [0.20, 0.24, 0.28],
    acSun: [0.300, 0.450, 0.630], acA: [0.021, 0.090, 0.112], acS: [0.090, 0.180, 0.255], acB: [0.002, 0.004, 0.009],
    discL: [0.68, 0.73, 0.79], discH: [0.78, 0.79, 0.76], halo: [0.38, 0.52, 0.72], under: [0.05, 0.10, 0.15],
    cSun: [0.540, 0.750, 1.020], cOver: [0.015, 0.090, 0.093], cSide: [0.015, 0.030, 0.051], cBase: [0.002, 0.005, 0.010],
    great: [0, 0, 0, 0, 0.6, 1, 0.75, 0.45],
    fxA: [1, 0, 1], fxB: [0, 0, 0], fxC: [1, 0.42, 1], fxD: [1, 0, 1], hazeA: [0.355, 0.49, 0.585], hazeS: [0.51, 0.622, 0.725], warm: [0.432, 0.565, 0.66], rose: [0.70, 0.98, 1.05],
    sun: [0.66, 0.80, 1.0], sunK: 1.05, hemi: [0.59, 0.743, 0.876], ground: [0.24, 0.32, 0.40], hemiK: 1.5, air: [0.20, 0.36, 0.72] },
  // a cassette's cover left in the sun: periwinkle over lilac over rose and peach, all of it light, the clouds cream with aqua in their shade. Riga's
  // (Martin, 24 Dec 2026: "a bit of an artsy vaporwave look ... some hazyenss, fogginess, but not too drastic. Not too dark. Still keep realism")
  { name: 'ROSE',
    zen: [0.27, 0.42, 0.74], midA: [0.49, 0.55, 0.84], midS: [0.66, 0.60, 0.84], lowA: [0.78, 0.66, 0.87], lowS: [1.0, 0.74, 0.71],
    horA: [0.91, 0.69, 0.80], horS: [1.0, 0.82, 0.65], glow: [1.0, 0.60, 0.42],
    ciA: [0.97, 0.88, 0.95], ciS: [1.0, 0.91, 0.84], ciG: [0.28, 0.18, 0.12],
    acSun: [2.9, 2.05, 1.65], acA: [0.60, 0.66, 0.92], acS: [1.0, 0.72, 0.72], acB: [0.06, 0.055, 0.085],
    discL: [1.0, 0.50, 0.52], discH: [1.0, 0.94, 0.70], halo: [1.0, 0.60, 0.50], under: [0.44, 0.36, 0.50],
    cSun: [3.3, 2.28, 1.80], cOver: [0.46, 0.62, 0.94], cSide: [0.54, 0.42, 0.56], cBase: [0.060, 0.056, 0.086],
    great: [0, 0, 0, 0, 0, 0.8, 0.35, 0.7],
    fxB: [0.7, 0.35, 0], hazeA: [0.79, 0.70, 0.86], hazeS: [0.99, 0.80, 0.70], warm: [0.96, 0.74, 0.62], rose: [0.97, 0.74, 0.90],
    sun: [1.0, 0.87, 0.77], sunK: 1.12, hemi: [0.89, 0.88, 1.0], ground: [0.65, 0.57, 0.63], hemiK: 1.55, air: [1.0, 0.96, 1.0] },
  // Riga's five themes (Martin, 25 Dec 2026: "Let's try all? Add a new slide for easier flicking between the new ones"): a sky and, in `look`, what goes
  // with it in the picture, the light and on the ground (themes.js; the names are the sliders' of ?tune=1). None of them dark, the city as real as it
  // stands, and the haze no further off than the page's own, so none loads or draws more. (`own`: no other city's pill or slider goes through them)
  // Baltic amber: a low honey sun through the haze off the Daugava, blue going to straw overhead, long shadows
  { name: 'BALTIC AMBER', own: 'riga',
    zen: [0.30, 0.45, 0.64], midA: [0.54, 0.62, 0.70], midS: [0.76, 0.72, 0.66], lowA: [0.80, 0.72, 0.65], lowS: [1.0, 0.80, 0.55],
    horA: [0.93, 0.78, 0.62], horS: [1.0, 0.84, 0.55], glow: [0.90, 0.54, 0.18],
    ciA: [0.98, 0.90, 0.80], ciS: [1.0, 0.90, 0.68], ciG: [0.32, 0.20, 0.06],
    acSun: [3.1, 2.05, 1.0], acA: [0.66, 0.64, 0.66], acS: [1.0, 0.76, 0.48], acB: [0.065, 0.052, 0.045],
    discL: [1.0, 0.62, 0.28], discH: [1.0, 0.95, 0.68], halo: [1.0, 0.66, 0.28], under: [0.48, 0.36, 0.28],
    cSun: [3.6, 2.30, 1.10], cOver: [0.52, 0.58, 0.68], cSide: [0.60, 0.44, 0.32], cBase: [0.070, 0.055, 0.050],
    great: [0, 0, 0, 0, 0, 0.7, 0, 0.6],
    fxB: [0.8, 0, 0], hazeA: [0.83, 0.75, 0.68], hazeS: [1.0, 0.82, 0.58], warm: [0.98, 0.77, 0.50], rose: [1.0, 0.82, 0.62],
    sun: [1.0, 0.80, 0.54], sunK: 1.25, hemi: [0.96, 0.90, 0.86], ground: [0.68, 0.55, 0.42], hemiK: 1.45, air: [1.1, 0.92, 0.62],
    look: { airdeep: 0.5, airlight: 0.5, roofmist: 0.5, steam: 0.8, river: 0.8, flood: 0.9, sunh: 20, amber: 0.35, shaft: 5, srays: 3, tsat: 0.8, autumn: 1.3, tcon: 0.7, gmist: 0.2, print: 0.25, halo: 0.4, dark: [0.030, 0.014, 0.006], light: [1.05, 1.0, 0.92] } },
  // white night: Midsummer, when it never gets dark: lilac over mint, a pale peach where the sun has gone under, hardly a shadow, the lamps on
  { name: 'WHITE NIGHT', own: 'riga',
    zen: [0.33, 0.35, 0.66], midA: [0.53, 0.54, 0.80], midS: [0.60, 0.62, 0.82], lowA: [0.70, 0.70, 0.88], lowS: [0.72, 0.88, 0.82],
    horA: [0.80, 0.70, 0.86], horS: [0.96, 0.84, 0.76], glow: [0.50, 0.34, 0.24],
    ciA: [0.84, 0.82, 0.95], ciS: [1.0, 0.88, 0.84], ciG: [0.18, 0.14, 0.12],
    acSun: [1.9, 1.35, 1.25], acA: [0.58, 0.66, 0.86], acS: [0.86, 0.76, 0.82], acB: [0.10, 0.10, 0.15],
    discL: [1.0, 0.66, 0.58], discH: [1.0, 0.90, 0.78], halo: [0.80, 0.52, 0.42], under: [0.40, 0.40, 0.54],
    cSun: [1.7, 1.28, 1.22], cOver: [0.48, 0.58, 0.80], cSide: [0.56, 0.52, 0.66], cBase: [0.095, 0.10, 0.15],
    great: [0, 0, 0, 0, 0, 0.7, 0.9, 0.35],
    fxA: [0.25, 0, 0], fxB: [0.2, 0.7, 0], hazeA: [0.70, 0.68, 0.88], hazeS: [0.79, 0.82, 0.87], warm: [0.93, 0.82, 0.80], rose: [0.88, 0.90, 1.02],
    sun: [1.0, 0.84, 0.78], sunK: 0.42, hemi: [0.84, 0.86, 1.0], ground: [0.58, 0.57, 0.66], hemiK: 1.6, air: [0.8, 0.9, 1.1],
    look: { creep: 0.6, airdeep: 0.5, airlight: 0.8, roofmist: 0.9, steam: 0.8, river: 1.2, flood: 1, sunh: 14, amber: 0.05, shaft: 3, srays: 1.6, lamps: 2.2, glow: 0.5, knee: 0.88, gmist: 0.32, tsat: 0.55, tfit: 0.3, dark: [0.012, 0.018, 0.045], light: [0.985, 1.0, 1.01] } },
  // Jugendstil: a printed plate of 1905, cream paper, sage and dusty gold (Alberta iela's fronts)
  { name: 'JUGENDSTIL', own: 'riga',
    zen: [0.44, 0.58, 0.56], midA: [0.63, 0.70, 0.62], midS: [0.72, 0.78, 0.66], lowA: [0.80, 0.79, 0.66], lowS: [0.90, 0.88, 0.71],
    horA: [0.90, 0.82, 0.67], horS: [0.98, 0.90, 0.70], glow: [0.48, 0.32, 0.10],
    ciA: [0.97, 0.94, 0.84], ciS: [1.0, 0.95, 0.80], ciG: [0.16, 0.12, 0.05],
    acSun: [2.6, 2.15, 1.45], acA: [0.68, 0.76, 0.68], acS: [0.94, 0.84, 0.62], acB: [0.085, 0.090, 0.075],
    discL: [0.98, 0.66, 0.34], discH: [1.0, 0.92, 0.66], halo: [0.80, 0.52, 0.24], under: [0.46, 0.46, 0.38],
    cSun: [3.0, 2.48, 1.70], cOver: [0.56, 0.68, 0.62], cSide: [0.56, 0.53, 0.42], cBase: [0.080, 0.088, 0.075],
    great: [0, 0, 0, 0, 0, 0.8, 0, 0.8],
    fxB: [0.4, 0, 0], hazeA: [0.79, 0.79, 0.70], hazeS: [0.93, 0.88, 0.72], warm: [0.94, 0.85, 0.66], rose: [0.98, 0.92, 0.76],
    sun: [1.0, 0.89, 0.70], sunK: 1.1, hemi: [0.92, 0.95, 0.90], ground: [0.66, 0.62, 0.50], hemiK: 1.55, air: [1.0, 0.94, 0.72],
    look: { steam: 0.5, river: 0.3, flood: 0.5, sunh: 24, amber: 0.15, sat: 0.78, green: 0.3, curve: 0.22, tsat: 0.5, autumn: 0.9, grain: 0.022, filmg: 0.7, vig: 0.55, dark: [0.030, 0.042, 0.030], light: [1.03, 1.0, 0.92] } },
  // after the rain: the front going off in grey and violet, the sky under it washed pink, and every stone of the streets wet
  // (its look as Martin set it, 28 Dec 2026, "lets try new latvia defaults": darker by a quarter, the lamps half as strong, less steam and mist,
  // calmer trees; every other value of his line is the page's own in LOOK_OPTS, src/main.js)
  // (CREEPING MIST and STEAM are his of 29 Dec 2026)
  { name: 'AFTER RAIN', own: 'riga',
    zen: [0.150, 0.215, 0.410], midA: [0.270, 0.325, 0.530], midS: [0.45, 0.37, 0.58], lowA: [0.48, 0.42, 0.61], lowS: [0.80, 0.49, 0.53],
    horA: [0.72, 0.52, 0.65], horS: [0.95, 0.63, 0.49], glow: [0.80, 0.42, 0.29],
    ciA: [0.74, 0.65, 0.80], ciS: [1.0, 0.74, 0.72], ciG: [0.24, 0.13, 0.09],
    acSun: [2.5, 1.38, 1.14], acA: [0.27, 0.30, 0.48], acS: [0.84, 0.48, 0.52], acB: [0.034, 0.034, 0.058],
    discL: [1.0, 0.46, 0.44], discH: [1.0, 0.90, 0.68], halo: [0.90, 0.46, 0.36], under: [0.25, 0.22, 0.34],
    cSun: [2.8, 1.56, 1.24], cOver: [0.21, 0.27, 0.45], cSide: [0.36, 0.25, 0.36], cBase: [0.034, 0.034, 0.058],
    great: [0, 0, 0, 0, 0, 0.5, 0.5, 1],
    fxB: [0.5, 0.4, 0], hazeA: [0.53, 0.49, 0.65], hazeS: [0.70, 0.48, 0.50], warm: [0.95, 0.68, 0.56], rose: [0.94, 0.70, 0.84],
    sun: [1.0, 0.80, 0.70], sunK: 0.78, hemi: [0.80, 0.84, 1.0], ground: [0.48, 0.45, 0.57], hemiK: 0.94, air: [0.95, 0.78, 0.86],
    look: { sunh: 20, rain: 1, dof: 0.15, wetk: 1.3, wets: 1, wleaf: 1, litwin: 0.9, bow: 1, lamps: 1, leafy: 0.55, creep: 0.35, airdeep: 0.45, airlight: 0.85, roofmist: 0.7, steam: 0.5, river: 1, flood: 1, glow: 0.35, knee: 0.86, shaft: 1.5, srays: 2.2, airsun: 0.5, film: 0.3, patch: 0.4, rough: 0.7, gloss: 0.7, streak: 2, gmist: 0.15, tsat: 0.7, feet: 0.95, curve: 0.36, dusk: 0.25, vig: 0.66, bgrain: 2, dside: 0.6, mdark: 0.25, wear: 0.05, dark: [0.010, 0.009, 0.032] } },
  // Riga '86: a slide out of a drawer: teal in the shadows, warm reds, faded whites, the film's own grain
  { name: 'RIGA 86', own: 'riga',
    zen: [0.22, 0.46, 0.58], midA: [0.46, 0.64, 0.68], midS: [0.62, 0.73, 0.70], lowA: [0.74, 0.78, 0.72], lowS: [0.90, 0.82, 0.70],
    horA: [0.90, 0.80, 0.68], horS: [0.99, 0.81, 0.66], glow: [0.88, 0.34, 0.16],
    ciA: [0.94, 0.92, 0.84], ciS: [1.0, 0.90, 0.72], ciG: [0.28, 0.16, 0.05],
    acSun: [2.9, 2.0, 1.2], acA: [0.52, 0.68, 0.72], acS: [0.98, 0.76, 0.54], acB: [0.055, 0.070, 0.075],
    discL: [1.0, 0.48, 0.26], discH: [1.0, 0.92, 0.64], halo: [1.0, 0.50, 0.24], under: [0.34, 0.38, 0.38],
    cSun: [3.3, 2.25, 1.35], cOver: [0.38, 0.62, 0.70], cSide: [0.52, 0.44, 0.36], cBase: [0.050, 0.070, 0.078],
    great: [0, 0, 0, 0, 0, 0.6, 0, 0.75],
    fxB: [0.5, 0, 0], hazeA: [0.71, 0.76, 0.73], hazeS: [0.95, 0.80, 0.68], warm: [0.95, 0.76, 0.60], rose: [1.0, 0.84, 0.72],
    sun: [1.0, 0.86, 0.70], sunK: 1.15, hemi: [0.86, 0.95, 0.96], ground: [0.60, 0.56, 0.48], hemiK: 1.4, air: [1.1, 0.88, 0.66],
    look: { steam: 0.9, river: 0.4, flood: 0.5, sunh: 22, amber: 0.2, sat: 0.92, curve: 0.2, vig: 0.85, grain: 0.034, filmg: 1, print: 0.7, halo: 1, fringe: 0.7, tsat: 0.6, autumn: 1, dark: [0.006, 0.044, 0.050], light: [1.06, 0.98, 0.90] } },
  // Five skies out of this world (Martin, 29 Dec 2026: "draw some alternative stunningly beautiful, ethereal and a bit out of this world cloud
  // formations and sky color theme ... absolutely brathtaking and wow effect"), each with a cloud no weather makes (`dream`: a gate round the sun,
  // wings, veils of silk, pillars, islands with falls; dreamclouds.js). The streets stay as wet as after the rain, or they would mirror none of it
  // sky gate: a ring of cloud turning round the sun, molten rose and gold in it, ink blue round it
  { name: 'SKY GATE', own: 'riga',
    zen: [0.070, 0.120, 0.330], midA: [0.150, 0.225, 0.480], midS: [0.42, 0.33, 0.60], lowA: [0.36, 0.36, 0.62], lowS: [0.95, 0.56, 0.50],
    horA: [0.62, 0.48, 0.68], horS: [1.0, 0.72, 0.46], glow: [1.0, 0.56, 0.26],
    ciA: [0.66, 0.60, 0.82], ciS: [1.0, 0.80, 0.68], ciG: [0.34, 0.20, 0.08],
    acSun: [2.8, 1.5, 1.0], acA: [0.22, 0.27, 0.52], acS: [0.90, 0.50, 0.46], acB: [0.030, 0.032, 0.066],
    discL: [1.0, 0.70, 0.40], discH: [1.0, 0.96, 0.78], halo: [1.0, 0.62, 0.32], under: [0.22, 0.20, 0.34],
    cSun: [4.2, 2.05, 1.10], cOver: [0.24, 0.32, 0.68], cSide: [0.62, 0.28, 0.40], cBase: [0.040, 0.034, 0.080],
    great: [0, 0, 0, 0, 0, 1, 0.5, 0], dream: [1, 0, 0, 0, 0, 0, 0],
    fxA: [0.8, 0, 0], fxB: [0.3, 0.3, 1], fxC: [0, 0, 0.45], hazeA: [0.50, 0.46, 0.66], hazeS: [0.92, 0.62, 0.50], warm: [0.96, 0.68, 0.48], rose: [0.98, 0.72, 0.82],
    sun: [1.0, 0.80, 0.62], sunK: 1.0, hemi: [0.78, 0.80, 1.0], ground: [0.52, 0.45, 0.56], hemiK: 1.05, air: [1.1, 0.84, 0.72],
    look: { ...WET, shaft: 2, dusk: 0.15, dark: [0.012, 0.008, 0.034] } },
  // seraph: a pearl morning, two wings of ice opened from under the sun
  { name: 'SERAPH', own: 'riga',
    zen: [0.13, 0.25, 0.62], midA: [0.27, 0.42, 0.78], midS: [0.50, 0.50, 0.80], lowA: [0.74, 0.72, 0.90], lowS: [1.0, 0.80, 0.74],
    horA: [0.92, 0.76, 0.84], horS: [1.0, 0.87, 0.68], glow: [0.72, 0.44, 0.24],
    ciA: [0.98, 0.94, 1.0], ciS: [1.0, 0.94, 0.86], ciG: [0.30, 0.22, 0.14],
    acSun: [3.0, 2.3, 1.8], acA: [0.62, 0.70, 0.94], acS: [1.0, 0.80, 0.76], acB: [0.07, 0.07, 0.10],
    discL: [1.0, 0.80, 0.58], discH: [1.0, 0.98, 0.86], halo: [0.70, 0.46, 0.28], under: [0.46, 0.42, 0.54],
    cSun: [3.8, 2.95, 2.30], cOver: [0.60, 0.74, 1.05], cSide: [0.66, 0.56, 0.68], cBase: [0.10, 0.10, 0.14],
    great: [0, 0, 0, 0, 0, 0.8, 0, 0], dream: [0, 1, 0, 0, 0, 0, 0],
    fxB: [0.3, 0.6, 1], fxC: [0, 0, 0], fxD: [0.7, 0, 0], hazeA: [0.78, 0.74, 0.88], hazeS: [0.99, 0.84, 0.74], warm: [0.98, 0.80, 0.66], rose: [0.98, 0.82, 0.92],
    sun: [1.0, 0.89, 0.78], sunK: 1.15, hemi: [0.90, 0.92, 1.0], ground: [0.66, 0.60, 0.64], hemiK: 1.4, air: [1.0, 0.94, 0.90],
    look: { ...WET, shaft: 0.9, glow: 0.2, dusk: 0.1, vig: 0.4, lamps: 0.6, dark: [0.014, 0.012, 0.030], light: [1.02, 1.0, 1.0] } },
  // opal veils: silk folded over itself in every colour of a shell, aqua and rose over periwinkle
  { name: 'OPAL VEILS', own: 'riga',
    zen: [0.150, 0.190, 0.500], midA: [0.250, 0.380, 0.680], midS: [0.50, 0.42, 0.74], lowA: [0.38, 0.62, 0.78], lowS: [0.90, 0.58, 0.76],
    horA: [0.60, 0.76, 0.82], horS: [1.0, 0.74, 0.72], glow: [0.86, 0.46, 0.52],
    ciA: [0.80, 0.90, 1.0], ciS: [1.0, 0.82, 0.92], ciG: [0.22, 0.16, 0.20],
    acSun: [2.5, 1.7, 1.9], acA: [0.36, 0.56, 0.80], acS: [0.92, 0.60, 0.80], acB: [0.045, 0.055, 0.095],
    discL: [1.0, 0.58, 0.72], discH: [1.0, 0.93, 0.88], halo: [0.95, 0.56, 0.70], under: [0.28, 0.30, 0.46],
    cSun: [2.9, 1.95, 2.10], cOver: [0.36, 0.62, 0.92], cSide: [0.56, 0.40, 0.66], cBase: [0.060, 0.070, 0.120],
    great: [0, 0, 0, 0, 0, 0, 0.9, 0], dream: [0, 0, 1, 0, 0, 0, 0],
    fxA: [0.6, 0, 0], fxB: [0, 1, 1], fxC: [0, 0, 0.3], hazeA: [0.54, 0.62, 0.78], hazeS: [0.86, 0.64, 0.76], warm: [0.94, 0.74, 0.82], rose: [0.90, 0.80, 1.0],
    sun: [1.0, 0.84, 0.86], sunK: 0.92, hemi: [0.78, 0.90, 1.0], ground: [0.52, 0.52, 0.64], hemiK: 1.2, air: [0.95, 0.82, 1.0],
    look: { ...WET, dusk: 0.1, dark: [0.006, 0.014, 0.040] } },
  // nebula: pillars of cloud with stars over them, coral and gold where the sun finds them, teal in their shade
  { name: 'NEBULA', own: 'riga',
    zen: [0.040, 0.085, 0.215], midA: [0.070, 0.225, 0.370], midS: [0.32, 0.22, 0.48], lowA: [0.160, 0.420, 0.500], lowS: [0.86, 0.38, 0.50],
    horA: [0.42, 0.56, 0.60], horS: [1.0, 0.62, 0.44], glow: [1.0, 0.44, 0.34],
    ciA: [0.44, 0.66, 0.76], ciS: [1.0, 0.64, 0.70], ciG: [0.28, 0.12, 0.10],
    acSun: [2.6, 1.2, 1.0], acA: [0.12, 0.34, 0.46], acS: [0.86, 0.36, 0.48], acB: [0.020, 0.038, 0.058],
    discL: [1.0, 0.46, 0.44], discH: [1.0, 0.90, 0.70], halo: [1.0, 0.44, 0.44], under: [0.16, 0.24, 0.32],
    cSun: [4.4, 1.75, 1.15], cOver: [0.14, 0.56, 0.72], cSide: [0.80, 0.20, 0.52], cBase: [0.040, 0.044, 0.090],
    great: [0, 0, 0, 0, 0, 0.7, 0, 0], dream: [0, 0, 0, 1, 0, 0, 0],
    fxA: [1, 0, 0], fxB: [0.2, 0.5, 1], fxC: [0, 0, 0.4], hazeA: [0.38, 0.52, 0.58], hazeS: [0.84, 0.52, 0.52], warm: [0.96, 0.62, 0.52], rose: [0.92, 0.62, 0.84],
    sun: [1.0, 0.78, 0.68], sunK: 0.95, hemi: [0.70, 0.90, 1.0], ground: [0.46, 0.46, 0.54], hemiK: 1.05, air: [1.0, 0.78, 0.84],
    look: { ...WET, dark: [0.004, 0.016, 0.034] } },
  // cloudfalls: islands of cloud afloat over the roofs, their mist falling off the rims, a lagoon for a sky
  { name: 'CLOUDFALLS', own: 'riga',
    zen: [0.030, 0.150, 0.270], midA: [0.055, 0.320, 0.440], midS: [0.24, 0.44, 0.52], lowA: [0.26, 0.58, 0.62], lowS: [0.94, 0.60, 0.46],
    horA: [0.72, 0.78, 0.76], horS: [1.0, 0.76, 0.50], glow: [0.90, 0.46, 0.24],
    ciA: [0.92, 0.98, 1.0], ciS: [1.0, 0.92, 0.82], ciG: [0.28, 0.18, 0.10],
    acSun: [3.0, 2.0, 1.5], acA: [0.44, 0.70, 0.86], acS: [1.0, 0.76, 0.66], acB: [0.05, 0.07, 0.09],
    discL: [1.0, 0.64, 0.44], discH: [1.0, 0.96, 0.78], halo: [0.80, 0.46, 0.28], under: [0.22, 0.32, 0.36],
    cSun: [3.8, 2.30, 1.65], cOver: [0.36, 0.72, 0.92], cSide: [0.70, 0.46, 0.54], cBase: [0.070, 0.090, 0.125],
    great: [0, 0, 0, 0, 0, 0.5, 0, 0], dream: [0, 0, 0, 0, 1, 0, 0],
    fxB: [0.3, 0.2, 1], fxC: [0, 0, 0.6], hazeA: [0.70, 0.76, 0.80], hazeS: [0.98, 0.80, 0.68], warm: [0.98, 0.78, 0.62], rose: [0.98, 0.80, 0.84],
    sun: [1.0, 0.86, 0.72], sunK: 1.12, hemi: [0.84, 0.96, 1.0], ground: [0.60, 0.60, 0.62], hemiK: 1.35, air: [1.0, 0.90, 0.82],
    look: { ...WET, shaft: 1, dusk: 0, vig: 0.45, lamps: 0.7, dark: [0.006, 0.018, 0.030], light: [1.02, 1.0, 0.98] } },
  // Seven more after eleven pictures of his (the same evening: "try a few more * ethereal (but somewhat real) cloud types * sky themes and colors (perhaps
  // some can be a touch darker too and also perhaps try one to be "teal and orange")"): clouds as they stand at their greatest (`vision`, dreamclouds.js)
  // teal and orange: towers of cloud to the top of the weather, gold on the sun's side, slate in their shade, rain under them before a strip of orange
  { name: 'TEAL AND ORANGE', own: 'riga',
    zen: [0.004, 0.125, 0.200], midA: [0.010, 0.255, 0.345], midS: [0.045, 0.355, 0.430], lowA: [0.10, 0.41, 0.47], lowS: [0.90, 0.52, 0.27],
    horA: [0.50, 0.44, 0.38], horS: [1.0, 0.62, 0.24], glow: [1.0, 0.46, 0.12],
    ciA: [0.34, 0.64, 0.68], ciS: [0.95, 0.76, 0.54], ciG: [0.34, 0.18, 0.04],
    acSun: [2.4, 1.1, 0.35], acA: [0.08, 0.26, 0.33], acS: [0.80, 0.38, 0.16], acB: [0.015, 0.035, 0.048],
    discL: [1.0, 0.52, 0.18], discH: [1.0, 0.92, 0.62], halo: [1.0, 0.50, 0.16], under: [0.12, 0.20, 0.24],
    cSun: [4.4, 1.62, 0.36], cOver: [0.02, 0.36, 0.50], cSide: [0.03, 0.17, 0.21], cBase: [0.012, 0.036, 0.054],
    great: [0, 0, 0, 0, 0, 0.7, 0, 0], vision: [1, 0, 0, 0, 0, 0, 0],
    fxB: [0.2, 0, 1], fxC: [0, 0, 0.7], hazeA: [0.33, 0.44, 0.49], hazeS: [0.93, 0.60, 0.36], warm: [0.96, 0.64, 0.38], rose: [0.98, 0.80, 0.66],
    sun: [1.0, 0.76, 0.48], sunK: 1.0, hemi: [0.66, 0.88, 0.96], ground: [0.50, 0.42, 0.34], hemiK: 0.95, air: [1.1, 0.80, 0.52],
    look: { ...WET, dusk: 0.2, dark: [0.000, 0.020, 0.032], light: [1.04, 1.0, 0.93] } },
  // rose canyon: mountains of cloud down both sides of the evening, salmon where it reaches them, slate blue where not
  { name: 'ROSE CANYON', own: 'riga',
    zen: [0.075, 0.275, 0.410], midA: [0.165, 0.420, 0.535], midS: [0.32, 0.50, 0.60], lowA: [0.44, 0.50, 0.58], lowS: [0.98, 0.70, 0.58],
    horA: [0.72, 0.58, 0.60], horS: [1.0, 0.78, 0.60], glow: [0.95, 0.46, 0.26],
    ciA: [0.72, 0.70, 0.76], ciS: [1.0, 0.82, 0.74], ciG: [0.26, 0.14, 0.08],
    acSun: [2.8, 1.35, 0.98], acA: [0.28, 0.36, 0.48], acS: [0.92, 0.52, 0.45], acB: [0.035, 0.042, 0.062],
    discL: [1.0, 0.62, 0.46], discH: [1.0, 0.95, 0.80], halo: [1.0, 0.54, 0.38], under: [0.24, 0.26, 0.34],
    cSun: [4.6, 1.50, 0.92], cOver: [0.08, 0.23, 0.38], cSide: [0.50, 0.17, 0.15], cBase: [0.034, 0.044, 0.072],
    great: [0, 0, 0, 0, 0, 0.6, 0, 0], vision: [0, 1, 0, 0, 0, 0, 0],
    fxB: [0.2, 0.2, 1], fxC: [0, 0, 0.5], hazeA: [0.52, 0.52, 0.60], hazeS: [0.96, 0.68, 0.58], warm: [0.98, 0.70, 0.56], rose: [1.0, 0.72, 0.74],
    sun: [1.0, 0.77, 0.66], sunK: 1.0, hemi: [0.80, 0.88, 1.0], ground: [0.54, 0.46, 0.50], hemiK: 1.05, air: [1.05, 0.80, 0.74],
    look: { ...WET, dark: [0.006, 0.012, 0.028] } },
  // sorbet: sugar clouds, aqua in the shade, hot pink where the light goes by, peach where it lands
  { name: 'SORBET', own: 'riga',
    zen: [0.140, 0.430, 0.760], midA: [0.300, 0.600, 0.840], midS: [0.62, 0.56, 0.86], lowA: [0.60, 0.66, 0.90], lowS: [1.0, 0.64, 0.72],
    horA: [0.92, 0.66, 0.84], horS: [1.0, 0.78, 0.62], glow: [1.0, 0.46, 0.42],
    ciA: [0.82, 0.96, 1.0], ciS: [1.0, 0.82, 0.88], ciG: [0.26, 0.14, 0.14],
    acSun: [3.0, 1.3, 1.6], acA: [0.30, 0.76, 0.98], acS: [1.0, 0.54, 0.78], acB: [0.05, 0.05, 0.11],
    discL: [1.0, 0.56, 0.62], discH: [1.0, 0.96, 0.76], halo: [1.0, 0.52, 0.58], under: [0.36, 0.34, 0.58],
    cSun: [3.7, 1.55, 1.30], cOver: [0.20, 0.82, 1.05], cSide: [0.98, 0.26, 0.78], cBase: [0.050, 0.044, 0.150],
    great: [0, 0, 0, 0, 0, 0, 0, 0], vision: [0, 0.33, 0.45, 0, 0, 0, 0],
    fxB: [0.1, 0.4, 1], fxC: [0, 0, 0.4], hazeA: [0.68, 0.70, 0.90], hazeS: [0.99, 0.70, 0.76], warm: [1.0, 0.72, 0.70], rose: [1.0, 0.72, 0.94],
    sun: [1.0, 0.82, 0.80], sunK: 1.1, hemi: [0.80, 0.94, 1.0], ground: [0.62, 0.52, 0.66], hemiK: 1.3, air: [1.0, 0.84, 0.96],
    look: { ...WET, dusk: 0.1, vig: 0.45, dark: [0.010, 0.008, 0.044] } },
  // stardrift: a full moon, a deep blue full of stars, clouds like breath curling before them over a sea of lilac
  { name: 'STARDRIFT', own: 'riga',
    zen: [0.020, 0.045, 0.165], midA: [0.045, 0.100, 0.300], midS: [0.10, 0.16, 0.39], lowA: [0.12, 0.19, 0.44], lowS: [0.31, 0.32, 0.60],
    horA: [0.30, 0.31, 0.56], horS: [0.56, 0.50, 0.74], glow: [0.30, 0.32, 0.52],
    ciA: [0.40, 0.46, 0.68], ciS: [0.66, 0.66, 0.86], ciG: [0.20, 0.20, 0.28],
    acSun: [0.62, 0.64, 0.95], acA: [0.05, 0.08, 0.20], acS: [0.22, 0.21, 0.40], acB: [0.006, 0.008, 0.022],
    discL: [0.82, 0.82, 0.86], discH: [0.90, 0.88, 0.84], halo: [0.44, 0.46, 0.76], under: [0.10, 0.11, 0.24],
    cSun: [1.9, 1.62, 2.1], cOver: [0.10, 0.15, 0.40], cSide: [0.24, 0.16, 0.42], cBase: [0.022, 0.026, 0.066],
    great: [0, 0, 0, 0, 0, 0.6, 0, 0], vision: [0, 0.3, 1, 0, 0, 0, 0],
    fxA: [2, 0, 0], fxB: [0, 0.3, 1], fxC: [1, 0, 0.5], fxD: [0.6, 0, 0.7], hazeA: [0.35, 0.38, 0.62], hazeS: [0.52, 0.50, 0.74], warm: [0.56, 0.52, 0.76], rose: [0.86, 0.82, 1.1],
    sun: [0.78, 0.80, 1.0], sunK: 0.95, hemi: [0.62, 0.68, 0.98], ground: [0.30, 0.31, 0.46], hemiK: 1.25, air: [0.38, 0.42, 0.80],
    look: { ...WET, dusk: 0.1, lamps: 1.4, dark: [0.006, 0.008, 0.040] } },
  // storm heart: towers lit from inside, cyan, violet and gold, by lightning that swells and goes; peach where the day still is
  { name: 'STORM HEART', own: 'riga',
    zen: [0.038, 0.055, 0.130], midA: [0.075, 0.105, 0.225], midS: [0.21, 0.18, 0.32], lowA: [0.19, 0.20, 0.36], lowS: [0.72, 0.42, 0.37],
    horA: [0.44, 0.34, 0.44], horS: [1.0, 0.63, 0.40], glow: [0.88, 0.40, 0.20],
    ciA: [0.30, 0.32, 0.46], ciS: [0.86, 0.60, 0.56], ciG: [0.22, 0.12, 0.06],
    acSun: [1.5, 0.66, 0.48], acA: [0.07, 0.09, 0.19], acS: [0.46, 0.25, 0.28], acB: [0.010, 0.012, 0.026],
    discL: [1.0, 0.54, 0.36], discH: [1.0, 0.88, 0.66], halo: [0.90, 0.44, 0.26], under: [0.13, 0.13, 0.22],
    cSun: [0.95, 0.42, 0.28], cOver: [0.050, 0.072, 0.165], cSide: [0.055, 0.050, 0.100], cBase: [0.012, 0.015, 0.036],
    great: [0, 0, 0, 0, 0, 0.4, 0, 0], vision: [0, 0, 0, 0, 1, 1, 0],
    fxA: [0.6, 0, 0], fxB: [0.2, 0, 1], fxC: [0, 0, 0.4], hazeA: [0.33, 0.32, 0.46], hazeS: [0.76, 0.52, 0.46], warm: [0.90, 0.58, 0.46], rose: [0.90, 0.68, 0.84],
    sun: [1.0, 0.76, 0.62], sunK: 0.75, hemi: [0.70, 0.74, 1.0], ground: [0.40, 0.36, 0.46], hemiK: 0.95, air: [0.95, 0.70, 0.66],
    look: { ...WET, lamps: 1.3, dusk: 0.2, dark: [0.006, 0.006, 0.036] } },
  // amethyst: violet cloud with a dust of golden stars before and behind it
  { name: 'AMETHYST', own: 'riga',
    zen: [0.050, 0.025, 0.125], midA: [0.115, 0.060, 0.260], midS: [0.26, 0.12, 0.40], lowA: [0.23, 0.14, 0.43], lowS: [0.62, 0.30, 0.52],
    horA: [0.43, 0.27, 0.54], horS: [0.98, 0.58, 0.46], glow: [0.76, 0.32, 0.30],
    ciA: [0.42, 0.32, 0.62], ciS: [0.86, 0.56, 0.72], ciG: [0.24, 0.12, 0.10],
    acSun: [1.5, 0.72, 0.95], acA: [0.12, 0.07, 0.27], acS: [0.48, 0.23, 0.45], acB: [0.014, 0.009, 0.034],
    discL: [1.0, 0.60, 0.50], discH: [1.0, 0.90, 0.74], halo: [0.86, 0.42, 0.46], under: [0.17, 0.11, 0.28],
    cSun: [2.5, 0.92, 0.95], cOver: [0.17, 0.08, 0.46], cSide: [0.38, 0.12, 0.42], cBase: [0.028, 0.016, 0.076],
    great: [0, 0, 0, 0, 0, 0, 0, 0], vision: [0, 0, 0.36, 0, 0, 0, 1],
    fxA: [2, 0, 0], fxB: [0, 0.3, 1], fxC: [0, 0, 0.3], hazeA: [0.42, 0.33, 0.57], hazeS: [0.80, 0.51, 0.58], warm: [0.92, 0.60, 0.60], rose: [0.92, 0.68, 1.0],
    sun: [1.0, 0.76, 0.76], sunK: 0.85, hemi: [0.80, 0.72, 1.0], ground: [0.43, 0.35, 0.50], hemiK: 1.1, air: [0.92, 0.66, 0.92],
    look: { ...WET, lamps: 1.3, dusk: 0.1, dark: [0.016, 0.004, 0.044] } },
  // milky way: no sun and no moon: the galaxy stands up out of an ember along the horizon
  { name: 'MILKY WAY', own: 'riga',
    zen: [0.016, 0.022, 0.066], midA: [0.032, 0.046, 0.125], midS: [0.055, 0.056, 0.145], lowA: [0.085, 0.092, 0.205], lowS: [0.30, 0.17, 0.24],
    horA: [0.24, 0.18, 0.28], horS: [0.90, 0.47, 0.25], glow: [0.30, 0.13, 0.06],
    ciA: [0.16, 0.16, 0.27], ciS: [0.42, 0.28, 0.32], ciG: [0.06, 0.04, 0.03],
    acSun: [0.3, 0.2, 0.2], acA: [0.03, 0.03, 0.07], acS: [0.12, 0.07, 0.09], acB: [0.003, 0.003, 0.010],
    discL: [0.5, 0.3, 0.3], discH: [0.5, 0.3, 0.3], halo: [0, 0, 0], under: [0.09, 0.08, 0.16],
    cSun: [3.6, 1.9, 0.95], cOver: [0.36, 0.48, 1.20], cSide: [1.35, 0.50, 0.86], cBase: [0.008, 0.008, 0.024],
    great: [0, 0, 0, 0, 0, 0, 0, 0], vision: [0, 0, 0, 1, 0, 0, 0],
    fxA: [2, 0, 0], fxB: [0, 0, 1], fxC: [-1, 0, 0.25], hazeA: [0.27, 0.25, 0.40], hazeS: [0.56, 0.36, 0.38], warm: [0.72, 0.46, 0.40], rose: [0.80, 0.70, 0.95],
    sun: [0.90, 0.80, 0.98], sunK: 0.55, hemi: [0.68, 0.70, 1.0], ground: [0.34, 0.30, 0.42], hemiK: 1.15, air: [0.55, 0.45, 0.65],
    look: { ...WET, lamps: 1.7, dusk: 0, shaft: 0.3, srays: 0.8, lowc: 0.12, dark: [0.006, 0.006, 0.032] } },
];

// what the programs read (a typed list: three.js hands it to the card as it stands, and every material shares the one)
export const TONES = { value: new Float32Array(N * 3) };
export const TONES_GLSL = `uniform vec3 uTone[${N}];\n${Object.entries(AT).map(([k, i]) => `#define T_${k} uTone[${i}]`).join('\n')}\n`;
// how far the haze leans from the natural evening's, away from the sun and towards it, and the light in it (haze.js): nothing at 0
export const HAZE_LEAN = { value: new Float32Array(9) };

const REST = ['hazeA', 'hazeS', 'warm', 'rose', 'sun', 'hemi', 'ground', 'air'], M = N + REST.length, GREAT = NATURAL.great.length, ALL = M * 3 + 2 + GREAT + DREAMS;
// a style as one list of numbers: the programs' colours, the rest, the two strengths, the great clouds
function numbers(s, old) {
  const o = new Float32Array(ALL), put = (i, v) => { o[i * 3] = v[0]; o[i * 3 + 1] = v[1]; o[i * 3 + 2] = v[2]; };
  const of = (k) => { const a = s[k] || NATURAL[k], b = old > 0 && OLD[k]; return b ? a.map((v, i) => v + (b[i] - v) * old) : a; };
  for (const k in AT) put(AT[k], of(k));
  REST.forEach((k, i) => put(N + i, of(k)));
  o[M * 3] = s.sunK ?? 1; o[M * 3 + 1] = s.hemiK ?? 1; o.set(s.great || NATURAL.great, M * 3 + 2); if (s.dream) o.set(s.dream, M * 3 + 2 + GREAT); if (s.vision) o.set(s.vision, M * 3 + 9 + GREAT);
  return o;
}
const NAT = numbers(STYLES[0], 0);

// change(tone): told the colours outside the programs each time they move: the haze's mean, what amber draws it to, the scraps'
// tint, the lights' (as the screen has them); settled(): once they stand still again
export function createStyles({ style = 0, old = 0, change = () => {}, settled = () => {} } = {}) {
  let to = null, from = null, k = 1, moved = false;
  const now = new Float32Array(ALL);
  const tone = { haze: [0, 0, 0], warm: [0, 0, 0], rose: [0, 0, 0], sun: [0, 0, 0], hemi: [0, 0, 0], ground: [0, 0, 0], air: [0, 0, 0], sunK: 1, hemiK: 1, great: now.subarray(M * 3 + 2), dream: now.subarray(M * 3 + 2 + GREAT), vision: now.subarray(M * 3 + 9 + GREAT) };
  const take = (into, name) => { const i = (N + REST.indexOf(name)) * 3; into[0] = now[i]; into[1] = now[i + 1]; into[2] = now[i + 2]; };
  function show() {
    TONES.value.set(now.subarray(0, N * 3));
    const A = N * 3, S = A + 3, L = HAZE_LEAN.value, air = (N + REST.indexOf('air')) * 3;
    for (let i = 0; i < 3; i++) {
      const mean = (now[A + i] + now[S + i]) / 2, nat = (NAT[A + i] + NAT[S + i]) / 2;
      tone.haze[i] = mean;
      L[i] = now[A + i] / mean / (NAT[A + i] / nat) - 1; L[3 + i] = now[S + i] / mean / (NAT[S + i] / nat) - 1; L[6 + i] = now[air + i] - 1;
    }
    for (const n of ['warm', 'rose', 'sun', 'hemi', 'ground', 'air']) take(tone[n], n);
    tone.sunK = now[M * 3]; tone.hemiK = now[M * 3 + 1];
    change(tone);
  }
  const aim = () => numbers(STYLES[style], style === 0 ? old : 0);
  now.set(aim()); show();
  return {
    tell() { change(tone); },
    again() { moved = true; },      // (what is made of the colours once they stand, made once more)
    get style() { return style; }, get still() { return !moved; }, get old() { return old; },
    // (soft: over a second and a half; else at once)
    set(s, o, soft = true) {
      s = Math.min(STYLES.length - 1, Math.max(0, Math.round(s))); o = Math.min(1, Math.max(0, o));
      if (s === style && o === old) return;
      style = s; old = o; to = aim(); from = now.slice(); k = soft ? 0 : 1;
      if (!soft) { now.set(to); show(); }
      moved = true;
    },
    // once a frame
    step(dt) {
      if (!moved) return;
      if (k < 1) {
        k = Math.min(1, k + dt / EASE);
        const e = k * k * (3 - 2 * k);
        for (let i = 0; i < now.length; i++) now[i] = from[i] + (to[i] - from[i]) * e;
        show();
      }
      if (k >= 1) { moved = false; settled(); }
    },
  };
}
