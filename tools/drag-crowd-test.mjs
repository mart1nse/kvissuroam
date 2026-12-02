// Thirty drag racers going in and out of races at once (Martin 2 Dec 2026: "any potential issues where there are like
// 30 dragracers simultaneously going into the races back and forth"), as bots through the real server
// (worker/index.js + worker/drag.js), with onlookers who only listen. Each racer picks a lane as the page does (the one
// opposite somebody waiting alone, else either), races, sends its figures, then at random: back to the line, a rematch
// asked, a practice, a challenge to another racer, a socket lost mid-run and back, or a break. Checks while it runs:
// nobody waits alone opposite somebody else waiting alone for long (no race between them), every race starts with
// both its drivers, every race of two ends in one history entry, the strip empty at the end; and measures what an
// onlooker's page is sent (drag messages a second and their bytes). Needs the game's server:
//   npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-crowd-test.mjs [ws://localhost:8787] [racers=30] [watchers=20] [secs=180]
import assert from 'node:assert/strict';
import { createRequire } from 'module';
// (the ws package: a header of its own for each bot's address, one household's 30 sockets being the server's limit)
const WS = createRequire(import.meta.url)('ws');

const arg = (k, d) => Number(process.argv.find((v) => v.startsWith(`${k}=`))?.slice(k.length + 1) ?? d);
const base = process.argv.slice(2).find((v) => v.startsWith('ws')) || 'ws://localhost:8787';
const N = arg('racers', 30), W = arg('watchers', 20), SECS = arg('secs', 180);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const rnd = (a, b) => a + Math.random() * (b - a);
let k = 0;
const pairs = { p: [], at: 0 };          // the strip as last told (to the first watcher)
const gos = new Map(), hist = [];        // run: { l, at }; history entries told
const watch = { n: 0, bytes: 0, byOp: {} };
async function bot(name, racer) {
  const n = k++;
  const ws = new WS(`${base}/api/ws?w=crowd${Date.now() % 1e6}${n}&i=1&r=1`, { headers: { 'cf-connecting-ip': `10.9.${n >> 8}.${n & 255}` } });
  const b = { name, ws, id: '', got: [], racer, open: true };
  ws.onmessage = (e) => {
    const data = String(e.data);
    if (data[0] !== '{') return;
    let m; try { m = JSON.parse(data); } catch { return; }
    if (m.t === 'welcome') b.id = m.id;
    if (!racer && m.t === 'drag') { watch.n++; watch.bytes += data.length; watch.byOp[m.op] = (watch.byOp[m.op] || 0) + 1; }
    if (m.t !== 'drag') return;
    b.got.push(m);
    if (b.got.length > 400) b.got.splice(0, 200);
    if (b === first) {
      if (m.op === 'lanes') { pairs.p = m.p; pairs.at = Date.now(); }
      if (m.op === 'go') gos.set(m.run, { l: m.l, at: Date.now() });
      if (m.op === 'hist') hist.push(m.e);
    }
  };
  ws.onclose = () => { if (b.ws === ws) b.open = false; };
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.send(JSON.stringify({ t: 'hello', b: 1, name, car: 'f40', dg: 1 }));
  for (let i = 0; i < 100 && !b.id; i++) await sleep(50);
  assert.ok(b.id, `${name} welcomed`);
  ws.send(JSON.stringify({ t: 'at', w: 'map' }));
  return b;
}
const say = (b, m) => { if (b.open) b.ws.send(JSON.stringify({ t: 'drag', ...m })); };
let first = null;
const watchers = [];
for (let i = 0; i < W; i++) { const w = await bot(`W${i}`, false); watchers.push(w); first ||= w; }
const racers = [];
for (let i = 0; i < N; i++) racers.push(await bot(`R${i}`, true));
const t0 = Date.now(), end = t0 + SECS * 1000;
watch.n = 0; watch.bytes = 0; watch.byOp = {};

const stats = { races: 0, practices: 0, rematches: 0, challenges: 0, drops: 0, noes: 0, full: 0 };
const fig = (et) => ({ rt: rnd(0.2, 0.6), et, t60: 2, t330: 5, t8: 8, t1000: 10, v8: 150, vq: 200, red: 0, foul: 0, dnf: 0, tot: et + 0.4 });
// the page's pick (src/race/drag.js goLine): opposite somebody waiting alone, else either
const pick = (me) => {
  for (const l of [0, 1]) if (pairs.p.some((p) => !p[l] && p[1 - l] && !p[1 - l].run && !p[1 - l].w && p[1 - l].id !== me)) return l;
  return Math.random() < 0.5 ? 0 : 1;
};
const wait = async (b, pred, ms) => { const tt = Date.now(); while (Date.now() - tt < ms) { const m = b.got.find(pred); if (m) return m; await sleep(40); } return null; };
async function life(b) {
  let lane = pick(b.id);
  while (Date.now() < end) {
    b.got.length = 0;
    say(b, { op: 'in', l: lane });
    // waiting on the line: a race, or after a while a practice, or a challenge to somebody
    const go = await wait(b, (m) => (m.op === 'go' && m.l.includes(b.id)) || m.op === 'chgo' || m.op === 'no', rnd(8000, 20000));
    if (go?.op === 'no') { if (go.why === 'full') stats.full++; else stats.noes++; await sleep(rnd(1000, 3000)); lane = pick(b.id); continue; }
    if (go?.op === 'chgo') { lane = go.l; continue; }
    if (!go) {
      const r = Math.random();
      if (r < 0.4) {
        say(b, { op: 'solo', go: Date.now() + 2000 });
        const g = await wait(b, (m) => m.op === 'go' && m.l.includes(b.id), 3000);
        if (g) { stats.practices++; await sleep(Math.max(0, g.go - Date.now()) + rnd(8000, 14000)); say(b, { op: 'end', run: g.run, r: fig(12) }); say(b, { op: 'out' }); lane = 1 - lane; }
        continue;
      }
      if (r < 0.6) {
        const o = racers[Math.floor(Math.random() * racers.length)];
        if (o !== b) { stats.challenges++; say(b, { op: 'ch', id: o.id }); }
      }
      continue;
    }
    // the race of two: green, the run, the figures, out
    const mine = go.l.indexOf(b.id), opp = go.l[1 - mine];
    await sleep(Math.max(0, go.go - Date.now()));
    if (Math.random() < 0.05) {
      // (a socket lost mid-run, and back on a new one a few seconds later)
      stats.drops++;
      b.ws.close(); b.open = false;
      await sleep(rnd(2000, 5000));
      const nb = await bot(b.name, true);
      Object.assign(b, { ws: nb.ws, id: nb.id, got: nb.got, open: true });
      nb.ws.onclose = () => { if (b.ws === nb.ws) b.open = false; };
      lane = pick(b.id);
      continue;
    }
    await sleep(rnd(9000, 14000));
    say(b, { op: 'end', run: go.run, r: fig(rnd(11, 13)) });
    say(b, { op: 'out' });
    if (mine === 0) stats.races++;
    const r = Math.random();
    if (r < 0.3) { stats.rematches++; lane = 1 - mine; say(b, { op: 're', id: opp, l: lane }); }
    else if (r < 0.5) await sleep(rnd(3000, 10000));      // (a break: off the strip a while)
    else lane = r < 0.75 ? mine : pick(b.id);
    await sleep(rnd(300, 1500));
  }
}
// answering: a challenge or a rematch asked of a racer, yes or no
setInterval(() => {
  for (const b of racers) {
    for (const m of b.got.splice(0)) {
      if (m.op === 'ch') say(b, { op: Math.random() < 0.6 ? 'chok' : 'chno', id: m.id });
      else b.got.push(m);
    }
  }
}, 300).unref?.();
// the checks while it runs: nobody alone opposite somebody alone for over 2 s; how many pairs
const alone = new Map();
let maxPairs = 0, worstAlone = 0, samples = 0;
const look = setInterval(() => {
  samples++;
  maxPairs = Math.max(maxPairs, pairs.p.length);
  const lone = (l) => pairs.p.filter((p) => p[l] && !p[1 - l] && !p[l].run && !p[l].w).map((p) => p[l].id);
  const both = lone(0).length && lone(1).length;
  const key = both ? `${lone(0)[0]}|${lone(1)[0]}` : '';
  if (key) { if (!alone.has(key)) alone.set(key, Date.now()); worstAlone = Math.max(worstAlone, Date.now() - alone.get(key)); } else alone.clear();
}, 250);
await Promise.all(racers.map((b) => life(b)));
clearInterval(look);
const secs = (Date.now() - t0) / 1000;
// the end: everybody out, the strip empty
for (const b of racers) say(b, { op: 'out' });
await sleep(1500);
const per = watch.n / secs / W, kb = watch.bytes / secs / 1024 / W;
console.log(`${N} racers, ${W} onlookers, ${secs.toFixed(0)} s: races ${gos.size} started (${stats.races} run to the end by both), practices ${stats.practices}, rematches asked ${stats.rematches}, challenges ${stats.challenges}, sockets lost mid-run ${stats.drops}, 'no' ${stats.noes}, full ${stats.full}`);
console.log(`the strip: at most ${maxPairs} pairs at once; longest two waiting alone in opposite lanes: ${worstAlone} ms`);
console.log(`an onlooker was sent ${per.toFixed(1)} drag messages a second, ${kb.toFixed(2)} KB/s: ${JSON.stringify(Object.fromEntries(Object.entries(watch.byOp).map(([o, c]) => [o, +(c / W / secs).toFixed(2)])))} a second`);
const races = [...gos.values()].filter((g) => g.l[0] && g.l[1]);
const hd = hist.filter((h) => h.k === 'd').length;
console.log(`history: ${hd} races of two kept for ${races.length} started (a race whose driver left mid-run is judged too)`);
assert.equal(stats.full, 0, 'never full with 30 racers');
assert.ok(worstAlone < 2000, 'two drivers alone in opposite lanes are put together at once');
assert.ok(races.every((g) => g.l[0] !== g.l[1]), 'no race against oneself');
assert.ok(hd >= races.length - 2 * N && hd <= races.length, 'about one history entry a race (those still open at the end aside)');
assert.equal(pairs.p.length, 0, `the strip empty at the end: ${JSON.stringify(pairs.p)}`);
console.log('OK: 30 drag racers in and out of races at once');
for (const b of [...racers, ...watchers]) try { b.ws.close(); } catch { /* closed */ }
process.exit(0);
