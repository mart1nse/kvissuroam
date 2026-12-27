// A street's iron covers and drains, laid on the ground where they are in life (Martin, 26 Dec 2026, of the steam that rises out of them:
// src/world/steam.js): round covers with their ring of studs, gratings with their slots. One piece of copies of one flat square near the car, one small painted
// picture for both, the wet street's own mirror under them (`keepWet`), so they shine as the stones do. Where they lie a city says:
// `irons(x, z, r, put)` hands over put(x, y, z, drain), its heights already asked. Only for the eye: nothing is met.
import * as THREE from 'three';
import { haze } from '../still.js';
import { keepWet } from './wettop.js';
import { dipsAdd, dipsClear, dipsPut } from './setts.js';

const P = 128;
function picture() {
  const cv = document.createElement('canvas'); cv.width = P * 2; cv.height = P;
  const c = cv.getContext('2d'), m = P / 2, disc = (r, col, x = m) => { c.fillStyle = col; c.beginPath(); c.arc(x, m, r, 0, Math.PI * 2); c.fill(); };
  // the cover: its frame, the joint round it, the lid with studs in rings and two lifting holes
  disc(61, '#4d4a4e'); disc(57, '#5e5b60'); disc(52, '#1d1c20'); disc(50, '#57545a');
  for (const [r, n] of [[42, 26], [32, 20], [22, 13], [11, 7]]) for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2 + r, x = m + Math.cos(a) * r, y = m + Math.sin(a) * r;
    c.fillStyle = '#2a292d'; c.fillRect(x - 2.6, y - 1.6, 6, 6); c.fillStyle = '#77747b'; c.fillRect(x - 3, y - 3, 5, 5);
  }
  disc(4, '#8a868d'); for (const x of [30, 98]) { c.fillStyle = '#121114'; c.fillRect(x - 4, m - 2, 8, 4); }
  // the grating: a square frame, slots between its bars, a rib across
  c.fillStyle = '#4a474b'; c.fillRect(P + 10, 10, 108, 108); c.fillStyle = '#646067'; c.fillRect(P + 13, 13, 102, 102); c.fillStyle = '#39373b'; c.fillRect(P + 18, 18, 92, 92);
  for (let i = 0; i < 9; i++) { c.fillStyle = '#0c0b0e'; c.fillRect(P + 21 + i * 10, 21, 6, 86); c.fillStyle = '#7b777e'; c.fillRect(P + 27 + i * 10, 21, 2, 86); }
  c.fillStyle = '#5b585e'; c.fillRect(P + 18, 60, 92, 7);
  return cv;
}

export function createIrons(scene, { irons, phone = false, many = phone ? 48 : 150 } = {}) {
  const g = new THREE.InstancedBufferGeometry(), h = 0.40;
  g.setAttribute('position', new THREE.Float32BufferAttribute([-h, 0, -h, h, 0, -h, h, 0, h, -h, 0, h], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 0.5, 0, 0.5, 1, 0, 1], 2));
  g.setIndex([0, 2, 1, 0, 3, 2]);
  const at = new THREE.InstancedBufferAttribute(new Float32Array(many * 4), 4).setUsage(THREE.DynamicDrawUsage), way = new THREE.InstancedBufferAttribute(new Float32Array(many * 4), 4).setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('aAt', at); g.setAttribute('aWay', way);      // (its middle and which of the two; how it is turned, the ground's slope)
  g.instanceCount = 0;
  const map = new THREE.CanvasTexture(picture());
  map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4;
  const mat = keepWet(new THREE.MeshLambertMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: phone ? -60 : -12 }));
  mat.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aAt, aWay;')
      .replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv.x += 0.5 * aAt.w;')
      .replace('#include <begin_vertex>', `vec3 transformed = vec3(position.x * aWay.x - position.z * aWay.y, 0.0, position.x * aWay.y + position.z * aWay.x);
        transformed.y = dot(transformed.xz, aWay.zw) + 0.034;      // (stones laid by hand, and the ground far off in larger triangles, stand up to 2 cm over the measured height: at 8 mm a square's covers lay under them)
        transformed += aAt.xyz;`);
  };
  mat.customProgramCacheKey = () => 'irons';
  const mesh = new THREE.Mesh(g, mat);
  mesh.name = 'irons'; mesh.frustumCulled = false; mesh.renderOrder = -2; mesh.receiveShadow = true;
  haze.inAside(mesh, false);
  scene.add(mesh);
  const R = phone ? 34 : 60;
  let fx = Infinity, fz = Infinity, seen = -1, n = 0, w = null;
  const put = (x, y, z, drain) => {
    if (n >= many) return;
    const a = Math.sin(x * 91.7 + z * 47.3) * 43758.5453, yaw = (a - Math.floor(a)) * 6.283, d = drain ? 0 : yaw;
    at.setXYZW(n, x, y, z, drain ? 1 : 0);
    way.setXYZW(n, Math.cos(d), Math.sin(d), (w.heightAt(x + 0.3, z) - w.heightAt(x - 0.3, z)) / 0.6, (w.heightAt(x, z + 0.3) - w.heightAt(x, z - 0.3)) / 0.6);
    n++;
    if (!drain) dipsAdd(x, z);           // (the stones round a cover have sunk a little: setts.js)
  };
  return {
    mesh,
    // (turn: a figure that changes when a square's places came)
    update(camera, world, turn) {
      dipsPut(camera.position.x, camera.position.z);
      if (turn === seen && (camera.position.x - fx) ** 2 + (camera.position.z - fz) ** 2 < 144) return;
      seen = turn; fx = camera.position.x; fz = camera.position.z; n = 0; w = world;
      dipsClear();
      irons(fx, fz, R, put);
      g.instanceCount = n; at.needsUpdate = way.needsUpdate = true;
      mesh.visible = n > 0;
    },
  };
}
