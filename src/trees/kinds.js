// The trees by their kind (Helsinki's street and park trees, https://www.hel.fi/static/hkr/julkaisut/2007/puutilasto2007.pdf : limes a
// third of the street trees, then silver birch, Norway maple, wych elm and whitebeam; pine, birch and oak in the parks), by the
// numbers src/world/scenery.js keeps its trees in. A map says one with 16 + the number in a tree's record.
//   file     its leaves and shape, public/data/trees/<file>.bin (tools/trees/)
//   leaf     an old or shaded leaf's colour and a young or lit one's, as they are in full white light
//   turn     what its first turning leaves come to, and how many of them there are in late August
//   bark     its cracks and its ridges low on the stem; upper: the same high up and on the limbs, from which share of its height
//   dots     what stands among the leaves (a rowan's berries)
//   thru     how much of the sun comes through its leaves; sway: how far the wind takes its top; edge: how far a spray turns from the eye before it goes; full: how much its cover is made up for in
//            the far picture's smaller copies; grain: how often a metre the leaves of grain.js come again over a far one, across and up;
//            leaves: the kind whose leaves and bark it wears (an open form: its file is the tree alone)
//            bloom: it is in flower (below)
//            fleck: how much of the sun its shadow lets through in small round spots (shade.js)
import { HML, HEL, EE_MORE } from '../city.js';
import { TOUCH } from '../touch.js';
import GREAT_LIST from './greats.json';
import { BROAD, SMALL, SPRUCE, PINE } from '../world/leafedge.js';
const K = (file, leaf, turn, bark, o) => ({ file, leaf, turn, bark, upper: null, dots: [0.4, 0.09, 0.03], thru: 0.9, sway: 0.13, edge: 0.34, full: 0.45, grain: [0.55, 0.55], fleck: 1, ...o });
export const KINDS = {
  0: K('lime', [[0.044, 0.076, 0.024], [0.135, 0.205, 0.056]], [[0.42, 0.30, 0.035], 0.10], [[0.035, 0.030, 0.026], [0.25, 0.225, 0.19]], {}),
  1: K('birch', [[0.038, 0.082, 0.018], [0.135, 0.225, 0.045]], [[0.52, 0.36, 0.04], 0.16], [[0.030, 0.027, 0.026], [0.72, 0.69, 0.64]], { upper: [[0.05, 0.035, 0.028], [0.36, 0.30, 0.26], 0.55], sway: 0.16 }),
  2: K('oak', [[0.026, 0.058, 0.013], [0.098, 0.172, 0.032]], [[0.30, 0.19, 0.03], 0.05], [[0.026, 0.022, 0.019], [0.21, 0.19, 0.16]], { thru: 0.75, sway: 0.09 }),
  3: K('aspen', [[0.036, 0.074, 0.022], [0.128, 0.205, 0.055]], [[0.55, 0.37, 0.035], 0.12], [[0.045, 0.043, 0.036], [0.36, 0.36, 0.28]], { sway: 0.18 }),
  4: K('spruce', [[0.035, 0.074, 0.034], [0.112, 0.188, 0.068]], [[0.10, 0.10, 0.03], 0], [[0.030, 0.021, 0.017], [0.20, 0.155, 0.13]], { thru: 0.35, sway: 0.07, edge: 0.14, full: 0.95, grain: [0.3, 0.7], fleck: 0.5 }),
  5: K('pine', [[0.035, 0.070, 0.037], [0.112, 0.180, 0.078]], [[0.30, 0.20, 0.05], 0.04], [[0.030, 0.021, 0.017], [0.23, 0.175, 0.145]], { upper: [[0.17, 0.065, 0.024], [0.58, 0.28, 0.12], 0.42], thru: 0.4, sway: 0.1, edge: 0.24, full: 0.8, grain: [0.7, 0.45], fleck: 1.15 }),
  7: K('maple', [[0.030, 0.070, 0.014], [0.125, 0.205, 0.034]], [[0.60, 0.30, 0.03], 0.18], [[0.034, 0.030, 0.026], [0.24, 0.215, 0.185]], { sway: 0.11 }),
  8: K('rowan', [[0.032, 0.070, 0.018], [0.112, 0.190, 0.044]], [[0.46, 0.20, 0.03], 0.16], [[0.050, 0.046, 0.042], [0.33, 0.31, 0.28]], { dots: [0.50, 0.075, 0.015] }),
  9: K('elm', [[0.028, 0.064, 0.015], [0.105, 0.188, 0.036]], [[0.40, 0.29, 0.04], 0.09], [[0.030, 0.026, 0.022], [0.22, 0.195, 0.165]], { sway: 0.12 }),
  10: K('ash', [[0.030, 0.072, 0.018], [0.118, 0.205, 0.046]], [[0.46, 0.38, 0.05], 0.05], [[0.036, 0.033, 0.029], [0.30, 0.285, 0.245]], { sway: 0.13, fleck: 1.2 }),
};
// Finland's two cities stand in early autumn (Martin, 26 Dec 2026, of ten ideas for their northern lights: autumn trees, "not too dramatic with the gold and red"): what a kind turns to
// there is straw, apricot, dusty rose and pale russet, never a pure gold or red. Paler and redder than such a leaf is by day: that light has little red in it, and a
// yellow leaf stood olive, a brown one black. How many have turned is the look's `autumn`, each tree more or less than its neighbour.
if (HML || HEL) for (const [k, turn, share] of [[0, [0.63, 0.44, 0.17], 0.18], [1, [0.69, 0.50, 0.20], 0.17], [2, [0.45, 0.27, 0.14], 0.12], [3, [0.70, 0.49, 0.20], 0.17], [7, [0.69, 0.38, 0.19], 0.17], [8, [0.58, 0.26, 0.16], 0.20], [9, [0.55, 0.40, 0.17], 0.17], [10, [0.59, 0.49, 0.20], 0.14]]) KINDS[k].turn = [turn, share];
// Trees that stand open (Martin, 24 Dec 2026: "could there be some which shows more branches under the leaves? To get more texture and also to
// get nice shadows as it lets more sun gom through"): the same leaves and bark on limbs that are bare to where the light is.
const open = (id, file, o) => ({ ...KINDS[id], file, leaves: id, fleck: 1.6, ...o });
Object.assign(KINDS, { 11: open(0, 'lime-open'), 12: open(1, 'birch-open'), 13: open(2, 'oak-open'), 14: open(7, 'maple-open') });
// And pines and spruces with more leaves close before their stems, the most of them high up (Martin, 25 Dec 2026: "occasionally from more far away however you might
// see the tre trunk from bottom all the way to the top, perhaps a for a few trees every now and then add more leaves in front of the trunk").
const full = (id, file) => ({ ...KINDS[id], file, leaves: id });
Object.assign(KINDS, { 15: full(5, 'pine-full'), 16: full(4, 'spruce-full') });
// In Riga the pines that are not of the fuller form have some sprays before their stems too, from half way up (Martin, 30 Dec 2026, of the wood by Biķernieki): the plain
// pine's own crown, 46 sprays more (a phone 26) and a stem that is thinner inside its green. It stands in the plain one's place there (index.js), so no kind more on the card; `riga`: no other city asks for its file.
KINDS[24] = { ...full(5, 'pine-half'), riga: true };
// And very old limes, oaks and maples where a park or an avenue has its biggest trees, in Finland's two cities (Martin, 26 Dec 2026, of ten ideas for their northern lights:
// big old park trees): their wood is made in Blender (tools/trees/oldwood.py). `?oldtrees=0` none, and then their files are not asked for.
// (Tartu, Tallinn, Pärnu and Rapla behind `?fin=1` since the same day: "20 (all, but preserve phone memory)": a phone there gives them the far views and the shadow of the kind they are of, `as`,
// so what they cost it is three stems and one bark)
export const OLD_TREES = (HML || HEL || EE_MORE) && !(typeof location !== 'undefined' && /[?&]oldtrees=0/.test(location.search));
const aged = (id, file, o) => ({ ...KINDS[id], file, leaves: id, fleck: 1.4, old: true, ...(EE_MORE && TOUCH ? { as: id } : null), ...o });
Object.assign(KINDS, { 17: aged(0, 'lime-old', { sway: 0.09 }), 18: aged(2, 'oak-old', { sway: 0.06 }), 19: aged(7, 'maple-old', { sway: 0.08 }) });
// And the two that are in bloom, on Riga's pages alone (`bloom`; Martin, 25 Dec 2026, of twenty ideas for Riga: "Do ... 16", lilac and chestnut in bloom, petals over the road): a horse chestnut
// with its white candles, and a lilac, a bush of 3 to 5 m. Their flowers are the `dots`, cards of their own upright at the twigs' ends (tools/trees/sprays.py blooms); a kind that says `bloom`
// keeps their colour in its far views too (views.js), which the others have no room told for. Which of the map's trees they are: tools/riga/bloom.py.
Object.assign(KINDS, {
  20: K('chestnut', [[0.030, 0.070, 0.016], [0.112, 0.196, 0.038]], [[0.50, 0.30, 0.03], 0], [[0.032, 0.027, 0.024], [0.25, 0.215, 0.18]], { dots: [0.64, 0.55, 0.44], sway: 0.09, bloom: true }),
  21: K('lilac', [[0.034, 0.080, 0.022], [0.118, 0.200, 0.058]], [[0.40, 0.30, 0.04], 0], [[0.040, 0.035, 0.030], [0.27, 0.245, 0.21]], { dots: [0.25, 0.125, 0.43], sway: 0.10, fleck: 0.8, bloom: true }),
});
// And the greatest of the old ones, a few in each of Finland's two cities (Martin, 26 Dec 2026, with a photograph of a bark: "some inspiration for a few perhaps larger and older trees?"): `as`, the very old
// kind whose crown they have, and with it its far views and its shadow. Which trees: greats.json, picked by tools/trees/greats.py; how big they stand: index.js. A car meets as thick a stem as is drawn.
Object.assign(KINDS, { 22: aged(0, 'lime-great', { sway: 0.05, as: 17 }), 23: aged(2, 'oak-great', { sway: 0.04, as: 18 }) });
const GREATS = !OLD_TREES ? [] : GREAT_LIST[HEL ? 'helsinki' : HML ? 'hameenlinna' : ''] || [];
export const GREAT_ON = GREATS.length > 0;
export const GREAT_R = 0.85;
export function greatAt(x, z) {
  for (let i = 0; i < GREATS.length; i++) if (Math.abs(GREATS[i][0] - x) < 0.6 && Math.abs(GREATS[i][1] - z) < 0.6) return 22 + GREATS[i][2];
  return 0;
}
// which leaves a kind's shade ends in (src/world/leafedge.js)
export const leavesOf = (id) => ({ 1: SMALL, 3: SMALL, 8: SMALL, 10: SMALL, 4: SPRUCE, 5: PINE })[KINDS[id]?.leaves ?? id] ?? BROAD;
