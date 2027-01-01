// Laps forged or changed on their way to the board, on the three tracks of Finland and Riga's that are held to the line their car was seen on
// (worker/seenline.js; Martin, 26 Dec 2026: "do cheating and edge case and innovative approaches checks for ahvenisto rallycross, ahvenisto circuit,
// helsinki thunder track"). No page and no players' drives: the room's own code (worker/index.js) on a database in memory, and a made-up lap of
// each track along its own line, sent the way a page sends one: a mark at the line, places as it drives, the finish, then the lap and its drive.
//  - an honest lap stands, with a second and more lost to a long frame too;
//  - none of these does: the same drive in less time, a car seen wide of the track whose drive says it was not, a lap cut short under a whole one's
//    drive, one seen only at its end, another car's lap; and a lap under another name stands under its driver's;
//  - online races on the two circuits, as the server follows them (worker/follow.js): a whole lap finishes, one with a stretch left out does not, nor
//    one that goes over from Ahvenisto's one road to the other where the lap crosses itself.
//   node tools/lap-cheat-test.mjs   (some 10 seconds)
import { registerHooks } from 'node:module';
import { readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { DatabaseSync } from 'node:sqlite';
registerHooks({
  resolve: (s, c, n) => (s === 'cloudflare:workers' ? { url: 'cf:workers', shortCircuit: true, format: 'module' } : n(s, c)),
  load: (u, c, n) => (u === 'cf:workers' ? { format: 'module', shortCircuit: true, source: 'export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } } export class WorkerEntrypoint {}' }
    : u.endsWith('.json') ? { format: 'module', shortCircuit: true, source: `export default ${readFileSync(new URL(u), 'utf8')}` } : n(u, c)),
});
globalThis.WebSocketRequestResponsePair = class {};
const root = new URL('..', import.meta.url).href, J = (p) => JSON.parse(readFileSync(new URL(p, root)));
const { Lobby } = await import(`${root}worker/index.js`);
const { courseOf } = await import(`${root}worker/follow.js`);
const { gridOf, GRID_LINE } = await import(`${root}src/race/grid.js`);
let bad = 0;
const check = (ok, what, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

// ---- a room, on a clock of the test's own
let clock = Date.UTC(2027, 0, 5, 9);
Date.now = () => clock;
function room(city) {
  const db = new DatabaseSync(':memory:'), id = (n) => ({ n, equals: (o) => o.n === n });
  const sql = { exec(q, ...a) { const s = db.prepare(q); let rows = []; if (/^\s*(SELECT|PRAGMA)/i.test(q)) rows = s.all(...a); else s.run(...a); return { toArray: () => rows, one: () => rows[0], [Symbol.iterator]: () => rows[Symbol.iterator]() }; } };
  const none = async () => {}, storage = { sql, get: none, put: none, setAlarm: none, getAlarm: async () => null, deleteAlarm: none, transactionSync: (f) => f() };
  const L = new Lobby({ id: id(city), storage, getWebSockets: () => [], setWebSocketAutoResponse() {}, waitUntil() {}, blockConcurrencyWhile: (f) => f() }, { LOBBY: { idFromName: id }, SHOW_HIDDEN: '1' });
  L.readTicket = async (k) => (k ? { sid: k, t0: 0 } : null);
  L.db = db;
  return L;
}

// ---- a made-up drive: a line of points at the speeds a 190E can keep there, ten places a second as a replay has them
const F = 21;                                     // (figures a place)
function drive(line, { top = 32, lat = 3.5, up = 1.6, down = 3.5 } = {}) {
  const n = line.length, at = [0], v = [];
  for (let i = 1; i < n; i++) at.push(at[i - 1] + Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]));
  const way = (i, k = 3) => { const a = line[Math.max(0, i - k)], b = line[Math.min(n - 1, i + k)]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); };
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  for (let i = 0; i < n; i++) { const a = Math.max(0, i - 4), b = Math.min(n - 1, i + 4); v.push(Math.min(top, Math.sqrt(lat / Math.max(1e-4, Math.abs(wrap(way(b) - way(a))) / (at[b] - at[a]))))); }
  for (let i = 1; i < n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] ** 2 + 2 * up * (at[i] - at[i - 1])));
  for (let i = n - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] ** 2 + 2 * down * (at[i + 1] - at[i])));
  const t = [0]; for (let i = 1; i < n; i++) t.push(t[i - 1] + (at[i] - at[i - 1]) / ((v[i] + v[i - 1]) / 2));
  const ms = Math.round(t[n - 1] * 1000), rows = [];
  for (let k = 0, i = 0; k <= Math.ceil(ms / 100); k++) {
    const s = Math.min(t[n - 1], k / 10); while (i < n - 2 && t[i + 1] < s) i++;
    const u = (s - t[i]) / (t[i + 1] - t[i]), a = line[i], b = line[i + 1], r = new Array(F).fill(0), w = way(i), last = rows.at(-1)?.[3] ?? 1000 * w;
    r[0] = (a[0] + (b[0] - a[0]) * u) * 100; r[1] = (a[1] + (b[1] - a[1]) * u) * 100; r[3] = last + 1000 * wrap(w + wrap(way(i + 1) - w) * u - last / 1000);
    rows.push(r.map(Math.round));
  }
  return { ms, rows };
}
// the same places, driven in s seconds less
function quicker(d, s) {
  const ms = d.ms - s * 1000, k = d.ms / ms, last = d.rows.length - 1;
  return { ms, rows: Array.from({ length: Math.ceil(ms / 100) + 1 }, (_, i) => { const u = Math.min(last, Math.min(ms, i * 100) * k / 100), a = Math.floor(u), b = Math.min(last, a + 1); return d.rows[a].map((q, j) => Math.round(q + (d.rows[b][j] - q) * (u - a))); }) };
}
const pack = ({ ms, rows }) => { const o = [1, F, ms, rows.length], p = new Array(F).fill(0); for (const r of rows) for (let k = 0; k < F; k++) { o.push(r[k] - p[k]); p[k] = r[k]; } return gzipSync(Buffer.from(o.join(','))).toString('base64'); };

// what was driven (live), and what is sent of it (post); knows: who the server knew at the wheel; seenFrom: the ms from which it saw the car
async function play(city, { live, post = live, car = 'w201', name = 'Driver', knows = { car, name }, track, freeze = 0, seenFrom = 0 }) {
  const L = room(city), t0 = clock, sid = 'A', me = { id: 'c1', sid, ...knows };
  L.lapMark(sid, 's', 0, clock, 'c1', NaN, false, me);
  live.rows.forEach((r, i) => {
    const lost = i > 120 ? freeze : 0, on = Math.min(live.ms, i * 100) + lost;
    clock = t0 + on + 40;
    if (i % 3 === 0 && on >= seenFrom) L.lapPlace(sid, r[0] / 100, r[1] / 100, clock, 'c1', r[3] / 1000, (t0 + on) % 60000, lost);
  });
  clock = t0 + live.ms + freeze + 60;
  L.lapMark(sid, 'f', post.ms, clock, 'c1', NaN, false, me);
  clock += 300;
  const send = async (p, b) => (await L.fetch(new Request(`https://x${p}`, { method: 'POST', body: JSON.stringify(b), headers: { 'cf-connecting-ip': '1.2.3.4' } }))).json();
  await send('/api/lap', { name, car, ms: post.ms, k: sid, ago: 1, track, pen: 0 });
  const b = await send('/api/replay', { k: sid, car, track, ms: post.ms, z: pack(post) });
  const row = L.db.prepare('SELECT name, hold FROM laps WHERE sid = ? AND ms = ?').get(sid, post.ms), why = L.db.prepare('SELECT why FROM replay_refused ORDER BY id DESC LIMIT 1').get()?.why;
  clock += 100000;
  return { ok: !!b.ok && !!row && !row.hold, name: row?.name, why: b.ok ? '' : why || b.error || 'no such lap' };
}

// ---- the three tracks: each its line from start to finish, once round
const ring = (P, from = 0) => [...P.slice(from), ...P.slice(0, from), P[from]].map((q) => [q[0], q[1]]);
// (a line pulled `out` metres to one side between two of its points, eased in and out)
const pulled = (L, a, b, out) => L.map((q, i) => { if (i <= a || i >= b) return q; const u = Math.min(1, (i - a) / 15, (b - i) / 15), p = L[i - 1], n = L[i + 1], l = Math.hypot(n[0] - p[0], n[1] - p[1]), m = out * u * u * (3 - 2 * u); return [q[0] - (n[1] - p[1]) / l * m, q[1] + (n[0] - p[0]) / l * m]; });
const AHV = J('src/race/ahvenisto.json'), THU = J('src/race/thunder.json'), RX = J('src/race/ahvrx.json'), BIK = J('src/race/bikernieki.json');
const TRACKS = [
  { name: 'Ahvenisto circuit', city: 'hameenlinna', track: 'toomemagi', line: ring(AHV.pts), lap: AHV, wide: [AHV.hw, [700, 760]], skips: [['a lap with 200 m left out', 300, 400], ['one that goes over to the other road where the lap crosses itself', 555, 965, true]] },
  { name: 'Ahvenisto rallycross', city: 'hameenlinna', track: 'rx', line: ring(RX.pts, RX.finish), top: 20, cut: [140, 420] },
  { name: 'Helsinki Thunder', city: 'helsinki', track: 'toomemagi', line: ring(THU.pts), lap: THU, wide: [THU.hw, [380, 440]], skips: [['a lap with 200 m left out', 300, 400]] },
  { name: 'Biķernieki', city: 'riga', track: 'toomemagi', line: ring(BIK.pts), lap: BIK, wide: [BIK.hw, [1140, 1200]], skips: [['a lap with 200 m left out', 300, 400]] },
];
for (const T of TRACKS) {
  const live = drive(T.line, { top: T.top }), go = (o) => play(T.city, { live, track: T.track, ...o }), s = (d) => (d.ms / 1000).toFixed(1);
  let r = await go({});
  check(r.ok, `${T.name}: an honest lap of ${s(live)} s stands`, r.why);
  r = await go({ freeze: 1500 });
  check(r.ok, '  and one whose game stood still for 1.5 s', r.why);
  for (const q of [0.6, 1.5, 3.3]) { r = await go({ post: quicker(live, q) }); check(!r.ok, `  the same drive sent ${q} s quicker does not`, r.why); }
  r = await go({ knows: { car: 'enyaq', name: 'Driver' } });
  check(!r.ok, '  nor one driven in another car', r.why);
  r = await go({ name: 'Somebody', knows: { car: 'w201', name: 'Driver' } });
  check(r.name === 'Driver', '  under another name it is its driver\'s', r.name);
  r = await go({ seenFrom: live.ms * 0.7 });
  check(!r.ok, '  nor one seen only in its last third', r.why);
  // (wide of the track for some 100 m, told back onto it in the drive that is sent; where no free ground is drawn (ahvrelax.js, bikrelax.js, thunderrelax.js), or there is nothing to refuse)
  if (T.wide) {
    const [hw] = T.wide, [a, b] = T.wide[1], out = pulled(T.line, a, b, Math.max(...hw.slice(a, b)) + 4), wide = drive(out, { top: T.top });
    r = await go({ live: wide });
    check(!r.ok && !/line:/.test(r.why), '  a lap wide of the track without its penalty', r.why);
    const back = { ms: wide.ms, rows: wide.rows.map((q) => { let i = 0, d = 1e18; T.line.forEach((l, k) => { const e = (out[k][0] - q[0] / 100) ** 2 + (out[k][1] - q[1] / 100) ** 2; if (e < d) { d = e; i = k; } }); return i <= a || i >= b ? q : q.map((w, k) => (k < 2 ? Math.round(w + 100 * (T.line[i][k] - out[i][k])) : w)); }) };
    r = await go({ live: wide, post: back });
    check(!r.ok, '  and the same with its places moved back onto the track', r.why);
  }
  // (a stretch of it left out, a whole lap's drive sent)
  if (T.cut) {
    const [a, b] = T.cut, short = drive([...T.line.slice(0, a), ...Array.from({ length: 40 }, (_, k) => [0, 1].map((q) => T.line[a][q] + (T.line[b][q] - T.line[a][q]) * k / 40)), ...T.line.slice(b)], { top: 12 });
    const whole = quicker(live, (live.ms - short.ms) / 1000);
    r = await go({ live: short, post: { ...whole, ms: short.ms } });
    check(!r.ok, '  a whole lap\'s drive for one that cut across', r.why);
  }
}

// ---- races: a car on the grid, the lights at 10 s, then the lap's middle line; skip: [from, to], points left out
for (const T of TRACKS.filter((q) => q.lap)) {
  const C = courseOf(T.city), G = gridOf(T.lap), t = GRID_LINE - 2.8, grid = [G.A[0] + G.ux * t, G.A[1] + G.uz * t], P = T.line, N = P.length;
  check(!!C.PT, `${T.name}, races: the pace table is of the lap's gates as they are`, 'else: node tools/race/pace-geometric.mjs');
  let s0 = 0; P.forEach((q, i) => { if (i > N / 2 && Math.hypot(q[0] - grid[0], q[1] - grid[1]) < Math.hypot(P[s0][0] - grid[0], P[s0][1] - grid[1])) s0 = i; });
  const race = (skip) => {
    const r = {}, f = C.newFollow(1), path = [grid, ...P.slice(s0 + 2), ...P.slice(1), ...P.slice(1, 6)], from = N - s0 - 2, seen = [];
    let now = 0, v = 0, i = 0, [x, z] = grid;
    const at = () => { const e = C.follow(r, f, x, z, now, 10000, false, now % 60000, 0); if (e) seen.push(e); now += 100; };
    while (now < 10000) at();
    while (i < path.length - 1) {
      v = Math.min(30, v + 0.4);
      for (let left = v * 0.1; left > 0 && i < path.length - 1;) { const [bx, bz] = path[i + 1], l = Math.hypot(bx - x, bz - z); if (l <= left) { left -= l; x = bx; z = bz; i++; } else { x += (bx - x) / l * left; z += (bz - z) / l * left; left = 0; } }
      if (skip && i >= from + skip[0] && i < from + skip[1]) { i = from + skip[1]; if (!skip[2]) [x, z] = path[i]; }
      at();
    }
    return seen.includes('finish');
  };
  check(race(), '  a whole lap finishes');
  for (const [what, ...skip] of T.skips) check(!race(skip), `  ${what} does not`);
}
process.exit(bad ? 1 : 0);
