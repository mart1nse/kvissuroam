// The houses of Tartu that one drives into (halls.js), a line each: a new one is its recipe (tools/tartu/blender/<name>.py, over halls.py), the
// plan that writes and the survey's houses it stands in for. What a place had there by hand before goes from that place's own file.
import { hallsOf } from './halls.js';
import views from './farviews.json';
import TASKU from './taskuplan.json';
import AURA from './auraplan.json';
import AHHAA from './ahhaaplan.json';
import KAUBAMAJA from './kaubamajaplan.json';
import KVARTAL from './kvartalplan.json';
import LOUNA from './lounakeskusplan.json';
import MAGAZIIN from './magaziinplan.json';
import JAANI from './jaanihallplan.json';
import VAKSAL from './vaksalhallplan.json';
import RAEKODA from './raekodahallplan.json';
import SIRELI from './sirelihallplan.json';
import ULIKOOL from './ulikoolhallplan.json';
import TURG from './turgplan.json';
import JAAAEG from './jaaaegplan.json';
import VANEMUINE from './vanemuinehallplan.json';
import PYSSI from './pyssihallplan.json';
import APARAAT from './aparaatplan.json';
import ALECOQ from './alecoqplan.json';
import LENNUHALL from './lennujaamhallplan.json';
import TAHETORN from './tahetornplan.json';

const MALLS = [
  { plan: TASKU, houses: [['4_6', -38]] },                  // Tasku, by the Riia and Turu junction (its neighbours by the bus station share the survey's house)
  { plan: AURA, houses: [['4_6', -207]] },                  // Aura Keskus, the water centre on Turu
  { plan: AHHAA, houses: [['4_6', -93]] },                  // AHHAA, the science centre: two silver domes over its halls
  { plan: KAUBAMAJA, houses: [['3_6', 30]] },               // Tartu Kaubamaja on its hill: two floors, a ramp between them and the car park
  { plan: KVARTAL, houses: [['4_6', 69], ['4_6', 877]] },   // Kvartal across Turu: the hill inside it, two floors and two ramps (877: the survey's stray plate over its canopy)
  { plan: LOUNA, houses: [['-1_9', 3981], ['-1_9', 3829]] },  // Lõunakeskus: its streets of shops, Coop, the ice hall and the parking deck (3829 goes on to the west: only what is inside the plan's outline goes)
  { plan: MAGAZIIN, houses: [] },                           // Magaziin by Circle K in Kvissentali (newer than the survey: nothing of it to hide)
  { plan: TURG, houses: [['4_5', 23]] },                    // the market hall of 1937 on Vabaduse: the great hall under its gallery, a ramp down to the fish hall
  { plan: JAAAEG, houses: [['-2_-20', 1968]] },             // the Ice Age Centre in Äksi: round the mammoth under its gallery, the café by the lake (what stands round it is src/world/jaaaeg.js)
  { plan: APARAAT, houses: [['2_7', 2321]], also: [[[1033.4, 3906.0], [1078.4, 3867.6], [1149.6, 3950.8], [1097.9, 3995.0], [1088.5, 3984.0], [1095.1, 3978.2]]] },   // Aparaaditehas on Riia: the gateway from Kastani, its yard, the bookshop and the café, Kolm Tilli, Armastuse saal
  { plan: ALECOQ, houses: [['2_4', 2117], ['2_4', 2237]] },  // the A. Le Coq brewery's beer museum in Tähtvere: the shop, the time tunnel, the malt tower, the drums and the pub
  { plan: LENNUHALL, houses: [['1_17', 2985], ['1_17', 3305]] },      // Tartu Airport: the check-in hall, security and the gate, the apron, the baggage belt (the wing and the tower stay lennujaam.js's)
  { plan: TAHETORN, houses: [['3_5', 2975]], front: [1, 2] },              // the Old Observatory on Toomemägi: the foyer, the telescope's hall, the hall of the stars
  // (the sights: their outsides are places.js's, their doorways stand open there)
  { plan: JAANI },                                          // St John's church: in by the west doorway, out by the north door
  { plan: VAKSAL, front: [0, 1, 2, 3] },                                         // the railway station: its middle hall and the waiting room on each side, from the square to the platform
  { plan: RAEKODA, front: { file: 'tartu/bake/raekodafront', at: [1412, 5, 2856] } },      // the town hall: its vestibule, the visitors' room and the pharmacy, from the square to the yard behind
  { plan: SIRELI },                                         // Sireli 7a in Kõrveküla: up a ramp onto the terrace and through the glazed gable (the house is src/world/sireli.js)
  { plan: ULIKOOL, front: [0, 1, 2] },                                        // the University's main building: the lobby round the great stair and the Art Museum's halls, from the columns to the yard
  { plan: VANEMUINE },                                      // the Vanemuine concert house: the foyer behind the terrace, the great hall and its stage (its outside is kontserdimaja.js's)
  // the Gunpowder Cellar on Toomemägi: under the vault in the hill, which stays as it is over it (hillhall.js); the survey's plates over its canopy and pergola go, and the map's wall across its yard
  { plan: PYSSI, houses: [['3_5', 1665], ['3_5', 1102]], also: [[[1214, 2949], [1234, 2947.5], [1235, 2960], [1214, 2961.5]], [[1199, 2924], [1233, 2924], [1233, 2956], [1199, 2956]]], walls: [[1233.7, 2941.9]] },
];

export const { hallsWorld: mallsWalls, createHalls: createMalls } = hallsOf(MALLS, { views });
// two road signs of the survey that stood in the Kaubamaja's food hall, one where a car lands that jumps down through the railing upstairs (their ids, for createProps' `clear`)
export const mallsClear = () => ['3_6:421', '3_6:422'];
