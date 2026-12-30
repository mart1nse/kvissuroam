// The sights of Rapla that one drives into (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to
// drive into"), a line each: its recipe is tools/rpl/blender/<name>in.py, over tools/tartu/blender/halls.py and sights.py, the plan what that writes
// (tools/tartu/README.md, "The same in another city"). Their outsides stay remaster.json's and marks.js's, with real doorways cut
// into them; the octagon's is its recipe's own.
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import KULTUUR from './halls/kultuur.json';
import JAAM from './halls/jaam.json';
import KIRIK from './halls/kirik.json';
import SPORDI from './halls/spordi.json';
import OKTA from './halls/okta.json';

export const { hallsWorld, hallsClear, createHalls } = hallsOf([
  { plan: KULTUUR },                               // the culture centre on the central square
  { plan: JAAM, front: [0, 1, 2] },                                  // the railway station
  { plan: KIRIK },                                 // the church of Mary Magdalene
  { plan: SPORDI },                                // the Sadolin sports hall
  { plan: OKTA, houses: [['-3_5', 5993]] },        // Okta Centrum, the octagon: all of it, in the map's house's place
], { views });
