// What grows and what fences it in, in Tallinn, Pärnu and Rapla (their new look): a map square's own file, asked for with the square and
// kept on it (s.green) while it is loaded, for the plants (src/world/prn/greens.js) and the gardens' fences (src/world/prn/yards.js).
// Tallinn's as the city's base map has it (tools/tln/green.py): a square within 1.2 km of a race track has none, so a lap asks for
// nothing of it. Pärnu's and Rapla's as the laser flight has the fences (tools/prn/greensquares.py; Martin, 23 Dec 2026: one file for the
// whole town was some 10 MB of a phone's page): a line that runs through several squares is whole in each.
//   s.green = { v: the land's kinds, a byte in 4 m; lines: [{ kind, x: its colour or width, p: x, z, height ... }]; bushes: x, z, height, leafy
//   ...; beds: [{ look, p: x, z ..., rows: ax, az, bx, bz ... }]; whole: its lines are the laser flight's (Tapa's squares on Tallinn's map too) }; a square past the city's own map has EMPTY: gardens at its houses only,
//   one by a race track null, and one whose file is on its way undefined
import { DATA, TOWN_GREEN } from '../../city.js';

export const CELLS = 160;                        // (of 4 m, a square's side)
const S = 640, FROM = -800;
const HAS = new Set(), BARE = new Set();         // (list.json: the squares with a file, and those past the city's map)
const EMPTY = { v: null, lines: [], bushes: new Float32Array(0), beds: [] };

// (the car is where such squares are, or within 130 m of one: the picture of the plants and the fences' models may come)
const listed = (x, z) => { const k = `${Math.floor((x - FROM) / S)}_${Math.floor((z - FROM) / S)}`; return HAS.has(k) || BARE.has(k); };
export const greenNear = (x, z) => listed(x - 130, z - 130) || listed(x + 130, z - 130) || listed(x - 130, z + 130) || listed(x + 130, z + 130);

// a bed's rows 1.5 m apart, along its longest side, for the ground's own bare earth and old leaves (src/world/feet.js)
function rowsOf(p) {
  const n = p.length, out = [], cut = [];
  let ux = 1, uz = 0, most = 0, lo = 1e9, hi = -1e9;
  for (let i = 0, j = n - 2; i < n; j = i, i += 2) { const dx = p[i] - p[j], dz = p[i + 1] - p[j + 1], L = Math.sqrt(dx * dx + dz * dz); if (L > most) { most = L; ux = dx / L; uz = dz / L; } }
  for (let i = 0; i < n; i += 2) { const v = p[i + 1] * ux - p[i] * uz; lo = Math.min(lo, v); hi = Math.max(hi, v); }
  const m = Math.max(1, Math.round((hi - lo) / 1.5));
  for (let k = 0; k < m; k++) {
    const v = lo + (hi - lo) * (k + 0.5) / m;
    cut.length = 0;
    for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
      const a = p[j + 1] * ux - p[j] * uz - v, b = p[i + 1] * ux - p[i] * uz - v;
      if (a > 0 !== b > 0) { const t = a / (a - b); cut.push((p[j] + (p[i] - p[j]) * t) * ux + (p[j + 1] + (p[i + 1] - p[j + 1]) * t) * uz); }
    }
    cut.sort((a, b) => a - b);
    for (let i = 0; i + 1 < cut.length; i += 2) { const a = Math.min(cut[i] + 0.6, (cut[i] + cut[i + 1]) / 2), b = Math.max(cut[i + 1] - 0.6, a); out.push(a * ux - v * uz, a * uz + v * ux, b * ux - v * uz, b * uz + v * ux); }
  }
  return Float32Array.from(out);
}

// (x0, z0: the square's corner; exported for tools/prn/yards-test.mjs)
export function read(buf, x0, z0) {
  const dv = new DataView(buf), nl = dv.getUint16(0, true), nb = dv.getUint16(2, true), nf = dv.getUint16(4, true), lines = [], bushes = new Float32Array(nb * 4), beds = [];
  let o = 8 + CELLS * CELLS;
  // (Pärnu's and Rapla's: each point with its own height, the line's place in the whole map's centimetres)
  if (dv.getUint16(6, true) === 1) for (let k = 0; k < nl; k++) {
    let x = dv.getInt32(o, true), z = dv.getInt32(o + 4, true);
    const n = dv.getUint16(o + 8, true), p = new Float32Array(n * 3), l = { kind: dv.getUint8(o + 10), x: dv.getUint8(o + 11), p };
    o += 12;
    for (let i = 0; i < n; i++, o += 5) { x += dv.getInt16(o, true); z += dv.getInt16(o + 2, true); p[i * 3] = x / 100; p[i * 3 + 1] = z / 100; p[i * 3 + 2] = dv.getUint8(o + 4) / 50; }
    lines.push(l);
  } else for (let k = 0; k < nl; k++) {
    const n = dv.getUint8(o + 2), h = dv.getUint8(o + 3) / 50, p = new Float32Array(n * 3), l = { kind: dv.getUint8(o), x: dv.getUint8(o + 1), p };
    o += 4;
    for (let i = 0; i < n; i++, o += 4) { p[i * 3] = x0 + dv.getUint16(o, true) / 100; p[i * 3 + 1] = z0 + dv.getUint16(o + 2, true) / 100; p[i * 3 + 2] = h; }
    lines.push(l);
  }
  for (let k = 0; k < nb; k++, o += 6) { bushes[k * 4] = x0 + dv.getUint16(o, true) / 100; bushes[k * 4 + 1] = z0 + dv.getUint16(o + 2, true) / 100; bushes[k * 4 + 2] = dv.getUint8(o + 5) / 50; bushes[k * 4 + 3] = dv.getUint8(o + 4); }
  for (let k = 0; k < nf; k++) {
    const n = dv.getUint8(o), p = new Float32Array(n * 2), look = dv.getUint8(o + 1);
    o += 2;
    for (let i = 0; i < n; i++, o += 4) { p[i * 2] = x0 + dv.getUint16(o, true) / 100; p[i * 2 + 1] = z0 + dv.getUint16(o + 2, true) / 100; }
    beds.push({ look, p, rows: rowsOf(p) });
  }
  return { v: new Uint8Array(buf, 8, CELLS * CELLS), lines, bushes, beds, whole: dv.getUint16(6, true) === 1 };
}

export function unpacked(buf) {
  const top = new Uint8Array(buf, 0, 2);
  if (top[0] !== 0x1f || top[1] !== 0x8b) return buf;                       // (the server unpacked it)
  return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

// What somebody saw with their own eyes in a garden (src/world/rongu/gardens.js): f(green, square) puts it right as the file comes. It may
// give a hedge what it is of (cell) and the square single plants, green.plants: [cell of greens.js, x, z, wide, high, over the ground, flowers].
// Several places of a map may each have theirs (Rõngu's gardens and Äksi's, src/world/aksigardens.js).
const hands = [];
export const handGreen = (f) => { hands.push(f); };

let list = null;
async function ask(s) {
  const key = `${s.sx}_${s.sz}`;
  s.green = undefined;
  await list;
  if (!HAS.has(key)) { s.green = BARE.has(key) ? EMPTY : null; return null; }
  return fetch(`${DATA}green/${key}.bin`).then(async (r) => {
    if (!r.ok) throw new Error(r.status);
    s.green = read(await unpacked(await r.arrayBuffer()), FROM + s.sx * S, FROM + s.sz * S);
    for (const f of hands) f(s.green, s);
  }).catch((err) => { console.warn(`gardens ${key}: ${err.message}`); s.green = EMPTY; });
}

// Asked for from here on with every square that has one, a square not ready before it is in; those there already get theirs now
let asked = false;
export function greenSquares(world) {
  if (asked || !TOWN_GREEN) return;
  asked = true;
  list = fetch(`${DATA}green/list.json`).then((r) => r.json()).then((l) => { for (const k of l.files) HAS.add(k); for (const k of l.bare) BARE.add(k); }).catch((err) => console.warn(`gardens: ${err.message}`));
  world.onSectorAsk(ask);
  world.onSectorUnload((s) => { s.green = undefined; });
  for (const s of world.sectors.values()) if (s.state === 'ready' || s.state === 'loading') ask(s);
}
