// A car inside a building one drives into (Martin, 28 Dec 2026: "think of some simple mirroring on the car when driving inside. some regular warm light from above and lets it
// just transition nicely when going in and coming out"). The halls' own light is baked into their walls (src/world/halllight.js), but the car in them kept the evening's: the
// sky's soft light, lilac or green, on its paint, the sun's too where no shadow is drawn, and on the lower graphics levels the open sky in its bonnet under a roof.
//
// So in a hall the paint, the glass and the wheels have a room's light: warm and soft from above, the sun and the sky gone, and in what they mirror rows of round lamps along the
// ceiling. Those hang at the hall's own height and stay where they are, so they glide over the bonnet, the roof and the boot as the car goes. They are worked out from the ray a surface
// sends up: no picture, no lamp, no drawing. Where the car's look round is on (src/reflect.js), what it shows of the hall stays under them.
//
// In and out: whether the car's nose and its tail are under a hall's ceiling is asked each frame, each eased over some half a second, and the light lies between the two along the
// car. So it comes in at the bonnet and leaves by the boot, and a car that stops in a doorway stands half in it. What stands over 7 m from the car (one parked outside the wall) has none of it.
//
// Lines in three.js's own chunks behind the hook the standard and physical materials share: no program more; out of doors one look at a uniform. `?roomlight=0` without.
import * as THREE from 'three';

// at: the car's middle and the way it looks (x, z, x, z); k: how far in its tail and its nose are, the ceiling's height, how much of the look round's own picture stays
export const CAR_ROOM = { at: { value: new THREE.Vector4(0, 0, 0, 1) }, k: { value: new THREE.Vector4(0, 0, 5, 0) } };

const PARS = /* glsl */ `
#ifdef CAR_ROOM
uniform vec4 carRoomAt;
uniform vec4 carRoomK;
const vec3 ROOM_WARM = vec3( 1.0, 0.63, 0.35 );
// what a ray sees in there: a lit ceiling, darker walls and floor, and the lamps, every 4.6 by 3.8 m, as soft as the surface is rough;
// where one is too fine for a pixel (a flat ray far down the hall) their mean
vec3 roomSeen( const in vec3 p, const in vec3 r, const in float rough ) {
	vec3 c = ROOM_WARM * mix( 0.07, 0.26, smoothstep( -0.25, 0.7, r.y ) );
	float up = max( r.y, 0.04 );
	vec2 q = ( p.xz + r.xz * ( max( carRoomK.z - p.y, 1.0 ) / up ) ) / vec2( 4.6, 3.8 );
	vec2 w = fwidth( q );
	float soft = 0.05 + 0.5 * rough + max( w.x, w.y ) * 0.7;
	float lamp = 1.0 - smoothstep( 0.13 - soft * 0.5, 0.13 + soft, length( fract( q ) - 0.5 ) );
	lamp = mix( lamp / ( 1.0 + 9.0 * rough ), 0.08, smoothstep( 0.3, 0.7, soft ) );
	return c + vec3( 1.0, 0.7, 0.4 ) * ( 4.6 * lamp * smoothstep( 0.04, 0.3, r.y ) );
}
#endif
`;

const SEEN = /* glsl */ `
#if defined( CAR_ROOM ) && defined( STANDARD ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	float carIn = 0.0;
	if ( carRoomK.x + carRoomK.y > 0.0 ) {
		vec3 crP = cameraPosition + ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz;
		vec2 crD = crP.xz - carRoomAt.xy;
		carIn = mix( carRoomK.x, carRoomK.y, smoothstep( -2.2, 2.2, dot( crD, carRoomAt.zw ) ) ) * ( 1.0 - smoothstep( 4.0, 7.0, length( crD ) ) );
		vec3 crN = transformDirectionByInverseViewMatrix( geometryNormal, viewMatrix );
		vec3 crSoft = ROOM_WARM * ( 0.95 + 0.55 * crN.y );
		irradiance = mix( irradiance, crSoft * 0.5, carIn );
		iblIrradiance = mix( iblIrradiance, crSoft * 0.7, carIn );
		vec3 crR = transformDirectionByInverseViewMatrix( reflect( - geometryViewDir, geometryNormal ), viewMatrix );
		radiance = mix( radiance, radiance * carRoomK.w + roomSeen( crP, crR, material.roughness ), carIn );
		#ifdef USE_CLEARCOAT
			crR = transformDirectionByInverseViewMatrix( reflect( - geometryViewDir, geometryClearcoatNormal ), viewMatrix );
			clearcoatRadiance = mix( clearcoatRadiance, clearcoatRadiance * carRoomK.w + roomSeen( crP, crR, material.clearcoatRoughness ), carIn );
		#endif
	}
#endif
`;

// (the sun: gone under a roof, whether its shadow is drawn or not)
const SUN = /* glsl */ `
#if defined( CAR_ROOM ) && defined( STANDARD ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	reflectedLight.directDiffuse *= 1.0 - carIn;
	reflectedLight.directSpecular *= 1.0 - carIn;
	#ifdef USE_CLEARCOAT
		clearcoatSpecularDirect *= 1.0 - carIn;
	#endif
#endif
`;

// The lines: before carFacing (src/reflect.js: which way a surface faces says how much of it all it gives back, the lamps too). The hook: after it and envFade, which set theirs anew.
export function roomLight() {
  const C = THREE.ShaderChunk;
  C.lights_physical_pars_fragment += PARS;
  C.lights_fragment_maps += SEEN;
  C.lights_fragment_end += SUN;
}
export function roomLightHook() {
  for (const proto of [THREE.MeshPhysicalMaterial.prototype, THREE.MeshStandardMaterial.prototype]) {
    const before = proto.onBeforeCompile;
    proto.onBeforeCompile = function (shader, renderer) {
      before.call(this, shader, renderer);
      shader.uniforms.carRoomAt = CAR_ROOM.at; shader.uniforms.carRoomK = CAR_ROOM.k;
      shader.fragmentShader = '#define CAR_ROOM\n' + shader.fragmentShader;
    };
  }
}

const EASE = 0.55, HALF = 2;      // (s; m from the car's middle to where its nose and its tail are asked)
let nose = 0, tail = 0, high = 5;
const smooth = (v) => v * v * (3 - 2 * v);
// Once a frame. car: the one looked at; mirrored: its picture of the place is a look round's (else the open sky's, of which nothing is to be left in there)
export function roomLightFrame(car, world, dt, mirrored) {
  const sx = Math.sin(car.yaw), sz = -Math.cos(car.yaw), y = car.y + 0.6, step = Math.min(0.1, dt) / EASE;
  const a = world.roomOver(car.x + sx * HALF, y, car.z + sz * HALF), b = world.roomOver(car.x - sx * HALF, y, car.z - sz * HALF);
  const top = Math.max(a, b);
  // (its lamps hang no lower than a car's height over the car and no higher than still shows a few large ones, not a rash of dots; a vault's height comes slowly, or they would swim)
  if (top > 0) { const h = car.y + Math.min(5, Math.max(3.2, top - car.y)); high = nose + tail === 0 ? h : high + (h - high) * Math.min(1, dt * 0.8); }
  nose = a > 0 ? Math.min(1, nose + step) : Math.max(0, nose - step);
  tail = b > 0 ? Math.min(1, tail + step) : Math.max(0, tail - step);
  CAR_ROOM.at.value.set(car.x, car.z, sx, sz);
  CAR_ROOM.k.value.set(smooth(tail), smooth(nose), high, mirrored ? 0.4 : 0);
}
