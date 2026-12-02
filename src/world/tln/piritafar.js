// Merivälja tee and Pirita tee by the Pirita-Kose lap, the side the lap does not use: the other carriageway, the
// median's far half and the footway beyond (Martin, 2 Dec 2026: "lets go for changing the median and other side of the
// road on pirita and merivälja ... Make sure to not touch penalty areas and tires etc"). Tallinn only.
//
// From the Kloostrimetsa lights over the Pirita bridge to the Rummu lights the lap runs on the inner carriageway of
// a divided road. The map had the other one as a strip of one width with the map's own guess of lines, and nothing
// beside it. Here it gets what the city's base map (Tallinna aluskaart, 27 Oct 2026) and the Land Board's 2025 air
// photo show: the carriageway's real outline with its bus bay, the widening to four lanes before Rummu and the
// mouths of the side streets, so the median is its real shape on that side (its turning gap, the paved crossings);
// the lap road's tone, so the two carriageways read as one road; its lines as measured on the photo; the footway
// along it; the crossing by Supluse puiestee with its lights; and the street lamps where the base map has them.
//
// What it keeps off (tools/tln/piritafar.py): everything nearer the lap than 2.2 m past its road's edge, and 2 m past
// any tyre stack of the Merivälja and Rummu walls: the lap's road, its kerbs and lines, the median's near side and
// the tyre walls on it are not painted over, and nothing new stands on the median. The Pirita bridge with 12 m
// either side of it and both junctions are left out. The penalty lines (src/race/piritacuts.js) are lines on the
// map, not paint: none is moved.
//
// Nothing is built: it is paint on the ground the map already draws (roadtex.js), bars among the map's own lines,
// and props that come and go with their map square as every lamp does. So a lap builds and loads what it did.
//   pfLoad(DATA): the file (public/data/tln/piritafar.json, 17 KB); ?pfar=0 leaves it all out
//   pfVectors(vectors, data): before the map is painted
//   pfProps(data): the lamps, the crossing and its lights (src/world/props.js)
// (each carriageway in the tone of the lap's beside it, pirita.js ZONES 'pirita' and 'meri'; paving stones as tartumnt.js)
const TONE = { car: 'rgb(161,122,56)', carM: 'rgb(165,123,54)', walk: 'rgb(206,134,255)' };
const DRIVE = new Set(['Tänav', 'Muu tee', 'Põhimaantee', 'Kõrvalmaantee', 'Tugimaantee', 'Ramp või ühenduste']);

const ring = (a) => { const out = []; for (let i = 0; i < a.length; i += 2) out.push([a[i] / 10, a[i + 1] / 10]); return out; };
const inRing = (r, x, z) => {
  let inside = false;
  for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    if ((r[i][1] > z) !== (r[j][1] > z) && x < ((r[j][0] - r[i][0]) * (z - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) inside = !inside;
  }
  return inside;
};

export async function pfLoad(DATA) {
  if (new URLSearchParams(location.search).get('pfar') === '0') return null;       // ?pfar=0: that side as the map had it
  let raw = null;
  try { raw = await (await fetch(`${DATA}piritafar.json`)).json(); } catch { return null; }
  if (!raw) return null;
  const shapes = (list) => list.map(([outer, ...holes]) => ({ outer: ring(outer), holes: holes.map(ring) }));
  const zone = raw.zone.map((a) => {
    const r = ring(a), box = [Infinity, Infinity, -Infinity, -Infinity];
    for (const [x, z] of r) { box[0] = Math.min(box[0], x); box[1] = Math.min(box[1], z); box[2] = Math.max(box[2], x); box[3] = Math.max(box[3], z); }
    return { r, box };
  });
  return { zone, car: shapes(raw.car), carM: shapes(raw.carM), walk: shapes(raw.walk), bars: raw.bars, props: raw.props };
}

// is (x, z) in the stretch this file paints?
const inZone = (data, x, z, by = 0) => data.zone.some(({ r, box }) => x > box[0] - by && x < box[2] + by && z > box[1] - by && z < box[3] + by && inRing(r, x, z));

export function pfVectors(vectors, data) {
  if (!data) return;
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // the stretch cleared of the map's strips, then the footway and the carriageway as they are
  for (const { r } of data.zone) over.push({ cover: '#000', outer: r });
  for (const p of data.walk) { over.push({ cover: '#f00', ...p }); tone.push({ tone: TONE.walk, ...p }); }
  for (const k of ['car', 'carM']) for (const p of data[k]) { over.push({ cover: '#ff0', ...p }); tone.push({ tone: TONE[k], ...p }); }
  // the map's own lines keep off it (never the lap's pieces: they carry none, and are not looked at)
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || !DRIVE.has(r.type) || r.nomark) continue;
    let hit = false;
    for (let k = 0; k < r.pts.length - 1 && !hit; k++) {
      const a = r.pts[k], b = r.pts[k + 1], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 5));
      for (let j = 0; j <= n && !hit; j++) hit = inZone(data, a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n);
    }
    if (!hit) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inZone(data, x, z) && (!keep || keep(x, z));
  }
  for (const [x0, z0, x1, z1, w] of data.bars) bars.push(x0, z0, x1, z1, w, 0);
}

export const pfProps = (data) => (data ? data.props : []);
