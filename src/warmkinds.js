// The kinds of plain material the towns' places are made of, made ready behind the first loading bar (Martin, 17 Dec
// 2026: the Toomemägi lap with ?rich=1 had 10 short hitches over 25 ms where the plain look had 2, the extra ones in its
// first seconds as a house front's, a fence's or a sign's shader was first used, each made longer by the richer look's
// lines; then "yep i think lets do it"). three.js keeps one program for every KIND of material (plain or with a picture,
// colours on the corners or not, see-through, cut out, both sides, in copies...), and a place built along the lap that
// brings a kind nothing at the start had made the program there, out on the road. So one small probe of each kind seen
// round Tartu's and Tallinn's laps and centres (`tools/.fp-progs.cjs`'s KINDS list of 17 Dec, materials with a hook of
// their own left out: they are their places' own) is made ready with the scene's shaders (`shadersReady` in main.js).
// A kind the start already had costs nothing (the same program); the probes are never drawn and never let go, or
// three.js would let the programs go with them. `?warmkinds=0` without.
import * as THREE from 'three';
import { RICH_TOWN, RICH_TALLINN } from './city.js';
import { lawnFloorOn, fieldLitterOn } from './world/terrain.js';
import { thinFade, THIN_ON } from './world/thinfade.js';

// L: MeshLambertMaterial, B: MeshBasicMaterial; map: a picture, vc: colours on the corners (va: with their alpha),
// tr: see-through, at: cut out, s2: both sides, inst: copies (ic: with a colour each), rs: takes shadows, flat, nofog,
// notone: toneMapped false
const KINDS = [
  'L', 'L rs', 'L s2 rs', 'L tr s2', 'L tr s2 rs', 'L inst', 'L inst rs', 'L inst ic s2',
  'L map', 'L map rs', 'L map s2', 'L map s2 rs', 'L map at s2', 'L map at s2 rs', 'L map tr at s2 rs',
  'L map vc rs', 'L map vc s2 rs', 'L map vc at s2', 'L map vc at s2 rs', 'L map vc va tr s2 rs', 'L map at inst s2 rs',
  'L vc', 'L vc rs', 'L vc flat rs', 'L vc s2 rs', 'L vc va tr s2 rs', 'L vc inst ic', 'L vc inst ic rs', 'L vc inst s2',
  'B', 'B tr', 'B tr rs', 'B vc', 'B vc tr', 'B map', 'B map rs', 'B map vc', 'B map tr', 'B map tr s2', 'B map tr s2 nofog',
  'B map tr at s2', 'B map tr at s2 rs',
  // (the glow under another player's car on a hotlap, multiplayer.js haloMesh: first drawn as somebody lapping came
  // into view, a new program inside that drawing; Martin, 18 Dec 2026, at the velodrome: "one noticabel hitch", 184 ms)
  'B map tr nofog notone',
];
// The towns' laid lawns and verges with the lap's floor over them (lawnFloorOn in terrain.js, one key for all, but a
// program each kind under it: streetkit's and Lai's lawns, Baeri's soft grass, the velodrome's) and the velodrome's
// field (fieldLitterOn): the night of 17 Dec 2026 a phone made the lawn's second kind 2 s into a Toomemägi drive.
const LAWN_KINDS = RICH_TOWN ? ['L map s2 rs', 'L map vc va tr s2 rs', 'L map vc s2 rs', 'L map vc rs'] : [];
const FIELD_KINDS = RICH_TALLINN ? ['L map vc rs'] : [];
// The thin painted lines that fade out with distance (src/world/thinfade.js: flatPaint's strips, the velodrome's lines;
// Martin, 20 Dec 2026), every city.
const THIN_KINDS = THIN_ON ? ['L vc s2 rs'] : [];

let kept = null;
const more = [];
// one of a kind that is a place's own (its material and its corners' lists): before the scene's shaders are asked for
export function addKindProbe(mesh) { mesh.frustumCulled = false; if (kept) kept.add(mesh); else more.push(mesh); }
// the probes, one mesh a kind, in a group of their own (not in the scene)
export function kindProbes() {
  if (kept) return kept;
  kept = new THREE.Group();
  kept.name = 'material kinds';
  const pic = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
  pic.colorSpace = THREE.SRGBColorSpace; pic.needsUpdate = true;
  const shape = (alpha) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1], 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(alpha ? [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] : [1, 1, 1, 1, 1, 1, 1, 1, 1], alpha ? 4 : 3));
    return g;
  };
  const rgb = shape(false), rgba = shape(true);
  const all = [...KINDS.map((k) => [k, null]), ...LAWN_KINDS.map((k) => [k, lawnFloorOn]), ...FIELD_KINDS.map((k) => [k, fieldLitterOn]), ...THIN_KINDS.map((k) => [k, thinFade])];
  for (const [k, hook] of all) {
    const t = new Set(k.split(' ')), Mat = t.has('L') ? THREE.MeshLambertMaterial : THREE.MeshBasicMaterial;
    const m = new Mat({
      map: t.has('map') ? pic : null, vertexColors: t.has('vc'), transparent: t.has('tr'), alphaTest: t.has('at') ? 0.5 : 0,
      side: t.has('s2') ? THREE.DoubleSide : THREE.FrontSide, fog: !t.has('nofog'), toneMapped: !t.has('notone'),
    });
    if (t.has('flat')) m.flatShading = true;
    if (hook) hook(m);
    m.name = `kind ${k}`;
    const g = t.has('va') ? rgba : rgb;
    let o;
    if (t.has('inst')) {
      o = new THREE.InstancedMesh(g, m, 1);
      if (t.has('ic')) o.setColorAt(0, new THREE.Color(1, 1, 1));
    } else o = new THREE.Mesh(g, m);
    o.receiveShadow = t.has('rs');
    o.frustumCulled = false;
    kept.add(o);
  }
  if (more.length) kept.add(...more);
  return kept;
}
