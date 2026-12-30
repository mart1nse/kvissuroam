// The separate shapes in a place's baked models (public/data/<city>/bake/<name>.bin): each a list of triangles that hang together, its box and where its
// triangles lie in the part's list. What tools/loose/plan.mjs picks the single posts, lamps and boards out of.
import fs from 'node:fs';
import zlib from 'node:zlib';

export function parts(file) {
  let b = fs.readFileSync(file);
  if (b[0] === 0x1f && b[1] === 0x8b) b = zlib.gunzipSync(b);
  const buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.length), n0 = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0)));
  return head.map((q) => {
    let o = 4 + n0 + q.off;
    const take = (T, k) => { const a = new T(buf.slice(o, o + k * T.BYTES_PER_ELEMENT)); o += (k * T.BYTES_PER_ELEMENT + 3) & ~3; return a; };
    const P = Float32Array.from(take(Int16Array, q.n * 3), (v) => v / 200);
    take(Int8Array, q.n * 4); take(Uint8Array, q.n * 4); take(Uint16Array, q.n * 2);
    if (q.lm) take(Uint16Array, q.n * 2);
    return { model: q.model, part: q.part, n: q.n, t: q.t, P, I: take(q.n < 65536 ? Uint16Array : Uint32Array, q.t * 3) };
  });
}

export function shapes({ model, part, P, I, n }, no) {
  const up = new Int32Array(n).map((_, i) => i), root = (i) => { while (up[i] !== i) { up[i] = up[up[i]]; i = up[i]; } return i; }, at = new Map();
  for (let i = 0; i < n; i++) { const k = `${Math.round(P[i * 3] * 200)} ${Math.round(P[i * 3 + 1] * 200)} ${Math.round(P[i * 3 + 2] * 200)}`, j = at.get(k); if (j === undefined) at.set(k, i); else up[root(i)] = root(j); }
  for (let t = 0; t < I.length; t += 3) { up[root(I[t])] = root(I[t + 1]); up[root(I[t + 1])] = root(I[t + 2]); }
  const by = new Map();
  for (let t = 0; t < I.length; t += 3) {
    const r = root(I[t]);
    let c = by.get(r);
    if (!c) by.set(r, (c = { no, model, part, t: [], lo: [Infinity, Infinity, Infinity], hi: [-Infinity, -Infinity, -Infinity] }));
    c.t.push(t / 3);
    for (let k = 0; k < 3; k++) for (let a = 0; a < 3; a++) { const v = P[I[t + k] * 3 + a]; if (v < c.lo[a]) c.lo[a] = v; if (v > c.hi[a]) c.hi[a] = v; }
  }
  return [...by.values()];
}
// numbers in rising order as [first, how many, first, how many ...]
export const runs = (l) => { const s = [...l].sort((a, b) => a - b), out = []; for (const v of s) if (out.length && out[out.length - 2] + out[out.length - 1] === v) out[out.length - 1]++; else out.push(v, 1); return out; };
