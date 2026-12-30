// Hämeenlinna's sights that one drives into (src/world/tartu/halls.js): a line each, its inside a recipe (tools/hel/blender/in_<name>.py over
// tools/tartu/blender/halls.py and naves.py). The outsides are landmarks of places.js, their doors open at the same places; the survey's
// houses go inside the outline given here (its base in cm in its map square).
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import LINNA from './halls/hamelinna.json';
import KIRKKO from './halls/hmlkirkko.json';
import ASEMA from './halls/hmlasema.json';
import ENGEL from './halls/engel.json';
import LOHRMANN from './halls/lohrmann.json';
import VANAJA from './halls/vanaja.json';
import VANKILA from './halls/vankila.json';

const box = (x0, z0, x1, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
export const { hallsWorld, hallsClear, createHalls } = hallsOf([
  // Häme Castle: from the yard by the old doorway or the lakeside one, through its vaulted halls round the court, and across the court
  { plan: LINNA, houses: [['4_1', -1165]], also: [box(2225, 45, 2350, 155)] },
  // Hämeenlinna Church by the market square: the west door, the round hall under the dome, the south door
  { plan: KIRKKO, houses: [['5_2', -519]], also: [box(2600, 820, 2665, 885)] },
  // the railway station: the forecourt's door, the hall under the white vault, the platform's door, the restaurant beside it
  { plan: ASEMA, houses: [['6_1', -1628]], also: [box(3235, 250, 3320, 325)], front: [0, 1] },
  // the Art Museum's two granaries: the yellow one's portal and the red one's door, both to their yard
  { plan: ENGEL, houses: [['6_2', -1240]], also: [box(3062, 752, 3096, 786)] },
  { plan: LOHRMANN, houses: [['6_2', -1218]], also: [box(3130, 718, 3172, 764)], front: [0] },
  // Vanaja's church of about 1500: the west door, the nave under its star vaults, out through the old armoury
  { plan: VANAJA, houses: [['8_5', -1171]], also: [box(4505, 2908, 4562, 2968)] },
  // the old prison beside the castle: in by the yard's gable, through the hall of cells, out by the castle's door or the far gable
  { plan: VANKILA, houses: [['4_1', -1502]], also: [box(2225, 150, 2285, 215)], front: [0, 1, 2] },
], { views });
