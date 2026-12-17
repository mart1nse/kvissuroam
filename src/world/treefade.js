// A tree turning from its leafy form to its far one (the flat picture or the far views, impostor.js) dissolves over a few
// metres instead of changing in one frame, and each tree turns at a distance of its own (Martin, 17 Dec 2026, with a
// recording of the Toomemägi lap: "the tree shades etc and trees changing is failry quick and I would say a bit too
// sudden steps? any ways to smoothen all of this out?", then of the five ideas "do em all?").
// - Each tree's switch is JIT of the distance nearer or further, by a number of its own from where it stands, so the
//   trees at one distance do not all turn together as a ring.
// - Over BAND of that distance round it both forms are drawn, each leaving out the pixels the other draws by one
//   pattern fixed on the screen, the leafy one fewer the further the tree is. Both programs cut their leaves out of
//   the picture already (alphaTest), so a `discard` more costs nothing a pixel; what it costs is the two forms of the
//   few trees inside the band, some 5 % of a wood's leafy trees.
// - A deep tree that is left out past its distance while the camera is low (TIER3) goes over FAR3 m the same way.
// No program more: lines in the trees' own programs. The pool of leafy trees reaches DISSOLVE_OUT of the distance
// (scenery.js). `?treefade=0` the old way, a tree turning at once at the one distance.
const ON = !(typeof location !== 'undefined' && /[?&]treefade=0/.test(location.search));
const JIT = ON ? 0.06 : 0, BAND = ON ? 0.12 : 0, FAR3 = ON ? 8 : 0;
export const DISSOLVE_OUT = 1 + JIT + BAND / 2;
const f = (x) => x.toFixed(3);

// (vertex: dCam, tierNear, root and uLod known; sets vDis.x, 0 at the band's near edge to 1 at its far one, and says
// where the tree's switch is, tL, and the band's half width, tB)
export const DIS_VERT = `
        float tJit = fract(sin(dot(floor(root.xz * 2.0), vec2(41.3, 289.1))) * 43758.5453);
        float tL = uLod * tierNear * (1.0 + ${f(JIT)} * (2.0 * tJit - 1.0));
        float tB = ${f(BAND / 2)} * tL;
        vDis = vec2((dCam - (tL - tB)) / max(2.0 * tB, 1e-3), -1.0);`;
// (the deep trees' own: vDis.y 0 at their distance, t3, to 1 FAR3 m on)
export const dis3 = (t3) => ON ? `vDis.y = (dCam - ${t3}) / ${f(FAR3)};` : '';
export const FAR3_M = FAR3;
// (fragment: the pattern, one number for each pixel of a block of the screen, and what each form leaves out)
const PATTERN = 'fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))))';
export const DIS_FRAG_NEAR = ON ? `{ float dz = ${PATTERN}; if (dz < vDis.x) discard; }\n` : '';
export const DIS_FRAG_FAR = ON ? `{ float dz = ${PATTERN}; if (dz >= vDis.x || dz < vDis.y) discard; }\n` : '';
