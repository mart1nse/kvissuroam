// How the Anderson's boards round the Helsinki Thunder circuit show that they can be pressed (Martin, 30 Dec 2026, of five drafts: "have the drip happen in all the andersons
// logos, can be with lower freequency and not make any graphics heavier. regarding the link I like to loose corner, coult the loose corner thext be the text tap in addiiton to the
// arrow? make it open every now and then. perhaps thunder spawn is always open"). A drop falls into the mark every 8 s and its rings run out over the cloth, turning the letters
// they pass teal (black on a teal board); every other time a corner of the board at the left comes loose after them, TAP and an arrow under it. By the mark, never over the name (he, the
// same day: "make the corner where the logo is on the left be opening up? then it would not go over the text"). By the spawn it opens and shuts all the time ("show tap for 2 sec, then close it for one second and then show again").
// `?adtap=0` without.
//
// All of it is lines in the one program the boards were drawn with already: no shape, picture or drawing more, nothing worked out on the page but the clock. A corner says which board
// it is by two bytes (`aTap`), the corners' program works out how far its drop and its corner are, and only an Anderson's own dots look at it. What is asked in dots is the
// boards' picture's (tools/hel/thunder/boards.py, ADS): the long board lies 764 wide and 146 high in it, the small one 256 by 112.
// On a computer a mouse pointer that clicks is there in the place of TAP (he, that afternoon: "keep tap for phones. for computers instead of tap perhaps a click icon of sorts?"); which
// of the two is settled as the page starts (`TOUCH`), so a page has the one program as before. The long boards open at the lower left corner since then, on phones too
// (he, the same day: "would fit a bit better if this lower left corner would be turned open"); the small ones keep the upper one, their name stands in the lower.
import * as THREE from 'three';
import { TOUCH } from '../../touch.js';

export const AD_TAP = !/[?&]adtap=0/.test(location.search);
const TURN = 16, uT = { value: 0 }, uOn = { value: new THREE.Vector2(-1, 0) };             // (s until all of it comes round again; the board under the mouse, how far its corner is up)
let over = -1;

const VERT = `
attribute vec2 aTap;
uniform float uTapT;
uniform vec2 uTapOn;
varying vec3 vTap;`;
// vTap: the drop's time (s, 0 as it lands), how far the corner is open, 1 an Anderson's
const VERT_AT = `
{
	float t = fract( uTapT / ${TURN}.0 + aTap.x ) * ${TURN}.0, a = 6.2831853 * uTapT / ${TURN}.0 + aTap.x * 40.0;
	float o = smoothstep( 1.9, 2.7, t ) * ( 1.0 - smoothstep( 6.6, 7.3, t ) );
	if ( aTap.y > 0.75 ) {
		// (by the spawn, all of them in step: five times a turn, 2 s open, then shut and up again within 1.2)
		float s = mod( uTapT, 3.2 );
		o = 1.0 - smoothstep( 2.0, 2.3, s ) * ( 1.0 - smoothstep( 2.9, 3.2, s ) );
	}
	if ( abs( aTap.x - uTapOn.x ) < 0.002 ) o = max( o, uTapOn.y );
	vTap = vec3( mod( t, 8.0 ) - 0.6, o * ( 1.0 + 0.035 * sin( 5.0 * a ) + 0.025 * sin( 13.0 * a + 1.0 ) ), step( 0.25, aTap.y ) );
}`;
const TAP = `
// TAP and an arrow, 30 high and 116 wide, by lines
float tapSign( vec2 c ) {
	vec2 p = vec2( c.x - 10.0, 38.0 - c.y ) * 1.13;
	float d = min( tapSeg( p, vec2( 0.0, 30.0 ), vec2( 22.0, 30.0 ) ), tapSeg( p, vec2( 11.0, 30.0 ), vec2( 11.0, 0.0 ) ) );
	d = min( d, min( tapSeg( p, vec2( 28.0, 0.0 ), vec2( 40.0, 30.0 ) ), tapSeg( p, vec2( 40.0, 30.0 ), vec2( 52.0, 0.0 ) ) ) );
	d = min( d, tapSeg( p, vec2( 33.0, 10.0 ), vec2( 47.0, 10.0 ) ) );
	d = min( d, min( tapSeg( p, vec2( 60.0, 0.0 ), vec2( 60.0, 30.0 ) ), min( tapSeg( p, vec2( 60.0, 30.0 ), vec2( 70.0, 30.0 ) ), tapSeg( p, vec2( 60.0, 14.0 ), vec2( 70.0, 14.0 ) ) ) ) );
	if ( p.x > 70.0 ) d = min( d, abs( length( p - vec2( 70.0, 22.0 ) ) - 8.0 ) );
	d = min( d, tapSeg( p, vec2( 93.0, 4.0 ), vec2( 116.0, 28.0 ) ) );
	return min( d, min( tapSeg( p, vec2( 99.0, 28.0 ), vec2( 116.0, 28.0 ) ), tapSeg( p, vec2( 116.0, 28.0 ), vec2( 116.0, 11.0 ) ) ) );
}`;
// a pointer as a computer has it, its tip in five short strokes that jump out as it presses, every 1.6 s (twice in the 3.2 by the spawn)
const CLICK = `
uniform float uTapT;
float tapSign( vec2 c ) {
	float s = mod( uTapT, 1.6 ), press = smoothstep( 0.4, 0.52, s ) * ( 1.0 - smoothstep( 0.6, 0.85, s ) ), out1 = smoothstep( 0.5, 0.62, s ) * ( 1.0 - smoothstep( 0.8, 1.2, s ) );
	vec2 q = c - vec2( 45.0, 27.0 ), p = q * ( 1.0 + 0.16 * press );
	float d = max( - p.x, max( dot( p, vec2( 0.7071, - 0.7071 ) ), dot( p - vec2( 0.0, 36.0 ), vec2( 0.3827, 0.9239 ) ) ) );
	d = min( d, tapSeg( p, vec2( 9.0, 24.0 ), vec2( 15.5, 39.0 ) ) - 3.4 ) + 2.4;
	float r = 9.0 + 3.0 * out1, e = r + 7.0 + 2.0 * out1;
	d = min( d, min( tapSeg( q, vec2( - r, 0.0 ), vec2( - e, 0.0 ) ), tapSeg( q, vec2( 0.0, - r ), vec2( 0.0, - e ) ) ) );
	d = min( d, tapSeg( q, vec2( - 0.7071 * r ), vec2( - 0.7071 * e ) ) );
	return min( d, min( tapSeg( q, vec2( - 0.7071, 0.7071 ) * r, vec2( - 0.7071, 0.7071 ) * e ), tapSeg( q, vec2( 0.7071, - 0.7071 ) * r, vec2( 0.7071, - 0.7071 ) * e ) ) );
}`;
const FRAG = `
varying vec3 vTap;
float tapSeg( vec2 p, vec2 a, vec2 b ) { p -= a; b -= a; return length( p - b * clamp( dot( p, b ) / dot( b, b ), 0.0, 1.0 ) ); }
${TOUCH ? TAP : CLICK}`;
const FRAG_AT = `
vec2 tq = vec2( vMapUv.x, 1.0 - vMapUv.y ) * 1024.0;
float tw = max( fwidth( tq.x ), fwidth( tq.y ) );
if ( vTap.z > 0.5 ) {
	bool small = tq.x > 766.0, teal = small ? tq.y > 114.0 : tq.y > 148.0;
	// (from the board's left upper corner; k: this board's size beside the long one's)
	float k = small ? 0.52 : 1.0;
	vec2 p = tq - vec2( small ? 768.0 : 0.0, teal ? ( small ? 116.0 : 150.0 ) : 0.0 );
	vec3 tTeal = vec3( 0.0, 0.352, 0.27 ), tInk = vec3( 0.016, 0.0144, 0.0176 ), tNew = teal ? tInk : tTeal;
	float ink = clamp( 1.0 - diffuseColor.r / 0.72, 0.0, 1.0 ), cloth = 1.0 - ink;
	// ---- the drop and its rings
	float t = vTap.x;
	vec2 at = small ? vec2( 128.0, 52.0 ) : vec2( 80.6, 92.0 );
	if ( t < 0.0 ) {
		// (falling into the mark from its tip, a rim of cloth round it)
		float f = 1.0 + t / 0.6, r = 9.0 * k * min( 1.0, f * 4.0 );
		vec2 q = p - vec2( at.x, mix( at.y - 74.0 * k, at.y, f * f ) );
		float d = q.y > 0.0 ? length( q ) - r : max( abs( q.x ) - r * ( 1.0 + q.y / ( 3.2 * r + 0.01 ) ), - q.y - 3.2 * r );
		diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.83, 0.83, 0.8 ), smoothstep( 4.0 * k + tw, 4.0 * k - tw, d ) );
		diffuseColor.rgb = mix( diffuseColor.rgb, tNew, smoothstep( tw, - tw, d ) );
	} else if ( t < 2.4 ) {
		float r = length( p - at ), fade = 1.0 - smoothstep( 0.9, 2.4, t ), run = small ? 150.0 : 440.0, lit = 0.0, line = 0.0;
		for ( int i = 0; i < 4; i ++ ) {
			float d = abs( r - ( t - float( i ) * 0.13 ) * run ), on = step( float( i ) * 0.13, t );
			lit = max( lit, on * smoothstep( 21.0 * k + tw, 15.0 * k - tw, d ) );
			line = max( line, on * smoothstep( tw, 0.0, d - ( 2.6 - 0.45 * float( i ) ) * k ) );
		}
		diffuseColor.rgb = mix( diffuseColor.rgb, tNew, fade * max( lit * ink, 0.75 * line * cloth ) );
	}
	// ---- the loose corner: how far from the board's left side, how far under its top, or over its foot (on the small one it ends beside the mark)
	if ( vTap.y > 0.01 ) {
		float kc = small ? 0.6 : 1.0;
		vec2 c = p / kc, sign = c;
		if ( ! small ) { c.y = 146.0 - c.y; sign += ${TOUCH ? 'vec2( 0.0, - 99.0 )' : 'vec2( 13.0, - 66.0 )'}; }
		vec2 leg = vec2( 190.0, 106.0 ) * vTap.y;
		float len = length( leg ), over = dot( c, leg.yx ) / len - leg.x * leg.y / len, s = dot( c - vec2( leg.x, 0.0 ), vec2( - leg.x, leg.y ) ) / ( len * len ), aw = tw / kc;
		// (the flap: a curved triangle folded up over the cloth)
		float tip = 30.0 * vTap.y * pow( clamp( s < 0.74 ? s / 0.74 : ( 1.0 - s ) / 0.26, 0.0, 1.0 ), 0.8 );
		if ( over < 0.0 ) {
			vec3 b = tTeal * ( 0.62 + 0.38 * smoothstep( 0.0, 16.0, - over ) );
			b = mix( b, vec3( 1.15 ), smoothstep( 2.9 + aw, 2.9 - aw, tapSign( sign ) ) );
			diffuseColor.rgb = b;
		} else if ( s > 0.0 && s < 1.0 ) {
			diffuseColor.rgb *= 1.0 - 0.42 * smoothstep( 16.0, 0.0, over - tip ) * smoothstep( 0.0, 10.0, tip );
			float roll = clamp( over / max( tip, 1.0 ), 0.0, 1.0 );
			diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.66, 0.7, 0.68 ) * ( 0.42 + 0.85 * smoothstep( 0.0, 0.38, roll ) - 0.5 * smoothstep( 0.42, 1.0, roll ) ), smoothstep( aw, - aw, over - tip ) );
		}
	}
}`;

// the boards' paint, for ownPicture('ads', ...)
export function tapPaint(map) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, map });
  m.userData.adTap = true;
  m.onBeforeCompile = function (sh, renderer) {
    THREE.MeshLambertMaterial.prototype.onBeforeCompile?.call(this, sh, renderer);           // (what every plain wall has: glass.js, alongwall.js)
    sh.uniforms.uTapT = uT; sh.uniforms.uTapOn = uOn;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>${VERT}`).replace('#include <begin_vertex>', `#include <begin_vertex>${VERT_AT}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>${FRAG}`).replace('#include <map_fragment>', `#include <map_fragment>${FRAG_AT}`);
  };
  m.customProgramCacheKey = () => 'adtap';
  return m;
}

const code = (id) => (id * 89 + 31) % 256;                                                       // (a board's own time: no two alike, neighbours far apart)
// which board each corner of a merged piece belongs to. laid: [[a model's parts, its number among the Anderson's or -1, its corner in the spawn's quick turn], ...] as they went into it
export function tapMarks(mesh, laid) {
  if (!mesh.material.userData.adTap) return;
  const a = new Uint8Array(mesh.geometry.attributes.position.count * 4);
  let n = 0;
  for (const [parts, id, open] of laid) for (const { part, geo } of parts) {
    if (part !== 'ads') continue;
    const e = n + geo.attributes.position.count;
    if (id >= 0) for (let i = n; i < e; i++) { a[i * 4] = code(id); a[i * 4 + 1] = open ? 255 : 128; }
    n = e;
  }
  mesh.geometry.setAttribute('aTap', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(a, 4), 2, 0, true));
}
// the board under the mouse (its number, -1 none): its corner comes up
export function tapOver(id) { over = id; if (id >= 0 && uOn.value.x !== code(id) / 255) uOn.value.set(code(id) / 255, 0); }
// once a frame
export function tapTick(dt) {
  uT.value = (uT.value + Math.min(dt, 0.1)) % TURN;
  const o = uOn.value, to = over >= 0 ? 1 : 0;
  if (o.y !== to) o.y = to > o.y ? Math.min(1, o.y + dt * 4) : Math.max(0, o.y - dt * 3);
}
