// A city's vectors.json (its roads, water, areas and walls as lists of points) in the form a player's page loads:
// vectors.kvv, made from the JSON by the build (vite.config.js), never by hand and never kept in the repository.
// (22 Dec 2026, Martin: "a thorough performance, hitch, smoothness, memory etc optimization in each city".) The JSON of
// Tallinn is 11 MB and of Hämeenlinna 9: 3.2 and 2.5 MB over the wire, read as one text on the page before a loading bar
// can move, and a small list a point made only to be thrown away (src/world/rings.js). Here the points are steps from
// the one before, in tenths of a metre, a byte or two each, and all else is the same JSON without them. An area's outline
// goes straight into the list of numbers the game keeps. A line that is not in tenths (a deck's) stays in the JSON.
// `?vecpack=0` loads the JSON; so does a page whose file did not come.
//
// The file: 'KVV1', the JSON's length in bytes (u32), the JSON, then the points of the lines in the order `lines` below
// goes through them. In the JSON a packed line is the number of its points.
export const VEC_FILE = 'vectors.kvv';
export const VEC_PACK = typeof location !== 'undefined' && typeof DecompressionStream !== 'undefined' && !/[?&]vecpack=0\b/.test(location.search);

// every line that may be packed, in one order: call `take(holder, key, flat)` for each
function lines(v, take) {
  for (const w of v.water || []) {
    for (const p of w.polys || []) { take(p, 'outer', false); for (let i = 0; i < (p.holes || []).length; i++) take(p.holes, i, false); }
    for (const h of w.halo || []) take(h, 'ring', false);
  }
  for (const r of v.roads || []) take(r, 'pts', false);
  for (const a of v.areas || []) { take(a, 'outer', true); for (let i = 0; i < (a.holes || []).length; i++) take(a.holes, i, true); }
  for (let i = 0; i < (v.walls || []).length; i++) take(v.walls, i, false);
}

const tenth = (n) => typeof n === 'number' && Math.abs(n * 10 - Math.round(n * 10)) < 1e-6;
const packable = (l) => Array.isArray(l) && l.length > 0 && l.every((p) => Array.isArray(p) && p.length === 2 && tenth(p[0]) && tenth(p[1]));

export function encodeVectors(text) {
  const v = JSON.parse(text), out = [];
  const put = (n) => { let u = n < 0 ? -2 * n - 1 : 2 * n; while (u > 127) { out.push((u & 127) | 128); u = Math.floor(u / 128); } out.push(u); };
  lines(v, (o, k) => {
    const l = o[k];
    if (!packable(l)) return;
    let x = 0, z = 0;
    for (const p of l) { const a = Math.round(p[0] * 10), b = Math.round(p[1] * 10); put(a - x); put(b - z); x = a; z = b; }
    o[k] = l.length;
  });
  const head = new TextEncoder().encode(JSON.stringify(v));
  const buf = new Uint8Array(8 + head.length + out.length);
  buf.set([75, 86, 86, 49]); new DataView(buf.buffer).setUint32(4, head.length, true);
  buf.set(head, 8); buf.set(out, 8 + head.length);
  return buf;
}

export function decodeVectors(buf) {
  const u8 = new Uint8Array(buf);
  if (u8[0] !== 75 || u8[1] !== 86 || u8[2] !== 86 || u8[3] !== 49) throw new Error('not a packed vectors file');
  const n = new DataView(buf).getUint32(4, true), v = JSON.parse(new TextDecoder().decode(u8.subarray(8, 8 + n)));
  let at = 8 + n;
  const get = () => {
    let b = u8[at++], u = b & 127, m = 128;
    while (b > 127) { b = u8[at++]; u += (b & 127) * m; m *= 128; }
    return u % 2 ? -(u + 1) / 2 : u / 2;
  };
  lines(v, (o, k, flat) => {
    const c = o[k];
    if (typeof c !== 'number') return;
    let x = 0, z = 0;
    const l = flat ? new Float32Array(c * 2) : new Array(c);
    for (let i = 0; i < c; i++) { x += get(); z += get(); if (flat) { l[i * 2] = x / 10; l[i * 2 + 1] = z / 10; } else l[i] = [x / 10, z / 10]; }
    o[k] = l;
  });
  if (at !== u8.length) throw new Error('a packed vectors file read wrong');
  return v;
}
