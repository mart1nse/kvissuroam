import { shadowRead } from '../shadowread.js';
import * as THREE from 'three';
import { sharedKtx2, packedSteps } from '../ktx2.js';
import { sunDirection } from './sky.js';
import { deckTopGeometry } from './decks.js';
import { createRoadPainter, PAINTED } from './roadtex.js';
import { jobs } from '../jobs.js';
import { TOUCH } from '../touch.js';
import { cardOnly, cardOnlyAttrs, cardOnlyData, cardOnlyPhoto } from './cardonly.js';
import { slimNormals } from './slim.js';
import { warm } from '../warm.js';
import { LEAN, ATTACHED, BUILT_UP, TAPA, DATA, TOWN_DATA, TALLINN, RAPLA, TARTU, RICH_LOOK, RICH_AUDRU, RICH_TOWN, RICH_TARTU, HML, BORN_NEW, RIGA, BASEMAP, TLN_PREVIEW, TOOME_PREVIEW, PRN_PREVIEW, TOWN_PREVIEW, RPL_PREVIEW, NEW_TREES, NORTH, LEAF_EDGE, EE_MORE } from '../city.js';
// the standing water without the lamps' and arrows' lights (Martin, 15 Dec 2026 morning; at Rapla they came back the same
// evening: "now that performance has been made better, perhaps lets bring back on rapla track the reflections of the led
// lights on the ground (damp grass and tarmac)"; `?poollamps=0` without them there too)
const POOL_NO_LAMPS = RICH_AUDRU || (typeof location !== 'undefined' && /[?&]poollamps=0/.test(location.search));
import { ENV_FADE } from '../reflect.js';
import { DRY, LEAVES, WETA, WET_AIR, dried } from '../wetalpha.js';
import { LAP_M, wetGround } from './wetground.js';
import { occlude } from '../occlude.js';
import { TOWN } from './townfine.js';
import { RX_FRONT, RX_FRONT_GLSL, REACH } from './rxfront.js';
import { BACKDROP, farGround, groundLate } from './backdrop.js';
import { createGroundLod, pushBack } from './groundlod.js';
import { LOW_CORNER, LOWLIGHT } from './lowlight.js';
import { FEET, feetFor, feetSteps, onFeetCame } from './feet.js';
import { PIXEL, STEP_DECL } from './footstep.js';
import { TREE_PIC, MOVING_PIC, TREE_SHADE_DECL, LEAF_DECL, leafLights, treeShadeGround, treeShadeUniforms } from './treeshade.js';
import { LEAF_PILE, LEAF_LAYER, leafSheet } from './leafedge.js';
import { earthRelief } from './earthrelief.js';
import { stones, wear, tarmac, TAR_M, glintGLSL, GLINT_LEAN, LEAN_MOST, STONES_M, STONES_TOP, WEAR_M } from './asphalt.js';
import { COVER } from './tln/coverfile.js';
import { MOSSY } from './fin/moss.js';
import { PAVE_FILM, PAVER_LAID, paveFilm, SETT_HEAD, SETT_SEE, STONE, STONE_3D, settGLSL } from './stone3d.js';
import { SAND_FEEL, WAVES_GLSL } from './riga/biksand.js';
import { KINDS, LAID } from './settkinds.js';
import { DIPS, SETTS_GLSL } from './setts.js';
import { askSquare, farSquares, squareTexture, waitedOut } from './groundfar.js';
import { nearby } from '../still.js';
import { cutGround } from './groundcut.js';
import { BAND, FOOT_M, stretch, chamferDown, chamferUp, dilateRows, erodeRows, firstOf4, hasWater, pavingRows, pixelRows, shoreInit, shoreRows, softenRows } from './groundmask.js';

const BASE = `${DATA}ortho/`;              // (this city's map: src/city.js)
const FAR_BASE = ATTACHED ? `${TOWN_DATA}ortho/` : BASE;       // (the far photo, with the town at the end of the city's road on it)

const SUN = sunDirection();
// The dry tarmac's gloss, tried in Rapla with the richer look (Martin, 14 Dec 2026, of a browser demo's dry tunnel road
// with its lamps drawn out along it: "in a tunnel there is also quite a bit of reflection on the road, check this
// too"; he wants the roads dry). Dry tarmac is no mirror, but seen flat along it throws back a good part of the light:
// the low sun as a long streak down the road towards it, which the trees' shadows cut (the ground's own shader below),
// and more of the sky's colour far ahead. `gloss`: the sky's sheen, times what every city has; `streak`: the sun's
// streak. ?sheen=0 (or ?rich=0) a Rapla page without; the trial's sliders move both (src/tune.js).
// (and Tartu's trial, ?rich=1 on a Tartu page, since the evening of 15 Dec 2026, Martin: "next up road gloss. perhaps we
// dont even need dampness here": the gloss and the sun's streak and the tarmac's own history, with no film, dew or damp
// picture there, so nothing of it mirrors)
// (not on the light page, whose ground is the plain page's with its tarmac's stones mixed ahead into one picture: TAR below)
const RICH = !LEAN && (RICH_LOOK || RICH_TOWN) && !(typeof location !== 'undefined' && /[?&]sheen=0/.test(location.search));
// The edges between grass, gravel and tarmac blended (Martin, 17 Dec 2026, at Pirita-Kose: "lets try to tackle the various
// transitions aswell ... let the grass feed into the tarmac a touch longer ... the needle litter etc can follow on onto the
// tarmac a bit without the grass itself ... a smoother transition from grass to gravel, make the grass reach a bit further
// on the gravel with fade out ... have some of the sand and stones fall over the tarmac line and get less and less ... in
// some cases the grass is shown between the gravel and tarmac"). Lines in the ground's own program behind a define (one
// program a page, as before): one more read of the road picture a pixel, a level of its mipmaps some 2.4 m across, says
// how near the tarmac and the gravel are; nothing past 95 m, nothing along a kerbed street. `?edges=0` the hard edges.
const EDGES = RICH && !(typeof location !== 'undefined' && /[?&]edges=0/.test(location.search));
// Majoraadi's start is a narrow strip of tarmac with gravel paths on both sides, so the 2.4 m read saw gravel across
// all of it and the sand and stones covered the whole road (Martin, 17 Dec 2026: "make an exceptiont majoraadi start on
// the gravel to asphalt thing ... make this part a bit less severe"). Round the stage's tarmac start (its points 0 to
// 35, src/race/raadi.json) the spill is read from the 1.2 m level and kept to a third: a constant of the one program.
// Finland's tarmac dry (ChatGPT's plan of 21 Dec 2026, #2274, Martin: "Dry asphalt throughout Finland"): the film's mirror
// kept to a faint grazing sheen, a tenth at most, nothing seen from above, so no tree is seen in the road (`?drycap=0` the
// film as in the other cities). A define of the one ground program a Finnish page has: no program more. And the look's
// `drycap` DRY ROAD CAP (1; Martin, the same evening: "I really do like the mirror even in dry conditions so perhaps let's
// keep those options available"): 0 is the full thin mirror again, between the two blended; 0 is what a page opens with since
// 22 Dec 2026 (he: "in ahvenisto enable tarmac mirror thin").
const LAP_BOX = [-148, 164, 318, 232].map((v) => v.toFixed(1));   // (the Ahvenisto lap's box, its middle and half its sides, m: the photo as it is there)
const TAPA_BOX = [13355, 3450, 237, 214].map((v) => v.toFixed(1));   // (Tapa's autocross track inside its outline, tools/tapa/cross/ground.py: its tiles are painted by paint.py there, and are the ground as it is)
// The park's floor under the trees round the Toomemägi lap (the lap's remaster, TOOME_PREVIEW; Martin, 22 Dec 2026, of the
// near-black banks by Vallikraavi and Baeri). The air photo has the crowns from above there, pale tops with black gaps
// between them, and the ground wore that picture. Where it does (the floor mask's alpha on such a page, from
// toome-cover.png by tools/race/toome-cover.py) the ground has a floor of its own colours: grass in broad stretches, last
// year's leaves and bare earth between them, more earth on a bank, a quarter of the photo's shade kept; the wood's litter
// lies over all but the grass, and on a bank it is laid along the slope, not drawn out down it. Beside the crowns the
// photo's cold shade of trees and houses is lifted (the game's own sun casts the shade there). Lines in the ground's one
// program within some 100 m of the lap's box: no picture read that was not there, no program more, nothing of it solid.
const TOOME_FLOOR = RICH && TOOME_PREVIEW;
// Tallinn's stone streets and squares behind ?fin=1 (Martin, 22 Dec 2026: "pavement: type"; street photos of Raekoja plats):
// the ground's own setts in the granite's real shades, domed, with moss in their joints, and no flat grey where they are
// too far to tell apart. Lines in the ground's one program, no picture.
const TLN_STONE = RICH && LAID;
const TOOME_BOX = [1148, 2821, 490, 634].map((v) => v.toFixed(1));   // (the lap's box, its middle and half its sides, m)
// (the photo's own long shadows and crowns taken out of the yards and lawns: Hämeenlinna's, and under ?fin=1 Pärnu's town,
// Rapla's, Tallinn and Tartu, whose summer photos have the same blue and black blots between the houses. Not round the city's circuit
// (Tallinn's: the Pirita-Kose lap; Tartu's: Toomemägi, whose floor is TOOME_FLOOR's), CALM_BOX; `?calm=0`)
const PHOTO_CALM = RICH && (HML || TOWN_PREVIEW) && !(typeof location !== 'undefined' && /[?&]calm=0/.test(location.search));
const CALM_BOX = HML ? LAP_BOX : TOOME_PREVIEW ? TOOME_BOX : (TLN_PREVIEW ? [85, -65, 1193, 561] : TOWN.circuit).map((v) => v.toFixed(1));
// (and its pale yards and drives, burnt out to white in a midday photo: a village street in Tartu's looked snowed over. Not Pärnu, whose beach is as
// pale; Tallinn and Rapla as they were)
const PALE_CALM = HML || BORN_NEW || TOOME_PREVIEW;
// And by those laps too where the new trees stand (Martin, 24 Dec 2026: "With the new trees - check if you need to
// redo the gorund aswell, vbecause if i recall some parta have the shadows painted down?"): the photo's midday shadows and its
// crowns seen from above lay under the trees' own shade, black patches all through the Kloostrimetsa woods and whole trees drawn
// on the car parks. CALM_LAP says which: 'all' the Pirita-Kose lap's ground as the city's, 'dark' (Rapla's laps and Audru, whose
// grass has its own colours) only what lies in the photo's shade. What is dark all round and no meadow's green is a wood's floor,
// needles and moss in stretches, under the litter of WOOD. For the eye alone; `?calmlap=0` the photo as it was.
const CALM_LAP = !PHOTO_CALM || !NEW_TREES || HML || BORN_NEW || TOOME_PREVIEW || (typeof location !== 'undefined' && /[?&]calmlap=0/.test(location.search)) ? '' : TLN_PREVIEW ? 'all' : 'dark';
// (how much of it at a point: what is laid beside the photo by its colours, a pavement's grass strip, asks this)
export const calmAt = (x, z) => {
  if (!PHOTO_CALM) return 0;
  const off = (b) => { const d = Math.hypot(Math.max(0, Math.abs(x - b[0]) - b[2]), Math.max(0, Math.abs(z - b[1]) - b[3])), t = Math.min(1, Math.max(0, (d - 20) / 100)); return t * t * (3 - 2 * t); };
  return (CALM_LAP === 'all' ? 1 : off(CALM_BOX)) * (TAPA ? off(TAPA_BOX) : 1);
};
const FIN_STREET = RICH && HML && !(typeof location !== 'undefined' && /[?&]gutter=0/.test(location.search));   // (`?gutter=0` the plain kerb)
// (the grass's tussocks drawn over the photo's colour from further off, FIELD_GLSL; `?sward=0` without)
const FIN_SWARD = RICH && HML && !(typeof location !== 'undefined' && /[?&]sward=0/.test(location.search));
export const DRY_CAP = RICH && HML && !(typeof location !== 'undefined' && /[?&]drycap=0/.test(location.search));
const EDGE_CALM = EDGES && RICH_TARTU ? 'vec4(2397.0, 476.0, 46.0, 62.0)' : '';
// The painted kerb line ends where Küüni's stone kerbs do (Martin, 26 Dec 2026, of the first corner: "whats this white line which extends from
// the kerb? shouod the kerb be in that place?"). It should not: the laser flight of 2024 and the street photographs have the paving run on level
// under the trees there, and at the lap's last corner. Every street of that kind gets a pale kerb along the edge of its paint (`kerb` below), and
// leaving it out for a piece of street would only move that edge across the paving. So the ground draws none along these stretches,
// [x, z, x, z] each. Only drawn: a wheel never felt that line.
const KERBLESS = TARTU ? [[1546.9, 2976.6, 1498.6, 2925.2], [1526.6, 2977.6, 1487.4, 2936.0], [1638.6, 3073.6, 1643.4, 3068.7]] : [];
const KERBLESS_GLSL = KERBLESS.length ? `float kerbOff(vec2 p) {
  float d = 1e6;
  ${KERBLESS.map(([x, z, u, v]) => `{ vec2 q = p - vec2(${x.toFixed(1)}, ${z.toFixed(1)}), w = vec2(${(u - x).toFixed(1)}, ${(v - z).toFixed(1)}); d = min(d, length(q - w * clamp(dot(q, w) / dot(w, w), 0.0, 1.0))); }`).join(' ')}
  return d;
}
` : '';
// The edges of tarmac drawn sharp (Martin, 26 Dec 2026, two pictures of Ahvenisto: "general ahvenisto. some fuzzyness near the road edges"; `?sharpedge=0`
// without). EDGES lays tufts in the air photo's own colour over a road's last metre: by this lap the photo has pale old tarmac and concrete there, so
// it was a pale mist along every edge, a metre wide on a soft noise. Here the tarmac ends in one line, a few centimetres wide and crumbled by a few more,
// tufts are small, few and the grass's own drab green, the dust lies only at the very edge, and the metre outside, where the photo smears tarmac into
// grass, is the field's grass and thatch. Lines in the ground's program: two reads of the noise sheet, on the edge's own pixels alone.
// (Estonia's four with their broken edges, EE_MORE: the same pale mist lay along their streets where the photo has a pale yard or shoulder)
const SHARP_EDGE = EDGES && (HML || EE_MORE) && !(typeof location !== 'undefined' && /[?&]sharpedge=0/.test(location.search));
export const SHEEN = { gloss: { value: 1.7 }, streak: { value: 1 } };
// What the shine on the road is coloured by under northern lights: the moon's, at its bright middle and round it (src/north/moonshine.js
// has them). Everywhere else it is the evening sun's, written in the program.
export const SHINE = { mid: { value: new THREE.Vector3(1, 0.6, 0.38) }, rim: { value: new THREE.Vector3(1, 0.6, 0.38) } };
export const SHEEN_RICH = RICH;
// The sun's light where it lands, by SUN RAYS (Martin, 17 Dec 2026, with a photo of a forest road in dappled light: "should
// they leave distinct contrasty patterns on the road / surface too where they reach to?", and to the two ideas "lets try"):
// x the dapple (a computer's: where shade lies round a spot, the shadow picture read four times 2.5 m about it, a lit
// fleck takes more of the sun and the shade less of the sky), y the shadow picture's width a metre, z the clouds' shadows
// (phones too: soft spots under the low clouds, `CLOUD_SH` from skyclouds.js, drifting with them). Lines in the ground's
// program behind RICH_SHEEN, no program more.
// (a phone reads the 6 nearest: the loop runs for every ground pixel, and its card is the limit there; Martin's Xiaomi,
// 17 Dec 2026, "the card's pixels at their limit" in the options window at Tallinn's velodrome)
export const CLOUD_SH_N = TOUCH ? 6 : 12;
// (its reads as the ground's program does them, two brackets left open for what is done with `gK`: how much of the dapple there is at this spot; and the same for
// what lies on the ground like a strip of the street, `dappleTop`: beside a road lit so, a tram's track stood as if in the shade. A computer's alone)
const DAPPLE_READ = `if (uDapple.x > 0.0) {
  vec4 gSc = vDirectionalShadowCoord[0];
  gSc.xyz /= gSc.w;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    gSc.z -= directionalLightShadows[0].shadowBias;
  #else
    gSc.z += directionalLightShadows[0].shadowBias;
  #endif
  // (and nothing read past 58 m, where it has faded out, nor outside what shows of the shadow's box: src/sunbox.js)
  float gEd = sunWinIn(gSc.xy);
  if (gEd > 0.014 && length(vViewPosition) < 58.0) {
    float gR = uDapple.y * 2.5, gAr = 0.0;
    gAr += ${shadowRead('directionalShadowMap[0]', 'vec3(gSc.xy + vec2(gR, 0.3 * gR), gSc.z)')};
    gAr += ${shadowRead('directionalShadowMap[0]', 'vec3(gSc.xy - vec2(gR, 0.3 * gR), gSc.z)')};
    gAr += ${shadowRead('directionalShadowMap[0]', 'vec3(gSc.xy + vec2(-0.3 * gR, gR), gSc.z)')};
    gAr += ${shadowRead('directionalShadowMap[0]', 'vec3(gSc.xy - vec2(-0.3 * gR, gR), gSc.z)')};
    // (faded in from the shadow's box's edge and with distance, so a stretch of wood coming into the box at speed
    // takes its dapple slowly, not as a patch: Martin, 17 Dec 2026, at Pirita, "perhaps could use a bit of a fade in")
    float gK = uDapple.x * smoothstep(0.9, 0.35, gAr * 0.25) * smoothstep(0.014, 0.171, gEd) * (1.0 - smoothstep(28.0, 58.0, length(vViewPosition)));`;
// (`said`: the program knows uDapple already: leaftop.js)
export function dappleTop(shader, said = false) {
  if (!RICH || TOUCH) return;
  shader.uniforms.uDapple = DAPPLE.on;
  shader.fragmentShader = (said ? shader.fragmentShader : shader.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uDapple;')).replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
    #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0 && NUM_DIR_LIGHTS > 0 && defined( SHADOWMAP_TYPE_PCF )
    ${DAPPLE_READ}
        float gFull = saturate(dot(normal, directionalLights[0].direction)) * directionalLights[0].color.g * RECIPROCAL_PI * diffuseColor.g;
        float gSun = gFull > 0.0001 ? clamp(reflectedLight.directDiffuse.g / gFull, 0.0, 1.0) : 1.0, gFl = gSun * gK;
        reflectedLight.directDiffuse *= (1.0 + 0.9 * gFl) * mix(vec3(1.0), vec3(1.06, 0.98, 0.86), min(1.0, gFl));
        reflectedLight.indirectDiffuse *= 1.0 - 0.32 * (1.0 - gSun) * gK;
      }
    }
    #endif`);
}
// Tarmac of small sharp stones (Martin, 24 Dec 2026: "The tarmac, even when it is dry, should perhaps have a more small-stone'y,
// grainy and more sharp look? Currently it is more blurry"; `?grit=0` as it was), every page with the richer look. Two layers of
// stones and wear (asphalt.js) lie in the gravel's own picture, which is a pile of three now, so the program has no picture
// more; and three reads of them take the place of six of the noise sheet, so none more either. Each is read only where its
// marks are about a pixel: the stones themselves near the car, what is left of them to some 60 m, the worn stretches on.
const GRIT = RICH && !(typeof location !== 'undefined' && /[?&]grit=0/.test(location.search));
// The light page's tarmac (LEAN, 28 Dec 2026): stones and wear in one ready picture (asphalt.js `tarmac`), read where the plain page reads its soft noise: no read more. ?tar=0 without
const LEAN_PIC = LEAN && MOVING_PIC;      // (its shade under trees and houses: src/world/treeshade.js)
// (and what is damp at Rapla's laps and Audru's: the same picture of it (DAMP), one read, painted into the ground with the water's mirror of the page's sky and
// skyline, read only where water stands or the ground is wet; ?leandamp=0)
const LEAN_DAMP = LEAN && (RAPLA || RICH_AUDRU) && !(typeof location !== 'undefined' && /[?&]leandamp=0/.test(location.search));
const TAR = LEAN && !(typeof location !== 'undefined' && /[?&]tar=0/.test(location.search));
const TAR_TEX = { value: null };
function tarTexture() {
  if (TAR_TEX.value) return TAR_TEX;
  const t = new THREE.DataTexture(tarmac(512), 512, 512, THREE.RedFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.anisotropy = 4;
  t.needsUpdate = true;
  TAR_TEX.value = cardOnlyData(t);
  return TAR_TEX;
}
const SETT_3D = STONE_3D && GRIT;      // (the setts of the streets and the yards' blocks stand up out of their joints: src/world/stone3d.js)
const SETTS = SETT_3D && TLN_STONE && KINDS;      // (each street of stone laid and worn its own way: src/world/setts.js)
const GRIT_PX = TOUCH ? 256 : 512, GRIT_ANISO = TOUCH ? 4 : 8;
const GRIT_READ = (uv, layer) => `texture(uGravel, vec3(${uv}, ${layer}.0), ${BUILT_UP ? '-0.6' : '-0.2'})`;
// The tarmac's shine lies on its stones too (Martin, 24 Dec 2026, of the sun's glow on the road at Ahvenisto beside a photo of a
// real street: "is it possible that the shine that comes from the tarmac uses also a similar small-stoney structure, so it has some
// darker small bits in it between the stones?"; `?glint=0` the smooth glow of before): the low sun's streak and the round glow at
// its mirror point are broken up by `glint` (asphalt.js), each stone's top thrown bright, the binder between left dark, and at the
// glow's edges the few stones that lean the right way. Two reads of the same picture, only where the glow is.
const GLINT = GRIT && !(typeof location !== 'undefined' && /[?&]glint=0/.test(location.search));
const GRAVEL_READ = (uv) => (GRIT ? `texture(uGravel, vec3(${uv}, 0.0))` : `texture2D(uGravel, ${uv})`);
export const DAPPLE = { on: { value: new THREE.Vector4() }, sh: { value: Array.from({ length: CLOUD_SH_N }, () => new THREE.Vector4()) } };
// Pond and river banks (Martin, 17 Dec 2026, at a Majoraadi pond: "grass to water is fairly striaght and stron cut between
// those two. the water should bperhaps be a bit darker right around the edge as it is sort of perhaps in some slight
// shade? ... it should not be a bit greener if the grass is right on the edge"): the sector's ground mask keeps, in its
// unused blue, how far each metre is from the map's water cells (signed: 0.5 at the line, + into the water, 8 m a unit,
// `shoreRows`), made once with the mask where the sector has water. The ground's program darkens and wets the bank in
// a ragged band and lays a dark green silt under the water; the clear water reads the same channel (scenery.js
// `shore`) and goes shallow, darker and greener towards the bank. One channel of a picture already there: nothing more
// to hold or draw. `?shore=0` the old cut.
const FEET_LEAN = LEAN && LOWLIGHT && FEET.value > 0, FEET_ON = RICH && FEET.value > 0;            // (feet.js: what the ground is where things stand in it)
const SETTS_LINES = !SETTS ? '' : `
          ${SETT_SEE('vWxz', 'vWy', 'stone > 0.5')}
          ${COVER ? 'if (sTone.r < 0.35) { gRun = sRun; gNear = s3; setts = pavers(vWxz, sTone.g * 3.14159265, max(sFw.x, sFw.y), grain, dist); }\n          else {' : '{'}
            float sK = settDeep(), sShine, sSeen;
            vec2 sLean;
            if (s3 > 0.0) { gDots *= sK; sTp = settLaid(sTp, vec2(dot(sRun, sAc), dot(sRun, sAl)) * sK, G_FINE); }
            setts = settLook(vWxz, abs(vec2(dot(sGa, sAc), dot(sGa, sAl))) + abs(vec2(dot(sGb, sAc), dot(sGb, sAl))), grain, ${HML ? '1.0 - smoothstep(0.6, 1.0, rdS.r)' : '1.0 - smoothstep(0.45, 0.98, rdS.g)'}, ${FEET_ON ? `1.0 - smoothstep(0.1, 0.9, mk.a * ${FOOT_M.toFixed(1)})` : '0.0'}, s3, sShine, sLean, sSeen) * mix(vec3(1.0), tint, 0.5);
            gLean -= (sAc * gSt.x + sAl * gSt.y) * 0.4 * sK * (1.0 - sWet) * stone;
            gSett = mix(1.0, sShine, stone);
            gSettN = sLean * stone;
            gPolish *= stone;
          }
`;
export const SHORE = { value: RICH && !(typeof location !== 'undefined' && /[?&]shore=0/.test(location.search)) ? 1 : 0 };          // (the velodrome's own track takes the same, src/world/tln/velosheen.js)
// Damp tarmac off the racing line and puddles in the grass (Martin, 14 Dec 2026, with a drone still of the Rapla track
// on a damp day: "on tarmac some wet patches and dampness that could be used as reflections in strategic off the main
// line areas ... perhaps then afew puddles seen between the grass straws"). One small picture over the track (red the
// damp, green the puddles: tools/race/rapla-damp.py, from where the logged drives do not go), read in the ground's own
// program: the damp darker and glossier, giving back the sky and the sun's streak; the racing line stays dry. A look
// only: the grip is the dry road's. `rect` is the picture's corner, one over its size, and how much of it shows (the
// look's `damp`); main.js gives the picture once it has loaded.
// The damp comes in grades (he, an hour on, with stills of a wet forest road: "they are very uniform ... patches or
// grades of going almost full mirror in some drops and then the damp parts in edges ... the puddles in grass can be i
// think full mirror"): where the picture's damp is deepest, broken up by the noise sheet, water stands in pools with
// the tarmac's grain poking through at their edges, and a pool, like a puddle in the grass, mirrors the environment
// the cars' paint mirrors (`env`: the sky everywhere, the trees too where the car's look round is kept up; `gain`
// takes the paint's own strength off it again). One read of that picture where there is a pool.
// The wood's floor over the air photo (Rapla, src/world/rpl/woodfloor.js; ?woodfloor=0 none): a mask of where the
// woods are (red), a detail picture of needles, leaves and moss drawn near the camera in its own colours at the
// photo's shade, and that picture's mean colour. rect: x0, z0, 1 / size, strength.
// (open: how much of the floor lies on the open ground from the wood's edge to the track, the mask's green; the look's
// wfloor, FLOOR TO THE TRACK)
// (meadow, mmean: the open field's floor and its mean colour, laid where the mask's blue says, near the laps; field: how
// much of it, the look's mfloor, FIELD LITTER)
// Greener grass round a place whose photo was flown on a dry summer day (Martin, 17 Dec 2026, of Majoraadi: "the majoraadi
// surrounding grass. can greenness be added back to it a bit"): within at.z metres of (at.x, at.y), fading out by at.w,
// the grass (dry or green, not paths, gravel or tarmac) is drawn towards a pastel green at its own brightness, in broad
// patches, by amt (the look's mgreen, MAJORAADI GREEN). And vary (the look's mvary, TURF VARIETY; he, the same day: "a bit
// more variance, like some just a bit lilaci or other color patches"): soft lilac, warm straw and cool sage patches of a
// few metres over the same grass, at its own brightness. Lines in the ground's own program, no picture.
export const GREEN = { at: { value: new THREE.Vector4(0, 0, 0, 1) }, amt: { value: 0 }, vary: { value: 0 } };
export const GREEN_TINT = [0.62, 1.18, 0.42];      // (also the stage's tall grass, src/race/raadi.js)
export const WOOD = { tex: { value: null }, floor: { value: null }, mean: { value: new THREE.Vector3(0.05, 0.035, 0.02) }, rect: { value: new THREE.Vector4(0, 0, 0, 0) }, open: { value: 1 }, meadow: { value: null }, mmean: { value: new THREE.Vector3(0.03, 0.03, 0.01) }, field: { value: 1 }, ok: { value: 0 }, drive: { value: null }, drect: { value: new THREE.Vector4(0, 0, 0, 0) } };
// Where the ground's program stops asking after what cannot be seen (Martin, 23 Dec 2026, his pick of ten ideas: "Draw the
// ground past 200 m in a simpler way"). Weighed, the ground past 200 m was a hundredth of a flat town's ground and the near
// tarmac's fine reads the most of its cost, and both are looked at the same way: a picture's read whose pixel is so big on
// the ground (`gM`, metres, the long way: 2 cm at 5 m from the car, 30 cm at 21, 2.3 m at 59 on a computer's screen, more
// on a phone's) that all of the picture's grains fall into it gives the picture's mean, so the mean stands there and nothing
// is read. `farFade(m)`: 1 up to a pixel of m metres, 0 from two and a half times that; m about a quarter of the read's period
// (the reads are taken along the view up to four at a time). The rest that has faded out by 95 m is not asked past it.
// `?farground=0`: every read everywhere.
const FAR_M = typeof location !== 'undefined' && /[?&]farground=0/.test(location.search) ? 0 : 1;
export const FAR_DECL = STEP_DECL + `#define FAR_M ${FAR_M.toFixed(1)}\nfloat gM = 0.0;\nfloat farFade(float m) { return 1.0 - smoothstep(m, 2.5 * m, gM); }\n`;
// The ground's light form (Martin, 24 Dec 2026: "a lot of people have regular work laptops ... smooth playing is nr 1 priority",
// "however also while thinking of as much as the nice graphics as possible"; `?lightground=0`, `=1`). Weighed on the lowest level, the
// ground's program cost the card 3.4 times what the page before the richer look asked of it (123 of a frame's 330 ms on the software card, 36
// there), more than anything else in the frame. So every part of it that is a second or a third read of what one read shows
// asks `G_FINE` first: whole at full sharpness and near it, but only within `FINE` metres of the eye (28 Dec 2026: 30, drawn in from
// 70 km/h to nothing at 110; `fineStep` in src/main.js, `?finefar=100000`: about a fifth of the ground's weight at speed, some 2 of 255 from
// the picture before; water's mirror and the clouds' shadows, which show far off, stay whole); on the bottom rungs, a phone's too, whose frame is drawn at three quarters of the
// screen's sharpness and less, `FINE` is 0 and those parts are gone past (a uniform: no program made); and a page that knows from its
// start that the card is a weak one (src/chips.js, or light mode) has a program without them, which its compiler makes in half the time.
// What stays is what one sees at that sharpness: every colour, the stones near the car, the grass's blades and litter, the park's floor,
// tufts over the tarmac's edge, the thin mirror, the clouds' shadows (worked out at the corners there).
export const FINE = { value: 1e5 };
let FINE_DECL = 'uniform float uFine;\n#define G_FINE (uFine > 0.5)\n';
export let GROUND_LIGHT = false;
export function lightGround(on) { GROUND_LIGHT = !!on; if (on) FINE_DECL = 'const float uFine = 0.0;\n#define G_FINE false\n'; }
// The open field's floor near the laps (Martin, 17 Dec 2026, of the open grass by the tracks: "is there some other nice
// litter types that could exist also on open grass fields?", then "make them look really real life like and beautiful,
// photorealistic, but still fitting into the surrounding"), one function for the ground's program and the velodrome's
// field (src/world/tln/velodroom.js): broad stretches of last summer's pale thatch, of deeper clover and of fresher sward,
// bare worn earth in a few places, molehills where moles are, seed heads and the last flowers in some stretches; the
// field's picture (WOOD.meadow, src/world/rpl/woodfloor.js) near the camera, in the photo's own shade. Reads uDetail,
// uMeadow, uMeadowMean and uSunDir, which the program declares (FIELD_DECL where it does not have them).
// The Ahvenisto lap's bare ground and mown lawns (Martin, 23 Dec 2026, of a real lap seen from a car: "it shows quite nicely
// were bare earth is sees and to mimic this would add a lot of realism"). The tiles say where: tools/fin/ahvenisto-earth.py
// paints earth, sand and rubble into them, and what has no green in its colour is bare (`feE`), the greyer the stonier (`feS`);
// a green deeper than any photographed grass is a lawn (`feL`). Bare ground takes the crushed stone's own picture at three
// sizes, crumbs near the car and stones of a hand's and a head's size up the banks, and none of the field's litter over it; a
// lawn is a kept one, without thatch, molehills and flowers. Read only where a pixel is bare. `?earth=0` the ground without.
// (And the clay, the pale banks and the bare infield of Tapa's autocross track, painted into its tiles by tools/tapa/cross/paint.py;
// and the sand and the trodden earth beside the Biķernieki lap in Riga, by tools/riga/bikernieki/paint.py)
const EARTH_BOX = HML ? LAP_BOX : RIGA ? CALM_BOX : TAPA_BOX;
const FIN_EARTH = RICH && (HML || TAPA || RIGA) && !(typeof location !== 'undefined' && /[?&]earth=0/.test(location.search));
export const FIELD_GLSL = `
// (1 a wild field; 0 a kept one, a pitch: no bare earth, molehills or flowers)
float fWild = 1.0;
vec3 fieldLitter(vec3 c, vec2 p, float dist) {
  if (!G_FINE) {
    // (the light form: its broad stretches from two noises, and its picture once near the camera)
    float lA = texture2D(uDetail, p * 0.0011 + 0.21).r * 2.0 - 1.0, lB = texture2D(uDetail, p.yx * 0.0017 + 0.53).r * 2.0 - 1.0;
    float lT = smoothstep(0.42, 0.72, 0.6 * lA + 0.2), lC = smoothstep(0.5, 0.75, lB) * (1.0 - lT), lF = smoothstep(0.55, 0.8, 1.0 - lA) * (1.0 - lC);
    float lk = 1.0 - smoothstep(24.0, 60.0, dist);
    vec3 lp = uMeadowMean;
    if (lk > 0.0) lp = texture2D(uMeadow, p / 3.0).rgb;
    return c * mix(vec3(1.0), clamp(lp / uMeadowMean, 0.0, 2.2), 0.55 * lk) * mix(vec3(1.0), vec3(1.2, 1.07, 0.7), 0.7 * lT) * mix(vec3(1.0), vec3(0.84, 1.04, 0.86), 0.8 * lC) * mix(vec3(1.0), vec3(0.95, 1.06, 0.84), 0.5 * lF);
  }
  float nA = texture2D(uDetail, p * 0.0011 + 0.21).r * 2.0 - 1.0, nB = texture2D(uDetail, p.yx * 0.0017 + 0.53).r * 2.0 - 1.0;
  float nC = texture2D(uDetail, p * 0.0047 + 0.77).r * 2.0 - 1.0, nD = texture2D(uDetail, p.yx * 0.00053 + 0.05).r * 2.0 - 1.0;
  float thatch = smoothstep(0.42, 0.72, 0.6 * nA + 0.4 * nD), clover = smoothstep(0.5, 0.75, nB) * (1.0 - thatch), fresh = smoothstep(0.55, 0.8, 1.0 - nA) * (1.0 - clover);
  float worn = smoothstep(0.7, 0.86, 0.55 * nC + 0.45 * nB) * (1.0 - clover) * fWild;
  float fk = 1.0 - smoothstep(30.0, 85.0, dist);
  fk *= 1.0 - smoothstep(1.0, 2.5, max(length(dFdx(p)), length(dFdy(p))));       // (a pixel wider than its tufts: farFade in the ground's program)
  // (where the field's picture has faded out its mean stands, and nothing is read)
  vec4 ma = vec4(uMeadowMean, 0.0), mb = ma;
  if (fk > 0.0) { ma = texture2D(uMeadow, p / 3.0); mb = texture2D(uMeadow, mat2(0.8, 0.6, -0.6, 0.8) * p / 5.3 + 0.31); }
  vec3 mf = mix(vec3(1.0), clamp(mix(ma.rgb, mb.rgb, 0.35) / uMeadowMean, 0.0, 2.2), 0.6 * fk);
  vec3 LM = vec3(0.2126, 0.7152, 0.0722);
  float lum = dot(c, LM);
  // (each stretch's own colour at the photo's own brightness, pastel and muted: straw, deep clover, fresh green)
  vec3 tint = mix(vec3(1.0), vec3(1.2, 1.07, 0.7), 0.7 * thatch) * mix(vec3(1.0), vec3(0.84, 1.04, 0.86), 0.8 * clover) * mix(vec3(1.0), vec3(0.95, 1.06, 0.84), 0.5 * fresh);
  vec3 fc = c * mf * tint;
  #ifdef FIN_SWARD
    // Ahvenisto's grass seen from further off (Martin, 22 Dec 2026: the air photo under it "is so low resultion ... it
    // makes the sceenery and grass a bit square-y ... use the ortophoto more of an indication of what is there, but add
    // some more realistic layering on it"): the photo says only the colour, and the field's own picture read again at
    // some 17 and 29 m a side draws the tussocks, the clumps and the dark gaps between them, each lit on the sun's side
    // and in shade on the other, from where the blades fade out to where the haze takes over
    float sk = smoothstep(6.0, 34.0, dist) * (1.0 - smoothstep(190.0, 300.0, dist));
    if (sk > 0.0) {
      float sm = dot(uMeadowMean, LM), s0 = dot(texture2D(uMeadow, p / 17.0).rgb, LM) / sm, tuss = s0, side = 0.0;
      #if FIN_SWARD > 1
        // (a computer: the second size, turned, so nothing repeats, and the read a hand's width nearer the sun)
        tuss = 0.55 * s0 + 0.45 * dot(texture2D(uMeadow, mat2(0.6, -0.8, 0.8, 0.6) * p / 29.0 + 0.17).rgb, LM) / sm;
        side = clamp(s0 - dot(texture2D(uMeadow, (p + normalize(uSunDir.xz + 1e-4) * 0.32) / 17.0).rgb, LM) / sm, -1.0, 1.0);
      #endif
      fc *= mix(vec3(1.0), (0.26 + 0.6 * min(tuss, 2.4)) * (1.0 + 0.45 * side) * vec3(1.0, 1.03, 0.9), 0.85 * sk * (0.45 + 0.55 * fWild));
    }
  #endif
  // (bare worn earth: a soft brown at the photo's brightness, crumbs and stones from the field's picture)
  float crumb = mix(1.0, dot(mix(ma.rgb, mb.rgb, 0.5), LM) / dot(uMeadowMean, LM), min(1.0, 4.0 * fk));
  vec3 earth = vec3(lum) * vec3(1.18, 0.96, 0.72) * mix(1.0, 0.65 + 0.35 * crumb, fk) * 0.85;
  fc = mix(fc, earth, worn * 0.75);
  // (molehills: one or none in each 9 m square, in the stretches where moles are, a mound of fresh dark earth
  // with a crumbled edge, lit on the sun's side)
  vec2 cid = floor(p / 9.0);
  vec3 hm = fract(sin(vec3(dot(cid, vec2(127.1, 311.7)), dot(cid, vec2(269.5, 183.3)), dot(cid, vec2(419.2, 371.9)))) * 43758.5453);
  float moles = smoothstep(0.6, 0.75, nC) * smoothstep(0.35, 0.5, nD) * fWild;
  if (hm.x < 0.55 * moles) {
    vec2 dd = p - (cid + 0.2 + 0.6 * hm.yz) * 9.0;
    float rr = length(dd) / (0.3 + 0.22 * hm.y) + 0.35 * (crumb - 1.0);
    float mh = 1.0 - smoothstep(0.75, 1.05, rr);
    float lit = 1.0 + 0.45 * dot(dd / max(length(dd), 1e-3), normalize(uSunDir.xz + 1e-4)) * smoothstep(0.2, 0.9, rr);
    fc = mix(fc, vec3(lum) * vec3(0.95, 0.72, 0.52) * 0.62 * lit * (0.8 + 0.4 * crumb), mh * 0.92);
  }
  // (the seed heads and the last flowers: faded cream, pale straw yellow and a soft lilac, only in some
  // stretches, near the camera)
  float flowers = smoothstep(0.5, 0.7, 0.5 * nB + 0.5 * (1.0 - nC)) * (1.0 - worn) * (1.0 - smoothstep(12.0, 40.0, dist)) * fWild;
  float sp = max(ma.a, mb.a * 0.8) * flowers;
  float sh = fract(sin(dot(floor(p * 24.0), vec2(12.9898, 78.233))) * 43758.5453);
  vec3 spc = sh < 0.5 ? vec3(0.62, 0.58, 0.48) : sh < 0.8 ? vec3(0.6, 0.52, 0.3) : vec3(0.5, 0.44, 0.56);
  fc = mix(fc, spc * 0.42 * clamp(lum / 0.08, 0.5, 1.6), 0.75 * sp);
  return fc;
}
`;
export const FIELD_DECL = 'uniform sampler2D uDetail;\nuniform sampler2D uMeadow;\nuniform vec3 uMeadowMean;\nuniform vec3 uSunDir;\n';
// the uniforms another program needs for it (the detail sheet is put here when the ground is made)
export const FIELD_U = { uFine: FINE, uDetail: { value: null }, uMeadow: WOOD.meadow, uMeadowMean: WOOD.mmean, uSunDir: { value: SUN }, uField: WOOD.field, uFieldOk: WOOD.ok };
// a plain (Lambert) material of a field of grass laid by hand: the same litter where its geometry's `aField` says (0 to 1;
// under 0 a kept field, a pitch, its weight the value's size: no bare earth, molehills or flowers there),
// once the field's picture is made (one program for all such materials: their key is the same)
export function fieldLitterOn(material) {
  material.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, FIELD_U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aField;\nvarying float vFw;\nvarying vec2 vFxz;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvFw = aField;\nvFxz = (modelMatrix * vec4(transformed, 1.0)).xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vFw;\nvarying vec2 vFxz;\nuniform float uField;\nuniform float uFieldOk;\n' + FINE_DECL + FIELD_DECL + FIELD_GLSL)
      .replace('#include <color_fragment>', '#include <color_fragment>\nif (vFw != 0.0 && uFieldOk > 0.0) { fWild = step(0.0, vFw); diffuseColor.rgb = mix(diffuseColor.rgb, fieldLitter(diffuseColor.rgb, vFxz, length(vViewPosition)), abs(vFw) * uField); }');
  };
  material.customProgramCacheKey = () => 'fieldlitter';
  return material;
}
// The hand-laid lawns and verges (streetkit.js's `lawn` and `verge`: a sheet of the shared grass picture over the ground)
// take the floor the ground under them would have (Martin, 17 Dec 2026, at Toomemägi: "add the beautiful undergrowth
// grass also to the parts where the previous grass was painted on? (old one between the sidewalk and cobbled road. new
// one to the right of the sidewalk under the trees"): the same floor mask (WOOD), the wood's litter where its red and
// green say, the open field's where its blue says, in the same colours at the sheet's own shade. One program for all
// such sheets (their key is the same), uniforms only; nothing where no mask lies.
const LAWN_U = { ...FIELD_U, uWood: WOOD.tex, uWoodFloor: WOOD.floor, uWoodMean: WOOD.mean, uWoodRect: WOOD.rect, uWoodOpen: WOOD.open };
export function lawnFloorOn(material) {
  material.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, LAWN_U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vLxz;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvLxz = (modelMatrix * vec4(transformed, 1.0)).xz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vLxz;\nuniform float uField;\nuniform float uFieldOk;\nuniform sampler2D uWood;\nuniform sampler2D uWoodFloor;\nuniform vec3 uWoodMean;\nuniform vec4 uWoodRect;\nuniform float uWoodOpen;\n' + FINE_DECL + FIELD_DECL + FIELD_GLSL)
      .replace('#include <color_fragment>', `#include <color_fragment>
      if (uWoodRect.z > 0.0 && uWoodRect.w > 0.0) {
        vec2 wuv = (vLxz - uWoodRect.xy) * uWoodRect.z;
        if (wuv.x > 0.0 && wuv.x < 1.0 && wuv.y > 0.0 && wuv.y < 1.0) {
          vec3 wm3 = texture2D(uWood, wuv).rgb;
          float dist = length(vViewPosition);
          // (the open field's litter where the mask's blue is, as on the ground)
          float mw = wm3.b * uField * uFieldOk * (1.0 - wm3.r) * uWoodRect.w;
          if (mw > 0.0) diffuseColor.rgb = mix(diffuseColor.rgb, fieldLitter(diffuseColor.rgb, vLxz, dist), mw);
          // (the wood's floor, and carried out from its edge over the open ground)
          float wo = min(1.0, wm3.g * uWoodOpen) * (1.0 - wm3.r);
          float wd = (wm3.r + wo) * uWoodRect.w * (1.0 - smoothstep(45.0, 95.0, dist));
          if (wd > 0.0) {
            vec3 fa = texture2D(uWoodFloor, vLxz / 4.0).rgb, fb = fa;
            float pk = texture2D(uDetail, vLxz * 0.0042 + 0.13).r * 2.0 - 1.0, pk2 = 0.5;
            if (G_FINE) { fb = texture2D(uWoodFloor, mat2(0.8, 0.6, -0.6, 0.8) * vLxz / 6.7 + 0.31).rgb; pk2 = texture2D(uDetail, vLxz * 0.0019 + 0.71).r * 2.0 - 1.0; }
            vec3 fl = mix(fa, fb, 0.35) / uWoodMean;
            vec3 tintW = mix(vec3(1.0), vec3(0.8, 1.12, 0.62), smoothstep(0.55, 0.85, pk)) * mix(vec3(1.0), vec3(1.25, 0.95, 0.62), smoothstep(0.6, 0.9, pk2));
            vec3 LW = vec3(0.2126, 0.7152, 0.0722);
            vec3 own = fl * uWoodMean * clamp(dot(diffuseColor.rgb, LW) / dot(uWoodMean, LW), 0.35, 2.2);
            float ow = wo / max(wm3.r + wo, 1e-3);
            diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb * clamp(fl, 0.0, 3.0), own, mix(0.75, 0.4, ow)) * tintW, mix(0.85, 0.75, ow) * wd);
          }
        }
      }`);
  };
  material.customProgramCacheKey = () => 'lawnfloor';
  return material;
}
// Yards laid in paving stones (Tallinn behind ?fin=1, what the city's own map has as concrete: src/world/tln/coverfile.js): grey
// blocks of 20 by 10 cm half a stone over from row to row, or in one yard of four slabs of half a metre, along the yard's own long
// side `a`; no two of a shade, moss in the joints here and there, relaid and rained-on stretches. Finer than a pixel (`px`, metres)
// they go to their mean, the stretches stay. No picture but the ground's one sheet of noise; asked where such a yard is alone.
const PAVER_GLSL = `
vec3 pavers(vec2 w, float a, float px, float grain, float dist) {
  vec2 al = vec2(cos(a), sin(a)), p = vec2(dot(w, al), dot(w, vec2(al.y, -al.x)));
  float slab = 1.0 - step(0.5, mod(floor(a / 3.14159265 * 255.0 + 0.5), 4.0));
  vec2 u = mix(vec2(0.2, 0.1), vec2(0.5), slab), q;
  ${SETT_3D ? 'if (gNear > 0.0) { p = paverLaid(p, u, vec2(dot(gRun, al), dot(gRun, vec2(al.y, -al.x))), gNear, G_FINE); gLean -= (al * gSt.x + vec2(al.y, -al.x) * gSt.y) * 0.3; }' : ''}
  q = p / u;
  q.x += 0.5 * mod(floor(q.y), 2.0);
  vec2 i = mod(floor(q), 289.0), f = abs(fract(q) - 0.5) * u;
  float h = fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453), h2 = fract(h * 17.13 + 0.31);
  float n0 = texture2D(uDetail, w * 0.0037 + 0.31).r * 2.0 - 1.0, n1 = texture2D(uDetail, w * 0.023 + 0.77).r * 2.0 - 1.0, n2 = texture2D(uDetail, w * 0.13 + 0.11).r;
  float near = 1.0 - smoothstep(0.25, 0.8, px / u.y), e = min(0.5 * u.x - f.x, 0.5 * u.y - f.y);
  float top = smoothstep(0.0015, 0.0055 + 0.8 * px, e);
  vec3 c = mix(vec3(0.395, 0.378, 0.376), vec3(0.425, 0.405, 0.385), n0);
  vec3 one = c * (0.82 + 0.34 * h) * mix(vec3(1.0), vec3(1.07, 0.97, 0.92), step(0.86, h2));
  float moss = smoothstep(0.45, 0.8, n1) * smoothstep(0.3, 0.7, n0);
  vec3 gap = mix(vec3(0.15, 0.137, 0.125), vec3(0.115, 0.14, 0.06), moss);
  vec3 r = mix(c * mix(0.93, 0.98, slab), mix(gap, one, top), near);
  r *= (0.84 + 0.22 * grain) * (0.8 + 0.3 * n1) * (0.86 + 0.24 * n2);
  return mix(r, r * vec3(0.8, 0.82, 0.86), 0.6 * smoothstep(0.55, 0.85, n0 * 0.6 + n1 * 0.4));
}`;
// The tyres' wakes through standing water (Martin, 17 Dec 2026: "when goinf through a pudde (like in rapla kart), there
// should be some elemtn of the tire leaving amark in the puddle? it can close back up of course after a sec or two and
// get still again"): the last places of each wheel, WAKE_N points (x, z, age in s, 1 where it is joined to the point
// before), written a frame by src/world/rpl/splash.js, and the box they lie in (x0, z0, x1, z1; empty when no wheel has
// been in water for a while). Read by the ground's program only in its pools and puddles, inside that box.
// A gravel road's own life (Martin, 17 Dec 2026, of Majoraadi: "a bit more characted, a bit like in rapla gravel, but not
// real ponds, but som eother rela life grvael patchiness? with a slider"): on every gravel and earth road of a page with
// the richer look, worked out in the ground's own program from the place alone (a smooth value noise of a few hashes, no
// picture: the detail sheet's coarse octave is in blocks of four texels and drew squares at metres' size). Darker packed
// patches still damp from the night (a faint sheen, no water standing), pale sandy stretches with hardly a stone, drifts
// of loose stones off the wheel tracks and a berm of them along the edges, holes filled with fines (darker, smooth, a
// paler rim of what the wheels threw out), and a mottle a hand wide. (A washboard was tried: its ripples need the way
// along the road, and the road picture's slope gives it only texel by texel, so the ripples broke at every texel.) The
// look's `gpatch` (GRAVEL CHARACTER, 1 in the towns, 0 at the tracks, whose gravel has its own damp picture); nothing
// past 150 m, the holes only near. No picture, piece or program more.
const GRAVEL_GLSL = `
float grH(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float grN(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(grH(i), grH(i + vec2(1.0, 0.0)), u.x), mix(grH(i + vec2(0.0, 1.0)), grH(i + vec2(1.0, 1.0)), u.x), u.y);
}
void gravelLife(vec2 w, float dist, float rut, float edge, float amt, float lit, inout vec3 gravel, inout vec3 earth) {
  if (amt <= 0.0) return;
  float near = 1.0 - smoothstep(18.0, 45.0, dist);
  // broad patches (some 8 m), stretches (4 m), drifts (2 m), a mottle (0.4 m)
  float pB = 0.65 * grN(w * 0.12) + 0.35 * grN(w * 0.31 + 17.3);
  float pS = grN(w * 0.23 + 41.7);
  float pD = 0.6 * grN(w * 0.47 + 7.1) + 0.4 * grN(w * 1.3 + 3.3);
  float mot = grN(w * 2.6 + 11.9) - 0.5;
  // packed and damp: darker, browner, smooth (the stones pressed in), most on the wheel tracks
  float pack = min(1.0, smoothstep(0.5, 0.72, pB + 0.12 * rut) * amt);
  // sandy: pale and yellow, fine, where it is not packed and away from the tracks
  float sandy = min(1.0, smoothstep(0.58, 0.78, pS) * (1.0 - pack) * (1.0 - 0.6 * rut) * amt);
  // loose stones: drifts between and outside the tracks, and the berm along the edges
  float drift = min(1.0, clamp(smoothstep(0.55, 0.75, pD) * (1.0 - rut) + edge * smoothstep(0.3, 0.55, pD), 0.0, 1.0) * (1.0 - sandy) * amt);
  // (lit: the stones' own light and shade from the gravel picture, 1 where none; the patches change the gravel's colour by
  // multiplying it, so its stones stay, more of them in a drift, fewer on a packed or a sandy stretch)
  float st = clamp(lit, 0.5, 1.6);
  gravel *= 1.0 + 0.18 * mot * min(amt, 1.5) * (0.4 + 0.6 * near);
  gravel *= mix(1.0, 1.0 + 1.1 * (st - 1.0), drift) * mix(vec3(1.0), vec3(1.08, 1.1, 1.2), drift);
  gravel = mix(gravel, gravel / mix(1.0, st, 0.7) * vec3(1.3, 1.26, 1.22), 0.7 * sandy);
  gravel = mix(gravel, gravel / mix(1.0, st, 0.5) * vec3(0.64, 0.58, 0.54), 0.75 * pack);
  earth = mix(earth, earth * 0.72, 0.6 * pack);
  earth = mix(earth, earth * 1.25 + vec3(0.02, 0.015, 0.0), 0.45 * sandy);
  gGrDamp = 0.9 * pack;
  if (near <= 0.0) return;
  // holes filled with fines: about one in five cells of 3 m, round but uneven, a shade darker and smooth inside, a paler rim
  vec2 c = w / 3.0, ci = floor(c);
  float h = grH(ci + 0.5);
  if (h < 0.18 + 0.2 * rut) {
    vec2 o = vec2(grH(ci + 3.1), grH(ci + 7.7)) * 0.6 + 0.2;
    float r = mix(0.1, 0.2, grH(ci + 9.3)) * (0.7 + 0.6 * grN(w * 2.3 + 5.0));
    float d = length((fract(c) - o) * vec2(1.0, mix(0.75, 1.3, grH(ci + 5.5)))) / r;
    float a = min(1.0, near * amt);
    float hole = (1.0 - smoothstep(0.45, 1.0, d)) * a;
    float rim = smoothstep(0.8, 1.05, d) * (1.0 - smoothstep(1.05, 1.6, d)) * a;
    gravel = mix(gravel, gravel / mix(1.0, st, 0.8) * vec3(0.68, 0.62, 0.58), 0.65 * hole);
    gravel = mix(gravel, gravel * vec3(1.2, 1.18, 1.2), 0.5 * rim);
    earth = mix(earth, earth * 0.7, 0.6 * hole);
    gGrDamp = max(gGrDamp, 1.1 * hole);
  }
}`;
// The streets after rain (the look's `rain`, 0 dry; Martin, 25 Dec 2026, of five themes for Riga: "Let's try all?", the fourth "wet
// cobbles and tram rails mirroring the shop signs under a clearing pink sky"): in Riga, whose circuit has no damp picture, these few
// lines stand in the ground's program where that picture's are, so it reads one picture less than before and is shorter. The damp is
// the broad noise's: the road dark and glossy, drier islands in it, water standing where the noise is highest, on a stone's top as on
// tarmac (right beside the car dark water and not a mirror: a lime's green in it read as moss on the setts); the lawns a shade darker. Pavements and the trams' track have their own lines for it (wetTop: src/world/tln/pave.js, src/world/hel/rails.js)
export const RAIN = RICH && RIGA;
// (what gets darker by its material's colour alone, no line in a program: a phone's pavements; `k` under 0 brighter, a rail's steel)
const rainDarks = [];
let driedHere = 0;                          // (how dry it is round the camera: `dryPut`)
const darkBy = ([m, k, c]) => m.color.copy(c).multiplyScalar(1 - k * Math.min(1, DAMP.rain.value) * (1 - 0.6 * driedHere));
export function rainDark(m, k = 0.4) { if (RAIN) { const d = [m, k, m.color.clone()]; rainDarks.push(d); darkBy(d); } return m; }
export function rainPut(v) { DAMP.rain.value = Math.min(1.5, Math.max(0, v)); rainDarks.forEach(darkBy); }
// where it has dried a little, once a frame by the camera's place (src/world/riga/dry.js; Martin, 27 Dec 2026)
export function dryPut(x, z) {
  if (!dried.put) return;
  const k = dried.put(x, z);
  if (Math.abs(k - driedHere) > 0.01 || (k !== driedHere && (k === 0 || k === 1))) { driedHere = k; if (DAMP.rain.value > 0) rainDarks.forEach(darkBy); }
}
const RAIN_GLSL = `
            if (uRain > 0.0) {
              float rK = min(1.0, uRain), rH = max(paved, loose), rN = wetHollow(vWxz);
              // (how high a stone's top, or a grain of the tarmac, stands)
              float rTop = RAIN_TOP;
              // where the water runs together besides: along the kerb and the foot of a wall
              float rEd = paved * max(1.0 - smoothstep(0.62, 0.97, rdS.r), 1.0 - smoothstep(0.25, 1.3, mk.g * ${FOOT_M.toFixed(1)}));
              // how much of it has dried, and where the cars run on a lap (the floor's mask has the way to its worn line: src/world/riga/dry.js)
              float rD = dryHere(vWxz), rLn = 0.0, rOff = 1.0;
              if (rD > 0.0 && rH > 0.0 && uWoodRect.z > 0.0) {
                vec2 rUv = (vWxz - uWoodRect.xy) * uWoodRect.z;
                if (all(greaterThan(rUv, vec2(0.0))) && all(lessThan(rUv, vec2(1.0)))) {
                  float rM = 16.0 * textureLod(uWood, rUv, 0.0).a;
                  rOff = lapOff(rM, rN); rLn = rD * (1.0 - rOff);
                  gLap = rD * (1.0 - gHard) * (1.0 - smoothstep(${LAP_M[0].toFixed(1)}, ${LAP_M[1].toFixed(1)}, rM));      // (the lap's own road, below)
                }
              }
              gDried = 1.0 - dampAt(rD, rN + 0.1 * rEd, rLn) * (1.0 - gLap);
              float rW = rK * rH * mix(0.62, 1.0, smoothstep(0.22, 0.46, rN + 0.2 * rEd)) * (1.0 - gDried) * (1.0 - 0.9 * gHard);
              gPool = rW * paved * wetPool(rN + 0.13 * rEd + 0.06 * (uRain - 1.0) - poolLess(rD, rLn), rTop, 0.012 + 0.06 * stone);
              gDampC = 0.4 * rW;
              gFilm = mix(gFilm, paved * (1.0 - 0.25 * stone) * mix(1.0, rTop, 0.7 * stone), rW);
              // (wet stone is darker and its colour fuller)
              float rL = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
              diffuseColor.rgb = max(mix(vec3(rL), diffuseColor.rgb, 1.0 + 0.35 * rW), 0.0) * (1.0 - 0.56 * rW) * (1.0 - 0.45 * gPool) * (1.0 - 0.14 * rK * green * (1.0 - rH));
              // (a lap that has dried, as Rapla's KART: damp patches off its line, pools in them, its film broken by the stones: src/world/wetground.js)
              float lDamp = 0.0, lPool = 0.0, lEdge = 1.0;
              if (gLap > 0.0) {
                float lWet = rK * lapWet(vWxz, rOff, rN, max(length(gDx), length(gDy)));
                lDamp = gLap * paved * lapDamp(lWet, rN) * (0.75 + 0.5 * dB); lPool = gLap * paved * lapPool(lWet, rN, grain - 0.75); lEdge = smoothstep(0.02, 0.3, 2.0 * lWet);
                gPool = max(gPool, lPool); gDampC = max(gDampC, lDamp);
                gFilm *= mix(1.0, 3.3 * mix(0.1, 1.0, lEdge), gLap);
                diffuseColor.rgb *= (1.0 - 0.5 * lDamp) * (1.0 - 0.6 * lPool);
              }
              float rLeaf = 0.0;
              if (G_FINE && rH > 0.5 && dist < 46.0) {
                vec4 lf = wetLeaves(vWxz, (wetDrift(vWxz, rN) + 0.16 * rEd + 0.3 * (1.0 - smoothstep(0.4, 5.0, mk.a * ${FOOT_M.toFixed(1)}))) * (1.0 - 0.5 * rD - 0.49 * rLn), max(length(gDx), length(gDy)));
                rLeaf = lf.a * (1.0 - smoothstep(26.0, 46.0, dist)) * (1.0 - gHard);      // (the cars sweep them off the rallycross's bed)
                diffuseColor.rgb = mix(diffuseColor.rgb, lf.rgb, 0.92 * rLeaf);
                gPool *= 1.0 - rLeaf; gFilm *= 1.0 - 0.75 * rLeaf;
              }
              gWet = mix(gWet, 1.5 * (1.0 - 0.65 * stone) * mix(1.0, rTop, 0.7 * stone), rW) * (1.0 - gPool);
              gTar *= 1.0 + 0.5 * rW;
              if (gLap > 0.0) { float lOn = mix(0.85, 1.0, lEdge); gWet *= mix(1.0, 0.3 * lOn, gLap); gWet = mix(gWet, lOn * (1.0 - gPool), lDamp); gTar *= mix(1.0, 0.6 * lOn * (1.0 + 1.6 * lDamp), gLap); }
              // how much of a mirror this pixel is, for the frame's alpha (src/wetmirror.js)
              gMirK = max(gPool, max(rW * paved * mix(0.42, 0.10 + 0.62 * rTop, stone), 0.3 * lDamp * rTop)) * (1.0 - 0.6 * rLeaf);
            }`;
export const WAKE_N = 20;
export const DAMP = { rain: { value: 0 }, tex: { value: null }, rect: { value: new THREE.Vector4(0, 0, 0, 0) }, env: { value: null }, gain: { value: 1 }, soft: { value: 1 }, film: { value: RICH_TOWN ? 0 : 0.3 }, dew: { value: RICH_TOWN ? 0 : 0.5 }, rough: { value: 0 }, patch: { value: 0 }, line: { value: 1 }, pud: { value: 1 }, grav: { value: 0.8 }, gpat: { value: RICH_TOWN ? 1 : 0 }, pudn: { value: 1 }, dewn: { value: 1 }, lgloss: { value: 1 }, dryk: { value: 1 }, asp: { value: 1 }, wake: { value: new Float32Array(WAKE_N * 4) }, wbox: { value: new THREE.Vector4(1, 1, -1, -1) } };
// (how many of the grass's puddles and of the dew's wet patches there are, apart from how strongly they mirror: the
// look's `pudamt` and `dewamt`, 1 as made, 0 none; Martin, 14 Dec 2026: "damp grass. i like the intensity but possibility
// to add a slider for the amount of the puddles on grass? to reduce it perhaps a bit")

// Does this browser turn a picture over when asked to while unpacking it (createImageBitmap with
// imageOrientation 'flipY')? Old Safari takes the option and ignores it, and the ground would lie upside down.
let flipOk = null;
function bitmapsFlip() {
  if (flipOk) return flipOk;
  flipOk = (async () => {
    try {
      if (typeof createImageBitmap !== 'function') return false;
      const cv = document.createElement('canvas'); cv.width = 1; cv.height = 2;
      const c = cv.getContext('2d'); c.fillStyle = '#f00'; c.fillRect(0, 0, 1, 1); c.fillStyle = '#00f'; c.fillRect(0, 1, 1, 1);
      const blob = await new Promise((res) => cv.toBlob(res, 'image/png'));
      const bmp = await createImageBitmap(blob, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      const out = document.createElement('canvas'); out.width = 1; out.height = 2;
      const o = out.getContext('2d', { willReadFrequently: true }); o.drawImage(bmp, 0, 0);
      const px = o.getImageData(0, 0, 1, 2).data;
      bmp.close && bmp.close();
      return px[2] > 200 && px[0] < 50 && px[4] > 200 && px[6] < 50;      // blue on top now, red below
    } catch { return false; }
  })();
  return flipOk;
}

// The wakes' shape (WAKE_N at the top): along each wheel's way a trough where the tyre pushed the water aside, which
// closes over about a second, and on each side of it a low ridge running out slowly with a few fine ripples behind
// it, gone in about two. gWk is how much of the water is parted (its mirror gone, the wet ground under it shown),
// gWkN the tilt of its surface (the mirror read bent by it), gWkN.z the fresh ridges' froth. Only in water, only
// inside the box round the car's last wheel places: nothing anywhere else.
const WAKE_GLSL = `
void wakeAt(vec2 p) {
  for (int i = 1; i < ${WAKE_N}; i++) {
    vec4 b = uWake[i];
    if (b.w < 0.5) continue;
    vec4 a = uWake[i - 1];
    vec2 ab = b.xy - a.xy, ap = p - a.xy;
    float h = clamp(dot(ap, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    vec2 q = ap - ab * h;
    float d = length(q), age = mix(a.z, b.z, h);
    if (d > 1.1 || age > 2.0) continue;
    float wide = 0.09 + 0.1 * age;
    gWk = max(gWk, (1.0 - smoothstep(wide * 0.45, wide, d)) * (1.0 - smoothstep(0.1, 1.1, age)));
    float r = wide + 0.06 + 0.32 * age, sw = 0.035 + 0.07 * age, x = (d - r) / sw;
    float fade = exp(-1.8 * age) * smoothstep(2.0, 1.4, age);
    // (the ridge's slope, and the ripples between it and the trough, as a tilt away from the wheel's line)
    float slope = -2.0 * x * exp(-x * x) / sw * 0.02 * fade;
    float inner = smoothstep(wide * 0.6, wide, d) * (1.0 - smoothstep(r - sw, r, d));
    slope += cos(d * 52.0 - age * 13.0) * inner * 0.09 * fade;
    gWkN.xy += (d > 1e-4 ? q / d : vec2(0.0)) * slope;
    gWkN.z = max(gWkN.z, exp(-x * x) * (1.0 - smoothstep(0.0, 0.5, age)));
  }
  gWkN.xy = clamp(gWkN.xy, -0.35, 0.35);
}`;

// The detail sheet's values kept on the page (256 x 256, 0.5 to 1), so the page can ask what the ground's program reads
// from it: the splashes ask where the dew's wet patches lie (`detailAt`, as the program's read: wrapped, the canvas's
// top row at the texture's top, between the four nearest texels)
export const NOISE = { value: null };      // (the sheet itself, for the wet mirror's pass)
// (the tarmac's thin mirror on the paving beside it too: stone3d.js)
if (RICH && !RAIN) paveFilm({ uPvEnv: DAMP.env, uPvWas: ENV_FADE.prev, uPvFade: ENV_FADE.k, uPvGain: DAMP.gain, uPvFilm: DAMP.film, uPvPatch: DAMP.patch, uPvFine: FINE, uPvNoise: NOISE });
const DETAIL = new Float32Array(256 * 256);
export function detailAt(u, v) {
  const n = 256, x = u * n - 0.5, y = (1 - v) * n - 0.5, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
  const X0 = ((x0 % n) + n) % n, X1 = (X0 + 1) % n, Y0 = ((y0 % n) + n) % n, Y1 = (Y0 + 1) % n;
  const a = DETAIL[Y0 * n + X0], b = DETAIL[Y0 * n + X1], c = DETAIL[Y1 * n + X0], d = DETAIL[Y1 * n + X1];
  return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy;
}
export function makeDetailTexture() {
  // tiling grain that hides the blur of the aerial photo up close
  const n = 256;
  const cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const ctx = cv.getContext('2d');
  const img = ctx.createImageData(n, n);
  let seed = 1234567;
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
  const base = new Float32Array(n * n);
  for (let i = 0; i < n * n; i++) base[i] = rnd();
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      // two octaves, wrapped
      const a = base[y * n + x];
      const b = (base[(y >> 2) * n + (x >> 2)] + base[(((y >> 2) + 1) % n) * n + (x >> 2)]) / 2;
      const v = Math.round(255 * (0.62 + 0.26 * a + 0.24 * (b - 0.5)));
      DETAIL[y * n + x] = Math.min(255, v) / 255;
      const i = (y * n + x) * 4;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = Math.min(255, v);
      img.data[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}

// One small tile of gravel shared by every gravel and dirt road (Martin, 20 Nov: "a bit beige'ish, small rocks
// and stones, very little"), 2.4 m a side, built once as data: no canvas, about 350 KB on the graphics card
// with its mipmaps, on phones too. R fine grain, G a few stones lying everywhere, B more stones, for the loose
// strips (the middle and edges of a one-car road, away from the wheel tracks). 128 is neither lighter nor darker.
export const GRAVEL_TILE = 2.4;
let gravelTex = null, gravelPx = null;
function gravelTexture() {
  if (gravelTex) return gravelTex;
  const n = 256;
  const px = new Uint8Array(n * n * 4);
  let seed = 7654321;
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
  // fine grain: white noise over two softer octaves, all wrapping
  const oct = (c) => {
    const m = n / c, v = new Float32Array(c * c);
    for (let i = 0; i < c * c; i++) v[i] = rnd();
    return (x, y) => {
      const fx = x / m, fy = y / m, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = fx - x0, ty = fy - y0;
      const g = (i, j) => v[((j + c) % c) * c + ((i + c) % c)];
      const a = g(x0, y0) + (g(x0 + 1, y0) - g(x0, y0)) * tx, b = g(x0, y0 + 1) + (g(x0 + 1, y0 + 1) - g(x0, y0 + 1)) * tx;
      return a + (b - a) * ty;
    };
  };
  const o1 = oct(64), o2 = oct(16);
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const i = (y * n + x) * 4;
      px[i] = Math.max(0, Math.min(255, Math.round(255 * (0.5 + 0.28 * (rnd() - 0.5) + 0.3 * (o1(x, y) - 0.5) + 0.25 * (o2(x, y) - 0.5)))));
      px[i + 1] = px[i + 2] = 128;
      px[i + 3] = 255;
    }
  }
  // stones, 1 to 3.5 cm across: mostly pale limestone, some darker; lit from the top left with a shadow below right
  const stones = (ch, count) => {
    for (let k = 0; k < count; k++) {
      const cx = rnd() * n, cy = rnd() * n, r = 0.9 + Math.pow(rnd(), 2.2) * 2.6, ang = rnd() * Math.PI;
      const el = 0.65 + rnd() * 0.35, ca = Math.cos(ang), sa = Math.sin(ang);
      const tone = rnd() < 0.75 ? 175 + rnd() * 70 : 70 + rnd() * 40;
      const R = Math.ceil(r + 2);
      for (let dy = -R; dy <= R; dy++) {
        for (let dx = -R; dx <= R; dx++) {
          const x = (Math.floor(cx) + dx + n) % n, y = (Math.floor(cy) + dy + n) % n;
          const ux = Math.floor(cx) + dx + 0.5 - cx, uy = Math.floor(cy) + dy + 0.5 - cy;
          const p = (ux * ca + uy * sa) / r, q = (-ux * sa + uy * ca) / (r * el);
          const d = Math.hypot(p, q);
          const i = (y * n + x) * 4 + ch;
          if (d < 1) {
            const lit = 1 + 0.25 * (-ux - uy) / (r * 1.4);          // rounded: lighter towards the light
            px[i] = Math.max(0, Math.min(255, Math.round(tone * lit * (1 - 0.15 * d * d))));
          } else {
            // shadow, offset down and right
            const sx = ux - 0.9, sy = uy - 0.9;
            const ds = Math.hypot((sx * ca + sy * sa) / r, (-sx * sa + sy * ca) / (r * el));
            if (ds < 1.05 && px[i] === 128) px[i] = 92;
          }
        }
      }
    }
  };
  stones(1, 140);
  stones(2, 420);
  // (and in the alpha bare earth seen close, on the page that reads it: earthrelief.js, FIN_EARTH below)
  if (FIN_EARTH && !TAPA) { const e = earthRelief(n, [SUN.x, SUN.z]); for (let i = 0; i < e.length; i++) px[i * 4 + 3] = e[i]; }
  gravelPx = px;
  // (with tarmac's stones and its wear on top of it, GRIT above: one pile of three, so one picture to the program)
  const t = GRIT ? new THREE.DataArrayTexture(pile(px, n, GRIT_PX), GRIT_PX, GRIT_PX, LAYERS) : new THREE.DataTexture(px, n, n, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.anisotropy = GRIT ? GRIT_ANISO : 4;
  t.needsUpdate = true;
  if (LEAF_EDGE) LEAF_PILE.value = t;
  return (gravelTex = GRIT ? cardOnlyData(t) : t);
}

// (the pile itself, for a program beside the ground's that wants the tarmac's own stones and wear: src/world/wear/look.js, src/cars/carlights.js; STONES: whether there is one)
export const STONES = GRIT, gravelPile = () => (GRIT ? gravelTexture() : null);

// the gravel (n px) drawn to the pile's size as the card would between its dots, then the stones and the wear
const LAYERS = LEAF_EDGE ? 4 : 3;      // (and the leaves the trees' shade ends in: leafedge.js)
function pile(px, n, N) {
  const out = new Uint8Array(N * N * 4 * LAYERS), k = n / N, L = N * N * 4;
  if (n === N) out.set(px);
  else for (let y = 0; y < N; y++) {
    const fy = (y + 0.5) * k - 0.5 + n, y0 = Math.floor(fy), b = fy - y0, r0 = (y0 % n) * n, r1 = ((y0 + 1) % n) * n;
    for (let x = 0; x < N; x++) {
      const fx = (x + 0.5) * k - 0.5 + n, x0 = Math.floor(fx), a = fx - x0, i = x0 % n, j = (x0 + 1) % n, o = (y * N + x) * 4;
      for (let c = 0; c < 4; c++) out[o + c] = (px[(r0 + i) * 4 + c] * (1 - a) + px[(r0 + j) * 4 + c] * a) * (1 - b) + (px[(r1 + i) * 4 + c] * (1 - a) + px[(r1 + j) * 4 + c] * a) * b + 0.5;
    }
  }
  out.set(stones(N), L);
  out.set(wear(N), 2 * L);
  if (LEAF_EDGE) out.set(leafSheet(N), LEAF_LAYER * L);
  return out;
}

// The same gravel as a plain picture, for a gravel surface the ground's program does not draw (Rapla's SUPERMOTO bridge;
// Martin, 18 Dec 2026: "make the rapla bridge gravel look like any other gravel right aside it"): the ground's colour of
// it worked out once per texel from the tile above, as its program does near the camera with no wheel tracks (the beige
// stone, the fine grain, the stones' light and shade), and 12 % of the air photo's shade under loose stone (`under`, the
// ground keeps that much of the photo). 2.4 m a side as the ground's, 256 px, about 350 KB on the card; sRGB.
let gravelPic = null;
export function gravelPicture(under = [0.38, 0.38, 0.29]) {
  if (gravelPic) return gravelPic;
  gravelTexture();
  const src = gravelPx, n = 256, px = new Uint8Array(n * n * 4);
  const srgb = (v) => Math.round(255 * Math.min(1, v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055));
  // (the ground's second, turned read of the tile is another texel of the same tile: grain and stones from both)
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const i = (y * n + x) * 4, x2 = (Math.round(x * 0.8 - y * 0.6) + 97 * n) % n, y2 = (Math.round(x * 0.6 + y * 0.8) + 61 * n) % n, j = (y2 * n + x2) * 4;
      const grain = (src[i] * 0.55 + src[j] * 0.45) / 255;
      const lit = (1 + (src[i + 1] / 128 - 1) * 0.9) * (1 + (src[j + 2] / 128 - 1) * 0.75);
      const g = (0.72 + 0.56 * grain) * lit;
      px[i] = srgb(0.88 * 0.37 * g + 0.12 * under[0]);
      px[i + 1] = srgb(0.88 * 0.32 * g + 0.12 * under[1]);
      px[i + 2] = srgb(0.88 * 0.155 * g + 0.12 * under[2]);
      px[i + 3] = 255;
    }
  }
  const t = new THREE.DataTexture(px, n, n, THREE.RGBAFormat);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.anisotropy = 4;
  t.colorSpace = THREE.SRGBColorSpace;
  t.needsUpdate = true;
  return (gravelPic = t);
}

// mask: per-sector textures with their sector origin: tex (R paved yards and drives found in the aerial photo,
// G openness near walls), and the painted roads of roadtex.js (cover, tone)
function groundMaterial(map, detail, overview, mask, top = null) {
  // overview: sample the map by world position inside the scenery rectangle instead of by uv
  const mat = new THREE.MeshLambertMaterial({ map });
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uDetail = { value: detail };
    shader.uniforms.uMask = { value: mask ? mask.tex : null };
    shader.uniforms.uRoad = { value: mask ? mask.cover : null };
    shader.uniforms.uTone = { value: mask ? mask.tone : null };
    shader.uniforms.uKerb = { value: mask ? mask.kerb : 0.2 };
    shader.uniforms.uSec = { value: mask ? new THREE.Vector3(mask.x0, mask.z0, mask.size) : new THREE.Vector3() };
    shader.uniforms.uPixel = PIXEL;
    shader.uniforms.uSunDir = { value: SUN };
    if (NORTH && mask) { shader.uniforms.uShineMid = SHINE.mid; shader.uniforms.uShineRim = SHINE.rim; }
    if (RICH && mask) { shader.uniforms.uGloss = SHEEN.gloss; shader.uniforms.uStreak = SHEEN.streak; if (RAIN) { shader.uniforms.uRain = DAMP.rain; shader.uniforms.uWetA = WETA; shader.uniforms.uLeaves = LEAVES; shader.uniforms.uDry = DRY; } else { shader.uniforms.uDamp = DAMP.tex; shader.uniforms.uDampRect = DAMP.rect; } shader.uniforms.uPoolEnv = DAMP.env; shader.uniforms.uPoolPrev = ENV_FADE.prev; shader.uniforms.uPoolFade = ENV_FADE.k; shader.uniforms.uPoolGain = DAMP.gain; shader.uniforms.uPoolSoft = DAMP.soft; shader.uniforms.uFilm = DAMP.film; shader.uniforms.uPave = PAVE_FILM; shader.uniforms.uPatch = DAMP.patch; shader.uniforms.uDew = DAMP.dew; shader.uniforms.uRough = DAMP.rough; shader.uniforms.uLine = DAMP.line; shader.uniforms.uPud = DAMP.pud; shader.uniforms.uGrav = DAMP.grav; shader.uniforms.uGrPat = DAMP.gpat; shader.uniforms.uPudN = DAMP.pudn; shader.uniforms.uDewN = DAMP.dewn; shader.uniforms.uLineGloss = DAMP.lgloss; shader.uniforms.uDryK = DAMP.dryk; shader.uniforms.uDampAsp = DAMP.asp; shader.uniforms.uWake = DAMP.wake; shader.uniforms.uWakeBox = DAMP.wbox; shader.uniforms.uWood = WOOD.tex; shader.uniforms.uWoodFloor = WOOD.floor; shader.uniforms.uWoodMean = WOOD.mean; shader.uniforms.uWoodRect = WOOD.rect; shader.uniforms.uWoodOpen = WOOD.open; shader.uniforms.uMeadow = WOOD.meadow; shader.uniforms.uMeadowMean = WOOD.mmean; shader.uniforms.uField = WOOD.field; shader.uniforms.uDrive = WOOD.drive; shader.uniforms.uDriveRect = WOOD.drect; shader.uniforms.uGreenAt = GREEN.at; shader.uniforms.uGreenAmt = GREEN.amt; shader.uniforms.uGreenVary = GREEN.vary; shader.uniforms.uShore = SHORE; if (FEET_ON) shader.uniforms.uFeet = FEET; shader.uniforms.uDapple = DAPPLE.on; shader.uniforms.uCloudSh = DAPPLE.sh; if (TREE_PIC) treeShadeUniforms(shader); }
    if (RICH && mask) shader.uniforms.uFine = FINE;
    if (LEAN_PIC && mask) treeShadeUniforms(shader);
    if (LOWLIGHT && mask) shader.uniforms.uLowC = LOW_CORNER;
    if (LEAN_DAMP && mask) { shader.uniforms.uDamp = DAMP.tex; shader.uniforms.uDampRect = DAMP.rect; shader.uniforms.uDampAsp = DAMP.asp; shader.uniforms.uGrav = DAMP.grav; shader.uniforms.uPud = DAMP.pud; shader.uniforms.uPoolEnv = DAMP.env; shader.uniforms.uPoolGain = DAMP.gain; }
    if (SETT_3D && mask) shader.uniforms.uStone = STONE;
    if (SETTS && mask) shader.uniforms.uDips = DIPS;
    if (HML) shader.uniforms.uRxF = RX_FRONT;
    shader.uniforms.uGravel = { value: mask ? gravelTexture() : null };
    if (TAR && mask) shader.uniforms.uTar = tarTexture();
    shader.uniforms.uTop = { value: top || map };            // the photo of the tile's span tops (decks.js), if any
    mat.userData.top = shader.uniforms.uTop;                 // (a tile that waits for its photo wears the far one, which may be changed for a sharper: farPhoto below)
    if (mask) shader.defines = { ...(shader.defines || {}), USE_MASK: '', DOF_GROUND: '', ...(RICH ? { RICH_SHEEN: '', ...(POOL_NO_LAMPS ? { POOL_NO_LAMPS: '' } : {}), ...(GRIT ? { GRIT: '' } : {}), ...(LEAF_EDGE && TREE_PIC ? { LEAF_GROUND: '' } : {}), ...(EDGES ? { EDGE_BLEND: '' } : {}), ...(EDGE_CALM ? { EDGE_CALM } : {}), ...(DRY_CAP ? { DRY_CAP: '' } : {}), ...(FIN_STREET ? { FIN_STREET: '' } : {}), ...(FIN_STREET || BORN_NEW ? { ONE_TARMAC: '' } : {}), ...(PHOTO_CALM ? { PHOTO_CALM: '' } : {}), ...(FIN_SWARD ? { FIN_SWARD: TOUCH ? 1 : 3 } : {}), ...(FIN_EARTH ? { FIN_EARTH: '' } : {}), ...(TLN_STONE ? { TLN_STONE: '' } : {}), ...(TOOME_FLOOR ? { TOOME_FLOOR: '' } : {}), ...(FEET_ON ? { FEET: '' } : {}), ...(TREE_PIC ? { TREE_PIC: '', ...(MOVING_PIC ? { MOVING_PIC: '' } : {}) } : {}), ...(RAPLA ? {} : { DRIVE_PIC: '' }) } : LEAN_PIC ? { TREE_PIC: '', MOVING_PIC: '' } : {}) };
    shader.uniforms.uRect = { value: overview || new THREE.Vector4() };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uSec;\nvarying vec2 vWxz;\nvarying vec2 vSuv;\nvarying float vWy;' + (RICH && mask ? `\n${FINE_DECL}uniform vec4 uCloudSh[${CLOUD_SH_N}];\nvarying float vCloud;` : ''))
      // the place in the sector's road textures, worked out per vertex, so that phones with lower
      // precision in the fragment shader do not lose centimetres off a world position in thousands of metres
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWxz = position.xz;\nvSuv = (position.xz - uSec.xy) / max(uSec.z, 1.0);\nvWy = position.y;' + (RICH && mask ? `
        // (whether a cloud's shadow may fall near this corner, over 0 then: a little wide of it, so that no pixel between
        // corners 16 m apart is left out; most of the ground has none, and its pixels do not go over the clouds)
        // (in the light form the shade itself, G_FINE at the top: a cloud's shadow is soft and tens of metres wide)
        vCloud = 0.0;
        for (int i = 0; i < ${CLOUD_SH_N}; i++) {
          vec2 cd = position.xz - uCloudSh[i].xy;
          float cr = 1.11 * uCloudSh[i].z + (G_FINE ? 16.0 : 0.0), ck = 1.0 - dot(cd, cd) / (cr * cr);
          if (uCloudSh[i].w > 0.0) vCloud = max(vCloud, G_FINE ? ck : uCloudSh[i].w * smoothstep(0.0, 0.8, ck));
        }` : ''));
    // (every span's top comes with its u four tiles over, gSpan, so the banks' look under it stays off it; the top of a span over land comes with its u two tiles over more, src/world/decks.js: the photo there shows the
    // ground under it, tools/bake/under_decks.py, so the top is plain asphalt, laid below)
    const sample = overview && !mask
      ? `diffuseColor *= texture2D(map, vec2((vWxz.x - uRect.x) / uRect.z, 1.0 - (vWxz.y - uRect.y) / uRect.w));`
      : `vec2 gUv = vMapUv;
        gSpan = step(3.5, gUv.x);
        gUv.x -= 4.0 * gSpan;
        gDeck = step(1.5, gUv.x);
        gUv.x -= 2.0 * gDeck;
        // (the span tops' picture read on a span's top alone: one read of a sharp picture less for every other pixel)
        // (a tile that waits for its photo reads the far one by the world's place, uRect, with all the map's own lines on it)
        vec2 gPu = uRect.z > 0.0 ? vec2((vWxz.x - uRect.x) / uRect.z, 1.0 - (vWxz.y - uRect.y) / uRect.w) : gUv;
        vec4 gPh = texture2D(map, gPu);
        if (gDeck > 0.5) gPh = ${BORN_NEW ? 'vec4(0.3, 0.29, 0.28, 1.0)' : 'texture2D(uTop, gPu)'};
        diffuseColor *= gPh;`;
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + (HML ? RX_FRONT_GLSL : '') + (RIGA && SAND_FEEL && FIN_EARTH ? WAVES_GLSL : '') + KERBLESS_GLSL + FAR_DECL + (LOWLIGHT ? 'uniform float uLowC;\n' : '') + (LEAN_PIC && mask ? TREE_SHADE_DECL : '') + (LEAN_DAMP && mask ? 'uniform sampler2D uDamp;\nuniform vec4 uDampRect;\nuniform float uDampAsp, uGrav, uPud, uPoolGain;\nuniform samplerCube uPoolEnv;\nfloat lDamp = 0.0, lPool = 0.0;\n' : '') + '#ifdef TLN_STONE\nfloat gSett = 1.0; vec2 gSettN = vec2(0.0);\n#endif\nuniform sampler2D uDetail;\nuniform sampler2D uMask;\nuniform sampler2D uRoad;\nuniform sampler2D uTone;\n' + (GRIT ? 'uniform sampler2DArray uGravel;\nvec2 gLean = vec2(0.0);\nfloat gTop = 1.0, gEven = 0.0;' + (GLINT ? '\nvec2 gFoot = vec2(0.0), gTip = vec2(0.0);\nfloat gSize = 1.0, gBare = 0.0, gShine = 1.0;\n' + glintGLSL(GRIT_READ, TOUCH ? 0.65 : 1) : '') : 'uniform sampler2D uGravel;') + (TAR ? '\nuniform sampler2D uTar;' : '') + '\nuniform sampler2D uTop;\nuniform float uKerb;\nuniform vec3 uSec;\nuniform vec3 uSunDir;\nuniform vec4 uRect;\n' + (RICH && mask ? FINE_DECL + (GROUND_LIGHT ? '' : '#undef G_FINE\nbool gFine = true;\n#define G_FINE gFine\n') : '#define G_FINE true\n') + '\nvarying vec2 vWxz;\nvarying vec2 vSuv;\nvarying float vWy;\nfloat gWet = 0.0;\nfloat gDeck = 0.0;\nfloat gSpan = 0.0;\nfloat finLawn = 0.0, gSand = 0.0, gCalm = 0.0, gLitter = 0.0;\n#ifdef TOOME_FLOOR\nfloat tfW = 0.0, tfLeaf = 0.0, tfS = 0.0;\nvec3 tfN = vec3(0.0, 1.0, 0.0);\n#endif\n#ifdef RICH_SHEEN\nuniform float uGloss;\nuniform float uStreak;\n' + (NORTH ? 'uniform vec3 uShineMid, uShineRim;\n' : '') + (RAIN ? 'uniform float uRain;\nuniform vec2 uWetA;\nfloat gMirK = 0.0, gDried = 0.0, gLap = 0.0;\n' + wetGround('uDetail') : 'uniform sampler2D uDamp;\nuniform vec4 uDampRect;') + '\n#if defined(USE_ENVMAP) && defined(ENVMAP_TYPE_PMREM)\n#define uPoolEnv envMap\n#else\nuniform samplerCube uPoolEnv;\n#endif\nuniform samplerCube uPoolPrev;\nuniform float uPoolFade;\nuniform float uPoolGain;\nuniform float uPoolSoft;\nuniform float uFilm, uPave;\nuniform float uDew;\nuniform float uRough;\nuniform float uPatch;\nuniform float uLine;\nuniform float uPud;\nuniform float uGrav;\nuniform float uGrPat;\nfloat gGrDamp = 0.0;\n' + (TREE_PIC ? TREE_SHADE_DECL + LEAF_DECL : '') + GRAVEL_GLSL + (SETT_3D ? (SETTS ? SETT_HEAD + 'vec4 sTone = vec4(0.0);' + SETTS_GLSL : settGLSL(TLN_STONE)) + (COVER ? PAVER_LAID : '') : '') + (COVER ? PAVER_GLSL : '') + '\nuniform float uPudN;\nuniform float uDewN;\nuniform float uLineGloss;\nuniform float uDryK;\nuniform sampler2D uWood;\nuniform sampler2D uWoodFloor;\nuniform vec3 uWoodMean;\nuniform vec4 uWoodRect;\nuniform float uWoodOpen;\nuniform sampler2D uMeadow;\nuniform vec3 uMeadowMean;\nuniform float uField;\n#ifdef DRIVE_PIC\nuniform sampler2D uDrive;\nuniform vec4 uDriveRect;\n#endif\nuniform vec4 uGreenAt;\nuniform float uGreenAmt;\nuniform float uGreenVary;\nuniform float uShore;\n#ifdef FEET\nuniform float uFeet;\n#endif\nuniform vec4 uDapple;\nuniform vec4 uCloudSh[' + CLOUD_SH_N + '];\nvarying float vCloud;\n' + FIELD_GLSL + '\nuniform float uDampAsp;\nfloat gTar = 0.0;\nfloat gPool = 0.0;\nfloat gDampC = 0.0;\nfloat gPud = 0.0;\nfloat gFilm = 0.0;\nfloat gDew = 0.0;\nuniform vec4 uWake[' + WAKE_N + '];\nuniform vec4 uWakeBox;\nfloat gWk = 0.0;\nvec3 gWkN = vec3(0.0);\n' + (RAIN ? '' : WAKE_GLSL) + '\n#endif')
      .replace('#include <map_fragment>', `${sample}
        float dist = length(vViewPosition);
        vec2 gDx = dFdx(vWxz), gDy = dFdy(vWxz);
        heldStep(gDx, gDy, FOOT_STEP, FOOT_FLAT);          // (footstep.js: a phone's card that says a step far too long)
        gM = FAR_M * max(length(gDx), length(gDy));
        ${GROUND_LIGHT || !(RICH && mask) ? '' : `// (the light form past uFine metres, dot by dot over the last third of the way there: FINE at the top)
        gFine = dist < uFine * (1.0 - 0.34 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))));`}
        #ifdef USE_MASK
          // (each read once: the lawns under PHOTO_CALM and the park floor ask the same place of the same two)
          vec4 rd = texture2D(uRoad, vSuv), mk = texture2D(uMask, vSuv);
          ${BORN_NEW ? `// (Helsinki: a bridge's top is tarmac by itself. The square's pictures have what lies under it, or the water's
          // green, and the tops read as lawn: Martin, 24 Dec 2026, "some helsinki bridges seem to have grass on top")
          if (gDeck > 0.5) { rd = vec4(1.0, 0.0, 0.0, 1.0); mk = vec4(1.0, 1.0, 0.0, 1.0); }` : ''}
        #endif
        #ifdef PHOTO_CALM
          // (Finland: the 2026 photo's long shadows are dark blue on the lawns and yards between the houses: Martin, 22 Dec
          // 2026, "is it grass but due to some shadow it has been represented as dark blue?"; and the crowns of its trees
          // and hedges lay on the yards as black blots. The game's own sun and trees cast the shade there, so the ground
          // is told what it is from the photo's colours, lawn (more green in it than red and blue) or hard ground, a
          // shadow by what lies some 15 m round it (one read of a coarse level), and drawn towards that at a calm
          // brightness, a third of the photo's own look kept. Not round the circuit, whose grass and woods have their own.)
          vec2 lq = max(abs(vWxz - vec2(${CALM_BOX[0]}, ${CALM_BOX[1]})) - vec2(${CALM_BOX[2]}, ${CALM_BOX[3]}), 0.0);
          float offAt = smoothstep(20.0, 120.0, length(lq)) * (1.0 - gDeck);
          ${CALM_LAP ? 'float lapAt = 1.0 - gDeck - offAt;     // (by the lap, CALM_LAP at the top)' : ''}
          ${TAPA ? `offAt *= smoothstep(20.0, 120.0, length(max(abs(vWxz - vec2(${TAPA_BOX[0]}, ${TAPA_BOX[1]})) - vec2(${TAPA_BOX[2]}, ${TAPA_BOX[3]}), 0.0)));` : ''}
          if (offAt${CALM_LAP ? ' + lapAt' : ''} > 0.0) {
            vec3 pc = diffuseColor.rgb, pm = textureLod(map, gPu, uRect.z > 0.0 ? 0.0 : 4.6).rgb;
            const vec3 LF = vec3(0.2126, 0.7152, 0.0722);
            float pl = max(dot(pc, LF), 0.012), ml = max(dot(pm, LF), 0.012);
            ${HML ? '' : `// (Pärnu's parks, and Tartu's: where the map has grass, a dry or half shaded lawn that is only faintly green is lawn too)
            float so = 1.0 - smoothstep(0.2, 0.5, max(max(rd.r, rd.b), mk.r${COVER ? ' * (1.0 - smoothstep(0.055, 0.072, rd.g))' : ''}));`}
            float v0 = smoothstep(0.05${HML ? '' : ' - 0.085 * so'}, 0.25${HML ? '' : ' - 0.12 * so'}, (pc.g - 0.5 * (pc.r + pc.b)) / pl);
            float vm = max(smoothstep(-0.08, 0.03, (pm.g - 0.5 * (pm.r + pm.b)) / ml), 1.0 - smoothstep(0.05, 0.11, ml));
            float cold = smoothstep(-0.1, 0.15, (pc.b - pc.g) / pl) * (1.0 - smoothstep(0.1, 0.22, pl)) * (1.0 - v0);
            float gv = mix(v0, vm, cold);
            ${COVER ? `// (what the city's own map has as green is lawn, whatever the photo's colour: LAWN in roadtex.js)
            float kn = smoothstep(0.015, 0.04, rd.g) * so;
            gv = max(gv, kn);` : ''}
            float gl = mix(0.19 * pow(pl / 0.19, pl < 0.19 ? 0.3 : 0.5), 0.105 * pow(pl / 0.105, 0.35), gv);
            ${COVER ? 'gl = mix(gl, 0.118 * pow(pl / 0.118, 0.22), kn);' : ''}
            vec3 hue = clamp(mix(pc / pl, vec3(1.0), cold), 0.4, 1.7);
            vec3 calm = gl * mix(hue, mix(vec3(1.03, 1.0, 0.95), vec3(0.876, 1.09, 0.487), gv), ${COVER ? '0.65 + 0.2 * kn' : '0.65'});
            float off = offAt${PALE_CALM ? '' : ' * (1.0 - (1.0 - gv) * smoothstep(0.26, 0.42, pl))'};${PALE_CALM ? '' : '     // (pale sand and stone as they are: the beach)'}
            ${CALM_LAP ? `if (lapAt > 0.0) {
              // (a wood's floor: dark all round, and not as green as a meadow in the shade; its two noises are read there alone)
              float mg = (pm.g - 0.5 * (pm.r + pm.b)) / ml, wf = ${CALM_LAP === 'all' ? '(1.0 - smoothstep(0.12, 0.18, ml)) * (1.0 - smoothstep(0.3, 0.42, mg))' : RPL_PREVIEW ? '(1.0 - smoothstep(0.11, 0.155, ml)) * (1.0 - smoothstep(0.38, 0.46, mg))' : '0.0'};
              if (wf > 0.0) {
                float w1 = texture2D(uDetail, vWxz * 0.0042 + 0.13).r * 2.0 - 1.0, w2 = texture2D(uDetail, vWxz * 0.0011 + 0.37).r * 2.0 - 1.0;
                vec3 flo = mix(vec3(0.104, 0.074, 0.043), vec3(0.071, 0.091, 0.032), smoothstep(0.3, 0.66, 0.45 * w1 + 0.55 * w2)) * (0.8 + 0.4 * w1) * mix(1.0, clamp(pl / 0.07, 0.6, 1.5), 0.3);
                float la = wf * lapAt / (lapAt + offAt);
                calm = mix(calm, flo, la);
                gv *= 1.0 - la;
              }
              off += lapAt * ${CALM_LAP === 'all' ? 'max(wf, 1.0 - (1.0 - gv) * smoothstep(0.26, 0.42, pl))' : 'max(wf, smoothstep(-0.12, 0.12, (pc.b - pc.g) / pl) * (1.0 - smoothstep(0.075, 0.13, pl)))'};
            }` : ''}
            diffuseColor.rgb = mix(pc, calm, off);
            finLawn = gv * off;
            gCalm = off;
            ${!PRN_PREVIEW ? '' : `
            // (Pärnu's beach: the photo has the sand nearly white, and the lawn's blades were drawn over it. Pale ground along
            // the shore is sand: its own warm grey-gold at a lit brightness, broad drifts and wind's furrows over it, small
            // hollows of feet near the camera, darker and smooth where the photo has it wet; no blades, SAND_LINE at the top)
            float bz = vWxz.y - max(2990.0 + 0.13 * (vWxz.x - 1650.0), 3072.0 + 0.414 * (vWxz.x - 2100.0));
            gSand = smoothstep(0.24, 0.42, pl) * (1.0 - smoothstep(0.16, 0.27, (pc.g - 0.5 * (pc.r + pc.b)) / pl)) * (1.0 - smoothstep(95.0, 150.0, abs(bz))) * smoothstep(1500.0, 1600.0, vWxz.x) * (1.0 - gDeck);
            if (gSand > 0.0) {
              float d0 = length(vViewPosition), n1 = texture2D(uDetail, vWxz * 0.0037 + 0.2).r * 2.0 - 1.0, n2 = texture2D(uDetail, vWxz * 0.021 + 0.6).r * 2.0 - 1.0, n3 = texture2D(uDetail, vWxz * 0.19).r * 2.0 - 1.0;
              float fw = sin(vWxz.x * 11.0 + vWxz.y * 27.0 + 9.0 * n2 + 3.0 * n1) * (1.0 - smoothstep(7.0, 22.0, d0)) * smoothstep(0.35, 0.6, n1 + 0.25 * n2);
              float ft = (smoothstep(0.62, 0.8, n3) - 0.7 * smoothstep(0.4, 0.2, n3)) * (1.0 - smoothstep(12.0, 40.0, d0)) * (1.0 - smoothstep(0.45, 0.7, n1));
              vec3 sd = mix(vec3(0.5, 0.42, 0.262), vec3(0.6, 0.525, 0.35), n1) * (0.86 + 0.2 * n2) * (1.0 + 0.1 * fw + 0.12 * ft) * mix(0.72, 1.04, smoothstep(0.28, 0.75, pl));
              diffuseColor.rgb = mix(diffuseColor.rgb, sd, 0.88 * gSand);
              finLawn *= 1.0 - gSand;
            }`}
          }
        #endif
        #ifdef TOOME_FLOOR
          {
            // (the park's floor, TOOME_FLOOR at the top)
            float tb = (1.0 - smoothstep(40.0, 110.0, length(max(abs(vWxz - vec2(${TOOME_BOX[0]}, ${TOOME_BOX[1]})) - vec2(${TOOME_BOX[2]}, ${TOOME_BOX[3]}), 0.0)))) * (1.0 - gDeck);
            // (a raised footway's top has a span's u too, gSpan; what is over or in water keeps the photo)
            tb *= 1.0 - smoothstep(0.2, 0.45, mk.b);
            vec2 tuv = (vWxz - uWoodRect.xy) * uWoodRect.z;
            if (tb > 0.0 && uWoodRect.z > 0.0 && tuv.x > 0.0 && tuv.x < 1.0 && tuv.y > 0.0 && tuv.y < 1.0) {
              const vec3 LT = vec3(0.2126, 0.7152, 0.0722);
              vec3 pc = diffuseColor.rgb;
              float pl = max(dot(pc, LT), 0.004);
              float n1 = texture2D(uDetail, vWxz * 0.0042 + 0.13).r * 2.0 - 1.0, n2 = texture2D(uDetail, vWxz * 0.0011 + 0.37).r * 2.0 - 1.0, n3 = n1;
              if (G_FINE) n3 = texture2D(uDetail, vWxz * 0.019 + 0.7).r * 2.0 - 1.0;
              tfN = inverseTransformDirection(normalize(vNormal), viewMatrix);
              tfS = smoothstep(0.1, 0.34, 1.0 - tfN.y);
              tfW = max(smoothstep(0.25, 0.75, texture2D(uWood, tuv).a + 0.3 * (n1 - 0.5)), smoothstep(0.35, 0.8, tfS)) * tb;    // (and any bank steep enough to draw a photo out)
              float gr = smoothstep(0.34, 0.58, 0.6 * n2 + 0.4 * n1) * (1.0 - 0.6 * tfS);
              tfLeaf = 1.0 - gr;
              vec3 bare = mix(vec3(0.118, 0.084, 0.044), vec3(0.17, 0.115, 0.042), smoothstep(0.35, 0.7, 0.5 * n1 + 0.5 * n3));
              vec3 flo = mix(bare, mix(vec3(0.086, 0.122, 0.034), vec3(0.122, 0.14, 0.044), n3), gr) * (0.8 + 0.4 * n1) * mix(1.0, clamp(pl / 0.05, 0.6, 1.4), 0.25);
              // beside the crowns: a shade lifted, green where there is green round about, else a neutral ground
              float gn = smoothstep(0.02, 0.2, (pc.g - 0.5 * (pc.r + pc.b)) / pl);
              vec3 lift = 0.115 * pow(pl / 0.115, 0.3) * mix(clamp(pc / pl, 0.5, 1.5), mix(vec3(1.05, 1.0, 0.86), vec3(0.88, 1.08, 0.48), gn), 0.75);
              diffuseColor.rgb = mix(mix(pc, lift, (1.0 - smoothstep(0.05, 0.14, pl)) * tb), flo, tfW);
            }
          }
        #endif
        // (the detail sheet's mean is 0.75: farFade at the top. Its broad size is tarmac's and gravel's too, below)
        float k = 1.0 - smoothstep(25.0, 90.0, dist);
        float dA = 0.75, dB = 0.75, dAk = farFade(0.27);
        // (neither is read well inside a road of tarmac: the stones of GRIT stand in their place, and a fifth of the photo at most shows through them)
        bool gIn = false;
        #if defined( USE_MASK ) && defined( GRIT )
          gIn = rd.r > 0.96${HML ? ' && rd.b < 0.1' : ''};${HML ? '          // (the rallycross\'s gravel over the drift loop: its front rolls by both)' : ''}
          #ifdef TOOME_FLOOR
            gIn = gIn && tfS <= 0.3;          // (a path up a bank there is trodden earth)
          #endif
        #endif
        if (dAk > 0.0 && !gIn) dA = mix(0.75, texture2D(uDetail, vWxz * 0.9).r, dAk);
        if (k > 0.0 && !gIn) dB = texture2D(uDetail, vWxz * 0.11).r;
        diffuseColor.rgb *= mix(1.0, (dA * 0.75 + dB * 0.55) * 1.02, k * 0.85);
        #ifdef USE_MASK
          vec2 suv = vSuv;
          #ifdef EDGE_BLEND
            vec3 g0 = diffuseColor.rgb;          // (the photo before any paving: the grass that reaches over the tarmac's edge)
          #endif
          ${COVER ? `// (no paving over what the city's map has as green: the 1 m grid's ran out beyond the pavements' edges)
          mk.r *= 1.0 - smoothstep(0.055, 0.072, rd.g) * (1.0 - smoothstep(0.05, 0.3, rd.r));` : ''}
          // The road texture blurred by a texel: up close it is magnified, and an edge drawn along it,
          // anti-aliased texel by texel, wavered from texel to texel. Four bilinear taps half a texel
          // apart make a smooth 3x3 tent filter, so the road edge and kerb line run straight.
          vec2 tx = 0.5 / vec2(textureSize(uRoad, 0));
          // (far off one read of the picture's next smaller copy is that filter: some 0.7 of a level is as wide as it)
          bool gFar = dist * FAR_M > 95.0;
          #ifdef EDGE_BLEND
            // (rB: the road picture some 2.4 m across, for the edges further down too. Where it is road alone or no road at all, no edge is
            // within reach of those four reads, and the one at the head says what they would: half and more of what a phone sees of the ground)
            float eK = (1.0 - smoothstep(55.0, 95.0, dist))${BORN_NEW ? ' * (1.0 - gDeck)' : ''}, eLod = max(0.0, log2(2.4 * float(textureSize(uRoad, 0).x) / max(uSec.z, 1.0)));
            vec4 rB = vec4(0.5);
            if (G_FINE && eK > 0.0) rB = textureLod(uRoad, suv, eLod);
            bool eFlat = rB.b < 0.004 && abs(rd.g - 0.5) > 0.4 && abs(rB.g - rd.g) < 0.004 && (rB.r < 0.004 || rB.r > 0.996);          // (the green's own edge, half way down, reads the same both ways too: the kerb's line)
          #endif
          // (Each read below says its own level, rLod, worked out here before the branches. Left to the card, a read whose place is worked out
          // inside a branch has no sure level at the branch's edge: on Martin's Mac the pixels along the edge of eFlat's patches, a staircase of
          // 2.5 m some way inside and outside every road, read the picture's smallest copy, thin dotted zigzags over the stones of Küüni, 26 Dec 2026)
          float rLod = 0.5 * log2(max(max(dot(gDx, gDx), dot(gDy, gDy)), 1e-12)) + log2(float(textureSize(uRoad, 0).x) / max(uSec.z, 1.0));
          vec4 rdS;
          if (gFar || (!G_FINE && dist > 25.0)) rdS = textureLod(uRoad, suv, rLod + 0.7);
          else if (!G_FINE) rdS = textureLod(uRoad, suv, 0.7);
          #ifdef EDGE_BLEND
          else if (eFlat) rdS = rd;
          #endif
          else rdS = 0.25 * (textureLod(uRoad, suv + tx, rLod) + textureLod(uRoad, suv + vec2(-tx.x, tx.y), rLod)
            + textureLod(uRoad, suv + vec2(tx.x, -tx.y), rLod) + textureLod(uRoad, suv - tx, rLod));
          ${BORN_NEW ? 'if (gDeck > 0.5) rdS = rd;' : ''}
          float road = smoothstep(0.4, 0.6, rdS.r);
          ${SHARP_EDGE ? `// (SHARP_EDGE at the top: seK how much of it, near the camera and not at a street's kerb, seN its crumbs, 0 to 1; the read rises over a metre
          // across the edge, so a tenth of it is 10 cm of ground; never narrower than the pixel, or the line would crawl)
          float seN = 0.5, seV = 0.0, seK = (1.0 - smoothstep(30.0, 60.0, dist)) * (1.0 - smoothstep(0.02, 0.12, rdS.g)) * (1.0 - gDeck);
          if (seK > 0.0 && rdS.r > 0.02 && rdS.r < 0.98) {
            seN = texture2D(uDetail, vWxz * 0.043 + 0.4).r * 2.0 - 1.0;
            seN = 0.62 * seN + 0.38 * mix(0.5, texture2D(uDetail, vWxz.yx * 0.17 + 0.13).r * 2.0 - 1.0, farFade(0.03));
            float sw = clamp(1.6 * gM, 0.03, 0.1);
            road = mix(road, smoothstep(0.5 - sw, 0.5 + sw, rdS.r + 0.3 * (seN - 0.5)), seK);
          }
          float seIn = 1.0 - smoothstep(0.5, 0.96, rdS.r);
          float seW = clamp(3.0 * gM, 0.05, 0.3);` : ''}
          // (a red under the road's own, 0.3: a course's tarmac that the map leaves to the photo, the Audru rallycross's
          // link road from its gravel back to the circuit, src/world/prn/rallycross.js; no field or wood litter there)
          float ownRoad = smoothstep(0.12, 0.2, rdS.r) * (1.0 - smoothstep(0.36, 0.42, rdS.r));
          // (a span top keeps its photo, Martin 29 Nov "bridge tops pics should be how they look": half the tarmac's
          // grain over it, enough to take the cars in the photo off it)
          #ifdef TOOME_FLOOR
            // (no tarmac up a bank: a yard's is the photo's grey roof edges, a footpath's is a trodden earth path there)
            float tfUp = tfW * smoothstep(0.3, 0.7, tfS);
            mk.r *= 1.0 - tfUp;
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.19, 0.135, 0.078) * (0.75 + 0.5 * dA), 0.75 * road * tfUp);
            road *= 1.0 - tfUp;
          #endif
          float paved = max(max(road, smoothstep(0.45, 0.65, mk.r)), 0.5 * gDeck);
          // (further away the texture's smaller copies blur a narrow road into the grass: a lower threshold keeps it whole)
          float lfar = smoothstep(40.0, 160.0, length(vViewPosition));
          ${HML ? `// (what the rallycross shares with the drift course's loop, a blue of 0.78 in the road's picture: gravel as far as the front
          // has come and the loop's tarmac past it, src/world/rxfront.js; rxR is what there is of gravel in that whole corner)
          float rxS = 1.0, rxR = 1.0, rxB = 0.0;
          {
            float rxD = length(vWxz - uRxF.xy);
            if (rxD < ${REACH.toFixed(1)}) {
              rxS = rxFront(vWxz, 14.0 * (dB - 0.75) + 3.0 * (dA - 0.75));
              rxB = 1.0 - smoothstep(0.86, 0.92, rd.b);
              rxR = vWxz.y < 84.0 ? rxS : 1.0;
              road *= 1.0 - rxS * rxB * smoothstep(0.55, 0.7, rd.b);
            }
          }
` : ''}          float loose = smoothstep(0.44 - 0.2 * lfar, 0.56 - 0.18 * lfar, rd.b) * (1.0 - road);
${HML ? `          loose *= mix(1.0, rxS, rxB);
          paved = max(road, paved * (1.0 - smoothstep(0.85, 1.0, loose)));     // (gravel laid over a yard's tarmac: no tarmac's shine under it, and no lawn between the two)
` : ''}          // (the tone picture is tarmac's, stone's and gravel's alone: further off a field does not ask it, nor for the broad noise)
          vec4 tn = vec4(0.72, 0.5, 0.0, 1.0);
${RIGA ? '          float gHard = 0.0;                                            // (the rallycross\'s bed of crushed stone and cement: pale, flat, firm)\n' : ''}          if (!gFar || paved > 0.0 || loose > 0.0) {
            tn = texture2D(uTone, suv);
            ${BORN_NEW ? 'if (gDeck > 0.5) tn = vec4(0.72, 0.5, 0.0, 1.0);' : ''}
            if (k <= 0.0${GRIT ? ' ? loose > 0.0 : gIn && tn.b > 0.4' : ''}) dB = texture2D(uDetail, vWxz * 0.11).r;
          }
          float stone = smoothstep(0.4, 0.6, tn.b) * road;
          ${SETTS ? `if (stone > 0.0) {      // (what street this is, its wheels' tracks, and where tarmac was put in for stones: setts.js)
            settStreet(suv, vWxz, uSec.z / float(textureSize(uTone, 0).x), gM);
            stone *= 1.0 - sTar;
          }` : ''}
          #ifdef EDGE_BLEND
            // (the edges, EDGES at the top: rB is the road picture some 2.4 m across, so rB.r rises over the metre or so
            // either side of the tarmac's edge and rB.b over the gravel's; eN and eM a fine and a broad noise, 0 to 1)
            // (rN the same some 1.2 m across; the way to the tarmac is the slope of rN's tarmac, and two reads of the picture
            // itself, one that way and one the other, say what lies on either side: tarmac one way and gravel the other is a
            // gap between them, gravel towards the tarmac and grass the other way is outside a strip of gravel)
            float eTufG = 0.0, eSpill = 0.0, eTuft = 0.0, eLit = 0.0, eOnGrav = 0.0, eN = 0.0, eGap = 0.0, eOut = 0.0;
            if (!G_FINE && eK > 0.0 && road > 0.0 && loose <= 0.0 && gDeck < 0.5) {
              // (the light form: the grass's tufts over the tarmac's edge alone, one read of the road's picture and one of noise)
              rB = textureLod(uRoad, suv, eLod);
              if (rB.r < 0.945 && rB.b < 0.3) {
                eN = texture2D(uDetail, vWxz * 0.013 + 0.17).r * 2.0 - 1.0;
                eLit = road * (1.0 - smoothstep(0.5, 0.94, rB.r)) * (1.0 - smoothstep(0.06, 0.3, rB.b)) * (1.0 - smoothstep(0.12, 0.35, rB.g)) * (1.0 - stone) * eK;
                eTuft = smoothstep(0.42, 0.78, eLit * (0.5 + 0.85 * eN));
                ${SHARP_EDGE ? 'eLit *= seIn; eTuft = smoothstep(0.62 - seW, 0.62 + seW, eLit * (0.2 + 0.75 * seN + 0.35 * eN)) * seK;' : ''}
              }
            }
            if (G_FINE && eK > 0.0) {
              ${RIGA ? `// (Riga: how green the road itself is there, not how much road: at the very edge half of the read is no road, and grass
              // lay over the tarmac all along the kerbstones, round a paved island too)
              float noKb = (1.0 - smoothstep(0.1, 0.26, mix(rB.g, rB.g / max(rB.r, 0.25), smoothstep(0.05, 0.3, rB.r)))) * (1.0 - gDeck) * (1.0 - stone);` : 'float noKb = (1.0 - smoothstep(0.12, 0.35, rB.g)) * (1.0 - gDeck) * (1.0 - stone);'}
              // (all of it only where an edge without a kerb is near: along a kerb and well inside a lawn or a road it comes to nothing)
              if (noKb > 0.0 && (rB.b > 0.004 || (road > 0.0 && rB.r < 0.945))) {
                float eL1 = max(0.0, eLod - 1.0);
                vec4 rN = textureLod(uRoad, suv, eL1);
                eN = texture2D(uDetail, vWxz * 0.013 + 0.17).r * 1.6 + texture2D(uDetail, vWxz * 0.05 + 0.4).r * 0.4 - 1.0;
                float eM = texture2D(uDetail, vWxz * 0.0035 + 0.61).r * 2.0 - 1.0;
                if (rB.b > 0.02) {
                  float um = 1.0 / max(uSec.z, 1.0);
                  vec2 sl = vec2(textureLod(uRoad, suv + vec2(0.8 * um, 0.0), eL1).r, textureLod(uRoad, suv + vec2(0.0, 0.8 * um), eL1).r) - rN.r;
                  vec2 nT = sl / max(length(sl), 1e-5);
                  vec4 pT = textureLod(uRoad, suv + nT * (0.9 + 0.4 * eN) * um, 0.0), pG = textureLod(uRoad, suv - nT * (0.3 + 0.45 * eN) * um, 0.0);
                  float towT = smoothstep(0.35, 0.6, pT.r), towG = smoothstep(0.35, 0.6, pT.b), backG = smoothstep(0.35, 0.6, pG.b), backGrass = (1.0 - smoothstep(0.35, 0.6, pG.r)) * (1.0 - backG);
                  float hasDir = smoothstep(0.004, 0.02, length(sl));
                  // grass left between the gravel and the tarmac: gravel there
                  eGap = (1.0 - road) * (1.0 - loose) * (1.0 - smoothstep(0.45, 0.65, mk.r)) * towT * backG * hasDir * noKb * eK;
                  // tarmac left outside a strip of gravel, between it and the grass: gravel there too
                  eOut = road * (1.0 - loose) * towG * backGrass * hasDir * noKb * eK;
${HML ? '                  eGap *= rxR; eOut *= rxR;\n' : ''}                  loose = max(loose, max(eGap, eOut));
                  // the grass reaching onto the gravel on its grass side, in tufts that thin out over it (half the gravel
                  // there: the photo under it is the gravel's own shade; the wood's floor lays its litter over the rest)
                  float gSide = loose * backGrass * (1.0 - smoothstep(0.55, 0.92, rN.b)) * noKb${HML ? ' * (1.0 - smoothstep(0.35, 0.6, mk.r))' : ''};
                  eTufG = eK * smoothstep(0.2, 0.8, gSide * (0.45 + 0.8 * eN) + 0.35 * (eM - 0.5));
                  loose *= 1.0 - 0.45 * eTufG;
                }
                float onRoad = road * (1.0 - eOut);
                // sand and stones over the tarmac where gravel lies beside it, less and less into the road
                eSpill = onRoad * smoothstep(0.02, 0.42, rB.b) * (1.0 - smoothstep(0.6, 0.95, rB.r * (1.0 - rB.b))) * noKb * eK${HML ? ' * rxR' : ''};
                #ifdef EDGE_CALM
                float eCalm = 1.0 - smoothstep(EDGE_CALM.z, EDGE_CALM.w, length(vWxz - EDGE_CALM.xy));
                if (eCalm > 0.0) eSpill = mix(eSpill, 0.35 * onRoad * smoothstep(0.1, 0.6, rN.b) * (1.0 - smoothstep(0.6, 0.95, rN.r * (1.0 - rN.b))) * noKb * eK, eCalm);
                #endif
                // the grass over the tarmac's edge where no gravel is, and the litter a little further on
                eLit = onRoad * (1.0 - smoothstep(0.5, 0.94, rB.r)) * (1.0 - smoothstep(0.06, 0.3, rN.b)) * noKb * eK;
                eTuft = smoothstep(0.42, 0.78, eLit * (0.5 + 0.85 * eN) + 0.25 * (eM - 0.5));
                ${SHARP_EDGE ? `eLit = onRoad * seIn * (1.0 - smoothstep(0.06, 0.3, rN.b)) * noKb * eK;
                eTuft = smoothstep(0.62 - seW, 0.62 + seW, eLit * (0.2 + 0.75 * seN + 0.35 * eM)) * seK;` : ''}
              }
              eOnGrav = loose * eK * noKb;
              ${SHARP_EDGE ? 'seV = smoothstep(0.06, 0.2, rB.r) * (1.0 - smoothstep(0.02, 0.2, rB.b)) * noKb * eK;' : ''}
            }
          #endif
          // tarmac: the shade and warmth come from what this road looks like in the aerial photo,
          // the grain is generated, and painted lines and light patches of the photo stay readable
          float grain = 0.75, grK = farFade(${TAR ? '0.6' : '0.11'});
          if (grK > 0.0${GRIT ? ' && (stone > 0.0 || (((paved > 0.0 && paved < 1.0) || loose > 0.0) && G_FINE) || rdS.g > 0.02)' : ''}) grain = mix(0.75, ${TAR ? `1.5 * texture2D(uTar, mat2(0.788, 0.616, -0.616, 0.788) * vWxz / ${TAR_M.toFixed(1)}).r` : 'texture2D(uDetail, vWxz * 2.3).r'}, grK);
          float shade = clamp(pow(tn.r * 255.0 / 183.0, 1.25), 0.5, 1.3);
          float warm = (tn.g - 0.5) * 0.8;
          #ifdef TLN_STONE
            warm *= 1.0 - smoothstep(0.42, 0.6, tn.b);          // (there the green is the way the street runs: roadtex.js laid)
          #endif
          // (tarmac with a tone somebody gave it, by hand or by its year, roadtex.js YEARS, says so in the tone's blue: 38 to 87)
          float own = step(0.149, tn.b) * step(tn.b, 0.342);
          // (a street laid in one even shade, and one of small stones: roadtex.js EVEN)
          float even = step(0.1039, tn.b) * step(tn.b, 0.147), small = step(0.049, tn.b) * step(tn.b, 0.1216);
          #ifdef PHOTO_CALM
          // (Finland: the 2026 photo's houses throw long shadows over the streets and pavements, and a piece of pavement
          // lying in one took its dark blue as its tone: "what are the blue parts in the street ... is it grass but due to
          // some shadow it has been represented as dark blue?", Martin, 22 Dec 2026. The game's own sun casts the shade, so
          // the photo's is taken out of the tone: never darker than lit tarmac's middle, never colder than a touch.)
          ${TOOME_PREVIEW ? '{ float cw = max(warm, -0.03 - 0.05 * own), cs = max(shade, 0.92 - 0.47 * own - 0.2 * even); shade = mix(shade, cs, gCalm); warm = mix(warm, cw, gCalm); }      // (not on the lap)' : 'shade = max(shade, ' + (RIGA ? '0.45 - 0.05 * own' : '0.92 - 0.47 * own - 0.2 * even') + ');\n          warm = max(warm, -0.03 - 0.05 * own);'}
          #endif
          ${SETTS ? 'shade = mix(shade, 1.0, smoothstep(0.42, 0.6, tn.b));          // (the red there is how far the street\'s middle is)' : ''}
          vec3 tint = vec3(1.0 + warm, 1.0, 1.0 - warm);
          // (a tone with blue a little above zero marks newer, smoother tarmac laid by hand: finer grain,
          // and the patches of the photo show through less, src/race/emajoe.js)
          float fine = smoothstep(0.178, 0.225, tn.b) * (1.0 - smoothstep(0.34, 0.4, tn.b));
          float rough = mix((0.6 + 0.55 * grain) * (0.85 + 0.3 * dB), (0.82 + 0.18 * grain) * (0.95 + 0.1 * dB), fine);
          #ifdef GRIT
          // (the stones and the wear, GRIT at the top. gN is the pixel's narrow side on the ground, or an eighth of its long one:
          // what the picture's own filter keeps apart along a road seen flat)
          float gWorn = 0.0;
          vec4 gW1 = vec4(0.5, 0.3, 0.16, 0.5), gW2 = gW1;
          if (paved > 0.0) {
            float gZ = 1.0 + 0.5 * max(small, step(0.5, fine));
            float gN = gZ * FAR_M * max(min(length(gDx), length(gDy)), gM / ${GRIT_ANISO.toFixed(1)});
            ${GLINT ? 'gSize = gZ; gBare = paved * (1.0 - stone); gFoot = vec2(min(length(gDx), length(gDy)), max(length(gDx), length(gDy)));' : ''}
            float kS = 1.0 - smoothstep(0.007, 0.018, gN), kW = 1.0 - smoothstep(0.05, 0.14, gN), kF = 1.0 - smoothstep(0.25, 0.6, gN / gZ);
            const mat2 gR1 = mat2(0.788, 0.616, -0.616, 0.788), gR2 = mat2(0.94, -0.342, 0.342, 0.94);
            vec4 gS = vec4(0.5, 0.5, 0.5, ${STONES_TOP});
            if (kS > 0.0) gS = mix(gS, ${GRIT_READ(`gR1 * vWxz * gZ / ${STONES_M}`, 1)}, kS);
            if (kW > 0.0) gW1 = mix(gW1, ${GRIT_READ(`gR2 * vWxz * gZ / ${WEAR_M} + 0.31`, 2)}, kW);
            if (kF > 0.0 && G_FINE) gW2 = mix(gW2, ${GRIT_READ(`gR1 * vWxz / ${(WEAR_M * 4.7).toFixed(2)} + 0.13`, 2)}, kF);
            gWorn = (1.0 - fine) * (0.55 + 0.9 * (gW2.b - 0.16)) * (1.0 - 0.8 * even);
            // each stone's own grey; what is left of the stones further off, single pale ones and pits; the worn stretches
            float gA = 1.0 + (2.0 * gS.r - 1.0) * 1.2;
            float gB = (1.0 + (2.0 * gW1.r - 1.0) * mix(0.9, 0.5, kS) * mix(1.0, 0.7, fine)) * (1.0 + 0.18 * (gW1.g - 0.3) * gWorn);
            float gE = max(fine, max(0.8 * even, 0.6 * own));
            gEven = even * paved;
            float gC = (1.0 + (2.0 * gW2.r - 1.0) * 0.2 * (1.0 - 0.5 * fine) * (1.0 - 0.6 * even)) * (1.0 + (2.0 * gW2.a - 1.0) * 0.05 * (1.0 - 0.6 * gE)) * (1.0 + 0.05 * (gW2.g - 0.3) * (1.0 - gE));
            rough = 1.09 * gA * gB * gC;
            // (granite pale and a little warm, the binder between it cool)
            tint *= mix(vec3(0.92, 0.99, 1.08), vec3(1.08, 1.01, 0.92), smoothstep(0.25, 0.8, gS.r));
            gLean = ((gS.gb - 0.5) * 2.0) * gR1 * paved * (1.0 - stone);
            gTop = (0.1 + 0.9 * gS.a / ${STONES_TOP}) * (0.55 + 0.9 * gW1.r) * (1.0 + 0.1 * (1.0 - gE) * (2.0 * gW2.a - 1.0));
            grain = mix(grain, clamp(0.75 + 0.3 * (gA * gB - 1.0), 0.45, 1.05), (1.0 - stone) * paved);
            dB = mix(dB, 0.75 + 0.16 * (2.0 * gW2.a - 1.0), (1.0 - stone) * paved);
          }
          #endif
          vec3 asphalt = vec3(0.235, 0.228, 0.232) * tint * shade * rough;
          ${SETTS ? 'asphalt *= 1.0 - 0.3 * sTar;' : ''}
          #ifdef RICH_SHEEN
          // (only where there is tarmac, the night of 19 Dec 2026: five reads that every pixel of grass paid for. The
          // branch's edge is where paved comes to nothing, so a read with no sure mipmap level there weighs nothing)
          if (paved > 0.0 && G_FINE) {
            // A track's tarmac has a history (Martin, 14 Dec 2026, of the painted tarmac at Rapla: "perhaps it is
            // possible to add more character there aswell"; his photos: stretches laid in different years, mended
            // patches with straight edges, fine cracks, dust and grit along the edges). From the one sheet of noise
            // read at three more sizes: broad ages, darker mended patches, cracks near the camera, pale dusty edges.
            // (the sheet's values run 0.5 to 1; its texels drawn out to metres make the broad shapes)
            float age = mix(smoothstep(0.3, 0.7, texture2D(uDetail, vWxz * 0.00021 + 0.37).r * 2.0 - 1.0), 0.5, 0.8 * even);
            // (the mended patches lie along the street or straight across it: Martin, 24 Dec 2026, with a picture of a Tartu road
            // where they were cells of 3 by 6 m on one grid of the map's, a third of them joined into zigzags over the lanes. One at
            // most in a square of 10 m, wholly inside it, in one square of three on average and by stretches of street of 80 m;
            // turned the way the street runs at the patch's own middle, which the tone says, roadtex.js MENDS: none where it says none,
            // in yards, on hand-laid tarmac, stone or a span. A lane's cut of 1.6 to 4.6 m by 0.8 to 1.5, one in four a trench
            // across. How much of the pixel each covers is worked out, so its straight edges neither step nor crawl)
            float mend = 0.0;
            #ifndef ONE_TARMAC
            const float MEND_A = 0.06544985;          // (a step of the 48 in half a turn)
            if (dist < 150.0) {
              vec2 mI = floor(vWxz * 0.1), mB = floor(mI * 0.125);
              float mH = fract(sin(dot(mI, vec2(127.1, 311.7))) * 43758.547);
              if (mH < 0.08 + 0.5 * fract(sin(dot(mB, vec2(269.5, 183.3))) * 43758.547)) {
                vec4 mR = fract(vec4(371.3, 937.7, 1499.9, 2311.1) * mH);
                vec2 mC = (mI + 0.5) * 10.0 + (mR.xy - 0.5) * 3.4, mP = vWxz - mC, mQ = vec2(textureSize(uTone, 0)) / uSec.z;
                vec4 mT = vec4(0.0), mN = vec4(0.0);
                float mA = 0.0;
                if (dot(mP, mP) < 7.0) mT = floor(texelFetch(uTone, ivec2((mC - uSec.xy) * mQ), 0) * 255.0 + 0.5);
                if (mT.b > 0.5 && mT.b < 24.5) {
                  mA = 4.0 * mod(mT.b - 1.0, 12.0) + mod(mT.r, 4.0);
                  // (the same a dot of a phone's picture further along, or the dot was half one street's and half another's: no patch)
                  vec2 mF = mC + 2.6 * vec2(cos(mA * MEND_A), sin(mA * MEND_A));
                  mN = floor(texelFetch(uTone, clamp(ivec2((mF - uSec.xy) * mQ), ivec2(0), textureSize(uTone, 0) - 1), 0) * 255.0 + 0.5);
                }
                if (mN.b > 0.5 && mN.b < 24.5 && abs(mod(4.0 * mod(mN.b - 1.0, 12.0) + mod(mN.r, 4.0) - mA + 24.0, 48.0) - 24.0) < 2.5) {
                  mA *= MEND_A;
                  vec2 mU = vec2(cos(mA), sin(mA)), mV = vec2(-mU.y, mU.x);
                  vec2 mS = mR.z < 0.26 ? vec2(0.28 + 0.6 * mR.z, 1.3 + 1.2 * mR.w) : vec2(0.8 + 1.5 * mR.w, 0.4 + 0.35 * mR.z);       // (half its length along and across)
                  vec2 mW = max(vec2(abs(dot(gDx, mU)) + abs(dot(gDy, mU)), abs(dot(gDx, mV)) + abs(dot(gDy, mV))), 0.025);
                  mP = abs(vec2(dot(mP, mU), dot(mP, mV)));
                  vec2 mK = clamp((min(mS, mP + 0.5 * mW) - max(-mS, mP - 0.5 * mW)) / mW, 0.0, 1.0);
                  mend = mK.x * mK.y * (0.7 + 0.6 * mR.x) * (1.0 - smoothstep(100.0, 150.0, dist)) * (1.0 - gDeck);
                }
              }
            }
            #endif
            float crack = 0.0;
            if (dist < 45.0) {
            crack = smoothstep(0.56, 0.7, texture2D(uDetail, vWxz * 0.0007 + 0.2).r * 2.0 - 1.0) * (1.0 - smoothstep(18.0, 45.0, dist));
            crack *= (1.0 - fine) * (1.0 - 0.7 * even);               // (tarmac laid new has none yet)
            if (crack > 0.0) {                 // (the stretches that have any)
              float cr = abs(texture2D(uDetail, vWxz * 0.0031 + 0.7).r * 2.0 - 1.5 + 0.5 * (texture2D(uDetail, vWxz * 0.017).r - 0.75));
              crack *= 1.0 - smoothstep(0.003, 0.009, cr);
            }
            }
            #ifdef ONE_TARMAC
            // (Finland: no mended cells. They were rectangles of 3 by 6 m on one grid, and from a drone over Ahvenisto's
            // paddock they read as a field of pixels (Martin, 22 Dec 2026: "the rectangular tarmac patches, are they as
            // desired?"); the lap's own patches and crack seals are the wear mesh's in ahvenisto.js, placed one by one)
            asphalt *= (0.86 + 0.22 * age) * (1.0 - ${GRIT ? '0.5' : '0.38'} * crack);
            #else
            asphalt *= (0.84 + 0.3 * age) * (1.0 - 0.11 * mend) * (1.0 - ${GRIT ? '0.5' : '0.38'} * crack);
            #endif
            float dusty = ${SHARP_EDGE ? '0.5 * road * (1.0 - smoothstep(0.55, 0.9, rdS.r + 0.35 * (seN - 0.5)))' : 'road * (1.0 - smoothstep(0.62, 0.98, rdS.r))'};
            asphalt = mix(asphalt, vec3(0.37, 0.345, 0.33) * (0.75 + 0.4 * grain) * shade, 0.7 * dusty);
          }
          #endif
          float lum = dot(diffuseColor.rgb, vec3(0.33));
          asphalt *= mix(0.85 + 0.4 * smoothstep(0.45, 0.9, lum), 1.0, 0.8 * max(fine, even));
          // setts: rows of cut stones with dark joints, each stone its own shade. Laid by hand, not printed (Martin,
          // 17 Dec 2026, at the Toomemägi start: "the repetition of the exact tiles makes the tiled pavement swirl ...
          // just very slightly off angle a few ones, some different shades, colors"): each row a little out of step,
          // one stone in seven a few degrees off square, the stones' warmth and a few of another stone, broad
          // stretches relaid a shade apart, worn tops. And the swirl itself was the joints drawn finer than a pixel:
          // they fade to their mean by how many stones a pixel spans (fwidth), so far rows read as an even grey.
          // (worked out only where setts lie, the same night: some forty lines and a read of every pixel of grass and
          // tarmac before; the pixel's width in the world is taken before the branch)
          float nearK = 1.0 - smoothstep(14.0, 50.0, dist);
          ${SETT_3D ? 'vec2 sGa = gDx, sGb = gDy, sFw = abs(sGa) + abs(sGb);' : 'vec2 sFw = abs(gDx) + abs(gDy);'}
          vec3 setts = vec3(0.0);
          if (stone > 0.0) {
          ${SETTS ? SETTS_LINES : `
          vec2 sS = vec2(4.6, 7.2);
          ${SETT_3D ? `// (the stones stand up out of their joints: the eye's way followed down to the one it meets, src/world/stone3d.js)
          vec2 sW = vWxz;
          ${SETT_SEE('vWxz', 'vWy', 'stone > 0.5')}
          #ifndef TLN_STONE
          if (s3 > 0.0) { sW = settLaid(vWxz, sRun, s3, G_FINE); gLean -= gSt.xy * 0.4; }
          #endif
          vec2 cp = sW * sS;` : 'vec2 cp = vWxz * sS;'}
          float sRow = floor(cp.y);
          cp.x += 0.5 * mod(sRow, 2.0) + 0.16 * (fract(sin(sRow * 91.7) * 4375.85) - 0.5);
          vec2 ci = floor(cp), cf = fract(cp);
          float ch = fract(sin(dot(ci, vec2(127.1, 311.7))) * 43758.5453);
          float sH2 = fract(ch * 17.13 + 0.31), sH3 = fract(ch * 61.7 + 0.73);
          vec2 sAw = sFw * sS;
          float sAa = 1.0 - smoothstep(0.25, 0.7, max(sAw.x, sAw.y));
          {
            float tilt = step(0.86, sH2) * (sH3 - 0.5) * 0.2;           // up to 6 degrees, turned in metres about its middle
            float tc = cos(tilt), ts = sin(tilt);
            vec2 q = (cf - 0.5) / sS;
            cf = vec2(tc * q.x - ts * q.y, ts * q.x + tc * q.y) * sS + 0.5;
          }
          vec2 sJw = vec2(0.14, 0.2) + sAw;
          float joint = smoothstep(0.0, sJw.x, cf.x) * smoothstep(0.0, sJw.x, 1.0 - cf.x) * smoothstep(0.0, sJw.y, cf.y) * smoothstep(0.0, sJw.y, 1.0 - cf.y);
          joint = mix(0.7, joint, sAa);
          float sCh = mix(0.5, ch, sAa);
          setts = mix(vec3(0.27, 0.25, 0.245), vec3(0.43, 0.39, 0.37), sCh);
          float sWarm = (sH3 - 0.5) * 0.14 * sAa;
          setts *= vec3(1.0 + sWarm, 1.0, 1.0 - sWarm);
          setts = mix(setts, setts.gbr * vec3(0.98, 1.0, 1.08), step(0.93, sH2) * step(sH3, 0.5) * 0.7 * sAa);   // a cooler grey granite
          setts = mix(setts, setts * vec3(1.1, 0.96, 0.95), step(0.95, fract(ch * 7.31)) * 0.8 * sAa);           // a reddish one
          float relaid = smoothstep(0.62, 0.8, texture2D(uDetail, vWxz * 0.0045 + 0.19).r);
          setts *= mix(1.0, 1.09, relaid) * vec3(1.0, 1.0, 1.0 + 0.04 * relaid);
          vec2 sD = cf - 0.5;
          setts *= 1.0 + 0.07 * sAa * (0.5 - 2.0 * dot(sD, sD));                                                  // worn, a touch lighter on top
          setts *= mix(0.42, 1.0, joint) * (0.8 + 0.3 * grain);
          #ifdef TLN_STONE
            // (Tallinn's Old Town, TLN_STONE at the top: setts of grey, warm and reddish granite, no two alike, each row's
            // stones a length of their own, round corners, domed tops with the light from the sun's side, moss in the joints
            // here and there; far off their shades run on in broader and broader patches, never one flat grey)
            const vec2 tS = vec2(5.4, 6.6);
            // (in rows across the street: the way it runs, from the tone's green, roadtex.js)
            vec2 tUv = suv * vec2(textureSize(uTone, 0));
            vec4 tL = texelFetch(uTone, ivec2(tUv), 0);
            if (tn.b < 0.99) {                                       // (at a street's edge, whose dots are half the ground's beside it: the wholest dot near)
              ivec2 tI = ivec2(tUv);
              vec4 q1 = texelFetch(uTone, tI + ivec2(1, 0), 0), q2 = texelFetch(uTone, tI - ivec2(1, 0), 0), q3 = texelFetch(uTone, tI + ivec2(0, 1), 0), q4 = texelFetch(uTone, tI - ivec2(0, 1), 0);
              if (q1.b > tL.b) tL = q1;
              if (q2.b > tL.b) tL = q2;
              if (q3.b > tL.b) tL = q3;
              if (q4.b > tL.b) tL = q4;
            }
            float tA = tL.g * 3.14159265;
            ${COVER ? `if (tL.r < 0.45) { ${SETT_3D ? 'gRun = sRun; gNear = s3; ' : ''}setts = pavers(vWxz, tA, max(sFw.x, sFw.y), grain, dist); }
            else {` : ''}
            vec2 tAl = vec2(cos(tA), sin(tA)), tAc = vec2(tAl.y, -tAl.x);
            vec2 tp = vec2(dot(vWxz, tAc), dot(vWxz, tAl)) + 0.11 * (vec2(texture2D(uDetail, vWxz * 0.0021).r, texture2D(uDetail, vWxz.yx * 0.0021 + 0.3).r) * 2.0 - 1.5);
            ${SETT_3D ? 'if (s3 > 0.0) { tp = settLaid(tp, vec2(dot(sRun, tAc), dot(sRun, tAl)), s3, G_FINE); gLean -= (tAc * gSt.x + tAl * gSt.y) * 0.4; }' : ''}
            float tRow = floor(tp.y * tS.y), tH = fract(sin(tRow * 91.7) * 4375.85), tLen = tS.x * (0.78 + 0.5 * fract(tH * 7.7));
            tp = vec2(tp.x * tLen + tH, tp.y * tS.y);
            vec2 tI = floor(tp), tF = fract(tp) - 0.5, tHalf = 0.5 / vec2(tLen, tS.y);
            float h1 = fract(sin(dot(tI, vec2(127.1, 311.7))) * 43758.5453), h2 = fract(h1 * 17.13 + 0.31), h3 = fract(h1 * 61.7 + 0.73), h4 = fract(h1 * 29.31 + 0.11), h5 = fract(h1 * 83.9 + 0.47);
            vec2 tM = tF * 2.0 * tHalf;                              // (metres from the stone's middle, turned a few degrees)
            float tT = (h2 - 0.5) * 0.14;
            tM = vec2(tM.x - tT * tM.y, tM.y + tT * tM.x);
            float tW = max(sFw.x, sFw.y), tAa = 1.0 - smoothstep(0.045, 0.12, tW);
            vec2 tB = tHalf * (0.95 + 0.05 * h3) - 0.034;
            float tD = length(max(abs(tM) - tB, 0.0)) - 0.034 + 0.006;      // (over 0: in the joint)
            float tTop = 1.0 - smoothstep(-0.007 - 0.5 * tW, 0.003 + 0.5 * tW, tD);
            vec3 sCol = mix(vec3(0.3, 0.27, 0.245), vec3(0.265, 0.27, 0.285), smoothstep(0.35, 0.65, h4));
            sCol = mix(sCol, vec3(0.36, 0.235, 0.205), step(0.76, h5) * (0.5 + 0.5 * h4));
            sCol = mix(sCol, vec3(0.43, 0.405, 0.37), step(h5, 0.1));
            sCol *= 0.74 + 0.56 * h3;
            // the dome: its slope at this point, and the sun's light and shade on it
            vec2 sSl = tM / tHalf * smoothstep(-0.05, 0.0, tD) * 0.62 + (vec2(h2, h3) - 0.5) * 0.22;
            sSl = tAc * sSl.x + tAl * sSl.y;
            sCol *= 1.0 + ${SETT_3D ? '(0.8 - 0.6 * min(1.0, s3))' : '0.8'} * dot(sSl, normalize(uSunDir.xz));
            float sMoss = smoothstep(0.5, 0.75, texture2D(uDetail, vWxz * 0.013 + 0.23).r * 1.6 - 0.6) * smoothstep(0.35, 0.7, texture2D(uDetail, vWxz * 0.11 + 0.5).r);
            vec3 sFill = mix(vec3(0.12, 0.105, 0.09), vec3(0.105, 0.135, 0.055), sMoss);
${MOSSY ? `            // (Finland, src/world/fin/moss.js: more of it, most by the kerb, a warm olive that is no emerald before northern lights, and over the stones' edges)
            float sMs = smoothstep(0.46, 0.72, texture2D(uDetail, vWxz * 0.031 + 0.61).r * 1.6 - 0.62 + 0.3 * (1.0 - smoothstep(0.45, 0.98, rdS.g)));
            sFill = mix(sFill, mix(vec3(0.1, 0.105, 0.03), vec3(0.2, 0.2, 0.055), grain), sMs);
            tTop *= 1.0 - 0.85 * sMs * smoothstep(-0.03, -0.004, tD + 0.02 * (grain - 0.5));
` : ''}            vec3 sNear = mix(sFill, sCol, tTop) * (0.82 + 0.36 * (grain - 0.25));
            // beyond the single stone: courses and patches of a metre, of four and of twenty
            float p0 = texture2D(uDetail, vWxz * vec2(0.055, 0.12) + 0.6).r * 2.0 - 1.0, p1 = texture2D(uDetail, vWxz * vec2(0.013, 0.027)).r * 2.0 - 1.0, p2 = texture2D(uDetail, vWxz * 0.0041 + 0.4).r * 2.0 - 1.0, p3 = texture2D(uDetail, vWxz * 0.0009 + 0.7).r * 2.0 - 1.0;
            vec3 sFar = vec3(0.248, 0.224, 0.21) * (0.42 + 0.36 * p0 + 0.34 * p1 + 0.46 * p2);
            setts = mix(sFar, sNear * (0.8 + 0.4 * p2), tAa) * (0.8 + 0.42 * p3) * mix(vec3(1.05, 0.98, 0.95), vec3(0.96, 1.0, 1.05), p1);
            setts *= mix(vec3(1.0), tint, 0.5) * mix(1.0, shade, 0.35);
            gSett = mix(1.0, mix(0.2 + 0.7 * p0, tTop * (0.3 + 1.1 * h3), tAa), stone);
            gSettN = sSl * 0.16 * tAa * stone;
            ${COVER ? '}' : ''}
          #else
          setts = mix(vec3(0.31, 0.285, 0.275) * (0.85 + 0.3 * dB), setts, nearK) * tint * mix(1.0, shade, 0.6);
          #endif
          `}
          }
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(asphalt, setts, stone), mix(mix(0.82, 0.95, fine), 0.92, stone) * paved);
          // kerb stone along streets
          float kerb = smoothstep(0.42 - uKerb * 0.8, 0.42, rdS.g) * (1.0 - smoothstep(0.42, 0.42 + uKerb * 0.8, rdS.g)) * (1.0 - smoothstep(60.0, 160.0, dist));
          ${KERBLESS_GLSL ? 'if (kerb > 0.0) kerb *= smoothstep(1.1, 1.5, kerbOff(vWxz) - 0.02 * dist);' : ''}
          #ifdef FIN_STREET
            // (Finland's streets, ChatGPT's dry plan of 21 Dec 2026, #2274: "a narrow gutter, granite kerb and paving
            // transition": the kerb a paler, cooler granite with its flecks, and inside it a gutter of darker, gritty
            // tarmac about as wide again, fading out where the kerb's own band does)
            ${PAINTED ? 'float gut = smoothstep(0.42 + uKerb * 0.7, 0.42 + uKerb * 0.95, rdS.g) * (1.0 - smoothstep(0.42 + uKerb * 1.5, 0.42 + uKerb * 2.1, rdS.g)) * (1.0 - smoothstep(50.0, 130.0, dist));'
              : '// (the kerb is a stone of its own, src/world/hml/walks.js: the gutter alone is painted, along the stones)\n            kerb = 0.0;\n            float gut = smoothstep(0.35, 0.85, rdS.g) * (1.0 - smoothstep(50.0, 130.0, dist));'}
            diffuseColor.rgb *= 1.0 - gut * (0.16 + 0.1 * grain) * paved;
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.6, 0.6, 0.63) * (0.82 + 0.3 * grain) * (0.92 + 0.16 * step(0.8, fract(grain * 37.0))), kerb * 0.88);
          #else
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.5, 0.49, 0.49) * (0.8 + 0.3 * grain), kerb * 0.85);
          #endif
          // gravel and dirt roads: beige crushed stone with a few small stones lying on it, and wheel tracks
          // (the road's width is in the tone, roadtex.js): darker, packed smooth, hardly a stone on them; looser
          // stone between them and along the edges. One pair on a road one car wide, a fainter pair in each
          // lane of a wider one.
          float gb = tn.b * 255.0, gw = gb / 2.0;
          float rutted = smoothstep(2.5, 4.0, gb) * (1.0 - smoothstep(19.0, 21.0, gb));
          float lanes = smoothstep(5.0, 5.4, gw);
          float fromMid = (1.0 - rd.b) * gw + 0.06 * (dB - 0.5);
          float fromRut = mix(abs(fromMid - 0.8), abs(abs(fromMid - gw * 0.25) - 0.8), lanes);
          float rut = 0.55 * rutted * mix(1.0, 0.6, lanes) * (1.0 - smoothstep(0.17, 0.36, fromRut)) * (1.0 - smoothstep(60.0, 140.0, dist));
          #ifdef EDGE_BLEND
            rut *= 1.0 - max(eGap, eOut);                   // (no wheel track along the gravel laid in a gap)
          #endif
          // (0.55: the tracks on gravel and earth half as strong as they were, Martin 23 Nov 20:15 "reduce the effect
          // of tyre marks on gravel")
          // (the gravel picture read only where gravel, earth or the sand spilt over a road's edge shows: two reads fewer
          // for every other pixel of the ground, the night of 19 Dec 2026)
          float gNeed = loose;
          #ifdef EDGE_BLEND
            gNeed = max(gNeed, eSpill);
          #endif
          #ifdef FIN_EARTH
            // (what the tile says lies here: bare ground, how stony, or a lawn; only round the lap)
            float feE = 0.0, feS = 0.0, feV = 0.5;${RIGA ? '\n            float feLawn = 0.0;' : ''}
            vec2 feQ = abs(vWxz - vec2(${EARTH_BOX[0]}, ${EARTH_BOX[1]})) - vec2(${EARTH_BOX[2]}, ${EARTH_BOX[3]});
            float feK = (1.0 - smoothstep(20.0, 45.0, max(feQ.x, feQ.y))) * (1.0 - paved) * (1.0 - loose) * (1.0 - gDeck) * (1.0 - ownRoad);
            if (feK > 0.0) {
              float feY = max(dot(gPh.rgb, vec3(0.2126, 0.7152, 0.0722)), 0.01), feG = (gPh.g - 0.5 * (gPh.r + gPh.b)) / feY;
              feE = feK * (1.0 - smoothstep(${TAPA ? '0.2, 0.29' : '0.045, 0.14'}, feG));
              feS = ${TAPA ? 'mix(1.0, 0.55, smoothstep(0.5, 1.1, (gPh.r - gPh.b) / feY))' : '1.0 - smoothstep(0.32, 0.56, (gPh.r - gPh.b) / feY)'};${TAPA ? '        // (clay with stones in it, the pale banks all rubble)' : ''}
${TAPA ? '' : RIGA ? '              feLawn = feK * smoothstep(0.7, 0.8, feG); fWild = min(fWild, 1.0 - 0.95 * feLawn);      // (the verges beside Biķernieki\'s lap, mown to the walls\' foot: the wood\'s moss is duller)' : '              fWild = min(fWild, 1.0 - 0.95 * feK * smoothstep(0.46, 0.57, feG));'}
${RIGA ? '              if (feLawn > 0.0) diffuseColor.rgb = mix(diffuseColor.rgb, dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)) * vec3(1.1, 0.9, 0.56), 0.42 * feLawn);      // (their green as quiet as the city\'s lawns: under Riga\'s light sky the photo\'s stood out like neon)\n' : ''}              gNeed = max(gNeed, feE * (1.0 - step(130.0, dist)));
            }
          #endif
${RIGA ? '          #ifdef FIN_EARTH\n            if (max(feQ.x, feQ.y) < 0.0) gHard = loose * smoothstep(0.86, 0.9, tn.r);\n          #endif\n' : ''}          vec4 gA = vec4(0.5), gB = vec4(0.5);
          if (gNeed > 0.0) {
            gA = ${GRAVEL_READ(`vWxz / ${GRAVEL_TILE.toFixed(2)}`)};
            gB = ${GRAVEL_READ('mat2(0.8, 0.6, -0.6, 0.8) * vWxz / 3.13 + 0.37')};
          }
          float gGrain = mix(gA.r, gB.r, 0.45);
          float gStone = (1.0 - rut) * nearK;
          float gLit = mix(1.0, gA.g / 0.5, gStone * 0.9) * mix(1.0, gB.b / 0.5, gStone * (1.0 - rut) * 0.75);
          vec3 gravel = vec3(0.37, 0.32, 0.155) * mix(0.86, 1.1, dB) * (0.72 + 0.56 * mix(gGrain, 0.5, rut * 0.6));
          gravel *= mix(1.0, gLit, k);
          gravel = mix(gravel, vec3(0.27, 0.235, 0.13) * (0.9 + 0.2 * gGrain), rut * 0.7);
          // bare earth roads (roadtex.js marks them in the tone's red): darker brown soil, hardly a stone, the
          // wheel tracks darker still (very little blue: the violet sky light adds plenty)
          float dirt = 1.0 - smoothstep(0.06, 0.12, tn.r);
          vec3 earth = vec3(0.2, 0.135, 0.03) * mix(0.86, 1.1, dB) * (0.76 + 0.48 * gGrain) * mix(1.0, gLit, k * 0.25);
          earth = mix(earth, vec3(0.12, 0.08, 0.018) * (0.9 + 0.2 * gGrain), rut * 0.75);
          ${RIGA ? 'earth = mix(earth, vec3(0.262, 0.222, 0.138) * mix(0.84, 1.12, dB) * (0.72 + 0.5 * gGrain) * mix(1.0, gLit, k * 0.25) * (1.0 - 0.3 * rut), 0.9);        // (Riga lies on sand: a dull grey brown, under its bridges and on its trodden paths)' : ''}
          ${PRN_PREVIEW ? `earth = mix(earth, vec3(0.315, 0.262, 0.125) * mix(0.84, 1.12, dB) * (0.72 + 0.5 * gGrain) * mix(1.0, gLit, k * 0.25) * (1.0 - 0.3 * rut), 0.85);        // (Pärnu's paths lie on sand: trodden, paler and greyer than Tartu's soil)
          earth = mix(earth, vec3(0.45, 0.375, 0.235) * (0.8 + 0.4 * gGrain) * (1.0 - 0.2 * rut), 0.9 * gSand);        // (a path over the beach: trodden sand)` : ''}
          #ifdef RICH_SHEEN
            // (a gravel road's own life, GRAVEL_GLSL at the top: the look's gpatch, GRAVEL CHARACTER)
            if (uGrPat > 0.0 && loose > 0.01 && dist < 150.0 && G_FINE) {
              // (the edges: the road picture some 2.4 m across, as EDGE_BLEND reads it, is less than whole gravel over the
              // metre or so inside a gravel road's edge, whether its width is known or not)
              float gLod = max(0.0, log2(2.4 * float(textureSize(uRoad, 0).x) / max(uSec.z, 1.0)));
              float gEdge = (1.0 - smoothstep(0.62, 0.92, textureLod(uRoad, suv, gLod).b${HML ? ' * (vWxz.y < 84.0 && rxB > 0.5 ? 1.28 : 1.0)' : ''})) * (1.0 - smoothstep(40.0, 80.0, dist));
              gravelLife(vWxz, dist, rut, gEdge, uGrPat * (1.0 - smoothstep(90.0, 150.0, dist))${RIGA ? ' * (1.0 - gHard)' : ''}, mix(1.0, gLit, k), gravel, earth);
            }
          #endif
${RIGA ? `          #ifdef FIN_EARTH
            // (the traps beside the Biķernieki lap: cream pebbles, raked along the road; their tone says so, src/world/riga/bikernieki.js)
            if (loose > 0.0 && max(feQ.x, feQ.y) < 0.0) {
              float bedK = smoothstep(0.74, 0.8, tn.r);
              gravel *= mix(vec3(1.0), vec3(1.62, 1.72, 2.6), bedK);
${SAND_FEEL ? '              if (bedK * (1.0 - gHard) > 0.0 && dist < 170.0) gravel *= mix(1.0, sandWaves(vWxz, normalize(uSunDir.xz + 1e-4)), bedK * (1.0 - gHard) * (1.0 - smoothstep(90.0, 170.0, dist)));      // (its soft waves, those the wheels feel: src/world/riga/biksand.js)\n' : ''}            }
            // (and the rallycross's pale bed: crushed stone and cement laid by a paver, so small stones that all lie level in a dusty grey beige, a few
            // loose ones on them; its tone is lighter still, src/world/riga/bikrx.js. Martin, 27 Dec 2026: "some kind of gravel. something very flat and firm")
            if (gHard > 0.0) {
              ${GRIT ? `float hL = 0.5 * log2(max(max(dot(gDx, gDx), dot(gDy, gDy)), 1e-12)) + log2(float(textureSize(uGravel, 0).x) / ${STONES_M}) - 0.6;
              vec4 hS = textureLod(uGravel, vec3(vWxz / ${STONES_M}, 1.0), hL), hW = textureLod(uGravel, vec3(mat2(0.8, 0.6, -0.6, 0.8) * vWxz / ${WEAR_M}, 2.0), hL + ${Math.log2(STONES_M / WEAR_M).toFixed(3)});
              float hG = (0.46 + 1.08 * hS.r) * (0.84 + 0.32 * hW.r) * (1.09 - 0.18 * hW.b);` : 'float hG = 0.7 + 0.6 * gGrain;'}
              vec3 bed = vec3(0.5, 0.425, 0.325) * hG * mix(0.93, 1.07, dB) * mix(1.0, gA.g / 0.5, 0.35 * nearK);
              gravel = mix(gravel, bed, gHard);
            }
          #endif
` : ''}${HML ? `          #ifdef FIN_EARTH
            // (the rallycross's gravel is a brown grey sand with stones in it; the roads' own crushed stone reads olive in this light)
            if (loose > 0.0 && max(feQ.x, feQ.y) < 0.0) gravel *= vec3(1.0, 0.89, 1.4) * mix(vec3(1.0), vec3(1.55, 1.34, 1.1), smoothstep(0.8, 0.84, tn.r));      // (and the circuit's run-offs are packed tan sand, paler than any road: their tone says so, src/world/hml/seen.js)
          #endif
` : ''}          diffuseColor.rgb = mix(diffuseColor.rgb, mix(gravel, earth, dirt), 0.88 * loose);
          #ifdef FIN_EARTH
            if (gNeed > 0.0 && feE > 0.0) {
${TAPA ? `              // (Tapa's clay: crumbs and small stones near the car, larger ones to a hundred metres)
              float feB = 1.0 - smoothstep(70.0, 130.0, dist);
              vec4 feA = ${GRAVEL_READ('mat2(0.96, 0.28, -0.28, 0.96) * vWxz / 14.3 + 0.19')}, feC = ${GRAVEL_READ('vWxz.yx / 37.0 + 0.61')};
              float feN = (0.72 + 0.56 * mix(0.5, gGrain, 1.0 - 0.6 * smoothstep(20.0, 60.0, dist))) * mix(1.0, gLit, k * (0.35 + 0.65 * feS));
              feN *= mix(1.0, (feA.g / 0.5) * (0.1 + 1.8 * feA.r), feB * (0.5 + 0.45 * feS)) * mix(1.0, (feC.b / 0.5) * (0.1 + 1.8 * feC.r), feB * (0.45 + 0.3 * feS));` : `              // (bare ground, each size of it read only where its dots are about a pixel, so nothing on the screen is a small
              // picture drawn out (24 Dec 2026, Martin: "a bit more blurred in contrast to the sharper grassy parts"): grit,
              // needles, roots and clods near the car (the two reads above, their alpha: earthrelief.js), lumps of a hand's
              // size to some 60 m, of a head's size to 130; stones over it, the more the stonier, hardly any in soil. And in
              // stretches of a few metres (feV) here crumbled, there trodden smooth with the wood's needles on it)
              float feR = 1.0 - smoothstep(16.0, 46.0, dist), feM = smoothstep(4.0, 15.0, dist) * (1.0 - smoothstep(48.0, 90.0, dist)), feF = smoothstep(16.0, 50.0, dist) * (1.0 - smoothstep(90.0, 130.0, dist));
              feV = smoothstep(0.3, 0.75, texture2D(uDetail, vWxz.yx * 0.0023 + 0.37).r * 2.0 - 1.0);
              float feN = (0.86 + 0.28 * mix(0.5, gGrain, feR)) * mix(1.0, gLit, k * (0.35 + 0.65 * feS));
              float feD = (mix(gA.a, gB.a, 0.4) / 0.5 - 1.0) * feR * mix(1.1, 1.7, feV);
              if (feM > 0.0) { vec4 feA = ${GRAVEL_READ('mat2(0.96, 0.28, -0.28, 0.96) * vWxz / 5.3 + 0.19')}; feD += (feA.a / 0.5 * mix(1.0, feA.g / 0.5, 0.8 * feS) - 1.0) * feM * mix(0.4, 0.95, feV); }
              if (feF > 0.0) { vec4 feC = ${GRAVEL_READ('mat2(0.6, -0.8, 0.8, 0.6) * vWxz / 15.7 + 0.61')}; feD += (feC.a / 0.5 * mix(1.0, feC.b / 0.5, 0.5 * feS) - 1.0) * feF * mix(0.7, 1.25, feV); }
              feN *= max(0.3, 1.0 + feD);`}
              diffuseColor.rgb *= mix(1.0, clamp(feN, 0.3, 1.9), feE);
            }
          #endif
          #ifdef EDGE_BLEND
            float eCov = eOut;                   // (no tarmac's gloss where gravel was laid over it)
            if (eSpill > 0.0) {
              // sand in drifts thinning out, and single stones (the gravel picture's own) further than the sand
              float sN = texture2D(uDetail, vWxz * 0.021 + 0.43).r * 2.0 - 1.0;
              float sand = smoothstep(0.25, 0.8, eSpill * (0.35 + 0.8 * sN + 0.35 * eN));
              float peb = smoothstep(0.07, 0.15, abs(gA.g - 0.5)) * smoothstep(0.08, 0.35, eSpill * (0.4 + 0.9 * eN));
              eCov = max(0.75 * sand, 0.92 * peb);
              diffuseColor.rgb = mix(diffuseColor.rgb, gravel * mix(1.0, 0.9, sand), eCov);
            }
          #endif
          // grass: blades and clumps on whatever is left
          float soft = (1.0 - smoothstep(0.3, 0.5, max(rd.r, mk.r))) * (1.0 - smoothstep(0.38, 0.5, rd.b)) * (1.0 - gDeck);
          float green = smoothstep(0.0, 0.06, diffuseColor.g - max(diffuseColor.r, diffuseColor.b) + 0.03);
          float blades = 0.0, bladeK = soft * green * k;
          #ifdef EDGE_BLEND
          if (bladeK > 0.0 || eTuft > 0.0)
          #else
          if (bladeK > 0.0)
          #endif
          blades = texture2D(uDetail, vWxz * vec2(4.3, 1.1)).r * texture2D(uDetail, vWxz.yx * vec2(3.7, 0.9) + 0.37).r;
          diffuseColor.rgb *= mix(1.0, 0.72 + 1.3 * blades, bladeK);
          #ifdef EDGE_BLEND
            if (eTuft > 0.0) {
              // (the photo's own colour there, drawn towards a quiet green where the photo shows the road's grey)
              float gl = dot(g0, vec3(0.333));
              vec3 gc = ${SHARP_EDGE ? 'min(gl, 0.12) * vec3(1.0, 1.05, 0.66) * (0.5 + 1.3 * blades + 0.35 * seN)' : 'mix(g0, gl * vec3(0.92, 1.1, 0.74), 0.45) * (0.72 + 1.3 * blades)'};
              diffuseColor.rgb = mix(diffuseColor.rgb, gc, 0.88 * eTuft);
              eCov = max(eCov, eTuft);
            }
          #endif
          #ifdef RICH_SHEEN
          // (not on whole tarmac away from an edge, where all of this weighs nothing)
          #ifdef EDGE_BLEND
          if (uWoodRect.z > 0.0 && (paved < 1.0 || loose > 0.0 || eLit > 0.0)) {
          #else
          if (uWoodRect.z > 0.0 && paved < 1.0) {
          #endif
            // (the wood's floor over the photo, WOOD at the top: needles, leaves, moss and twigs near the camera, in
            // broad patches of moss, of fallen leaves and of bare needles, the photo's own shade kept on average)
            vec2 wuv = (vWxz - uWoodRect.xy) * uWoodRect.z;
            // (and from the wood's edge out to the track, the mask's green: the litter blown out of the wood, thinner
            // where the open ground's grass is, the photo's shade kept as in the wood)
            vec3 wm3 = texture2D(uWood, wuv).rgb;
            #ifdef TOOME_FLOOR
              // (the park's litter by its own stretches of leaves and grass, not whole in the map's few squares of wood)
              wm3.r = max(wm3.r * (1.0 - tfW), 0.95 * tfW * tfLeaf);
              fWild = min(fWild, 1.0 - 0.9 * tfW);
            #endif
${RIGA ? '            #ifdef FIN_EARTH\n              wm3 = mix(wm3, vec3(0.0, 0.0, 0.85), feLawn);          // (a mown verge is a kept lawn right up to the pines, none of their needles on it)\n            #endif\n' : ''}            vec2 wm = wm3.rg;
            // the open field's floor near the laps, the mask's blue (Martin, 17 Dec 2026: "is there some other nice
            // litter types that could exist also on open grass fields?", "make them look really real life like and
            // beautiful, photorealistic, but still fitting into the surrounding"): broad stretches of last summer's
            // pale thatch, of deeper clover and of fresher sward, bare worn earth in a few places, molehills in rows
            // where moles are, seed heads and the last flowers in some stretches; the field's picture near the camera,
            // in the photo's own shade, its stretches out to where the mask ends
            float mb = wm3.b * uWoodRect.w;
            // (and the grass of the squares players drive most, the city's driven picture, WOOD.drive: the road verges
            // and the fields and lawns beside them; Martin, 17 Dec 2026: "consult the heatmap. check the most driven
            // roads and at least make the edges of these roads get the nice grass?". Its green is how wild: towards the
            // town centre a kept lawn, no bare earth, molehills or flowers)
            // (Rapla has no such picture. It is the last of the 16 a card takes, beside the crowns' one of treeshade.js: there is a place for both since
            // the pools read the scene's own picture of what stands round them (envMap, at the program's head), and none for a further one)
            #ifdef DRIVE_PIC
            if (uDriveRect.z > 0.0) {
              vec2 duv = (vWxz - uDriveRect.xy) * uDriveRect.zw;
              if (duv.x > 0.0 && duv.x < 1.0 && duv.y > 0.0 && duv.y < 1.0) {
                vec2 dv = texture2D(uDrive, duv).rg;
                if (dv.r > mb) { fWild = dv.g; mb = dv.r; }${RIGA ? `
                // (Riga: the picture is of what grows in the whole city, and its blue is where a wood stands, its floor laid there: tools/riga/green.py)
                wm.r = max(wm.r, texture2D(uDrive, duv).b);` : ''}
              }
            }
            #endif
            #ifdef PHOTO_CALM
              // (and a lawn by a street near the camera has the kept field's own blades and thatch)
              if (0.7 * finLawn > mb) { fWild = 0.2; mb = 0.7 * finLawn; }
              mb *= 1.0 - gSand;
            #endif
            float mw = mb * uField * soft * (1.0 - wm.r) * (1.0 - paved) * (1.0 - loose) * (1.0 - gDeck) * (1.0 - ownRoad);
            ${SHARP_EDGE ? `// (the metre outside the tarmac: what the photo smeared to a pale grey there is dry grass, with the field's own blades on it)
            if (seV > 0.0 && paved < 1.0) {
              float vl = dot(diffuseColor.rgb, vec3(0.333)), vg = seV * (1.0 - paved) * (1.0 - loose) * (1.0 - gSand) * (1.0 - smoothstep(0.0, 0.05, diffuseColor.g - max(diffuseColor.b, 0.92 * diffuseColor.r)));
              diffuseColor.rgb = mix(diffuseColor.rgb, min(vl, 0.2) * vec3(1.06, 1.12, 0.66), 0.85 * vg);
              mw = max(mw, 0.8 * seV * uField * soft * (1.0 - paved) * (1.0 - loose) * (1.0 - gDeck) * (1.0 - gSand));
            }` : ''}
            mw *= smoothstep(-0.01, 0.04, diffuseColor.g - diffuseColor.b);     // (grass, green or dry: not a grey yard)
            #ifdef FIN_EARTH
              mw *= 1.0 - feE;
            #endif
            if (mw > 0.0) diffuseColor.rgb = mix(diffuseColor.rgb, fieldLitter(diffuseColor.rgb, vWxz, dist), mw);
            float wo = min(1.0, wm.g * uWoodOpen) * (1.0 - wm.r);
            float wOff = (1.0 - paved) * (1.0 - loose);
            #ifdef EDGE_BLEND
              // (the litter carried on over the gravel and a little onto the tarmac, in patches that thin out)
              wOff = max(wOff, max(max(eTuft, 0.9 * eTufG), max(0.45 * eOnGrav, 0.5 * eLit) * smoothstep(0.25, 0.7, eN + 0.35 * eLit)));
            #endif
            float wd = (wm.r + wo) * wOff * (1.0 - gDeck) * (1.0 - ownRoad) * uWoodRect.w;
            wd *= 1.0 - smoothstep(45.0, 95.0, dist);
            #ifdef FIN_EARTH
              // (bare ground keeps its own look under the trees, a few needles on it, and no litter lies on a mown lawn)
              wd *= (1.0 - ${TAPA ? '1.0' : 'mix(0.3, 0.9, feV)'} * feE) * (0.25 + 0.75 * max(fWild, wm.r));
            #endif
            gLitter = min(1.0, wd);
            if (wd > 0.0) {
              vec3 fa = texture2D(uWoodFloor, vWxz / 4.0).rgb, fb = fa;
              if (G_FINE) fb = texture2D(uWoodFloor, mat2(0.8, 0.6, -0.6, 0.8) * vWxz / 6.7 + 0.31).rgb;
              #ifdef TOOME_FLOOR
                if (tfS > 0.0) {
                  // (a bank: the floor's picture laid on it from the side)
                  float tx = smoothstep(0.35, 0.65, abs(tfN.x) / max(abs(tfN.x) + abs(tfN.z), 1e-3));
                  vec3 fs = mix(texture2D(uWoodFloor, vec2(vWxz.x, vWy) / 4.0).rgb, texture2D(uWoodFloor, vec2(vWxz.y, vWy) / 4.0 + 0.23).rgb, tx);
                  fa = mix(fa, fs, tfS); fb = mix(fb, fs, 0.8 * tfS);
                }
              #endif
              vec3 fl = mix(fa, fb, 0.35) / uWoodMean;
              float pk = texture2D(uDetail, vWxz * 0.0042 + 0.13).r * 2.0 - 1.0, pk2 = 0.5;
              if (G_FINE) pk2 = texture2D(uDetail, vWxz * 0.0019 + 0.71).r * 2.0 - 1.0;
              vec3 tintW = mix(vec3(1.0), vec3(0.8, 1.12, 0.62), smoothstep(0.55, 0.85, pk)) * mix(vec3(1.0), vec3(1.25, 0.95, 0.62), smoothstep(0.6, 0.9, pk2));
              // the photo's own shade, the litter's own colour: under the crowns the photo is a dark violet-blue, and
              // multiplied by it the litter read lilac
              vec3 LW = vec3(0.2126, 0.7152, 0.0722);
              vec3 own = fl * uWoodMean * clamp(dot(diffuseColor.rgb, LW) / dot(uWoodMean, LW), 0.35, 2.2);
              // (out in the open the grass's own colour shows through more: the litter's pattern over it, less of its brown)
              float ow = wo / max(wm.r + wo, 1e-3);
              diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb * clamp(fl, 0.0, 3.0), own, mix(0.75, 0.4, ow)) * tintW, mix(0.85, 0.75, ow) * wd);
            }
          }
          #endif
          #ifdef RICH_SHEEN
          if (uGreenAmt + uGreenVary > 0.0) {
            // (greener grass round a place, GREEN at the top)
            float gw = (1.0 - smoothstep(uGreenAt.z, uGreenAt.w, length(vWxz - uGreenAt.xy))) * soft * (1.0 - paved) * (1.0 - loose) * (1.0 - gDeck);
            gw *= smoothstep(-0.02, 0.03, diffuseColor.g - diffuseColor.b);        // (grass, green or dry: not a grey yard)
            if (gw > 0.0) {
              vec3 LG = vec3(0.2126, 0.7152, 0.0722);
              float gp = texture2D(uDetail, vWxz * 0.0013 + 0.37).r;               // (in broad patches, a little more and less)
              vec3 gt = vec3(${GREEN_TINT[0]}, ${GREEN_TINT[1]}, ${GREEN_TINT[2]});
              float gl = dot(diffuseColor.rgb, LG);
              diffuseColor.rgb = mix(diffuseColor.rgb, gt * gl / dot(gt, LG), min(1.0, uGreenAmt * gw * (0.6 + 0.55 * gp)));
              // (and the turf's own variety: soft pastel patches of a few metres, lilac, warm straw, cool sage,
              // each at the grass's own brightness, GREEN.vary)
              if (uGreenVary > 0.0) {
                float vA = texture2D(uDetail, vWxz * 0.0011 + 0.29).r * 2.0 - 1.0, vB = texture2D(uDetail, vWxz.yx * 0.0007 + 0.83).r * 2.0 - 1.0;
                float vC = texture2D(uDetail, vWxz * 0.0026 + 0.57).r * 2.0 - 1.0;   // (the sheet's texels 3.5, 5.6 and 1.5 m)
                float lil = smoothstep(0.45, 0.8, vA + 0.25 * vC), warm = smoothstep(0.5, 0.85, vB - 0.2 * vC), sage = smoothstep(0.55, 0.85, -vA + 0.3 * vB);
                vec3 vt = vec3(1.0) + lil * vec3(0.16, -0.16, 0.26) + warm * vec3(0.18, 0.03, -0.25) + sage * vec3(-0.12, 0.05, 0.07);
                gl = dot(diffuseColor.rgb, LG);
                vec3 vc = diffuseColor.rgb * vt;
                diffuseColor.rgb = mix(diffuseColor.rgb, vc * gl / max(dot(vc, LG), 1e-4), min(1.0, uGreenVary * gw));
              }
            }
          }
          #endif
          diffuseColor.rgb *= mix(0.55, 1.0, mk.g);                 // contact shadow along walls
          ${LOWLIGHT ? `// (the levels without the corner shade: its broad part beside a wall, and on the light page the shade at a stem's, a hedge's, a fence's foot; src/world/lowlight.js)
          diffuseColor.rgb *= 1.0 - uLowC * (1.0 - gSpan) * max(0.17 * (1.0 - mk.g), ${FEET_LEAN ? `0.3 * (1.0 - smoothstep(0.0, 1.3, mk.a * ${FOOT_M.toFixed(1)}))` : '0.0'});` : ''}
          #ifdef FEET
            // (where things meet the ground: feet.js at its top says what of. In metres: fW to the nearest wall, fT to the
            // nearest stem, hedge, fence or post, each made ragged by the noise; all of it nothing past 1.9 m and 120 m)
            float fW = mk.g * ${FOOT_M.toFixed(1)}, fT = mk.a * ${FOOT_M.toFixed(1)};
            float ftK = uFeet * (1.0 - gSpan) * (1.0 - smoothstep(60.0, 120.0, dist));
            if (min(fW, fT) < 1.9 && ftK > 0.0) {
              float ftN = 0.0;
              if (G_FINE) ftN = texture2D(uDetail, vWxz * 0.31 + 0.23).r * 1.2 + texture2D(uDetail, vWxz.yx * 1.13 + 0.61).r * 0.8 - 1.5;
              float ftS = (1.0 - paved) * (1.0 - loose) * (1.0 - gSand) * (1.0 - 0.9 * gLitter);    // (soft ground: grass or earth; a wood's floor has its own litter)
              #ifdef TOOME_FLOOR
                ftS *= 1.0 - 0.6 * tfW;
              #endif
              float ftL = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
              vec3 ftT = diffuseColor.rgb / max(ftL, 0.01);       // (half its own tint: on a lilac square the grass's straight green stood out as yellow)
              ftL = min(0.14, ftL);                                // (the photo's own shade, never paler than lit grass)
              // the grass no mower reaches, out to some 1.3 m: the field's own blades (uMeadow) with their gaps, greener
              float ftG = ftS * (1.0 - smoothstep(0.8, 1.6, min(fW + 0.25, fT) + 1.3 * ftN));
              if (!G_FINE) diffuseColor.rgb = mix(diffuseColor.rgb, ftL * mix(vec3(0.95, 1.12, 0.45), ftT, 0.5), 0.5 * ftG * ftK);       // (the light form: its colour, not its blades)
              else if (ftG > 0.0) {
                float gr = dot(texture2D(uMeadow, vWxz / 1.7 + 0.37).rgb, vec3(0.2126, 0.7152, 0.0722)) / max(dot(uMeadowMean, vec3(0.2126, 0.7152, 0.0722)), 0.004);
                diffuseColor.rgb = mix(diffuseColor.rgb, ftL * mix(vec3(0.95, 1.12, 0.45), ftT, 0.5) * clamp(gr * gr * 1.25, 0.12, 2.1), 0.8 * ftG * ftK);
              }
              // old leaves, needles and bare earth at a stem's or a fence's foot, less along a wall (the wood floor's litter)
              float ftE = ftS * (1.0 - smoothstep(0.3, 0.95, min(fW + 0.45, fT) + 1.0 * ftN));
              if (ftE > 0.0 && G_FINE) {
                vec3 le = clamp(texture2D(uWoodFloor, vWxz / 2.3).rgb / max(uWoodMean, vec3(0.004)), 0.0, 2.6);
                diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(1.12, 0.98, 0.66), ftT, 0.3) * (0.72 * ftL + 0.016) * le, 0.8 * ftE * ftK);
              }
              // dirt blown to a wall's or a post's foot on what is paved
              float ftD = max(paved, loose) * (1.0 - smoothstep(0.1, 0.65, min(fW, fT + 0.1) + 0.9 * ftN));
              diffuseColor.rgb *= mix(vec3(1.0), vec3(0.66, 0.61, 0.54), 0.75 * ftD * ftK);
              // and the shade in the corner itself (a wall has its own, above)
              diffuseColor.rgb *= 1.0 - 0.34 * ftK * (1.0 - smoothstep(0.0, 1.3, fT));
            }
          #endif
          gWet = paved * (1.0 - 0.6 * stone) * (1.0 - 0.5 * fine) * (0.55 + 0.9 * (dB - 0.5));   // damp asphalt, patchy
          #ifdef RICH_SHEEN
            gWet = max(gWet, gGrDamp * loose);        // (the gravel's damp packed patches: a faint sheen, no water)
            if (mk.b > 0.0 && uShore > 0.0 && gSpan < 0.5) {   // (not on a bridge's top: the water is under it)
              // (a pond's or the river's bank, SHORE at the top: metres from the water's line, + into it; a ragged band
              // of wet, darker, earthier ground out to some 2.5 m, and under the water a dark green silt)
              float shM = (mk.b - 0.5) * 8.0;
              float shN = texture2D(uDetail, vWxz * 0.23 + 0.13).r + texture2D(uDetail, vWxz.yx * 0.061 + 0.7).r - 1.0;
              float bank = smoothstep(-2.8, -0.15, shM + 1.3 * shN) * (1.0 - paved) * uShore;
              float bed = smoothstep(-0.2, 1.4, shM) * uShore;
              float shL = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
              diffuseColor.rgb = mix(diffuseColor.rgb, shL * vec3(0.92, 1.06, 0.62), 0.5 * bank) * (1.0 - 0.42 * bank);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.03, 0.042, 0.022) * (0.8 + 0.4 * dB), 0.85 * bed);
              gWet = max(gWet, 0.5 * smoothstep(-1.2, -0.1, shM) * (1.0 - bed) * uShore);     // (a faint sheen at the line only: more caught the sun as a pale blot)
            }
          #endif
          #ifdef RICH_SHEEN
            #ifdef GRIT
            gTar = paved * (1.0 - 0.6 * stone) * 1.24${GLINT ? '' : ' * mix(gTop, 1.0, stone)'};         // (the sun's streak: on the stones' tops, not between them${GLINT ? ', by gShine below' : ''})
            #else
            gTar = paved * (1.0 - 0.6 * stone) * (0.75 + 0.5 * grain) * (0.8 + 0.4 * dB);         // (the sun's streak: on all the tarmac, its grain glinting)
            #endif
            // (a thin film over all the tarmac, the look's \`film\`, and the evening's dew on the grass, \`dew\`)
            gFilm = paved * ${RAIN ? '(1.0 - 0.6 * stone)' : 'mix(1.0, uPave, stone)'} * (0.6 + 0.8 * (grain - 0.5));
            #ifdef TLN_STONE
              gFilm *= gSett; gTar *= gSett;${SETTS ? ' gWet *= gSett;' : ''}           // (a stone's top shines, its joints do not)
            #endif
            gDew = soft * green * (1.0 - paved);
            #ifdef EDGE_BLEND
              gWet *= 1.0 - eCov; gTar *= 1.0 - eCov; gFilm *= 1.0 - eCov;
              #ifdef GRIT
              gLean *= 1.0 - eCov;${GLINT ? ' gBare *= 1.0 - eCov;' : ''}
              #endif
            #endif
${RAIN ? RAIN_GLSL.replaceAll('RAIN_TOP', TLN_STONE ? 'clamp(mix(grain, gSett, stone), 0.0, 1.0)' : 'grain') : `            if (uDampRect.z > 0.0) {
              // (damp patches and puddles, DAMP at the top)
              vec2 duv = (vWxz - uDampRect.xy) * uDampRect.z;
              duv.y *= uDampAsp;            // (a picture higher or wider than it is square: Tallinn's, 2048 by 1024)
              if (duv.x > 0.0 && duv.x < 1.0 && duv.y > 0.0 && duv.y < 1.0) {
                vec4 dm = texture2D(uDamp, duv);
                float wet = dm.r * uDampRect.w;
                // (the noises where something is damp alone: a town's page has the racing line's gloss in this picture and no water)
                float brk = 0.0, pudCut = 0.0;
                if (max(wet, dm.b * uGrav * loose) > 0.0) brk = 0.6 * (texture2D(uDetail, vWxz * 0.0035 + 0.4).r * 2.0 - 1.0) + 0.4 * (texture2D(uDetail, vWxz * 0.013).r * 2.0 - 1.0);
                float damp = smoothstep(0.1, 0.5, wet * (0.6 + 0.8 * brk)) * paved * (0.75 + 0.5 * dB);
                float pool = smoothstep(0.5, 0.56, wet * (0.45 + 1.1 * brk) - 0.25 * (grain - 0.75)) * paved;
                // (the grass's puddles, the look's puddle; fewer of them with pudamt: whole puddles go, the broad noise
                // deciding which, before the rest shrink)
                if (dm.g > 0.0 && uPudN < 1.0) pudCut = (1.0 - uPudN) * (0.45 + 0.6 * texture2D(uDetail, vWxz * 0.0047 + 0.61).r);
                float pud = smoothstep(0.35 + pudCut, 0.6 + pudCut, dm.g) * min(1.0, uPud) * (1.0 - paved);
                // (the tyres' wakes, WAKE_GLSL above: the water parted where a wheel went through, closing up again)
                float gdw = dm.b * uGrav * loose;
                if (pool + pud + gdw > 0.02 && vWxz.x > uWakeBox.x && vWxz.x < uWakeBox.z && vWxz.y > uWakeBox.y && vWxz.y < uWakeBox.w) {
                  wakeAt(vWxz);
                  pool *= 1.0 - 0.85 * gWk; pud *= 1.0 - 0.85 * gWk;
                }
                gPool = pool; gPud = pud; gDampC = damp;
                // (the supermoto loop's gravel, the picture's blue, the look's gravel: damp and darker in broad
                // patches, and water standing in its hollows, muddy and a mirror as the grass's puddles are)
                float gd = dm.b * uGrav * loose;
                if (gd > 0.0) {
                  float gdamp = smoothstep(0.08, 0.45, gd * (0.7 + 0.6 * brk));
                  float gpool = smoothstep(0.5, 0.58, gd * (0.75 + 0.5 * brk) - 0.2 * (grain - 0.75)) * (1.0 - 0.85 * gWk);
                  diffuseColor.rgb *= 1.0 - 0.42 * gdamp;
                  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.06, 0.045, 0.04), 0.85 * gpool);
                  gPud = max(gPud, gpool);
                  gWet = max(gWet, 1.6 * gdamp * (1.0 - gpool));
                }
                // (the film on the racing line, where the damp picture has none, against the rest: the look's line)
                gFilm *= mix(uLine, 1.0, smoothstep(0.02, 0.3, dm.r));
                diffuseColor.rgb *= (1.0 - 0.5 * damp) * (1.0 - 0.6 * pool);
                diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.045, 0.036, 0.05), 0.88 * pud);
                gWet = mix(gWet, 3.4, damp) * (1.0 - max(pool, pud));
                gWet = max(gWet, 2.6 * gWk);          // (the ground the water was pushed off: dark and glossy wet)
                diffuseColor.rgb *= 1.0 - 0.45 * gWk;
                gTar *= 1.0 + 1.6 * damp;
                // (the gloss and the sun's streak less on the worn racing line, the look's lgloss: Martin, 15 Dec 2026,
                // in Tartu "on the track the ideal line less glossyness slider would also be perfect"; 1 as before)
                float offLine = smoothstep(0.02, 0.3, dm.r);
                gWet *= mix(uLineGloss, 1.0, offLine); gTar *= mix(uLineGloss, 1.0, offLine);
              }
            }`}
            ${SETTS ? `// (water in a sunk cover's dip)
            if (sWet > 0.0) { gPool = max(gPool, 0.9 * sWet * stone); gWet *= 1.0 - 0.8 * sWet * stone;${RAIN ? ' gMirK = max(gMirK, gPool);' : ''} }` : ''}
          #endif
          ${LEAN_DAMP ? `vec2 duv = (vWxz - uDampRect.xy) * uDampRect.z * vec2(1.0, uDampAsp);
          if (uDampRect.z > 0.0 && duv.x > 0.0 && duv.x < 1.0 && duv.y > 0.0 && duv.y < 1.0) {
            vec4 dm = texture2D(uDamp, duv);
            float gd = dm.b * uGrav * loose, wet = max(dm.r * uDampRect.w * paved, gd);
            if (max(wet, dm.g) > 0.02) {
              float brk = texture2D(uDetail, vWxz * 0.0045 + 0.4).r * 2.0 - 1.0;
              lDamp = smoothstep(0.1, 0.5, wet * (0.6 + 0.8 * brk));
              lPool = max(smoothstep(0.42, 0.62, wet * (0.6 + 0.9 * brk) - 0.25 * (grain - 0.75)), smoothstep(0.3, 0.75, dm.g + 0.3 * (dB - 0.5)) * min(1.0, uPud) * (1.0 - paved));
              diffuseColor.rgb *= 1.0 - 0.45 * lDamp;
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.05, 0.04, 0.05), 0.8 * lPool);
            }
          }` : ''}
        #endif`)
      // (each stone's top leans its own way, so the low sun lights them one by one; in the shade they keep their greys alone)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        #if defined( USE_MASK ) && defined( GRIT )
          if (gLean.x != 0.0 || gLean.y != 0.0) normal = normalize(normal + 1.2 * (viewMatrix * vec4(gLean.x, 0.0, gLean.y, 0.0)).xyz);
        #endif`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        #ifdef USE_MASK
          vec3 wV = normalize(cameraPosition - vec3(vWxz.x, vWy, vWxz.y));
          float fres = pow(1.0 - clamp(wV.y, 0.0, 1.0), 5.0);
          vec3 wR = reflect(-wV, vec3(0.0, 1.0, 0.0));
          float sunUp = max(dot(wR, uSunDir), 0.0);
          vec3 skyRef = mix(vec3(0.62, 0.36, 0.78), vec3(1.0, 0.52, 0.45), pow(sunUp, 3.0));
          ${LEAN_DAMP ? `if (lDamp + lPool > 0.02) {
            float lF = 1.0 - clamp(wV.y, 0.0, 1.0); lF *= lF * lF;
            vec4 lE = textureLod(uPoolEnv, wR, lPool > 0.5 ? 1.0 : 3.0);
            totalEmissiveRadiance += 0.45 * lE.rgb * uPoolGain * max(lPool * (0.16 + 0.5 * lF), lDamp * (0.04 + 0.36 * lF));
          }` : ''}
          #ifdef RICH_SHEEN
            float gFlat = 1.0 - clamp(wV.y, 0.0, 1.0), gF3 = gFlat * gFlat * gFlat;
            // (the tarmac's mirror broken by its stones, the look's rough: his picture of wet coarse tarmac, the
            // mirror kept on the stones' tops and lost between them)
            // (read only where a pool stands or the film lies, the tarmac: six reads that all the grass paid for, the
            // night of 19 Dec 2026)
            float stones = 1.0, patches = 1.0;
            float wetC = clamp(max(gPool, gDampC), 0.0, 1.0);
            if (gPool > 0.0 || uFilm * gFilm > 0.0) {
            #ifdef GRIT
            // (the mirror on the stones' tops, 0.235 of it in all as the noise sheet's four reads left)
            float gSp = 0.235 * gTop;
            #else
            // (each read's mean from where its grains are under a pixel, farFade at the top: 1 and 3 cm grains some 10 m off)
            float pA = 0.5, pB = 0.5, bA = 0.5, bB = 0.5, pk1 = farFade(0.04), pk2 = farFade(0.016), bk1 = farFade(0.3), bk2 = farFade(0.11);
            if (pk1 > 0.0) pA = mix(0.5, texture2D(uDetail, vWxz * 6.1).r * 2.0 - 1.0, pk1);
            if (pk2 > 0.0) pB = mix(0.5, texture2D(uDetail, vWxz.yx * 15.7 + 0.3).r * 2.0 - 1.0, pk2);
            if (bk1 > 0.0) bA = mix(0.5, texture2D(uDetail, vWxz * 0.83 + 0.6).r * 2.0 - 1.0, bk1);
            if (bk2 > 0.0) bB = mix(0.5, texture2D(uDetail, vWxz.yx * 2.3).r * 2.0 - 1.0, bk2);
            float peb = pA * pB, blot = bA * bB;       // (blot: in blotches of a hand's width, which still show 20 m off)
            float gSp = smoothstep(0.06, 0.42, peb) * smoothstep(0.04, 0.5, blot);
            #endif
            // (and the thin film in broad patches of a few metres, the look's patch; he: "not an even flat mirror, but
            // with some texture and character to it": here the film is gone, there it is half again as strong)
            float pch = 0.02;
            if (G_FINE) pch = texture2D(uDetail, vWxz * 0.0031 + 0.37).r + texture2D(uDetail, vWxz.yx * 0.0012 + 0.11).r - 1.5;
            patches = mix(1.0, 1.5 * smoothstep(-0.12, 0.16, pch), ${RAIN ? 'mix(uPatch, min(1.0, 2.1 * uPatch), gLap)' : 'uPatch'}${GRIT ? ` * (1.0 - 0.75 * gEven${RAIN ? ' * (1.0 - gLap)' : ''})` : ''});
            // (water lies over the stones: where the tarmac is damp or a pool stands, the stones break the mirror a
            // fifth as much; Martin, 17 Dec 2026: "do not let mirror texture (stones) affect damp patches (tarmac) that
            // much. damp/wet patches are above the tarmac", then "i mainly meant the rapla track": the dry towns' film
            // keeps its stones as before)
            stones = mix(1.0, gSp, ${RAIN ? 'mix(uRough, min(1.0, 1.45 * uRough), gLap)' : 'uRough'} * (1.0 - 0.8 * wetC));
            }
            // (dew, the look's dew: the lawn wet in broad patches that mirror faintly as one surface)
            float dewM = 0.0;
            if (uDew * gDew > 0.0) dewM = uDew * gDew * smoothstep(0.42 + 0.45 * (1.0 - uDewN), 0.7 + 0.45 * (1.0 - uDewN), 0.6 * (texture2D(uDetail, vWxz * 0.0041 + 0.2).r * 2.0 - 1.0) + 0.4 * (texture2D(uDetail, vWxz * 0.019).r * 2.0 - 1.0)) * (0.03 + 0.55 * gF3);
            // (the film mirrors as glass does: a twentieth seen from above, nearly all seen flat along the road)
            float gFilmM = uFilm * gFilm * patches * (0.04 + 0.96 * gF3 * gFlat);
#ifdef DRY_CAP
            gFilmM = mix(gFilmM, min(0.1, max(0.0, gFilm * patches) * 0.11 * clamp(gF3 * gFlat, 0.0, 1.0) * clamp(uFilm, 0.0, 1.0)), uDryK);
#endif
            float gMir = max(max(gPud * (0.3 + 0.7 * gF3), dewM), stones * max(gPool * (${RAIN ? '0.09 + 0.91' : '0.3 + 0.7'} * gF3), gFilmM));
            ${SETTS ? 'gMir = max(gMir, gPolish * (0.012 + 0.34 * gF3 * gFlat));      // (setts polished by wheels: setts.js)' : ''}
            ${RAIN ? 'if (uRain > 0.0) gMir *= 1.0 - uWetA.y * mix(1.0, smoothstep(0.0, 0.3, gMirK), gLap);      // (the frame itself is mirrored there: src/wetmirror.js; a dried lap keeps its film)\n            ' : ''}if (gMir > 0.0) {
              // (standing water: the picture round the car, faintly rippled; more of it the flatter it is seen)
              vec3 rr = wR;
              // (the ripples: water's and dew's; under the dry film on the tarmac nobody sees them for its stones)
              if (G_FINE && max(max(gPool, gPud), max(gDampC, dewM)) > 0.0) rr += vec3(texture2D(uDetail, vWxz * 0.31).r - 0.75, 0.0, texture2D(uDetail, vWxz.yx * 0.29 + 0.5).r - 0.75) * (0.03 + 0.1 * gDew);
              #ifdef TLN_STONE
              rr.xz += gSettN;                // (each stone a little its own way)
              #endif
              rr.xz += gWkN.xy;               // (a wake's ridges and ripples bend what the water mirrors)
              // (with POOL_NO_LAMPS without the lamps and the glowing arrows, which are for the cars' paint: Martin, 15 Dec
              // 2026, "remove reflections of the led lamps and track arrow leds from the tracks puddles and grass puddles",
              // and that evening at Rapla "bring back ... the reflections of the led lights on the ground". Where the
              // picture's cover marks a light, its blurred level instead.)
              vec4 pe = textureLod(uPoolEnv, rr, uFine > 0.5 ? 0.0 : 2.0);
              // (from the round before to this one, as the cars' paint does: ENV_FADE in src/reflect.js)
              if (uPoolFade < 0.999 && uFine > 0.5) pe = mix(textureLod(uPoolPrev, rr, 0.0), pe, uPoolFade);
              #ifdef POOL_NO_LAMPS
              if (pe.a < 0.995 && uFine > 0.5) {
                vec3 ps = textureLod(uPoolEnv, rr, 4.0).rgb;
                if (uPoolFade < 0.999) ps = mix(textureLod(uPoolPrev, rr, 4.0).rgb, ps, uPoolFade);
                pe.rgb = mix(ps * uPoolSoft, pe.rgb, pe.a * pe.a);
              }
              #endif
              totalEmissiveRadiance += pe.rgb * uPoolGain * gMir;
              // (a fresh ridge's froth, faint, and the light caught on the slopes of the ridges and ripples)
              totalEmissiveRadiance += vec3(0.3, 0.29, 0.32) * (0.35 * gWkN.z + 1.4 * length(gWkN.xy)) * gMir;
            }
            ${GLINT ? `
            // (the shine's stones, worked out only where the glow or the streak comes to anything with a stone leaning its way. gT1, gT2: by how much the
            // way half between the eye and the sun is off the most a stone leans, the streak's whole lean and the glow's half of it, as a sine. Until 27 Dec
            // 2026 the lean was added to that way's height, a sine and a cosine together: never under 1, so the two reads were made on every road in sight)
            if (gBare > 0.0) {
              vec3 gHw = normalize(wV + uSunDir);
              float gVh = max(dot(wV, gHw), 0.0), gFlat = length(gHw.xz);
              float gT1 = max(0.0, gFlat - ${LEAN_MOST.toFixed(3)} * gHw.y) * ${(1 / Math.hypot(1, LEAN_MOST)).toFixed(4)}, gT2 = max(0.0, gFlat - ${(LEAN_MOST / 2).toFixed(3)} * gHw.y) * ${(1 / Math.hypot(1, LEAN_MOST / 2)).toFixed(4)};
              if (max(gWet * 1.1 * pow(max(0.0, 1.0 - 2.0 * gT2 * gT2 * gVh * gVh), 90.0), 1.7 * uStreak * gTar * (0.04 + 0.96 * pow(1.0 - gVh, 5.0)) * pow(max(0.0, 1.0 - gT1 * gT1), 40.0)) > 0.003) {
                vec3 gQ = glint(vWxz, gSize, gFoot);
                gShine = mix(1.0, gQ.x, gBare);
                gTip = ${GLINT_LEAN.toFixed(1)} * gBare * gQ.yz;
                sunUp = max(dot(reflect(-wV, normalize(vec3(0.5 * gTip.x, 1.0, 0.5 * gTip.y))), uSunDir), 0.0);
              }
            }` : ''}
            totalEmissiveRadiance += gWet * (skyRef * fres * 0.32 * uGloss${RAIN ? ' * (1.0 - uWetA.y * min(1.0, uRain) * (1.0 - gDried))' : ''} + ${NORTH ? 'mix(uShineRim, uShineMid, pow(sunUp, 90.0))' : 'vec3(1.0, 0.62, 0.42)'} * pow(sunUp, 90.0) * 1.1${GLINT ? ' * gShine' : ''});
          #else
            totalEmissiveRadiance += gWet * (skyRef * fres * 0.32 + vec3(1.0, 0.62, 0.42) * pow(sunUp, 90.0) * 1.1);
          #endif
        #endif`)
      // The sun's streak down the tarmac (see SHEEN at the top): the light thrown back by a rough flat surface, by the
      // direction halfway between the eye and the sun, which draws it out long towards the eye as a real one is, and
      // stronger the flatter one looks along the road. Where the sun's light does not reach (the trees' shadows on the
      // rungs that have shadows: the part of its light that arrived, read back from what the surface was lit with)
      // there is none.
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>${LEAN_PIC && mask ? treeShadeGround('vec3(vWxz.x, vWy, vWxz.y)') : ''}
        #if defined( USE_MASK ) && defined( RICH_SHEEN )
          vec3 gH = normalize(wV + uSunDir);
          float gSun = 1.0;
          // (the long shadows of the woods round the tracks, where the sun's own shadow does not reach: src/world/treeshade.js)
          #ifdef TREE_PIC
          ${TREE_PIC ? treeShadeGround('vec3(vWxz.x, vWy, vWxz.y)') : ''}
          #endif
          #if NUM_DIR_LIGHTS > 0
            float gFull = saturate(dot(normal, directionalLights[0].direction)) * directionalLights[0].color.g * RECIPROCAL_PI * diffuseColor.g;
            gSun = gFull > 0.0001 ? clamp(reflectedLight.directDiffuse.g / gFull, 0.0, 1.0) : 1.0;
          #endif
          // (the dapple: a lit fleck where shade lies round it takes more of the sun, warmer, and the shade there less of the
          // sky, so the leaves' pattern on the road stands out as in a wood; nothing on open ground lit all round. See DAPPLE)
          // (a computer's alone: a phone's program goes without the lines, its card's registers too)
          #if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0 && defined( SHADOWMAP_TYPE_PCF ) && ${TOUCH ? 0 : 1}
          ${DAPPLE_READ}
              float gFl = gSun * gK, gSh = (1.0 - gSun) * gK;
${RIGA ? `              // (Riga: a fleck on a lawn is lit grass, green gold; three times the sun drew it as pale as sand)
              gFl = mix(gFl, min(gFl, 1.0), finLawn);
              reflectedLight.directDiffuse *= mix(vec3(1.0), vec3(0.8, 1.0, 0.55), finLawn * min(1.0, gFl));
` : ''}              reflectedLight.directDiffuse *= (1.0 + 0.9 * gFl) * mix(vec3(1.0), vec3(1.06, 0.98, 0.86), min(1.0, gFl));
              reflectedLight.indirectDiffuse *= 1.0 - 0.32 * gSh;
            }
          }
          #endif
          // (the clouds' shadows: soft broken spots under the low clouds, the sun's light taken out there)
          // (and only where one is near, which each corner says: vCloud)
          if (uDapple.z > 0.0 && vCloud > 0.0) {
            float gCs = vCloud;
            if (uFine > 0.5) {      // (as the corners judged it)
              gCs = 0.0;
              float gNz = texture2D(uDetail, vWxz * 0.0045).r - 0.75;
              for (int i = 0; i < ${CLOUD_SH_N}; i++) {
                vec4 c = uCloudSh[i];
                if (c.w <= 0.0) continue;
                vec2 d = (vWxz - c.xy) / c.z;
                gCs = max(gCs, c.w * smoothstep(1.0, 0.2, dot(d, d) + 0.9 * gNz));
              }
            }
            float gDim = 1.0 - uDapple.z * gCs;
            reflectedLight.directDiffuse *= gDim; reflectedLight.directSpecular *= gDim;
            gSun *= gDim;
          }
          float gFr = 0.04 + 0.96 * pow(1.0 - max(dot(wV, gH), 0.0), 5.0);
          float gHot = pow(max(${GLINT ? '(gH.y + dot(gTip, gH.xz)) / sqrt(1.0 + dot(gTip, gTip))' : GRIT ? 'gH.y + 0.5 * dot(gLean, gH.xz)' : 'gH.y'}, 0.0), 80.0);
          totalEmissiveRadiance += ${NORTH ? 'mix(uShineRim, uShineMid, gHot)' : 'vec3(1.0, 0.6, 0.38)'} * (uStreak * gTar * gSun * gSun * gFr * gHot * 1.7${GLINT ? ' * gShine' : ''});
        #endif`);
    // (and the leaves the trees' shade ends in, before the sun's light is worked out: src/world/treeshade.js)
    if (RICH && mask && TREE_PIC) shader.fragmentShader = leafLights(shader.fragmentShader, 'vec3(vWxz.x, vWy, vWxz.y)');
    // (how wet each pixel is, in the frame's alpha while the frame itself is drawn, less in the haze: src/wetmirror.js)
    if (RAIN && mask) shader.fragmentShader = shader.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
        if (uWetA.x > 0.0 && gMirK > 0.0) gl_FragColor.a = 1.0 - gMirK * ${WET_AIR};`);
  };
  mat.customProgramCacheKey = () => (overview && !mask ? 'ground-overview' : mask ? `ground-tile-mask${RICH ? '-sheen' : ''}` : 'ground-tile');
  return mat;
}

// A raised pavement reaches a step past its map square's border. Built before the next square is in, those corners took the
// far ground's height, metres off (a spike of paving 3 m high at the lap's first corner): they take the border's own.
function borderHeights(world, s, S, tris) {
  for (let k = 0; k < tris.length; k += 3) {
    const x = tris[k], z = tris[k + 2];
    if ((x >= s.x0 && x < s.x0 + S && z >= s.z0 && z < s.z0 + S) || world.ready(x, z)) continue;
    const bx = Math.min(Math.max(x, s.x0), s.x0 + S - 0.01), bz = Math.min(Math.max(z, s.z0), s.z0 + S - 0.01);
    tris[k + 1] += world.heightAt(bx, bz) - world.heightAt(x, z);
  }
}

export function createTerrain(world, renderer, opts) {
  const { meta } = world;
  const group = nearby(new THREE.Group(), true);      // (the far ground's tiles, most of them behind the haze)
  group.name = 'ground';
  const co = meta.coarse;
  const S = meta.sector.size;
  const res = meta.height.res, hn = meta.height.n;
  const hs = meta.height.scale, hoff = meta.height.offset;
  const stride = opts.terrainStride;            // 1 = full 2 m grid, 2 = 4 m grid
  const aniso = Math.min(opts.anisotropy, renderer.capabilities.getMaxAnisotropy());
  const loader = new THREE.TextureLoader();
  const detail = makeDetailTexture();
  FIELD_U.uDetail.value = NOISE.value = detail;
  detail.anisotropy = Math.min(4, aniso);

  // (the far ground's picture: on a computer the packed one, asked for below once the packed tiles' loader is made; a
  // phone's page keeps the JPG, which its shrinker turns into a small copy of its own)
  const packedOverview = opts.packedOverview && meta.ortho?.ktx2 === 1 && !(typeof location !== 'undefined' && /[?&](ktx2|ktxov)=0/.test(location.search));
  // (23 Dec 2026, Martin's pick of ten ideas, "ground photos small first and sharpen them after": the far photo was 1 to 4 MB
  // of the 5 to 9 a start fetches, and a phone made a megapixel of its 13. That megapixel is a file of its own now, a tenth
  // of the size, tools/bake/overview-small.py: all a phone needs, and what a computer starts with until its loading bar is
  // done and `farPhoto` puts the packed one in its place. `?farsmall=0` as before.)
  const small = meta.ortho?.small === 1 && !(typeof location !== 'undefined' && /[?&]farsmall=0/.test(location.search));
  const dressFar = (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t; };
  const bigOverview = () => dressFar(loader.load(`${FAR_BASE}overview.jpg`));
  const smallUrl = `${FAR_BASE}../overview-s.jpg`;
  const smallOverview = () => dressFar(loader.load(smallUrl, undefined, undefined, () => { overview = setFar(bigOverview()); }));
  // (`farHalf`, an older iPhone: half that each way, 1.4 MB of its card for 5.6. Its haze ends at half of everybody's distance, some 160 m
  // in the towns, so what lies past its sharp ground is seen from high up alone; 24 Dec 2026)
  const halfOverview = () => {
    const tex = dressFar(new THREE.Texture()), plain = () => { overview = setFar(smallOverview()); };
    bitmapsFlip().then((ok) => (ok ? fetch(smallUrl).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status)))))
      .then((blob) => createImageBitmap(blob).then((all) => {
        const w = all.width >> 1, h = all.height >> 1;
        all.close?.();
        return createImageBitmap(blob, { resizeWidth: w, resizeHeight: h, resizeQuality: 'medium', imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      })).then((bmp) => { tex.image = bmp; tex.flipY = false; tex.needsUpdate = true; cardOnlyPhoto(tex); }) : Promise.reject(new Error('no bitmaps')))).catch(plain);
    return tex;
  };
  const jpgOverview = () => (!small ? bigOverview() : opts.farHalf ? halfOverview() : smallOverview());
  let overview = packedOverview && !small ? new THREE.Texture() : jpgOverview();
  // another picture of the far ground in the place of the one there is, on everything that wears it
  function setFar(tex) {
    const was = overview;
    matLow.map = coarseMat.map = tex;
    for (const ch of chunks) if (ch.early && ch.early !== true) { ch.early.map = tex; if (ch.early.userData.top) ch.early.userData.top.value = tex; }
    was.dispose();
    return tex;
  }
  const rect = new THREE.Vector4(co.x0, co.z0, co.x1 - co.x0, co.z1 - co.z0);
  const matLow = groundMaterial(overview, detail, rect);

  // ---- far scenery: a coarse mesh under everything. It stands at the picture's far end (backdrop.js), so the
  // detailed sectors always win where they exist.
  // (In tiles of 2 km, so that what is behind the camera is not drawn; at the lower graphics levels every
  // second grid line only: as one mesh it was over a million triangles in every frame, most of the
  // graphics chip's work on a laptop with built-in graphics, Martin 20 Nov. setCoarse picks the grid.)
  const coarseMat = groundMaterial(overview, detail, rect);
  coarseMat.depthWrite = BACKDROP;                  // (behind everything either way: backdrop.js)
  const coarseSets = new Map();                  // grid step (1 or 2) -> its tiles
  // A tile's shape is made the first time it is about to be drawn (userData.fill, src/still.js), and all tiles of a size
  // share one list of triangles: most of a city's far ground lies past the haze's end and is never seen, and
  // Hämeenlinna's 60 tiles held 10 MB of a phone's page for as long as it was open (22 Dec 2026, the round of
  // optimizations; Tallinn's more). Until then a tile is its bounds alone.
  const T = 64;                                  // grid cells per tile side
  const NOTHING = new THREE.BufferAttribute(new Float32Array(0), 3);
  const lines = (n, step) => { const l = []; for (let i = 0; i < n - 1; i += step) l.push(i); l.push(n - 1); return l; };
  const indexes = new Map();                     // "w_h_step" -> the triangles of a tile of w x h corners, every step-th line of them
  function tileIndex(w, h, step) {
    const key = `${w}_${h}_${step}`;
    let a = indexes.get(key);
    if (a) return a;
    const cs = lines(w, step), rs = lines(h, step), idx = new Uint16Array((cs.length - 1) * (rs.length - 1) * 6);
    let q = 0;
    for (let j = 0; j < rs.length - 1; j++) for (let i = 0; i < cs.length - 1; i++) {
      const a0 = rs[j] * w + cs[i], b0 = rs[j] * w + cs[i + 1], c2 = rs[j + 1] * w + cs[i], d = rs[j + 1] * w + cs[i + 1];
      idx[q++] = a0; idx[q++] = c2; idx[q++] = b0;
      idx[q++] = b0; idx[q++] = c2; idx[q++] = d;
    }
    indexes.set(key, (a = new THREE.BufferAttribute(idx, 1)));
    return a;
  }
  // a corner's normal as one mesh of the whole grid would have it, so tiles meet without seams: the mean of the slopes of
  // the triangles round it (each cell's two, cut as tileIndex cuts them; all lie over the same area of the map)
  function cornerNormal(c, r, out, o) {
    const nx = co.nx, nz = co.nz, C = world.coarse, k = r * nx + c, h = C[k];
    const e = c < nx - 1, w = c > 0, s = r < nz - 1, n = r > 0;
    let sx = 0, sz = 0, m = 0;
    if (e && s) { sx += C[k + 1] - h; sz += C[k + nx] - h; m++; }
    if (w && s) { const l = C[k - 1], lb = C[k - 1 + nx], b = C[k + nx]; sx += h - l; sz += lb - l; sx += b - lb; sz += b - h; m += 2; }
    if (e && n) { const t = C[k - nx], tr = C[k - nx + 1], rr = C[k + 1]; sx += tr - t; sz += h - t; sx += rr - h; sz += rr - tr; m += 2; }
    if (w && n) { sx += h - C[k - 1]; sz += h - C[k - nx]; m++; }
    const x = (-sx * hs) / co.res, z = (-sz * hs) / co.res, l = Math.sqrt(x * x + m * m + z * z) || 1;
    out[o] = x / l; out[o + 1] = m / l; out[o + 2] = z / l;
  }
  function coarseTiles(step) {
    const nx = co.nx, nz = co.nz, C = world.coarse, tiles = [];
    for (let r0 = 0; r0 < nz - 1; r0 += T) for (let c0 = 0; c0 < nx - 1; c0 += T) {
      const c1 = Math.min(nx - 1, c0 + T), r1 = Math.min(nz - 1, r0 + T);
      const x0 = co.x0 + c0 * co.res, x1 = co.x0 + c1 * co.res, z0 = co.z0 + r0 * co.res, z1 = co.z0 + r1 * co.res;
      let lo = Infinity, hi = -Infinity;
      for (let r = r0; r <= r1; r++) for (let k = r * nx + c0; k <= r * nx + c1; k++) { const h = C[k]; if (h < lo) lo = h; if (h > hi) hi = h; }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', NOTHING);
      // (its normals said to be there as well: three.js gives a shape without them a program of its own, shaded flat, so every phone's start
      // built the ground's program, the longest there is, once more for tiles that are never drawn that way. 26 Dec 2026)
      geo.setAttribute('normal', NOTHING);
      geo.boundingBox = new THREE.Box3(new THREE.Vector3(x0, lo * hs + hoff, z0), new THREE.Vector3(x1, hi * hs + hoff, z1));
      geo.boundingSphere = geo.boundingBox.getBoundingSphere(new THREE.Sphere());
      const mesh = new THREE.Mesh(geo, coarseMat);
      mesh.matrixAutoUpdate = false;
      farGround(mesh, -8);
      mesh.visible = false;
      // (its square, for the small looks round the car: src/still.js leaves a far one out of them)
      mesh.userData.farGround = [x0, z0, x1, z1];
      mesh.userData.fill = () => {
        const cs = lines(c1 - c0 + 1, step), rs = lines(r1 - r0 + 1, step), w = cs.length, h = rs.length;
        const pos = new Float32Array(w * h * 3), nrm = new Float32Array(w * h * 3);
        for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
          const c = c0 + cs[i], r = r0 + rs[j], o = (j * w + i) * 3;
          pos[o] = co.x0 + c * co.res; pos[o + 1] = C[r * nx + c] * hs + hoff; pos[o + 2] = co.z0 + r * co.res;
          cornerNormal(c, r, nrm, o);
        }
        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        geo.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
        geo.userData.w = w; geo.userData.h = h;
        geo.setIndex(tileIndex(w, h, fastOn && step === 1 ? 2 : 1));
        // (the page's copy let go once on the graphics card, phones: cardonly.js; the heights the car drives on are the
        // map's own, world.coarse)
        cardOnly(geo, { index: false });
      };
      group.add(mesh);
      tiles.push(mesh);
    }
    return tiles;
  }
  let coarseStep = 0;
  function setCoarse(step) {
    if (step === coarseStep) return;
    if (!coarseSets.has(step)) coarseSets.set(step, coarseTiles(step));
    for (const [k, tiles] of coarseSets) for (const m of tiles) m.visible = k === step;
    coarseStep = step;
  }
  setCoarse(opts.coarseStep || 1);
  // At speed (src/speedcut.js) the full grid's tiles draw every second line too, by a second list of triangles over
  // their own corners, one for all tiles of a size: nothing new to send but that, and switching back and forth is free.
  let fastOn = false;
  function setCoarseFast(want) {
    if (!!want === fastOn) return;
    fastOn = !!want;
    for (const m of coarseSets.get(1) || []) { const u = m.geometry.userData; if (u.w) m.geometry.setIndex(tileIndex(u.w, u.h, fastOn ? 2 : 1)); }
  }
  {
    // a wide apron so the horizon is never empty
    const apron = new THREE.Mesh(
      new THREE.CircleGeometry(40000, 48),
      new THREE.MeshLambertMaterial({ color: 0x3f5a3a, depthWrite: BACKDROP }),
    );
    apron.rotation.x = -Math.PI / 2;
    // (under the lowest ground of the map: it lay 6 m under the map's corner, and in Helsinki, whose corner is a hill 13 m
    // up, that was 7 m over the sea and over the camera's feet on the low streets; so near the eye it came out over the
    // road in some frames)
    let low = Infinity;
    for (let i = 0; i < 289; i++) low = Math.min(low, world.coarseHeight(co.x0 + (co.x1 - co.x0) * (i % 17) / 16, co.z0 + (co.z1 - co.z0) * Math.floor(i / 17) / 16));
    apron.position.set((co.x0 + co.x1) / 2, low - 6, (co.z0 + co.z1) / 2);
    farGround(apron, -9);
    group.add(apron);
  }

  // ---- detailed sectors, split into one mesh per orthophoto tile
  const chunks = new Set();
  const xSet = new Set(opts.xTiles ? meta.ortho.x || [] : []);
  const tops = world.vectors.deckTops || {};                     // tiles with a picture of their span tops (decks.js)   // tiles that have an extra-sharp version
  const indexCache = new Map();
  function indexFor(seg) {
    let a = indexCache.get(seg);
    if (!a) {
      const nv = seg + 1;
      // (a whole sector as one tile at full detail is 321 x 321 points, more than a 16-bit index can
      // count: the numbers wrapped round, one row of ground went missing and a sheet of long thin
      // triangles hung across the tile, Martin 22 Nov at the Vasula crossroads)
      const idx = nv * nv > 65535 ? new Uint32Array(seg * seg * 6) : new Uint16Array(seg * seg * 6);
      let q = 0;
      for (let j = 0; j < seg; j++) {
        for (let i = 0; i < seg; i++) {
          const p = j * nv + i, b = p + 1, c2 = p + nv, d = c2 + 1;
          idx[q++] = p; idx[q++] = c2; idx[q++] = b;
          idx[q++] = b; idx[q++] = c2; idx[q++] = d;
        }
      }
      indexCache.set(seg, (a = new THREE.BufferAttribute(idx, 1)));
    }
    return a;
  }
  // The same tile drawn coarser far off (Martin 2026-11-24: lag at the end of Emajõe in a race. Looking back across
  // the river the view held the most ground of the lap, squares of 51 thousand triangles each drawn whole out to
  // 1.5 km). A block of B by B cells is two triangles; along the tile's edges a block takes every point of the edge
  // (a fan round its middle), so it meets a neighbour drawn at any detail without a crack.
  const lodCache = new Map();
  function lodIndex(seg, B) {
    if (B === 1 || seg % B) return indexFor(seg);
    const key = `${seg}/${B}`;
    let a = lodCache.get(key);
    if (a) return a;
    const nv = seg + 1, v = (i, j) => j * nv + i, out = [];
    for (let j0 = 0; j0 < seg; j0 += B) for (let i0 = 0; i0 < seg; i0 += B) {
      const i1 = i0 + B, j1 = j0 + B;
      const top = j0 === 0, bot = j1 === seg, left = i0 === 0, right = i1 === seg;
      if (!top && !bot && !left && !right) { out.push(v(i0, j0), v(i0, j1), v(i1, j0), v(i1, j0), v(i0, j1), v(i1, j1)); continue; }
      // round the block: down its left side, along its bottom, up its right side, back along its top
      const ring = [];
      for (let j = j0; j < j1; j += left ? 1 : B) ring.push(v(i0, j));
      for (let i = i0; i < i1; i += bot ? 1 : B) ring.push(v(i, j1));
      for (let j = j1; j > j0; j -= right ? 1 : B) ring.push(v(i1, j));
      for (let i = i1; i > i0; i -= top ? 1 : B) ring.push(v(i, j0));
      const m = v(i0 + B / 2, j0 + B / 2);
      for (let k = 0; k < ring.length; k++) out.push(m, ring[k], ring[(k + 1) % ring.length]);
    }
    a = new THREE.BufferAttribute(nv * nv > 65535 ? new Uint32Array(out) : new Uint16Array(out), 1);
    lodCache.set(key, a);
    return a;
  }
  // metres from a tile's middle (its near edge 160 to 230 m nearer): blocks of 2, then of 4 (a little either way: no flicker).
  // 420 and 800 since 15 Dec 2026 (600 and 1100 before; ?groundlod=old): measured at the top level in a frame at Tartu's
  // start and by Tallinn's velodrome, the ground was 320 to 350 thousand of 1.2 million triangles, 240 to 260 thousand
  // of them in tiles 300 m and more away, where a 2 m grid of heights is finer than a pixel of the picture (the photo on
  // it is the same picture at any block size). Rapla's haze had them at 300 and 460 for a day before with no change seen.
  const OLD_LOD = typeof location !== 'undefined' && /[?&]groundlod=old/.test(location.search);
  const LOD2_AT = OLD_LOD ? 600 : 420, LOD4_AT = OLD_LOD ? 1100 : 800;
  let LOD2 = LOD2_AT, LOD4 = LOD4_AT;
  // (since 22 Dec 2026 each tile by squares of 16 m, their blocks as large as a pixel allows: groundlod.js. The blocks of a
  // whole tile above are for a tile the velodrome cuts holes in, and ?groundlod=0)
  const lod = createGroundLod({ res, hn, scale: hs, stride, S, grid0: meta.sector.grid0, whole: indexFor });
  let uvAll = null;                                  // (the tiles' places in their pictures, the same for all of a size)

  // Ground mask of a sector, built when the first of its tiles comes close and shared by them.
  const paint = createRoadPainter(world, opts.roadTex || 1024);
  // (the loops over the grid are plain functions: inside a generator the browser runs such loops at half speed)
  // paving the bake found in the aerial photo, beside what the road data has. Thin slivers of it
  // along a road are the wobble of a 1 m grid, not a yard: an opening removes them.
  // (each pass takes the rows j0 to j1, so that maskSteps can stop between bands of rows)
  // (in steps: painting the roads and the passes over the grid are 40 ms a sector together. `gone` says the
  // tile that asked has been unloaded: then nothing is kept and null comes back)
  function* maskSteps(s, gone = () => false) {
    if (s.mask) { s.mask.refs++; return s.mask; }
    if (farSquares.on && jobs.live) { const m = yield* farMask(s, gone); if (m !== undefined) return m; }
    const road = yield* paint.steps(s);
    yield;
    if (gone()) { road.cover.dispose(); road.tone.dispose(); return null; }
    if (s.mask) { road.cover.dispose(); road.tone.dispose(); s.mask.refs++; return s.mask; }
    const sn = meta.surface.n;
    // (the passes over the grid a band of rows at a time, stopping between bands when the step has grown long:
    // as two steps they were 100 to 150 ms each on an old computer, see jobs.late)
    const a = new Uint8Array(sn * sn), b = new Uint8Array(sn * sn), px = new Uint8Array(sn * sn * 4);
    const lost = () => { if (!gone()) return false; road.cover.dispose(); road.tone.dispose(); return true; };
    for (let j = 0; j < sn; j += BAND) { pavingRows(s.S, road.hard, sn, a, j, Math.min(sn, j + BAND)); if (jobs.late()) { yield; if (lost()) return null; } }
    for (let j = 0; j < sn; j += BAND) { erodeRows(sn, a, b, j, j + BAND); if (jobs.late()) { yield; if (lost()) return null; } }
    for (let j = 0; j < sn; j += BAND) { dilateRows(sn, a, b, j, j + BAND); if (jobs.late()) { yield; if (lost()) return null; } }
    yield;
    if (lost()) return null;
    if (s.mask) { road.cover.dispose(); road.tone.dispose(); s.mask.refs++; return s.mask; }
    for (let j = 0; j < sn; j += BAND) { pixelRows(s.D, meta.sdf, a, sn, px, j, Math.min(sn, j + BAND)); if (jobs.late()) { yield; if (lost()) return null; } }
    const src = firstOf4(px, new Uint8Array(sn * sn));
    for (let j = 0; j < sn; j += BAND) { softenRows(sn, px, src, j, j + BAND); if (jobs.late()) { yield; if (lost()) return null; } }
    // (the banks' distances, SHORE at the top: only a sector with water, a few passes of a few ms)
    if (SHORE.value && hasWater(s.S)) {
      const dO = new Uint8Array(sn * sn), dI = new Uint8Array(sn * sn);
      shoreInit(s.S, dO, dI);
      for (let j = 0; j < sn; j += BAND) { chamferDown(sn, dO, dI, j, Math.min(sn, j + BAND)); if (jobs.late()) { yield; if (lost()) return null; } }
      for (let j = sn; j > 0; j -= BAND) { chamferUp(sn, dO, dI, Math.max(0, j - BAND), j); if (jobs.late()) { yield; if (lost()) return null; } }
      if (jobs.late()) { yield; if (lost()) return null; }
      shoreRows(sn, dO, dI, px);
    }
    // (how far the nearest stem, hedge, fence or post is, in the fourth channel: feet.js)
    if (FEET_ON || FEET_LEAN) { yield* feetSteps(s, px, sn, meta.lowres || 0.5, jobs.late, gone); if (lost()) return null; }
    if (s.mask) { road.cover.dispose(); road.tone.dispose(); s.mask.refs++; return s.mask; }
    const tex = new THREE.DataTexture(px, sn, sn, THREE.RGBAFormat);
    tex.magFilter = tex.minFilter = THREE.LinearFilter;
    tex.needsUpdate = true;
    yield;
    if (lost()) return null;
    if (s.mask) { road.cover.dispose(); road.tone.dispose(); s.mask.refs++; return s.mask; }
    // (to the card before anybody is told of it: the water wears it in the very next drawing, and 0.4 megapixels went to
    // the card inside that one, 22 Dec 2026; a phone's page lets its own copy go, 1.6 MB a square)
    jobs.upload(cardOnlyData(tex));
    yield;
    if (lost()) { tex.dispose(); return null; }
    if (s.mask) { tex.dispose(); road.cover.dispose(); road.tone.dispose(); s.mask.refs++; return s.mask; }
    return putMask(s, tex, road);
  }
  function putMask(s, tex, road) {
    const size = opts.roadTex || 1024;
    s.mask = { tex, cover: road.cover, tone: road.tone, kerb: Math.min(0.3, (0.16 * size) / S), x0: s.x0, z0: s.z0, size: S, refs: 1 };
    masked.add(s); world.onGroundMask?.(s.sx, s.sz, s.mask);
    return s.mask;
  }
  // The same with the painting and the passes done in the background (groundfar.js): the page notes the strokes and waits.
  // Undefined: it could not be had that way, the page does it. The square's tiles come one after another, each wanting the
  // mask: the first asks, the others wait for its answer.
  function* farMask(s, gone) {
    while (s.maskAsk) { yield 'wait'; if (gone()) return null; }
    if (s.mask) { s.mask.refs++; return s.mask; }
    const ask = s.maskAsk = {};
    try {
      const { cover, tone } = yield* paint.steps(s, true);
      if (gone() || !s.S) return null;
      const sn = meta.surface.n, grid = s.S.slice(), field = s.D.slice(), feet = FEET_ON || FEET_LEAN ? feetFor(s, sn, meta.lowres || 0.5) : null;
      const a = askSquare({ size: opts.roadTex || 1024, S, x0: s.x0, z0: s.z0, cover, tone, sn, grid, field, sdf: { n: meta.sdf.n, min: meta.sdf.min, max: meta.sdf.max }, shore: SHORE.value > 0, feet },
        [cover.ops.buffer, tone.ops.buffer, grid.buffer, field.buffer, ...(feet ? [feet.trees, feet.bushes, feet.fences, feet.lines].filter(Boolean).map((l) => l.buffer) : [])]);
      while (a.got === undefined) { yield 'wait'; waitedOut(a); if (gone()) { a.dropped = true; if (a.got) { a.got.cover.close(); a.got.tone.close(); } return null; } }
      if (!a.got) return undefined;
      const road = { cover: squareTexture(a.got.cover, true), tone: squareTexture(a.got.tone, false) };
      const tex = new THREE.DataTexture(a.got.px, sn, sn, THREE.RGBAFormat);
      tex.magFilter = tex.minFilter = THREE.LinearFilter;
      tex.needsUpdate = true;
      jobs.upload(cardOnlyData(tex));               // (before anybody is told of it, as above)
      yield;
      // (a jump meanwhile, and the page had it done at once itself)
      if (gone() || s.mask) { tex.dispose(); road.cover.dispose(); road.tone.dispose(); if (gone()) return null; s.mask.refs++; return s.mask; }
      return putMask(s, tex, road);
    } finally { if (s.maskAsk === ask) s.maskAsk = null; }
  }
  // (the sectors whose mask is up, for the water: world.onGroundMask says when one comes or goes)
  const masked = new Set();
  world.eachGroundMask = (fn) => { for (const q of masked) fn(q.sx, q.sz, q.mask); };
  // (things that came by a file of their own after a square's mask was made: feet.js `feetCame`)
  if (FEET_ON || FEET_LEAN) onFeetCame((fn) => {
    for (const s of masked) jobs.add(() => {
      const tex = s.mask?.tex, px = tex?.image.data, n = meta.surface.n;
      if (!px || n !== Math.round(s.x1 - s.x0)) return;
      let some = false;
      fn(s, (ax, az, bx, bz, half) => { some = true; stretch(px, n, s.x0, s.z0, ax, az, bx, bz, half); });
      if (some) { tex.needsUpdate = true; jobs.upload(tex); }
    }, 'feet');
  });
  function releaseMask(s) {
    const m = s.mask;
    if (!m || --m.refs > 0) return;
    masked.delete(s); world.onGroundMask?.(s.sx, s.sz, null);
    m.tex.dispose(); m.cover.dispose(); m.tone.dispose();
    s.mask = null;
  }
  // a tile's corners and their normals (a plain function: inside the generator below its 26,000 corners
  // took up to 11 ms of a frame); c0, r0: its first column and row in the square's heights H
  function tileRows(L, H, x0, z0, c0, r0, nv, j0, j1) {
    const { pos, nor } = L;
    let { y0, y1 } = L;
    for (let j = j0, k = j0 * nv; j < j1; j++) {
      const r = r0 + j * stride, ru = Math.max(r - 1, 0) * hn, rd = Math.min(r + 1, hn - 1) * hn, row = r * hn, z = z0 + j * stride * res;
      for (let i = 0; i < nv; i++, k++) {
        const c = c0 + i * stride, cl = Math.max(c - 1, 0), cr = Math.min(c + 1, hn - 1);
        const dx = ((H[row + cr] * hs + hoff) - (H[row + cl] * hs + hoff)) / ((cr - cl) * res);
        const dz = ((H[rd + c] * hs + hoff) - (H[ru + c] * hs + hoff)) / ((rd - ru) / hn * res);
        const l = Math.sqrt(dx * dx + 1 + dz * dz) / 32767, a = k * 3, b = k * 4;
        const y = H[row + c] * hs + hoff;
        if (y < y0) y0 = y; if (y > y1) y1 = y;
        pos[a] = x0 + i * stride * res; pos[a + 1] = y; pos[a + 2] = z;
        nor[b] = Math.round(-dx / l); nor[b + 1] = Math.round(1 / l); nor[b + 2] = Math.round(-dz / l);
      }
    }
    L.y0 = y0; L.y1 = y1;
  }
  const newLists = (nv) => ({ pos: new Float32Array(nv * nv * 3), nor: new Int16Array(nv * nv * 4), y0: 1e9, y1: -1e9, box: null, ball: null });      // (a normal 16 bits a side, four at a time: 8 bytes a corner for 12)
  function tileBounds(L) {
    const { pos, y0, y1 } = L;
    // (its box and ball here, in one go over the numbers: three.js's own took a vector for each of the 26,000 corners, twice)
    const box = new THREE.Box3(new THREE.Vector3(pos[0], Math.fround(y0), pos[2]), new THREE.Vector3(pos[pos.length - 3], Math.fround(y1), pos[pos.length - 1])), mid = box.getCenter(new THREE.Vector3());
    let far = 0;
    for (let k = 0; k < pos.length; k += 3) { const a = pos[k] - mid.x, b = pos[k + 1] - mid.y, c = pos[k + 2] - mid.z, d = a * a + b * b + c * c; if (d > far) far = d; }
    L.box = box; L.ball = new THREE.Sphere(mid, Math.sqrt(far));
  }
  // the ground of a sector, a tile at a time (each `yield` is a place to stop until the next frame: see jobs.js)
  function* addSectorSteps(s) {
    const H = s.H;
    const tile = S / s.div;
    const per = Math.round(tile / res);         // grid cells per tile
    const seg = per / stride;
    s.chunks = [];
    for (let ty = 0; ty < s.div; ty++) {
      for (let tx = 0; tx < s.div; tx++) {
        // (the raised pavements in this tile first, in steps of their own: they are laid with it below)
        const kt = world.bumpTops ? yield* world.bumpTops(s.x0 + tx * tile, s.z0 + ty * tile, tile) : null;
        if (s.chunks === null || s.H !== H) return;        // unloaded meanwhile
        const x0 = s.x0 + tx * tile, z0 = s.z0 + ty * tile, L = newLists(seg + 1);
        // (a quarter of the rows at a time: whole they were up to 15 ms of one step in Helsinki, 27 Dec 2026)
        for (let j = 0; j <= seg; j += 40) {
          tileRows(L, H, x0, z0, tx * per, ty * per, seg + 1, j, Math.min(j + 40, seg + 1));
          if (jobs.late(4)) { yield; if (s.chunks === null || s.H !== H) return; }
        }
        tileBounds(L);
        const { pos, nor, box, ball } = L;
        const cut = world.groundCuts ? yield* cutGround(world.groundCuts(res * stride), pos, nor, uvFor(seg).array, x0, z0, tile, seg, lod.cells(seg), () => jobs.late(4)) : null;      // (a tunnel's mouth: src/world/groundcut.js)
        if (jobs.late(4)) { yield; if (s.chunks === null || s.H !== H) return; }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.BufferAttribute(cut ? cut.pos : pos, 3));
        geo.setAttribute('normal', new THREE.BufferAttribute(cut ? cut.nor : nor, 4, true));
        geo.setAttribute('uv', cut ? new THREE.BufferAttribute(cut.uv, 2) : uvFor(seg));
        geo.setIndex(cut ? null : indexFor(seg));
        geo.boundingSphere = ball;
        // (the places too, on a phone, but in Tallinn: the velodrome cuts holes in the tiles over its tunnel ramps, src/world/tln/velodroom.js
        // patchHoles, reading them as each level of detail comes on; groundlod.js measures from the heights)
        geo.boundingBox = box; geo.userData.boxed = true;
        cardOnlyAttrs(geo, TALLINN ? ['normal'] : ['position', 'normal']);
        const mesh = new THREE.Mesh(geo, matLow);
        mesh.receiveShadow = true;
        mesh.matrixAutoUpdate = false;
        // (the square it covers: a small look round the car draws the sharp ground only near it, haze.aside in src/still.js)
        const sharp = [x0, z0, x0 + tile, z0 + tile];
        mesh.userData.sharpGround = sharp; groundLate(mesh);
        mesh.userData.ahead = true;                    // (0.8 MB: sent before it is let in, src/warm.js; ten in one frame went to the card in the drawing that first showed them)
        group.add(mesh);
        occlude(mesh);                                 // (left out of the frame wholly behind something: src/occlude.js)
        // bridge spans and tunnel lids in this tile share its material
        const id = `${s.sx}_${s.sz}_${tx}_${ty}`, topRect = tops[id] || null;
        const dg = deckTopGeometry(world, x0, z0, tile, topRect);
        if (dg) {
          const top = new THREE.Mesh(cardOnly(dg), matLow);
          top.receiveShadow = true;
          top.matrixAutoUpdate = false;
          top.userData.sharpGround = sharp; groundLate(top);
          group.add(top);
          occlude(top);                              // (a bridge's span may stand over the tile's box: a box of its own)
          mesh.userData.deck = top;
        }
        // raised pavements on top of the ground (world.addBump with a top): the same look, 10 cm up
        // (their u four over as a span's top, gSpan: a footway over a river is a bridge's, and the banks' silt stays off it)
        if (kt) {
          if (TOOME_PREVIEW) borderHeights(world, s, S, kt);
          const kuv = new Float32Array((kt.length / 3) * 2);
          for (let k = 0, q = 0; k < kt.length; k += 3, q += 2) { kuv[q] = (kt[k] - x0) / tile + 4; kuv[q + 1] = 1 - (kt[k + 2] - z0) / tile; }
          const kg = new THREE.BufferGeometry();
          kg.setAttribute('position', new THREE.Float32BufferAttribute(kt, 3));
          kg.setAttribute('uv', new THREE.BufferAttribute(kuv, 2));
          kg.computeVertexNormals();
          if (kt.smoothFrom !== undefined) smoothNormals(kg, kt.smoothFrom / 3);
          const km = new THREE.Mesh(cardOnly(slimNormals(kg, true)), matLow);
          km.receiveShadow = true;
          km.matrixAutoUpdate = false;
          km.userData.sharpGround = sharp; groundLate(km);
          group.add(km);
          occlude(km, mesh);                         // (10 cm over the tile: inside its box)
          mesh.userData.kerb = km;
        }
        const ch = { seg, B: 1, url: `${BASE}${id}.jpg`, topUrl: topRect ? `${BASE}top/${id}.jpg` : null, top: null, early: null, askedAt: 0, askAt: Infinity, lost: -1, xurl: xSet.has(id) ? `${BASE}x/${id}.jpg` : null, matX: null, xstate: 'none', mesh, sector: s, mask: null, matHi: null, state: 'low', cx: x0 + tile / 2, cz: z0 + tile / 2, half: tile / 2, gone: false };
        s.chunks.push(ch);
        chunks.add(ch);
        if (cut) geo.userData.ownUv = true;
        if (cut && lod.cells(seg) === seg) { geo.setIndex(new THREE.BufferAttribute(cut.squares.get(0), 1)); geo.userData.ownIndex = ch.own = true; }      // (drawn whole: its triangles are its own)
        else lod.add(ch, H, tx * per, ty * per, cut);
        yield;
        if (s.chunks === null || s.H !== H) return;        // unloaded meanwhile
      }
    }
  }
  // (every place in the picture for a tile of seg by seg cells, one list for all of them: 0.2 MB a tile once)
  function uvFor(seg) {
    let a = (uvAll ||= new Map()).get(seg);
    if (a) return a;
    const nv = seg + 1, uv = new Float32Array(nv * nv * 2);
    for (let j = 0, k = 0; j < nv; j++) for (let i = 0; i < nv; i++, k += 2) { uv[k] = i / seg; uv[k + 1] = 1 - j / seg; }
    uvAll.set(seg, (a = new THREE.BufferAttribute(uv, 2)));
    return a;
  }
  // a tile whose triangles another place cuts holes in: drawn as before groundlod.js, its list that place's to change
  function plainTile(ch) { if (!ch.lod || ch.lod.plain) return false; lod.plain(ch); ch.B = 1; ch.mesh.geometry.setIndex(indexFor(ch.seg)); return true; }
  world.plainTile = plainTile;
  function addSector(s) { jobs.run(addSectorSteps(s)); }

  function removeSector(s) {
    for (const ch of s.chunks || []) {
      ch.gone = true;
      chunks.delete(ch);
      group.remove(ch.mesh);
      lod.remove(ch);
      // (its list of triangles and its places in the picture are other tiles' too: they stay on the card)
      if (!ch.mesh.geometry.userData.ownIndex) ch.mesh.geometry.setIndex(null);
      if (!ch.mesh.geometry.userData.ownUv) ch.mesh.geometry.deleteAttribute('uv');
      ch.mesh.geometry.dispose();
      if (ch.mesh.userData.deck) { group.remove(ch.mesh.userData.deck); ch.mesh.userData.deck.geometry.dispose(); }
      if (ch.mesh.userData.kerb) { group.remove(ch.mesh.userData.kerb); ch.mesh.userData.kerb.geometry.dispose(); }
      if (ch.early && ch.early !== true) ch.early.dispose();
      if (ch.matHi) { ch.matHi.map.dispose(); ch.matHi.dispose(); }
      if (ch.top) { ch.top.dispose(); ch.top = null; }
      if (ch.matX) { ch.matX.map.dispose(); ch.matX.dispose(); }
    }
    s.chunks = null;
    if (s.mask) { s.mask.refs = 1; releaseMask(s); }
  }

  // A sharp tile's material is made ready (its shader program built and first used, src/warm.js) before it is put on
  // the tile: swapped in as it was, the first sharp tile after a start or a jump built its program inside a drawing,
  // a wait for the graphics driver in every map spot's first seconds (Tallinn, 29 Nov 2026). Later tiles find it built.
  function* ready(ch, m) {
    let done = false;
    const probe = new THREE.Mesh(ch.mesh.geometry, m);
    probe.receiveShadow = ch.mesh.receiveShadow;       // (part of which program it needs)
    // (what wears it with the tile, a bridge's top and the raised pavement, has lists of another sort: a Mac's driver builds the program once more for each, src/firstdraw.js)
    const all = [probe];
    for (const it of [ch.mesh.userData.deck, ch.mesh.userData.kerb]) if (it) { const p = new THREE.Mesh(it.geometry, m); p.receiveShadow = it.receiveShadow; all.push(p); }
    Promise.all(all.map((p) => warm.ready(p))).then(() => { done = true; }, () => { done = true; });
    for (let k = 0; !done && k < 240 && !ch.gone; k++) yield;
    for (let k = 0; warm.firsts?.waiting > 0 && k < 60 && !ch.gone; k++) yield;      // (and drawn once by its stand-in)
  }
  const setMat = (ch, m) => { ch.mesh.material = m; if (ch.mesh.userData.deck) ch.mesh.userData.deck.material = m; if (ch.mesh.userData.kerb) ch.mesh.userData.kerb.material = m; };

  // ---- hi-res tile streaming around the camera
  // A photo tile for the ground. Where the browser can, the picture is unpacked away from the game's own
  // thread (createImageBitmap) and arrives ready for the graphics card; a plain image is unpacked in the
  // frame that first draws it, 10 to 30 ms a tile, and tiles come several at a time when driving fast.
  // The tiles as KTX2 where the city has them (meta.ortho.ktx2, tools/bake/ortho-ktx2.mjs; ?ktx2=0 the JPGs): turned in a
  // worker into what this card reads packed, 0.7 MB on the card a tile with its mipmaps where a JPG is 5.6 MB, and nothing
  // for the page to unpack or the card to make mipmaps of (Martin, 15 Dec 2026, the first general performance win).
  // The page's copy of the packed levels is let go once they are on the card. A tile that cannot be had that way is
  // fetched as a JPG, and after three such the page asks for JPGs only.
  let ktx = meta.ortho?.ktx2 === 1 && !(typeof location !== 'undefined' && /[?&]ktx2=0/.test(location.search)) ? null : false, ktxFails = 0;
  function ktxLoader() {
    if (ktx === null) {
      try {
        ktx = sharedKtx2(renderer, opts.terrainStride > 1 ? 1 : 2);
      } catch (err) { console.warn('ground photos: no KTX2', err); ktx = false; }
    }
    return ktx;
  }
  function loadPacked(url, done, fail) {
    ktxLoader().load(url.replace(/\.jpg$/, '.ktx2'), (tex) => {
      tex.anisotropy = aniso;
      tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
      // (the packed levels are dropped once sent: only the card's copy is kept, as cardOnlyPhoto does for a bitmap)
      tex.onUpdate = () => { tex.onUpdate = null; for (const m of tex.mipmaps) m.data = null; };
      done(tex);
    }, undefined, fail);
  }
  // The far ground's overview packed too, on a computer (the same evening): Tartu's 3024 x 4292 JPG was 69 MB on the
  // card with its mipmaps and unpacked on the page at start, its 4096 x 4096 KTX2 is 22 (made square in a power of
  // two by tools/bake/ortho-ktx2.mjs: it is read by the world's place, not by its own shape). `?ktxov=0` the JPG.
  let farAsked = false;
  function farPhoto() {
    if (!packedOverview || farAsked) return;
    farAsked = true;
    const put = (tex) => { overview = setFar(tex); };
    const plain = () => { if (!small) put(bigOverview()); };
    if (ktxLoader()) loadPacked(`${FAR_BASE}overview.jpg`, small ? (tex) => jobs.add(function* () { yield* packedSteps(renderer, tex); yield 'frame'; put(tex); }, 'the far photo') : put, plain);
    else plain();
  }
  if (!small) farPhoto();
  function loadPhoto(url, done, fail) {
    if (ktx !== false && ktxLoader()) { 
      // (counted only where the JPG does come: a line that is down says nothing of the packed files)
      loadPacked(url, done, (err) => loadJpg(url, (tex) => {
        if (++ktxFails >= 3 && ktx !== false) { console.warn('ground photos: KTX2 failed three times, JPGs from now on', err); ktx = false; }
        done(tex);
      }, fail));
      return;
    }
    loadJpg(url, done, fail);
  }
  function loadJpg(url, done, fail) {
    const dress = (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = aniso;
      tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
      return tex;
    };
    const plain = () => loader.load(url, (tex) => done(dress(tex)), undefined, fail);
    bitmapsFlip().then((ok) => {
      // (nobody driving, or frames too slow to matter: the plain way, which takes fewer turns of the page)
      if (!ok || !jobs.live) { plain(); return; }
      fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status)))))
        .then((blob) => createImageBitmap(blob, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
        .then((bmp) => {
          const tex = new THREE.Texture(bmp);
          tex.flipY = false;                         // turned over while unpacking: an image bitmap cannot be turned later
          tex.needsUpdate = true;
          tex.addEventListener('dispose', () => bmp.close && bmp.close());
          done(dress(cardOnlyPhoto(tex)));
        }, () => plain());
    });
  }
  let loading = 0;
  const rHi = opts.tileRadius;
  const rPad = opts.tilePad ?? 260;            // (metres past rHi before a sharp tile is let go again)
  // A Finnish city's photos are 640 m wide, an Estonian centre's 160 or 320: a phone, which goes by how far a
  // tile's middle is (380 m, an older iPhone 300), stood on one near its corner, 452 m from its middle, and never asked for
  // it: pale coarse ground under the wheels in much of Helsinki (24 Dec 2026). What a tile is wider than 320 m comes off.
  const wider = (BORN_NEW || HML) && rHi < 500 ? (ch) => Math.max(0, ch.half - 160) : () => 0;
  // Under a place's own haze the sharp ground reaches as far as it is told apart from the far ground and no further
  // (Martin, 23 Dec 2026, of ten ideas for Rapla: "8", smaller ground photos): a computer fetched and held it to 560 m where
  // Rapla's haze ends at 380 and Tartu's at 330, more than half of all its tiles. `rSee` (m to a tile's nearest
  // point) for a camera on the ground, which is what a lap's hold goes by, `rNow` for one as high as it is now. `?groundreach=0` all of it (main.js).
  let rSee = Infinity, rNow = Infinity;
  function setReach(end, now) { rSee = end * 0.9; rNow = Math.max(end, now) * 0.9; }
  // (how far the tile's nearest point is from (x, z), across the ground)
  const nearOf = (ch, x, z) => { const dx = Math.max(0, Math.abs(ch.cx - x) - ch.half), dz = Math.max(0, Math.abs(ch.cz - z) - ch.half); return Math.sqrt(dx * dx + dz * dz); };
  // On a slow line a tile stood as the far ground, a colour every few metres and no road's edge, until its photo of 0.3 MB
  // was in, a second and more each (a jump on 4 Mbit/s: five seconds after the map square had come). There (SLOW_MS without
  // an answer) the tiles near the car are given all that the map itself knows at once, the roads, kerbs, gravel, grass and
  // their grain, over the far photo's colours, and the photo takes its place when it comes; and neither GETTING READY nor
  // DRIVE's bar waits for the photos any more. On a quick line nothing of this happens. `?earlyground=0` never.
  const SLOW_MS = 900, EARLY_R = 330, EARLY = !(typeof location !== 'undefined' && /[?&]earlyground=0/.test(location.search));
  let slowLine = false;
  function early(ch) {
    ch.early = true;
    jobs.add(function* () {
      const out = () => ch.gone || ch.state === 'hi' || ch.early !== true;
      if (out()) { if (ch.early === true) ch.early = null; return; }
      const mask = yield* maskSteps(ch.sector, () => ch.gone);
      if (!mask || ch.gone) return;
      if (ch.mask || out()) { releaseMask(ch.sector); if (out()) return; } else ch.mask = mask;
      for (const t of [mask.cover, mask.tone]) { jobs.upload(t); yield; if (out()) return; }
      const mat = pushBack(groundMaterial(overview, detail, rect, mask));
      yield* ready(ch, mat);
      if (out()) { mat.dispose(); return; }
      ch.early = mat;
      setMat(ch, mat);
    }, 'ground tile, its photo on the way');
  }
  function dropEarly(ch) { if (ch.early && ch.early !== true) ch.early.dispose(); ch.early = null; }
  // (a photo that did not come is asked for again later, 5 s and then twice as long each time, a minute at most: one lost line left the ground
  // pale for the whole visit, 29 Dec 2026)
  const later = (ch) => performance.now() + Math.min(60000, 5000 * 2 ** (ch.lost = Math.min(9, ch.lost + 1)));
  function load(ch) {
    ch.state = 'loading'; ch.askedAt = performance.now();
    loading++;
    // (a tile with span tops brings their own small picture as well, src/world/decks.js; a tile is never sharp without it)
    const both = (done, fail) => loadPhoto(ch.url, (tex) => {
      if (!ch.topUrl) { done(tex, null); return; }
      loadPhoto(ch.topUrl, (top) => done(tex, top), () => done(tex, null));
    }, fail);
    both((tex, top) => {
      loading--;
      if (performance.now() - ch.askedAt < SLOW_MS / 2) slowLine = false;
      const drop = () => { tex.dispose(); if (top) top.dispose(); };
      jobs.add(function* () {
        if (ch.gone) { drop(); return; }
        const mask = yield* maskSteps(ch.sector, () => ch.gone);
        if (!mask || ch.gone) { drop(); return; }
        if (ch.mask) releaseMask(ch.sector); else ch.mask = mask;      // (it may have it already, from `early`)
        // (each picture goes to the graphics card in a frame of its own)
        for (const t of top ? [tex, top, mask.cover, mask.tone] : [tex, mask.cover, mask.tone]) {
          jobs.upload(t);
          yield;
          if (ch.gone) { drop(); return; }
        }
        const mat = pushBack(groundMaterial(tex, detail, null, ch.mask, top));
        yield* ready(ch, mat);
        if (ch.gone) { drop(); mat.dispose(); return; }
        ch.top = top;
        ch.matHi = mat;
        setMat(ch, ch.matHi);
        ch.state = 'hi';
        dropEarly(ch);
      }, 'ground tile');
    }, () => { loading--; ch.state = 'failed'; ch.askAt = later(ch); });
  }
  // extra-sharp version of a tile, swapped in only close to the camera
  function loadX(ch) {
    ch.xstate = 'loading';
    loading++;
    loadPhoto(ch.xurl, (tex) => {
      loading--;
      jobs.add(function* () {
        const off = () => ch.gone || ch.state !== 'hi' || ch.xstate !== 'loading';
        if (off()) { tex.dispose(); if (ch.xstate === 'loading') ch.xstate = 'none'; return; }
        jobs.upload(tex);
        const mat = pushBack(groundMaterial(tex, detail, null, ch.mask, ch.top));
        yield* ready(ch, mat);
        if (off()) { tex.dispose(); mat.dispose(); if (ch.xstate === 'loading') ch.xstate = 'none'; return; }
        ch.matX = mat;
        setMat(ch, ch.matX);
        ch.xstate = 'on';
      }, 'sharp tile');
    }, () => { loading--; ch.xstate = 'failed'; ch.askAt = later(ch); });
  }
  function dropX(ch) {
    if (ch.matX) { setMat(ch, ch.matHi || matLow); ch.matX.map.dispose(); ch.matX.dispose(); ch.matX = null; }
    if (ch.xstate !== 'failed') ch.xstate = 'none';
  }
  // hold: { pts: [[x, z], ...], r } or null. The sharp ground within r of those points (r left out: as far as the
  // camera loads it) is loaded and kept as if the camera were near (the Majoraadi stage on a desktop: the whole stage's ground is ready behind GETTING READY
  // at its start, and nothing new comes onto the graphics card during a run; Martin 26 Nov: "no surprises")
  // hold.lazy: held ground is not fetched for the hold's sake, only kept once the camera has brought it (a lap's ground
  // stays from the first lap on: main.js groundKept)
  let heldWait = 0, nearWait = 0;
  function update(camPos, hold = null, height = 0) {
    const want = [], now = performance.now();
    lod.update(camPos.x, camPos.z, height);
    heldWait = nearWait = 0;
    for (const ch of chunks) {
      ch.d = Math.hypot(ch.cx - camPos.x, ch.cz - camPos.z);
      if (now > ch.askAt) { ch.askAt = Infinity; if (ch.state === 'failed') ch.state = 'low'; if (ch.xstate === 'failed') ch.xstate = 'none'; }
      if (hold && ch.holdFor !== hold) {
        // (as far as the camera loads sharp ground, unless the hold says less: the tiles a drive along the points loads)
        const r = hold.r ?? rHi;
        ch.holdFor = hold;
        ch.held = hold.pts.some(([x, z]) => Math.hypot(ch.cx - x, ch.cz - z) - wider(ch) < r && nearOf(ch, x, z) < rSee);
      }
      const held = !!hold && ch.held;
      if (held && !hold.lazy && ch.state !== 'hi' && ch.state !== 'failed') heldWait++;
      if (EARLY && ch.state !== 'hi') {
        if (ch.state === 'loading' && now - ch.askedAt > SLOW_MS) slowLine = true;
        const near = nearOf(ch, camPos.x, camPos.z);
        if (slowLine && !ch.early && near < Math.min(EARLY_R, rNow)) early(ch);
        else if (ch.early && ch.early !== true && ch.state !== 'loading' && near > EARLY_R + rPad) { setMat(ch, matLow); dropEarly(ch); releaseMask(ch.sector); ch.mask = null; }
        if (near < 200 && ch.early === true) nearWait++;
      }
      const k = ch.own || (ch.lod && !ch.lod.plain) ? ch.B : ch.B === 1 ? (ch.d > LOD2 + 30 ? 2 : 1) : ch.B === 2 ? (ch.d < LOD2 - 30 ? 1 : ch.d > LOD4 + 30 ? 4 : 2) : ch.d < LOD4 - 30 ? 2 : 4;
      if (k !== ch.B) { ch.B = k; ch.mesh.geometry.setIndex(lodIndex(ch.seg, k)); }
      if (ch.xurl) {
        if (ch.state === 'hi' && ch.xstate === 'none' && ch.d < 200 && loading < 4) loadX(ch);
        else if (ch.xstate === 'on' && ch.d > 300) dropX(ch);
      }
      if (ch.state === 'low' && ((ch.d - wider(ch) < rHi && nearOf(ch, camPos.x, camPos.z) < rNow) || (held && !hold.lazy))) want.push(ch);
      else if (ch.state === 'hi' && (ch.d - wider(ch) > rHi + rPad || nearOf(ch, camPos.x, camPos.z) > rNow + rPad) && !held) {
        dropX(ch);
        setMat(ch, matLow);
        ch.matHi.map.dispose();
        ch.matHi.dispose();
        ch.matHi = null;
        if (ch.top) { ch.top.dispose(); ch.top = null; }
        releaseMask(ch.sector);
        ch.mask = null;
        ch.state = 'low';
      }
    }
    // nearest first, a few at a time
    want.sort((p, q) => p.d - q.d);
    for (const ch of want) { if (loading >= 4) break; load(ch); }
  }
  // Coarser ground sooner where a place's own haze hides it (the richer look tried in Rapla, Martin 14 Dec 2026: "5.
  // Coarser ground under the haze: no visible change, but it pays for the rest"): where the haze ends (m; main.js's
  // HAZE). Blocks of 2 from 0.72 of that, of 4 from 1.1 of it, never further out than every place has them and never
  // nearer than 300 and 460 m, where the track's painted lines and kerbs still lie on the ground's own points.
  function setLodHaze(end) {
    LOD2 = Math.min(LOD2_AT, Math.max(300, end * 0.72));
    LOD4 = Math.min(LOD4_AT, Math.max(460, end * 1.1));
  }
  // (pending: pictures on their way, and held ground not sharp yet; held: the tiles the hold keeps)
  return { group, update, lod, addSector, addSectorSteps, removeSector, setCoarse, setCoarseFast, setLodHaze, setReach, farPhoto, pending: () => (slowLine ? nearWait : loading + heldWait), tiles: () => chunks, held: () => [...chunks].filter((ch) => ch.holdFor && ch.held).length };
}

// The triangles from vertex v0 on (a bump's rounded top, world.bumpTops smoothFrom): each corner the mean of the normals of
// the faces that meet there (by position), so a curved bank is shaded smooth, not in facets
function smoothNormals(g, v0) {
  const pos = g.attributes.position.array, nor = g.attributes.normal.array, sum = new Map();
  const key = (i) => Math.round(pos[i] * 200) * 4194304 + Math.round(pos[i + 2] * 200);
  for (let i = v0 * 3; i < pos.length; i += 3) {
    const k = key(i);
    let a = sum.get(k);
    if (!a) sum.set(k, (a = [0, 0, 0]));
    a[0] += nor[i]; a[1] += nor[i + 1]; a[2] += nor[i + 2];
  }
  for (let i = v0 * 3; i < pos.length; i += 3) {
    const a = sum.get(key(i)), l = Math.hypot(a[0], a[1], a[2]) || 1;
    nor[i] = a[0] / l; nor[i + 1] = a[1] / l; nor[i + 2] = a[2] / l;
  }
}
