// Two faces of one bake (public/data/<city>/bake/**.bin) that lie in one another put right in the file itself, so that neither flickers (28 Dec 2026; which ones they are:
// tools/same-place.mjs, whose `mend` calls this). What was drawn twice goes once: a face that others cover whole is left out, the darker of two alike. What lies on a larger
// face, a door's frame, a plate, the edge of another floor, comes forward with all of its own flat piece, by half a centimetre in a hall and one outside (a lamp or a pane in
// a hall by one and a half: the hall's own surfaces are drawn 8 mm nearer, src/world/halllight.js). Nothing else of the file
// is touched: corners, light and pictures stay as they were baked.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { gunzipSync } from 'node:zlib';

const DATA = new URL('../public/data/', import.meta.url), DIR = { tartu: 'tartu', helsinki: 'hel', hameenlinna: 'hml', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', riga: 'riga' };
const files = new Map();
/** A bake's meshes with their lists, or null where it is another kind of file. */
function open(path) {
  let b = readFileSync(path); const gz = b[0] === 0x1f; if (gz) b = gunzipSync(b);
  const head = b.readUInt32LE(0); if (head < 10 || head > b.length) return null;
  let list; try { list = JSON.parse(b.subarray(4, 4 + head).toString()); } catch { return null; }
  if (!Array.isArray(list) || !list[0]?.part) return null;
  return { gz, list: list.map((q) => {
    let o = b.byteOffset + 4 + head + q.off;
    const take = (T, n) => { const a = new T(b.buffer.slice(o, o + n * T.BYTES_PER_ELEMENT)); o += (n * T.BYTES_PER_ELEMENT + 3) & ~3; return a; };
    const at = take(Int16Array, q.n * 3), nor = take(Int8Array, q.n * 4), col = take(Uint8Array, q.n * 4), uv = take(Uint16Array, q.n * 2), lm = q.lm ? take(Uint16Array, q.n * 2) : null;
    return { q, at, nor, col, uv, lm, index: take(q.n < 65536 ? Uint16Array : Uint32Array, q.t * 3) };
  }) };
}
function save(path, { gz, list }) {
  const parts = []; let off = 0;
  const lists = list.map((m) => { const n = m.at.length / 3, index = n < 65536 ? Uint16Array.from(m.index) : Uint32Array.from(m.index), A = [m.at, m.nor, m.col, m.uv, ...(m.lm ? [m.lm] : []), index], from = off; for (const a of A) { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = (4 - (b.length & 3)) & 3; parts.push(b, Buffer.alloc(pad)); off += b.length + pad; } return { ...m.q, n, t: index.length / 3, off: from }; });
  let head = Buffer.from(JSON.stringify(lists)); head = Buffer.concat([head, Buffer.alloc((4 - (head.length & 3)) & 3, 32)]);
  const size = Buffer.alloc(4); size.writeUInt32LE(head.length); const all = Buffer.concat([size, head, ...parts]);
  // (node's own packing is an eighth larger)
  writeFileSync(path, gz ? execFileSync('gzip', ['-9nc'], { input: all, maxBuffer: 1 << 28 }) : all);
}

/** The file two pieces of the page come from (their names: a file's, a model's, a part's), and which of its meshes they are. */
export function fileOf(city, a, b) {
  const name = a.file.split(' ')[0], dirs = ['bake', 'bake/halls', 'bake/forge'].map((d) => new URL(`${DIR[city]}/${d}/`, DATA)).filter((d) => existsSync(d));
  for (const d of dirs) for (const f of [`${name}.bin`, `${name}in.bin`, `${name}front.bin`, `lm-${name}.bin`]) {
    const path = new URL(f, d).pathname; if (!existsSync(path)) continue;
    if (!files.has(path)) files.set(path, open(path)?.list.map((m) => [`${m.q.model} ${m.q.part}`, m.q.n, m.q.t]) || []);
    const at = (p) => files.get(path).findIndex(([w, n, t]) => p.file.endsWith(` ${w}`) && n === p.count[0] && t === p.count[1]), i = at(a), j = at(b);
    if (i >= 0 && j >= 0) return { path, a: i, b: j };
  }
  return null;
}

const STEP = 200, NEAR = 0.006, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
/** pairs: [mesh, triangle, mesh, triangle, 1 or 2 where that one has to come forward], -1 for the second where it lies in another file and the first is to come forward (1: by more, past an inside's 8 mm); writes the file and says what was done. */
export function apart(path, pairs) {
  const file = open(path), M = file.list, faces = M.map((m) => new Array(m.index.length / 3)), bright = (f) => f.c;
  const face = (m, t) => faces[m][t] ||= (() => {
    const g = M[m], v = [0, 1, 2].map((k) => { const i = g.index[t * 3 + k] * 3; return [g.at[i] / STEP, g.at[i + 1] / STEP, g.at[i + 2] / STEP]; });
    const a = [0, 1, 2].map((k) => v[1][k] - v[0][k]), b = [0, 1, 2].map((k) => v[2][k] - v[0][k]), n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], l = Math.hypot(...n) || 1e-9, N = n.map((q) => q / l);
    const r = [0, 0, 0]; for (let k = 0; k < 3; k++) { const i = g.index[t * 3 + k] * 4; r[0] += g.col[i] / 3; r[1] += g.col[i + 1] / 3; r[2] += g.col[i + 2] / 3; }
    return { m, t, v, n: N, d: dot(N, v[0]), area: l / 2, r, c: r[0] * 0.3 + r[1] * 0.59 + r[2] * 0.11, gone: false };
  })();
  // ---- the planes that anything lies double in, and every face of the file in each of them, by squares of a metre
  const box = (n, d, e) => `${n.join()},${Math.round((d + e) * 50)}`, step = (q, e) => Math.round(q * 40 + e), want = new Set(), LIST = new Map(), AT = M.map(() => new Map()), key = (p) => p.map((q) => Math.round(q * STEP)).join();
  // (a normal or a distance on the edge between two of those boxes: looked up on both sides)
  const boxes = (f) => f.boxes ||= (() => { const out = new Set(), N = f.n.map((q) => [...new Set([step(q, -0.2), step(q, 0.2)])]); for (const a of N[0]) for (const b of N[1]) for (const c of N[2]) for (const e of [-NEAR, 0, NEAR]) out.add(box([a, b, c], f.d, e)); return [...out]; })();
  const squares = (f, fn) => { const lo = [0, 1, 2].map((k) => Math.floor(Math.min(f.v[0][k], f.v[1][k], f.v[2][k]) - 0.01)), hi = [0, 1, 2].map((k) => Math.floor(Math.max(f.v[0][k], f.v[1][k], f.v[2][k]) + 0.01)); for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) for (let c = lo[2]; c <= hi[2]; c++) if (Math.abs(f.n[0] * (a + 0.5) + f.n[1] * (b + 0.5) + f.n[2] * (c + 0.5) - f.d) < 0.9) fn(((a + 1024) * 2048 + b + 1024) * 2048 + c); };
  for (const [a, s, b, t] of pairs) for (const f of b < 0 ? [face(a, s)] : [face(a, s), face(b, t)]) for (const k of boxes(f)) want.add(k);
  M.forEach((g, m) => { if (g.q.model === 'far' || g.q.model.startsWith('far_')) return; for (let t = 0; t < g.index.length / 3; t++) {
    const f = face(m, t); if (f.area < 1e-6) continue; const k = box(f.n.map((q) => step(q, 0)), f.d, 0); if (!want.has(k)) continue;
    if (!LIST.has(k)) LIST.set(k, new Map()); const l = LIST.get(k); squares(f, (q) => { if (l.has(q)) l.get(q).push(f); else l.set(q, [f]); });
    for (const p of f.v) { const q = key(p), w = AT[m].get(q); if (w) w.push(f); else AT[m].set(q, [f]); }
  } });
  const beside = (f) => { const out = new Set(); for (const k of boxes(f)) { const l = LIST.get(k); if (l) squares(f, (q) => { for (const o of l.get(q) || []) out.add(o); }); } return out; };
  const flat = (f, o) => o !== f && dot(f.n, o.n) > 0.9995 && o.v.every((p) => Math.abs(dot(f.n, p) - f.d) < NEAR);
  const has = (o, p) => { let s = 0; for (let k = 0; k < 3; k++) { const a = o.v[k], b = o.v[(k + 1) % 3], e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [p[0] - a[0], p[1] - a[1], p[2] - a[2]], x = (e[1] * w[2] - e[2] * w[1]) * o.n[0] + (e[2] * w[0] - e[0] * w[2]) * o.n[1] + (e[0] * w[1] - e[1] * w[0]) * o.n[2]; if (x < -0.003 * Math.hypot(...e)) s++; } return s === 0; };
  const DOTS = []; for (let i = 0; i <= 9; i++) for (let j = 0; j <= 9 - i; j++) DOTS.push([i / 9, j / 9]);
  const spot = (f, [a, b]) => [0, 1, 2].map((k) => f.v[0][k] + (f.v[1][k] - f.v[0][k]) * a + (f.v[2][k] - f.v[0][k]) * b);
  // (a fine piece is not there from afar, and a pane is seen through: nothing goes for either)
  const near = (m) => /^(fine|near)/.test(M[m].q.model), kin = (f, o) => M[f.m].q.part.split('~')[0] === M[o.m].q.part.split('~')[0];
  const hides = (o, f) => (near(f.m) || !near(o.m)) && (kin(f, o) || !/^(clear|glow|glass|sheet)/.test(M[o.m].q.part));
  const meet = (f, o) => DOTS.some((q) => has(o, spot(f, q)) || has(f, spot(o, q)));
  const covered = (f) => { const l = [...beside(f)].filter((o) => !o.gone && flat(f, o) && hides(o, f)); return l.length > 0 && DOTS.every((q) => { const p = spot(f, q); return l.some((o) => has(o, p)); }); };
  // (one colour in more or less shade: the same thing drawn twice. Another colour, or far darker: a stripe, a letter, laid on it on purpose)
  // (in a hall the shade is in the light's own picture, and only the smallest things have it in their colour: there another tone is a stripe, a letter)
  const twin = (f, o) => { const k = f.c / (o.c || 1), q = f.r.map((x, i) => x / (o.r[i] || 1)), low = M[f.m].q.part.startsWith('lit ') ? 0.93 : 0.35; return kin(f, o) && k > low && k < 1 / low && Math.max(...q) < Math.min(...q) * 1.15 + 0.02; };
  const show = (m) => /^(lit )?(curtain|glass|clear|art|sheet|glow|lamp)/.test(M[m].q.part);     // (a pane, a picture, a lamp is there to be seen, whatever it lies on)
  // ---- 1. what others of its own kind cover whole is left out, the darkest first; and of two kinds of an outside, whose colours have the shade of their place in them, the darker, where both lie on the same ground
  const F = new Set(); for (const [a, s, b, t] of pairs) if (b >= 0) { F.add(face(a, s)); F.add(face(b, t)); }
  let left = 0, moved = 0;
  for (const f of [...F].sort((a, b) => bright(a) - bright(b))) {
    const l = [...beside(f)].filter((o) => !o.gone && flat(f, o)).filter((o) => meet(f, o)); if (!l.length || bright(f) > Math.max(...l.map(bright)) + 12) continue;
    if ((l.every((o) => twin(f, o)) || (!show(f.m) && !M[f.m].q.part.startsWith('lit ') && l.some((o) => !kin(f, o) && covered(o)))) && covered(f)) { f.gone = true; left++; }
  }
  // ---- 2. of what is left the smaller flat piece comes forward, all of it
  const pieceOf = new Map();
  const piece = (f) => {
    if (pieceOf.has(f)) return pieceOf.get(f);
    const P = { faces: new Set([f]), area: 0, on: 0 }, wait = [f];
    while (wait.length) { const o = wait.pop(); P.area += o.area; pieceOf.set(o, P); for (const p of o.v) for (const e of AT[f.m].get(key(p)) || []) if (!P.faces.has(e) && !e.gone && !pieceOf.has(e) && Math.abs(bright(e) - bright(f)) < 60 && flat(f, e)) { P.faces.add(e); wait.push(e); } }
    return P;
  };
  const lit = (m) => M[m].q.part.startsWith('lit '), hall = M.some((g, m) => lit(m)), alone = new Set(), over = new Map();
  const wall = (m) => /^(lit )?(render|plaster)$/.test(M[m].q.part.split('~')[0]);     // (a painted band, a panel, a stone lies on the plain wall, however small that piece of wall is)
  const first = (P, Q, a, b) => (show(a) !== show(b) ? show(a) : lit(a) !== lit(b) ? !lit(a) : wall(a) !== wall(b) ? wall(b) : near(a) !== near(b) ? near(a) : P.area < Q.area);
  for (const [a, s, b, t, hid] of pairs) {
    if (b < 0) { const P = piece(face(a, s)); if (!face(a, s).gone) { P.on = Math.max(P.on, hid ? 0.012 : 0.005); if (!over.has(P)) over.set(P, new Map()); } continue; }
    const f = face(a, s), g = face(b, t); if (f.gone || g.gone) continue;
    const P = piece(f), Q = piece(g); if (P === Q) { const o = f.area < g.area ? f : g; if (hid) continue; if (twin(f, g) && covered(o)) { o.gone = true; left++; } else alone.add(o); continue; }
    if (!over.has(P)) over.set(P, new Map()); if (!over.has(Q)) over.set(Q, new Map()); if (over.get(P).has(Q) || over.get(Q).has(P)) continue;
    const up = hid ? hid === 1 : first(P, Q, a, b), step = hall ? (lit(a) !== lit(b) ? 0.015 : 0.005) : 0.01;
    over.get(up ? P : Q).set(up ? Q : P, step);
  }
  for (let i = 0; i < 4; i++) for (const [P, l] of over) for (const [Q, step] of l) P.on = Math.max(P.on, Math.min(0.03, Q.on + step));
  const up = new Set(alone); for (const P of over.keys()) if (P.on) for (const o of P.faces) up.add(o);
  // ---- written down: a corner that a face which stays has too is given to the one that moves as a corner of its own
  M.forEach((g, m) => {
    const T = g.index.length / 3, mine = [...up].filter((f) => f.m === m && !f.gone), more = [];
    if (mine.length) {
      const move = new Map(); for (const f of mine) move.set(f.t, f);
      const stay = new Set(); for (let t = 0; t < T; t++) if (!move.has(t) && !faces[m][t]?.gone) for (let k = 0; k < 3; k++) stay.add(g.index[t * 3 + k]);
      const did = new Map(); let n = g.at.length / 3;
      const step = (f, i) => { const h = (pieceOf.get(f)?.on || 0) + (alone.has(f) ? (hall ? 0.005 : 0.01) : 0); return [0, 1, 2].map((k) => Math.max(-32768, Math.min(32767, g.at[i * 3 + k] + Math.round(f.n[k] * h * STEP)))); };
      for (const f of mine) { moved++; for (let k = 0; k < 3; k++) { const i = g.index[f.t * 3 + k], to = step(f, i), w = `${i}:${to}`; if (!did.has(w)) { did.set(w, n + more.length); more.push([i, to]); } g.index[f.t * 3 + k] = did.get(w); } }
      const grow = (A, s) => { const B = new A.constructor((n + more.length) * s); B.set(A); more.forEach(([i], q) => { for (let c = 0; c < s; c++) B[(n + q) * s + c] = A[i * s + c]; }); return B; };
      if (more.length) { g.index = Uint32Array.from(g.index); g.at = grow(g.at, 3); more.forEach(([, to], q) => g.at.set(to, (n + q) * 3)); g.nor = grow(g.nor, 4); g.col = grow(g.col, 4); g.uv = grow(g.uv, 2); if (g.lm) g.lm = grow(g.lm, 2); }
    }
    const keep = []; let less = false; for (let t = 0; t < T; t++) { if (faces[m][t]?.gone) { less = true; continue; } keep.push(g.index[t * 3], g.index[t * 3 + 1], g.index[t * 3 + 2]); }
    // (corners that nothing has any more go too)
    if (less || more.length) {
      const N = g.at.length / 3, to = new Int32Array(N).fill(-1); let n = 0; for (const i of keep) if (to[i] < 0) to[i] = 0; for (let i = 0; i < N; i++) if (to[i] === 0) to[i] = n++;
      const pack = (A, s) => { const B = new A.constructor(n * s); for (let i = 0; i < N; i++) if (to[i] >= 0) for (let c = 0; c < s; c++) B[to[i] * s + c] = A[i * s + c]; return B; };
      g.index = Uint32Array.from(keep, (i) => to[i]); g.at = pack(g.at, 3); g.nor = pack(g.nor, 4); g.col = pack(g.col, 4); g.uv = pack(g.uv, 2); if (g.lm) g.lm = pack(g.lm, 2);
    }
  });
  save(path, { ...file, list: M.filter((g) => g.index.length) }); files.delete(path);
  return `${left} faces drawn twice left out, ${moved} brought forward`;
}
