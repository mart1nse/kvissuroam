// A rainbow (Martin, 25 Dec 2026, of Riga's AFTER RAIN: "Which natural elements would pop more with this after rain look?"): the low sun
// at one's back, the shower gone on ahead. It stands where it must: a ring 41 degrees wide round the point right across from the sun,
// red outside and violet inside, its lower half under the horizon, and a fainter second one outside it with its colours turned round.
// The sun that lights it is the page's own (src/world/sky.js), so whatever moves the sun moves it.
//
// One band of 2 x 97 points round the camera, its colours worked out from the angle: no picture. It is light added to the sky and the clouds at the picture's
// far end, so houses and trees stand before it. The look's `bow` RAINBOW; 0, as it is but there, draws nothing.
import * as THREE from 'three';
import { haze } from '../still.js';

const A0 = 37.5, A1 = 55, ROUND = 96;
export function createRainbow(scene, sun) {
  const pos = new Float32Array((ROUND + 1) * 2 * 3), at = new Float32Array((ROUND + 1) * 2 * 2), idx = [];
  for (let i = 0; i <= ROUND; i++) {
    const w = (i / ROUND) * Math.PI * 2;
    for (let j = 0; j < 2; j++) {
      const a = (j ? A1 : A0) * Math.PI / 180, o = i * 2 + j;
      pos.set([Math.sin(a) * Math.cos(w), Math.sin(a) * Math.sin(w), -Math.cos(a)], o * 3);
      at.set([j ? A1 : A0, w], o * 2);
    }
    if (i < ROUND) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('aAt', new THREE.BufferAttribute(at, 2)); geo.setIndex(idx);
  const U = { uK: { value: 0 } };
  const mat = new THREE.ShaderMaterial({ name: 'rainbow', uniforms: U, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() { vDir = mat3(modelMatrix) * position; gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * vDir * 100.0, 1.0); gl_Position.z = gl_Position.w * 0.99999; }`,
    fragmentShader: /* glsl */ `
      uniform float uK;
      uniform vec3 uFrom;
      varying vec3 vDir;
      float hump(float x, float at, float wide) { x = (x - at) / wide; return exp(-x * x); }
      // (red where x is 0, violet at 1, white where the colours lie over one another inside it)
      vec3 bands(float x) { return vec3(hump(x, 0.10, 0.20) + 0.30 * hump(x, 0.98, 0.14), 0.92 * hump(x, 0.42, 0.21), 1.05 * hump(x, 0.76, 0.20)); }
      void main() {
        vec3 d = normalize(vDir);
        float a = degrees(acos(clamp(dot(d, uFrom), -1.0, 1.0)));
        vec3 c = bands((42.6 - a) / 2.6) + 0.10 * smoothstep(37.5, 40.4, a) * (1.0 - smoothstep(40.4, 41.6, a)) + 0.26 * bands((a - 50.2) / 3.6);
        // (fuller towards its feet, where the shower is thick; the clouds' own thick and thin along it)
        float k = (0.72 + 0.28 * (1.0 - smoothstep(0.02, 0.42, d.y))) * (0.86 + 0.14 * sin(d.x * 9.0 + d.y * 13.0)) * smoothstep(-0.02, 0.03, d.y);
        gl_FragColor = vec4(c * (k * uK * 0.30), 1.0);
      }` });
  U.uFrom = { value: new THREE.Vector3(0, 0, -1) }; mat.uniforms = U;
  const mesh = new THREE.Mesh(geo, mat), Z = new THREE.Vector3(0, 0, -1);
  mesh.name = 'rainbow'; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 1; mesh.visible = false;
  haze.inAside(mesh, false);
  scene.add(mesh);
  return {
    get k() { return U.uK.value; }, set k(v) { U.uK.value = Math.max(0, v); },
    // once a frame: turned to where the sun is not
    update() {
      mesh.visible = U.uK.value > 0.01;
      if (!mesh.visible) return;
      U.uFrom.value.copy(sun).negate().normalize();
      mesh.quaternion.setFromUnitVectors(Z, U.uFrom.value);
      mesh.updateMatrix(); mesh.matrixWorld.copy(mesh.matrix);
    },
  };
}
