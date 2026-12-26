// Tram rails that mirror the sky (Martin, 26 Dec 2026, of the second ten: "add 1 (with the caveat that they can mirror the sky anyway even if
// not that damp i guess)"): a rail's head is polished by every wheel that goes over it, so on a dry night too it gives back whatever stands
// at the far end of the street, the northern lights and the moon among it. Two lines of them run down a street like that.
//
// The trams' track (src/world/hel/rails.js) is a strip laid on the street with the rails painted in it, and near the car a thin steel top over each.
// Both take these lines: the picture round the car that its paint mirrors (one read, two while a round of it fades into the next), seen
// as from above, by how much of the pixel is rail. So a rail is as wide as it is seen, however far: a pale thread at 200 m, never a dotted one.
import { ENV_FADE } from '../reflect.js';
import { DAMP } from '../world/terrain.js';

// how strongly (the look's `nrails`, RAILS MIRROR THE SKY: 0 plain steel)
export const RAIL_SKY = { value: 1 };

// lines for a plain (Lambert) material. at: a rail's middle from the strip's (m), half: the strip's half width; none of them: all of it is rail
export function railMirror(sh, { at = 0, half = 0 } = {}) {
  sh.uniforms.uRailSky = RAIL_SKY; sh.uniforms.uRailEnv = DAMP.env; sh.uniforms.uRailWas = ENV_FADE.prev; sh.uniforms.uRailFade = ENV_FADE.k; sh.uniforms.uRailGain = DAMP.gain;
  sh.fragmentShader = sh.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform float uRailSky, uRailFade, uRailGain;\nuniform samplerCube uRailEnv, uRailWas;')
    .replace('#include <opaque_fragment>', `if (uRailSky > 0.0) {
        float rlK = 1.0;
        ${at ? `float rlX = fract((vMapUv.x - 0.002) * 4.0) * ${(2 * half / 0.984).toFixed(4)} - ${half.toFixed(3)}, rlW = max(fwidth(rlX), 1e-4) * 1.25, rlA = abs(rlX);
        rlK = clamp((min(rlA + 0.5 * rlW, ${(at + 0.030).toFixed(3)}) - max(rlA - 0.5 * rlW, ${(at - 0.030).toFixed(3)})) / rlW, 0.0, 1.0);
        rlK = min(1.0, rlK * (1.0 + 1.9 * smoothstep(0.03, 0.40, rlW)));` : ''}
        if (rlK > 0.0) {
          vec3 rlV = normalize((vec4(vViewPosition, 0.0) * viewMatrix).xyz), rlR = reflect(-rlV, vec3(0.0, 1.0, 0.0));
          float rlF = 1.0 - clamp(rlV.y, 0.0, 1.0); rlF *= rlF;
          rlR.y += 0.16 * rlF * rlF;                          // (a street is never flat: seen along it the rails look up to where the curtains hang)
          vec3 rlC = textureLod(uRailEnv, rlR, 1.4).rgb;
          if (uRailFade < 0.999) rlC = mix(textureLod(uRailWas, rlR, 1.4).rgb, rlC, uRailFade);
          outgoingLight = mix(outgoingLight, rlC * uRailGain * vec3(1.12, 1.10, 1.08), rlK * min(1.0, uRailSky) * (0.42 + 0.50 * rlF));
          ${at ? 'diffuseColor.a = mix(diffuseColor.a, 1.0, rlK);' : ''}
        }
      }
      #include <opaque_fragment>`);
}
