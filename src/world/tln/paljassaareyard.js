// The big concrete yard on Paljassaare, west of the road to Pikakari: twelve hectares of slab where the water works
// turn their sludge into compost in long rows, a third of it bare (Martin, 30 Nov 2026, on the list of Tallinn's car
// places: "very nice expert detailing to all these areas based on ortos mapillary etc. Tone of the tarmac ..."; the
// list's "Paljassaare industrial lots"). Tallinn only. Ground only: nothing is built here.
//
//  - The slab (its outline from the Land Board's 2025 air photo at 50 cm a pixel): pale concrete that grips as paving.
//    The map had it as grass, so a car slid on it as on a lawn. The loaders' smears of the photo show through a little.
//  - The compost: the map's ground already has the rows as ridges, as the laser survey met them. Their blocks are
//    traced from those heights (a cell over 0.3 m above the slab beside it), not from the photo, whose rows of 2025
//    lie a little differently. They keep the photo's own dark rows (a painted earth over them read as an orange
//    field under the evening light) and drive as earth.
// The way in: the footpath from Paljassaare tee to the yard's north-east corner, or the track along its north edge.
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';

// (its north edge takes in the map's track along it)
const SLAB = [[-7831, -945], [-7700, -941], [-7555, -915], [-7465, -904], [-7430, -892.5], [-7407.5, -890], [-7385, -882], [-7390, -835], [-7405, -795], [-7417.5, -737.5], [-7447.5, -717.5], [-7492.5, -692.5],
  [-7505, -657.5], [-7540, -635], [-7580, -602.5], [-7620, -585], [-7672.5, -557.5], [-7710, -547.5], [-7722.5, -532.5], [-7780, -535], [-7830, -546], [-7833.5, -700], [-7832.5, -835], [-7837.5, -897.5]];
// the two big blocks of rows with the lane between them (a slit from the east), the block south of them, the short
// rows in the south-west corner, the heap
const HEAPS = [
  [[-7831, -925], [-7835, -903], [-7831, -773], [-7815, -771], [-7813, -721], [-7781, -723], [-7759, -719], [-7757, -711], [-7729, -713], [-7727, -707], [-7661, -711], [-7657, -707], [-7619, -703], [-7617, -699],
    [-7497, -699], [-7469, -705], [-7437, -725], [-7433, -747], [-7451, -755], [-7529, -771], [-7571, -773], [-7585, -781], [-7659, -785], [-7669, -793], [-7683, -793], [-7689, -781], [-7699, -781], [-7701, -793],
    [-7713, -793], [-7715, -801], [-7725, -805], [-7815, -819], [-7819, -825], [-7751, -827], [-7749, -821], [-7705, -815], [-7703, -809], [-7679, -807], [-7677, -803], [-7651, -797], [-7575, -789], [-7547, -779],
    [-7443, -765], [-7415, -865], [-7415, -879], [-7747, -925], [-7791, -919], [-7791, -911], [-7799, -907], [-7797, -943], [-7817, -943], [-7819, -929]],
  [[-7705, -623], [-7699, -621], [-7699, -615], [-7647, -609], [-7631, -599], [-7613, -599], [-7601, -609], [-7567, -613], [-7563, -621], [-7553, -623], [-7535, -637], [-7527, -649], [-7507, -657], [-7495, -689],
    [-7643, -689], [-7651, -697], [-7681, -699], [-7683, -667], [-7703, -665]],
  [[-7817, -573], [-7809, -565], [-7811, -545], [-7749, -533], [-7723, -533], [-7709, -547], [-7695, -551], [-7695, -563], [-7715, -563], [-7717, -575], [-7797, -591], [-7815, -591]],
  [[-7761, -659], [-7763, -631], [-7741, -635], [-7739, -649], [-7747, -659]],
];
// the tone as roadtex.js reads it: bright and a little warm, rough (the photo's smears show)
const TONE = 'rgb(212,134,0)';

// An outline cut into bands 4 m deep, each a rectangle or two: the map's 1 m surface cells are tested against every
// stamp whose box they lie in, so many small boxes cost a fraction of one outline over the whole yard.
function bands(ring, step = 4) {
  const out = [];
  let z0 = Infinity, z1 = -Infinity;
  for (const p of ring) { z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
  for (let z = z0; z < z1; z += step) {
    const m = Math.min(z1, z + step / 2), xs = [];
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const a = ring[i], b = ring[j];
      if ((a[1] > m) !== (b[1] > m)) xs.push(a[0] + ((b[0] - a[0]) * (m - a[1])) / (b[1] - a[1]));
    }
    xs.sort((p, q) => p - q);
    for (let k = 0; k + 1 < xs.length; k += 2) out.push([[xs[k], z], [xs[k + 1], z], [xs[k + 1], Math.min(z1, z + step)], [xs[k], Math.min(z1, z + step)]]);
  }
  return out;
}
if (TALLINN) {
  for (const q of bands(SLAB)) surfaceArea(q, SURFACE.PAVED);
  for (const h of HEAPS) for (const q of bands(h)) surfaceArea(q, SURFACE.DIRT);
}

export function pyVectors(vectors) {
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  over.push({ cover: '#f00', outer: SLAB });
  tone.push({ outer: SLAB, tone: TONE });
  for (const h of HEAPS) over.push({ cover: '#000', outer: h });
}
