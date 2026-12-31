// Cloth that the wind moves (Martin, 26 Dec 2026: "5" of twenty things for Riga, one wind through trees, flags, awnings and leaves): the `sheet` parts of the
// places made in Blender (flags, banners, awnings, parasols, the leaves in their tubs). What a piece is, is read off its own shape as its place is built,
// once: a cloth beside a pole flies from that pole, one that hangs down a wall swings from its top, a roof of cloth lifts at its lower edge, a leaf
// nods. Four bytes a corner, and a few sums in the corners' program by the one wind of src/world/wind.js: nothing a frame on the page.
import * as THREE from 'three';
import { EE_MORE, RIGA } from '../city.js';
import { WINDY, WIND, WIND_GLSL } from './wind.js';
import { jobs } from '../jobs.js';

export const BLOWN = WINDY && (RIGA || EE_MORE);
// Riga's sheets are cloth and leaves, all of them. Estonia's models have ropes, railings, roofs and a ferry's deck screens in that part too, which would sway like flags: there only
// what this list names moves (a file's model, and which kinds of `kindOf` it has: 1 leaves, 2 flags, 4 awnings).
const CLOTH = {
  tammeplats: { main: [2] }, harbour: { toll: [2], toll_fine: [2] }, kadriorg: { banner: [2] }, laulu: { ctrl_fine: [2] }, vabaduse: { flag: [2] }, tvgarden: { yard: [2, 4] },
  oldtown: { north: [4], east: [4], west: [4] }, vabafronts: { grey: [4] }, jaam: { maja: [1] }, kultuur: { maja: [1, 2] }, valjak: { plats: [1, 2] },
};
const AMP = 0.5, LONG = 4;      // (what a byte's whole is: m of play, m from the pole)

const VERT = /* glsl */ `
attribute vec4 aBlow;      // how far it goes (of ${AMP} m), how far from where it is held (of ${LONG} m), its own time, the way it flies (0: it only lifts)
${WIND_GLSL}
`;
// (the clock begins again after 83.8 s, so each wave goes a whole number of times into that)
const MOVE = /* glsl */ `
#include <begin_vertex>
if (aBlow.x > 0.0) {
  float g = 0.22 + 1.1 * gustAt((modelMatrix * vec4(position, 1.0)).xz), am = aBlow.x * ${AMP.toFixed(1)}, l = aBlow.y * ${LONG.toFixed(1)}, own = aBlow.z * 6.283;
  if (aBlow.w > 0.0) {
    float a = (aBlow.w * 255.0 - 1.0) / 254.0 * 6.283;
    vec2 f = vec2(cos(a), sin(a));
    float w = sin(l * 3.1 - uWind.z * 7.2 + own + position.y * 0.9), v = sin(l * 1.7 - uWind.z * 3.9 + own * 2.0);
    transformed.xz += vec2(-f.y, f.x) * am * g * (0.75 * w + 0.45 * v) + f * am * g * 0.9;
    transformed.y += am * g * (0.35 + 0.18 * v);
    #ifdef USE_COLOR
    vColor.rgb *= 1.0 + min(1.0, am * 5.0) * g * 0.17 * cos(l * 3.1 - uWind.z * 7.2 + own + position.y * 0.9);
    #endif
  } else {
    float w = sin(uWind.z * 5.1 + own + (position.x + position.z) * 2.3), v = sin(uWind.z * 2.25 + own * 3.0);
    transformed += vec3(uWind.x * 0.5 * v, 0.6 * w + 0.4 * v, uWind.y * 0.5 * v) * am * g;
  }
}
`;
export function blown(m) {
  m.onBeforeCompile = (s) => { s.uniforms.uWind = WIND; s.vertexShader = VERT + s.vertexShader.replace('#include <begin_vertex>', MOVE); };
  m.customProgramCacheKey = () => 'blown';
  return m;
}

// the bytes of one place's sheets. out: what its file held, { model: [{ part, geo }...] }
function weld(P, I, n) {      // which corners hang together (those at one place, those of one triangle): a number a corner
  const up = new Uint32Array(n), at = new Map();
  const top = (a) => { while (up[a] !== a) a = up[a] = up[up[a]]; return a; };
  for (let i = 0; i < n; i++) {
    const k = `${Math.round(P[i * 3] * 50)},${Math.round(P[i * 3 + 1] * 50)},${Math.round(P[i * 3 + 2] * 50)}`, f = at.get(k);
    if (f === undefined) { at.set(k, i); up[i] = i; } else up[i] = top(f);
  }
  for (let t = 0; t < I.length; t += 3) { const a = top(I[t]); up[top(I[t + 1])] = a; up[top(I[t + 2])] = a; }
  for (let i = 0; i < n; i++) up[i] = top(i);
  return up;
}
function measure(P, own, n) {      // each piece's box, and the way it runs over the ground
  const M = new Map();
  for (let i = 0; i < n; i++) {
    let q = M.get(own[i]);
    const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2];
    if (!q) M.set(own[i], (q = { n: 0, x0: x, x1: x, y0: y, y1: y, z0: z, z1: z, sx: 0, sz: 0, xx: 0, zz: 0, xz: 0, amp: 0, way: 0, ox: 0, oz: 0, fx: 1, fz: 0, r: 0 }));
    q.n++; q.x0 = Math.min(q.x0, x); q.x1 = Math.max(q.x1, x); q.y0 = Math.min(q.y0, y); q.y1 = Math.max(q.y1, y); q.z0 = Math.min(q.z0, z); q.z1 = Math.max(q.z1, z);
    q.sx += x; q.sz += z; q.xx += x * x; q.zz += z * z; q.xz += x * z;
  }
  return M;
}
function kindOf(q, bars) {
  const h = q.y1 - q.y0, cx = q.sx / q.n, cz = q.sz / q.n, xx = q.xx / q.n - cx * cx, zz = q.zz / q.n - cz * cz, xz = q.xz / q.n - cx * cz;
  const a = 0.5 * Math.atan2(2 * xz, xx - zz), c = Math.cos(a), s = Math.sin(a), wide = Math.hypot(q.x1 - q.x0, q.z1 - q.z0);
  const thin = Math.sqrt(Math.max(0, xx * s * s + zz * c * c - 2 * xz * s * c));
  q.r = Math.abs(Math.sin(cx * 12.9 + cz * 78.2 + q.y0 * 3.1)) * 0.999;
  q.fx = c; q.fz = s; q.kind = 0;
  if (Math.max(wide, h) > 6.5) return;                                              // (a shed's wall)
  if (Math.max(wide, h) < 0.75) { q.kind = 1; q.amp = 0.012; return; }              // (a leaf, a blossom)
  if (h > 0.7 && h < 4 && wide < 3.6 && thin < 0.28) {
    // a pole beside it: a bar's corners over its top, within a hand of one of its ends
    let e = 0, f = 0;
    const w = Math.sqrt(xx * c * c + zz * s * s + 2 * xz * s * c) * 1.75;
    for (let k = 0; k < bars.length; k++) {
      const B = bars[k];
      for (let i = 0; i < B.length; i += 3) {
        const x = B[i] - cx, z = B[i + 2] - cz, y = B[i + 1];
        if (y < q.y0 - 0.3 || y > q.y1 + 2.5 || x * x + z * z > 16) continue;
        const u = x * c + z * s, v = z * c - x * s;
        if (Math.abs(v) > 0.4) continue;
        if (Math.abs(u + w) < 0.35) e++; else if (Math.abs(u - w) < 0.35) f++;
      }
    }
    if (e !== f && Math.max(e, f) > 3) {
      const g = e > f ? 1 : -1;
      q.kind = 2; q.fx = c * g; q.fz = s * g; q.ox = cx - q.fx * w; q.oz = cz - q.fz * w; q.amp = 0.21; return;
    }
    if (h > 1.2 * wide) { q.kind = 3; q.amp = 0.07; return; }                       // (a banner: held along its top)
  }
  q.kind = 4; q.amp = 0.022;                                                         // (an awning, a parasol: its lower edge)
}
// (a flag laid of strips has a finger's gap between them here and there, which shows as a torn seam once it moves: corners within 5 cm are one)
function heal(P, own, o) {
  const L = [];
  for (let i = 0; i < own.length; i++) if (own[i] === o) L.push(i * 3);
  if (L.length > 160) return;
  for (let a = 1; a < L.length; a++) for (let b = 0; b < a; b++) {
    const i = L[a], j = L[b], x = P[i] - P[j], y = P[i + 1] - P[j + 1], z = P[i + 2] - P[j + 2];
    if (x * x + y * y + z * z < 0.0025) { P[i] = P[j]; P[i + 1] = P[j + 1]; P[i + 2] = P[j + 2]; break; }
  }
}
export function* blowSheets(out, name) {
  const only = RIGA ? null : CLOTH[name] || {}, bars = [];
  for (const parts of Object.values(out)) for (const { part, geo } of parts) if (part === 'metal' || part === 'paint' || part === 'wood') bars.push(geo.attributes.position.array);
  for (const [model, parts] of Object.entries(out)) for (const { part, geo } of parts) {
    if (part !== 'sheet' || (only && !only[model])) continue;
    yield;
    const P = geo.attributes.position.array, n = P.length / 3, own = weld(P, geo.index.array, n);
    yield;
    const M = measure(P, own, n), b = new Uint8Array(n * 4);
    for (const q of M.values()) { kindOf(q, bars); if (only && !only[model].includes(q.kind)) q.kind = 0; if (jobs.late()) yield; }
    for (const [o, q] of M) if (q.kind === 2) { heal(P, own, o); if (jobs.late()) yield; }
    for (let i = 0; i < n; i++) {
      const q = M.get(own[i]);
      if (!q.kind) continue;
      const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], down = (q.y1 - y) / Math.max(0.3, q.y1 - q.y0);
      let l = 0, k = 1;
      if (q.kind === 2) { l = Math.max(0, (x - q.ox) * q.fx + (z - q.oz) * q.fz); k = Math.min(1.6, l / 0.9) * (0.75 + 0.25 * down); }
      else if (q.kind === 3) { l = down * 2; k = down * down; }
      else if (q.kind === 4) k = down;
      b[i * 4] = Math.min(255, Math.round(q.amp * k / AMP * 255)); b[i * 4 + 1] = Math.min(255, Math.round(l / LONG * 255)); b[i * 4 + 2] = Math.round(q.r * 255);
      if (q.kind === 2 || q.kind === 3) b[i * 4 + 3] = 1 + Math.round(((Math.atan2(q.fz, q.fx) / 6.283185 + 1) % 1) * 254);
    }
    geo.setAttribute('aBlow', new THREE.BufferAttribute(b, 4, true));
    geo.userData.blown = [...M.values()].reduce((a, q) => { a[q.kind]++; return a; }, [0, 0, 0, 0, 0]);
  }
}
