// The haze by the way one looks, on a page with the new sky (src/city.js NEW_SKY): the air before a far wood has the colour of the
// sky behind it, gold and peach towards a low sun and a cool lilac away from it (realsky.js `skyTone`, near the horizon). The
// game's haze was one rose for all ways, which the old sky's rose horizon matched; before a gold or a lilac one the woods stood in
// a band of their own. The colour of scene.fog stays what every slider and every reader sets and reads: here each pixel only
// leans it, by the sun's place from it, so a black fog (src/fogblack.js) stays black and a darkened one dark.
//
// Lines in three.js's own fog chunk, put there before the first program is made and only on such a page: no program, uniform or
// picture more. `vFogView` is main.js's (the pages with a place's haze have it).
import * as THREE from 'three';
import { sunDirection } from '../world/sky.js';

export const HAZE_MEAN = new THREE.Color().setRGB(0.85, 0.665, 0.655, THREE.SRGBColorSpace);      // (half way between the two)
const AWAY = [0.735, 0.60, 0.735], TOWARDS = [0.975, 0.745, 0.575], MEAN = [0.85, 0.665, 0.655];
const glsl = (v) => `vec3( ${v.map((c, i) => (c / MEAN[i]).toFixed(4)).join(', ')} )`;

export function hazeBySun() {
  const f = THREE.ShaderChunk.fog_fragment, s = sunDirection(), l = Math.hypot(s.x, s.z);
  if (!f.includes('#ifdef USE_FOG') || !THREE.ShaderChunk.fog_pars_fragment.includes('vFogView')) { console.warn('haze by the sun: the fog\'s lines not found'); return; }
  THREE.ShaderChunk.fog_fragment = f.replace(/\bfogColor\b/g, 'hazeHue').replace('#ifdef USE_FOG', `#ifdef USE_FOG
  vec3 hazeWay = vFogView * mat3( viewMatrix );
  float hazeSun = 0.5 + 0.5 * dot( hazeWay.xz, vec2( ${(s.x / l).toFixed(5)}, ${(s.z / l).toFixed(5)} ) ) / max( length( hazeWay ), 1e-3 );
  vec3 hazeHue = fogColor * mix( ${glsl(AWAY)}, ${glsl(TOWARDS)}, hazeSun * hazeSun );`);
}
