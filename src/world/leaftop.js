// The trees' shade on what lies on the ground as a piece of its own: the raised pavements with their kerbs, the trams' track, the paved squares.
//
// Martin, 26 Dec 2026, of the leaves the trees' shadows end in: "how much of the shadows are built into the floor/track/pavement etc? ... does it take into account the
// latest leave changes". None of it is built in, and the road did, but these did not: near the car they had the sun's own shadow with a plain soft edge, past its box and on
// every phone no shade of a tree or a house at all, so a kerb ran white through a dark street. The lines are the ground's own (treeshade.js, and its dapple in terrain.js), so
// a leaf goes on from the road over the kerb onto the stones. A phone's and the far ones read the crowns' picture that is there anyway.
//
// Kerbs, islands, crossings, painted lines and paving laid by hand get it by themselves (`layUnderLeaves`): a plain material that is drawn a little before the ground
// (`polygonOffset`) on a shape that lies on it, thin lines that fade out (thinfade.js) too. What has lines of its own in its program, or is see-through, says
// `underLeaves(material)`.
//
// It costs a material a program of its own where it had the plain one, no picture made and no drawing. `?leaftop=0` as it was.
import { LEAF_EDGE } from '../city.js';
import { PIXEL } from './footstep.js';
import { LEAF_PILE } from './leafedge.js';
import { MOVING_PIC, TREE_SHADE_DECL, LEAF_DECL, leafLights, treeShadeGround, treeShadeUniforms } from './treeshade.js';
import { DAPPLE, FAR_DECL, dappleTop } from './terrain.js';

export const LEAF_TOP = LEAF_EDGE && MOVING_PIC && !(typeof location !== 'undefined' && /[?&]leaftop=0/.test(location.search));

// the lines into a plain (Lambert) material's program
export function leafTop(sh) {
  sh.uniforms.uPixel = PIXEL; sh.uniforms.uGravel = LEAF_PILE; sh.uniforms.uDapple = DAPPLE.on;
  treeShadeUniforms(sh);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLeafP;').replace('#include <project_vertex>', `#include <project_vertex>
    vLeafP = (modelMatrix *
    #ifdef USE_INSTANCING
      instanceMatrix *
    #endif
      vec4(transformed, 1.0)).xyz;`);
  dappleTop(sh, true);
  sh.fragmentShader = leafLights(sh.fragmentShader
    .replace('#include <common>', `#include <common>\n#define LEAF_GROUND\nuniform sampler2DArray uGravel;\nuniform vec4 uDapple;\nvarying vec3 vLeafP;\n${FAR_DECL}${TREE_SHADE_DECL}${LEAF_DECL}`)
    .replace('#include <lights_fragment_begin>', 'gM = min(max(length(dFdx(vLeafP)), length(dFdy(vLeafP))), 2.5 * FOOT_STEP);\n#include <lights_fragment_begin>')
    .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${treeShadeGround('vLeafP')}`), 'vLeafP');
}
// a material whose lines it is to have, whatever lines of its own it has already (said once, before it is first drawn)
export function underLeaves(m) {
  if (!LEAF_TOP || m.userData.underLeaves) return m;
  const own = Object.hasOwn(m, 'onBeforeCompile') ? m.onBeforeCompile : null, key = own ? m.customProgramCacheKey() : 'plain';
  m.userData.underLeaves = true;
  m.onBeforeCompile = function (sh, r) { own?.call(this, sh, r); leafTop(sh); };
  m.customProgramCacheKey = () => `${key} under leaves`;
  return m;
}

// (lines of a material's own that go with these: stones that stand up, a grain, a kerb's wear)
const GOES_WITH = /^(laid by hand|grain-over|ahvenisto worn kerb)/;
// does a shape lie on the ground: a quarter and more of its corners, thirty of them looked at, face up (a kerb's do, a sign's on a wall do not)
function lies(g) {
  const p = g?.attributes?.position, n = g?.attributes?.normal, ix = g?.index, all = ix ? ix.count : p ? p.count : 0;
  if (!n?.array || !all || (ix && !ix.array)) return false;
  const step = Math.max(1, Math.floor(all / 30));
  let up = 0, seen = 0;
  for (let i = 0; i < all; i += step, seen++) if (Math.abs(n.getY(ix ? ix.getX(i) : i)) > 0.7) up++;
  return up * 4 >= seen;
}
// once, as the page starts (main.js): whatever is put into a group from then on
export function layUnderLeaves(THREE) {
  if (!LEAF_TOP) return;
  const add = THREE.Object3D.prototype.add;
  THREE.Object3D.prototype.add = function (...objs) {
    for (const o of objs) {
      const m = o?.isMesh && !o.isInstancedMesh ? o.material : null;
      if (!m?.isMeshLambertMaterial || !m.polygonOffset || !(m.polygonOffsetFactor < 0) || m.alphaTest > 0 || m.userData.underLeaves) continue;
      if (!m.userData.thinFade && (m.transparent || (Object.hasOwn(m, 'onBeforeCompile') && !GOES_WITH.test(m.customProgramCacheKey())))) continue;
      if (lies(o.geometry)) underLeaves(m);
    }
    return add.apply(this, objs);
  };
}
