// The landmarks of Riga that one drives into (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive
// into"), a line each: the inside is a recipe over the kit of Tartu's halls (tools/riga/blender/<name>in.py, with inside.py), its doorway is open in the
// landmark's own recipe (tools/riga/blender/<name>.py), which draws it from outside. tools/riga/README.md, "Landmarks one drives into".
import { hallsOf } from '../tartu/halls.js';
import PETERA from './halls/petera.json';

export const { hallsWorld, createHalls } = hallsOf([{ plan: PETERA }]);
