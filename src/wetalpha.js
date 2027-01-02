// How wet each pixel of a frame is, said in the frame's own alpha (src/wetmirror.js, src/world/wetstreaks.js read it; the ground and what lies on
// it write it: src/world/terrain.js, src/world/wettop.js; src/look.js sets this round the frame's drawing).
import * as THREE from 'three';

// x: 1 while the frame itself is drawn on a page whose streets can be wet (the ground writes how wet it is), y: 1 while the mirror's own
// pass follows, so the ground's is left out
export const WETA = { value: new THREE.Vector2(0, 0) };
// (what the haze leaves of it, in a material's own lines after three.js's fog)
export const WET_AIR = '\n#ifdef USE_FOG\n(1.0 - min(1.0, 1.15 * fogFactor))\n#else\n1.0\n#endif\n';
// how many leaves lie on the wet stones (the look's `wleaf` FALLEN WET LEAVES; src/world/wetground.js)
export const LEAVES = { value: 1 };
// how many more of the houses' windows are lit, and how strongly (the look's `litwin` LIT WINDOWS, Riga's houses: src/world/hml/houses.js)
export const LIT = { value: 0 };
// where the streets have dried a little (Riga's circuit and the woods round it: src/world/riga/dry.js, which fills these in; nowhere else): how
// dry it is at a place on the map, 0 as after the rain to 1, for the programs and for the page (`off`: how far the driven line of a lap is, m;
// `mist`: how much of the low and the creeping mist lies there, 1 as everywhere)
export const DRY = { value: new THREE.Vector3(0, 0, 0) };
export const dried = { at: () => 0, off: () => 99, put: null, mist: () => 1 };
export const DRY_GLSL = 'uniform vec3 uDry;\nfloat dryHere(vec2 p) { return smoothstep(0.0, 1.0, uDry.x + dot(p, uDry.yz)); }\n';
