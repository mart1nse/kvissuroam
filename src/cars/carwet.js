// The player's car picks up the place as it drives (Martin, 15 Dec 2026, at Rapla's damp track: "some drops on the
// back and even sth on the roof would be cool to see if it gets abit damp/dirty. oh also, accoun tthe gravel track to
// the same scenario", then "dirty only on gravel, lets keep the tarmac part wet but not dirty"). The garage cleans it.
//
// Where it lands (as a real car's does): the back most, as the car's own wake pulls the tyres' mist onto it, higher up
// the boot the wetter it gets; the lower sides behind the wheels, from the spray; the bottoms of the bumpers, the sills
// and the wheels; the roof a little, from what a puddle throws up at speed. Damp tarmac gives a fine mist, a puddle a
// lot at once, a wheel spinning in water the back. Only the supermoto loop's gravel makes it dirty: dust where it is
// dry, mud where water stands, and a puddle on tarmac or grass washes the sides a little.
//
// Nothing is drawn for it and no picture is kept. Every physical material (the cars' paint, glass, scans, lamps) has
// the lines in its own program, made before any program is (lines in three.js's chunks, as carFacing in
// src/reflect.js), and they do nothing outside the player's car's box: where a surface lies on the car comes from the
// car's own frame (`inv`, the car's matrix turned round), so the zones are the same on every kind and every scan.
// Drops are made in the program from the place on the car (cells of 2.5 cm, one drop or none in each): a drop bends
// the surface under it, so the mirror the paint already reads is bent too, and it is glassy; far away, where a drop
// would be under a pixel, the drops give way to an even wet film. Dirt is a splatter from noise of the same places:
// the paint duller and brown under it, the clear coat gone, the glass less clear, a lamp dimmer.
import * as THREE from 'three';
import { DAMP } from '../world/terrain.js';

// rear, top, side, low: how wet (0..1) and how dirty each zone is; box: the car's half length, half width, height,
// and 1 while anything shows; mud: 0 dry dust .. 1 wet mud
export const WET = {
  inv: { value: new THREE.Matrix4() }, mat: { value: new THREE.Matrix4() },
  wet: { value: new THREE.Vector4() }, dirt: { value: new THREE.Vector4() },
  box: { value: new THREE.Vector4(2.3, 0.9, 1.4, 0) }, mud: { value: 0 },
};

const PARS = /* glsl */ `
#ifdef PHYSICAL
varying vec3 vWetP;
varying vec3 vWetN;
uniform mat4 uWetInv;
uniform mat4 uWetMat;
uniform vec4 uWet;
uniform vec4 uDirt;
uniform vec4 uWetBox;
uniform float uWetMud;
float wetHash( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float wetNoise( vec3 x ) {
	vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f );
	return mix( mix( mix( wetHash( i ), wetHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( wetHash( i + vec3( 0, 1, 0 ) ), wetHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
		mix( mix( wetHash( i + vec3( 0, 0, 1 ) ), wetHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( wetHash( i + vec3( 0, 1, 1 ) ), wetHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
#endif
`;

const VERT = /* glsl */ `
#ifdef PHYSICAL
{
	vec4 wetW = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		wetW = batchingMatrix * wetW;
	#endif
	#ifdef USE_INSTANCING
		wetW = instanceMatrix * wetW;
	#endif
	wetW = modelMatrix * wetW;
	vWetP = ( uWetInv * wetW ).xyz;
	vWetN = mat3( uWetInv ) * ( mat3( modelMatrix ) * objectNormal );
}
#endif
`;

// before the material's light figures are taken: the paint's colour, roughness and the normals the mirror is read by
const FRAG_PRE = /* glsl */ `
#ifdef PHYSICAL
float wetDrop = 0.0, wetMask = 0.0, dirtMask = 0.0;
if ( uWetBox.w > 0.5 ) {
	vec3 wp = vWetP;
	vec3 out3 = abs( wp - vec3( 0.0, 0.5 * uWetBox.z, 0.0 ) ) - vec3( uWetBox.y, 0.5 * uWetBox.z, uWetBox.x );
	if ( max( max( out3.x, out3.y ), out3.z ) < 0.15 ) {
		vec3 wn = normalize( vWetN );
		float zt = clamp( wp.z / uWetBox.x * 0.5 + 0.5, 0.0, 1.0 );     // 0 the nose .. 1 the tail
		float yt = clamp( wp.y / uWetBox.z, 0.0, 1.0 );                  // 0 the ground .. 1 the roof
		// the zones, each as much as its own wetness lets it reach: the back's wet climbs the boot as it grows
		float rearW = max( smoothstep( 0.1, 0.6, wn.z ), 0.7 * smoothstep( 0.84, 0.98, zt ) );
		float topW = smoothstep( 0.45, 0.85, wn.y ) * smoothstep( 0.45, 0.7, yt );
		float sideW = smoothstep( 0.35, 0.8, abs( wn.x ) ) * mix( 0.45, 1.0, zt );
		float lowW = 1.0 - smoothstep( 0.08, 0.3, yt );
		vec4 reachW = vec4( 0.3, 0.0, 0.2, 0.0 ) + 0.75 * uWet;
		vec4 reachD = vec4( 0.25, 0.0, 0.15, 0.0 ) + vec4( 0.55, 0.0, 0.45, 0.0 ) * uDirt;
		float rW = rearW * ( 1.0 - smoothstep( reachW.x, reachW.x + 0.25, yt ) ), sW = sideW * ( 1.0 - smoothstep( reachW.z, reachW.z + 0.2, yt ) );
		float rD = rearW * ( 1.0 - smoothstep( reachD.x, reachD.x + 0.25, yt ) ), sD = sideW * ( 1.0 - smoothstep( reachD.z, reachD.z + 0.2, yt ) );
		float wet = max( max( uWet.x * rW, uWet.y * topW ), max( uWet.z * sW, uWet.w * lowW ) );
		float dirt = max( max( uDirt.x * rD, uDirt.y * topW ), max( uDirt.z * sD, uDirt.w * lowW ) );
		// (in patches, not evenly)
		float n1 = wetNoise( wp * 3.1 ), n2 = wetNoise( wp * 11.0 + 7.0 ), n3 = wetNoise( wp * 37.0 + 3.0 );
		wet = clamp( wet * ( 0.55 + 0.9 * n1 ), 0.0, 1.0 );
		// the dirt: a splatter, thick low down and thinning upwards, specks over it
		float sp = 0.5 * n1 + 0.32 * n2 + 0.18 * n3;
		dirtMask = clamp( ( dirt * 1.4 - 0.92 + sp + 0.3 * lowW ) * 3.0, 0.0, 1.0 ) * min( 1.0, dirt * 4.0 );
		// the drops: a cell of 2.5 cm holds one or none, on the plane the surface faces most (taller on upright ones,
		// where they run)
		vec3 an = abs( wn );
		bool onTop = an.y > max( an.x, an.z ), onSide = !onTop && an.x > an.z;
		vec2 uv = onTop ? wp.xz : onSide ? wp.zy : wp.xy;
		uv *= onTop ? vec2( 30.0 ) : vec2( 30.0, 20.0 );
		vec2 id = floor( uv ), f = fract( uv ) - 0.5;
		float hx = wetHash( vec3( id, 1.7 ) ), hy = wetHash( vec3( id, 5.3 ) ), hz = wetHash( vec3( id, 9.1 ) );
		vec2 d = ( f - ( vec2( hy, hz ) - 0.5 ) * 0.4 ) / ( 0.1 + 0.3 * hy * hy * hy );
		float dd = dot( d, d );
		float px = max( fwidth( uv.x ), fwidth( uv.y ) );               // cells a pixel
		float sharp = 1.0 - smoothstep( 0.2, 0.55, px );
		wetDrop = step( hx, wet * 0.5 ) * ( 1.0 - smoothstep( 0.6, 1.0, dd ) ) * sharp;
		wetMask = wet;
		// a drop's dome bends the surface (and the mirror read by it) outwards from its middle
		vec3 tA = onTop ? vec3( 1.0, 0.0, 0.0 ) : onSide ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
		vec3 tB = onTop ? vec3( 0.0, 0.0, 1.0 ) : vec3( 0.0, 1.0, 0.0 );
		vec3 bend = mat3( viewMatrix ) * ( mat3( uWetMat ) * ( tA * d.x + tB * d.y ) );
		normal = normalize( normal + bend * 0.45 * wetDrop );
		#ifdef USE_CLEARCOAT
			clearcoatNormal = normalize( clearcoatNormal + bend * 0.45 * wetDrop );
		#endif
		// wet paint is deeper and glossier; a drop is glass; the dirt dull and brown (wet mud darker and shinier)
		vec3 mudC = mix( vec3( 0.26, 0.22, 0.165 ), vec3( 0.075, 0.058, 0.043 ), uWetMud ) * ( 0.8 + 0.4 * n2 );
		float wetFilm = wet * mix( 0.6, 1.0, 1.0 - sharp );
		diffuseColor.rgb *= 1.0 - 0.22 * wetFilm - 0.12 * wetDrop;
		roughnessFactor = mix( roughnessFactor, roughnessFactor * 0.45, wetFilm );
		diffuseColor.rgb = mix( diffuseColor.rgb, mudC, 0.85 * dirtMask );
		diffuseColor.a = mix( diffuseColor.a, max( diffuseColor.a, 0.88 ), 0.85 * dirtMask );
		roughnessFactor = mix( roughnessFactor, mix( 0.9, 0.55, uWetMud ), dirtMask );
		metalnessFactor *= 1.0 - dirtMask;
		roughnessFactor = mix( roughnessFactor, 0.02, wetDrop * ( 1.0 - 0.6 * dirtMask ) );
		totalEmissiveRadiance *= 1.0 - 0.6 * dirtMask;
	}
}
#endif
`;
// after: the clear coat's own figures
const FRAG_POST = /* glsl */ `
#if defined( PHYSICAL ) && defined( USE_CLEARCOAT )
	material.clearcoat *= 1.0 - 0.9 * dirtMask;
	material.clearcoatRoughness = mix( material.clearcoatRoughness, 0.02, wetDrop );
#endif
`;

let shaderOn = false;
// The lines into three.js's chunks and the figures into every physical material's program: once, before any program
// is made (so no material gets a program it would not have had, and none is made while somebody drives).
export function carWetShader() {
  if (shaderOn) return;
  shaderOn = true;
  const C = THREE.ShaderChunk;
  C.common += PARS;
  C.project_vertex += VERT;
  C.lights_physical_fragment = FRAG_PRE + C.lights_physical_fragment + FRAG_POST;
  // (the hook every physical material shares, src/reflect.js: wrapped, the same function for all, so one program
  // stays one program)
  const proto = THREE.MeshPhysicalMaterial.prototype, before = proto.onBeforeCompile;
  proto.onBeforeCompile = function (shader, renderer) {
    before.call(this, shader, renderer);
    shader.uniforms.uWetInv = WET.inv; shader.uniforms.uWetMat = WET.mat;
    shader.uniforms.uWet = WET.wet; shader.uniforms.uDirt = WET.dirt;
    shader.uniforms.uWetBox = WET.box; shader.uniforms.uWetMud = WET.mud;
  };
}

// the evening's damp: what a car driving on reaches by it alone (rear, top, side, low), and how fast
const MIST = [0.55, 0.25, 0.4, 0.6], MIST_RATE = [0.03, 0.02, 0.025, 0.035];
const sat = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
// The wetness and dirt of the player's car, kept from frame to frame: `update` from the frame (what is under its
// wheels), `frame` as the scene is drawn (where the car is), `reset` in the garage.
// splash: Rapla's (src/world/rpl/splash.js), which knows how much water stands where.
export function createCarWet() {
  const W = [0, 0, 0, 0], D = [0, 0, 0, 0];      // rear, top, side, low
  let mudMass = 0, dustMass = 0, model = null;
  const add = (A, i, r) => { A[i] = sat(A[i] + (1 - A[i]) * r); };
  const show = () => {
    WET.wet.value.set(W[0], W[1], W[2], W[3]);
    WET.dirt.value.set(D[0], D[1], D[2], D[3]);
    WET.mud.value = mudMass + dustMass > 0 ? mudMass / (mudMass + dustMass) : 0;
    WET.box.value.w = Math.max(...W, ...D) > 0.004 ? 1 : 0;
  };
  return {
    W, D,
    // the car's frame for the programs: after three.js has placed everything for this drawing (scene.onBeforeRender)
    frame(m) {
      model = m;
      if (!m?.group || WET.box.value.w < 0.5) return;
      const s = m.size;
      if (s) WET.box.value.set(s.length / 2, s.width / 2, s.height, 1);
      WET.mat.value.copy(m.group.matrixWorld);
      WET.inv.value.copy(m.group.matrixWorld).invert();
    },
    update(car, world, splash, dt) {
      if (!car || dt <= 0 || car.airborne || car.onHigh) return;
      dt = Math.min(dt, 0.1);
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), sx = Math.cos(car.yaw), sz = Math.sin(car.yaw);
      const v = Math.hypot(car.vx, car.vy), fast = sat((v - 3) / 18), high = sat((v - 12) / 15);
      const ht = car.spec.track / 2, b = car.b ?? car.spec.wheelbase / 2;
      let deep = 0, fine = 0, gravel = 0, gDeep = 0, gFine = 0, wash = 0, spinWet = 0, spinGravel = 0;
      for (let w = 0; w < 4; w++) {
        const along = w < 2 ? car.a : -b, side = w & 1 ? 1 : -1;
        const x = car.x + fx * along + sx * side * ht, z = car.z + fz * along + sz * side * ht;
        const surf = world.surfaceAt(x, z), d = splash?.depth(x, z, surf) || [0, 0];
        const dp = d[0] / 4, fn = d[1] / 4;
        deep += dp; fine += fn;
        const spin = sat((Math.abs((w < 2 ? car.slipVF : car.slipVR) || 0) - 1.2) / 4);
        spinWet += spin * Math.max(d[0], 0.45 * d[1]) / 4;
        if (surf === 2) { gravel += 0.25; gDeep += dp; gFine += fn; spinGravel += spin / 4; }
        else wash += dp;
      }
      // water: a fine mist off damp tarmac, much more from a puddle, the roof only from a puddle at speed (and a
      // little of the mist: the car drives through what it throws)
      const r = dt * fast;
      add(W, 0, r * (0.05 * fine + 0.7 * deep) + dt * 0.9 * spinWet);
      add(W, 1, r * 0.012 * fine + dt * 0.3 * deep * high);
      add(W, 2, r * (0.035 * fine + 1.2 * deep));
      add(W, 3, r * (0.06 * fine + 1.0 * deep) + dt * 0.4 * spinWet);
      // and the evening's damp itself (the film over all the tarmac, the dew on the grass: the look's `film`): the
      // racing line is dry of standing water, but a lap or two leaves the back misted and a few drops on the roof
      if (gravel < 1) {
        const k = r * (1 - gravel) * Math.min(1.5, (DAMP.film?.value ?? 0.3) / 0.3);
        for (let i = 0; i < 4; i++) if (W[i] < MIST[i]) W[i] += (MIST[i] - W[i]) * k * MIST_RATE[i];
      }
      // and it dries where nothing is thrown, faster in the wind of the car's speed; a car standing keeps its drops
      if (deep + fine < 0.01 && spinWet < 0.01 && !(DAMP.film?.value > 0.05)) {
        const dry = dt * (0.002 + 0.008 * fast);
        for (let i = 0; i < 4; i++) W[i] -= W[i] * dry * (i === 1 ? 1.5 : 1);
      }
      // dirt: the gravel's dust where it is dry, its mud where water stands; a wheel spinning there throws it at the back
      if (gravel > 0) {
        const mud = gDeep + 0.5 * gFine, dust = Math.max(0, gravel - mud);
        add(D, 0, r * (0.012 * dust + 0.2 * mud) + dt * 0.16 * spinGravel);
        add(D, 1, r * 0.004 * dust + dt * 0.03 * mud * high);
        add(D, 2, r * (0.018 * dust + 0.28 * mud));
        add(D, 3, r * (0.028 * dust + 0.32 * mud) + dt * 0.08 * spinGravel);
        mudMass += r * mud; dustMass += r * 0.1 * dust;
      }
      // a puddle off the gravel washes the sides and the bottom a little
      if (wash > 0.01) { D[2] -= D[2] * r * 0.4 * wash; D[3] -= D[3] * r * 0.4 * wash; }
      show();
    },
    // as it was given (the garage)
    reset() {
      W.fill(0); D.fill(0); mudMass = dustMass = 0;
      show();
    },
    // for trying it out: __game.carwet.set({ wet: [1, 0.4, 0.8, 1], dirt: [0, 0, 0, 0], mud: 0 })
    set({ wet, dirt, mud } = {}) {
      if (wet) for (let i = 0; i < 4; i++) W[i] = sat(wet[i] ?? 0);
      if (dirt) for (let i = 0; i < 4; i++) D[i] = sat(dirt[i] ?? 0);
      if (mud !== undefined) { mudMass = mud; dustMass = 1 - mud; }
      show();
      if (model) this.frame(model);
    },
  };
}
