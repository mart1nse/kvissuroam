// How far apart on the ground two neighbouring pixels may be said to lie.
//
// Martin, 2 Jan 2027, his Xiaomi 17T in Tapa: "Quite a bit of flickering". In his recordings short dark dashes came and went on road and paving, two pixels high,
// along the slanted edges of the ground's triangles, others in every frame. A program that says for itself how coarse a copy of a picture it reads (rLod in
// terrain.js) works that out of the step from a pixel to its neighbour (dFdx), and along a triangle's edge that phone's card gives steps many times too long: the
// road's picture was read from its smallest copy there, the road was gone and the dark photo under it showed. The test machine never does it; made to (the step a
// thousand times too long in some blocks of 2 x 2 pixels) it draws the very same dashes.
//
// So a step is held against what the place allows: the eye's distance, a pixel's angle and how flat the surface is looked at. One that is longer than that is taken
// for one as long as the place says. A few sums a pixel, no read, and every honest step stays what it was. `?heldstep=0` without.
const ON = !(typeof location !== 'undefined' && /[?&]heldstep=0/.test(location.search));
// a pixel's angle (set for the frame's own drawing by `stepPut`; wide in between, for the small pictures of the mirrors and the looks round the car)
const WIDE = 0.03;
export const PIXEL = { value: WIDE };
export function stepPut(camera, high) { PIXEL.value = camera && high > 0 ? 2 / (camera.projectionMatrix.elements[5] * high) : WIDE; }
// FOOT_STEP: the longest step there, in metres. heldStep(a, b, most, flat): a and b are a place's steps to the side and down
export const STEP_DECL = ON ? `uniform float uPixel;
#ifdef FLAT_SHADED
  #define FOOT_FLAT 0.1
#else
  #define FOOT_FLAT max(0.02, abs(dot(normalize(vNormal), normalize(vViewPosition))))
#endif
#define FOOT_STEP (length(vViewPosition) * uPixel / FOOT_FLAT)
void heldStep(inout vec2 a, inout vec2 b, float most, float flat_) {
  float far = 6.25 * most * most;
  if (!(dot(a, a) < far)) a = vec2(most * flat_, 0.0);
  if (!(dot(b, b) < far)) b = vec2(0.0, most);
}
` : '#define FOOT_FLAT 1.0\n#define FOOT_STEP 1.0\n#define heldStep(a, b, c, d)\n';
