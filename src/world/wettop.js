// What lies on the ground as a piece of its own, wet after rain (DAMP.rain, the look's `rain`; Riga's AFTER RAIN: Martin, 25 Dec 2026):
// pavements (src/world/tln/pave.js) and the trams' track in the street (src/world/hel/rails.js). The ground's own program has its
// lines for it in terrain.js (RAIN); these are the same for a plain (Lambert) material: darker, and on what faces up a mirror as thin
// as water's, strongest seen flat, on the stones' tops and hardly in their joints (told by the picture's own light and dark), of
// the picture round the car the paint mirrors. Nothing while it is dry but one question. The material gets a program of its own for it,
// made with the rest as the piece is let in; a phone has a lighter form of it (`lite`) on all of them since 27 Dec 2026: what was only darker there (rainDark in terrain.js)
// stood pale and dry in the middle of a wet street.
import * as THREE from 'three';
import { ENV_FADE } from '../reflect.js';
import { DRY, LEAVES, WETA, WET_AIR } from '../wetalpha.js';
import { TOUCH } from '../touch.js';
import { DAMP, NOISE, RAIN } from './terrain.js';
import { wetGround } from './wetground.js';

// The water, the leaves and how much of a mirror each stone is are the ground's own lines (src/world/wetground.js), so a puddle goes on
// from the street onto what lies in it.
// the uniforms, the declarations, and the lines after the colour and after the light of its own
// (dark: how much darker than dry; lite: a phone's, leaves near by only; top: for a stone that walls are made of too: only what faces up is wet,
// a wall is as it was and asks no picture. Its reads stand inside that question, so they say their own level)
export function wetTop(sh, dark = 0.55, lite = false, top = false) {
  const [L0, L1] = lite ? ['12.0', '22.0'] : ['26.0', '46.0'];
  sh.uniforms.uRain = DAMP.rain; sh.uniforms.uWetA = WETA; sh.uniforms.uWetEnv = DAMP.env; sh.uniforms.uWetPrev = ENV_FADE.prev; sh.uniforms.uWetFade = ENV_FADE.k; sh.uniforms.uWetGain = DAMP.gain; sh.uniforms.uWetN = NOISE; sh.uniforms.uLeaves = LEAVES; sh.uniforms.uDry = DRY;
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vWetP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWetP = (modelMatrix * vec4(position, 1.0)).xz;');
  const ground = top ? wetGround('uWetN').replace(/texture2D\(uWetN, (p(?:\.yx)? \* ([\d.]+) \+ [\d.]+)\)/g, 'textureLod(uWetN, $1, max(0.0, wtLod + log2($2)))') : wetGround('uWetN');
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', `#include <common>\nuniform float uRain;\nuniform vec2 uWetA;\nvarying vec2 vWetP;\nuniform sampler2D uWetN;\nfloat wetT = 0.0, wetU = 0.0, wetP = 0.0;\nuniform samplerCube uWetEnv, uWetPrev;\nuniform float uWetFade, uWetGain;\n${top ? 'float wtLod = 0.0;\n' : ''}${ground}`)
    .replace('#include <color_fragment>', `#include <color_fragment>
      vec2 wtDx = dFdx(vWetP), wtDy = dFdy(vWetP);
      ${top ? 'float wtUp = smoothstep(0.75, 0.95, (vec4(normalize(vNormal), 0.0) * viewMatrix).y);\n      if (uRain > 0.0 && wtUp > 0.0) {\n        wtLod = 8.0 + 0.5 * log2(max(1e-9, length(wtDx) * length(wtDy)));' : 'if (uRain > 0.0) {'}
        float wtK = min(1.0, uRain), wtD = length(vViewPosition), wtTop = smoothstep(0.02, 0.16, dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11)));
        wetU = ${top ? 'wtUp' : 'smoothstep(0.75, 0.95, (vec4(normalize(vNormal), 0.0) * viewMatrix).y)'};
        float wtN = wetHollow(vWetP), wtDry = dryHere(vWetP);
        wtK *= dampAt(wtDry, wtN, 0.0);
        wetP = wtK * wetU * wetPool(wtN + 0.06 * (uRain - 1.0) - poolLess(wtDry, 0.0), wtTop, 0.07);
        float wetL = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
        diffuseColor.rgb = max(mix(vec3(wetL), diffuseColor.rgb, 1.0 + 0.35 * wetU * wtK), 0.0) * (1.0 - ${dark.toFixed(2)} * ${top ? 'wetU' : '(0.5 + 0.5 * wetU)'} * wtK) * (1.0 - 0.45 * wetP);
        float wtLeaf = 0.0;
        if (wetU > 0.5 && wtD < ${L1}) {
          vec4 lf = wetLeaves(vWetP, wetDrift(vWetP, wtN) * (1.0 - 0.4 * wtDry), max(length(wtDx), length(wtDy)));
          wtLeaf = lf.a * (1.0 - smoothstep(${L0}, ${L1}, wtD));
          diffuseColor.rgb = mix(diffuseColor.rgb, lf.rgb, 0.92 * wtLeaf);
          wetP *= 1.0 - wtLeaf;
        }
        wetT = max(wetP, wtK * wetU * (0.10 + 0.62 * wtTop)) * (1.0 - 0.6 * wtLeaf);
      }`)
    .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (wetT > 0.0 && uWetA.y < 0.5) {
        vec3 wtV = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz);
        float wtF = 1.0 - clamp(wtV.y, 0.0, 1.0), wtM = wetT * (0.03 + mix(${lite ? '0.58' : '0.36'}, 0.8, wetP) * wtF * wtF * wtF * wtF);
        vec3 wtR = reflect(-wtV, vec3(0.0, 1.0, 0.0)), wtC = textureLod(uWetEnv, wtR, 1.0).rgb;
        if (uWetFade < 0.999) wtC = mix(textureLod(uWetPrev, wtR, 1.0).rgb, wtC, uWetFade);
        totalEmissiveRadiance += wtC * uWetGain * wtM;
      }`)
    // (how wet it is, in the frame's alpha: src/wetmirror.js)
    .replace('#include <dithering_fragment>', `#include <dithering_fragment>
      #ifdef OPAQUE
      if (uWetA.x > 0.0 && wetT > 0.0) gl_FragColor.a = 1.0 - wetT * ${WET_AIR};
      #endif`);
}
// A material that lies on the ground, wet with the street round it, its own lines first, so stones keep their depth (top: as above). A phone too, in the light
// form its pavements have: its squares were only darker, and pale and dry in the middle of wet streets (Martin, 27 Dec 2026, driving from Šķūņu iela onto Doma
// laukums on his phone: "In Riga city dampness layer disappears at some points")
const WET_DARK = TOUCH ? 0.7 : 0.62;
export function wetPaving(m, top = false) {
  if (!RAIN) return m;
  const own = Object.hasOwn(m, 'onBeforeCompile') ? m.onBeforeCompile : null, key = own ? m.customProgramCacheKey() : 'plain';
  m.onBeforeCompile = function (sh, r) { own?.call(this, sh, r); wetTop(sh, WET_DARK, TOUCH, top); };
  m.customProgramCacheKey = () => `${key} wet ${top ? 'tops' : 'paving'}`;
  return m;
}
// What is blended over the wet ground and is as wet as it (the trams' strip): its colour laid as ever, the alpha under it kept. State, no program
export function keepWet(m) { m.blending = THREE.CustomBlending; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; return m; }
