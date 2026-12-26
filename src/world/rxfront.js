// The gravel that comes and goes: Ahvenisto's rallycross shares some 120 m with the drift course's loop, whose new tarmac lies over it (Martin,
// 25 Dec 2026: "if you ar noticably on the gravel part before the drift part, then the rallycross portion of the overlapping parts is shown to
// you as gravel and when you are drifting you see drift"). The ground's program and the drift course's paint both ask here: a front rolls out from the
// mouth where the gravel meets the loop, before it gravel, past it tarmac. One uniform; no picture, program or drawing more
// (src/world/hml/rallycross.js moves it and says the same to the wheels).
import * as THREE from 'three';

export const MOUTH = [-8.6, 81.5], REACH = 125;      // m; the shared stretch lies wholly within REACH of the mouth
export const EDGE = 2.2;                             // m, the front's own softness to either side
// (one plain object every program that reads it shares: x, z of the mouth, how far the gravel has come)
export const RX_FRONT = { value: new THREE.Vector4(MOUTH[0], MOUTH[1], -20, 0) };
// rxFront(place, noise in metres): 1 gravel, 0 tarmac
export const RX_FRONT_GLSL = `uniform vec4 uRxF;
float rxFront(vec2 p, float n) { return smoothstep(${(-EDGE).toFixed(1)}, ${EDGE.toFixed(1)}, uRxF.z - length(p - uRxF.xy) + n); }
`;
