// Helsinki's sights that one drives into (src/world/tartu/halls.js): a line each, its inside a recipe (tools/hel/blender/in_<name>.py over
// tools/tartu/blender/halls.py and naves.py). The outsides are the landmarks' own (marks.js), their doors open at the same places.
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import HALLI from './halls/halli.json';
import KALLIO from './halls/kallio.json';
import MUSEO from './halls/museo.json';
import OODI from './halls/oodi.json';
import STATION from './halls/station.json';
import TEMPPELI from './halls/temppeli.json';
import TUOMIO from './halls/tuomio.json';
import USPENSKI from './halls/uspenski.json';

export const { hallsWorld, hallsClear, createHalls } = hallsOf([
  { plan: HALLI },              // the Old Market Hall: from end to end between its stalls, and across through the cross house
  { plan: KALLIO },             // Kallio Church: under its great arch down the middle aisle, back along the sides under the galleries
  { plan: MUSEO, front: [1] },              // the National Museum: from the street under the painted vault, round by the prehistory hall, through the church hall, out to the gravel yard
  { plan: OODI },               // the central library's ground floor under its wooden wave: two doors to the square, one to the street, one at the south end
  { plan: STATION },            // Central Station: the great hall, the old ticket hall, the concourse, and out to the platforms
  { plan: TEMPPELI },           // the Rock Church: from the street through the passage under its gallery, round the pews
  { plan: TUOMIO },             // Helsinki Cathedral: in by its south, west and north porticos, round under the dome
  { plan: USPENSKI },           // the Uspenski Cathedral: from the square through the bell tower up the covered stairs, round its four pillars, out by the west porch
], { views });
