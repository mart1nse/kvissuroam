// How each street of stone was laid and what traffic has made of it (Martin, 26 Dec 2026, with three street photographs: "some more depth and
// variance. different gaps. different levels of worness and depth between the rocks. in streets there are double tracks a bit worn in ... maybe a few
// streets with a bit of a domed shape ... also a few very new ones like now which are more or less perfect"). No list of streets: by a street's
// own name, its width and its kind, so it is one street from end to end and the same on every page; KNOWN has the few that are told by hand.
//
// It goes to the ground's program in the tone picture (roadtex.js paints it, setts.js reads it), one dot at a time:
//   blue   223 + CODE (0 to 31): age + 4 for mixed colours + 8 * use; 255 a yard or a square of setts that says nothing
//   red    116 to 255: how far from the street's middle, -7 to 7 m
//   green  the way the street runs, half a turn, as before
// age: 0 newly laid, 1 good, 2 worn, 3 old. use: 0 nobody's wheels, 1 one pair of tracks in the middle, 2 a pair in each lane, 3 laid in arcs
import { BASEMAP, HEL, HML, RIGA } from '../city.js';
import { STONE_3D } from './stone3d.js';
import TRAMS from './tramstreets.json';

export const LAID = BASEMAP || (HML && STONE_3D);      // (its streets of stone are laid in rows across, by the way they run: terrain.js, TLN_STONE)
export const KINDS = LAID && STONE_3D;                 // (and no two alike)

export const NEWLY = 0, GOOD = 1, WORN = 2, AGED = 3;
export const QUIET = 0, PAIR = 1, LANES = 2, ARCS = 3;
export const STREET_CODE = 223, PLAIN_CODE = 255;

const chance = (a, b, c) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); h = Math.imul(h ^ (h >>> 16), 2246822519); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
const nameSum = (s) => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31) + s.charCodeAt(i) | 0; return h; };

// name: [age, mixed colours, arcs]. (No street with trams is newly laid: the stones between their rails are not)
const KNOWN = HEL ? {
  Aleksanterinkatu: [GOOD, 1], Keskuskatu: [NEWLY, 0], Mannerheimintie: [GOOD, 1], Pohjoisesplanadi: [GOOD, 0], Eteläesplanadi: [WORN, 1],
  Tehtaankatu: [WORN, 1], Unioninkatu: [WORN, 0], Snellmaninkatu: [AGED, 1], Sofiankatu: [AGED, 1, 1], Katariinankatu: [AGED, 1, 1], Hallituskatu: [WORN, 1], Kirkkokatu: [AGED, 0], Ritarikatu: [AGED, 1],
} : RIGA ? {
  'Kaļķu iela': [NEWLY, 0], 'Tērbatas iela': [GOOD, 0], 'Kungu iela': [AGED, 1], 'Vaļņu iela': [GOOD, 1], 'Jauniela': [AGED, 1, 1], 'Krāmu iela': [AGED, 1], 'Mārstaļu iela': [AGED, 0], 'Pils iela': [WORN, 1, 1],
} : {};
const RAILED = new Set(HEL ? TRAMS.hel : RIGA ? TRAMS.riga : []);      // (trams in it: tools/hel/tramstreets.py)
const BUSY = new Set(['Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee']);

const kinds = new WeakMap();
// r: a road of the map { name, type, w, pts } -> { age, mixed, use, code, dome: how much its middle stands over its edges, m }
export function settKind(r) {
  let k = kinds.get(r);
  if (k) return k;
  const id = r.name ? nameSum(r.name) : Math.round(r.pts[0][0]) * 31 + Math.round(r.pts[0][1]), u = chance(id, 3, 1), old = r.name ? KNOWN[r.name] : null;
  const age = old ? old[0] : u < 0.16 ? (RAILED.has(r.name) ? GOOD : NEWLY) : u < 0.42 ? GOOD : u < 0.76 ? WORN : AGED;
  const mixed = old ? old[1] : age === NEWLY ? 0 : chance(id, 5, 2) < 0.42 ? 1 : 0;
  const busy = BUSY.has(r.type) || r.w >= 8;
  const use = (old ? old[2] : age > GOOD && r.w < 7 && !RAILED.has(r.name) && chance(id, 7, 3) < 0.13) ? ARCS
    : !busy && (r.type === 'Muu tee' || r.w < 3.4 || chance(id, 9, 4) < 0.2) ? QUIET : r.w >= 6.6 ? LANES : PAIR;
  // (a crown over the whole width is how old streets shed their water: on some of the worn and old ones, none on a wide or a new one or round rails: src/world/crown.js)
  const dome = age > GOOD && !RAILED.has(r.name) && r.w >= 4 && r.w < 9.5 && (old ? age === AGED : chance(id, 11, 5) < 0.4) ? Math.min(0.11, 0.030 * r.w / 2) : 0;
  kinds.set(r, (k = { age, mixed, use, dome, code: STREET_CODE + age + 4 * mixed + 8 * use }));
  return k;
}
// a square or a yard of setts, by where it lies: four in ten in arcs, the rest in quiet rows of one age or another
export function squareCode(x, z, area) {
  const a = Math.round(x), b = Math.round(z), u = chance(a, b, 21), age = u < 0.2 ? NEWLY : u < 0.5 ? GOOD : u < 0.82 ? WORN : AGED;
  return STREET_CODE + age + 4 * (chance(a, b, 22) < 0.35 ? 1 : 0) + 8 * (area > 60 && age !== NEWLY && chance(a, b, 23) < 0.4 ? ARCS : QUIET);
}
