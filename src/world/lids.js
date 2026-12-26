// A street's iron lids and drain grates (Martin, 26 Dec 2026, of the steam that rises out of them: "i especially like 5 (if we have info on the drains
// and street sewage top caps opoenings etc)"): modelled in Blender for Helsinki Thunder (tools/hel/thunder/blender/marks.py), one packed picture of them all with
// their relief. The Thunder circuit lays them merged (src/world/hel/thundermarks.js); here they lie near the car wherever a town's list has one.
//
//   marksPictures(phone), marksMaterial(pictures), rect(tile)    the picture, its material, a tile's place in it
//   createLids(scene, { irons, jobs, tiles, phone })             irons(x, z, r, put) hands over put(x, y, z, drain) for what lies within r metres, its heights
//                                                                already asked (src/world/steamplaces.js); .update(camera, world, turn) once a frame
//
// One piece of copies of one flat square, filled again each 12 m driven: some 150 of them, nothing a frame. Only for the eye: no wheel feels them.
import * as THREE from 'three';
import { ktx2Ready } from '../ktx2.js';
import { haze } from '../still.js';
import { dipsAdd, dipsClear, dipsPut } from './setts.js';
import MARKS from './hel/thunder-marks.json';

const DIR = `${import.meta.env.BASE_URL}data/hel/bake/thunder-marks`, W = 2048, H = 1024, EDGE = 3;                  // (the picture; px kept clear round a tile)
// (on a circuit's page with its town round it both lay them: one picture for both)
let asked = null;
export function marksPictures(phone) {
  const k = ktx2Ready();
  if (!k || /[?&]ktx2=0/.test(location.search)) return Promise.resolve(null);      // (no plain picture beside them: a page without packed ones goes without)
  return (asked ||= Promise.all([k.loadAsync(`${DIR}${phone ? '-s' : ''}.ktx2`), phone ? null : k.loadAsync(`${DIR}-n.ktx2`)]).then(([map, relief]) => {
    map.name = 'thunder marks'; map.anisotropy = phone ? 4 : 8;
    if (relief) { relief.name = 'thunder marks relief'; relief.anisotropy = 4; }
    return { map, relief };
  }));
}

// (relief: across and up in red and green, blue how rough, alpha how much bare metal)
const RELIEF = [
  ['#include <roughnessmap_fragment>', 'vec4 mk = texture2D( normalMap, vNormalMapUv );\n  float roughnessFactor = roughness * mk.b;'],
  ['#include <metalnessmap_fragment>', 'float metalnessFactor = metalness * mk.a;'],
  ['#include <normal_fragment_maps>', 'vec3 mapN = vec3( ( mk.xy * 2.0 - 1.0 ) * normalScale, 0.0 );\n  mapN.z = sqrt( max( 0.04, 1.0 - dot( mapN.xy, mapN.xy ) ) );\n  normal = normalize( tbn * mapN );'],
];
function reliefHook(shader, r) {
  THREE.MeshStandardMaterial.prototype.onBeforeCompile?.call(this, shader, r);
  for (const [a, b] of RELIEF) { if (!shader.fragmentShader.includes(a)) console.warn('thunder marks: no', a); shader.fragmentShader = shader.fragmentShader.replace(a, b); }
}
export function marksMaterial({ map, relief }) {
  const o = { map, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 };
  const m = relief ? new THREE.MeshStandardMaterial({ ...o, normalMap: relief, roughness: 1, metalness: 1 }) : new THREE.MeshLambertMaterial(o);
  if (relief) { m.onBeforeCompile = reliefHook; m.customProgramCacheKey = () => 'thunder marks'; }
  m.userData.notCar = true; m.userData.shared = true; m.userData.pastel = true;
  return m;
}
// a tile's place in the picture (v up from its foot)
export const rect = (name) => { const [x, y, w, h, mw, mh] = MARKS[name]; return { u0: (x + EDGE - 1) / W, u1: (x + w - EDGE + 1) / W, v0: 1 - (y + h - EDGE + 1) / H, v1: 1 - (y + EDGE - 1) / H, mw, mh }; };

// tiles: which covers and which grates this town has (one of Helsinki's has the city's name cast in it)
const HELSINKI = [['lida', 'lidb', 'lidc', 'lidb'], ['grate', 'grate', 'grater']];
export function createLids(scene, { irons, jobs, tiles = HELSINKI, phone = false, many = phone ? 48 : 160 }) {
  const g = new THREE.InstancedBufferGeometry(), attr = (n, w, List, norm) => { const b = new THREE.InstancedBufferAttribute(new List(many * w), w, norm).setUsage(THREE.DynamicDrawUsage); g.setAttribute(n, b); return b; };
  g.setAttribute('position', new THREE.Float32BufferAttribute([-0.5, 0, -0.5, 0.5, 0, -0.5, 0.5, 0, 0.5, -0.5, 0, 0.5], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 1, 1, 1, 1, 0, 0, 0], 2));
  g.setIndex([0, 2, 1, 0, 3, 2]);
  // (its middle and how wide it is; how it is turned and the ground's slope; its place in the picture; its shade)
  const at = attr('aAt', 4, Float32Array), way = attr('aWay', 4, Float32Array), tile = attr('aTile', 4, Float32Array), shade = attr('color', 4, Uint8Array, true), all = [at, way, tile, shade];
  g.instanceCount = 0;
  const T = tiles.map((l) => l.map(rect)), R = phone ? 34 : 62;
  let mesh = null, fx = Infinity, fz = Infinity, seen = -1, n = 0, w = null, filling = false;
  jobs.add(function* () {
    let got;
    marksPictures(phone).then((t) => { got = t; }, () => { got = null; });
    while (got === undefined) yield 'wait';
    if (!got) return;
    yield 'frame';
    jobs.upload(got.map); yield 'frame';
    if (got.relief) { jobs.upload(got.relief); yield 'frame'; }
    const mat = marksMaterial(got), first = mat.onBeforeCompile, key = got.relief ? 'town lids' : 'town lids, plain';
    mat.onBeforeCompile = function (s, r) {
      first.call(this, s, r);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aAt, aWay, aTile;')
        .replace('#include <uv_vertex>', `#include <uv_vertex>\nvMapUv = aTile.xy + uv * aTile.zw;${got.relief ? '\nvNormalMapUv = vMapUv;' : ''}`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(vec3(-aWay.z, 1.0, -aWay.w));')
        .replace('#include <begin_vertex>', `vec3 transformed = vec3(position.x * aWay.x - position.z * aWay.y, 0.0, position.x * aWay.y + position.z * aWay.x) * aAt.w;
        transformed.y = dot(transformed.xz, aWay.zw) + 0.012;
        transformed += aAt.xyz;`);
    };
    mat.customProgramCacheKey = () => key;
    mesh = new THREE.Mesh(g, mat);
    mesh.name = 'lids and grates'; mesh.frustumCulled = false; mesh.renderOrder = 1.2; mesh.receiveShadow = true;
    haze.inAside(mesh, false);
    scene.add(mesh);
  }, 'lids and grates');
  // a grate lies along the kerb it stands by: the way in which the ground steps up beside it
  function edge(x, y, z, own) {
    let up = 0.05, way = -1;
    for (let k = 0; k < 16; k++) { const a = k * 0.3927, h = w.heightAt(x + Math.cos(a) * 0.62, z + Math.sin(a) * 0.62) - y; if (h > up + 0.004 && h < 0.3) { up = h; way = a; } }
    if (way < 0) return own * 6.283;
    let last = way;
    for (let k = 1; k < 9; k++) { const a = way + k * 0.3927; if (w.heightAt(x + Math.cos(a) * 0.62, z + Math.sin(a) * 0.62) - y < up * 0.7) break; last = a; }
    return (way + last) / 2;      // (the middle of the stretch that lies higher)
  }
  const put = (x, y, z, drain) => {
    if (n >= many) return;
    const a = Math.sin(x * 91.7 + z * 47.3) * 43758.5453, own = a - Math.floor(a), l = T[drain ? 1 : 0], t = l[Math.floor(own * 7.3 * l.length) % l.length], d = drain ? edge(x, y, z, own) : own * 6.283, k = 185 + 70 * ((own * 13.7) % 1);
    at.setXYZW(n, x, y, z, t.mw * (drain ? 0.72 : 0.78));
    way.setXYZW(n, Math.cos(d), Math.sin(d), (w.heightAt(x + 0.3, z) - w.heightAt(x - 0.3, z)) / 0.6, (w.heightAt(x, z + 0.3) - w.heightAt(x, z - 0.3)) / 0.6);
    tile.setXYZW(n, t.u0, t.v0, t.u1 - t.u0, t.v1 - t.v0);
    const o = n * 4, C = shade.array; C[o] = C[o + 1] = C[o + 2] = k; C[o + 3] = 255;
    n++;
  };
  const near = [], note = (x, y, z, drain) => { near.push(x, y, z, drain ? 1 : 0); };
  function* lay() {
    near.length = 0; n = 0;
    irons(fx, fz, R, note);
    for (let i = 0; i < near.length; i += 4) { if (jobs.late()) yield; put(near[i], near[i + 1], near[i + 2], near[i + 3] > 0); }
    dipsClear();                         // (the stones round a cover have sunk a little: setts.js)
    for (let i = 0; i < near.length; i += 4) if (!near[i + 3]) dipsAdd(near[i], near[i + 2]);
    g.instanceCount = n;
    for (const b of all) b.needsUpdate = true;
    mesh.visible = n > 0;
    filling = false;
  }
  return {
    get shown() { return mesh ? g.instanceCount : -1; },
    // (turn: a figure that changes when a square's places came). Laid in the work queue: the lists on the card stay as they were until all of it is there
    update(camera, world, turn) {
      dipsPut(camera.position.x, camera.position.z);
      if (!mesh || filling || (turn === seen && (camera.position.x - fx) ** 2 + (camera.position.z - fz) ** 2 < 144)) return;
      seen = turn; fx = camera.position.x; fz = camera.position.z; w = world; filling = true;
      jobs.add(lay, 'lids near the car');
    },
  };
}
