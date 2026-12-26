// One read of the sun's shadow picture, for every program that has one.
//
// Martin, 26 Dec 2026, of the leaves the trees' shadows end in: "any optimization can be done to decrease the cost on graphics card?". Chrome, Edge and Firefox on
// Windows draw by Direct3D, whose compiler lets no read into an `if` that has to ask the pixels beside it how fine it should be: it takes such a read out and does it for every
// pixel, whatever the `if` says. three.js reads the shadow that way, so on Windows each pixel of each lit thing took the five reads (seven in Finland), the houses across the river
// too, where `src/sunbox.js` says "none of it is read outside that". The shadow's picture has one size alone, so there is nothing to ask: a read that says so itself
// (its slopes 0) is the same to the bit and stays inside its `if`. (textureLod does not do: Chrome's translator makes the asking kind of it for a shadow's
// picture; of slopes it makes SampleCmpLevelZero.) Other systems keep the plain read, which they skip by themselves.
// No Windows card was at hand: that it is the same picture was seen here by `?shadowread=1`, what it saves there was not. `?shadowread=0` the plain read everywhere.
const pick = typeof location === 'undefined' ? null : /[?&]shadowread=([01])/.exec(location.search);
export const OWN_SLOPES = pick ? pick[1] === '1' : typeof navigator !== 'undefined' && /Windows/.test(navigator.userAgent);
// map: the picture's name in the program; at: a vec3, the place in it and the depth held against it
export const shadowRead = (map, at) => (OWN_SLOPES ? `textureGrad( ${map}, ${at}, vec2( 0.0 ), vec2( 0.0 ) )` : `texture( ${map}, ${at} )`);
