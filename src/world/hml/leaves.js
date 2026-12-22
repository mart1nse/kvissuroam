// Leaves lying on the lap's tarmac (Martin, 22 Dec 2026, the ten things for a more life-like circuit: "leaves falling under the
// birches, lying on the tarmac and thrown up behind the car"): along the road's edges where trees stand near, in drifts with
// clean road between, a few out in the lane. A leaf is a sheet folded along its midrib, its outline cut in the pixel; as a car
// goes by at speed those near its wheels are lifted in its wake, tumble and come down again, worked out by the graphics card
// from where the car is, how it points and how fast it goes, so nothing is worked out on the page and none is ever moved.
// One piece of copies a 50 m square, seen within 45 m (a phone 26, and a third of them). `?finLeaves=0` without.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';

export const LEAVES = !/[?&]finLeaves=0/.test(location.search);
const hash = (a, b) => { const s = Math.sin(a * 91.7 + b * 247.3) * 24634.6345; return s - Math.floor(s); };
const swell = (u, k) => { const i = Math.floor(u), f = u - i, w = f * f * (3 - 2 * f); return hash(i, k) * (1 - w) + hash(i + 1, k) * w; };
const TINTS = [0xc9a445, 0xb98b3f, 0x9c6a3c, 0x8a6a48, 0xd0b45e, 0x7d7a45, 0xa65a3a].map((h) => new THREE.Color(h));
const CAR = { value: new THREE.Vector4(1e6, 1e6, 0, 1) }, GO = { value: new THREE.Vector2() };     // (x, z, the way it goes; its speed, the clock)

function leafMaterial(reach) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
  m.onBeforeCompile = (s) => {
    s.uniforms.uCar = CAR; s.uniforms.uGo = GO;
    s.vertexShader = 'uniform vec4 uCar;\nuniform vec2 uGo;\nvarying vec2 vLeaf;\n' + s.vertexShader.replace('#include <begin_vertex>', /* glsl */ `#include <begin_vertex>
  vLeaf = position.xz;
  vec2 lo = instanceMatrix[3].xz, off = lo - uCar.xy;
  float seed = fract(lo.x * 7.31 + lo.y * 3.17), back = -dot(off, uCar.zw), wide = dot(off, vec2(-uCar.w, uCar.z));
  // (from 1 m behind the nose to 20 m behind the car, most right behind it; nothing under 25 km/h)
  float up = smoothstep(7.0, 24.0, uGo.x) * smoothstep(-1.0, 3.0, back) * smoothstep(20.0, 5.0, back) * exp(-wide * wide * 0.16) * (0.35 + 0.65 * seed);
  float ta = up * (uGo.y * (9.0 + 9.0 * seed) + seed * 40.0);
  transformed.yz = vec2(cos(ta) * transformed.y - sin(ta) * transformed.z, sin(ta) * transformed.y + cos(ta) * transformed.z);
  transformed *= 1.0 - smoothstep(${(reach * 0.72).toFixed(1)}, ${reach.toFixed(1)}, distance(lo, cameraPosition.xz));`)
      .replace('#include <project_vertex>', /* glsl */ `#include <project_vertex>
  mvPosition.xyz += (viewMatrix * vec4(-uCar.z * up * 1.4 + sign(wide) * -uCar.w * up * 0.7 + 0.25 * up * sin(uGo.y * 5.0 + seed * 30.0), up * (0.75 + 0.35 * sin(uGo.y * 4.0 + seed * 50.0)), -uCar.w * up * 1.4 + sign(wide) * uCar.z * up * 0.7, 0.0)).xyz;
  gl_Position = projectionMatrix * mvPosition;`);
    // (a birch's leaf: widest a third up, drawn to a point, its edge a little toothed, the midrib darker)
    s.fragmentShader = 'varying vec2 vLeaf;\n' + s.fragmentShader.replace('#include <color_fragment>', /* glsl */ `#include <color_fragment>
  {
    float y = vLeaf.y + 0.5, x = abs(vLeaf.x) * 2.0, blade = y < 0.16 ? 0.09 : pow(sin(3.14159 * pow((y - 0.16) / 0.84, 0.6)), 0.8) * (0.93 + 0.07 * sin(y * 70.0));
    if (x > blade) discard;
    diffuseColor.rgb *= (0.78 + 0.3 * smoothstep(0.0, 0.14, x)) * (0.86 + 0.24 * y);
  }`);
  };
  m.customProgramCacheKey = () => 'hml-leaves' + reach;
  return m;
}

// d: { P, HW, NORM, world, floor(x, z, i), phone }
export function* layLeaves(group, { P, HW, NORM, world, floor, phone }) {
  const N = P.length, cells = new Map(), reach = phone ? 26 : 45, SQ = 50, thick = phone ? 0.34 : 1;
  let total = 0;
  for (const side of [1, -1]) {
    let near = 0;
    for (let i = 0; i < N; i++) {
      const [nx, nz] = NORM[i], h = HW[i], ex = P[i][0] + side * nx * h, ez = P[i][1] + side * nz * h;
      if (i % 3 === 0) { near = 0; world.treesNear(ex + side * nx * 6, ez + side * nz * 6, 13, () => { near++; }); }
      const full = Math.min(1, near / 5) * Math.max(0, swell(i / 9, side + 3) * 1.5 - 0.42) + (near ? 0.03 : 0.012);
      const n = Math.floor(full * 27 * thick + hash(i, side)), tx = -nz, tz = nx;
      for (let k = 0; k < n; k++) {
        const r = hash(i * 1.3 + k, side * 2.2), t = (hash(k, i + side) - 0.5) * 2.4, o = side * (r < 0.1 ? h * (0.1 + 7 * r) : h + 0.9 - 2.9 * ((r - 0.1) / 0.9) ** 1.7);
        const x = P[i][0] + nx * o + tx * t, z = P[i][1] + nz * o + tz * t, key = Math.floor(x / SQ) * 4096 + Math.floor(z / SQ);
        let c = cells.get(key); if (!c) cells.set(key, (c = []));
        c.push([x, floor(x, z, i) + 0.018 + 0.02 * hash(z, k), z, hash(x, z)]); total++;
      }
      if (jobs.late()) yield;
    }
  }
  const geo = new THREE.BufferGeometry();                 // (two halves folded up from the midrib, tips a little up)
  geo.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0.16, -0.5, 0, 0, -0.5, 0.5, 0.16, -0.5, -0.5, 0.2, 0.5, 0, 0.06, 0.5, 0.5, 0.2, 0.5], 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute([0.35, 0.93, 0, 0, 1, 0, -0.35, 0.93, 0, 0.35, 0.93, 0, 0, 1, 0, -0.35, 0.93, 0], 3));
  geo.setIndex([0, 3, 1, 1, 3, 4, 1, 4, 2, 2, 4, 5]);
  const mat = leafMaterial(reach), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), sc = new THREE.Vector3(), col = new THREE.Color();
  for (const list of cells.values()) {
    const im = new THREE.InstancedMesh(geo, mat, list.length);
    list.forEach(([x, y, z, r], j) => {
      const s = 0.085 + 0.065 * hash(r, 3), tone = 0.85 + 0.65 * hash(r, 9);
      im.setMatrixAt(j, m.compose(p.set(x, y, z), q.setFromEuler(e.set((hash(r, 5) - 0.5) * 0.7, r * 40, (hash(r, 6) - 0.5) * 0.7)), sc.set(s * 0.72, s * 0.8, s)));
      im.setColorAt(j, col.copy(TINTS[Math.floor(hash(r, 7) * 6.99)]).multiplyScalar(tone));
    });
    im.instanceColor.userData = { pastel: true };
    im.name = 'ahvenisto leaves'; im.matrixAutoUpdate = false; im.castShadow = false; im.receiveShadow = true;
    im.computeBoundingSphere(); im.userData.within = reach; haze.inAside(im, false);
    yield; group.add(im);
  }
  return total;
}
// once a frame: where the car is, which way it goes and how fast
export function leafTick(car, now) {
  const f = (car.vx || 0) < 0 ? -1 : 1, c = CAR.value;
  c.x = car.x; c.y = car.z; c.z = Math.sin(car.yaw) * f; c.w = -Math.cos(car.yaw) * f; GO.value.x = Math.abs(car.vx || 0); GO.value.y = (now / 1000) % 3600;
}
