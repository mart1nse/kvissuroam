// Petals under Riga's chestnuts and lilacs in bloom (Martin, 25 Dec 2026, of twenty ideas for Riga: "Do ... 16", lilac and chestnut in bloom, with petals drifting over the
// road): lying round each tree and in drifts at a kerb's foot, where the wind leaves them; some on their way over the road; some coming down from the crowns; and those a car goes
// over or by lifted in its wake, to tumble and come down again behind it. Where the trees are: tools/riga/bloom.py. `?petals=0` without.
//
// One list of patches round the car, filled again in the work queue as it goes: a place, how the patch lies (a disc, a strip along a kerb, or falling from a height) and how thick.
// Two pieces of copies read it. The carpet is one flat sheet a patch, its petals drawn in the pixel by their place on the map (so where two patches meet they are the same ones), and
// a tint where they are too small to see. The loose petals are 28 folded shapes a patch, near the car alone. All that moves is worked out by the graphics card from the clock and from
// where three cars are: the page writes 16 figures a frame. No picture, two programs, no shadow of their own; not in the paint's mirror. Only for the eye: no wheel asks any of it.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { SURFACE } from '../data.js';
import { PIECE_FX } from '../rpl/grassfx.js';
import { DAMP } from '../terrain.js';
import { keepWet } from '../wettop.js';
import { WIND, WIND_GLSL } from '../wind.js';

export const PETALS = typeof location === 'undefined' || !/[?&]petals=0/.test(location.search);
const CHESTNUT = 36, LILAC = 37;                  // (a tree's kind in its record: src/trees/kinds.js, 16 more)
const EACH = 28, STEP = 8, CARS = 3;              // loose petals a patch; m driven between two fillings
const F = 12;                                     // figures a patch: x, y, z, a number of its own | along it (x, z, m), half its width (under 0: a strip's, from the kerb out), the height it falls from | slope x, z, how thick, whose
const hash = (a, b, c = 0) => { const s = Math.sin(a * 12.9898 + b * 78.233 + c * 37.719) * 43758.5453; return s - Math.floor(s); };

const COLOURS = /* glsl */ `
vec3 petalColour(float r, float s, float lilac) {
  return mix(mix(vec3(0.93, 0.84, 0.76), vec3(0.93, 0.62, 0.62), r * r * 0.8), mix(vec3(0.42, 0.25, 0.62), vec3(0.62, 0.42, 0.70), r), lilac) * (0.82 + 0.22 * s);
}`;
// (seen a hand's breadth nearer than it lies: the road's own corners stand elsewhere and would cut it)
const NEARER = (m) => `#include <project_vertex>
  { vec3 to = normalize(mvPosition.xyz); float low = max(abs(dot(to, viewMatrix[1].xyz)), 0.06); gl_Position = projectionMatrix * vec4(mvPosition.xyz - to * min(${m} / low, 0.4 * length(mvPosition.xyz)), 1.0); }`;

const LOOSE = /* glsl */ `
attribute vec4 aSeat;                             // (a petal's place in its patch, -1 to 1; its number, 0 to 1; one of its own)
attribute vec4 aAt, aLie, aHow;
uniform vec4 uCar[${CARS}];                       // (where, and the way it goes)
uniform vec4 uGo;                                 // (how fast each, 0 to 1; the clock)
varying vec3 vPetal;
${COLOURS}
${WIND_GLSL}
float ph(float n) { return fract(sin(n) * 43758.5453); }
vec3 petalAt(out vec3 up) {
  float r = aSeat.w, r2 = ph(aAt.w * 91.7 + r * 311.1), r3 = ph(aAt.w * 47.3 + aSeat.z * 171.7), t = uGo.w, lilac = aHow.w, near = distance(aAt.xyz, cameraPosition), falls = step(0.01, aLie.w);
  // (fewer far off, those a little bigger, so none is under a pixel)
  float size = smoothstep(0.0, 0.06, aHow.z * (1.0 - smoothstep(NEAR, FAR, near)) - aSeat.z + 0.03) * mix(0.036, 0.028, lilac) * (0.75 + 0.6 * r2) * (1.0 + 0.4 * falls + (0.03 + 0.06 * falls) * near), turn = 6.2832 * r3, roll = 0.5 * (r2 - 0.5), lift = 0.014;
  vec2 along = aLie.xy, over = normalize(along + 1e-5).yx * vec2(-1.0, 1.0), off, wind = uWind.xy; float gust = gustAt(aAt.xz);          // (the page's one wind: a gust that bows the trees takes the petals along)
  if (falls > 0.5) {
    // (most from the crown's lower boughs, where they are seen: some 0.6 m a second, swaying, and the further to the side the longer they are in the air)
    float T = aLie.w / (0.5 + 0.3 * r), k = t / T + r2 * 7.0, s = fract(k), n = floor(k), a = 6.2832 * ph(n * 3.7 + r * 91.0 + aAt.w), d = sqrt(ph(n * 5.3 + r3 * 77.0)), hang = aLie.w * (0.35 + 0.65 * ph(n * 7.9 + r2 * 53.0));
    off = vec2(cos(a), sin(a)) * d * aLie.z + wind * ((0.45 + 0.25 * gust) * aLie.w * s - 0.6) + 0.28 * vec2(sin(t * 1.9 + r * 40.0), cos(t * 1.6 + r3 * 40.0));
    lift += hang * (1.0 - s); size *= smoothstep(0.0, 0.05, s) * (1.0 - smoothstep(0.96, 1.0, s)); turn += t * (1.0 + 2.0 * r); roll = 0.8 + 1.1 * sin(t * (2.0 + 2.0 * r2) + r * 30.0);
  } else {
    float b = aLie.z < 0.0 ? 0.5 + 0.5 * aSeat.y : aSeat.y;
    off = along * aSeat.x + over * (aLie.z < 0.0 ? -aLie.z * b * b : aLie.z * b);
    if (aLie.z > 1.2 && r3 > 0.72) {                                      // (one in four on its way over the road, in little hops)
      float s = fract(t * (0.05 + 0.06 * r) + r2);
      off += wind * (s - 0.5) * 3.4; lift += (0.04 + 0.14 * gust) * abs(sin(s * 34.0 + r * 9.0)) * r; turn += 5.0 * sin(s * 11.0); size *= smoothstep(0.0, 0.08, s) * (1.0 - smoothstep(0.92, 1.0, s));
    }
  }
  vec3 at = vec3(aAt.x + off.x, aAt.y + (1.0 - falls) * dot(off, aHow.xy), aAt.z + off.y), way = vec3(0.0);
  // the wake: from a car's middle to 20 m behind it, most right behind; they swirl after it and come down again (slowly, and larger than they are: a small thing that goes many pixels a
  // frame is hardly there in a picture built up over several, src/temporal.js)
  for (int i = 0; i < ${CARS}; i++) {
    vec2 q = at.xz - uCar[i].xy; float back = -dot(q, uCar[i].zw), wide = dot(q, vec2(-uCar[i].w, uCar[i].z));
    float w = uGo[i] * smoothstep(-1.5, 2.5, back) * (1.0 - smoothstep(5.0, 20.0, back)) * exp(-wide * wide * 0.13) * (1.0 - smoothstep(1.0, 3.0, lift)) * (0.3 + 0.7 * r);
    float spin = t * (1.3 + 2.2 * r2) + r * 40.0, out1 = 0.5 * r * clamp(wide, -1.0, 1.0);
    way += w * vec3(uCar[i].z * 1.3 + 0.55 * cos(spin) - uCar[i].w * out1, 0.2 + 1.3 * r3 * (0.4 + 0.6 * r2) + 0.16 * sin(spin * 1.3), uCar[i].w * 1.3 + 0.55 * sin(spin) + uCar[i].z * out1);
    roll += w * (spin * 1.6 + 0.8); turn += w * spin * 0.4; size *= 1.0 + 0.9 * w;
  }
  at += way; at.y += lift;
  float c = cos(turn), s = sin(turn), cr = cos(roll), sr = sin(roll);
  vec3 p = position * size; p = vec3(p.x, p.y * cr - p.z * sr, p.y * sr + p.z * cr); p = vec3(c * p.x + s * p.z, p.y, c * p.z - s * p.x);
  up = normalize(vec3(s * sr, 1.0 + cr, c * sr));
  vPetal = petalColour(r2, r3, lilac) * (1.0 + 0.35 * falls);
  return at + p;
}`;
function looseMaterial(uniforms, near, far) {
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  m.name = 'petals, loose';
  m.onBeforeCompile = (s) => {
    s.uniforms.uCar = uniforms.car; s.uniforms.uGo = uniforms.go; s.uniforms.uWind = WIND;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${LOOSE.replace('NEAR', near.toFixed(1)).replace('FAR', far.toFixed(1))}`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal; vec3 petal = petalAt(objectNormal);')
      .replace('#include <begin_vertex>', 'vec3 transformed = petal;')
      .replace('#include <project_vertex>', NEARER(0.012));
    s.fragmentShader = 'varying vec3 vPetal;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb = vPetal;')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  totalEmissiveRadiance += vPetal * 0.20;');      // (thin: light comes through it, so none is a black spot in the shade)
  };
  m.customProgramCacheKey = () => `riga petals ${near}`;
  return m;
}

// The carpet: two layers of small squares fixed to the map, a petal in as many of them as the patch is thick there
const SQUARE = 0.06, ROUND = 192;                 // (m; after so many squares the numbers begin again, small enough to be exact)
function carpetMaterial(uniforms) {
  const m = new THREE.MeshLambertMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  m.name = 'petals, lying';
  keepWet(m);                                     // (on wet stone the street's mirror stays under them: src/wetalpha.js)
  m.onBeforeCompile = (s) => {
    s.uniforms.uCar = uniforms.car; s.uniforms.uEnd = uniforms.end;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aAt, aLie, aHow;
      uniform vec4 uCar[3]; uniform float uEnd;
      varying vec2 vGrid; varying vec3 vBed; varying float vLilac;`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec3(-aHow.x, 1.0, -aHow.y));')
      .replace('#include <begin_vertex>', `
        bool strip = aLie.z < 0.0; float across = strip ? 0.5 + 0.5 * position.z : position.z;
        vec2 over = normalize(aLie.xy + 1e-5).yx * vec2(-1.0, 1.0), off = aLie.xy * position.x + over * abs(aLie.z) * across;
        off *= aLie.w > 0.0 ? 0.0 : 1.0;                                    // (one that falls has no carpet)
        vec3 transformed = vec3(aAt.x + off.x, aAt.y + 0.012 + dot(off, aHow.xy), aAt.z + off.y);
        vGrid = (transformed.xz - floor(aAt.xz / ${(SQUARE * ROUND).toFixed(2)}) * ${(SQUARE * ROUND).toFixed(2)}) / ${SQUARE.toFixed(3)};
        vBed = vec3(position.x, across, (strip ? -1.0 : 1.0) * aHow.z * (1.0 - smoothstep(0.45 * uEnd, uEnd, distance(aAt.xz, uCar[0].xy)))); vLilac = aHow.w;`)
      .replace('#include <project_vertex>', NEARER(0.010));
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec2 vGrid; varying vec3 vBed; varying float vLilac;
      ${COLOURS}
      vec4 layer(vec2 g, float much, float blur, float n) {
        vec2 id = mod(floor(g), ${ROUND}.0), f = fract(g) - 0.5; vec3 h = fract(sin(vec3(dot(id, vec2(12.9898, 78.233)), dot(id, vec2(39.346, 11.135)), dot(id, vec2(73.156, 52.235))) + n) * 43758.5453);
        float a = h.y * 6.2832, c = cos(a), s = sin(a); f -= (h.yz - 0.5) * 0.24; f = vec2(c * f.x + s * f.y, c * f.y - s * f.x);
        float d = length(f * vec2(2.5, 3.9) * (0.85 + 0.5 * h.z) * (1.0 - 0.25 * smoothstep(0.5, 1.4, much)) + vec2(0.0, 0.5 * f.x * f.x * 6.0));
        return vec4(petalColour(h.z, h.y, vLilac) * (0.90 + 0.25 * f.y), step(h.x, much) * (1.0 - smoothstep(max(0.0, 1.0 - blur * 2.0), 1.0 + blur * 2.0, d)));
      }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float bed = abs(vBed.z) * (vBed.z < 0.0 ? exp(-2.8 * vBed.y) * (1.0 - vBed.y) * (1.0 - vBed.x * vBed.x * vBed.x * vBed.x) : max(0.0, 1.0 - dot(vBed.xy, vBed.xy)));
        if (bed < 0.004) discard;
        vec2 fw = fwidth(vGrid); float blur = max(fw.x, fw.y), mean = clamp(bed * 0.33, 0.0, 0.8);
        vec4 one = vec4(0.0), two = vec4(0.0);
        if (blur < 2.4) { one = layer(vGrid, bed, blur, 0.0); two = layer(vec2(0.8 * vGrid.x - 0.6 * vGrid.y, 0.6 * vGrid.x + 0.8 * vGrid.y) + 0.37, bed * 0.8, blur, 1.7); }
        one.rgb = mix(two.rgb, one.rgb, one.a); one.a = one.a + two.a * (1.0 - one.a);
        float flat1 = smoothstep(0.8, 2.4, blur); mean = 1.0 - (1.0 - mean) * (1.0 - mean * 0.8);
        diffuseColor = vec4(mix(one.rgb, petalColour(0.45, 0.5, vLilac), max(flat1, step(one.a, 0.001))), mix(one.a, mean, flat1));
        if (diffuseColor.a < 0.01) discard;`);
  };
  m.customProgramCacheKey = () => 'riga petals lying';
  return m;
}

export function createPetals(scene, world, { phone = false, pave = null } = {}) {
  if (!PETALS) return null;
  const ROOM = phone ? 420 : 760, REACH = phone ? 46 : 62, NEAR_ROOM = phone ? 80 : 270, LOOSE_TO = phone ? 22 : 36, FALLS = phone ? 2 : 6;
  const U = { car: { value: Array.from({ length: CARS }, () => new THREE.Vector4(1e6, 1e6, 0, 1)) }, go: { value: new THREE.Vector4() }, end: { value: 20 } };
  const data = new Float32Array(ROOM * F), beds = new Map();                                    // (a tree's patches, worked out once and kept while the car is near)
  const at = { x: 1e9, z: 1e9 }, FOUND = [], out = [];
  let loose = null, carpet = null, buf = null, busy = false, patches = 0, level = -1, again = 0, end = 20;

  function piece(pos, idx, material, name, seat) {
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); if (seat) g.setAttribute('aSeat', new THREE.BufferAttribute(seat, 4)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.setAttribute('aAt', new THREE.InterleavedBufferAttribute(buf, 4, 0)); g.setAttribute('aLie', new THREE.InterleavedBufferAttribute(buf, 4, 4)); g.setAttribute('aHow', new THREE.InterleavedBufferAttribute(buf, 4, 8));
    g.instanceCount = 0; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (seat ? LOOSE_TO : REACH) + 6); g.boundingBox = new THREE.Box3(); g.userData.boxed = true;
    const mesh = new THREE.Mesh(g, material);
    mesh.name = name; mesh.matrixAutoUpdate = false; mesh.castShadow = false; mesh.receiveShadow = true; mesh.userData.noOcc = true;
    haze.inAside(mesh, false); scene.add(mesh);
    return mesh;
  }
  function build() {
    const n = EACH * 4, pos = new Float32Array(n * 3), seat = new Float32Array(n * 4), idx = new Uint16Array(EACH * 6), shape = [[0, 0, -0.62], [-0.46, 0.14, 0.04], [0.46, 0.14, 0.04], [0, 0.04, 0.58]];
    for (let i = 0; i < EACH; i++) {
      // (their numbers in no order of place, so that fewer of them is a thinner patch)
      const a = 2 * hash(i, 1) - 1, b = 2 * hash(i, 2) - 1, k = (i + 0.5) / EACH, r = hash(i, 3);
      for (let c = 0; c < 4; c++) { pos.set(shape[c], (i * 4 + c) * 3); seat.set([a, b, k, r], (i * 4 + c) * 4); }
      idx.set([0, 2, 3, 0, 3, 1].map((q) => q + i * 4), i * 6);
    }
    buf = new THREE.InstancedInterleavedBuffer(data, F); buf.setUsage(THREE.DynamicDrawUsage);
    loose = piece(pos, idx, looseMaterial(U, LOOSE_TO * 0.45, LOOSE_TO), 'petals of the chestnuts and lilacs, loose', seat);
    carpet = piece(new Float32Array([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1]), new Uint16Array([0, 2, 1, 0, 3, 2]), carpetMaterial(U), 'petals of the chestnuts and lilacs, lying');
  }

  // A disc on the ground, as wide as the ground there is even: beside a kerb or a step a smaller one, right on it none
  function disc(x, z, wide, much, whose) {
    const y = world.heightAt(x, z);
    for (let r = wide; r > 0.5; r *= 0.68) {
      const e = r * 0.75, a = world.heightAt(x + e, z), b = world.heightAt(x - e, z), c = world.heightAt(x, z + e), d = world.heightAt(x, z - e), gx = (a - b) / (2 * e), gz = (c - d) / (2 * e), k = e * 0.8;
      if (Math.abs(a + b - 2 * y) > 0.09 || Math.abs(c + d - 2 * y) > 0.09 || Math.abs(gx) > 0.3 || Math.abs(gz) > 0.3) continue;
      if (Math.abs(world.heightAt(x + k, z + k) - y - k * (gx + gz)) > 0.055 || Math.abs(world.heightAt(x - k, z + k) - y - k * (gz - gx)) > 0.055
        || Math.abs(world.heightAt(x + k, z - k) - y - k * (gx - gz)) > 0.055 || Math.abs(world.heightAt(x - k, z - k) - y + k * (gx + gz)) > 0.055) continue;
      out.push(x, y + (world.kerbAt(x, z) > 0.02 ? 0.024 : 0), z, hash(x, z), r, 0, r, 0, gx, gz, much, whose);              // (a pavement's stones are drawn that much over what a wheel feels)
      return;
    }
  }
  const low = (x, z) => world.kerbAt(x, z) < 0.02, high = (x, z) => world.kerbAt(x, z) > 0.04;
  // (the kerb's foot on the way (sx, sz) through a point, from half a metre before it to `to` past it; null where there is none)
  function foot(x, z, sx, sz, to) {
    let lo = -0.5, hi = to;
    if (!low(x + sx * lo, z + sz * lo) || !high(x + sx * hi, z + sz * hi)) return null;
    for (let k = 0; k < 6; k++) { const q = (lo + hi) / 2; if (high(x + sx * q, z + sz * q)) hi = q; else lo = q; }
    return [x + sx * lo, z + sz * lo];
  }
  // A strip in the gutter by (x, z), where a kerb stands within a metre: along the kerb, from its foot out
  function gutter(x, z, thick, u, whose) {
    let sx = 0, sz = 0, up = 0;
    for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6, cx = Math.cos(a), cz = Math.sin(a); if (high(x + cx * 0.95, z + cz * 0.95)) { sx += cx; sz += cz; up++; } }
    const l = Math.sqrt(sx * sx + sz * sz);
    if (!up || up > 8 || l < 0.5) return;
    sx /= l; sz /= l;
    const at0 = foot(x, z, sx, sz, 1); if (!at0) return;
    const a = foot(at0[0] - sz * 0.6, at0[1] + sx * 0.6, sx, sz, 0.5), b = foot(at0[0] + sz * 0.6, at0[1] - sx * 0.6, sx, sz, 0.5);
    if (!a || !b) return;
    const L = 0.95, cx = (a[0] + b[0]) / 2, cz = (a[1] + b[1]) / 2, w = Math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2), ax = (a[0] - b[0]) / w, az = (a[1] - b[1]) / w, ox = -az, oz = ax;      // (ox, oz: from the kerb out over the road)
    if ((cx - at0[0]) ** 2 + (cz - at0[1]) ** 2 > 0.005) return;                                  // (a corner)
    const h = (p, q) => world.heightAt(cx + ax * p + ox * q, cz + az * p + oz * q), y = h(0, 0.08), g1 = (h(0.7, 0.08) - h(-0.7, 0.08)) / 1.4, g2 = (h(0, 0.7) - y) / 0.62;
    if (Math.abs(g1) > 0.25 || Math.abs(g2) > 0.12) return;
    out.push(cx, y - 0.08 * g2, cz, hash(cx, cz), ax * L, az * L, -(0.42 + 0.4 * u), 0, ax * g1 + ox * g2, az * g1 + oz * g2, thick, whose);
  }
  // under one tree: discs over what its crown covers and some way down the wind, thinner outwards; and wherever the street's edge runs through that, the gutter
  function* bed(x0, z0, h, wide, whose) {
    out.length = 0;
    const R = Math.max(1.8, wide * 0.58) + (whose ? 0.8 : 1.8), G = whose ? 1.3 : 2.2, m = Math.ceil(R / G), y0 = world.heightAt(x0, z0), cx = x0 + WIND.value.x * R * 0.15, cz = z0 + WIND.value.y * R * 0.15;
    for (let k = 0; k < (whose ? FALLS / 2 : FALLS); k++) out.push(x0, y0, z0, hash(x0, z0, k + 1), 1, 0, Math.max(0.8, wide * 0.5), whose ? h * 0.8 : Math.min(9, h * 0.6), 0, 0, whose ? 0.35 : 1, whose);
    for (let j = -m; j <= m; j++) {
      for (let i = -m; i <= m; i++) {
        const u = hash(x0 + i, z0 + j, 3), v = hash(x0 + i, z0 + j, 5), x = cx + (i + u * 0.8 - 0.4) * G, z = cz + (j + v * 0.8 - 0.4) * G, d = Math.sqrt((x - cx) ** 2 + (z - cz) ** 2) / R;
        if (d > 1.05 || world.sdfAt(x, z) < 0.4) continue;
        const paved = world.surfaceAt(x, z) === SURFACE.PAVED;
        disc(x, z, G * 1.05, Math.min(1, 1.3 - d) * (paved ? (low(x, z) ? 0.9 : 1.0) : 0.72) * (0.45 + 0.75 * v), whose);
      }
      if (jobs.late()) yield;
    }
    const S = 1.35, n = Math.ceil(R * 1.25 / S);
    for (let j = -n; j <= n; j++) {
      for (let i = -n; i <= n; i++) {
        const x = cx + i * S, z = cz + j * S, d = Math.sqrt((x - cx) ** 2 + (z - cz) ** 2) / R;
        if (d < 1.25 && low(x, z) && world.surfaceAt(x, z) === SURFACE.PAVED) gutter(x, z, (1.5 - d) * (1.3 + 1.0 * hash(Math.floor(x / 4), Math.floor(z / 4), 11)), hash(x, z, 7), whose);
      }
      if (jobs.late()) yield;
    }
    return Float32Array.from(out);
  }

  const near = (s, i) => {
    const t = s.trees, o = i * 6, k = t[o + 5];
    if (k !== CHESTNUT && k !== LILAC) return;
    const dx = t[o] - at.x, dz = t[o + 2] - at.z;
    FOUND.push({ d: dx * dx + dz * dz, id: t[o] * 8192 + t[o + 2], x: t[o], z: t[o + 2], h: t[o + 3], w: t[o + 4], whose: k === LILAC ? 1 : 0 });
  };
  // (the nearest first; what falls sooner than what lies: it is seen from further off)
  function sorted(all) {
    const list = [];
    for (const b of all) for (let o = 0; o < b.length; o += F) { const dx = b[o] - at.x, dz = b[o + 2] - at.z, d = (dx * dx + dz * dz) * (b[o + 7] > 0 ? 0.35 : 1); if (d < REACH * REACH) list.push({ d, b, o }); }
    return list.sort((a, b) => a.d - b.d);
  }
  function write(list, n, thick) {
    let y = 0;
    for (let i = 0; i < n; i++) { const { b, o } = list[i]; for (let q = 0; q < F; q++) data[i * F + q] = b[o + q]; data[i * F + 10] *= thick; y += b[o + 1]; }
    return n ? y / n : 0;
  }
  function show(mesh, n, y, r) {
    const g = mesh.geometry;
    g.instanceCount = n; mesh.visible = n > 0;
    g.boundingSphere.center.set(at.x, y, at.z); g.boundingBox.min.set(at.x - r, y - 8, at.z - r); g.boundingBox.max.set(at.x + r, y + 24, at.z + r);
  }
  function* fill() {
    FOUND.length = 0;
    world.treesNear(at.x, at.z, REACH + 8, near);
    FOUND.sort((a, b) => a.d - b.d);
    yield;
    const all = [], keep = new Set();
    for (const t of FOUND) {
      let b = beds.get(t.id);
      if (!b && pave && !pave.laid(t.x, t.z, 12)) { again = performance.now() + 700; continue; }        // (its pavement is on its way: a kerb is where the drifts lie)
      if (!b) { b = yield* bed(t.x, t.z, t.h, t.w, t.whose); beds.set(t.id, b); if (jobs.late()) yield; }
      keep.add(t.id); all.push(b);
    }
    for (const id of beds.keys()) if (!keep.has(id)) beds.delete(id);
    const list = sorted(all), n = Math.min(ROOM, list.length);
    if (jobs.late()) yield;
    if (!loose) { if (!n) { patches = 0; return; } build(); }
    const y = write(list, n, 0.4 + 0.6 * level);
    let k = 0;
    while (k < n && k < NEAR_ROOM && list[k].d < LOOSE_TO * LOOSE_TO) k++;
    patches = n; end = Math.max(8, (n < list.length ? Math.sqrt(list[n - 1].d) : REACH) - STEP * 0.75);          // (where the room was full: the carpet thins out before it)
    buf.clearUpdateRanges(); buf.addUpdateRange(0, n * F); buf.needsUpdate = true;
    show(carpet, n, y, REACH + 4); show(loose, k, y, LOOSE_TO + 12);
  }

  const far2 = 50 * 50;
  function wake(c, car, k, dt, dry) {
    const v = car ? car.vx || 0 : 0, f = v < 0 ? -1 : 1, to = car && !car.airborne ? Math.min(1, Math.max(0, (Math.abs(v) - 3) / 17)) * dry : 0, was = U.go.value.getComponent(k);
    if (car) { c.x = car.x; c.y = car.z; c.z = Math.sin(car.yaw) * f; c.w = -Math.cos(car.yaw) * f; }
    U.go.value.setComponent(k, to > was ? to : Math.max(to, was - dt * 0.8));
  }
  return {
    // (asked with the other places: whether the car has gone far enough for another filling)
    update(car) {
      const dx = car.x - at.x, dz = car.z - at.z;
      if (busy || (dx * dx + dz * dz < STEP * STEP && level === PIECE_FX.value && !(again && performance.now() > again))) return;
      if (!world.ready(car.x, car.z)) return;
      busy = true; again = 0; at.x = car.x; at.z = car.z; level = PIECE_FX.value;
      jobs.add(function* () { try { yield* fill(); } finally { busy = false; } }, 'petals');
    },
    // once a frame: the clock, whom it is seen round and the two other cars nearest to it (on wet streets they stick)
    drive(car, others, dt) {
      if (!patches) return;
      const C = U.car.value, dry = 1 - 0.75 * Math.min(1, DAMP.rain.value);
      U.go.value.w = (performance.now() / 1000) % 3600;
      U.end.value += (end - U.end.value) * Math.min(1, dt * 1.5);
      wake(C[0], car, 0, dt, dry);
      let a = null, b = null, da = far2, db = far2;
      if (others) for (let i = 0; i < others.length; i++) { const o = others[i], x = o.x - car.x, z = o.z - car.z, d = x * x + z * z; if (d < da) { b = a; db = da; a = o; da = d; } else if (d < db) { b = o; db = d; } }
      wake(C[1], a, 1, dt, dry); wake(C[2], b, 2, dt, dry);
    },
    info: () => ({ patches, loose: loose ? loose.geometry.instanceCount : 0, room: ROOM, trees: beds.size, triangles: loose ? patches * 2 + loose.geometry.instanceCount * EACH * 2 : 0 }),
  };
}
