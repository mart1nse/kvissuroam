// The beds of loose sand and pebbles beside the Biķernieki circuit under the wheels (Martin, 30 Dec 2026: "Make sand a bit more draggy and perhaps
// also a touch wavy with the car reacting to it"; `&biksand=0` without: plain flat gravel, as until then). Each wheel by itself (world.verge,
// src/cars/physics.js): it sinks in and is held back, PULL more as a car pulls away and up to DRAG from FULL m/s on (gravel by itself drags 0.03 of the
// weight; he, 31 Dec: "more draggier, currently i am able to accelerate nicely there"), so a car gets out by itself but gathers no speed; and it stands
// as high as soft waves some 5 to 9 m long are there, so the body nods, leans and is nudged to a side by the slopes. Its grip is the gravel's. All of it comes in
// over EDGE m from a bed's border: no step to drive onto. The ground's program lights the very same waves (WAVES_GLSL, src/world/terrain.js).
// Not the big fields by the rallycross's loop, which are grown over, nor the speedway's shale (speedruts.js).
export const SAND_FEEL = !/[?&]biksand=0/.test(globalThis.location?.search || '');
export const PULL = 0.05, DRAG = 0.6, FULL = 14, DEEP = 0.1, EDGE = 1.5;     // of the weight, both; m/s; m from a wave's top to its foot, as far as a tyre sinks in; m
const X0 = 7600, Z0 = -1700;                          // (counted from here: a phone's figures are coarse 8 km from the map's middle)
// each wave: how much of the whole, its turns a metre along x and z, where it begins. No two lie the same way, so the wheels of a car never go up and down together
const W = [[0.4, 0.62, 0.36, 0.3], [0.32, -0.41, 0.74, 1.9], [0.16, 1.05, -0.58, 4.1], [0.12, 0.25, 1.24, 2.6]];
const [A, B, C, D] = W;
// how far under the bed's top the ground is, 0 to 1
export function wave(x, z) {
  const u = x - X0, v = z - Z0;
  return 0.5 - 0.5 * (A[0] * Math.sin(A[1] * u + A[2] * v + A[3]) + B[0] * Math.sin(B[1] * u + B[2] * v + B[3]) + C[0] * Math.sin(C[1] * u + C[2] * v + C[3]) + D[0] * Math.sin(D[1] * u + D[2] * v + D[3]));
}
// for the ground's program: how light the bed is there, 1 on the flat. Its slopes by the low sun (sun: the way to it, level), drawn stronger than they are, a foot darker
const f = (x) => x.toFixed(4);
export const WAVES_GLSL = `
float sandWaves(vec2 p, vec2 sun) {
  p -= vec2(${f(X0)}, ${f(Z0)});
  vec4 a = vec4(${W.map((w) => f(w[1])).join(', ')}) * p.x + vec4(${W.map((w) => f(w[2])).join(', ')}) * p.y + vec4(${W.map((w) => f(w[3])).join(', ')}), k = vec4(${W.map((w) => f(w[0])).join(', ')});
  vec4 to = vec4(${W.map((w) => f(w[1])).join(', ')}) * sun.x + vec4(${W.map((w) => f(w[2])).join(', ')}) * sun.y;
  return 1.0 - 0.5 * dot(k * to, cos(a)) + 0.15 * dot(k, sin(a));
}
`;

// rings: the beds, [[x, z], ...] each; loose(x, z): is the ground gravel there
export function createSand(rings, loose) {
  const n = rings.length, box = new Float64Array(n * 4), from = new Int32Array(n + 1);
  rings.forEach((r, i) => {
    const xs = r.map((p) => p[0]), zs = r.map((p) => p[1]);
    box[i * 4] = Math.min(...xs); box[i * 4 + 1] = Math.min(...zs); box[i * 4 + 2] = Math.max(...xs); box[i * 4 + 3] = Math.max(...zs);
    from[i + 1] = from[i] + r.length;
  });
  const P = new Float64Array(from[n] * 2);
  rings.forEach((r, i) => r.forEach((p, j) => { P[(from[i] + j) * 2] = p[0]; P[(from[i] + j) * 2 + 1] = p[1]; }));
  // 0 outside bed i, else how far in from its border, 1 from EDGE m on
  function deep(i, x, z) {
    let inside = false, near = EDGE * EDGE;
    for (let a = from[i], b = from[i + 1] - 1; a < from[i + 1]; b = a++) {
      const ax = P[a * 2], az = P[a * 2 + 1], bx = P[b * 2], bz = P[b * 2 + 1], ex = bx - ax, ez = bz - az, px = x - ax, pz = z - az;
      if ((az > z) !== (bz > z) && px < ex * pz / ez) inside = !inside;
      const t = Math.max(0, Math.min(1, (px * ex + pz * ez) / (ex * ex + ez * ez || 1))), qx = px - ex * t, qz = pz - ez * t, d = qx * qx + qz * qz;
      if (d < near) near = d;
    }
    if (!inside) return 0;
    const t = Math.sqrt(near) / EDGE;
    return t * t * (3 - 2 * t);
  }
  // into out[o..]: the share of the grip, how far the wheel stands lower (m), more rolling drag (of its load) at go m/s
  function at(x, z, out, o = 0, go = FULL) {
    out[o] = 1; out[o + 1] = 0; out[o + 2] = 0;
    for (let i = 0; i < n; i++) {
      const b = i * 4;
      if (x < box[b] || x > box[b + 2] || z < box[b + 1] || z > box[b + 3]) continue;
      const k = deep(i, x, z);
      if (k === 0) continue;
      if (!loose(x, z)) return false;
      const f = Math.min(1, go / FULL);
      out[o + 1] = DEEP * wave(x, z) * k; out[o + 2] = (PULL + (DRAG - PULL) * f * (1.5 - 0.5 * f)) * k;
      return true;
    }
    return false;
  }
  return { at, soft: true };                        // (soft: no kerb beside it for a low car's floor to ride on)
}
