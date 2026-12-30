// Which posts, lamps, signs, bollards and small boxes of a city's Blender places stand by themselves, so that a car may knock them over (Martin, 30 Dec
// 2026: "there are a few fairly heavy posts that dont move in riga ... make more of the road furniture and posts break and or move ... in helsinki as well").
//   node tools/loose/plan.mjs riga|hel [show]        (seconds, no page; `show` writes nothing) -> src/world/<city>/loose.json
// AFTER EVERY BAKE of a place there, or that place's things stand firm again (the page sees that the file is not of the same bake and says so).
//
// A recipe writes a post of plan.json for whatever is to stop a car, a lamp or the leg of a roof alike, and its shapes lie merged with all others. So the
// shapes that hang together are looked up (comps.mjs) and gathered from the post's own outwards, whatever touches: where that comes to something large, a
// roof, a wall, a tent, the post stays as firm as it was. A string of bulbs or a wire hung up between posts does not count and stays up in the air, as the
// trams' wires do. loose.json: { place: { m: { "model part": [corners, triangles] }, e: [{ p: [posts' numbers], b: [boxes'], at: [x, y, z], box, kg, r: [[dx, dz, reach]],
// t: { "model part": [first triangle, how many ...] } }] } }
import fs from 'node:fs';
import { parts, runs, shapes } from './comps.mjs';

const city = process.argv[2], show = process.argv[3] === 'show';
const A = JSON.parse(fs.readFileSync(`src/world/${city}/remaster.json`)), PLAN = JSON.parse(fs.readFileSync(`src/world/${city}/plan.json`));
// what lies on the ground, or is only light
const FLAT = new Set(['glow', 'skid', 'line', 'floor', 'setts', 'slabs', 'pavers', 'cobbles', 'flags', 'tarmac', 'grit', 'lawn', 'pool']);
const LEAVE = /^(linna|thunder)/;      // (an amusement park whose rides stand on them, and what stands by a timed lap)
const STAY = [[1087, 2358.7]];           // (a car lift, with a car up on it)
const WIDE = 2.1, HIGH = 16, FOOT = 0.35, BIG = 5.4;

// does a triangle come into the box lo..hi? (cut by its six sides)
function comesIn(T, lo, hi) {
  let P = T;
  for (let a = 0; a < 3; a++) for (const s of [1, -1]) {
    const lim = s > 0 ? lo[a] : -hi[a], out = [];
    for (let i = 0; i < P.length; i++) {
      const p = P[i], q = P[(i + 1) % P.length], u = p[a] * s - lim, v = q[a] * s - lim;
      if (u >= 0) out.push(p);
      if (u >= 0 !== v >= 0) { const f = u / (u - v); out.push([0, 1, 2].map((k) => p[k] + (q[k] - p[k]) * f)); }
    }
    if (!(P = out).length) return false;
  }
  return true;
}
const meets = (a, b, e) => { for (let k = 0; k < 3; k++) if (a.lo[k] > b.hi[k] + e || a.hi[k] < b.lo[k] - e) return false; return true; };

const out = {};
let all = 0, loose = 0;
for (const [name, p] of Object.entries(PLAN)) {
  const file = `public/data/${city}/bake/${name}.bin`;
  if (!A[name] || LEAVE.test(name) || !fs.existsSync(file)) continue;
  const at = A[name].at, L = parts(file), C = L.flatMap((q, no) => shapes(q, no)).filter((c) => c.model !== 'light');
  const tri = (c, t) => [0, 1, 2].map((k) => { const i = L[c.no].I[t * 3 + k] * 3; return [L[c.no].P[i], L[c.no].P[i + 1], L[c.no].P[i + 2]]; });
  for (const c of C) {
    c.big = c.hi[0] - c.lo[0] > BIG || c.hi[2] - c.lo[2] > BIG;
    c.flat = c.hi[1] - c.lo[1] < 0.5 && FLAT.has(c.part);
    c.hung = c.big && c.model.endsWith('fine') && c.lo[1] > 2.1 && c.hi[1] - c.lo[1] < 2;      // (a string of bulbs)
  }
  // two shapes touch where a triangle of the larger comes to the smaller one's box
  const touch = (a, b) => { const [s, l] = a.t.length <= b.t.length && !a.big ? [a, b] : [b, a], lo = s.lo.map((v) => v - 0.02), hi = s.hi.map((v) => v + 0.02); return l.t.some((t) => comesIn(tri(l, t), lo, hi)); };
  const items = [];
  (p.posts || []).forEach(([x, z, r, top], i) => { if (r <= 0.6) items.push({ p: i, x: x - at[0], z: z - at[2], r, hx: r, hz: r, top: top - at[1] }); });
  (p.boxes || []).forEach(([x, z, , hx, hz, top, low], i) => { if (hx <= 1 && hz <= 1 && low === undefined) items.push({ b: i, x: x - at[0], z: z - at[2], r: Math.max(hx, hz), hx, hz, top: top - at[1] }); });
  all += items.length;
  const firm = (p.boxes || []).filter(([, , , hx, hz]) => hx > 1 || hz > 1).map(([x, z, , hx, hz, top]) => [x - at[0], z - at[2], Math.min(hx, hz), top - at[1]]);
  const sets = [];
  for (const it of items) {
    const R = it.r + 0.25, S = new Set(), near = C.filter((c) => c.lo[0] < it.x + 4 && c.hi[0] > it.x - 4 && c.lo[2] < it.z + 4 && c.hi[2] > it.z - 4 && !c.flat && !c.hung);
    for (const c of near) if (!c.big && c.lo[1] < it.top + 0.3 && c.hi[1] > it.top - Math.max(1.4, it.top) && c.lo[0] > it.x - R - 0.3 && c.hi[0] < it.x + R + 0.3 && c.lo[2] > it.z - R - 0.3 && c.hi[2] < it.z + R + 0.3 && Math.abs(c.lo[0] + c.hi[0] - 2 * it.x) < 2 * R && Math.abs(c.lo[2] + c.hi[2] - 2 * it.z) < 2 * R) S.add(c);
    if (!S.size) continue;
    const foot = Math.min(...[...S].map((c) => c.lo[1]));
    let ok = true;
    for (const s of S) {                                                          // (a Set goes on over what is added meanwhile)
      for (const c of near) {
        if (S.has(c) || !meets(c, s, 0.02) || c.hi[1] < foot + FOOT + 0.25) continue;
        if (c.big) { const lo = s.lo.map((v) => v - 0.02), hi = s.hi.map((v) => v + 0.02); lo[1] = Math.max(lo[1], foot + FOOT); if (hi[1] > lo[1] && c.t.some((t) => comesIn(tri(c, t), lo, hi))) { ok = false; it.why = `${c.model} ${c.part}`; break; } } else if (touch(c, s)) S.add(c);
      }
      if (!ok) break;
    }
    if (ok) sets.push({ S, items: [it] });
  }
  // two legs of one board are one thing
  for (let i = 0; i < sets.length; i++) for (let j = sets.length - 1; j > i; j--) if ([...sets[j].S].some((c) => sets[i].S.has(c))) { for (const c of sets[j].S) sets[i].S.add(c); sets[i].items.push(...sets[j].items); sets.splice(j, 1); j = sets.length; }
  const e = [], used = {};
  for (const { S, items: I } of sets) {
    const lo = [0, 1, 2].map((k) => Math.min(...[...S].map((c) => c.lo[k]))), hi = [0, 1, 2].map((k) => Math.max(...[...S].map((c) => c.hi[k])));
    if (hi[0] - lo[0] > 2 * WIDE || hi[2] - lo[2] > 2 * WIDE || hi[1] - lo[1] > HIGH) continue;
    if (STAY.some(([x, z]) => Math.hypot(I[0].x + at[0] - x, I[0].z + at[2] - z) < 2.5 && hi[1] - lo[1] > 2)) continue;
    if (hi[1] - lo[1] > 2 && I.length > 2) continue;                              // (a roof on its legs)
    if (firm.some(([x, z, h, top]) => x > lo[0] - h && x < hi[0] + h && z > lo[2] - h && z < hi[2] + h && top > lo[1])) continue;      // (part of something with a large box of its own)
    const high = hi[1] - lo[1], wide = Math.max(hi[0] - lo[0], hi[2] - lo[2]), kinds = [...S].map((c) => c.part), stony = kinds.some((k) => /concrete|granite|stone|plaster/.test(k));
    if (kinds.every((k) => /plaster|bronze|granite|stone|marble/.test(k)) && high > 1.2) continue;              // (a statue)
    if (wide > 2.8 && (high > 3 || kinds.includes('boards'))) continue;                                       // (a small tree, a booth)
    const thick = Math.max(...I.map((q) => q.r)), kg = Math.round(high > 3 ? Math.min(260, 25 + 16 * high + 200 * thick) : Math.min(480, Math.max(6, 6 + (stony ? 420 : 75) * Math.min(1.5, high) * 4 * Math.min(I.reduce((m, q) => m + q.hx * q.hz, 0), 1.2))));
    const x = I.reduce((s, q) => s + q.x, 0) / I.length, z = I.reduce((s, q) => s + q.z, 0) / I.length, t = {};
    for (const c of S) (t[`${c.model} ${c.part}`] ||= []).push(...c.t);
    for (const k of Object.keys(t)) { t[k] = runs(t[k]); const q = L.find((l) => `${l.model} ${l.part}` === k); used[k] = [q.n, q.t]; }
    const f = (v) => Math.round(v * 100) / 100, y = Math.max(lo[1], Math.min(...I.map((q) => q.top - 0.3), lo[1] + 0.3));
    e.push({ p: I.filter((q) => q.p !== undefined).map((q) => q.p), b: I.filter((q) => q.b !== undefined).map((q) => q.b), at: [f(x), f(y), f(z)], box: [...lo, ...hi].map(f), kg, r: I.map((q) => [f(q.x - x), f(q.z - z), f(q.r)]), t });
    loose += I.length;
  }
  if (items.length) console.log(`${name}: ${items.length} posts and small boxes, ${e.reduce((s, q) => s + q.p.length + q.b.length, 0)} of them give way`);
  if (show) for (const q of e) console.log(`   ${q.kg} kg, ${(q.box[4] - q.box[1]).toFixed(1)} m high, ${(q.box[3] - q.box[0]).toFixed(1)} x ${(q.box[5] - q.box[2]).toFixed(1)}, at ${(q.at[0] + at[0]).toFixed(1)} ${(q.at[2] + at[2]).toFixed(1)}  ${Object.keys(q.t).join(', ')}`);
  if (e.length) out[name] = { m: used, e };
}
console.log(`${city}: ${loose} of ${all}`);
if (!show) fs.writeFileSync(`src/world/${city}/loose.json`, `{\n${Object.entries(out).map(([k, v]) => `${JSON.stringify(k)}:${JSON.stringify(v)}`).join(',\n')}\n}\n`);
