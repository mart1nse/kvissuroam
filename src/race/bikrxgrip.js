// How Biķernieki's rallycross track holds the tyres: whole on its tarmac, less on the pale stretches of crushed minerals and cement, which were laid to
// raise dust and lower the grip (Martin, 27 Dec 2026: "not tarmac but not also gravel. a bit dusty conrete perhaps?"). Between tarmac and gravel, and a
// little better where the cars have swept it. Asked for each wheel in every step of the physics (world.verge, src/cars/physics.js): nothing is made.
const GRIP = 0.8, SWEPT = 0.04, DRAG = 0.006, SEAM = 1.5;         // (of tarmac's; more of it in the road's middle half; rolling drag; m it goes over in)

export function paleGrip(T, pale, circuit) {
  const { find, inBox } = T;
  return { at(x, z, out, o = 0) {
    out[o] = 1; out[o + 1] = 0; out[o + 2] = 0;
    if (!inBox(x, z)) return false;
    const f = find(x, z);
    if (f.i < 0 || f.out > 0.05) return false;
    const m = f.m, a = Math.abs(f.q), wide = 1 - a / Math.max(1, a - f.out);        // (1 in the middle, 0 at a border)
    for (let k = 0; k < pale.length; k++) {
      const p = pale[k], d = Math.min(m - p[0], p[1] - m);
      if (d <= 0) continue;
      if (circuit.find(x, z).out < 0) return false;                  // (where it runs over the circuit the road is the circuit's)
      const s = d < SEAM ? d / SEAM : 1;
      out[o] = 1 - s * (1 - GRIP - SWEPT * Math.min(1, 2 * wide)); out[o + 2] = s * DRAG;
      return true;
    }
    return false;
  } };
}
