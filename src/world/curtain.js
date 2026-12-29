// The glass of the towers at the city end of Tartu maantee in Tallinn (Martin, 24 Dec 2026, with fifteen street pictures: "perhaps
// revamp the end of tartu mnt in tallin with its nice shiny buildings"). Their walls were a picture of rooms with a little of the
// street on it (src/glass.js: a twenty-fifth of the light seen straight on, as a plain window gives), so from the street they read
// as busy grey grids. An office tower's glass is coated: it gives back a third to a half of what stands before it whichever way it
// is looked at, each pane set a hair differently from its neighbour, so a cloud's edge or a house across the street breaks from pane
// to pane. That is what is here, in the wall's own program:
//  - the mirror: the one environment the cars' paint reads (sky, sun, and on a computer what stands round the car), more of it the
//    flatter the look; a pane's lean and its slight belly turn the look by up to a degree, gone where a pane is a few pixels;
//  - what the environment cannot give a wall 60 m up: the houses across the street, as a row of plain blocks 40 m before the wall, each
//    with a roof line of its own and rows of windows, found along the mirrored look (so they slide over the panes as the car goes, and
//    the upper floors stand clear of them), and clouds with an edge to break on the panes, from three sizes of a smooth noise;
//  - the frame: bars between the panes with a depth of their own, worked out from the look (a fin seen from the side hides the glass
//    behind it, a ledge seen from below shows its underside), so no bar is a shape: a tower of 34 floors is a few hundred
//    triangles where it was six thousand, and has its bars on a phone and 600 m off too;
//  - behind the glass the rooms of the picture `panes`, faint, a few of them lit.
// One program for all such walls, a material a kind of glass (its uniforms); no picture of its own, no drawing more. A recipe
// (tools/tln/blender/citytowers.py, `Wall.curtain`) names the kind in the part, 'curtain novira', and counts the corners' uv in panes
// and floors.
import * as THREE from 'three';
import { ENV_FADE } from '../reflect.js';
import { DAMP } from './terrain.js';

// size: a pane's width and a floor's height as a rule, m (the recipe fits whole panes to a wall; the figure is only for the bars'
// widths). bars: how wide an upright and a level one are, m; proud: how far each stands out. sub: a second level bar at that share of a floor (the
// sill of the window over its panel; 0 none) and how wide. mirror: the share given back straight on; tint: its colour. lean: a pane's
// own lean, belly: how far its glass is bowed (radians). rooms: how much of the rooms shows, lit: how bright a lit one is.
// panel: the share of a floor under the sill that is a panel, not a window (no rooms), and how much darker. odd: the share of panes that
// are dull (an open light, a louvre). country: trees across the road in the mirror, not a street's houses.
const KINDS = {
  // Swissôtel's towers: near black glass, a grid as thin as a line, and the bright blue sheet up the middle of their broad sides
  swiss: { size: [1.45, 3.3], bars: [0.045, 0.05], proud: [0.05, 0.04], bar: 0x26303c, sub: [0.36, 0.04], panel: [0.36, 0.7], mirror: 0.27, tint: [0.72, 0.84, 1.06], lean: 0.010, belly: 0.012, rooms: 0.35, lit: 0.5 },
  sheet: { size: [1.4, 3.3], bars: [0.04, 0.05], proud: [0.03, 0.03], bar: 0x5a7490, sub: [0.36, 0.04], panel: [0.36, 0.95], mirror: 0.58, tint: [0.80, 0.94, 1.12], lean: 0.008, belly: 0.010, rooms: 0.1, lit: 0.1 },
  // the bands of clear glass of its foot
  podium: { size: [1.9, 4.0], bars: [0.08, 0.10], proud: [0.10, 0.08], bar: 0x39424c, sub: [0.74, 0.07], panel: [0.27, 0.45], mirror: 0.30, tint: [0.86, 0.95, 1.05], lean: 0.010, belly: 0.012, rooms: 0.8, lit: 0.7 },
  // Novira Plaza: one blue mirror, two level lines a floor
  novira: { size: [1.5, 3.4], bars: [0.05, 0.06], proud: [0.06, 0.05], bar: 0x33445c, sub: [0.34, 0.05], panel: [0.34, 0.9], mirror: 0.52, tint: [0.74, 0.88, 1.10], lean: 0.012, belly: 0.014, rooms: 0.16, lit: 0.25 },
  // the corner house of Tartu maantee 16: the blue green drum, its glass foot, and the striped glass of its long sides
  drum: { size: [1.4, 3.4], bars: [0.06, 0.07], proud: [0.07, 0.07], bar: 0x3d5660, sub: [0.36, 0.05], panel: [0.36, 0.8], mirror: 0.42, tint: [0.70, 0.95, 1.06], lean: 0.012, belly: 0.012, rooms: 0.3, lit: 0.4 },
  stripes: { size: [1.35, 3.4], bars: [0.05, 0.07], proud: [0.06, 0.06], bar: 0x59636a, sub: [0.27, 0.07], panel: [0.27, 0.22], mirror: 0.54, tint: [0.96, 1.0, 1.03], lean: 0.014, belly: 0.012, rooms: 0.2, lit: 0.35 },
  greenfoot: { size: [1.7, 1.75], bars: [0.07, 0.07], proud: [0.08, 0.06], bar: 0x59706a, mirror: 0.26, tint: [0.80, 1.0, 0.96], lean: 0.010, belly: 0.010, rooms: 0.75, lit: 0.7 },
  // the Terminal station's round tower in Kärkna: near black panes in thin dark bars, the evening in them
  terminal: { size: [1.64, 2.55], bars: [0.05, 0.06], proud: [0.05, 0.04], bar: 0x23262d, country: true, mirror: 0.25, tint: [0.80, 0.86, 1.0], lean: 0.010, belly: 0.012, rooms: 0.35, lit: 0.45 },
  // OlyBet's leaning front: big dark plates in pale bars
  plate: { size: [1.75, 1.8], bars: [0.07, 0.07], proud: [0.08, 0.08], bar: 0xb4bcc0, mirror: 0.36, tint: [0.86, 0.94, 1.02], lean: 0.014, belly: 0.012, rooms: 0.3, lit: 0.4 },
  // Stockmann's two floors of shop windows
  shopglass: { size: [2.2, 3.5], bars: [0.09, 0.14], proud: [0.12, 0.10], bar: 0x2f3338, sub: [0.70, 0.06], mirror: 0.20, tint: [0.92, 0.98, 1.04], lean: 0.008, belly: 0.010, rooms: 1.0, lit: 0.9 },
  // the windows of a plain wall, a pane a window's light: pale frames and dark ones
  window: { size: [1.1, 1.5], bars: [0.13, 0.13], proud: [0.07, 0.07], bar: 0xe3e5e4, mirror: 0.27, tint: [0.88, 0.95, 1.05], lean: 0.014, belly: 0.012, rooms: 0.6, lit: 0.6 },
  windark: { size: [1.1, 1.5], bars: [0.12, 0.12], proud: [0.08, 0.08], bar: 0x3d4146, mirror: 0.27, tint: [0.88, 0.95, 1.05], lean: 0.014, belly: 0.012, rooms: 0.6, lit: 0.6 },
  // SEB: square panes in pale bars, a dull one here and there
  seb: { size: [1.55, 1.75], bars: [0.05, 0.05], proud: [0.05, 0.05], bar: 0x3c4a5a, mirror: 0.52, tint: [0.80, 0.92, 1.08], lean: 0.016, belly: 0.014, rooms: 0.12, lit: 0.1, odd: 0.02 },
  // Maakri torn, and the glass house on rust red slats at its foot
  maakri: { size: [1.35, 3.5], bars: [0.045, 0.16], proud: [0.05, 0.12], bar: 0x33475c, sub: [0.28, 0.05], panel: [0.28, 0.7], mirror: 0.44, tint: [0.74, 0.92, 1.10], lean: 0.010, belly: 0.012, rooms: 0.25, lit: 0.45 },
  slats: { size: [1.8, 3.8], bars: [0.07, 0.30], proud: [0.08, 0.14], bar: 0x26313c, sub: [0.24, 0.06], panel: [0.24, 0.5], mirror: 0.36, tint: [0.82, 0.95, 1.06], lean: 0.010, belly: 0.012, rooms: 0.5, lit: 0.5 },
  // Radisson's sheet of green blue glass, the wavy one
  radisson: { size: [1.5, 3.4], bars: [0.04, 0.05], proud: [0.03, 0.04], bar: 0x5b7f8c, sub: [0.4, 0.04], panel: [0.4, 0.9], mirror: 0.50, tint: [0.70, 0.97, 1.05], lean: 0.016, belly: 0.024, rooms: 0.12, lit: 0.2 },
  // SKYON's triangles: each a pane of its own colour
  shard: { size: [1, 1], bars: [0, 0], proud: [0, 0], bar: 0x99a2ad, mirror: 0.34, tint: [0.92, 0.95, 1.04], lean: 0.030, belly: 0, rooms: 0, lit: 0 },
  // City Plaza: dark, a thin blade a floor
  plaza: { size: [1.05, 3.4], bars: [0.045, 0.07], proud: [0.05, 0.24], bar: 0x8f9ba6, mirror: 0.38, tint: [0.74, 0.90, 1.08], lean: 0.008, belly: 0.010, rooms: 0.25, lit: 0.45 },
  // a plain office front: bands of windows over panels
  office: { size: [1.6, 3.5], bars: [0.07, 0.10], proud: [0.08, 0.08], bar: 0x68727b, sub: [0.34, 0.06], panel: [0.34, 0.6], mirror: 0.30, tint: [0.84, 0.94, 1.04], lean: 0.010, belly: 0.012, rooms: 0.6, lit: 0.6 },
};

const PARS = /* glsl */`
#include <common>
varying vec2 vPane;
uniform vec4 cSize;      // a pane's width and a floor's height (m), how wide an upright and a level bar are
uniform vec4 cMirror;    // the mirror straight on, a pane's lean and belly, the share of dull panes
uniform vec4 cRooms;     // how much of the rooms shows, how bright a lit one is, how far the uprights and the ledges stand out (m)
uniform vec4 cPanel;     // the second level bar: at what share of a floor, how wide; the panel under it: its share of a floor, its shade
uniform vec3 cTint;
uniform vec3 cBar;
uniform float cTown;      // what stands across the road: a street's houses (1) or, out in the country, a row of trees (0)
uniform samplerCube cEnv;
uniform samplerCube cPrev;
uniform float cFade;
uniform float cGain;
vec2 paneHash( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * vec3( 0.1031, 0.1030, 0.0973 ) ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.xx + q.yz ) * q.zy ); }
float cNoise( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( paneHash( i ).x, paneHash( i + vec2( 1.0, 0.0 ) ).x, f.x ), mix( paneHash( i + vec2( 0.0, 1.0 ) ).x, paneHash( i + 1.0 ).x, f.x ), f.y ); }
// how much of a pixel, w wide round s, a bar takes from lo to hi (all in metres from its middle)
float barOver( float s, float w, float lo, float hi ) { return clamp( ( min( s + 0.5 * w, hi ) - max( s - 0.5 * w, lo ) ) / w, 0.0, 1.0 ); }`;

const BODY = /* glsl */`
#include <emissivemap_fragment>
{
	vec3 cV = normalize( vViewPosition );
	float cCos = clamp( dot( cV, normal ), 0.0, 1.0 );
	// the wall's own ways: along it as the panes count, and up it
	vec3 cT = normalize( cross( viewMatrix[ 1 ].xyz, normal ) + vec3( 1e-6, 0.0, 0.0 ) );
	vec2 cDx = dFdx( vPane ), cDy = dFdy( vPane );
	if ( abs( cDx.x ) + abs( cDy.x ) > 1e-4 && dot( dFdx( - vViewPosition ), cT ) * cDx.x + dot( dFdy( - vViewPosition ), cT ) * cDy.x < 0.0 ) cT = - cT;   // (a pane that is one triangle has no ways of its own)
	vec3 cB = cross( normal, cT ); if ( dot( cB, viewMatrix[ 1 ].xyz ) < 0.0 ) cB = - cB;
	vec2 cW = max( abs( cDx ) + abs( cDy ), vec2( 1e-5 ) );      // (a pixel, in panes and floors)
	vec2 cF = fract( vPane ), cId = floor( vPane );
	vec2 cH = paneHash( cId + 3.0 );
	// the bars, each as deep as it stands out: what the look passes on its way in
	vec2 cM = cF * cSize.xy, cP = cW * cSize.xy;
	vec2 cSlant = clamp( - vec2( dot( cV, cT ), dot( cV, cB ) ) / max( cCos, 0.05 ), - 4.0, 4.0 ) * cRooms.zw;
	vec2 cLo = min( vec2( 0.0 ), cSlant ), cHi = max( vec2( 0.0 ), cSlant );
	vec2 cHalf = 0.5 * cSize.zw;
	float up0 = max( barOver( cM.x, cP.x, - cHalf.x, cHalf.x ), barOver( cM.x - cSize.x, cP.x, - cHalf.x, cHalf.x ) );
	float up1 = max( barOver( cM.x, cP.x, cLo.x - cHalf.x, cHi.x + cHalf.x ), barOver( cM.x - cSize.x, cP.x, cLo.x - cHalf.x, cHi.x + cHalf.x ) );
	float le0 = max( barOver( cM.y, cP.y, - cHalf.y, cHalf.y ), barOver( cM.y - cSize.y, cP.y, - cHalf.y, cHalf.y ) );
	float le1 = max( barOver( cM.y, cP.y, cLo.y - cHalf.y, cHi.y + cHalf.y ), barOver( cM.y - cSize.y, cP.y, cLo.y - cHalf.y, cHi.y + cHalf.y ) );
	if ( cPanel.x > 0.0 ) le0 = max( le0, barOver( cM.y - cPanel.x * cSize.y, cP.y, - 0.5 * cPanel.y, 0.5 * cPanel.y ) );
	le1 = max( le1, le0 );
	float cFront = max( up0, le0 ), cSide = max( up1, le1 );
	// (its sides and its underside darker than its face)
	float cBarShade = mix( 0.55, 1.0, cFront / max( cSide, 0.001 ) );
	// what is behind the glass: the rooms, or a panel
	float cFine = 1.0 - smoothstep( 0.22, 0.5, max( cW.x, cW.y ) );
	float cWin = cPanel.z > 0.0 ? mix( 1.0 - cPanel.z, smoothstep( cPanel.z - cW.y, cPanel.z + cW.y, cF.y ), cFine ) : 1.0;
	#ifdef USE_MAP
	vec3 cRoom = sampledDiffuseColor.rgb;
	#else
	vec3 cRoom = vec3( 0.2 );      // (the picture of the rooms did not come: a slow line; without this the towers were not drawn at all)
	#endif
	float cSeen = cRooms.x * cWin;
	vec3 cBody = vColor.rgb * mix( vec3( 0.20 ), cRoom, cSeen ) * mix( cPanel.w, 1.0, cWin );
	float cLit = smoothstep( 0.32, 0.6, cRoom.r ) * step( cRoom.b * 1.12, cRoom.r ) * cWin * cRooms.y;
	// the mirror
	float cDull = cMirror.w > 0.0 ? step( cH.x, cMirror.w ) * cFine : 0.0;
	float cR = cMirror.x * ( 1.0 - 0.72 * cDull ) * mix( 0.4 + 0.6 * cPanel.w, 1.0, cWin ), cFr = cR + ( 1.0 - cR ) * pow( 1.0 - cCos, 5.0 );
	vec2 cTurn = ( ( cH - 0.5 ) * 2.0 * cMirror.y + ( cF - 0.5 ) * cMirror.z ) * cFine;
	vec3 cN = normalize( normal + cT * cTurn.x + cB * cTurn.y );
	vec3 cDir = inverseTransformDirection( reflect( - cV, cN ), viewMatrix );
	vec3 cE = textureLod( cEnv, cDir, 0.0 ).rgb;
	if ( cFade < 0.999 ) cE = mix( textureLod( cPrev, cDir, 0.0 ).rgb, cE, cFade );
	cE *= cGain;
	// the clouds of a sky that the wall sees higher than the environment has any
	if ( cDir.y > 0.02 ) {
		vec2 cQ = cDir.xz / ( cDir.y + 0.22 ) * 1.35 + 7.0;
		float cN1 = cNoise( cQ ) * 0.55 + cNoise( cQ * 2.3 + 3.1 ) * 0.3 + cNoise( cQ * 5.1 + 9.7 ) * 0.15;
		float cCloud = smoothstep( 0.44, 0.62, cN1 ) * smoothstep( 0.02, 0.16, cDir.y );
		cE = mix( max( cE * mix( 0.62, 0.85, cCloud ), fogColor * 0.2 ), max( cE, fogColor ) * ( 0.95 + 0.55 * smoothstep( 0.55, 0.75, cN1 ) ), cCloud * 0.85 );
	}
	// the houses across the street
	{
		vec3 cPos = cameraPosition + ( vec4( - vViewPosition, 0.0 ) * viewMatrix ).xyz, cTw = inverseTransformDirection( cT, viewMatrix );
		vec3 cHit = cPos + cDir * ( 40.0 / max( length( cDir.xz ), 0.12 ) );
		float cAt = dot( cHit.xz, cTw.xz ) / 17.0, cHouse = floor( cAt );
		vec2 cHh = paneHash( vec2( cHouse, floor( dot( cPos.xz, vec2( cTw.z, - cTw.x ) ) * 0.02 ) + 0.5 ) );
		float cRoof = 13.0 + 24.0 * cHh.x * cHh.x + 9.0 * cHh.y, cSoft = 0.15 + 0.6 * fwidth( cHit.y );
		float cBlock = 1.0 - smoothstep( cRoof - cSoft, cRoof + cSoft, cHit.y );
		vec2 cWi = fract( vec2( cAt * 17.0 / ( 2.3 + 2.4 * cHh.y ), cHit.y / ( 3.1 + 0.7 * cHh.x ) ) );
		float cGrid = step( cHh.x > 0.55 ? 0.07 : 0.3, cWi.x ) * step( cWi.x, 0.8 ) * step( 0.32, cWi.y ) * step( cWi.y, 0.8 );
		cGrid = mix( 0.28, cGrid, 1.0 - smoothstep( 0.6, 1.6, fwidth( cHit.y ) + fwidth( cAt ) * 17.0 ) );
		if ( cTown < 0.5 ) { cRoof = 5.0 + 6.0 * cNoise( vec2( cAt * 2.6, 3.5 ) ) + 3.0 * cNoise( vec2( cAt * 9.0, 7.5 ) ); cBlock = 1.0 - smoothstep( cRoof - cSoft - 0.5, cRoof + cSoft + 0.5, cHit.y ); cGrid = 0.8; cHh.y = 0.1; }
		vec3 cWall = mix( vec3( dot( fogColor, vec3( 0.3, 0.59, 0.11 ) ) ), fogColor, 0.6 ) * mix( vec3( 0.30, 0.28, 0.36 ), vec3( 0.62, 0.50, 0.50 ), cHh.y );
		cWall *= mix( 0.72, 1.0, smoothstep( 4.0, 9.0, cHit.y ) );
		cE = mix( cE, mix( cWall, cWall * 0.62, cGrid ), cBlock * 0.86 );
	}
	// (the sun in it no brighter than the picture's finish can take)
	cE = min( cE, vec3( 6.0 ) );
	cFr *= 1.0 - cSide;
	diffuseColor.rgb = mix( cBody * ( 1.0 - cFr ), cBar * cBarShade, cSide );
	totalEmissiveRadiance += cE * cTint * cFr + cRoom * cLit * ( 1.0 - cFr ) * ( 1.0 - cSide );
}`;

const lin = (hex) => { const c = new THREE.Color(hex); return new THREE.Vector3(c.r, c.g, c.b); };
function hook(sh) {
  const u = this.userData.curtain;
  Object.assign(sh.uniforms, u);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPane;').replace('#include <uv_vertex>', '#include <uv_vertex>\n\tvPane = uv * 8.0;');
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', PARS).replace('#include <emissivemap_fragment>', BODY);
  sh.uniforms.cEnv = DAMP.env; sh.uniforms.cPrev = ENV_FADE.prev; sh.uniforms.cFade = ENV_FADE.k; sh.uniforms.cGain = DAMP.gain;
}

// a plain material made that kind of glass (its map: the rooms, `panes` of src/world/tiles.js)
export function curtain(material, kind) {
  const k = KINDS[kind] || KINDS.office, v4 = (...a) => ({ value: new THREE.Vector4(...a) });
  material.userData.curtain = {
    cSize: v4(k.size[0], k.size[1], k.bars[0], k.bars[1]), cMirror: v4(k.mirror, k.lean, k.belly, k.odd || 0),
    cRooms: v4(k.rooms, k.lit, k.proud[0], k.proud[1]), cPanel: v4(k.sub?.[0] || 0, k.sub?.[1] || 0, k.panel?.[0] || 0, k.panel?.[1] ?? 1),
    cTint: { value: new THREE.Vector3(...k.tint) }, cBar: { value: lin(k.bar) }, cTown: { value: k.country ? 0 : 1 },
  };
  material.onBeforeCompile = hook;
  return material;
}
