// The light in the halls one drives into, and the shine of their floors (27 Dec 2026; Martin: "would you be able to do a realism update to all the insides you are building
// or alreaedy built"). Blender's own renderer has worked out where the light of a hall's lamps, windows and doorways falls, round its corners and off its walls
// (tools/tartu/blender/lightmap.py), and it is one small picture a hall beside its shapes: <name>in.webp, a megapixel, a phone's `-s.webp` a quarter of that. So no lamp of
// three.js's, no shadow and no drawing more. In a strip of the same picture lies what each room looks like from the middle of its floor, looking up: a polished floor reads it
// there along the way the eye's ray leaves it, brought to the walls it stands between, the more the flatter it is seen. One read more, on such floors alone.
//
// And such a surface stands before whatever else is in its place, by the width of a finger: a doorway's sides and its lintel are in the house's outside and in its inside, both
// right, and the card took one or the other from pixel to pixel (Martin, 28 Dec 2026, coming out of the Old Prison by Häme Castle: "flickering here ... have seen some
// flickering in other insides too"). Only its depth is moved (NEARER), in every hall of every city, so no recipe has to know what another draws. Two surfaces of one file
// in one place are that file's own: tools/same-place.mjs finds both kinds, and mends the second.
//
// One program for every such surface of every hall in every city (a tile's picture, a grain's, or none: then a white dot), made ready behind the first loading bar (addKindProbe).
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { DATA } from '../city.js';
import { addKindProbe } from '../warmkinds.js';
import { cardOnlyPhoto } from './cardonly.js';
import { grainy } from './grain.js';
import { TILES, tiled } from './tiles.js';
import { artOf, ownOf } from './tln/bake.js';

const AS_IS = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, asked = new Map();
export function askHallLight(name, small) {
  let got = asked.get(name);
  if (got) return got;
  asked.set(name, (got = { map: undefined }));
  fetch(`${DATA}${name}${small ? '-s' : ''}.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${r.status}`)))).then((b) => createImageBitmap(b, AS_IS)).then((b) => { got.map = b; }, (e) => { got.map = null; console.warn(`${name}: its light could not be loaded (${e.message})`); });
  return got;
}

const white = () => { const t = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); t.colorSpace = THREE.SRGBColorSpace; t.userData.keepImage = true; t.needsUpdate = true; return t; };
let WHITE = null;

// (8 mm towards the eye, 4 at a metre, where the two files' corners are 5 mm apart at most: a constant added to the depth before it is divided, so a face stays flat)
export const NEARER = '#include <project_vertex>\n  gl_Position.z += projectionMatrix[3].z * 0.008 / max(2.0, -mvPosition.z);';

// a material of that kind. uShine: the room's place in the picture (x, y, how wide) and how polished; uRoom0, uRoom1: the room's box, where the floor and the ceiling are; uSeen: where it was seen from
function hallMat(kind, map, top, shine) {
  let m = new THREE.MeshBasicMaterial({ vertexColors: true });
  if (kind.startsWith('art ')) m.map = artOf(kind);                       // (a hall's own painted picture: tools/tln/blender/artkit.py)
  else if (ownOf(kind)) m.map = ownOf(kind);                             // (one a place has painted for itself: ermfront.js)
  else m = TILES[kind] ? tiled(m, kind) : kind === 'paint' ? m : grainy(m, kind);
  if (!m.map) m.map = WHITE ||= white();
  m.lightMap = map; m.lightMapIntensity = top * Math.PI;                  // (three.js divides by pi)
  const v = (a, n) => new (n === 3 ? THREE.Vector3 : THREE.Vector4)(...a), s = shine, U = {
    uShine: { value: s ? v([...s.cell, s.k], 4) : v([0, 0, 0, 0], 4) }, uRoom0: { value: v(s ? [s.box[0], s.y, s.box[1]] : [0, 0, 0], 3) }, uRoom1: { value: v(s ? [s.box[2], s.y1, s.box[3]] : [1, 1, 1], 3) },
    uSeen: { value: v(s ? [s.at[0], s.y + 0.25, s.at[1]] : [0, 0, 0], 3) } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying vec3 vAt, vWay;')
      .replace('#include <project_vertex>', `${NEARER}\n  vColor *= vColor;  // (kept as roots: halls.py)\n  vAt = position; vWay = position - (cameraPosition - modelMatrix[3].xyz) * mat3(modelMatrix);`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\n  varying vec3 vAt, vWay;\n  uniform vec4 uShine;\n  uniform vec3 uRoom0, uRoom1, uSeen;')
      .replace('#include <envmap_fragment>', `if (uShine.w > 0.0) {
        vec3 r = normalize(vWay); r.y = max(0.02, -r.y);
        vec3 a = (mix(uRoom0, uRoom1, step(0.0, r)) - vAt) / (abs(r) + 1e-4) * sign(r + 1e-6);         // (how far to each wall of the room, and to its ceiling)
        vec3 d = vAt + r * max(0.0, min(a.x, min(a.y, a.z))) - uSeen; d.y = max(d.y, 0.0); d /= abs(d.x) + d.y + abs(d.z);
        float away = 1.0 - r.y, f = 0.04 + 0.96 * away * away * away * away * away;
        outgoingLight += textureLod(lightMap, uShine.xy + uShine.z * (0.5 + 0.484375 * vec2(d.x + d.z, d.x - d.z)), 0.0).rgb * (lightMapIntensity * RECIPROCAL_PI) * f * uShine.w * min(1.0, 1.5 * sampledDiffuseColor.g + 0.25);
      }`);
  };
  m.customProgramCacheKey = () => 'hall light';
  m.userData.pastel = true;                                               // (softened where it was made)
  return m;
}

/** In a job: a hall's light, ready to be laid on its parts, or null. L: its plan's { top, shine }. */
export function* hallLight(name, L, small) {
  const got = askHallLight(name, small), t0 = performance.now();
  while (got.map === undefined && performance.now() - t0 < 60000) yield 'wait';
  asked.delete(name);
  if (!got.map) return null;
  const map = new THREE.Texture(got.map), mats = new Map();
  map.colorSpace = THREE.SRGBColorSpace; map.flipY = false; map.generateMipmaps = false; map.minFilter = map.magFilter = THREE.LinearFilter; map.channel = 1; map.userData.keepImage = true; map.needsUpdate = true;
  cardOnlyPhoto(map); yield 'frame'; yield* jobs.uploadSteps(map); yield;
  return {
    mat(part) { let m = mats.get(part); if (!m) { const [kind, i] = part.slice(4).split('~'); mats.set(part, (m = hallMat(kind, map, L.top, i === undefined ? null : L.shine[+i]))); } return m; },
    dispose() { for (const m of mats.values()) m.dispose(); mats.clear(); map.dispose(); map.image?.close?.(); },
  };
}

/** Its program, made ready with the scene's (a page with such a hall). */
export function hallLightProbe() {
  const g = new THREE.BufferGeometry(), f = (n, k) => new THREE.Float32BufferAttribute(new Float32Array(n * 3).fill(k), n), map = white();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3)); g.setAttribute('normal', f(3, 0.577)); g.setAttribute('color', f(3, 1)); g.setAttribute('uv', f(2, 0)); g.setAttribute('uv1', f(2, 0)); map.channel = 1;
  addKindProbe(new THREE.Mesh(g, hallMat('paint', map, 1, null)));
}
