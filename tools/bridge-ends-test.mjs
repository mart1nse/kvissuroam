// Does a street run smoothly onto each bridge and off it again: node tools/bridge-ends-test.mjs city=hel [box=x0,z0,x1,z1] [at=x,z] [list] [json=file]
// (city=<folder of public/data>, an attached town's too; none is Tartu; dev server not needed, a minute for a big city; at= prints the heights along each lane by that spot)
//
// Every drivable street that goes over a bridge is walked as a car's wheels go, each lane's two wheels, from 60 m before the bridge to 60 m past it on
// whatever goes on straightest there, both edges of the bridge being where a car notices. What is counted, within REACH m of a bridge's end:
//   step   the ground jumps between two points a hand's breadth apart (a lip, a gap)
//   kink   the slope before a point and after it, 4 m each, differ: how hard the car is thrown up or let down (per cent)
//   tilt   how much the ground's lean to the side changes within 3 m (one wheel dropped)
import { existsSync, readFileSync, writeFileSync, mkdtempSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { writeWorld } from './world-node.mjs';

const arg = (n) => (process.argv.find((a) => a.startsWith(`${n}=`)) || '').slice(n.length + 1);
const root = join(dirname(fileURLToPath(import.meta.url)), '..'), DATA = process.env.OT_DATA || join(root, 'public/data', arg('city'), '/');
const DIRS = [DATA].concat({ tapa: [join(root, 'public/data/tln')], rongu: [join(root, 'public/data')] }[arg('city')] || []);      // (a town at the end of a city's road: the rest is the city's)
const STEP = 0.05, KINK = 5, TILT = 4, REACH = 14;
globalThis.fetch = async (name) => {
  let buf = null;
  for (const d of DIRS) if (!buf) try { buf = readFileSync(join(d, String(name).replace(/^data\//, ''))); } catch { /* the next */ }
  if (!buf) return { ok: false };
  if (buf[0] === 0x1f && buf[1] === 0x8b) buf = gunzipSync(buf);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  return { ok: true, arrayBuffer: async () => ab, json: async () => JSON.parse(buf.toString('utf8')) };
};
const dir = mkdtempSync(join(tmpdir(), 'be-'));
writeFileSync(join(dir, 'city.mjs'), `export const DATA = '', ATTACHED = '', TOWN_DATA = '', BORN_NEW = ${['hel', 'riga'].includes(arg('city'))}, RIGA = ${arg('city') === 'riga'};\n`);
writeFileSync(join(dir, 'jobs.mjs'), 'export const jobs = { add(f) { const g = f(); if (g && g.next) for (const _ of g); }, late: () => false };\n');
writeWorld(root, dir);
const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
const world = await loadWorldData();

const look = arg('at').split(',').map(Number), box = arg('at') ? [look[0] - 40, look[1] - 40, look[0] + 40, look[1] + 40] : arg('box').split(',').map(Number), inBox = (p) => box.length !== 4 || (p[0] >= box[0] && p[0] < box[2] && p[1] >= box[1] && p[1] < box[3]);
const DRIVABLE = (r) => !['Rada', 'Kergliiklustee', 'Raudtee'].includes(r.type) && r.w >= 3;
const squares = new Map();                                 // (the town's own first, then its city's)
for (const d of DIRS) if (existsSync(join(d, 'sv'))) for (const f of readdirSync(join(d, 'sv'))) if (f.endsWith('.json') && !squares.has(f)) squares.set(f, join(d, 'sv', f));
const ALL = world.vectors.roads.concat([...squares.values()].flatMap((f) => JSON.parse(readFileSync(f, 'utf8')).roads || [])).filter((r) => r.pts.length > 1 && DRIVABLE(r));
const key = (p) => `${Math.round(p[0] * 2)}_${Math.round(p[1] * 2)}`, ends = new Map();
ALL.forEach((r, i) => { for (const p of [r.pts[0], r.pts.at(-1)]) { const k = key(p); if (!ends.has(k)) ends.set(k, []); ends.get(k).push(i); } });
const len = (P) => P.reduce((s, p, i) => (i ? s + Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) : 0), 0);

const there = new Map(), onMap = (x, z) => { const k = `${Math.floor((x + 800) / 640)}_${Math.floor((z + 800) / 640)}`; if (!there.has(k)) there.set(k, DIRS.some((d) => existsSync(join(d, `sec/${k}.kvs`)))); return there.get(k); };

// a street and what goes on straightest from its two ends, `far` m of it
function chain(i, far = 60) {
  let P = ALL[i].pts.map((p) => [p[0], p[1]]);
  const used = new Set([i]);
  for (const back of [false, true]) {
    for (let more = far; more > 0;) {
      const tip = back ? P[0] : P.at(-1), prev = back ? P[1] : P.at(-2), dx = tip[0] - prev[0], dz = tip[1] - prev[1];
      let best = null;
      for (const j of ends.get(key(tip)) || []) {
        if (used.has(j)) continue;
        let q = ALL[j].pts;
        if (key(q[0]) !== key(tip)) q = q.slice().reverse();
        const ex = q[1][0] - q[0][0], ez = q[1][1] - q[0][1], c = (dx * ex + dz * ez) / (Math.hypot(dx, dz) * Math.hypot(ex, ez) || 1);
        if (c > 0.7 && (!best || c > best[0])) best = [c, j, q];
      }
      if (!best) break;
      used.add(best[1]); more -= len(best[2]);
      P = back ? best[2].slice(1).reverse().map((p) => [p[0], p[1]]).concat(P) : P.concat(best[2].slice(1).map((p) => [p[0], p[1]]));
    }
  }
  P.bridge = [...used].some((j) => j !== i && ALL[j].e === 1);
  return P;
}
const D = 0.25;
function walk(P) {
  const out = [];
  for (let i = 0, rest = 0; i < P.length - 1; i++) {
    const a = P[i], b = P[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (l < 1e-6) continue;
    let s = rest;
    for (; s < l; s += D) out.push([a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l, (b[0] - a[0]) / l, (b[1] - a[1]) / l]);
    rest = s - l;
  }
  // (the way it points, eased round the line's corners)
  const n = out.length, sx = new Float64Array(n + 1), sz = new Float64Array(n + 1);
  for (let i = 0; i < n; i++) { sx[i + 1] = sx[i] + out[i][2]; sz[i + 1] = sz[i] + out[i][3]; }
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 12), b = Math.min(n, i + 13), x = sx[b] - sx[a], z = sz[b] - sz[a], l = Math.hypot(x, z) || 1; out[i][2] = x / l; out[i][3] = z / l; }
  return out;
}
const onto = (x, z, y) => world.decks.some((d) => x > d.x0 && x < d.x1 && z > d.z0 && z < d.z1 && d.pts.some((p) => Math.abs(p[0] - x) < 40 && Math.abs(p[1] - z) < 40)) && world.floorAt(x, z, y + 0.6) > world.heightAt(x, z) + 0.02;

const found = [], tried = new Set(), sides = new Set(), all = { step: [], kink: [], tilt: [] };
let streets = 0, bridgeEnds = 0;
const spans = world.decks;                                  // (the lids over a tunnel's trench too: a street runs onto one as onto a bridge)
const over = (p, q) => spans.some((d) => {                 // (a long straight street may have no point of its own by the bridge)
  if (Math.max(p[0], q[0]) < d.x0 || Math.min(p[0], q[0]) > d.x1 || Math.max(p[1], q[1]) < d.z0 || Math.min(p[1], q[1]) > d.z1) return false;
  const c = d.pts[d.pts.length >> 1], x = q[0] - p[0], z = q[1] - p[1], t = Math.min(1, Math.max(0, ((c[0] - p[0]) * x + (c[1] - p[1]) * z) / (x * x + z * z || 1)));
  const u = p[0] + x * t, v = p[1] + z * t;
  return u > d.x0 && u < d.x1 && v > d.z0 && v < d.z1;
});
const near = (r) => (r.pts.some((p) => inBox(p)) || r.pts.some((p, i) => i && inBox([(p[0] + r.pts[i - 1][0]) / 2, (p[1] + r.pts[i - 1][1]) / 2]))) && (r.e === 1 || r.pts.some((p, i) => i && over(r.pts[i - 1], p)));
for (let i = 0; i < ALL.length; i++) {
  const r = ALL[i];
  if (r.e === -1 || !near(r)) continue;
  const P = chain(i), line = walk(P), w = r.w;
  if (r.e !== 1 && P.bridge) continue;                    // (walked from the bridge itself)
  if (line.length < 60) continue;
  for (const p of [line[0], line[line.length >> 1], line.at(-1)]) await world.loadAround(p[0], p[1], 200);
  for (let k = 0; k < line.length; k += 400) await world.loadAround(line[k][0], line[k][1], 120);
  streets++;
  // Where its own level is sure: on a bridge's street its middle, else a spot of it that lies under no bridge
  let half = [r.pts[0][0], r.pts[0][1]];
  for (let k = 1, left = len(r.pts) / 2; k < r.pts.length && left > 0; k++) {
    const [a, b] = [r.pts[k - 1], r.pts[k]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), f = Math.min(1, left / (l || 1));
    half = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; left -= l;
  }
  let from = -1, best = 1e9;
  for (let k = 0; k < line.length; k++) {
    const q = Math.hypot(line[k][0] - half[0], line[k][1] - half[1]);
    if (q < best && onMap(line[k][0], line[k][1]) && (r.e === 1 || !world.decks.some((d) => line[k][0] > d.x0 && line[k][0] < d.x1 && line[k][1] > d.z0 && line[k][1] < d.z1) || world.topAt(line[k][0], line[k][1], 1) < world.heightAt(line[k][0], line[k][1]) + 0.05)) { best = q; from = k; }
  }
  if (from < 0) continue;
  const lanes = w >= 11 ? [-w / 2 + 2, -w / 6, w / 6, w / 2 - 2] : w >= 5.5 ? [-w / 4, w / 4] : [0];
  for (const lane of lanes) {
    const H = [];
    for (const off of [lane - 0.75, lane + 0.75]) {
      const h = new Float64Array(line.length).fill(NaN), at = (k) => [line[k][0] - line[k][3] * off, line[k][1] + line[k][2] * off];
      const y0 = world.topAt(...at(from), r.e || 0);          // (a street on a bridge, in a tunnel, or on the ground: a tunnel's lid too)
      for (const way of [1, -1]) for (let k = from, y = y0; k >= 0 && k < line.length; k += way) {
        const [x, z] = at(k);
        if (!onMap(x, z) || !world.ready(x, z)) break;
        h[k] = y = world.groundAt(x, z, y + 0.4);
      }
      H.push(h);
    }
    const on = line.map((p, k) => { const y = (H[0][k] + H[1][k]) / 2; return y === y && onto(p[0] - p[3] * lane, p[1] + p[2] * lane, y); });
    for (let k = 1; k < line.length; k++) {
      if (on[k] === on[k - 1]) continue;
      const p = line[k], at = [p[0] - p[3] * lane, p[1] + p[2] * lane], id = `${Math.round(at[0] / 3)}_${Math.round(at[1] / 3)}`;
      if (tried.has(id) || !inBox(at)) continue;
      // both wheels stay on the bridge on its side (4 m, or as long as it is) and off it on the other: a lane wider than its bridge runs along the
      // railing, which holds a car there
      const s = on[k] ? 1 : -1, first = on[k] ? k : k - 1;
      let whole = true;
      for (let e = first + 2 * s, n = 0; n < 15 && e >= 0 && e < line.length; e += s, n++) {
        const up = H.map((h, q) => { const o = lane + (q ? 0.75 : -0.75); return onto(line[e][0] - line[e][3] * o, line[e][1] + line[e][2] * o, h[e]); });
        if (n > 6 && !up[0] && !up[1]) break;
        if (!up[0] || !up[1]) { whole = false; break; }
      }
      for (let e = first - 5 * s, n = 0; whole && n < 9 && e >= 0 && e < line.length; e -= s, n++) if (on[e]) whole = false;
      // (and a railing before it says the same)
      const p1 = line[first], out = [0, 0, 0, 0];
      for (let e = first, n = 0; whole && n < 9 && e >= 0 && e < line.length; e += s, n++) {
        const y = (H[0][e] + H[1][e]) / 2;
        if (y === y && world.railPush(line[e][0] - line[e][3] * lane, line[e][1] + line[e][2] * lane, y, 0.9, out) && (out[2] > 0.35 || (out[0] * p1[2] + out[1] * p1[3]) * s > 0.2)) whole = false;
      }
      if (!whole) { sides.add(id); continue; }
      tried.add(id); bridgeEnds++;
      const m = REACH / D, worst = { step: 0, kink: 0, tilt: 0 }, where = {};
      for (let e = Math.max(16, k - m); e < Math.min(line.length - 17, k + m); e++) {
        const note = (what, v) => { if (v > worst[what]) { worst[what] = v; where[what] = [line[e][0] - line[e][3] * lane, line[e][1] + line[e][2] * lane]; } };
        for (const h of H) {
          const slope = (h[e + 8] - h[e - 8]) / (16 * D);
          note('step', Math.abs(h[e + 1] - h[e] - slope * D));
          note('kink', Math.abs((h[e + 16] - h[e + 1]) - (h[e - 1] - h[e - 16])) / (15 * D) * 100);
        }
        note('tilt', Math.abs((H[0][e + 6] - H[1][e + 6]) - (H[0][e - 6] - H[1][e - 6])) / 1.5 * 100);
      }
      for (const q in all) all[q].push(worst[q]);
      if (arg('at') && Math.hypot(at[0] - look[0], at[1] - look[1]) < 6) {
        console.log(`${r.name || r.type} ${w} m, lane ${lane.toFixed(1)}, ${on[k] ? 'onto' : 'off'} at ${at.map((v) => v.toFixed(1))}: step ${(worst.step * 100).toFixed(0)} cm, kink ${worst.kink.toFixed(1)}, tilt ${worst.tilt.toFixed(1)}`);
        for (let e = Math.max(0, k - 64); e < Math.min(line.length, k + 65); e += Math.abs(e - k) < 8 ? 1 : 4) {
          const q = [line[e][0] - line[e][3] * lane, line[e][1] + line[e][2] * lane];
          console.log(`   ${String(((e - k) * D).toFixed(2)).padStart(6)}  ${H.map((h) => h[e].toFixed(2)).join(' ')}  ${on[e] ? 'deck' : '    '} ground ${world.heightAt(q[0], q[1]).toFixed(2)}`);
        }
      }
      if (worst.step > STEP || worst.kink > KINK || worst.tilt > TILT) found.push({ name: r.name || r.type, w, lane: +lane.toFixed(1), on: on[k], x: +at[0].toFixed(1), z: +at[1].toFixed(1), step: +worst.step.toFixed(2), kink: +worst.kink.toFixed(1), tilt: +worst.tilt.toFixed(1), at: where[worst.step > STEP ? 'step' : worst.kink > KINK ? 'kink' : 'tilt'].map((v) => +v.toFixed(1)), road: i });
    }
  }
}
const share = (l, q) => { const s = l.slice().sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(q * s.length))] : 0; };
console.log(`${arg('city') || 'tartu'}: ${streets} streets over bridges, ${bridgeEnds} lanes' bridge ends (${sides.size} more run along a railing or over a bridge's corner)`);
for (const [q, unit, k, lim] of [['step', 'cm', 100, STEP], ['kink', '%', 1, KINK], ['tilt', '%', 1, TILT]]) console.log(`  ${q}  half of them under ${(share(all[q], 0.5) * k).toFixed(1)} ${unit}, nine tenths ${(share(all[q], 0.9) * k).toFixed(1)}, all but one in a hundred ${(share(all[q], 0.99) * k).toFixed(1)}; ${all[q].filter((v) => v > lim).length} over ${lim * k}`);
if (process.argv.includes('list')) for (const f of found.sort((a, b) => Math.max(b.step * 100, b.kink, b.tilt) - Math.max(a.step * 100, a.kink, a.tilt))) console.log(`  step ${String(Math.round(f.step * 100)).padStart(3)} cm  kink ${String(f.kink).padStart(5)} %  tilt ${String(f.tilt).padStart(5)} %  ${f.name} (${f.w} m, lane ${f.lane}) at (${f.at})`);
if (arg('json')) writeFileSync(arg('json'), JSON.stringify(found));
console.log(found.length ? `${found.length} to smooth` : 'all smooth');

// And the streets that run by a bridge, down beside it or under it: a bank of earth, a step or a trench across one. Each is walked in the middle, from
// where it is clearest of the bridges, a metre at a time; its slope is to change by under BANK over 4 m within 24 m of a bridge (tools/bake/street_kinks.py).
const BANK = 0.22, EDGE = 6, spots = new Set(), cell = (x, z) => `${Math.floor(x / 24)},${Math.floor(z / 24)}`;
for (const d of world.decks) for (const p of d.pts) for (let a = -24; a <= 24; a += 24) for (let b = -24; b <= 24; b += 24) spots.add(cell(p[0] + a, p[1] + b));
const banks = [];
let beside = 0;
for (const r of ALL) {
  if (r.e || r.w < 4) continue;
  const P = [];
  for (let i = 1; i < r.pts.length; i++) {
    const [a, b] = [r.pts[i - 1], r.pts[i]], m = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1])));
    for (let k = i > 1 ? 1 : 0; k <= m; k++) P.push([a[0] + (b[0] - a[0]) * k / m, a[1] + (b[1] - a[1]) * k / m]);
  }
  if (P.length < 9 || !P.some((p) => inBox(p) && spots.has(cell(...p)))) continue;
  beside++;
  let from = 0, far = -1e9;
  P.forEach(([x, z], i) => {
    let e = 1e9;
    for (const d of world.decks) if (x > d.x0 - 40 && x < d.x1 + 40 && z > d.z0 - 40 && z < d.z1 + 40) for (const p of d.pts) e = Math.min(e, Math.hypot(p[0] - x, p[1] - z) - d.hw);
    if (e > far && onMap(x, z)) { far = e; from = i; }
  });
  const Y = new Array(P.length).fill(NaN);
  for (const way of [1, -1]) for (let i = from, y = null; i >= 0 && i < P.length; i += way) {
    const [x, z] = P[i];
    if (!onMap(x, z)) break;
    await world.loadAround(x, z, 60);
    Y[i] = y = world.groundAt(x, z, y === null ? world.heightAt(x, z) + 0.5 : y + 0.6);
  }
  let worst = null;
  for (let i = 4; i < P.length - 4; i++) {
    const [x, z] = P[i], k = (Y[i + 4] - 2 * Y[i] + Y[i - 4]) / 4;
    if (Math.abs(k) > Math.max(BANK, Math.abs(worst?.k ?? 0)) && inBox(P[i]) && spots.has(cell(x, z)) && onMap(x - EDGE, z) && onMap(x + EDGE, z) && onMap(x, z - EDGE) && onMap(x, z + EDGE)) worst = { k, x, z, n: r.name || r.type, w: r.w };
  }
  if (worst) banks.push(worst);
}
banks.sort((a, b) => Math.abs(b.k) - Math.abs(a.k));
console.log(`  beside and under bridges ${beside} streets; a bank or a trench across ${banks.length}`);
for (const b of banks.slice(0, process.argv.includes('list') ? 200 : 8)) console.log(`    ${(b.k * 100).toFixed(0)} %  ${b.n} (${b.w} m) at (${b.x.toFixed(0)},${b.z.toFixed(0)})`);
