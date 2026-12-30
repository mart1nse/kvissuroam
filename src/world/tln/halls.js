// Tallinn's landmarks one drives into (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to
// drive into"), over what sets Tartu's halls down (src/world/tartu/halls.js). A place is a recipe in tools/tln/blender/ and a line here.
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import LINNAHALL from './halls/linnahall.json';
import LENNUSADAM from './halls/lennusadam.json';
import AIRPORT from './halls/airport.json';
import NEVSKI from './halls/nevski.json';
import KADRIORG from './halls/kadriorg.json';
import OLEVISTE from './halls/oleviste.json';
import BALTIJAAM from './halls/baltijaam.json';
import PAVILJON from './halls/paviljon.json';
import KUMU from './halls/kumu.json';

export const { hallsWorld, hallsClear, createHalls } = hallsOf([
  { plan: LINNAHALL },
  { plan: LENNUSADAM, houses: [['-9_3', 282]] },
  { plan: AIRPORT, houses: [['-3_9', 3996]] },
  { plan: NEVSKI, houses: [['-9_6', 4340]] },
  { plan: KADRIORG, houses: [['-4_5', 993], ['-4_5', 1359]], front: [0, 1] },
  { plan: OLEVISTE, houses: [['-8_5', 1509]] },
  { plan: BALTIJAAM, houses: [['-9_5', 1378], ['-9_5', 1903], ['-9_5', 1881], ['-9_5', 1993]] },
  { plan: PAVILJON, houses: [['-9_5', 1522]] },
  { plan: KUMU, houses: [['-4_5', 2119]] },
], { front: 14, views });
