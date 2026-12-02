// The drag strip's messages through the real server (worker/index.js + worker/drag.js) with bots on plain sockets, no
// browser (2 Dec 2026, the drag scenarios: /mnt/project-files/drag-tests/SCENARIOS.md): who may be challenged (the
// hello's `dg`, told to the others in 'join' and 'welcome'), a challenge said no to and yes to, both lanes kept and
// the race of two starting once both are in, a third bot in a pair of its own meanwhile, two races of two at once (shared
// lanes, Martin 2 Dec 2026), a rematch kept for the one asked, a bot leaving mid-race, four races starting together. Needs the game's server:
//   npm run build && npx wrangler dev --port 8787 --persist-to <empty dir>
//   node tools/drag-bots-test.mjs [ws://localhost:8787]
import assert from 'node:assert/strict';

const base = process.argv.slice(2).find((v) => v.startsWith('ws')) || 'ws://localhost:8787';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let k = 0;
async function bot(name, dg = true) {
  const ws = new WebSocket(`${base}/api/ws?w=bot${Date.now() % 1e6}${k++}&i=1&r=1`);
  const b = { name, ws, got: [], id: '' };
  ws.onmessage = (e) => { if (typeof e.data !== 'string' || e.data[0] !== '{') return; let m; try { m = JSON.parse(e.data); } catch { return; } b.got.push(m); if (m.t === 'welcome') b.id = m.id; };
  await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  ws.send(JSON.stringify({ t: 'hello', b: 1, name, car: 'f40', ...(dg ? { dg: 1 } : {}) }));
  for (let i = 0; i < 100 && !b.id; i++) await sleep(50);
  assert.ok(b.id, `${name} welcomed`);
  // (on the map, as a driver: the drag desk does not ask, but the lists do)
  ws.send(JSON.stringify({ t: 'at', w: 'map' }));
  return b;
}
const say = (b, m) => b.ws.send(JSON.stringify({ t: 'drag', ...m }));
// the next message of this kind (after `from`), waiting up to ms
async function wait(b, pred, ms = 4000, from = 0) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { const m = b.got.slice(from).find(pred); if (m) return m; await sleep(25); }
  return null;
}
const op = (o, extra = {}) => (m) => m.t === 'drag' && m.op === o && Object.entries(extra).every(([k, v]) => m[k] === v);
let n = 0;
const ok = (s) => { n++; console.log(`  ok ${s}`); };

const A = await bot('Ann'), B = await bot('Bob'), C = await bot('Cid'), P = await bot('Phone', false);
// who can drag: told to the others as they join, and in the welcome's list
const joinC = await wait(A, (m) => m.t === 'join' && m.id === C.id);
const joinP = await wait(A, (m) => m.t === 'join' && m.id === P.id);
assert.equal(joinC?.dg, 1); assert.equal(joinP?.dg, undefined);
const D = await bot('Dee');
const wl = D.got.find((m) => m.t === 'welcome');
assert.equal(wl.players.find((p) => p.id === A.id)?.dg, 1); assert.equal(wl.players.find((p) => p.id === P.id)?.dg, undefined);
ok('who can drag: told in join and welcome');

// a page without the strip cannot be challenged
say(A, { op: 'ch', id: P.id });
assert.equal((await wait(A, op('chno', { id: P.id })))?.why, 'cannot');
assert.equal(P.got.some(op('ch')), false);
ok('C12 a page without the strip: cannot');
await sleep(3100);

// declined
let mark = B.got.length;
say(A, { op: 'ch', id: B.id });
const q = await wait(B, op('ch', { id: A.id }), 4000, mark);
assert.equal(q?.name, 'Ann');
assert.equal(C.got.some(op('ch')), false, 'nobody else hears it');
say(B, { op: 'chno', id: A.id });
assert.equal((await wait(A, op('chno', { id: B.id, why: 'no' })))?.name, 'Bob');
ok('M7 a challenge said no to');
await sleep(3100);

// accepted: both lanes kept, Cid in a pair of his own, the race starts once both are in
mark = A.got.length;
say(A, { op: 'ch', id: B.id });
await wait(B, op('ch', { id: A.id }), 4000, B.got.length - 1);
say(B, { op: 'chok', id: A.id });
const ga = await wait(A, op('chgo'), 4000, mark), gb = await wait(B, op('chgo'), 4000);
assert.deepEqual([ga?.l, gb?.l, ga?.id, gb?.id], [0, 1, B.id, A.id]);
const kept = await wait(C, (m) => op('lanes')(m) && m.p.some((p) => p[0]?.w && p[1]?.w));
assert.ok(kept, 'everyone sees both lanes kept');
say(C, { op: 'in', l: 1 });
assert.ok(await wait(C, (m) => op('lanes')(m) && m.p.some((p) => !p[0] && p[1]?.id === C.id)), 'Cid waits in a pair of his own');
assert.equal(C.got.some(op('no')), false);
say(C, { op: 'out' });
say(A, { op: 'in', l: 0 });
await sleep(400);
assert.equal(A.got.slice(mark).some(op('go')), false, 'no race before Bob is there');
say(B, { op: 'in', l: 1 });
const go = await wait(C, (m) => op('go')(m) && m.l[0] === A.id && m.l[1] === B.id);
assert.ok(go && go.go - Date.now() > 5000, 'the race of two, seen by Cid too');
ok('M6 C9 a challenge said yes to: lanes kept, Cid not in them, the race');

// a third bot challenging during the race: a race of their own beside it
await sleep(3100);
say(C, { op: 'ch', id: D.id });
await wait(D, op('ch', { id: C.id }));
say(D, { op: 'chok', id: C.id });
const gc = await wait(C, op('chgo')), gd = await wait(D, op('chgo'));
say(C, { op: 'in', l: gc.l }); say(D, { op: 'in', l: gd.l });
const goCD = await wait(A, (m) => op('go')(m) && m.l.includes(C.id) && m.l.includes(D.id));
assert.ok(goCD && goCD.run !== go.run, 'a second race while the first is on');
ok('C6 P1 a challenge while the strip races: a race of their own beside it');

// both runs end; Ann asks for a rematch, Bob's lane kept, Cid cannot take it, Bob says no: Cid can
const r = { rt: 0.3, et: 12, t60: 2, t330: 5, t8: 8, t1000: 10, v8: 150, vq: 200, red: 0, foul: 0, dnf: 0, tot: 12.3 };
say(A, { op: 'end', run: go.run, r }); say(A, { op: 'out' });
say(B, { op: 'end', run: go.run, r: { ...r, et: 12.2, tot: 12.5 } }); say(B, { op: 'out' });
for (const x of [C, D]) { say(x, { op: 'end', run: goCD.run, r }); say(x, { op: 'out' }); }
assert.ok(await wait(A, (m) => op('res', { id: B.id })(m) && m.r.et === 12.2), 'Bob\'s figures to Ann');
mark = B.got.length;
say(A, { op: 're', id: B.id, l: 0 });
assert.ok(await wait(B, op('re', { id: A.id }), 4000, mark));
say(A, { op: 'in', l: 0 });
const am = A.got.length;
say(C, { op: 'in', l: 1 });
await sleep(500);
assert.equal(A.got.slice(am).some(op('go')), false, 'Cid does not race Ann while Bob answers');
say(B, { op: 'reno', id: A.id });
assert.ok(await wait(A, op('reno', { id: B.id })));
const go2 = await wait(A, (m) => op('go')(m) && m.l[0] === A.id && m.l[1] === C.id, 4000);
assert.ok(go2, 'Ann races Cid now (both alone in opposite lanes)');
ok('M4 C10 a rematch said no to: lane kept meanwhile, then free');

// Cid's socket goes mid-race: his lane free, Ann's race goes on (her figures still come)
C.ws.close();
assert.ok(await wait(A, (m) => op('lanes')(m) && m.p.some((p) => p[1] === null && p[0]?.id === A.id), 6000), 'Cid\'s lane free');
ok('D2 a driver gone mid-race: their lane free');

// a challenge to one who leaves before answering: the asker told
await sleep(3100);
say(A, { op: 'end', run: go2.run, r }); say(A, { op: 'out' });
mark = A.got.length;
say(A, { op: 'ch', id: D.id });
await wait(D, op('ch', { id: A.id }));
D.ws.close();
assert.equal((await wait(A, op('chno', { id: D.id }), 6000, mark))?.why, 'gone');
ok('D7 the one challenged leaves: the asker told');
for (const x of [A, B, P]) x.ws.close();
await sleep(500);

// four races starting together: four in the right lane, four in the left
const E = [];
for (let i = 0; i < 8; i++) E.push(await bot(`Q${i}`));
for (let i = 0; i < 4; i++) { say(E[i], { op: 'in', l: 0 }); await sleep(60); }
const em = E[0].got.length;
for (let i = 4; i < 8; i++) say(E[i], { op: 'in', l: 1 });
const t4 = Date.now();
let gos = [];
while (Date.now() - t4 < 4000 && gos.length < 4) { gos = E[0].got.slice(em).filter(op('go')); await sleep(50); }
assert.deepEqual(gos.map((g) => g.l.map((id) => E.findIndex((x) => x.id === id)).join('')), ['04', '15', '26', '37']);
// the feed of one goes to their own opponent only
const fm = E.map((x) => x.got.length);
E[1].ws.send(JSON.stringify({ t: 'dp', a: [1, 5.5, 2, 3, Date.now()] }));
await sleep(400);
assert.deepEqual(E.map((x, i) => x.got.slice(fm[i]).filter((m) => m.t === 'dp').length), [0, 0, 0, 0, 0, 1, 0, 0]);
ok('P1 four races starting together, each its own feed');
// all four end, in a jumble: each race judged once with its own two runs, told to all as its own history entry
const http = base.replace(/^ws/, 'http');
const h0 = (await (await fetch(`${http}/api/draghist`)).json()).list.length;
const hm = E[0].got.length;
const rr = (et) => ({ rt: 0.3, et, t60: 2, t330: 5, t8: 8, t1000: 10, v8: 150, vq: 200, red: 0, foul: 0, dnf: 0, tot: et + 0.3 });
for (const i of [3, 4, 1, 6, 0, 7, 2, 5]) { const g = gos[i % 4]; say(E[i], { op: 'end', run: g.run, r: rr(12 + i / 10) }); say(E[i], { op: 'out' }); }
const t5 = Date.now();
let hs = [];
while (Date.now() - t5 < 4000 && hs.length < 4) { hs = E[0].got.slice(hm).filter(op('hist')); await sleep(50); }
assert.equal(hs.length, 4, 'four history entries');
assert.deepEqual(hs.map((h) => h.e.l.map((x) => x.name).join(' ')).sort(), ['Q0 Q4', 'Q1 Q5', 'Q2 Q6', 'Q3 Q7']);
const h1 = (await (await fetch(`${http}/api/draghist`)).json()).list.length;
assert.equal(h1 - h0, 4, 'kept by the lobby too');
assert.ok(await wait(E[0], (m) => op('lanes')(m) && m.p.length === 0, 3000, hm), 'the strip empty again');
ok('P1b four races ending in a jumble: each judged once, four history entries, the strip empty');
for (const x of E) x.ws.close();
console.log(`OK: ${n} drag scenarios through the server with bots`);
