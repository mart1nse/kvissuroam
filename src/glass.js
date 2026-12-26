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
// more, where glass's colour is), and only if it is not less blue than that level (else the dark wall beside a pale
// pane read as the window); or by how much bluer it is; a front of that colour all over, and any surface with no
// picture, is the rest, unless its material says otherwise: `material.userData.glassWin` (a uniform of the material's
// own, so no program more) makes the glass-coloured parts of a hand-built place's merged shapes windows.)
export const GLASS_OTHER = { value: 1 };

// (how dark a pane may be painted and still mirror, from and to, and how softly its mirror ends: 0 as bright as the sky it shows. For the later pages of Estonia, whose Pärnu
// looks down Rüütli into the low sun: its navy shop panes, shaded at the head by src/world/relief.js, stood there as white sheets with a torn dark edge)
export const GLASS_MORE = { value: new THREE.Vector3(0.02, 0.05, 0) };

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
uniform float glassWin;
uniform vec3 glassMore;
#endif`)
    .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
#ifdef GLASS_ENV
	{
		// glass: dark, blue or violet (blue at least as red, well over green), not warm (a lit window), on an upright surface
		vec3 gc = diffuseColor.rgb;
		// (a pale sky-blue pane, clearly bluer than any pastel wall, is glass up to a light blue: Playtech's panes, whose
		// tiles round them are a darker blue-grey; Martin, 16 Dec 2026: "on some building the windows are not mirrored,
		// but some parts around it are")
		// (and a grey-teal pane, the hand-built places' tinted glass, a touch bluer than green and up to a mid tone: Orident's
		// curtain wall; he, at Baeri: "the special build house windows are not mirroring")
		float gbg = gc.b / max( gc.g, 0.004 ), gtop = mix( 0.42, 0.85, smoothstep( 1.45, 1.7, gbg ) );
		float gb = smoothstep( glassMore.x, glassMore.y, gc.b ) * ( 1.0 - smoothstep( gtop - 0.1, gtop, gc.b ) )
			* smoothstep( 0.85, 1.05, gc.b / max( gc.r, 0.004 ) ) * smoothstep( 1.04, 1.16, gbg );
		vec3 gn = inverseTransformDirection( normal, viewMatrix );
		gb *= 1.0 - smoothstep( 0.35, 0.6, abs( gn.y ) );
		gb *= 1.0 - smoothstep( 150.0, 220.0, length( vViewPosition ) );
		// (a window, or the rest: see GLASS_OTHER)
		float gw = 0.0;
		#ifdef USE_MAP
		// (the coarse level by gradients taken outside the branch: inside it some pixels of a 2 x 2 block may not run;
		// some 4.5 levels over the pixel's own, and never finer than a pane with its frame round it, about 90 pixels of the
		// picture: driving up to a front the screen's level went finer than a pane, its middle read as no darker than the
		// level there and lost its window, a dark patch in every pane that grew as the car came near; Martin, 17 Dec 2026)
		vec2 gts = vec2( textureSize( map, 0 ) ), gdu = dFdx( vMapUv ) * gts, gdv = dFdy( vMapUv ) * gts;
		float glod = max( 0.5 * log2( max( max( dot( gdu, gdu ), dot( gdv, gdv ) ), 1e-8 ) ) + 4.5, 6.5 );
		if ( gb > 0.001 ) {
			vec3 gp = sampledDiffuseColor.rgb, ga = textureLod( map, vMapUv, glod ).rgb;
			// (a pane is darker than the front round it, or bluer: the wall right beside a pale pane is darker than the
			// coarse level there too, but less blue than it, so it stays the rest and glows no halo;
			// and a pane is itself blue, not a blue-grey wall made to look bluer by a warm lit window beside it)
			float gpb = gp.b / max( gp.r + gp.g, 0.01 ), gbl = gpb - ga.b / max( ga.r + ga.g, 0.01 );
			gw = max( smoothstep( 0.015, 0.06, dot( ga - gp, vec3( 0.3, 0.5, 0.2 ) ) ) * smoothstep( - 0.01, 0.03, gbl ), smoothstep( 0.04, 0.15, gbl ) ) * smoothstep( 0.68, 0.76, gpb );
		}
		#else
		// (a surface with no picture whose material says its glass-coloured parts are windows: a hand-built place's
		// merged shapes, userData.glassWin)
		gw = glassWin;
		#endif
		// (a curtain wall or a pane whose material says it is glass, userData.glassWin: its teal panes, greener than any
		// window the test above takes, are windows too, up to a light tone; the green glass building at the Toomemägi
		// lap's first corner, he: "the house should be glass", and Orident's see-through ground floor glass)
		if ( glassWin > 0.5 ) {
			// (or cool, blue at least as green and over red: a painted curtain wall's panes from their pale tops to their dark
			// feet, its frames and its lines, Tallinn's centre towers; he: "make all the tall glassy bulding glass")
			float gbr = gc.b / max( gc.r, 0.004 );
			float gt = smoothstep( 0.012, 0.03, gc.b ) * ( 1.0 - smoothstep( 0.8, 0.9, gc.b ) )
				* max( smoothstep( 0.78, 0.9, gbg ) * smoothstep( 1.3, 1.6, gc.g / max( gc.r, 0.004 ) ),
					smoothstep( 0.96, 1.04, gbg ) * smoothstep( 1.04, 1.12, gbr ) );
			gb = max( gb, gt * ( 1.0 - smoothstep( 0.35, 0.6, abs( gn.y ) ) ) * ( 1.0 - smoothstep( 150.0, 220.0, length( vViewPosition ) ) ) );
			// (a pane, not its frame: the frames and lines are a near grey, a pane clearly bluer than red, so the grid of
			// panes stays and a front seen flat is not one even sheet of the sky)
			gw = max( gw, gt * max( smoothstep( 0.03, 0.06, gc.b - gc.r ), 1.0 - smoothstep( 0.96, 1.04, gbg ) ) );
		}
		// (a painted pane's own light and dark carried into its mirror, so a curtain wall seen flat keeps its panes and
		// their shades and is not one even sheet of the sky)
		float gm = 1.0;
		#ifdef USE_MAP
		if ( glassWin > 0.5 && gb > 0.001 ) {
			vec3 gq = textureLod( map, vMapUv, glod ).rgb;
			gm = clamp( dot( sampledDiffuseColor.rgb, vec3( 0.3, 0.5, 0.2 ) ) / max( dot( gq, vec3( 0.3, 0.5, 0.2 ) ), 0.02 ), 0.45, 1.5 ) * ( 2.0 - max( glassWin, 1.0 ) );      // (glassWin 1.4: a pane that mirrors six tenths)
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
			// (a see-through pane mirrors as a solid one does: the blending takes its colour times its cover, so the mirror
			// is given back divided by it, and what stands behind is dimmed by half where it mirrors, as a pane before a lit
			// room is; Orident's ground floor, 0.34, whose pale blinds showed through unmirrored; he, 17 Dec 2026: "the 1st
			// floor glass does not seem to be mirroring OR it could be that the shades ... are blocking the mirror")
			if ( diffuseColor.a < 0.999 ) diffuseColor.a = mix( diffuseColor.a, 1.0, 0.5 * gb * min( 1.0, gk ) );
			ge *= glassGain * gfr * gb * gk * gm;
			ge /= 1.0 + glassMore.z * max( ge.r, max( ge.g, ge.b ) );
			totalEmissiveRadiance += ge / max( diffuseColor.a, 0.2 );
		}
	}
#endif`);
  THREE.MeshLambertMaterial.prototype.onBeforeCompile = function glassHook(shader) {
    shader.defines = { ...(shader.defines || {}), GLASS_ENV: '' };
    shader.uniforms.glassEnv = env; shader.uniforms.glassPrev = prev; shader.uniforms.glassFade = fade;
    shader.uniforms.glassGain = gain; shader.uniforms.glassK = GLASS; shader.uniforms.glassO = GLASS_OTHER;
    shader.uniforms.glassMore = GLASS_MORE;
    shader.uniforms.glassWin = { value: Number(this.userData?.glassWin || 0) };
  };
}
