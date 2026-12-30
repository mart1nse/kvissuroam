// The sights of Pärnu that one drives into (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to
// drive into"), a line each: its recipe is tools/prn/blender/<name>.py, over tools/tartu/blender/halls.py and sights.py, the plan what that writes
// (tools/tartu/README.md, "The same in another city"). What a place had there by hand before goes from that place's own file by DRIVE_IN.
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import ELIS from './halls/elis.json';
import KUUR from './halls/kuur.json';
import MUUS from './halls/muus.json';
import MUDIN from './halls/mudin.json';
import TEATER from './halls/teater.json';
import KONTSERT from './halls/kontsert.json';
import VESI from './halls/vesi.json';

export const { hallsWorld, hallsClear, createHalls } = hallsOf([
  { plan: ELIS, houses: [['5_4', 407]], front: [1] },          // St Elizabeth's church on Nikolai
  { plan: KUUR, front: [0, 1, 2] },                                  // the Kuursaal on Mere puiestee: its outside stays kuursaal.js's, with real doorways cut into it
  { plan: MUUS, front: [0, 1] },                                  // Pärnu Museum on Aida, its outside the map's
  { plan: MUDIN, front: [0] },                                 // the Mud Baths, their outside mudfine.js's
  { plan: TEATER },                                // Endla Theatre, its outside endlafine.js's
  { plan: KONTSERT },                              // the Concert Hall, its outside marksfine.js's
  { plan: VESI },                                  // the water park of Tervise Paradiis, its outside places.js's
], { views });
