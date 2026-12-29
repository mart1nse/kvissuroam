// The pale stretches of Biķernieki's rallycross track, as the tyres know them (Martin, 27 Dec 2026: "the lighter part is then still some kind of gravel.
// something very flat and firm it seems"): crushed stone and cement laid by an asphalt paver, rough on purpose, to raise dust and to hold less than
// tarmac. So the wheels have six tenths of the way from tarmac to loose gravel in it: drag, how softly a tyre
// builds its grip up, how little a spinning one loses; and sound, marks and thrown stones are gravel's (world.gravelAt over tarmac, src/cars/physics.js).
// But its grip: 0.88 of tarmac's on road tyres (Martin, 29 Dec 2026: "perhaps we need to just bump up the traction", "lets try 88?"; 0.83 before, what six
// tenths of the way made). BED_HOLD is how much of gravel's loss of grip is left there (world.gravelHold, gravelEdge in physics.js): the grip alone.
// Asked for each wheel in every step of the physics: nothing is made.
import { TYRE_GRIP } from '../cars/physics.js';

const FIRM = 0.6, SEAM = 1.5;          // (of the way to gravel; m it goes over in at the straight seams)
const GRIP = 0.88;
export const BED_HOLD = (1 - GRIP) / (FIRM * (1 - TYRE_GRIP('road', 2) / TYRE_GRIP('road', 1)));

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
