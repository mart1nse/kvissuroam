// What the look of Tartu, Tallinn, Pärnu and Rapla takes for what they got later (EE_MORE in src/city.js), put after each city's own line (LOOK_OPTS in src/main.js), so their skies, haze
// and colours stay as they are (Martin, 24 Dec 2026: "sky color remains the same in estonia"). The names are the sliders' (`?tune=1`).
import { PARNU, RAPLA, TALLINN } from '../../city.js';
import { ROOM } from '../rooms.js';

// (the windows that mirror the street, as Tartu's and Tallinn's have since 16 Dec 2026: "30")
// (the street lamps' light on walls, road and cars, their trees' leaves in it: less than at night, as the evening is bright; src/lamplight.js)
export const LOOK_MORE = `${PARNU || RAPLA ? ',glass:1,glasso:0.1' : ''},leafy:0.35${PARNU || RAPLA ? '' : ',dust:1.3,speck:0.1,leaves:0.8'}`;

// The play of light and shade by the sliders' names (src/north/index.js has Finland's): `deep` WIDE SHADE and `edges` WORN EDGES of src/corner.js, `fall` STREETS DARKER BELOW of
// src/world/rooms.js. Under a light evening sky a corner is lighter than under the northern lights: a little over half.
export const NORTH_LOOK = { deep: 0.6, edges: 0.55, get fall() { return ROOM.uFall.value; }, set fall(v) { ROOM.uFall.value = v; } };

// Dust in the low sun and drifting leaves at the two old laps, as the tracks of Rapla and Pärnu have them ("33"; src/world/rpl/motes.js): Toomemägi's and Pirita-Kose's middle and how far
// round it. `spots`: a lap that goes through many map squares has its picture of where the trees stand made again as they come.
export const MOTES_AT = PARNU || RAPLA ? null : TALLINN ? { at: [85, -65], reach: 1400, mask: { n: 256, m: 2560 }, spots: 400 } : { at: [1148, 2820], reach: 900, mask: { n: 128, m: 1500 }, spots: 320 };
