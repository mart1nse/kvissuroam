// Windows and glass on the houses mirror the street (Martin, 16 Dec 2026, in Tartu with the richer look: "tartu windows
// and glass to mirror as well?"). The houses' fronts are painted pictures (src/world/houseskin.js and every place's own
// paint) and the map's plain houses are coloured, so nothing says which pixel is glass but its colour: the painted glass
// is a dark grey-blue (#5d6f8c, #56647c and their shading, violet after the pastel pass), darker than the town's
// pastel walls. Where a
// plain material (MeshLambertMaterial, the houses' kind) has such a colour on an upright surface, it takes the one
// environment the cars' paint and the tarmac's film read (`DAMP.env`, src/world/terrain.js), as glass gives it back: a
// twenty-fifth seen straight on, nearly all at a grazing look along a street. A lit window (warm) is not glass to it.
//
// Lines in the plain material's own program behind a define set by the one hook the kind shares (its prototype's
// `onBeforeCompile`, so every plain material has the same program key as before and no program is added); a material
// with a hook of its own (the ground, the trees) is left as it is. One read of the environment where there is glass,
// nearer than 220 m, nothing anywhere else. `?glass=0` without.
import * as THREE from 'three';

export const GLASS = { value: 1 };
// (and what else has glass's colour without being a window: a whole wall or front painted that dark blue-violet, a
// barrier, a pole; Martin, 16 Dec 2026: "also some house fronts and barriers have moved to glassy ... i would like to
// configure the reflection rate of the non-window parts". A window is a pane darker than the front round it, so on a
// painted front a pixel counts as a window by how much darker it is than the picture's coarse level there (one read
// more, where glass's colour is); a front of that colour all over, and any surface with no picture, is the rest.)
export const GLASS_OTHER = { value: 1 };

export function glassMirror({ env, prev, fade, gain }) {
  const L = THREE.ShaderLib.lambert;
  L.fragmentShader = L.fragmentShader
    .replace('#include <common>', `#include <common>
#ifdef GLASS_ENV
uniform samplerCube glassEnv;
uniform samplerCube glassPrev;
uniform float glassFade;
uniform float glassGain;
uniform float glassK;
uniform float glassO;
#endif`)
    .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
#ifdef GLASS_ENV
	{
		// glass: dark, blue or violet (blue at least as red, well over green), not warm (a lit window), on an upright surface
		vec3 gc = diffuseColor.rgb;
		float gb = smoothstep( 0.02, 0.05, gc.b ) * ( 1.0 - smoothstep( 0.24, 0.34, gc.b ) )
			* smoothstep( 0.85, 1.05, gc.b / max( gc.r, 0.004 ) ) * smoothstep( 1.08, 1.25, gc.b / max( gc.g, 0.004 ) );
		vec3 gn = inverseTransformDirection( normal, viewMatrix );
		gb *= 1.0 - smoothstep( 0.35, 0.6, abs( gn.y ) );
		gb *= 1.0 - smoothstep( 150.0, 220.0, length( vViewPosition ) );
		// (a window, or the rest: see GLASS_OTHER)
		float gw = 0.0;
		#ifdef USE_MAP
		// (the coarse level by gradients taken outside the branch: inside it some pixels of a 2 x 2 block may not run)
		vec2 gdx = dFdx( vMapUv ) * 22.6, gdy = dFdy( vMapUv ) * 22.6;
		if ( gb > 0.001 ) {
			vec3 gp = sampledDiffuseColor.rgb, ga = textureGrad( map, vMapUv, gdx, gdy ).rgb;
			gw = smoothstep( 0.015, 0.06, dot( ga - gp, vec3( 0.3, 0.5, 0.2 ) ) );
		}
		#endif
		float gk = mix( glassO, glassK, gw );
		if ( gb * gk > 0.001 ) {
			vec3 gv = normalize( - vViewPosition );
			float gcos = clamp( dot( gv, normal ), 0.0, 1.0 );
			float gfr = 0.04 + 0.96 * pow( 1.0 - gcos, 5.0 );
			vec3 gr = inverseTransformDirection( reflect( - gv, normal ), viewMatrix );
			vec3 ge = textureLod( glassEnv, gr, 0.0 ).rgb;
			if ( glassFade < 0.999 ) ge = mix( textureLod( glassPrev, gr, 0.0 ).rgb, ge, glassFade );
			// (the pane darker where it mirrors, as glass lets less through the brighter the mirror)
			diffuseColor.rgb *= 1.0 - 0.5 * gb * min( 1.0, gk );
			totalEmissiveRadiance += ge * glassGain * gfr * gb * gk;
		}
	}
#endif`);
  THREE.MeshLambertMaterial.prototype.onBeforeCompile = function glassHook(shader) {
    shader.defines = { ...(shader.defines || {}), GLASS_ENV: '' };
    shader.uniforms.glassEnv = env; shader.uniforms.glassPrev = prev; shader.uniforms.glassFade = fade;
    shader.uniforms.glassGain = gain; shader.uniforms.glassK = GLASS; shader.uniforms.glassO = GLASS_OTHER;
  };
}
