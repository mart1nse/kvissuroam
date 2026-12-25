// The low clouds as bodies of cloud where they stand in life (src/city.js NEW_SKY; Martin, 24 Dec 2026: "a revamp to the low clouds
// we are using. They could also be more photorealistic and stunning, actually cloudy like real clouds"): cumulus from small fair
// weather heaps to towers, their flat bases some 1100 m over the ground, and long banks of stratocumulus far out, two to thirty
// kilometres away, drifting with the wind.
//
// Each was grown as a volume of water and the sun's light walked through it (tools/sky/clouds.py), once for each of five ways the
// sun may stand from it: over it, to its right, its left, behind the eye, behind the cloud. The picture holds those five and how
// solid it is, so one sheet of two triangles shows the light as it fell through that very cloud for a sun anywhere: here the
// five are only added up by where the sun stands from this sheet (the squares of the sun's way in the sheet's own frame). A handful of
// picture reads a pixel and no noise worked out, where the sheets before took a dozen noises: nothing to shimmer, no grain, no
// squares, and a silver rim where the sun is behind.
//
// They are drawn at the picture's far end, behind everything the game has, a crown and a mast alike, and over the sky; their place
// in the sky is their true one, so they pass as real ones do as one drives. One piece, one program; which stands before which is
// looked at twice a second. A sheet that comes too near overhead for a picture taken from the side fades, and others, taken
// from under, stand there.
import * as THREE from 'three';
import { haze } from '../still.js';
import { sunDirection } from '../world/sky.js';
import { SKY_TONE, CLOUD_ART } from './realsky.js';
import { TONES } from './styles.js';

const VERT = /* glsl */ `
attribute vec4 aPlace;      // where it began (x, z, m), its base over the ground (m), the box it goes round in (m)
attribute vec4 aSize;       // its width and height (m), its own number, from how near to how far it is seen (packed: near km + far km / 1000)
attribute vec4 aCell;       // its cell in the picture (left, top, width, height; a width under nothing: turned over)
uniform float uTime, uGround, uAmount;
uniform vec2 uWind;
uniform vec3 uSun;
varying vec2 vUv, vIn;
varying vec4 vShow;         // how much of it shows, how much air is between, its number, how high in it (0 to 1)
varying vec3 vW, vDir;
varying vec3 vSide;         // which of each two lights: the right, over, behind
void main() {
  vec2 rel = aPlace.xy + uWind * uTime - cameraPosition.xz;
  rel = (fract(rel / aPlace.w + 0.5) - 0.5) * aPlace.w;
  float far2 = dot(rel, rel), way = sqrt(far2), near = floor(aSize.w) * 100.0, end = fract(aSize.w) * 100000.0;
  // (the ground falls away under the far ones: 12742 km is the earth across)
  float y = uGround + aPlace.z - cameraPosition.y - far2 / 1.2742e7;
  vec3 c = vec3(rel.x, y + aSize.y * 0.5, rel.y);
  float d = length(c);
  vec3 dir = c / d, right = normalize(vec3(-dir.z, 0.0, dir.x)), up = cross(right, dir);
  float show = smoothstep(near, near * 1.1 + 1.0, way) * (1.0 - smoothstep(end * 0.88, end, way));
  show *= smoothstep(aSize.z - 0.04, aSize.z + 0.04, uAmount);
  vShow = vec4(show, 1.0 - exp(-d / 23000.0), aSize.z, position.y + 0.5);
  if (show <= 0.004) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float turned = sign(aCell.z);
  vUv = vec2(aCell.x + abs(aCell.z) * (0.5 + turned * position.x), aCell.y + aCell.w * (0.5 - position.y));
  vIn = position.xy;
  vec3 s = vec3(dot(uSun, right) * turned, dot(uSun, up), dot(uSun, dir));
  vW = s * s; vSide = step(vec3(0.0), s);
  // (the light from behind comes through only near the sun's own way: a cloud a little aside of it shows its shaded face)
  float z2 = vW.z * vW.z; if (s.z > 0.0) vW.z *= mix(0.05, 0.55, z2 * z2 * z2);
  vec3 p = c + right * position.x * aSize.x + up * position.y * aSize.y;
  vDir = p;
  gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * p, 1.0);
  gl_Position.z = gl_Position.w;
}`;

const FRAG = /* glsl */ `
uniform sampler2D tA, tB, tC;      // how solid and the light from over it; from the right and the left; from the eye's side and from behind
uniform vec3 uSun;
uniform float uAmber, uTime;
varying vec2 vUv, vIn;
varying vec4 vShow;
varying vec3 vW, vDir, vSide;
${SKY_TONE}
${CLOUD_ART}
void main() {
  vec2 a = texture2D(tA, vUv, 0.4).rg;
  // (an outline is not equally sharp all round: a scrap of torn cloud from the same picture says where the air eats into it)
  vec2 p = abs(fract(vIn * vec2(1.3, 0.8) + vShow.z * 5.0) * 2.0 - 1.0) * 0.94 + 0.03;
  float torn = texture2D(tA, vec2(0.25 * floor(fract(vShow.z * 7.0) * 4.0) + 0.25 * p.x, 0.875 + 0.125 * p.y)).r;
  // (and once more, four times as fine: tufts and shreds along it, so no edge is a smooth line)
  vec2 q = abs(fract(vIn * vec2(5.3, 3.4) + vShow.z * 11.0) * 2.0 - 1.0) * 0.94 + 0.03;
  float tuft = texture2D(tA, vec2(0.25 * floor(fract(vShow.z * 13.0) * 4.0) + 0.25 * q.x, 0.875 + 0.125 * q.y)).r;
  // (where there is only air right under it, it is the cloud's flat foot: what comes through the thin edge there has come down through all of the cloud,
  // so it is half as bright a line as round its head. Martin, 25 Dec 2026: "reduce just a touch the bottom white parts/frame of the clouds")
  float foot = 0.5 + 0.5 * texture2D(tA, vUv + vec2(0.0, 0.005), 0.4).r;
  float thin = 1.0 - a.x;
  a.x = clamp(a.x - (0.62 - 0.75 * torn) * thin - (0.55 - 1.1 * tuft) * thin * smoothstep(0.02, 0.4, a.x), 0.0, 1.0);
  // (its edges breathe: the thin parts come and go slowly, the body stays; one that comes or goes begins with its thick parts)
  float gone = 0.05 + 0.05 * sin(uTime * 0.05 + vShow.z * 40.0) + 0.45 * (1.0 - vShow.x);
  float cover = clamp((a.x - gone) / (1.0 - gone), 0.0, 1.0) * vShow.x;
  if (cover < 0.004) discard;
  vec2 b = texture2D(tB, vUv).rg, e = texture2D(tC, vUv).rg;
  a *= a; b *= b; e *= e;          // (kept as square roots)
  vec3 dir = normalize(vDir);
  float mu = max(dot(dir, uSun), 0.0), over = a.y * 1.2, right = b.x * 1.2, left = b.y * 1.2, front = e.x, back = e.y * (1.1 + 1.9 * torn);      // (a rim is not lit alike all round, or it reads as a drawn line)
  float sun = vW.x * mix(left, right, vSide.x) + vW.y * mix(0.15 * front, over, vSide.y) + vW.z * mix(front, back, vSide.z);
  // (the brightness round the sun: the droplets throw light on ahead, most where the cloud is thin)
  float f = mu * mu * mu * mu; f *= f;
  sun *= foot * (1.0 + 0.25 * f * (1.0 - a.x));
  float side = foot * (right + left + front) * 0.3333;
  vec3 c = T_cSun * mix(vec3(1.0), vec3(1.0, 0.947, 0.787), uAmber * T_fxB.x) * sun + T_cOver * over + T_cSide * side + T_cBase;
  c = pow(1.0 - exp(-1.15 * c), vec3(0.4545));
  c = cloudArt(c, a.x, mu);
  // (the air between: a far cloud takes the sky's own colour round it, and its foot more than its head)
  // (and a near one a sixth of it, more with the sun behind: its shaded face stood grey and cut out before a bright sky)
  float air = 0.16 + 0.16 * vW.z / (0.2 + vW.z);
  c = mix(c, skyTone(dir, uSun, uAmber), max(air, vShow.y * (1.0 - 0.25 * vShow.w)));
  gl_FragColor = vec4(c * cover, cover);
}`;

// kinds of cloud, how many, how wide (m) and how high for its width, in how wide a box they go round, from where to where they are seen (km)
const FIELD = [
  { of: 'bank', n: 16, wide: [4500, 9000], high: 0.25, box: 60000, near: 10, far: 29, base: [1200, 1500] },
  { of: 'tower', n: 12, wide: [2200, 4000], high: 1, box: 36000, near: 5, far: 17.5, base: [1000, 1150], sink: 0.12 },
  { of: 'heap', n: 34, wide: [1000, 2600], high: 0.5, box: 26000, near: 2.5, far: 12.5, base: [1050, 1200] },
  { of: 'flat', n: 24, wide: [800, 1900], high: 0.5, box: 18000, near: 2, far: 8.5, base: [1100, 1250] },
  { of: 'under', n: 7, wide: [700, 1300], high: 0.5, box: 6400, near: 0, far: 2.9, base: [1100, 1250] },
];

export function createRealClouds(scene, { phone = false } = {}) {
  let seed = 90210;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
  const list = [];
  for (const k of FIELD) {
    const n = phone ? Math.ceil(k.n * 0.6) : k.n, some = [];
    for (let i = 0; i < n; i++) {
      // (apart from one another, but in company: of a few places the one furthest from the last ones that is not alone)
      let best = null, bs = -1e9;
      for (let t = 0; t < 12; t++) {
        const x = rnd(), z = rnd();
        let nd = 1;
        for (const o of some) { let dx = Math.abs(o.x - x), dz = Math.abs(o.z - z); dx = Math.min(dx, 1 - dx); dz = Math.min(dz, 1 - dz); nd = Math.min(nd, Math.sqrt(dx * dx + dz * dz)); }
        const s = Math.min(nd, 0.8 / Math.sqrt(n)) + 0.12 * Math.sin(x * 12.6 + k.n) * Math.sin(z * 12.6 + 1.7 * k.n);
        if (s > bs) { bs = s; best = { x, z }; }
      }
      const w = k.wide[0] + (k.wide[1] - k.wide[0]) * rnd() ** 1.6;
      some.push(best);
      list.push({ k, x: best.x * k.box, z: best.z * k.box, w, h: w * k.high, base: k.base[0] + (k.base[1] - k.base[0]) * rnd() - w * k.high * (k.sink || 0.06), cell: `${k.of}${i % 4}`, turn: rnd() < 0.5 ? -1 : 1, own: (i + 0.5) / n });
    }
  }
  const N = list.length, place = new Float32Array(N * 4), size = new Float32Array(N * 4), cell = new Float32Array(N * 4);
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = [place, size, cell].map((v, i) => { const at = new THREE.InstancedBufferAttribute(v, 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute(['aPlace', 'aSize', 'aCell'][i], at); return at; });
  g.instanceCount = N;
  const none = { value: null };
  const U = { tA: { value: null }, tB: { value: null }, tC: { value: null }, uSun: { value: sunDirection() }, uTime: { value: 0 }, uGround: { value: 0 }, uAmount: { value: 0.7 }, uWind: { value: new THREE.Vector2(5.5, 1.8) }, uAmber: { value: 0.35 }, uTone: TONES };
  const mat = new THREE.ShaderMaterial({ name: 'real clouds', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, transparent: true, premultipliedAlpha: true, depthWrite: false, fog: false, toneMapped: false, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = 'real clouds';
  mesh.frustumCulled = false;
  mesh.renderOrder = -100;                    // (the first of the see-through things: right over the sky)
  mesh.visible = false;
  mesh.userData.noOcc = true;
  haze.inAside(mesh, true);                   // (the cars' paint and the water mirror them: a few sheets)
  scene.add(mesh);

  const far = new Float32Array(N), order = Array.from({ length: N }, (_, i) => i);
  let cells = null, looked = -1, ground = NaN, on = true;
  // far to near, looked at twice a second: they change places seldom
  function sort(c, t) {
    for (let i = 0; i < N; i++) {
      const o = list[i], B = o.k.box;
      let dx = (o.x + U.uWind.value.x * t - c.x) / B + 0.5, dz = (o.z + U.uWind.value.y * t - c.z) / B + 0.5;
      dx = (dx - Math.floor(dx) - 0.5) * B; dz = (dz - Math.floor(dz) - 0.5) * B;
      far[i] = dx * dx + dz * dz;
    }
    let moved = false;
    for (let i = 1; i < N; i++) {
      const v = order[i], k = far[v];
      let j = i - 1;
      while (j >= 0 && far[order[j]] < k) { order[j + 1] = order[j]; j--; moved = true; }
      order[j + 1] = v;
    }
    return moved;
  }
  function write() {
    for (let j = 0; j < N; j++) {
      const o = list[order[j]], q = j * 4, c = cells.cells[o.cell], S = cells.size;
      place[q] = o.x; place[q + 1] = o.z; place[q + 2] = o.base; place[q + 3] = o.k.box;
      size[q] = o.w; size[q + 1] = o.h; size[q + 2] = o.own; size[q + 3] = Math.round(o.k.near * 10) + o.k.far / 100;
      cell[q] = c[0] / S; cell[q + 1] = c[1] / S; cell[q + 2] = o.turn * c[2] / S; cell[q + 3] = c[3] / S;
    }
    for (const at of A) at.needsUpdate = true;
  }
  return {
    mesh, uniforms: U, count: N,
    get amount() { return U.uAmount.value; }, set amount(v) { U.uAmount.value = v; },
    // (the pictures are in: info says where each cloud stands in them)
    ready(info) { cells = info; sort({ x: 0, z: 0 }, 0); write(); },
    show(v) { on = v; },
    update(camera, elapsed, world) {
      mesh.visible = !!cells && on && U.uAmount.value > 0.01;
      if (!mesh.visible) return;
      const c = camera.position, t = elapsed % 40000;
      if (!Number.isFinite(ground) && world?.ready?.(c.x, c.z)) { ground = world.heightAt(c.x, c.z); if (Number.isFinite(ground)) U.uGround.value = ground; }
      U.uTime.value = t;
      if (Math.abs(t - looked) > 0.5) { looked = t; if (sort(c, t)) write(); }
    },
  };
}
