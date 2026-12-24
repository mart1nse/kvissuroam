// The low clouds as drifting sheets (Martin, 17 Dec 2026, with four clips of smoke and cloud rolling over black: "would
// it be possible to scratch the existing clouds and build them based on these examples - i feel these are nice examples
// of different depths and shapes moving around. as you did such a good job with the new moving fog, then the clouds now
// deserve the same approach"). The way of the low mist (src/world/groundmist.js), at the clouds' height and size.
//
// One piece of copies of one sheet (two triangles each) turned to face the camera, in a box that goes with the camera
// and is anchored in the world, so the clouds stand still as the car moves under them and drift with the wind of their
// own. Three kinds, from each copy's own number: heaps (round tops, flatter bellies, the clips' cauliflower puffs),
// streaks (drawn out and sheared along the wind, the first clip's torn wisps) and banks (wide and low, ragged on top).
// The billows are drawn per pixel from a cheap hashed noise (no picture), bent by a coarser one so they curl, and
// rolling slowly inside each sheet; lit from the sun's side by one more read of the noise a little towards the sun
// (dark bellies, bright edges, a silver rim towards the sun). The colour is the clouds' own (`LOW_COL`, the haze's
// colour as CLOUD COLOUR sets it), into the haze's colour by distance. The page sorts the sheets far to near and sends
// their places, 3 KB a frame. Near sheets thin out before the camera reaches them; none inside 35 m.
// The same sliders as the clouds before: LOW CLOUDS (how many and how thick), CLOUD HEIGHT (their floor over the eased
// ground, which wanders from a seventh of it into the treetops to 1.4 times it, never under it less 26 m, as before),
// CLOUD SEE-THROUGH (some sheets thinner), CLOUD COLOUR. Phones too: fewer sheets and two sizes of noise.
// Not in the looks the car's paint and the water mirror. One program, made with the rest at the start.
import * as THREE from 'three';
import { haze } from '../still.js';
import { sunDirection } from './sky.js';
import { LOW, LOW_AT, LOW_COL } from '../lowcloud.js';
import { MIST_LIGHT, MIST_LIGHT_VERT, MIST_LIGHT_FRAG, mistLightAt } from './mistlight.js';

const VERT = /* glsl */ `
${MIST_LIGHT_VERT}
attribute vec4 aInst;      // the sheet's middle (xyz) and how much of it shows (w)
attribute vec4 aShape;     // its width and height (m), its own number, its kind (0 heap, 1 streak, 2 bank)
uniform vec3 uCam;
uniform vec3 uSun;
uniform float uFar;
varying vec2 vUv;
varying vec4 vShape;
varying float vA, vSun, vFog;
varying vec2 vSunUv;
varying vec3 vView;
void main() {
  vA = aInst.w;
  vShape = aShape;
  vUv = position.xy;
  if (aInst.w <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec3 to = normalize(uCam - aInst.xyz);
  vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), to));
  vec3 up = cross(to, right);
  vec3 w = aInst.xyz + right * position.x * aShape.x + up * position.y * aShape.y;
  gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
  vec3 v = w - uCam;
  float d = length(v);
  vSun = max(dot(v / d, uSun), 0.0);
  vView = v;      // (per pixel for the light against the sun: a sheet is wide, and its corners' way to it drew a box)
  // (where the sun stands in the sheet's own frame: the lit side of a billow is the one towards it)
  vSunUv = vec2(dot(uSun, right), dot(uSun, up));
  // (into the haze's colour by distance, never wholly: a far cloud is a paler shape in it)
  vFog = 0.55 * smoothstep(0.25, 1.3, d / uFar);
  ${mistLightAt('w')}
}`;
const FRAG = /* glsl */ `
${MIST_LIGHT_FRAG}
uniform float uTime;
uniform vec3 uCol;
uniform vec3 uFog;
varying vec2 vUv;
varying vec4 vShape;
varying float vA, vSun, vFog;
varying vec2 vSunUv;
varying vec3 vView;
uniform vec3 uSun;
float ch(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cn(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(ch(i), ch(i + vec2(1.0, 0.0)), f.x), mix(ch(i + vec2(0.0, 1.0)), ch(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float s = 0.5 * cn(p) + 0.25 * cn(p * 2.03 + vec2(1.7, 9.2));
#ifndef CLOUD_LITE
  s += 0.125 * cn(p * 4.01 + vec2(8.3, 2.8)) + 0.0625 * cn(p * 8.05 + vec2(3.1, 6.4));
  return s / 0.9375;
#else
  return s / 0.75;
#endif
}
void main() {
  float u = vUv.x, y = vUv.y;                          // (u and y -0.5 to 0.5 across and up the sheet)
  float kind = vShape.w, streak = step(0.5, kind) * step(kind, 1.5), bank = step(1.5, kind);
  // (the body, before any noise is read: a heap round on top and flatter below, a streak a long soft spindle, a bank
  // a wide low slab; nothing read where it is nothing)
  float sy = y > 0.0 ? 2.0 : mix(2.9, 2.2, streak);
  float ex = length(vec2(u * 2.0, y * sy * mix(1.0, 0.8, bank)));
  if (ex > 1.05) discard;
  // (the billows across the sheet's own width, some five across it and finer ones down to a few metres, so a far heap
  // is not a grain; a streak's drawn out along the wind and sheared with the height, as the first clip's wisps)
  float W = vShape.x, H = vShape.y;
  vec2 p = vec2(u, y * H / W) * 5.0 + vShape.z * 53.0;
  p.x = p.x * mix(1.0, 0.35, streak) + streak * y * H / W * 4.0;
  float t = uTime * 1.5;
  vec2 q = p * 0.6 + vec2(t * 0.011, -t * 0.008);
  vec2 warp = vec2(cn(q + vec2(t * 0.009, 0.0)), cn(q + vec2(5.2, 1.3 - t * 0.007))) - 0.5;
  vec2 pw = p + 1.1 * warp + vec2(t * 0.018, -t * 0.012);
#ifdef CLOUD_LITE
  float n0 = cn(pw), d = (0.5 * n0 + 0.25 * cn(pw * 2.03 + vec2(1.7, 9.2))) / 0.75;      // (fbm's two sizes, the first kept for the light)
#else
  float d = fbm(pw);
#endif
  // (the outline in big lobes too, not an ellipse: a coarse read of its own bends it)
  float lobe = cn(p * 0.7 + vec2(3.3, 7.1) + t * 0.004);
#ifdef CLOUD_LITE
  // (a phone: the strands only where a streak is, the creases from the billows read already, the light from one read
  // towards the sun; 6 or 7 noise reads a pixel where there were 11, its card the limit with ~5 screens of sheets)
  float strand = streak > 0.0 ? 1.0 - abs(2.0 * cn(vec2(pw.x * 1.4, pw.y * 7.0) + vec2(2.0, 8.0)) - 1.0) : 0.5;
#else
  float strand = 1.0 - abs(2.0 * cn(vec2(pw.x * 1.4, pw.y * 7.0) + vec2(2.0, 8.0)) - 1.0);
#endif
  float edge = ex + mix(0.8, 0.9, streak) * (0.5 - d) + 0.45 * (0.5 - lobe) + streak * 0.6 * (0.55 - strand) + bank * max(y, 0.0) * 0.7 * (0.5 - d);
  // (and nothing at the sheet's own borders, whatever the noise: a cut there showed as a straight line)
  float body = (1.0 - smoothstep(0.42, 0.78, edge)) * smoothstep(1.0, 0.78, 2.0 * max(abs(u), abs(y)));
  // (inside, billows and the darker creases between them; a streak's fine strands along its length, as the clips')
#ifdef CLOUD_LITE
  float fine = 0.5;
#else
  float fine = cn(pw * 3.1 + vec2(4.0, 1.0));
#endif
  float dens = body * smoothstep(0.3, 0.62, d + 0.18 * (fine - 0.5) + streak * 0.25 * (strand - 0.5));
  float a = min(0.95, dens * 1.5 * vA);
  if (a < 0.004) discard;
  // (lit from the sun's side: the coarse billows read a little towards the sun, thinner there means light comes in)
  vec2 so = normalize(vSunUv + vec2(0.0001)) * 0.22 * min(1.0, length(vSunUv) * 3.0 + 0.3);
#ifdef CLOUD_LITE
  float lit = clamp(0.5 + 2.7 * (n0 - cn(pw + so)) + 0.45 * y + 0.25 * (d - 0.5), 0.0, 1.0);
#else
  float c1 = 0.67 * cn(pw) + 0.33 * cn(pw * 2.03 + vec2(1.7, 9.2));
  float c2 = 0.67 * cn(pw + so) + 0.33 * cn((pw + so) * 2.03 + vec2(1.7, 9.2));
  float lit = clamp(0.5 + 4.0 * (c1 - c2) + 0.45 * y + 0.25 * (d - 0.5), 0.0, 1.0);
#endif
  // (the belly darker, a heap's most; the edges thin and bright against the sun)
  float belly = smoothstep(0.1, -0.45, y) * mix(0.3, 0.12, streak);
  vec3 col = uCol * (0.5 + 0.7 * lit - belly) * (0.8 + 0.4 * smoothstep(0.3, 0.8, d));
  col *= 1.0 - 0.3 * smoothstep(0.5, 0.85, d) * (1.0 - lit);      // (the thick middle of a billow in its own shade)
  col *= mix(vec3(1.0), vec3(1.1, 1.02, 0.92), lit * 0.6);
  col += uCol * (1.0 - dens) * pow(vSun, 6.0) * 0.45;
  col = mistRays(col, vSun, dens);      // (the sun's rays: lit where they reach it, src/world/mistlight.js)
  col = mix(col, uFog, vFog);
  // (before the sun: seen against the light, so the finish's shafts throw rays from the gaps, src/world/mistlight.js)
  vec4 ba = mistBack(col, a, max(dot(normalize(vView), uSun), 0.0), smoothstep(0.3, 0.85, dens), smoothstep(0.05, 0.3, dens), uCol);
  col = ba.rgb; a = ba.a;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor = vec4(gl_FragColor.rgb * a, a);
}`;

// scene, fogColor (the scene's fog colour, read each frame), phone: fewer sheets and two sizes of noise.
// Returns { mesh, update(camera, elapsed, fogFar), detail, on }.
// (skin: another painting of the sheets, the new sky's, src/sky/scud.js: its program and pictures, which kinds, how many)
export function createSkyClouds(scene, fogColor, { phone = false, skin = null } = {}) {
  const N = Math.round((phone ? 40 : 96) * (skin?.count || 1));
  let seed = 7919;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // each sheet: where it began in the box (0 to 1), its own numbers, its kind and size, the floor's share of it
  const base = new Float32Array(N * 2), own = new Float32Array(N), thin = new Float32Array(N), kinds = new Float32Array(N);
  const wide = new Float32Array(N), tall = new Float32Array(N), rise = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    base[i * 2] = rnd(); base[i * 2 + 1] = rnd(); own[i] = rnd(); thin[i] = rnd(); rise[i] = rnd();
    const k = rnd(), s = rnd();
    kinds[i] = skin ? skin.kind(k) : k < 0.5 ? 0 : k < 0.78 ? 1 : 2;
    if (kinds[i] === 0) { wide[i] = 45 + 75 * s * s; tall[i] = wide[i] * (0.5 + 0.2 * rnd()); }
    else if (kinds[i] === 1) { wide[i] = 90 + 130 * s; tall[i] = wide[i] * (0.22 + 0.12 * rnd()); }
    else { wide[i] = 130 + 140 * s; tall[i] = wide[i] * (0.24 + 0.1 * rnd()); }
  }
  const inst = new Float32Array(N * 4), shape = new Float32Array(N * 4);
  const dist = new Float32Array(N), order = new Int32Array(N), px = new Float32Array(N * 4);
  const ids = new Int32Array(N);      // (which cloud each shown sheet is: the beams under them ease in and out by it)
  for (let i = 0; i < N; i++) order[i] = i;
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const instAttr = new THREE.InstancedBufferAttribute(inst, 4).setUsage(THREE.DynamicDrawUsage);
  const shapeAttr = new THREE.InstancedBufferAttribute(shape, 4).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aInst', instAttr);
  g.setAttribute('aShape', shapeAttr);
  g.instanceCount = N;
  const U = { uTime: { value: 0 }, uCam: { value: new THREE.Vector3() }, uSun: { value: sunDirection() }, uCol: { value: LOW_COL }, uFog: { value: fogColor }, uFar: { value: 600 }, ...MIST_LIGHT, ...skin?.uniforms };
  const mat = new THREE.ShaderMaterial({ name: 'sky clouds', uniforms: U, vertexShader: VERT, fragmentShader: skin?.frag || FRAG, defines: phone && !skin ? { CLOUD_LITE: 1 } : {}, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = 'sky clouds';
  mesh.frustumCulled = false;            // (it is wherever the camera is)
  mesh.renderOrder = 1;                  // (before the mists, which are nearer)
  haze.inAside(mesh, false);             // (not in the small looks round the car, nor the water's mirror)
  scene.add(mesh);

  let detail = 1, n = N;
  // The box's size is kept, not read from the haze each frame (Martin, 17 Dec 2026, with a recording of the ERM jump at
  // speed: "check what happens with the clouds at a faster moving speed and when going up erm. they start moving around
  // rapidly"): every sheet's place is a share of the box, so a box that followed the haze's end (which changes with the
  // camera's height and the way it looks) slid every cloud across the sky as the car climbed and flew. Now the box is set
  // once and again only when the haze's end has changed by more than a third for a while (another part of the town),
  // and what lies past the haze's own reach is faded, not moved.
  let B = 0, bWant = 0, bSince = 0, tWas = 0;
  // The ground the clouds stand on: their own, eased over half a minute either way and never stepped (the low layer's
  // eased ground, LOW_AT.y, keeps the camera within 5 m of it, so a ramp or a roof lifted every cloud with the car).
  let ground = NaN, gx = 0, gz = 0;
  function groundAt(c, world, t, dt) {
    const g = world?.ready?.(c.x, c.z) ? world.heightAt(c.x, c.z) : LOW_AT.y;
    if (!Number.isFinite(g)) return;
    // (a jump across the map starts it again)
    if (!Number.isFinite(ground) || Math.abs(c.x - gx) + Math.abs(c.z - gz) > 300) ground = g;
    else ground += (g - ground) * Math.min(1, dt / 30);
    gx = c.x; gz = c.z;
  }
  function place(c, t, far) {
    // (the box: out to where the haze has them all but gone, a phone's nearer; kept, see above)
    const want = 2 * Math.min(phone ? 560 : 760, Math.max(260, far * 0.85));
    if (!B) B = want;
    if (Math.abs(want - B) > B * 0.33) { if (Math.abs(want - bWant) > bWant * 0.1) { bWant = want; bSince = t; } else if (t - bSince > 4) B = want; } else bWant = 0;
    const half = B / 2, edge = B * 0.12, reach = Math.min(half, Math.max(260, far * 0.85));
    const amount = LOW.x, H = LOW.y, grow = 0.85 + 0.15 * Math.min(2, H / 24), see = LOW.w, gy = Number.isFinite(ground) ? ground : LOW_AT.y, dens = Math.sqrt(Math.max(0.2, amount / 0.6));
    const wind = 3.2;      // (m/s at their height, along x a little south: they visibly drift)
    for (let i = 0; i < N; i++) {
      const o = i * 4, r = own[i];
      dist[i] = 1e9; px[o + 3] = 0;
      if (i >= n) continue;
      const s = 0.7 + 0.6 * thin[i];
      let fx = (base[i * 2] * B + wind * s * t - c.x) / B + 0.5;
      let fz = (base[i * 2 + 1] * B + wind * 0.35 * s * t - c.z) / B + 0.5;
      fx -= Math.floor(fx); fz -= Math.floor(fz);
      const dx = (fx - 0.5) * B, dz = (fz - 0.5) * B, x = c.x + dx, z = c.z + dz;
      // (in drifting stretches over the land, not evenly: a broad slow pattern says how many show there)
      const cl = 0.55 + 0.45 * Math.sin(x * 0.0041 + 1.3 + t * 0.0013) * Math.sin(z * 0.0047 - 0.7);
      let a = Math.min(1, (Math.min(1.2, amount) * (0.55 + 0.9 * cl) - r * 0.85) * 5);
      a = Math.max(0, a) * Math.min(1, (half - Math.max(Math.abs(dx), Math.abs(dz))) / edge, (reach - Math.hypot(dx, dz) + 160) / 200);
      if (a <= 0.01) continue;
      // (its floor over the eased ground: from a seventh of CLOUD HEIGHT, into the treetops, to 1.4 times it, as before;
      // a heap stands on it, a streak and a bank hang a little over it)
      const w = 0.5 + 0.5 * Math.sin(x * 0.0029 + z * 0.0021 + rise[i] * 6.0);
      const lo = Math.max(H * (0.15 + 1.25 * w), H - 26), h = tall[i] * grow;
      const y = gy + lo + h * (kinds[i] === 0 ? 0.42 : 0.5) + (kinds[i] === 0 ? 0 : 6 + 14 * rise[i]);
      const ddx = x - c.x, ddy = y - c.y, ddz = z - c.z, d = Math.sqrt(ddx * ddx + ddy * ddy + ddz * ddz);
      // (none round the camera: the near ones thin away before it reaches them, a big one sooner)
      a *= Math.min(1, Math.max(0, (d - 35 - wide[i] * 0.15) / (40 + wide[i] * 0.3)));
      a *= dens * (1 - see * 0.75 * thin[i] * thin[i]);
      if (a <= 0.01) continue;
      px[o] = x; px[o + 1] = y; px[o + 2] = z; px[o + 3] = Math.min(1.4, a);
      dist[i] = -d;      // (far first)
    }
    // (far to near, so a near sheet is laid over a far one: an insertion sort, the order hardly changes a frame)
    for (let i = 1; i < N; i++) {
      const v = order[i], k = dist[v];
      let j = i - 1;
      while (j >= 0 && dist[order[j]] > k) { order[j + 1] = order[j]; j--; }
      order[j + 1] = v;
    }
    let m = 0;
    for (let j = 0; j < N; j++) {
      const i = order[j];
      if (px[i * 4 + 3] <= 0) continue;
      const o = m * 4, p = i * 4;
      ids[m] = i;
      inst[o] = px[p]; inst[o + 1] = px[p + 1]; inst[o + 2] = px[p + 2]; inst[o + 3] = px[p + 3];
      shape[o] = wide[i] * grow; shape[o + 1] = tall[i] * grow; shape[o + 2] = own[i]; shape[o + 3] = kinds[i];
      m++;
    }
    g.instanceCount = m;
    instAttr.needsUpdate = true; shapeAttr.needsUpdate = true;
    return m;
  }
  let shown = 0;
  // The clouds' shadows on the ground (Martin, 17 Dec 2026, "lets try" to soft cloud shadows drifting over the ground):
  // where the light that casts the shadows (s, towards the sun) puts each shown cloud on its own ground, the nearest
  // `out.length` to the camera (c), as (x, z, radius, strength) for the ground's program (DAPPLE.sh in terrain.js).
  // Faded in from 420 m and out of the haze, so one coming into the list or leaving it does not show.
  const shDist = new Float32Array(N), shI = new Int32Array(N);
  function shadows(out, c, s) {
    const K = out.length, sy = Math.max(0.12, s.y), gy = Number.isFinite(ground) ? ground : LOW_AT.y;
    let k = 0;
    for (let i = 0; i < shown; i++) {
      const o = i * 4, t = (inst[o + 1] - gy) / sy, x = inst[o] - s.x * t, z = inst[o + 2] - s.z * t;
      const d = Math.hypot(x - c.x, z - c.z);
      if (d > 420 + shape[o] * 0.4) continue;
      // (a small sorted list of the nearest, no array made)
      let j = Math.min(k, K - 1);
      if (k >= K && d >= shDist[j]) continue;
      while (j > 0 && shDist[j - 1] > d) { shDist[j] = shDist[j - 1]; shI[j] = shI[j - 1]; j--; }
      shDist[j] = d; shI[j] = i;
      if (k < K) k++;
    }
    for (let j = 0; j < K; j++) {
      const v = out[j];
      if (j >= k) { v.w = 0; continue; }
      const i = shI[j], o = i * 4, t = (inst[o + 1] - gy) / sy, W = shape[o], kind = shape[o + 3];
      const r = W * (kind === 1 ? 0.22 : 0.34);
      const fade = Math.min(1, Math.max(0, (420 + W * 0.4 - shDist[j]) / 120));
      v.set(inst[o] - s.x * t, inst[o + 2] - s.z * t, r, Math.min(1, inst[o + 3]) * (kind === 1 ? 0.5 : 0.9) * fade);
    }
  }
  return {
    shadows,
    mesh,
    // (as placed this frame, near to far last: for the beams under them, src/world/sunrays.js)
    inst, shape, ids, count: N,
    get shown() { return mesh.visible ? shown : 0; },
    get ground() { return Number.isFinite(ground) ? ground : LOW_AT.y; },
    get far() { return U.uFar.value; },
    get detail() { return detail; },
    set detail(k) { detail = Math.min(1, Math.max(0, k)); n = Math.round(N * detail); },
    update(camera, elapsed, far, world) {
      const dt = Math.min(1, Math.max(0, elapsed - tWas)); tWas = elapsed;
      groundAt(camera.position, world, elapsed, dt);
      mesh.visible = LOW.x > 0.01 && n > 0;
      if (!mesh.visible) return;
      const t = elapsed % 20000;
      U.uTime.value = t; U.uCam.value.copy(camera.position); U.uFar.value = far;
      shown = place(camera.position, t, far); mesh.visible = shown > 0;
    },
  };
}
