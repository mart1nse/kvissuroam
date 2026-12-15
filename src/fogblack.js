// A glow drawn by adding its light (additive blending) fades into the haze by giving less light, not by turning to the
// fog's colour: three.js mixes every fogged material towards the fog's colour, and a glow added over what is behind it
// then adds that colour over its whole shape, so its plain rectangle shows as a pale box in a thick haze (Martin, 15 Dec
// 2026, at Rapla: "with this new hazy look, the led lights and also the turn arrows have a bit of a background to
// them"). So such a material fogs towards black: the same fog lines (main.js's own changes to them included), with no
// colour. One program of its own for each kind of material it is given to; only on pages with the richer look, where
// the haze is near enough to show it (other cities draw as they did).
import * as THREE from 'three';
import { RICH_LOOK, RICH_TARTU } from './city.js';

export function fogBlack(m) {
  if (!RICH_LOOK && !RICH_TARTU) return m;
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', THREE.ShaderChunk.fog_fragment.replace(/fogColor/g, 'vec3( 0.0 )')); };
  m.customProgramCacheKey = () => 'fog-black';
  return m;
}
