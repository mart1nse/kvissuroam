// How thick the air is at a place (Martin, 26 Dec 2026, of the cars' lamps under the northern lights: "some more unifortm glow if driving through fog and dust and leaves"): 0 where it is
// clear, 1 in the thick of a bank of mist, a cloud of dust or a heap of leaves whirled up. Whatever hangs or flies in the air says for itself how much of it there is round a place; who
// wants to know asks (src/cars/carlights.js). Nothing is kept or made here, so on a page where nobody asks it is a short list of functions.
//   thickens((x, y, z) => k)  said once where such a thing is made: how much of it there is round there, 0 and up, answered out of what it holds anyway, by plain numbers
//   thickAt(x, y, z)          all of it together, 1 at the most
const SAY = [];
export const thickens = (f) => { SAY.push(f); };
export function thickAt(x, y, z) {
  let k = 0;
  for (let i = 0; i < SAY.length && k < 1; i++) k += SAY[i](x, y, z);
  return Math.min(1, k);
}
