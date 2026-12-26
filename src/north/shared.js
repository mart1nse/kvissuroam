// What the northern lights hand to the programs that show them (src/north/index.js keeps it up; NORTH in src/city.js says where).
//
// The live sky: the sky as it stands this second, curtains, moon, stars and high clouds, as one square picture (livesky.js draws it a
// few times a second). The way up is its middle and the horizon a circle a quarter of a turn out, each way's place in it `skyAt(way)`: no
// seam anywhere, and a pixel is as wide at the horizon as overhead. The water, the tram's rails and the round the car's paint mirrors
// read it, so the lights move in all of them as they do over the roofs. Its smaller copies are the same sky blurred.
import * as THREE from 'three';

const DARK = (() => { const t = new THREE.DataTexture(new Uint8Array([20, 40, 60, 255]), 1, 1); t.needsUpdate = true; return t; })();
export const LIVE_SKY = { value: DARK };
export const SKY_AT = 0.47;      // (the horizon's circle, of the picture's half width: a little of what is under it lies round it)
export const LIVE_SKY_GLSL = /* glsl */ `
uniform sampler2D tLiveSky;
vec2 skyAt(vec3 d) { return 0.5 + ${SKY_AT} * d.xz / (1.0 + max(d.y, -0.15)); }
`;
