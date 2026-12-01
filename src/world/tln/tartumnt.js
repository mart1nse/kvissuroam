// Tartu maantee from the city centre (Kaubamaja, by the Liivalaia lights) out past Ülemiste to the Peetri car dealers:
// where its carriageways, medians, traffic islands, footways and tram strip really are (Martin, 1 Dec 2026: "add some
// slight detail on where the medians and sidewalks are, some traffic islands etc which would make it more familiar to
// the players"). Tallinn only.
//
// The map had the road as one or two painted strips of the base map's widths, a few metres off here and there, the
// kerb line where the strip ended: the grass medians of the dual carriageway were painted over as tarmac, and in town
// the tarmac ran from wall to wall. Traced on the Land Board's 2025 air photo (10 cm), straightened along the road
// (nothing of the photo is pasted): from Ülemiste to Peetri, tarmac against grass picks out both carriageways, the
// grass medians and the grass islands at the junctions; in town the grey of the carriageway against the warm sand of
// the tram strip and the pale paving of the footways, the tree-lined medians and the paved refuges. Made by
// tools/tln/tartumnt/ (see its README), into public/data/tln/tartumnt.json: per kind, polygons in pieces of 30 m
// along the road, each `[tone lum, tone warm,] x0, z0, dx, dz, ...` in decimetres.
//
// Nothing is built: it is all paint on the ground the map already draws (roadtex.js), and the ground under it for the
// tyres. The Ülemiste junction under the flyovers (about 280 m) is left as it was.
//   tmLoad(): the file, and the ground for the tyres (before the world is loaded); ?tartumnt=0 leaves it all out
//   tmVectors(vectors, data): before the map is painted
import { surfaceArea, SURFACE } from '../data.js';

// the kinds: the cover (R paved, G kerbed street; black lets the photo's grass show) and the tone of each
const KIND = {
  car: { cover: '#ff0' },                            // carriageway: tarmac with a kerb along its edge, its shade from the photo
  pave: { cover: '#f00' },                           // paving the map's strips spread over beyond the kerb
  tram: { cover: '#f00' },                           // the tram strip: warm sand between the rails
  walk: { cover: '#f00', tone: 'rgb(206,134,255)' }, // footway: paving stones
  isle: { cover: '#f00', tone: 'rgb(196,132,255)' }, // a paved island or refuge inside the carriageway
  grass: { cover: '#000' },                          // grass medians, grass islands, the verge by the kerb
};

function decode(a, toned) {
  let i = toned ? 2 : 0, x = a[i], z = a[i + 1];
  const pts = [[x / 10, z / 10]];
  for (i += 2; i < a.length; i += 2) { x += a[i]; z += a[i + 1]; pts.push([x / 10, z / 10]); }
  return pts;
}

// an outline with fewer corners (Douglas-Peucker, eps metres): the tyres' ground is stamped cell by cell against it
function fewer(pts, eps) {
  const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
  const st = [[0, pts.length - 1]];
  while (st.length) {
    const [a, b] = st.pop(), [ax, az] = pts[a], [bx, bz] = pts[b], l = Math.hypot(bx - ax, bz - az) || 1;
    let far = -1, fd = eps;
    for (let i = a + 1; i < b; i++) { const d = Math.abs((pts[i][0] - ax) * (bz - az) - (pts[i][1] - az) * (bx - ax)) / l; if (d > fd) { fd = d; far = i; } }
    if (far > 0) { keep[far] = 1; st.push([a, far], [far, b]); }
  }
  const out = pts.filter((_, i) => keep[i]);
  return out.length >= 3 ? out : pts;
}

export async function tmLoad(DATA) {
  if (new URLSearchParams(location.search).get('tartumnt') === '0') return null;     // ?tartumnt=0: the road as the map had it
  let raw = null;
  try { raw = await (await fetch(`${DATA}tartumnt.json`)).json(); } catch { return null; }
  if (!raw) return null;
  const data = {};
  for (const [k, list] of Object.entries(raw)) {
    const toned = !KIND[k]?.tone && k !== 'grass';
    data[k] = list.map((a) => ({ outer: decode(a, toned), tone: toned ? `rgb(${a[0]},${a[1]},0)` : KIND[k].tone }));
  }
  // the tyres: the baked 1 m grid still has the base map's road (grass under the real outer lanes, tarmac on the
  // medians, which the ground also drew as tarmac)
  for (const p of data.car || []) surfaceArea(fewer(p.outer, 0.4), SURFACE.PAVED);
  for (const p of data.grass || []) surfaceArea(fewer(p.outer, 0.4), SURFACE.GRASS);
  return data;
}

export function tmVectors(vectors, data) {
  if (!data) return;
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []);
  // the carriageways first, then what lies beside and inside them
  for (const k of ['car', 'pave', 'tram', 'walk', 'isle', 'grass']) {
    for (const p of data[k] || []) {
      over.push({ cover: KIND[k].cover, outer: p.outer });
      if (p.tone) tone.push({ outer: p.outer, tone: p.tone });
    }
  }
}
