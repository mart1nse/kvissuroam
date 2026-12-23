// What the ground of a Tallinn map square is made of, from the city's own base map (tools/tln/cover.py; with TLN_PREVIEW, `?cover=0`
// without): asked for with the square's streets (the same squares have both, data.js), kept on it (s.cover) while it is loaded. The metres whose surface the wheels feel otherwise
// than the map had it are put right as the square comes in (data.js); the shapes of the lawns' gaps, the gravel and earth yards and
// the yards of paving stones are painted into its road picture (src/world/roadtex.js). A square whose file does not come goes on
// without it.
import { DATA, TLN_PREVIEW } from '../../city.js';

export const COVER = TLN_PREVIEW && !(typeof location !== 'undefined' && /[?&]cover=0/.test(location.search));
export const OTHER = 0, LOOSE = 1, EARTH = 2, STONES = 3, HANDS = 4, FLOOR = 5;

// a promise of { runs: Uint8Array (u16 to skip, u8 long, u8 surface), shapes: [{ kind, way, rings: [Int16Array of x, z in dm] }] } or null
export function askCover(sx, sz) {
  if (!COVER) return null;
  const key = `${sx}_${sz}`;
  return fetch(`${DATA}cover/${key}.bin`).then(async (r) => {
    if (!r.ok) throw new Error(r.status);
    let buf = await r.arrayBuffer();
    const top = new Uint8Array(buf, 0, 2);
    if (top[0] === 0x1f && top[1] === 0x8b) buf = await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();    // (else the server unpacked it)
    const v = new DataView(buf), n = v.getUint32(0, true), runs = new Uint8Array(buf, 4, n * 4), shapes = [];
    let o = 4 + n * 4;
    const k = v.getUint16(o, true); o += 2;
    for (let i = 0; i < k; i++) {
      const s = { kind: v.getUint8(o), way: v.getUint8(o + 1), rings: [] }, m = v.getUint16(o + 2, true); o += 4;
      for (let j = 0; j < m; j++) { const p = v.getUint16(o, true); s.rings.push(new Int16Array(buf.slice(o + 2, o + 2 + p * 4))); o += 2 + p * 4; }
      shapes.push(s);
    }
    return { runs, shapes };
  }).catch((err) => { console.warn(`ground ${key}: ${err.message}`); return null; });
}

// The square's 1 m grid of surfaces put right; the runs are not wanted after that.
export function mendSurfaces(S, cover) {
  const r = cover.runs;
  for (let i = 0, at = 0; i < r.length; i += 4) {
    at += r[i] | (r[i + 1] << 8);
    const to = at + r[i + 2], v = r[i + 3];
    for (; at < to; at++) S[at] = v;
  }
  cover.runs = null;
}
