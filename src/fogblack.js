// A glow drawn by adding its light (additive blending) fades into the haze by giving less light, not by turning to the
// fog's colour: three.js mixes every fogged material towards the fog's colour, and a glow added over what is behind it
// then adds that colour over its whole shape, so its plain rectangle shows as a pale box in a thick haze (Martin, 15 Dec
// 2026, at Rapla: "with this new hazy look, the led lights and also the turn arrows have a bit of a background to
// them"). So such a material fogs towards black: the same fog lines (main.js's own changes to them included), with no
// colour. One program of its own for each kind of material it is given to; only on pages with the richer look, where
// the haze is near enough to show it (other cities draw as they did).
import * as THREE from 'three';
import { RICH_LOOK, RICH_TOWN } from './city.js';

// What glows of its own (the kart track's neon tubes, the corner boards' arrows, the start's posts of light) is drawn
// brighter in the car's look round than in the frame (Martin, 16 Dec 2026, at Rapla: "bring up the intensity of the
// leds in mirroring scenarios like track, puddles and car"): the paint, the standing water and the tarmac's film all
// read that one picture. `LED_LOOK` is 1 while the frame is drawn and the look's gain while a look is (lookRound in
// main.js); a uniform of such materials, no program more.
export const LED_LOOK = { value: 1 };
export function ledMat(m) {
  m.onBeforeCompile = (s) => {
    s.uniforms.uLed = LED_LOOK;
    s.fragmentShader = 'uniform float uLed;\n' + s.fragmentShader.replace('#include <fog_fragment>', 'gl_FragColor.rgb *= uLed;\n#include <fog_fragment>');
  };
  m.customProgramCacheKey = () => 'led';
  return m;
}

export function fogBlack(m) {
  if (!RICH_LOOK && !RICH_TOWN) return m;
  if (m.blending === THREE.AdditiveBlending) keepAlpha(m);
  m.onBeforeCompile = (s) => {
    s.uniforms.uLed = LED_LOOK;
    s.fragmentShader = 'uniform float uLed;\n' + s.fragmentShader.replace('#include <fog_fragment>', 'gl_FragColor.rgb *= uLed;\n' + THREE.ShaderChunk.fog_fragment.replace(/fogColor/g, 'vec3( 0.0 )'));
  };
  m.customProgramCacheKey = () => 'fog-black';
  return m;
}

// Added light leaves the frame's alpha as it is (Martin, 16 Dec 2026, a Rapla street with the lens blur on: "see pic,
// squares around lamps"): the lens blur reads how far each pixel is from the frame's alpha (main.js's fog lines), and
// three.js's additive blending adds the glow's own alpha there too, so a lamp's whole rectangle read as right before
// the camera and stood sharp as a box in the blurred haze. The colour is added as before; the alpha is kept.
export function keepAlpha(m) {
  m.blending = THREE.CustomBlending;
  m.blendEquation = THREE.AddEquation;
  m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = THREE.OneFactor;
  m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor;
  return m;
}
