// What the slower machines get in the place of two passes they do not draw (28 Dec 2026; Martin, of ten ideas for iPhones 13, older office
// laptops and weaker Android phones: "which would make the rich look realism come into effect in lower levels too?", "even better if they
// take less"). No picture, program, piece or drawing of its own: lines in the houses' and the ground's own programs.
//  - The corner shade (src/corner.js) runs on the levels with the effects alone. Under them a wall gets its broad shade at its foot, and the
//    ground beside it its share, out of the distance to the nearest wall that the ground's mask holds anyway. `?lowcorner=0` without.
//  - The street lamps' light (src/lamplight.js) is a computer's with the effects. Elsewhere a lamp had its painted pool on the road, and the
//    wall behind it stayed dark. Now a house's wall is lit by the nearest six lamps, worked out in the wall's own pixel. `?lowlamps=0` without.
// Riga has neither until its look is done.
import { NORTH, RIGA } from '../city.js';

const off = (k) => typeof location !== 'undefined' && new RegExp(`[?&]${k}=0\\b`).test(location.search);
export const LOW_CORNER = { value: 0 };
export const LOWLIGHT = !RIGA;
const N = 6, REACH = 75, LAMPS_ON = LOWLIGHT && !off('lowlamps'), CORNER_ON = LOWLIGHT && !off('lowcorner');
const L = new Float32Array(N * 4), many = { value: 0 };
export const LOW_UNIFORMS = { uLowC: LOW_CORNER, uLowN: many, uLowL: { value: L } };

// dv: from the eye to the pixel (m); n: the way it faces; foot: metres over the wall's foot
export const LOW_GLSL = LOWLIGHT ? /* glsl */ `
  uniform float uLowC; uniform int uLowN; uniform vec4 uLowL[${N}];
  float lowFoot(float foot) { return 1.0 - 0.2 * uLowC * exp(-max(foot, 0.0) * 0.75); }
  vec3 lowLamps(vec3 dv, vec3 n) {
    float s = 0.0;
    if (uLowN > 0 && dot(dv, dv) < ${(REACH * REACH).toFixed(1)}) for (int i = 0; i < ${N}; i++) {
      if (i >= uLowN) break;
      vec3 q = uLowL[i].xyz - dv; float d = dot(q, q), e = max(0.0, 1.0 - d / 260.0);
      if (e > 0.0) s += uLowL[i].w * e * e * clamp(dot(n, q) / sqrt(d) + 0.15, 0.0, 1.0) * clamp(0.7 + q.y * 0.2, 0.1, 1.0) / (1.0 + d * 0.03);
    }
    return 1.0 + vec3(1.9, 1.05, 0.4) * s / (1.0 + 0.5 * s);
  }` : '';

// corner: the level draws no corner shade; lamps: nor the lamps' own light
let lamps = false;
export function lowLightOn(corner, lit) { LOW_CORNER.value = CORNER_ON && corner ? 1 : 0; lamps = LAMPS_ON && lit; if (!lamps) many.value = 0; }

const X = new Float64Array(N + 1), Y = new Float64Array(N + 1), Z = new Float64Array(N + 1), D = new Float64Array(N + 1);
let n = 0, gx = 1e9, gz = 1e9, wait = 0;
// The seven nearest lamps, looked for again every 4 m or a second: the seventh says how far the sixth may shine, so none comes or goes at once
function pick(c, lists) {
  n = 0; let worst = REACH * REACH;
  for (let l = 0; l < lists.length; l++) for (let a = lists[l], i = 0; i < a.length; i += 3) {
    const dx = a[i] - c.x, dz = a[i + 2] - c.z, d = dx * dx + dz * dz;
    if (d >= worst || a[i + 1] < -900) continue;
    let j = n <= N ? n++ : N;
    for (; j > 0 && D[j - 1] > d; j--) { D[j] = D[j - 1]; X[j] = X[j - 1]; Y[j] = Y[j - 1]; Z[j] = Z[j - 1]; }
    D[j] = d; X[j] = a[i]; Y[j] = a[i + 1]; Z[j] = a[i + 2];
    if (n > N) worst = D[N];
  }
}
export function lowLightUpdate(c, heads, dt) {
  if (!lamps) return;
  wait -= dt;
  if (wait <= 0 || (c.x - gx) * (c.x - gx) + (c.z - gz) * (c.z - gz) > 16) { wait = 1; gx = c.x; gz = c.z; pick(c, heads()); }
  const most = Math.min(n, N);
  let end = REACH;
  if (n > N) { const dx = X[N] - c.x, dz = Z[N] - c.z; end = Math.sqrt(dx * dx + dz * dz); }
  for (let i = 0; i < most; i++) {
    const dx = X[i] - c.x, dz = Z[i] - c.z, k = Math.min(1, Math.max(0, (end - Math.sqrt(dx * dx + dz * dz)) / 9)), o = i * 4;
    L[o] = dx; L[o + 1] = Y[i] - c.y; L[o + 2] = dz; L[o + 3] = k * (NORTH ? 3 : 1.8);
  }
  many.value = most;
}
