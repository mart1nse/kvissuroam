// The pattern a pass begins its looks by, pixel by pixel, where what it finds is evened out over the frames (the corner shade, the soft edge of the sun's shadow, the wet street's mirror,
// the last half step of a kept colour). It is the usual noise for it, whose neighbours differ well, but it has streaks up to the right, and as long as only its start went on from frame to
// frame those streaks stood in the same place for good: fine diagonal lines over a car's paint, on walls and on a shadow's edge (Martin, 1 Jan 2027, with a finger on the GT3 RS's rear: "also these
// diagnoal lines. I have seen those in quite a few other places too, review"). So its streaks lie another of four ways in each frame, and over the frames there are none.
// `k` is a uniform vec3 (x, y: the way, z: where it begins), `turned(v, no)` sets it for frame `no`. It costs nothing. `?turnpattern=0` one way, as before.
const A = 0.06711056, B = 0.00583715, WAYS = [[A, B], [-B, A], [A, -B], [B, A]];
const TURNS = typeof location === 'undefined' || !/[?&]turnpattern=0/.test(location.search);
export const pattern = (k, at = 'gl_FragCoord.xy') => `fract(52.9829189 * fract(dot(${at}, ${k}.xy)) + ${k}.z)`;
export function turned(v, no) { const w = WAYS[TURNS ? no & 3 : 0]; v.x = w[0]; v.y = w[1]; v.z = (no * 0.618034) % 1; return v; }
export const still = () => ({ x: A, y: B, z: 0 });
