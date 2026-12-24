// Thin lines lying flat on the ground fade out with distance (Martin, 18-20 Dec 2026, a phone at the velodrome: "Lines
// like football field white lines, tire lines, some straight lines on the seating area. All of them seems to add a bit
// of flickering when driving around", then of fading them: "this should be a general thing for all tracks and places").
// A phone draws with no edge smoothing and at a frame of fewer pixels than its screen, so a line of 6 to 12 cm seen low
// along the ground is thinner than one of the frame's pixels a few metres off: each frame it lands on a pixel or misses,
// and as the car moves it blinks. Faded out over THIN's distances, where it could only blink, it is not drawn at all
// there (one plain see-through program for all such lines, no picture, nothing a frame on the page).
// A computer has edge smoothing, so its lines go much farther. `?thinfade=0` without; `?thinfade=30,60` other metres.
//   thinFade(material): a plain (Lambert or Basic) material whose every surface is such a line: made see-through and
//     faded by its distance from the camera. Put thin lines in a mesh of their own (flatPaint does: `thin` in its mesh).
//   THIN: the shared uniform (x where the fade begins, y where the line is gone), for a program of a place's own
//     (src/world/tln/multiply.js's tyre marks and crack seals read it).
import * as THREE from 'three';

const q = new URLSearchParams(location.search);
const touch = matchMedia('(pointer: coarse)').matches || 'ontouchstart' in window;
const given = (q.get('thinfade') || '').split(',').map(Number);
export const THIN_ON = q.get('thinfade') !== '0';
const [N0, F0] = given.length === 2 && given[1] > given[0] ? given : touch ? [20, 50] : [70, 150];
// (one plain object shared by every program that reads it: a THREE.Vector2 in a material's uniforms would be copied)
export const THIN = { value: THIN_ON ? new THREE.Vector2(N0, F0) : new THREE.Vector2(1e6, 2e6) };
// the width in metres under which a flat painted strip counts as a thin line (flatPaint)
export const THIN_W = 0.3;

const VARY = 'varying float vThinD;\n';
export function thinFade(m) {
  if (!THIN_ON || m.userData.thinFade) return m;
  m.userData.thinFade = true;
  m.transparent = true; m.depthWrite = false;
  if (m.side === THREE.DoubleSide) m.forceSinglePass = true;   // (a flat sheet looks the same from both sides: src/still.js)
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uThin = THIN;
    s.vertexShader = VARY + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vThinD = -mvPosition.z;');
    const last = s.fragmentShader.includes('#include <dithering_fragment>') ? '#include <dithering_fragment>' : '#include <premultiplied_alpha_fragment>';      // (a line's material, a wire's, has no dithering)
    s.fragmentShader = 'uniform vec2 uThin;\n' + VARY + s.fragmentShader.replace(last,
      last + '\n  gl_FragColor.a *= 1.0 - smoothstep(uThin.x, uThin.y, vThinD);');
  };
  m.customProgramCacheKey = function () { return key.call(this) + '|thin'; };
  return m;
}
