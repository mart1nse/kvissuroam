// The wind one can see (Martin, 26 Dec 2026, of ten things for Hämeenlinna and Helsinki under the northern lights: "visible wind"): one
// wind for a whole page, in gusts that go over the map as fronts some 180 m apart at 8.6 m/s, one after the other stronger or weaker. What it
// moves asks for the gust where it stands, so the trees at a street's end bow first, then the reeds, a flag, the leaves on the
// ground here. Nothing is worked out on the page but the clock; a program that wants it adds three lines:
//
//   s.uniforms.uWind = WIND;                          (one shared uniform: xy the way it blows over the ground, z its clock, w its strength)
//   vertexShader = WIND_GLSL + vertexShader;          (gustAt(xz): 0 a lull, 1 a gust's middle)
//   p.xz += uWind.xy * gustAt(root.xz) * ...          (in the corners' program: it costs a pixel nothing and hands no value on)
//
// On the page: `gustAt(x, z)`, the same figure to the last wave (leaves lifted by it, birds, a sound), and WIND.value.xy the way.
// Finland's two cities, Riga and Estonia's four (EE_MORE) have it (`WINDY`; ?wind=0 without: then all sways as it did); elsewhere everything keeps the sway it had.
import * as THREE from 'three';
import { HML, HEL, RIGA, EE_MORE, FIN_LOOK } from '../city.js';

export const WINDY = (HML || HEL || RIGA || EE_MORE) && FIN_LOOK && !(typeof location !== 'undefined' && /[?&]wind=0/.test(location.search));

const WAY = [0.824, 0.566];                  // (as the trees of every city have always leaned, and the low clouds drift)
const K = 0.035, W = 0.3;                    // waves a metre and a second: 180 m apart, 8.6 m/s, 21 s from one to the next where one stands
const ROUND = 8 * Math.PI / W;               // (s after which all its waves stand as at the start: the clock begins again)
export const WIND = { value: new THREE.Vector4(WAY[0], WAY[1], 0, WINDY ? 1 : 0) };

export const WIND_GLSL = /* glsl */ `
uniform vec4 uWind;
float gustAt(vec2 at) {
  float a = dot(at, uWind.xy) * ${K} - uWind.z * ${W}, c = dot(at, vec2(-uWind.y, uWind.x));
  return smoothstep(-0.45, 1.35, sin(a + 0.9 * sin(c * 0.011 + a * 0.25)) + 0.6 * sin(a * 0.5 + c * 0.006 + 1.3)) * uWind.w;
}
`;
export function gustAt(x, z) {
  const u = WIND.value, a = (x * u.x + z * u.y) * K - u.z * W, c = z * u.x - x * u.y;
  const s = Math.sin(a + 0.9 * Math.sin(c * 0.011 + a * 0.25)) + 0.6 * Math.sin(a * 0.5 + c * 0.006 + 1.3), t = Math.min(1, Math.max(0, (s + 0.45) / 1.8));
  return t * t * (3 - 2 * t) * u.w;
}
/** Once a frame, with the page's clock in seconds. */
export function windTick(now) { WIND.value.z = now % ROUND; }
