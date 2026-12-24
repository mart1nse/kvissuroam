// The picture of the woods' shadows round Rapla's two tracks and, since 23 Dec 2026, round Ahvenisto's lap
// (src/world/treeshade.js says what it is for). Every tree's flat sheet (the one the sun's shadow pass casts from,
// src/world/scenery.js) is drawn once, broadside to the sun and looked at along the sun's way, into one channel of
// 2048 pixels over the clearing (a phone's 1024 at Rapla: 1.4 MB on its card). Made in the work queue as the map squares
// round the lap come in, behind the loading bar or GETTING READY where they all do: a square's trees are drawn once over
// what is there (the darker stays), so a square that comes later adds its own and one the car leaves keeps its shade.
// All is drawn again only when the sun is moved (SUN HEIGHT).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { realTreeKit } from '../scenery.js';
import { clearFill } from '../impostor.js';
import { TREE_SHADE } from '../treeshade.js';

const STRENGTH = 0.94;                               // (as dark as the sun's own shadow: the leaves let a little through)
const BLACK = new THREE.Color(0, 0, 0);

// mid, size (m): the picture's middle and width; px: its pixels. Another lap in a wood gives its own
export function createClearShade(renderer, world, { phone = false, sunOffset, cast = true, mid: MID = [55, -20], size: SIZE = 512, px: PX = phone ? 1024 : 2048, name = 'tree shadows round the tracks' } = {}) {
  TREE_SHADE.cast.value = cast ? 1 : 0;
  const HALF = SIZE / 2, EDGE = HALF + 90;            // (a tree this far past the picture's edge still throws its shade into it)
  const sun = new THREE.Vector3(), drawn = new Set(), fresh = [];
  let rt = null, stood = '', asked = false, mat = null, base = 0;
  // the squares whose trees stand and are not in the picture yet, into `fresh`; true while there is one
  const look = () => {
    fresh.length = 0;
    for (const [k, s] of world.sectors) {
      if (!s.treeKind || drawn.has(k) || s.x0 > MID[0] + EDGE || s.x0 + SQUARE < MID[0] - EDGE || s.z0 > MID[1] + EDGE || s.z0 + SQUARE < MID[1] - EDGE) continue;
      fresh.push(k);
    }
    return fresh.length > 0;
  };
  const SQUARE = world.meta.sector.size;
  const sunNow = () => `${sunOffset.x | 0}:${sunOffset.y | 0}`;
  function* make() {
    yield 'frame';
    const species = realTreeKit()?.species, moved = sunNow() !== stood;
    if (moved) drawn.clear();
    if (!species || !look()) { asked = false; return; }
    if (moved) {
      stood = sunNow();
      sun.copy(sunOffset).normalize();
      base = world.heightAt(MID[0], MID[1]);
    }
    // the trees of those squares as one list a species: [x, y, z, height, width] a tree
    const lists = {};
    for (const key of fresh) {
      drawn.add(key);
      take(world.sectors.get(key), species, lists, MID, EDGE);
      if (jobs.late()) yield;
    }
    const kx = sun.x / sun.y, kz = sun.z / sun.y, yaw = Math.atan2(sun.x, sun.z);
    if (!rt) {
      rt = new THREE.WebGLRenderTarget(PX, PX, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: phone ? 2 : 4 });
      rt.texture.name = name;
    }
    mat ||= sheets();
    const scene = new THREE.Scene(), made = [];
    for (const k in lists) {
      const l = lists[k], n = l.length / 5, far = species[k].far, g = new THREE.InstancedBufferGeometry();
      const at = new Float32Array(n * 3), big = new Float32Array(n * 2);
      for (let i = 0; i < n; i++) { at[i * 3] = l[i * 5]; at[i * 3 + 1] = l[i * 5 + 1]; at[i * 3 + 2] = l[i * 5 + 2]; big[i * 2] = l[i * 5 + 3]; big[i * 2 + 1] = l[i * 5 + 4]; }
      g.index = far.index; g.setAttribute('position', far.attributes.position); g.setAttribute('uv', far.attributes.uv);
      g.setAttribute('iAt', new THREE.InstancedBufferAttribute(at, 3)); g.setAttribute('iBig', new THREE.InstancedBufferAttribute(big, 2));
      g.instanceCount = n;
      const m = mat.clone(), U = m.uniforms;                       // (a picture each, the one program)
      U.map.value = species[k].farMat.map; U.uRed.value = species[k].sides ? 1 : 0;
      U.uAt.value.set(MID[0] - HALF, MID[1] - HALF, 1 / SIZE, 0);
      U.uSun.value.set(kx, kz, base);
      U.uTurn.value.set(Math.sin(yaw), Math.cos(yaw));
      const mesh = new THREE.Mesh(g, m);
      mesh.frustumCulled = false; scene.add(mesh); made.push(mesh);
    }
    yield 'frame';
    if (made.length || moved) {                                    // (one drawing for all of it, so no frame sees half a wood)
      const was = renderer.getRenderTarget(), auto = renderer.autoClear;
      renderer.autoClear = false;
      renderer.setRenderTarget(rt);
      if (moved) clearFill(renderer, BLACK);
      renderer.render(scene, new THREE.Camera());
      renderer.setRenderTarget(was);
      renderer.autoClear = auto;
    }
    for (const { geometry: g, material } of made) {
      // (its own lists alone: the sheet's corners are the tree's, still drawn from)
      g.deleteAttribute('position'); g.deleteAttribute('uv'); g.index = null; g.dispose(); material.dispose();
    }
    TREE_SHADE.tex.value = rt.texture;
    TREE_SHADE.at.value.set(MID[0] - HALF, MID[1] - HALF, 1 / SIZE, STRENGTH);
    TREE_SHADE.sun.value.set(kx, kz, base, TREE_SHADE.sun.value.w);
    asked = false;
  }
  let next = 0;
  return {
    texture: () => rt?.texture || null,
    update(car) {
      if (asked) return;
      const now = performance.now();
      if (now < next) return;
      next = now + 1500;
      if (Math.abs(car.x - MID[0]) > HALF + 350 || Math.abs(car.z - MID[1]) > HALF + 350 || !(look() || sunNow() !== stood)) return;
      asked = true;
      jobs.add(make, 'the woods\' shadows round the tracks');
    },
  };
}
// a map square's trees within `edge` of the middle (a plain function: a generator's own loop runs slow)
function take(s, species, lists, mid, edge) {
  if (!s?.treeKind || !s.trees) return;
  const r = s.trees, kind = s.treeKind, x0 = mid[0] - edge, x1 = mid[0] + edge, z0 = mid[1] - edge, z1 = mid[1] + edge;
  for (let i = 0, n = r.length / 6; i < n; i++) {
    const x = r[i * 6], z = r[i * 6 + 2], k = kind[i];
    if (x < x0 || x > x1 || z < z0 || z > z1 || !species[k]?.far) continue;
    (lists[k] ||= []).push(x, r[i * 6 + 1] - 0.15, z, r[i * 6 + 3], r[i * 6 + 4]);
  }
}
// (a sheet's corners: turned to the sun, set down at its tree, moved along the sun's way onto the picture's plane)
const sheets = () => new THREE.ShaderMaterial({
  uniforms: { map: { value: null }, uRed: { value: 0 }, uAt: { value: new THREE.Vector4() }, uSun: { value: new THREE.Vector3() }, uTurn: { value: new THREE.Vector2() } },
  vertexShader: `attribute vec3 iAt; attribute vec2 iBig; uniform vec4 uAt; uniform vec3 uSun; uniform vec2 uTurn; varying vec2 vU;
    void main() {
      vec3 p = position * vec3(iBig.y, iBig.x, iBig.y);
      p.xz = vec2(p.x * uTurn.y + p.z * uTurn.x, p.z * uTurn.y - p.x * uTurn.x);
      p += iAt;
      vec2 q = (p.xz - uSun.xy * (p.y - uSun.z) - uAt.xy) * uAt.z;
      vU = uv;
      gl_Position = vec4(q * 2.0 - 1.0, 0.0, 1.0);
    }`,
  // (the sheet's cover: 0 the air, half and more the leaves; src/world/realtrees.js snapshot; in red where the picture is only that, src/trees/shade.js)
  fragmentShader: `uniform sampler2D map; uniform float uRed; varying vec2 vU; void main() { vec4 t = texture2D(map, vU); gl_FragColor = vec4(vec3(uRed > 0.5 ? smoothstep(0.2, 0.6, t.r) : smoothstep(0.08, 0.4, t.a)), 1.0); }`,
  side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
});
