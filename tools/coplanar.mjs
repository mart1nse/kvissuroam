// Faces of a bake (tools/*/blender, public/data/*/bake/*.bin) that lie in one plane over one another: which of the two shows changes from pixel
// to pixel and frame to frame, so they flicker. Glass most of all, whose rooms (src/world/rooms.js) are another picture on each pane
// (26 Dec 2026, Martin: "some windows flickering": shop glass laid in the plane of the brick behind it, two panes in one plane).
//   node tools/coplanar.mjs public/data/hel/bake [name ...]     glass and panes against everything else (some 10 s for all of Helsinki)
// A kit of parts for the houses (houseparts, timber, tenement, oldtown, fences) is told by itself: any two colours of a unit in exactly one plane.
//   gap=0.004   how near two planes count as one, in metres        all   every part against every other, not the glass alone
// It prints the pairs of parts, how much of them lies over one another and where (the bake's own metres). A square metre or more is worth a look at the
// recipe: cut the shop's zone out of the wall (`zone(...).difference(...)`), or let one of the two stand off by a centimetre or two.
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';

const args = process.argv.slice(2), near = +(args.find((a) => a.startsWith('gap='))?.slice(4) || 0.004), every = args.includes('all');
const [dir, ...names] = args.filter((a) => a !== 'all' && !a.startsWith('gap='));
if (!dir) { console.log('node tools/coplanar.mjs <folder of a bake> [name ...] [gap=0.004] [all]'); process.exit(1); }
const GLASS = new Set(['glass', 'panes']), LIGHT = new Set(['glow', 'line', 'skid']);      // (what is laid on another face on purpose, and drawn over it)
const CELL = 1.5;

/** The units of a file of parts set on the houses (src/world/partkit.js), a mesh a colour of each unit, or null: their corners lie in steps of 5 mm, so what a recipe sets off by 2 mm is in one plane. */
function units(b) {
  const list = [];
  let o = 4;
  for (let k = 0, all = b.readUInt32LE(0); k < all; k++) {
    if (all > 500 || o + 4 > b.length) return null;
    const n = b.readUInt32LE(o), by = new Map(); o += 4;
    if (n % 3 || o + n * 20 > b.length) return null;
    for (let i = 0; i < n; i++, o += 20) {
      const c = b.subarray(o + 12, o + 16).toString('hex');
      if (!by.has(c)) by.set(c, []);
      by.get(c).push(b.readInt16LE(o), b.readInt16LE(o + 2), b.readInt16LE(o + 4));
    }
    for (const [c, at] of by) list.push({ part: `#${c}`, model: `unit ${k}`, kit: true, at, index: at.map((_, i) => i).slice(0, at.length / 3) });
  }
  return o === b.length ? list : null;
}

/** The meshes of one file, or null where it is another kind of file. */
function load(file) {
  let b = readFileSync(file); if (b[0] === 0x1f) b = gunzipSync(b);
  const kit = units(b); if (kit) return kit;
  const head = b.readUInt32LE(0); if (head < 10 || head > b.length) return null;
  let list; try { list = JSON.parse(b.subarray(4, 4 + head).toString()); } catch { return null; }
  if (!Array.isArray(list) || !list[0]?.part) return null;
  return list.map((q) => {
    let o = b.byteOffset + 4 + head + q.off;
    const take = (T, n) => { const a = new T(b.buffer.slice(o, o + n * T.BYTES_PER_ELEMENT)); o += (n * T.BYTES_PER_ELEMENT + 3) & ~3; return a; };
    const at = take(Int16Array, q.n * 3); take(Int8Array, q.n * 4); take(Uint8Array, q.n * 4); take(Uint16Array, q.n * 2); if (q.lm) take(Uint16Array, q.n * 2);        // (its place in a hall's picture of light)
    return { part: q.part, model: q.model, at, index: take(q.n < 65536 ? Uint16Array : Uint32Array, q.t * 3) };
  });
}

const less = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = (a) => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };

/** How much of triangle a lies over triangle b, both on one plane and turned the same way. */
function shared(a, b) {
  let p = a;
  for (let i = 0; i < 3 && p.length; i++) {
    const [x0, y0] = b[i], [x1, y1] = b[(i + 1) % 3], side = (q) => (x1 - x0) * (q[1] - y0) - (y1 - y0) * (q[0] - x0), out = [];
    for (let k = 0; k < p.length; k++) {
      const u = p[k], v = p[(k + 1) % p.length], su = side(u), sv = side(v);
      if (su >= 0) out.push(u);
      if (su * sv < 0) { const t = su / (su - sv); out.push([u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t]); }
    }
    p = out;
  }
  let twice = 0; for (let k = 0; k < p.length; k++) { const u = p[k], v = p[(k + 1) % p.length]; twice += u[0] * v[1] - u[1] * v[0]; }
  return twice / 2;
}

/** The cells a triangle's box reaches into. */
function* cellsOf(t) {
  for (let a = t.lo[0]; a <= t.hi[0]; a++) for (let b = t.lo[1]; b <= t.hi[1]; b++) for (let c = t.lo[2]; c <= t.hi[2]; c++) yield (a + 500) * 1e6 + (b + 500) * 1e3 + c + 500;
}

function check(name) {
  const meshes = load(`${dir}/${name}.bin`); if (!meshes) return 0;
  const faces = [], kit = !!meshes[0]?.kit, all = every || kit, gap = kit ? 0.0015 : near, SMALL = kit ? 0.002 : 0.02;      // (a kit: any two colours in exactly one plane)
  for (const m of meshes) {
    if (LIGHT.has(m.part)) continue;
    for (let t = 0; t < m.index.length; t += 3) {
      const v = [0, 1, 2].map((k) => [0, 1, 2].map((c) => m.at[m.index[t + k] * 3 + c] / 200)), n = cross(less(v[1], v[0]), less(v[2], v[0]));
      if (Math.hypot(...n) < (kit ? 1e-4 : 0.01)) continue;
      const to = (f) => [0, 1, 2].map((c) => Math.floor(f(v[0][c], v[1][c], v[2][c]) / CELL)), N = unit(n);
      faces.push({ m, v, n: N, d: dot(N, v[0]), lo: to(Math.min), hi: to(Math.max), glass: GLASS.has(m.part), i: faces.length });
    }
  }
  const cells = new Map();
  for (const g of faces) if (all || g.glass) for (const c of cellsOf(g)) { const l = cells.get(c); if (l) l.push(g); else cells.set(c, [g]); }
  const hits = new Map(), whole = (m) => m.model === 'main' || m.model === 'fine';      // (units of a list each stand by themselves; these two are one place)
  for (const t of faces) {
    const seen = new Set();
    for (const c of cellsOf(t)) for (const g of cells.get(c) || []) {
      if (g === t || seen.has(g)) continue; seen.add(g);
      if (kit && g.m === t.m) continue;                                                 // (of one colour nothing shows)
      if ((all || t.glass) && g.i < t.i) continue;                                      // (each pair once)
      if (dot(g.n, t.n) < 0.9995 || (g.m.model !== t.m.model && !(whole(g.m) && whole(t.m)))) continue;
      if (t.v.some((q) => Math.abs(dot(q, g.n) - g.d) > gap)) continue;
      const n = g.n, u = unit(Math.abs(n[1]) < 0.9 ? [n[2], 0, -n[0]] : [1, 0, 0]), w = cross(n, u), flat = (f) => f.v.map((q) => [dot(q, u), dot(q, w)]), area = shared(flat(t), flat(g));
      if (area < SMALL) continue;
      const pair = `${g.m.model} ${g.m.part} / ${t.m.model} ${t.m.part}`, h = hits.get(pair) || { n: 0, area: 0, at: [] };
      hits.set(pair, h); h.n++; h.area += area; if (h.at.length < 3) h.at.push(g.v[0].map((q) => q.toFixed(kit ? 2 : 1)).join(', '));
    }
  }
  for (const [pair, h] of hits) console.log(name.padEnd(16), pair.padEnd(40), `${h.area.toFixed(kit ? 3 : 1)} m2 in ${h.n} pairs, at ${h.at.join(' | ')}`);
  return hits.size;
}

let found = 0;
for (const name of names.length ? names : readdirSync(dir).filter((f) => f.endsWith('.bin')).map((f) => f.slice(0, -4)).sort()) found += check(name);
console.log(found ? `${found} pairs of parts lie in one plane` : 'no glass in the plane of anything else');
