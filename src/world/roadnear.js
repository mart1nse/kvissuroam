// Which of the map's streets pass near a place. Every street's box stands in one list of numbers (four a street, in the order of
// world.vectors.roads: x0, x1, z0, z1), and what lies near is looked up in it when somebody asks: all of Tallinn's 36,000 in a quarter of
// a millisecond. The HUD (the street's name, the small map) and the big map each kept lists of their own of the whole city, 6 MB of a
// Tallinn page's scripts (28 Dec 2026).
//   const boxes = roadBoxes(world.vectors.roads);           // one for all who ask with the same list
//   boxes.near(x, z, r, out);                               // the numbers of those whose box comes within r of (x, z), in the list's order
//   const B = boxes.list;                                   // B[4 * i] and on: street i's box
const made = new WeakMap(), EDGE = 0.004;      // (32 bits a number, 2 mm off at the map's far end: so a box is a hair wider than its street, never narrower)
export function roadBoxes(roads) {
  let o = made.get(roads);
  if (o) return o;
  let B = new Float32Array(0), n = 0;
  // (a place may add a street of its own later: measured when next asked)
  const measure = () => {
    const all = new Float32Array(4 * roads.length);
    all.set(B);
    for (let i = n; i < roads.length; i++) {
      const pts = roads[i].pts;
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (let j = 0; j < pts.length; j++) {
        const x = pts[j][0], z = pts[j][1];
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z;
      }
      all[4 * i] = x0 - EDGE; all[4 * i + 1] = x1 + EDGE; all[4 * i + 2] = z0 - EDGE; all[4 * i + 3] = z1 + EDGE;
    }
    B = all; n = roads.length;
  };
  o = {
    get list() { if (n !== roads.length) measure(); return B; },
    near(x, z, r, out) {
      const L = o.list, x0 = x - r, x1 = x + r, z0 = z - r, z1 = z + r;
      out.length = 0;
      for (let i = 0, k = 0; i < n; i++, k += 4) if (L[k] <= x1 && L[k + 1] >= x0 && L[k + 2] <= z1 && L[k + 3] >= z0) out.push(i);
      return out;
    },
  };
  made.set(roads, o);
  return o;
}
