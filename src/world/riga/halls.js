// The landmarks of Riga that one drives into (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive
// into"), a line each: the inside is a recipe over the kit of Tartu's halls (tools/riga/blender/<name>in.py, with inside.py), its doorway is open in the
// landmark's own recipe (tools/riga/blender/<name>.py), which draws it from outside. tools/riga/README.md, "Landmarks one drives into".
import { hallsOf } from '../tartu/halls.js';
import views from './farviews.json';
import PETERA from './halls/petera.json';
import DOMS from './halls/doms.json';
import MELNGALVJI from './halls/melngalvji.json';
import OPERA from './halls/opera.json';
import KATEDRALE from './halls/katedrale.json';
import BIBLIOTEKA from './halls/biblioteka.json';
import STACIJA from './halls/stacija.json';
import TIRGUSA from './halls/tirgusa.json';
import TIRGUSB from './halls/tirgusb.json';
import TIRGUSC from './halls/tirgusc.json';
import TIRGUSD from './halls/tirgusd.json';
import TIRGUSG from './halls/tirgusg.json';

export const { hallsWorld, hallsClear, createHalls } = hallsOf([{ plan: PETERA }, { plan: DOMS }, { plan: MELNGALVJI, front: [1] }, { plan: OPERA }, { plan: KATEDRALE }, { plan: BIBLIOTEKA }, { plan: STACIJA }, { plan: TIRGUSA }, { plan: TIRGUSB }, { plan: TIRGUSC }, { plan: TIRGUSD }, { plan: TIRGUSG }], { views });
