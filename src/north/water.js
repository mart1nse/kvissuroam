// The northern lights in the water (Martin, 26 Dec 2026, the first of ten: the aurora mirrored in Vanajavesi beside Häme Castle and in
// Helsinki's harbour, broken by small ripples; and "stars and a moon", its silver path).
//
// The clear water (src/world/scenery.js) mirrored a sky that stood still from the page's start, read off the car's look round: far out that
// is the horizon's grey haze, for a flat mirror seen along it shows nothing higher, and the trunks beside the car lay over a whole lake as long
// bent stripes. Here the water's sky is the live one (shared.js), and it is read as waves show it:
//  - Seen along the water one sees the sides of the waves that lean towards the eye, and those mirror the sky higher up: the steeper
//    the chop the higher (`lift`). So the curtains lie on the far water too, drawn out towards the eye, and broken by the ripples.
//  - The moon's path: how many of the wavelets lean just so that they throw the moon into the eye (the spread of their slopes, the
//    oldest rule for the glitter of the sea), as dashes that come and go, each a few pixels wide however far out it is; past some
//    400 m they are finer than a pixel and lie together as a silver sheen.
// The houses and trees on the far bank come from the true mirror as before (src/world/watermirror.js), and hide both. A phone has none: near its car the look
// round shows them, past some 40 m the sky alone.
import * as THREE from 'three';
import { sunDirection } from '../world/sky.js';
import { LIVE_SKY_GLSL } from './shared.js';

const way = sunDirection();
// (is: how much of all this there is, the look's WATER LIGHTS; whether the true mirror is there; the clock)
export const NORTH_WATER = { way: { value: way }, light: { value: new THREE.Vector3(1, 1, 1) }, is: { value: new THREE.Vector4(1, 0, 0, 0) } };

export const NORTH_WATER_GLSL = /* glsl */ `
${LIVE_SKY_GLSL}
uniform vec3 uMoonWay, uMoonLight;
uniform vec4 uNorthWater;
vec3 gWaterWay = vec3( 0.0, 1.0, 0.0 );
vec3 northWater( vec3 near );
`;
// (after three.js's own lines for the ripples' picture, which it reads)
export const NORTH_WATER_BODY = /* glsl */ `
// (one size of dash: cells drawn out towards the moon as the eye sees the water foreshortened, each blinking to its own beat)
float moonDash( vec2 at, float size ) {
	vec4 n = textureLod( normalMap, at / vec2( 0.32 * size, 0.05 * size * size ) + vec2( 0.37, 0.19 ) * size, 0.0 );
	return smoothstep( 0.62, 0.95, 0.5 + 0.5 * sin( 6.2832 * ( n.r * 2.3 + n.g * 1.7 + uNorthWater.z * 0.35 ) ) );
}
vec3 northWater( vec3 near ) {
	vec3 eye = vWaterW - cameraPosition;
	float far = length( eye.xz ), chop = uWaterFine.w;
	// (the swell further out than the ripples can be told apart: a broad slow read of their own picture)
	vec2 swell = texture2D( normalMap, vWaterW.xz * 0.011 + uWaterFine.yz * 0.6 ).xy * 2.0 - 1.0 + 0.6 * ( texture2D( normalMap, vWaterW.zx * 0.037 - uWaterFine.yz ).xy * 2.0 - 1.0 );
	float low = 1.0 - smoothstep( 0.0, 0.45, gWaterWay.y );
	vec3 d = gWaterWay;
	d.y = max( d.y, 0.0 ) + low * ( 0.05 + 0.13 * chop ) * ( 1.0 + 0.9 * swell.y * smoothstep( 8.0, 60.0, far ) );
	d.xz += 0.05 * swell.x * low * vec2( -d.z, d.x );
	d = normalize( d );
	vec3 sky = textureLod( tLiveSky, skyAt( d ), 1.0 + 1.6 * low ).rgb;
	float own = uNorthWater.y > 0.5 ? 1.0 : smoothstep( 12.0, 42.0, length( vWaterW.xz - uWaterAt.xz ) );
	vec3 col = mix( near, sky, own * uNorthWater.x );
	// the moon's path
	vec3 h = normalize( uMoonWay - normalize( eye ) );
	float lean = dot( h.xz, h.xz ) / ( h.y * h.y ), spread = 0.0016 + 0.0085 * chop, path = exp( - lean / ( 2.0 * spread ) );
	if ( path > 0.004 ) {
		vec2 m = normalize( uMoonWay.xz ), at = vec2( dot( vWaterW.xz, vec2( -m.y, m.x ) ), dot( vWaterW.xz, m ) );
		float o = log2( max( far, 4.0 ) ), o0 = floor( o ), dash = mix( moonDash( at, exp2( o0 ) ), moonDash( at, exp2( o0 + 1.0 ) ), o - o0 );
		float fine = smoothstep( 180.0, 700.0, far );
		col += uMoonLight * uNorthWater.x * ( path * mix( smoothstep( 1.0 - path, 1.25 - path, 0.25 + dash ) * 1.7, 0.42, fine ) );
	}
	return col;
}
`;
