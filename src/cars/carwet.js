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
// would be under a pixel, the drops give way to an even wet film. Dirt is an even film, thicker here than there by
// noise of the same places:
// the paint duller and brown under it, the clear coat gone, the glass less clear, a lamp dimmer.
import * as THREE from 'three';
import { DAMP } from '../world/terrain.js';
import { groundOf } from '../world/rpl/splash.js';
import { dried } from '../wetalpha.js';

// rear, top, side, low: how wet (0..1) and how dirty each zone is; box: the car's half length, half width, height,
// and 1 while anything shows; mud: 0 dry dust .. 1 wet mud
export const WET = {
  inv: { value: new THREE.Matrix4() }, mat: { value: new THREE.Matrix4() },
  wet: { value: new THREE.Vector4() }, dirt: { value: new THREE.Vector4() },
  box: { value: new THREE.Vector4(2.3, 0.9, 1.4, 0) }, mud: { value: 0 },
  wheel: { value: new THREE.Vector4(1.35, 0.32, 0, 0) },
};

const PARS = /* glsl */ `
#ifdef STANDARD
varying vec3 vWetP;
varying vec3 vWetN;
uniform mat4 uWetInv;
uniform mat4 uWetMat;
uniform vec4 uWet;
uniform vec4 uDirt;
uniform vec4 uWetBox;
uniform float uWetMud;
uniform vec4 uWetWheel;
// (hashes without stripes along a row of cells, Dave Hoskins's)
float wetHash( vec3 p ) { p = fract( p * 0.1031 ); p += dot( p, p.zyx + 31.32 ); return fract( ( p.x + p.y ) * p.z ); }
const mat3 WET_TURN = mat3( 0.8795, 0.3915, -0.2709, -0.2709, 0.8795, 0.3915, 0.3915, -0.2709, 0.8795 );
vec2 wetHash2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
vec4 wetHash4( vec2 p ) { vec4 q = fract( vec4( p.xyxy ) * vec4( 0.1031, 0.1030, 0.0973, 0.1099 ) ); q += dot( q, q.wzxy + 33.33 ); return fract( ( q.xxyz + q.yzzw ) * q.zywx ); }
float wetNoise( vec3 x ) {
	vec3 i = floor( x ), f = fract( x ); f = f * f * f * ( f * ( f * 6.0 - 15.0 ) + 10.0 );
	return mix( mix( mix( wetHash( i ), wetHash( i + vec3( 1, 0, 0 ) ), f.x ), mix( wetHash( i + vec3( 0, 1, 0 ) ), wetHash( i + vec3( 1, 1, 0 ) ), f.x ), f.y ),
		mix( mix( wetHash( i + vec3( 0, 0, 1 ) ), wetHash( i + vec3( 1, 0, 1 ) ), f.x ), mix( wetHash( i + vec3( 0, 1, 1 ) ), wetHash( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z );
}
#endif
`;

const VERT = /* glsl */ `
#ifdef STANDARD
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
#ifdef STANDARD
float wetDrop = 0.0, wetMask = 0.0, dirtMask = 0.0, wetFilmK = 0.0;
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
		// the sides: what the tyres throw, up to an edge as Martin drew it on the 190E (15 Dec): round the front arch at
		// its top, rising behind the front wheel to the door's middle as its spray climbs, falling again towards the
		// sill just ahead of the rear wheel, up the rear arch and level at its top along the rear quarter; a wavy edge,
		// streaks inside it, and the band along the sills
		float hw = uWetWheel.x, wr = uWetWheel.y;
		float dzF = wp.z + hw, dzR = wp.z - hw;
		float topF = dzF < 0.0 ? 1.68 * wr : mix( 1.68 * wr, 2.1 * wr, clamp( dzF / ( 0.675 * hw ), 0.0, 1.0 ) );
		topF = dzF > 0.675 * hw ? mix( 2.1 * wr, 1.16 * wr, clamp( ( dzF - 0.675 * hw ) / ( 0.9 * hw ), 0.0, 1.0 ) ) : topF;
		float topR = dzR < -0.375 * hw ? 0.0 : mix( 1.16 * wr, 2.05 * wr, clamp( ( dzR + 0.375 * hw ) / ( 0.375 * hw ), 0.0, 1.0 ) );
		float edge = max( topF, topR ) + 0.07 * ( wetNoise( vec3( wp.z * 2.2, 1.0, wp.x ) ) - 0.5 ) + 0.03 * ( wetNoise( vec3( wp.z * 9.0, 4.0, wp.x ) ) - 0.5 );
		float streak = wetNoise( vec3( wp.z * 1.3, ( wp.y - 0.15 * wp.z ) * 16.0, 2.0 ) );
		float spray = ( 1.0 - smoothstep( edge - 0.14, edge + 0.03, wp.y ) ) * ( 0.55 + 0.6 * streak ) * ( 0.75 + 0.25 * smoothstep( -hw, hw, wp.z ) );
		float sideW = smoothstep( 0.35, 0.8, abs( wn.x ) ) * max( spray, 0.55 * ( 1.0 - smoothstep( 0.1, 0.24, yt ) ) );
		float lowW = 1.0 - smoothstep( 0.08, 0.3, yt );
		vec4 reachW = vec4( 0.3, 0.0, 0.2, 0.0 ) + 0.75 * uWet;
		vec4 reachD = vec4( 0.25, 0.0, 0.15, 0.0 ) + vec4( 0.55, 0.0, 0.45, 0.0 ) * uDirt;
		float rW = rearW * ( 1.0 - smoothstep( reachW.x, reachW.x + 0.25, yt ) ), sW = sideW;
		float rD = rearW * ( 1.0 - smoothstep( reachD.x, reachD.x + 0.45, yt ) ), sD = sideW;
		float wet = max( max( uWet.x * rW, uWet.y * topW ), max( uWet.z * sW, uWet.w * lowW ) );
		float dirt = max( max( uDirt.x * rD, uDirt.y * topW ), max( uDirt.z * sD, uDirt.w * lowW ) );
		// (in patches, not evenly)
		// (each size of the noise turned its own way: along the car's own axes its cells stood as rows of squares on the
		// flat boot and bumper; and each pushed about by the one before it, so no cell
		// keeps its shape; the finest goes to its mean before a grain is under a pixel or two)
		float n1 = wetNoise( WET_TURN * wp * 3.1 ), n2 = wetNoise( WET_TURN * ( WET_TURN * wp ) * 11.0 + 7.0 + 2.2 * n1 );
		float n3 = mix( wetNoise( WET_TURN * ( WET_TURN * ( WET_TURN * wp ) ) * 37.0 + 3.0 + 2.6 * n2 ), 0.5, smoothstep( 0.2, 0.6, 37.0 * length( fwidth( wp ) ) ) );
		wet = clamp( wet * ( 0.55 + 0.9 * n1 ), 0.0, 1.0 );
		// the dirt: a film that thickens evenly from the first dust on, a little more of it here than there and more low
		// down, and covers as a layer does, never all at once (Martin, 27 Dec 2026: "dirt buildup is nt very naturally
		// smooth": it was the noise cut off at a height that rose with the dirt, so hard patches came up out of clean paint)
		float sp = 0.5 * n1 + 0.32 * n2 + 0.18 * n3;
		dirtMask = 1.0 - exp( -2.0 * dirt * ( 0.55 + 0.9 * sp + 0.5 * lowW ) );
		// the drops, in two sizes on the plane the surface faces most: many small beads in cells of 1.7 cm and a few
		// big ones in cells of 3.5 cm, taller on upright faces where they run. A drop is drawn only where it is four
		// pixels across or more; smaller, it is part of the even wet sheen round it (a drop of a pixel or two was a
		// white freckle, Martin 15 Dec: "the first specs seemes like some feeckles o white dirt").
		// Not on a grid (Martin, 17 Dec: "a bit algorithmic. quite many of them on same-ish horizontal lines"): each row
		// of cells is slid sideways and then each column of what that gives up or down by its own amount, so no row or
		// column lines up; a drop stands anywhere in its cell its size leaves room for; drops gather where the spray's
		// patches are and leave gaps between (n2, already worked out); some are older, smaller and flatter, and a few
		// on an upright face have run, a long thin tail above them. The hash is one without the old one's stripes.
		vec3 an = abs( wn );
		bool onTop = an.y > max( an.x, an.z ), onSide = !onTop && an.x > an.z;
		vec2 uv0 = onTop ? wp.xz : onSide ? wp.zy : wp.xy;
		vec2 bendUV = vec2( 0.0 );
		float body = 0.0;
		float gather = 0.35 + 1.6 * smoothstep( 0.3, 0.75, n2 ) + 0.35 * ( n3 - 0.5 );
		for ( int L = 0; L < 2; L++ ) {
			float cell = L == 0 ? 60.0 : 29.0;
			vec2 uv = uv0 * ( onTop ? vec2( cell ) : vec2( cell, cell * 0.72 ) ) + float( L ) * 17.3;
			uv.x += wetHash2( vec2( floor( uv.y ), 3.1 + float( L ) ) ).x;
			uv.y += wetHash2( vec2( floor( uv.x ), 7.7 + float( L ) ) ).y;
			vec2 id = floor( uv ), f = fract( uv ) - 0.5;
			vec4 h = wetHash4( id + float( L ) * 41.0 );                  // presence, size, place, age
			float age = fract( h.w * 7.31 ), run = fract( h.z * 5.17 );
			float rad = ( L == 0 ? 0.14 + 0.18 * h.y : 0.12 + 0.3 * h.y * h.y ) * ( 1.0 - 0.4 * age );
			vec2 d = ( f - ( h.zw - 0.5 ) * max( 0.9 - 2.0 * rad, 0.1 ) ) / rad;
			// (a running drop on an upright face: its tail drawn out upwards, a few long and thin)
			bool ran = !onTop && run > 0.82;
			if ( ran ) d.x *= 1.0 + 1.6 * smoothstep( 0.0, 2.0, d.y );
			if ( !onTop && d.y > 0.0 ) d.y *= ran ? 0.22 : 0.6 - 0.25 * age;
			float dd = dot( d, d );
			float px = max( fwidth( uv.x ), fwidth( uv.y ) ) / rad;       // the drop's radius in pixels, turned round
			float seen = 1.0 - smoothstep( 0.45, 0.8, px );
			float here = step( h.x, wet * gather * ( L == 0 ? 0.6 : 0.25 ) ) * ( 1.0 - smoothstep( 0.82, 1.0, dd ) ) * seen;
			// a bead sits flat on top and curves down steeply only at its edge (a dome bent all over read as a blister);
			// an older one has spread and is flatter
			bendUV += d * here * ( 0.12 + 0.95 * dd * dd ) * ( 1.0 - 0.5 * age );
			body = max( body, here * ( 1.0 - 0.3 * age ) );
		}
		// running trails on an upright face (Martin, 17 Dec: "some of the drops already flowing down in the usual
		// stipe-ish down way"): in columns of 2.6 cm, cut in stretches of 20 cm slid up or down by the column, a few
		// stretches hold a trail: a thin wavering line of water, thinner towards its top, ending in a bead at the foot.
		// Drawn only where the line is about a pixel wide or more; smaller it is part of the sheen.
		// (and down a sloping rear window or bonnet, read across the car's length the way it falls)
		if ( !onTop || an.y < 0.97 ) {
			float flip = onTop ? -sign( wn.z ) : 1.0;
			vec2 sv = vec2( uv0.x, uv0.y * flip ) * vec2( 38.0, 5.0 );
			sv.y += wetHash2( vec2( floor( sv.x ), 13.1 ) ).x;
			vec2 sid = floor( sv ), sf = fract( sv );
			vec4 sh = wetHash4( sid + 91.0 );
			float by = 0.06 + 0.2 * sh.z, ty = min( by + 0.25 + 0.6 * sh.y, 0.97 );
			float up = clamp( ( sf.y - by ) / ( ty - by ), 0.0, 1.0 );
			float cx = 0.5 + ( sh.w - 0.5 ) * 0.45 + 0.07 * sin( sf.y * 11.0 + sh.z * 6.28 ) + 0.03 * sin( sf.y * 37.0 + sh.y * 6.28 );
			float w = ( 0.05 + 0.05 * sh.z ) * ( 1.0 - 0.6 * up );
			float sx = ( sf.x - cx ) / w;
			float seenS = 1.0 - smoothstep( 0.6, 1.2, fwidth( sv.x ) / w );
			float on = step( sh.x, wet * gather * 0.45 ) * seenS;
			float trail = on * step( by, sf.y ) * ( 1.0 - smoothstep( ty - 0.08, ty, sf.y ) ) * ( 1.0 - smoothstep( 0.55, 1.0, abs( sx ) ) );
			float br = ( 0.06 + 0.05 * sh.z ) * 2.4;                          // the bead's radius, in the column's widths
			vec2 d = vec2( sf.x - cx, ( sf.y - by ) * 7.6 ) / br;                // (a stretch is 7.6 columns tall)
			if ( d.y > 0.0 ) d.y *= 0.55;
			float dd = dot( d, d );
			float bead = on * ( 1.0 - smoothstep( 0.82, 1.0, dd ) );
			bendUV += vec2( sx * trail * 0.45, 0.0 ) + vec2( d.x, d.y * flip ) * bead * ( 0.12 + 0.95 * dd * dd );
			body = max( body, max( 0.85 * trail, bead ) );
		}
		wetDrop = body;
		wetMask = wet;
		vec3 tA = onTop ? vec3( 1.0, 0.0, 0.0 ) : onSide ? vec3( 0.0, 0.0, 1.0 ) : vec3( 1.0, 0.0, 0.0 );
		vec3 tB = onTop ? vec3( 0.0, 0.0, 1.0 ) : vec3( 0.0, 1.0, 0.0 );
		vec3 bend = mat3( viewMatrix ) * ( mat3( uWetMat ) * ( tA * bendUV.x + tB * bendUV.y ) );
		normal = normalize( normal + bend * 0.55 );
		#ifdef USE_CLEARCOAT
			clearcoatNormal = normalize( clearcoatNormal + bend * 0.55 );
		#endif
		// between the beads the surface is wet all over: the paint deeper and darker, and the fine mist of the spray
		// (droplets far under a pixel) gives the clear coat a soft satin sheen and the glass a faint milky veil; a bead
		// itself is clear water over the paint, darker still, and glassy
		vec3 mudC = mix( vec3( 0.26, 0.22, 0.165 ), vec3( 0.075, 0.058, 0.043 ), uWetMud ) * ( 0.8 + 0.4 * n2 );
		float mistV = wet * ( 0.55 + 0.45 * n2 );
		wetFilmK = mistV;
		diffuseColor.rgb *= 1.0 - 0.3 * wet - 0.15 * wetDrop;
		roughnessFactor = mix( roughnessFactor, roughnessFactor * 0.5, wet );
		diffuseColor.a = mix( diffuseColor.a, max( diffuseColor.a, 0.4 ), 0.45 * mistV * ( 1.0 - wetDrop ) );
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
#if defined( STANDARD ) && defined( USE_CLEARCOAT )
	material.clearcoat *= 1.0 - 0.9 * dirtMask;
	material.clearcoatRoughness = mix( max( material.clearcoatRoughness, 0.24 * wetFilmK ), 0.02, wetDrop );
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
  // (and the standard materials' hook: the cars' wheels, lamps, exhausts and trim; a material with a hook of its own
  // keeps it and is simply left out)
  for (const proto of [THREE.MeshPhysicalMaterial.prototype, THREE.MeshStandardMaterial.prototype]) {
    const before = proto.onBeforeCompile;
    proto.onBeforeCompile = function (shader, renderer) {
      before.call(this, shader, renderer);
      shader.uniforms.uWetInv = WET.inv; shader.uniforms.uWetMat = WET.mat;
      shader.uniforms.uWet = WET.wet; shader.uniforms.uDirt = WET.dirt;
      shader.uniforms.uWetBox = WET.box; shader.uniforms.uWetMud = WET.mud; shader.uniforms.uWetWheel = WET.wheel;
    };
  }
}

// the evening's damp: what a car driving on reaches by it alone (rear, top, side, low), and how fast
const MIST = [0.55, 0.25, 0.4, 0.6], MIST_RATE = [0.03, 0.02, 0.025, 0.035];
const RAINED = [0.5, 0.62, 0.5, 0.55];       // (what a shower leaves on the back, the top, the sides, the bottoms)
// how fast the dirt builds up, against the rates below (Martin 16 Dec 2026: "decrease the rate of dirt buildup"; the
// mud/dust mix is as it was; 27 Dec 2026: "make the build up 10x slower also", 0.5 before, and what a puddle washes off
// is as much slower, or a car would never get dirty where there are both)
const DIRT_RATE = 0.05, WASH_RATE = 0.04;
const NONE = [0, 0];
const sat = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
// The wetness and dirt of the player's car, kept from frame to frame: `update` from the frame (what is under its
// wheels), `frame` as the scene is drawn (where the car is), `reset` in the garage.
// splash: Rapla's (src/world/rpl/splash.js), which knows how much water stands where.
// dryTarmac: the tarmac and the evening's film leave the car dry and it dries off the wet (Pärnu's Audru circuit;
// Martin, 20 Dec 2026: "i turned almost down the dampness on audru circuit, do not let the car get dirty and wet when
// driving on the track ... some splashes still on greenery so fine to add there a bit of splash and teardrop buildup");
// dust: the share of the gravel's dust that sticks ("reduce the dust buildup on rallycross")
export function createCarWet({ dryTarmac = false, dust: dustK = 1 } = {}) {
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
      if (m.wheelbase) WET.wheel.value.set(m.wheelbase / 2, m.wheelRadius || 0.32, 0, 0);
      WET.mat.value.copy(m.group.matrixWorld);
      WET.inv.value.copy(m.group.matrixWorld).invert();
    },
    update(car, world, splash, dt) {
      if (!car || dt <= 0 || car.airborne || car.onHigh) return;
      dt = Math.min(dt, 0.1);
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), sx = Math.cos(car.yaw), sz = Math.sin(car.yaw);
      const v = Math.hypot(car.vx, car.vy), fast = sat((v - 3) / 18), high = sat((v - 12) / 15);
      const ht = car.spec.track / 2, b = car.b ?? car.spec.wheelbase / 2, rainy = DAMP.rain.value, dry = rainy > 0 ? dried.at(car.x, car.z) : 0;      // (streets wet after rain: Riga's, and where they have dried a little)
      let deep = 0, fine = 0, gravel = 0, gDeep = 0, gFine = 0, wash = 0, spinWet = 0, spinGravel = 0;
      for (let w = 0; w < 4; w++) {
        const along = w < 2 ? car.a : -b, side = w & 1 ? 1 : -1;
        const x = car.x + fx * along + sx * side * ht, z = car.z + fz * along + sz * side * ht;
        const surf = groundOf(world, x, z), d = dryTarmac && surf === 1 && !(rainy > 0) ? NONE : splash?.depth(x, z, surf) || NONE;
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
      if (gravel < 1 && !dryTarmac) {
        const k = r * (1 - gravel) * Math.min(1.5, (DAMP.film?.value ?? 0.3) / 0.3);
        for (let i = 0; i < 4; i++) if (W[i] < MIST[i]) W[i] += (MIST[i] - W[i]) * k * MIST_RATE[i];
      }
      // and it dries where nothing is thrown, faster in the wind of the car's speed; a car standing keeps its drops
      // (and out of the rain itself: beads all over it, there within some seconds and staying)
      if (rainy > 0) for (let i = 0; i < 4; i++) { const to = RAINED[i] * Math.min(1, rainy) * (1 - 0.75 * dry); if (W[i] < to) W[i] += (to - W[i]) * Math.min(1, dt * 0.5); }
      if (deep + fine < 0.01 && spinWet < 0.01 && (dryTarmac || !(DAMP.film?.value > 0.05))) {
        const dry = dt * (0.002 + 0.008 * fast);
        for (let i = 0; i < 4; i++) W[i] -= W[i] * dry * (i === 1 ? 1.5 : 1);
      }
      // dirt: the gravel's dust where it is dry, its mud where water stands; a wheel spinning there throws it at the back
      if (gravel > 0) {
        const mud = gDeep + 0.5 * gFine, dust = Math.max(0, gravel - mud) * dustK, rd = r * DIRT_RATE, dd = dt * DIRT_RATE;
        add(D, 0, rd * (0.007 * dust + 0.12 * mud) + dd * 0.1 * spinGravel);
        add(D, 1, rd * 0.0025 * dust + dd * 0.018 * mud * high);
        add(D, 2, rd * (0.011 * dust + 0.17 * mud));
        add(D, 3, rd * (0.017 * dust + 0.19 * mud) + dd * 0.05 * spinGravel);
        mudMass += r * mud; dustMass += r * 0.1 * dust / (dustK || 1);
      }
      // a puddle off the gravel washes the sides and the bottom a little
      if (wash > 0.01) { D[2] -= D[2] * r * WASH_RATE * wash; D[3] -= D[3] * r * WASH_RATE * wash; }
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
