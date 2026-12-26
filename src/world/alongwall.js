// A wall is not one flat tone from end to end (26 Dec 2026, Martin, of the table of what each city has: "also invlude the shading of buildings that seem quite
// flat from one end ot the other"). A flat wall has one normal, so the sun and the sky light all of it alike, and `wFall` (rooms.js) only makes it darker
// downwards. Four soft things along it, for the house recipes of every city and, by the plain material's own lines (src/glass.js), for the painted and hand-built walls:
//  - light lies in pools some 20 m wide over the town, as it comes in between houses and crowns: one slow noise of the place on the map, so it goes round a
//    corner and on to the next house without a seam, and dark pools lean to violet, light ones to the low sun;
//  - a recipe's wall is lighter at the end nearer the sun, the longer the wall the more (a shed's or a bay's few metres stay as they were);
//  - paint is bleached in some broad stretches of a few metres and fresh in others, paler, never darker or dirty;
//  - seen flat along it a wall gives back some of the haze's colour, so its far end is never its near end's tone.
// No picture, program or drawing: one noise more a plain wall's pixel, none in the recipes'. `?alongwall=0` without; the look's `along` WALLS NOT FLAT.
import * as THREE from 'three';
import { EE_MORE, HEL, HML, RIGA } from '../city.js';
import { SUN_AZIMUTH } from './sky.js';

export const ALONG = (HML || HEL || RIGA || EE_MORE) && !/[?&]alongwall=0\b/.test(typeof location === 'undefined' ? '' : location.search);
export const WALL_ALONG = { value: 1 };

const f = (v) => v.toFixed(4), v3 = (a) => `vec3(${a.map(f).join(', ')})`;
// (what a pool of shade and one of light do to a wall: before the northern lights the light is a cold one, elsewhere the evening's)
const [DIM, LIT] = HML || HEL ? [[-0.43, -0.4, -0.3], [0.29, 0.34, 0.36]] : [[-0.43, -0.415, -0.27], [0.38, 0.3, 0.17]];

// p: the place on the map (m); needs nothing of the program it stands in
export const POOL_GLSL = /* glsl */ `
  uniform float uAlong;
  float aH(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float aNoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); return mix(mix(aH(i), aH(i + vec2(1.0, 0.0)), f.x), mix(aH(i + vec2(0.0, 1.0)), aH(i + 1.0), f.x), f.y); }
  // -1 in the shade of a pool, 1 in its light
  float aPool(vec3 p) { return smoothstep(0.1, 0.82, aNoise(p.xz * 0.052 + vec2(p.y * 0.021, p.y * -0.017))) * 2.0 - 1.0; }`;
const TONE = `
  vec3 aTone(float t) { return 1.0 + uAlong * (t < 0.0 ? ${v3(DIM)} * -t : ${v3(LIT)} * t); }
  // how flat the eye looks along the wall: 0 seen from before it, up to a quarter
  float aFlat(vec3 dv, vec3 wn) { float k = max(0.0, 1.0 - abs(dot(dv, wn)) * inversesqrt(dot(dv, dv) + 0.01)); k *= k; return min(0.6, 0.26 * uAlong) * k * k; }`;
const TONE_GLSL = `
  uniform float uAlong;${TONE}`;

// The recipes' walls know where they begin and how long they are, so the pools are worked out at a wall's corners alone: four figures along it, 6 bits each in the one
// number a corner hands over (`aPools`), and a pixel only goes from one to the next. (A noise in every pixel was most of what all this cost.) None past the haze's
// thick part, where nobody sees them: they go to nothing before that. at: the corner on the map, n the wall's way out, u how far along its L metres it stands.
export const ALONG_VERTEX = /* glsl */ `
  ${POOL_GLSL}
  float aPools(vec3 at, vec3 n, float u, float L) {
    float near = uAlong > 0.0 && abs(n.y) < 0.5 ? 1.0 - smoothstep(120.0, 170.0, distance(at, cameraPosition)) : 0.0, k = 0.0;
    if (near <= 0.0) return 8521760.0;                             // (32 in each of the four: neither shade nor light)
    vec3 T = vec3(n.z, 0.0, -n.x), a = at - T * u; a.y = 0.0;
    for (int i = 3; i >= 0; i--) k = k * 64.0 + floor((aPool(a + T * L * float(i) / 3.0) * near * 0.5 + 0.5) * 63.0 + 0.5);
    return k;
  }`;

// u along a wall L metres long, dv from the eye to it, wn its way out (world), seed the house's, pools what its corner handed over, mo the wall's own mottle
// (the haze's own colour is declared after these lines and before the program's body: a name for it there)
export const ALONG_GLSL = /* glsl */ `
#ifdef USE_FOG
#define HAZE_AT fogColor
#else
#define HAZE_AT c
#endif
${TONE_GLSL}
  vec3 wAlong(vec3 c, float u, float L, float mo, vec3 dv, vec3 wn, float seed, float pools, vec3 haze) {
    if (uAlong <= 0.0) return c;
    float s = clamp(u / max(L, 1.0), 0.0, 1.0), x = min(s * 3.0, 2.999), f = fract(x);
    int k = int(pools) >> (int(x) * 6);
    float pool = mix(float(k & 63), float((k >> 6) & 63), f * f * (3.0 - 2.0 * f)) * (2.0 / 63.0) - 1.0;
    float ends = (s * 2.0 - 1.0) * dot(vec2(wn.z, -wn.x), vec2(${f(Math.sin(SUN_AZIMUTH))}, ${f(-Math.cos(SUN_AZIMUTH))})) * smoothstep(4.0, 16.0, L);
    // (bleached: paler and less coloured, some metres of a wall in every dozen or so, its edges metres wide and uneven by the wall's own mottle)
    float b = smoothstep(0.5, 1.0, abs(fract(u * 0.07 + seed * 9.0 + mo * 0.3) * 2.0 - 1.0)) * min(1.0, uAlong * 0.7);
    c = mix(c, mix(vec3(dot(c, vec3(0.3, 0.55, 0.15))), c, 0.7) * 1.1 + 0.006, b) * aTone(clamp(pool * 0.75 + ends * 0.6, -1.0, 1.0));
    return mix(c, haze, aFlat(dv, wn));
  }`;

// Every plain material's own lines (three.js's Lambert: the painted fronts, the hand-built places, the landmarks), as src/glass.js has its own there: on an upright
// surface alone, by the place on the map. The kind's one hook sets the define, so no program is added; a material with a hook of its own is left as it is unless
// that calls the kind's. Called after glassMirror, whose hook it goes round; and laid on after its lines, which know a pane by its colour: a grey wall in a pool of
// shade is as blue as one.
export function wallsAlong() {
  if (!ALONG) return;
  const L = THREE.ShaderLib.lambert;
  L.fragmentShader = L.fragmentShader
    .replace('#include <common>', `#include <common>
#ifdef WALL_ALONG
${POOL_GLSL}${TONE}
#endif`)
    .replace('#include <lights_lambert_fragment>', `#ifdef WALL_ALONG
	{
		vec3 an = inverseTransformDirection( normal, viewMatrix );
		float ak = 1.0 - smoothstep( 0.35, 0.6, abs( an.y ) );
		if ( ak * uAlong > 0.0 ) {
			// (inverseTransformDirection, but for its length)
			vec3 av = - ( vec4( vViewPosition, 0.0 ) * viewMatrix ).xyz;
			diffuseColor.rgb *= mix( vec3( 1.0 ), aTone( aPool( cameraPosition + av ) * 0.85 ), ak );
			#ifdef USE_FOG
			diffuseColor.rgb = mix( diffuseColor.rgb, fogColor, ak * aFlat( av, an ) );
			#endif
		}
	}
#endif
#include <lights_lambert_fragment>`);
  const was = THREE.MeshLambertMaterial.prototype.onBeforeCompile;
  THREE.MeshLambertMaterial.prototype.onBeforeCompile = function alongHook(shader, renderer) {
    was?.call(this, shader, renderer);
    shader.defines = { ...(shader.defines || {}), WALL_ALONG: '' };
    shader.uniforms.uAlong = WALL_ALONG;
  };
}
