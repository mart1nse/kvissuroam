// The pale stretches of Biķernieki's rallycross track, as the tyres know them (Martin, 27 Dec 2026: "the lighter part is then still some kind of gravel.
// something very flat and firm it seems"): crushed stone and cement laid by an asphalt paver, rough on purpose, to raise dust and to hold less than
// tarmac. So the wheels have six tenths of the way from tarmac to loose gravel in all of it: grip (0.83 of tarmac's), drag, how softly a tyre
// builds its grip up, how little a spinning one loses; and sound, marks and thrown stones are gravel's (world.gravelAt over tarmac, src/cars/physics.js).
// Asked for each wheel in every step of the physics: nothing is made.
const FIRM = 0.6, SEAM = 1.5;          // (of the way to gravel; m it goes over in at the straight seams)

export const bedAt = ({ find, inBox }, pale) => (x, z) => {
  if (!inBox(x, z)) return 0;
  const f = find(x, z);
  if (f.i < 0 || f.out > 0.05) return 0;
  for (let k = 0; k < pale.length; k++) {
    const p = pale[k], d = Math.min(f.m - p[0], p[1] - f.m);
    if (d > 0) return d < SEAM ? FIRM * d / SEAM : FIRM;
  }
  return 0;
};
