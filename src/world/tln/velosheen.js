// The velodrome's own track with the dry road's gloss of a town's richer look (?rich=1 on a Tallinn page, src/city.js
// RICH_TALLINN; Martin, 15 Dec 2026: "add everything in the same way to tallinn too ... track specific stuff both for
// velodrome and pirita kose"). The banked track is a model of its own (src/world/tln/velodroom.js), not the map's ground,
// so the ground's gloss, its thin mirror and the racing line's less of both (src/world/terrain.js SHEEN and DAMP, the
// look's gloss, streak, lgloss, film, line and patch) are a few lines here in the track's own program, read with the
// banking's own slope. The worn line is the same picture the ground reads (public/data/tln/pirita-gloss.png,
// tools/race/pirita-gloss.py), the mirror the one environment the cars' paint mirrors. No picture, nothing drawn; one
// program, made with the velodrome's build in the work queue as its other materials are.
import { SHEEN, SHEEN_RICH, DAMP } from '../terrain.js';
import { sunDirection } from '../sky.js';
import { ENV_FADE } from '../../reflect.js';
import { RICH_TALLINN } from '../../city.js';

export const VELO_SHEEN = RICH_TALLINN && SHEEN_RICH;
const SUN = sunDirection();

export function veloSheen(mat) {
  if (!VELO_SHEEN) return mat;
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, {
      uGloss: SHEEN.gloss, uStreak: SHEEN.streak, uVSun: { value: SUN },
      uDamp: DAMP.tex, uDampRect: DAMP.rect, uDampAsp: DAMP.asp, uLineGloss: DAMP.lgloss,
      uFilm: DAMP.film, uLine: DAMP.line, uPatch: DAMP.patch,
      uPoolEnv: DAMP.env, uPoolPrev: ENV_FADE.prev, uPoolFade: ENV_FADE.k, uPoolGain: DAMP.gain,
    });
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vVp;\nvarying vec3 vVn;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\n  vVp = (modelMatrix * vec4(transformed, 1.0)).xyz;\n  vVn = normalize(mat3(modelMatrix) * objectNormal);');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
uniform float uGloss; uniform float uStreak; uniform vec3 uVSun;
uniform sampler2D uDamp; uniform vec4 uDampRect; uniform float uDampAsp; uniform float uLineGloss;
uniform float uFilm; uniform float uLine; uniform float uPatch;
uniform samplerCube uPoolEnv; uniform samplerCube uPoolPrev; uniform float uPoolFade; uniform float uPoolGain;
varying vec3 vVp; varying vec3 vVn;`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  {
    vec3 n = normalize(vVn), wV = normalize(cameraPosition - vVp);
    float cv = clamp(dot(wV, n), 0.0, 1.0), flat1 = 1.0 - cv, fres = pow(flat1, 5.0), f3 = flat1 * flat1 * flat1;
    vec3 wR = reflect(-wV, n);
    float sunUp = max(dot(wR, uVSun), 0.0);
    vec3 skyRef = mix(vec3(0.62, 0.36, 0.78), vec3(1.0, 0.52, 0.45), pow(sunUp, 3.0));
    // (the worn line: the picture's red is 1 off it, 0 on its middle, as on the ground)
    float off = 1.0;
    if (uDampRect.z > 0.0) {
      vec2 duv = (vVp.xz - uDampRect.xy) * uDampRect.z; duv.y *= uDampAsp;
      if (duv.x > 0.0 && duv.x < 1.0 && duv.y > 0.0 && duv.y < 1.0) off = smoothstep(0.02, 0.3, texture2D(uDamp, duv).r);
    }
    float lg = mix(uLineGloss, 1.0, off);
    float grain = 0.8 + 0.4 * sin(vVp.x * 3.1 + sin(vVp.z * 2.3) * 2.0) * sin(vVp.z * 2.7 + vVp.x * 0.7);
    float wet = 0.55 * grain * lg;
    totalEmissiveRadiance += wet * (skyRef * fres * 0.32 * uGloss + vec3(1.0, 0.62, 0.42) * pow(sunUp, 90.0) * 1.1);
    // (the sun's streak, where its light arrives: the share of it that did, read back from what the surface was lit with)
    vec3 gH = normalize(wV + uVSun);
    float gSun = 1.0;
    #if NUM_DIR_LIGHTS > 0
      float gFull = saturate(dot(normal, directionalLights[0].direction)) * directionalLights[0].color.g * RECIPROCAL_PI * diffuseColor.g;
      gSun = gFull > 0.0001 ? clamp(reflectedLight.directDiffuse.g / gFull, 0.0, 1.0) : 1.0;
    #endif
    float gFr = 0.04 + 0.96 * pow(1.0 - max(dot(wV, gH), 0.0), 5.0);
    totalEmissiveRadiance += vec3(1.0, 0.6, 0.38) * (uStreak * grain * lg * gSun * gSun * gFr * pow(max(dot(gH, n), 0.0), 80.0) * 1.7);
    // (the thin mirror, the look's film, in broad patches, the look's patch; on the line by the look's line)
    float pch = sin(vVp.x * 0.071 + 1.3) * sin(vVp.z * 0.083 + 0.4) + 0.5 * sin(vVp.x * 0.023 - vVp.z * 0.031);
    float patches = mix(1.0, 1.5 * smoothstep(-0.25, 0.3, pch), uPatch);
    float mir = uFilm * patches * mix(uLine, 1.0, off) * (0.6 + 0.4 * grain) * (0.04 + 0.96 * f3 * flat1);
    if (mir > 0.0) {
      vec4 pe = textureLod(uPoolEnv, wR, 0.0);
      if (uPoolFade < 0.999) pe = mix(textureLod(uPoolPrev, wR, 0.0), pe, uPoolFade);
      totalEmissiveRadiance += pe.rgb * uPoolGain * mir;
    }
  }`);
  };
  mat.customProgramCacheKey = () => 'velo-sheen';
  return mat;
}
