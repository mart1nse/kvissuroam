// The picture of the woods' shadows round Rapla's two tracks (src/world/treeshade.js says what it is for). Every tree's
// flat sheet (the one the sun's shadow pass casts from, src/world/scenery.js) is drawn once, broadside to the sun and
// looked at along the sun's way, into one channel of 2048 pixels over 512 m (a phone's 1024: 1.4 MB on its card). Made
// in the work queue when the map squares round the tracks are in, behind the loading bar or GETTING READY; made
// again only when the sun is moved (SUN HEIGHT) or a square with trees of it comes that was not there before.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { realTreeKit } from '../scenery.js';
import { clearFill } from '../impostor.js';
import { TREE_SHADE } from '../treeshade.js';

const STRENGTH = 0.94;                               // (as dark as the sun's own shadow: the leaves let a little through)
const BLACK = new THREE.Color(0, 0, 0);

// mid, size (m): the picture's middle and width; reach: how far round the middle trees are asked for. Another lap in a wood gives its own
export function createClearShade(renderer, world, { phone = false, sunOffset, cast = true, mid: MID = [55, -20], size: SIZE = 512, reach: REACH = SIZE * 0.66 } = {}) {
  TREE_SHADE.cast.value = cast ? 1 : 0;
  let rt = null, made = '', asked = false, mat = null, base = 0;
  const sun = new THREE.Vector3();
  // the trees as one list a species: [x, y, z, height, width] a tree
  const gather = (species) => {
    const out = {};
    world.treesNear(MID[0], MID[1], REACH, (s, i) => {
      const k = s.treeKind?.[i];
      if (!species[k]?.far) return;
      const r = s.trees;
      (out[k] ||= []).push(r[i * 6], r[i * 6 + 1] - 0.15, r[i * 6 + 2], r[i * 6 + 3], r[i * 6 + 4]);
    });
    return out;
  };
  // which trees there are now and where the sun stands: a new picture when that changes
  const count = () => {
    let n = 0;
    world.treesNear(MID[0], MID[1], REACH, (s) => { if (s.treeKind) n++; });
    return `${n}:${sunOffset.x | 0}:${sunOffset.y | 0}`;
  };
  function* make() {
    const species = realTreeKit()?.species, key = count();
    if (!species) { asked = false; made = key; return; }
    yield 'frame';
    const lists = gather(species);
    sun.copy(sunOffset).normalize();
    const kx = sun.x / sun.y, kz = sun.z / sun.y, yaw = Math.atan2(sun.x, sun.z);
    base = world.heightAt(MID[0], MID[1]);
    const px = phone ? 1024 : 2048;
    if (!rt) {
      rt = new THREE.WebGLRenderTarget(px, px, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: phone ? 2 : 4 });
      rt.texture.name = 'tree shadows round the tracks';
    }
    // (a sheet's corners: turned to the sun, set down at its tree, moved along the sun's way onto the picture's plane)
    mat ||= new THREE.ShaderMaterial({
      uniforms: { map: { value: null }, uAt: { value: new THREE.Vector4() }, uSun: { value: new THREE.Vector3() }, uTurn: { value: new THREE.Vector2() } },
      vertexShader: `attribute vec3 iAt; attribute vec2 iBig; uniform vec4 uAt; uniform vec3 uSun; uniform vec2 uTurn; varying vec2 vU;
        void main() {
          vec3 p = position * vec3(iBig.y, iBig.x, iBig.y);
          p.xz = vec2(p.x * uTurn.y + p.z * uTurn.x, p.z * uTurn.y - p.x * uTurn.x);
          p += iAt;
          vec2 q = (p.xz - uSun.xy * (p.y - uSun.z) - uAt.xy) * uAt.z;
          vU = uv;
          gl_Position = vec4(q * 2.0 - 1.0, 0.0, 1.0);
        }`,
      // (the sheet's cover: 0 the air, half and more the leaves; src/world/realtrees.js snapshot)
      fragmentShader: `uniform sampler2D map; varying vec2 vU; void main() { gl_FragColor = vec4(vec3(smoothstep(0.08, 0.4, texture2D(map, vU).a)), 1.0); }`,
      side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    });
    const U = mat.uniforms;
    U.uAt.value.set(MID[0] - SIZE / 2, MID[1] - SIZE / 2, 1 / SIZE, 0);
    U.uSun.value.set(kx, kz, base);
    U.uTurn.value.set(Math.sin(yaw), Math.cos(yaw));
    const scene = new THREE.Scene(), cam = new THREE.Camera(), mesh = new THREE.Mesh(new THREE.BufferGeometry(), mat);
    mesh.frustumCulled = false; scene.add(mesh);
    let first = true;
    for (const k in lists) {
      yield 'frame';
      const l = lists[k], n = l.length / 5, far = species[k].far, g = new THREE.InstancedBufferGeometry();
      const at = new Float32Array(n * 3), big = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) { at[i * 3] = l[i * 5]; at[i * 3 + 1] = l[i * 5 + 1]; at[i * 3 + 2] = l[i * 5 + 2]; big[i * 2] = l[i * 5 + 3]; big[i * 2 + 1] = l[i * 5 + 4]; }
      g.index = far.index; g.setAttribute('position', far.attributes.position); g.setAttribute('uv', far.attributes.uv);
      g.setAttribute('iAt', new THREE.InstancedBufferAttribute(at, 3)); g.setAttribute('iBig', new THREE.InstancedBufferAttribute(big, 2));
      g.instanceCount = n;
      mesh.geometry = g; U.map.value = species[k].farMat.map;
      const was = renderer.getRenderTarget(), auto = renderer.autoClear;
      renderer.autoClear = false;
      renderer.setRenderTarget(rt);
      if (first) clearFill(renderer, BLACK);
      first = false;
      renderer.render(scene, cam);
      renderer.setRenderTarget(was);
      renderer.autoClear = auto;
      // (its own lists alone: the sheet's corners are the tree's, still drawn from)
      g.deleteAttribute('position'); g.deleteAttribute('uv'); g.index = null; g.dispose();
    }
    TREE_SHADE.tex.value = rt.texture;
    TREE_SHADE.at.value.set(MID[0] - SIZE / 2, MID[1] - SIZE / 2, 1 / SIZE, STRENGTH);
    TREE_SHADE.sun.value.set(kx, kz, base, TREE_SHADE.sun.value.w);
    made = key; asked = false;
  }
  let next = 0;
  return {
    texture: () => rt?.texture || null,
    update(car) {
      if (asked) return;
      const now = performance.now();
      if (now < next) return;
      next = now + 1500;
      if (Math.abs(car.x - MID[0]) > 600 || Math.abs(car.z - MID[1]) > 600 || count() === made) return;
      asked = true;
      jobs.add(make, 'the woods\' shadows round the tracks');
    },
  };
}
