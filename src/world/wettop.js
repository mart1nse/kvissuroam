// What lies on the ground as a piece of its own, wet after rain (DAMP.rain, the look's `rain`; Riga's AFTER RAIN: Martin, 25 Dec 2026):
// pavements (src/world/tln/pave.js) and the trams' track in the street (src/world/hel/rails.js). The ground's own program has its
// lines for it in terrain.js (RAIN); these are the same for a plain (Lambert) material: darker, and on what faces up a mirror as thin
// as water's, strongest seen flat, on the stones' tops and hardly in their joints (told by the picture's own light and dark), of
// the picture round the car the paint mirrors. Nothing while it is dry but one question. The material gets a program of its own for it,
// made with the rest as the piece is let in; so a computer's alone: on a phone such a piece is only darker (rainDark in terrain.js).
import { ENV_FADE } from '../reflect.js';
import { DAMP } from './terrain.js';

// the uniforms, the declarations, and the lines after the colour and after the light of its own
export function wetTop(sh, dark = 0.55) {
  sh.uniforms.uRain = DAMP.rain; sh.uniforms.uWetEnv = DAMP.env; sh.uniforms.uWetPrev = ENV_FADE.prev; sh.uniforms.uWetFade = ENV_FADE.k; sh.uniforms.uWetGain = DAMP.gain;
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform float uRain;\nfloat wetT = 0.0, wetU = 0.0;\nuniform samplerCube uWetEnv, uWetPrev;\nuniform float uWetFade, uWetGain;')
    .replace('#include <color_fragment>', `#include <color_fragment>
      if (uRain > 0.0) {
        wetT = min(1.0, uRain) * smoothstep(0.02, 0.16, dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11)));
        wetU = smoothstep(0.75, 0.95, (vec4(normalize(vNormal), 0.0) * viewMatrix).y);
        diffuseColor.rgb *= 1.0 - ${dark.toFixed(2)} * (0.5 + 0.5 * wetU) * min(1.0, uRain);
      }`)
    .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (wetT > 0.0) {
        vec3 wtV = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz);
        float wtF = 1.0 - clamp(wtV.y, 0.0, 1.0), wtM = wetT * wetU * (0.03 + 0.24 * wtF * wtF * wtF * wtF);
        vec3 wtR = reflect(-wtV, vec3(0.0, 1.0, 0.0)), wtC = textureLod(uWetEnv, wtR, 1.0).rgb;
        if (uWetFade < 0.999) wtC = mix(textureLod(uWetPrev, wtR, 1.0).rgb, wtC, uWetFade);
        totalEmissiveRadiance += wtC * uWetGain * wtM;
      }`);
}
