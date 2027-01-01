// Few kinds of car material, and all of them made ready behind the first loading bar (Martin, 22 Dec 2026, his Xiaomi in a
// race at Ahvenisto: "Check hitches in ahvenisto", "25 hitches in the last 5 min of driving, longest 933 ms", the three
// longest "warmer: first use of 1 shader (physical)", "(body)", "(physical)", 933, 725 and 641 ms). three.js keeps one
// program for every KIND of material, and a car's are the longest of all, half a second and more each to build on a phone.
// Each scanned car brought kinds of its own (its body with a lamp picture or without, both sides or one, a plate without
// the clear coat, a pipe whose colours had an alpha nobody used), so the first car of a kind to come near another player
// made two to five programs out on the road, twelve over all the cars; and a car passed through at a race's start made
// all of its own once more, see-through. Now:
//  - a scanned body's surfaces are four kinds only (`scanKind`, used by glbbody.js): with a picture, both sides or one (the
//    Carrera GT is seen through), with a picture that is cut out, and without a picture. What a surface lacks of its kind
//    it has as nothing: a black lamp picture, a clear coat of a thousandth, white on its corners;
//  - on a phone a see-through car is drawn by the programs of the solid one (`solidKind`): three.js makes them apart only
//    for a solid material of normal blending (its OPAQUE), so a car's solid ones say "no blending", which draws the same;
//  - one never-drawn probe a kind (`carKindProbes`) is made ready with the scene's shaders (shadersReady in main.js).
// `?carkinds=0` without the probes. tools/car-kinds-test.mjs holds it: no car makes a program after the start.
import * as THREE from 'three';
import { oneGo } from '../still.js';

// samples: the picture's edge smoothing (main.js); share: a see-through car by the solid one's programs, where there is none,
// so on phones (with it a see-through car's pieces are drawn another way, COVER_FADE in src/net/multiplayer.js)
export const CAR_KINDS = { samples: 4, get share() { return !(this.samples > 1); } };

// a solid car material in the form its see-through self can share, or left as it is. Its opacity is a hair over 1 then: nothing shows of it, and the program,
// which cannot tell it from a see-through one, knows by it that it may write how far off the car is for the lens blur (`SOLID` in main.js's fog lines; until
// 1 Jan 2027 every car stood there as right at the camera, and was soft through the drone's long lens)
export const SOLID = 1.001;
export function solidKind(m) {
  if (CAR_KINDS.share && m && m.transparent !== true && m.alphaToCoverage !== true && m.blending === THREE.NormalBlending) { m.blending = THREE.NoBlending; if (m.opacity === 1) m.opacity = SOLID; }
  return m;
}

// a solid car material see-through, or solid again (the other players' cars near ours: setFade in src/net/multiplayer.js)
export function fadeKind(m, on) {
  if (!CAR_KINDS.share) {
    if (on) m.defines = { ...m.defines, COVER_FADE: (1 / CAR_KINDS.samples).toFixed(4) }; else delete m.defines.COVER_FADE;
    m.alphaToCoverage = on;
  } else {
    m.transparent = on; oneGo(m);              // (in one go at once: src/still.js)
    if (!on) solidKind(m); else if (m.blending === THREE.NoBlending) { m.blending = THREE.NormalBlending; if (m.opacity === SOLID) m.opacity = 1; }
  }
  m.needsUpdate = true;
}

let dark = null, white = null;
const px = (v) => { const t = new THREE.DataTexture(new Uint8Array([v, v, v, 255]), 1, 1); t.colorSpace = THREE.SRGBColorSpace; t.userData.shared = t.userData.keepImage = true; t.needsUpdate = true; return t; };
// the lamp picture of a surface without lamps
export const darkPicture = () => (dark ||= px(0));

// a scanned body's surface in one of the few kinds (m: its mesh, the material already the game's own)
export function scanKind(mesh) {
  const m = mesh.material, g = mesh.geometry;
  if (m.isMeshPhysicalMaterial && m.map) {
    if (!m.emissiveMap) m.emissiveMap = darkPicture();
    if (!(m.clearcoat > 0)) m.clearcoat = 0.001;
  } else if (!m.map && !m.transparent && m.side === THREE.DoubleSide) {
    const c = g.attributes.color, n = g.attributes.position.count;
    if (!c) g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3));
    else if (c.itemSize === 4) {
      const a = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { a[i * 3] = c.getX(i); a[i * 3 + 1] = c.getY(i); a[i * 3 + 2] = c.getZ(i); }
      g.setAttribute('color', new THREE.BufferAttribute(a, 3));
    }
    m.vertexColors = true;
  }
  return solidKind(m);
}

let kept = null;
// a mesh of each kind the cars are made of, in a group of their own (never in the scene, never let go: the programs go
// with their last material). more: materials with lines of their own (the Passat's soot)
export function carKindProbes(more = []) {
  if (kept) return kept;
  kept = new THREE.Group();
  kept.name = 'car kinds';
  white ||= px(255);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1], 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, 1, 1, 1, 1, 1, 1], 3));
  const S = THREE.MeshStandardMaterial, P = THREE.MeshPhysicalMaterial, both = THREE.DoubleSide;
  const kinds = [
    // the scanned bodies: with a picture (both sides, one), cut out, without
    new P({ map: white, emissiveMap: darkPicture(), clearcoat: 0.5, side: both }), new P({ map: white, emissiveMap: darkPicture(), clearcoat: 0.5 }), new P({ map: white, emissiveMap: darkPicture(), clearcoat: 0.5, side: both, alphaTest: 0.5 }),
    new S({ vertexColors: true, side: both }),
    // the drawn cars and every car's wheels and lamps (kit.js)
    new P({ clearcoat: 1 }), new P(), new S({ map: white, roughnessMap: white, metalnessMap: white }), new S({ map: white, emissiveMap: darkPicture() }), new S(), new S({ map: white, alphaTest: 0.5 }),
    // the F40's glass over its lamps, the Rocket's fans
    new S({ transparent: true }), new S({ transparent: true, vertexColors: true }), ...more,
  ];
  // (where a see-through car has programs of its own: those kinds see-through too)
  if (!CAR_KINDS.share) for (const m of kinds.filter((k) => !k.transparent)) { const t = m.clone(); fadeKind(t, true); kinds.push(t); }
  for (const m of kinds) {
    solidKind(m);
    m.name ||= 'car kind';
    const o = new THREE.Mesh(m.userData.probe || g, m);
    o.frustumCulled = false;
    o.castShadow = m.transparent !== true;         // (the shadow pass's own programs for them too: shadowPrograms in warm.js)
    kept.add(o);
  }
  return kept;
}
