// The drag strip's server side (worker/drag.js) through the scenarios of 2 Dec 2026 (Martin: "do some drag scenario
// testing. Find ways when multiple drags are happening and starting. Also when rematch is declined, when it is
// approved"; the list: /mnt/project-files/drag-tests/SCENARIOS.md): several drivers at once, challenges from the
// online list, rematches, drivers leaving, the lobby waking from hibernation. Fast (node, no browser):
//   node tools/drag-scenarios-test.mjs
import assert from 'node:assert/strict';
import { DragDesk, PAIRS_MAX } from '../worker/drag.js';
import { STRIP_O, STRIP_U } from '../src/race/dragrules.js';

let all = [], socks = [], kept = [], refused = [];
const lobby = { broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: (t) => kept.push(t), dragRefused: (m, r, why) => refused.push(why) };
const sock = (id, name, extra = { dc: 1 }) => {
  let att = JSON.stringify({ id, name, car: 'f40', ip: `ip-${id}`, ...extra });
  const ws = { id, got: [], send: (s) => ws.got.push(JSON.parse(s)), deserializeAttachment: () => JSON.parse(att), serializeAttachment: (a) => { att = JSON.stringify(a); } };
  socks.push(ws);
  return ws;
};
const me = (ws) => ws.deserializeAttachment();
let desk;
const say = (ws, m) => desk.message(ws, me(ws), { t: 'drag', ...m });
const last = (op) => all.filter((m) => m.op === op).at(-1);
const got = (ws, op) => ws.got.filter((m) => m.op === op).at(-1);
// the races on the strip, a pair of lanes each; one pair (or none) as its two lanes
const pairs = () => desk.view().p.map((p) => p.map((l) => l && `${l.id}${l.run ? '*' : ''}${l.w ? '~' : ''}`));
const lanes = () => (pairs().length <= 1 ? pairs()[0] || [null, null] : pairs());
const L = (id) => desk.find(id).e;
const goes = () => all.filter((m) => m.op === 'go').length;
const fresh = () => { all = []; socks = []; kept = []; refused = []; desk = new DragDesk(lobby); };
// a place on the strip: d along it from the line, w across (left lane -5.5)
const at = (d, w) => [STRIP_O[0] + STRIP_U[0] * d - STRIP_U[1] * w, STRIP_O[1] + STRIP_U[1] * d + STRIP_U[0] * w];
let n = 0;
const ok = (name, fn) => { fn(); n++; console.log(`  ok ${name}`); };

// ---- M6 a challenge accepted: both lanes kept, both told their lane, the race starts once both are in
ok('M6 challenge accepted, race starts when both are on the line', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  assert.deepEqual(got(B, 'ch'), { t: 'drag', op: 'ch', id: 'a', name: 'Ann', car: 'f40' });
  assert.equal(all.length, 0, 'a challenge is told to nobody else');
  say(B, { op: 'chok', id: 'a' });
  assert.deepEqual(got(A, 'chgo'), { t: 'drag', op: 'chgo', id: 'b', name: 'Bob', l: 0 });
  assert.deepEqual(got(B, 'chgo'), { t: 'drag', op: 'chgo', id: 'a', name: 'Ann', l: 1 });
  assert.deepEqual(lanes(), ['a~', 'b~']);
  say(A, { op: 'in', l: 0 });
  assert.equal(goes(), 0, 'no race while Bob is on his way');
  assert.deepEqual(lanes(), ['a', 'b~']);
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
  assert.deepEqual(lanes(), ['a*', 'b*']);
});
// ---- G1 into the garage from the line (Martin 2 Dec: accepted, opened the garage waiting for the lights, pulled out)
ok('G1 the garage from the line keeps the lane; back with in, the race starts', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  say(A, { op: 'in', l: 0 });
  say(A, { op: 'hold' });
  assert.deepEqual(lanes(), ['a~', 'b~']);
  say(B, { op: 'in', l: 1 });
  assert.equal(goes(), 0, 'no race while Ann is in the garage');
  assert.deepEqual(lanes(), ['a~', 'b']);
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
// ---- G2 the garage in a race's start procedure, before green (Martin 4 Dec 2026: "if i agree rematch then allow me to
// change car until lights out"): the race off with no history, both lanes kept, the other told why, a new car, a new go
ok('G2 the garage before green holds the start; back in another car, the race starts again', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'in', l: 1 });
  const g1 = last('go');
  assert.deepEqual(lanes(), ['a*', 'b*']);
  say(A, { op: 'hold', run: g1.run });
  assert.deepEqual(last('off'), { t: 'drag', op: 'off', run: g1.run, id: 'a', why: 'garage' }, 'everyone told the start is held');
  assert.deepEqual(lanes(), ['a~', 'b'], 'Ann kept, Bob waits on his line');
  assert.equal(desk.view().p[0][0].g, 1, 'Ann shown as changing car');
  assert.ok(!desk.open.has(g1.run), 'the called-off race has no history');
  // (woken from hibernation meanwhile: still kept, still in the garage)
  desk = new DragDesk(lobby);
  assert.deepEqual(lanes(), ['a~', 'b']);
  assert.equal(desk.view().p[0][0].g, 1);
  // (another driver cannot take Bob's race meanwhile)
  const C = sock('c', 'Cid');
  say(C, { op: 'in', l: 0 });
  assert.equal(goes(), 1, 'no race for anyone else in that pair');
  say(C, { op: 'out' });
  // back in a different car
  A.serializeAttachment({ ...me(A), car: 'm3' });
  say(A, { op: 'in', l: 0 });
  const g2 = last('go');
  assert.equal(goes(), 2, 'a new start');
  assert.deepEqual(g2.l, ['a', 'b']);
  assert.ok(!desk.view().p[0][0].g, 'no longer changing car');
  assert.equal(desk.open.get(g2.run).l[0].car, 'm3', 'the race goes down with the new car');
});
ok('G3 the garage too close to green, or a practice: leaving the run, nothing held', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = L('b').go = Date.now() + 50;
  say(A, { op: 'hold', run: g.run });
  assert.equal(all.filter((m) => m.op === 'off').length, 0, 'not called off');
  assert.deepEqual(lanes(), [null, 'b*'], 'Ann off her run, Bob races on');
  // a stale run name does nothing
  fresh();
  const C = sock('c', 'Cid'), D = sock('d', 'Dee');
  say(C, { op: 'in', l: 0 });
  say(D, { op: 'in', l: 1 });
  say(C, { op: 'hold', run: 'd999' });
  assert.deepEqual(lanes(), ['c*', 'd*']);
});
// ---- M7 declined, C14 spam, M8 taken back
ok('M7 declined: the asker hears no; C14 one challenge in 3 s; M8 taken back', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(A, { op: 'ch', id: 'b' });
  assert.equal(B.got.filter((m) => m.op === 'ch').length, 1, 'held back');
  say(B, { op: 'chno', id: 'a' });
  assert.deepEqual(got(A, 'chno'), { t: 'drag', op: 'chno', id: 'b', name: 'Bob', why: 'no' });
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(B, 'chno').why, 'gone', 'a yes after a no: nothing');
  assert.deepEqual(lanes(), [null, null]);
  desk.chAt.clear();
  say(A, { op: 'ch', id: 'b' });
  say(A, { op: 'chx', id: 'b' });
  assert.deepEqual(got(B, 'chx'), { t: 'drag', op: 'chx', id: 'a' });
  say(B, { op: 'chok', id: 'a' });
  assert.deepEqual(lanes(), [null, null], 'taken back: no race');
});
// ---- C15 a yes too late
ok('C15 a yes after 32 s: told, nobody moved', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  desk.ch.get('a').at -= 33000;
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(B, 'chno').why, 'gone');
  assert.equal(A.got.filter((m) => m.op === 'chgo').length, 0);
  assert.deepEqual(lanes(), [null, null]);
});
// ---- C12 who cannot be challenged
ok('C12 not to oneself, not to a page without the strip, not from one', () => {
  fresh();
  const A = sock('a', 'Ann'), P = sock('p', 'Phone', {}), G = sock('g', 'Ghost', { ghost: true, dc: 1 });
  say(A, { op: 'ch', id: 'a' });
  assert.equal(A.got.length, 0, 'oneself: nothing');
  say(A, { op: 'ch', id: 'p' });
  assert.equal(got(A, 'chno').why, 'cannot');
  assert.equal(P.got.length, 0);
  desk.chAt.clear();
  say(A, { op: 'ch', id: 'g' });
  assert.equal(got(A, 'chno').why, 'gone', 'a ghost is nobody: gone');
  desk.chAt.clear();
  say(P, { op: 'ch', id: 'a' });
  assert.equal(got(P, 'chno').why, 'cannot', 'a page without the strip cannot ask');
  assert.equal(A.got.filter((m) => m.op === 'ch').length, 0);
  desk.message(G, me(G), { t: 'drag', op: 'ch', id: 'a' });
  assert.equal(A.got.filter((m) => m.op === 'ch').length, 0, 'nor a ghost');
});
// ---- C5 both challenge each other
ok('C5 two drivers challenging each other: a yes from both', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'ch', id: 'a' });
  assert.ok(got(A, 'chgo') && got(B, 'chgo'));
  assert.deepEqual(lanes(), ['a~', 'b~']);
});
// ---- C4 two challenges to one driver: the yes to one tells the other no
ok('C4 two challenges to one driver: accepting one tells the other asker', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'c' });
  say(B, { op: 'ch', id: 'c' });
  assert.equal(C.got.filter((m) => m.op === 'ch').length, 2, 'both reach Cid (the page shows one, says busy to the next)');
  say(C, { op: 'chok', id: 'b' });
  assert.equal(got(A, 'chno').why, 'busy', 'Ann told Cid is racing');
  assert.deepEqual(lanes(), ['b~', 'c~']);
  say(C, { op: 'chok', id: 'a' });
  assert.equal(got(C, 'chno').why, 'gone', "Ann's challenge is off");
});
// ---- C6 / C7 the strip in use by others: shared lanes (Martin 2 Dec 2026), the two get a pair of their own
ok('C6 C7 a strip in use by others: the challenge gets a pair of its own, nobody moved', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid'), D = sock('d', 'Dee');
  say(A, { op: 'ch', id: 'b' });
  say(C, { op: 'in', l: 1 });                    // (Cid waits on a line, idle)
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(A, 'chgo').l, 0); assert.equal(got(B, 'chgo').l, 1);
  assert.deepEqual(lanes(), [[null, 'c'], ['a~', 'b~']], 'Cid left where he is');
  say(D, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['d', 'c'], 'Dee races Cid, not the kept pair');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
  assert.equal(goes(), 2, 'two races at once');
  desk.chAt.clear();
  const E = sock('e', 'Eve');
  say(E, { op: 'ch', id: 'a' });
  assert.equal(got(E, 'chno').why, 'busy', 'asked while on a run: busy, told at once');
});
ok('C8 the asker on the line already keeps their lane', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 1 });
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(A, 'chgo').l, 1); assert.equal(got(B, 'chgo').l, 0);
  assert.deepEqual(lanes(), ['b~', 'a'], "Ann's lane not kept again: hers already");
  say(B, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['b', 'a']);
});
ok('C8b the one challenged on the line already keeps theirs', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(B, { op: 'in', l: 0 });
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(B, 'chgo').l, 0); assert.equal(got(A, 'chgo').l, 1);
  say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['b', 'a']);
});
// ---- C9 a kept lane is not for a third car; C16 freed when nobody comes
ok('C9 a third car does not take a kept lane (a pair of its own); C16 a kept lane freed after a minute: the two alone race', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  say(C, { op: 'in', l: 1 });
  assert.equal(got(C, 'no'), undefined);
  assert.deepEqual(lanes(), [['a~', 'b~'], [null, 'c']]);
  say(A, { op: 'in', l: 0 });
  assert.equal(goes(), 0);
  L('b').wait = Date.now() - 1;
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'c'], 'Bob never came: Cid races Ann');
  assert.deepEqual(lanes(), ['a*', 'c*'], 'one pair left');
});
// ---- D7 the asker leaves before the answer, the one asked leaves
ok('D7 a driver leaving: their challenges off, the other side told; kept lane freed', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  desk.gone(me(A));
  assert.deepEqual(got(B, 'chx'), { t: 'drag', op: 'chx', id: 'a' });
  desk.chAt.clear();
  say(B, { op: 'ch', id: 'a' });
  desk.gone(me(A));
  assert.equal(got(B, 'chno').why, 'gone');
  desk.chAt.clear();
  say(B, { op: 'ch', id: 'a' });
  say(A, { op: 'chok', id: 'b' });
  desk.gone(me(B));
  assert.deepEqual(lanes(), [null, 'a~'], 'Bob gone: his kept lane free (the asker gets the right lane)');
});
// ---- D5 hibernation with lanes kept: woken, they are still kept (no race before both are there)
ok('D5 woken from hibernation with lanes kept: still waiting for both', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  say(A, { op: 'in', l: 0 });
  desk = new DragDesk(lobby);
  assert.deepEqual(lanes(), ['a', 'b~']);
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
// ---- server restart (every socket gone): nothing kept, the pages say 'in' again and race
ok('D4/D5 a restart: the pages say in again and the race starts', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  socks.forEach((w) => w.serializeAttachment({ ...me(w), dl: undefined, dw: undefined }));
  desk = new DragDesk(lobby);
  assert.deepEqual(lanes(), [null, null]);
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
// ---- M3 / M4 / C10 rematches
const raced = () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } }); say(A, { op: 'out' });
  say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12.1, red: 0, foul: 0, dnf: 0 } }); say(B, { op: 'out' });
  return { A, B, C };
};
ok('M3 rematch accepted: the other lane kept for the one asked, the race starts as they pull in', () => {
  const { A, B } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  assert.equal(got(B, 're').id, 'a');
  assert.deepEqual(lanes(), ['a~', 'b~']);
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), ['a', 'b~']);
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('C10 rematch asked: a third car does not take the lane kept for the other', () => {
  const { A, B, C } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  say(A, { op: 'in', l: 0 });
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(lanes(), [['a', 'b~'], [null, 'c']], 'Cid waits in a pair of his own');
  assert.equal(goes(), 1, 'no race with Cid');
});
ok('M4 rematch declined: the kept lane is free again, Ann waits on her line', () => {
  const { A, B, C } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'reno', id: 'a' });
  assert.equal(got(A, 'reno').id, 'b');
  assert.deepEqual(lanes(), ['a', null]);
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'c'], 'anyone may race her now');
});
ok('M5 rematch not answered: the kept lane freed after 32 s', () => {
  const { A } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  say(A, { op: 'in', l: 0 });
  L('b').wait = Date.now() - 1;
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), ['a', null]);
});
ok('C11 both ask for a rematch at once: both on their lines, one race', () => {
  const { A, B } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  say(B, { op: 're', id: 'a', l: 1 });
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  assert.equal(goes(), 2);
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('a rematch with somebody else waiting in the other lane: the two kept in a pair of their own', () => {
  const { A, B, C } = raced();
  say(C, { op: 'in', l: 1 });
  say(A, { op: 're', id: 'b', l: 0 });
  assert.equal(got(B, 're').id, 'a');
  assert.deepEqual(lanes(), [[null, 'c'], ['a~', 'b~']]);
  say(A, { op: 'in', l: 0 });
  assert.equal(goes(), 1, 'Ann does not race Cid: her lane is in the rematch pair');
  say(B, { op: 'reno', id: 'a' });
  assert.deepEqual(last('go').l, ['a', 'c'], 'Bob said no: Ann and Cid, alone in opposite lanes, race');
});
// ---- R1 Martin 3 Dec 2026: a deploy between the race and the REMATCH (the room forgot who raced whom): Bob back on his
// line, Ann's REMATCH went nowhere and the two stood in the same lane in pairs of their own, faded to each other
ok('R1 rematch after a restart of the room: both pages tell whom they raced, the rematch races', () => {
  raced();
  socks = []; desk = new DragDesk(lobby);
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'last', id: 'b' }); say(B, { op: 'last', id: 'a' });
  say(B, { op: 'in', l: 1 });
  say(A, { op: 're', id: 'b', l: 1 });
  assert.equal(got(B, 're')?.id, 'a', 'Bob asked');
  assert.equal(got(A, 'swap')?.l, 0, 'Ann over to the other lane');
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('R2 a rematch the room cannot pass on: the asker told at once (their page asks it as a challenge)', () => {
  raced();
  socks = []; desk = new DragDesk(lobby);
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(B, { op: 'in', l: 1 });
  say(A, { op: 're', id: 'b', l: 1 });
  assert.equal(got(B, 're'), undefined);
  assert.deepEqual(got(A, 'reno'), { t: 'drag', op: 'reno', id: 'b', why: 'lost' });
  say(A, { op: 'ch', id: 'b' });
  assert.equal(got(B, 'ch')?.id, 'a', 'the challenge reaches Bob');
});
ok('R3 a page cannot make up whom it raced: a rematch on its word alone is not passed on', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'last', id: 'b' });
  say(A, { op: 're', id: 'b', l: 0 });
  assert.equal(got(B, 're'), undefined);
  assert.equal(got(A, 'reno')?.why, 'lost');
  raced();
  const A2 = socks[0];
  say(A2, { op: 'last', id: 'c' });
  assert.equal(desk.last.get('a').opp, 'b', 'the room\'s own word stands');
});
// ---- C1 the same box at once, C2 a third car during a race, C3 a practice beside (shared lanes: every one races)
ok('C1 C2 C3 several drivers at once: the same box, a third car during a race, a practice beside', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 });
  assert.equal(got(B, 'no'), undefined, 'the same box: both wait, each in a pair');
  assert.deepEqual(lanes(), [['a', null], ['b', null]]);
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'c'], 'into the other lane: races the one who waited longest');
  assert.deepEqual(lanes(), [['a*', 'c*'], ['b', null]]);
  const D = sock('d', 'Dee');
  say(D, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['b', 'd'], 'a fourth car during the race: races Bob');
  assert.equal(goes(), 2);
  // a practice in one lane, a car into the other: a race of its own beside the practice
  fresh();
  const P = sock('p', 'Pia'), E = sock('e', 'Eve'), F = sock('f', 'Fred');
  say(P, { op: 'in', l: 0 }); say(P, { op: 'solo', go: Date.now() + 1000 });
  say(E, { op: 'in', l: 1 });
  assert.equal(goes(), 1, 'only the practice: Eve waits');
  assert.deepEqual(lanes(), [['p*', null], [null, 'e']]);
  say(F, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['f', 'e'], 'Fred races Eve beside the practice');
  say(P, { op: 'out' }); say(P, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), [['f*', 'e*'], ['p', null]], 'Pia back on her line, alone');
  say(P, { op: 'solo', go: Date.now() + 1000 });
  assert.equal(goes(), 3, 'another practice beside the race');
});
ok('a challenge to a driver on a practice run: busy', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(B, { op: 'in', l: 0 }); say(B, { op: 'solo', go: Date.now() + 1000 });
  say(A, { op: 'ch', id: 'b' });
  assert.equal(got(A, 'chno').why, 'busy');
});
ok('a new challenge from the same asker takes the last one back', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'b' });
  desk.chAt.clear();
  say(A, { op: 'ch', id: 'c' });
  assert.deepEqual(got(B, 'chx'), { t: 'drag', op: 'chx', id: 'a' });
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(B, 'chno').why, 'gone');
});
ok('a kept driver driving into the other box instead: theirs, the kept lane free', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'out' });
  assert.deepEqual(lanes(), ['a', null]);
});

// ---- several races at once (Martin 2 Dec 2026, "shared lanes, faded pairs")
ok('P1 four pairs start together: each pulls in opposite the one who waited longest', () => {
  fresh();
  const S = 'abcdefgh'.split('').map((c) => sock(c, c.toUpperCase()));
  for (const x of S.slice(0, 4)) say(x, { op: 'in', l: 0 });
  assert.equal(goes(), 0);
  for (const x of S.slice(4)) say(x, { op: 'in', l: 1 });
  assert.deepEqual(all.filter((m) => m.op === 'go').map((m) => m.l.join('')), ['ae', 'bf', 'cg', 'dh']);
  assert.equal(new Set(all.filter((m) => m.op === 'go').map((m) => m.run)).size, 4, 'four runs of their own');
  assert.deepEqual(lanes(), [['a*', 'e*'], ['b*', 'f*'], ['c*', 'g*'], ['d*', 'h*']]);
  // the place feed goes to one's own opponent only
  desk.feed(S[0], JSON.stringify({ t: 'dp', a: [1, 5.5, 3, 4, 5] }));
  assert.deepEqual(S[4].got.filter((m) => m.t === 'dp').map((m) => m.id), ['a']);
  assert.equal(S.filter((x) => x !== S[4]).some((x) => x.got.some((m) => m.t === 'dp')), false);
  // each judged by itself: Bob's figures do not end Ann's race, and the history keeps four races
  const hist = [];
  lobby.dragHist = (e) => hist.push(e);
  const runOf = (id) => L(id).run;
  for (const [x, y] of [[0, 4], [1, 5], [2, 6], [3, 7]]) {
    const run = runOf(S[x].id);
    say(S[x], { op: 'end', run, r: { rt: 0.3, et: 12 + x, red: 0, foul: 0, dnf: 0, tot: 12.3 + x } });
    assert.equal(hist.length, x, 'a race closes only with both of its runs in');
    say(S[y], { op: 'end', run, r: { rt: 0.3, et: 13, red: 0, foul: 0, dnf: 0, tot: 13.3 } });
  }
  assert.equal(hist.length, 4);
  assert.deepEqual(hist.map((h) => h.l.map((s) => s.name).join('')), ['AE', 'BF', 'CG', 'DH']);
  delete lobby.dragHist;
});
ok('P2 one leaving mid-race ends only their race; out and back in, they wait for a new opponent', () => {
  fresh();
  const [A, B, C, D] = ['a', 'b', 'c', 'd'].map((c) => sock(c, c.toUpperCase()));
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 }); say(C, { op: 'in', l: 0 }); say(D, { op: 'in', l: 1 });
  desk.gone(me(B));
  assert.deepEqual(lanes(), [['a*', null], ['c*', 'd*']]);
  say(A, { op: 'out' }); say(A, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), [['c*', 'd*'], ['a', null]]);
  const E = sock('e', 'E');
  say(E, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'e']);
});
ok('P3 a full strip (PAIRS_MAX races): the next car and the next challenge told so', () => {
  fresh();
  for (let i = 0; i < 2 * PAIRS_MAX; i++) say(sock(`x${i}`, `X${i}`), { op: 'in', l: i % 2 });
  assert.equal(goes(), PAIRS_MAX);
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(got(A, 'no'), { t: 'drag', op: 'no', l: 0, why: 'full' });
  say(A, { op: 'ch', id: 'b' }); say(B, { op: 'chok', id: 'a' });
  assert.equal(got(A, 'chno').why, 'strip'); assert.equal(got(B, 'chno').why, 'strip');
  // a race over: room again
  for (const id of ['x0', 'x1']) desk.gone({ id });
  say(A, { op: 'in', l: 0 });
  assert.equal(desk.find('a').k, 0);
});
ok('P4 woken from hibernation with two races and a waiting driver: all as they were', () => {
  fresh();
  const [A, B, C, D, E] = ['a', 'b', 'c', 'd', 'e'].map((c) => sock(c, c.toUpperCase()));
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 }); say(C, { op: 'in', l: 1 }); say(D, { op: 'in', l: 0 }); say(E, { op: 'in', l: 1 });
  const before = pairs();
  desk = new DragDesk(lobby);
  assert.deepEqual(pairs(), before);
  const F = sock('f', 'F');
  say(F, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['f', 'e']);
  say(D, { op: 'end', run: L('d').run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } });
  assert.equal(last('res').id, 'd', "a woken race's figures still go on");
});
ok('P5 a challenge between two who wait in different pairs: one pair, the race', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 });
  say(A, { op: 'ch', id: 'b' }); say(B, { op: 'chok', id: 'a' });
  assert.equal(got(A, 'chgo').l, 0); assert.equal(got(B, 'chgo').l, 1);
  assert.deepEqual(lanes(), ['a', 'b~'], 'Bob moved to the lane opposite Ann');
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});

// ---- second round (Martin 2 Dec 2026: "Now that the multiple drag races at once is possible, do some more testing")
ok('Q1 a rematch nobody answers: the kept lane runs out by itself (no other message), the asker races the next car', () => {
  const { A, C } = raced();
  say(A, { op: 're', id: 'b', l: 1 }); say(A, { op: 'in', l: 1 });
  assert.deepEqual(lanes(), ['b~', 'a']);
  const t0 = Date.now() + 33000;
  desk.seen('a', ...at(-2.3, -5.5), t0);
  assert.deepEqual(lanes(), [null, 'a'], 'freed by a car\'s place alone');
  assert.deepEqual(last('lanes').p.map((p) => p.map((x) => x?.id || null)), [[null, 'a']], 'and everyone told');
  say(C, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['c', 'a']);
});
ok('Q2 both back on their lines after a race (no rematch asked): they race again, before an older waiter', () => {
  const { A, B, C } = raced();
  say(C, { op: 'in', l: 0 });          // (Cid waits first)
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b'], 'Bob races Ann, his last opponent');
  assert.deepEqual(lanes(), [['c', null], ['a*', 'b*']]);
  const D = sock('d', 'Dee');
  say(D, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['c', 'd'], 'the next car races Cid');
});
ok('Q3 a racer back on a line without saying out (a lost message): their race judged at once, without them', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), hist = [];
  lobby.dragHist = (e) => hist.push(e);
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0, tot: 12.3 } });
  say(A, { op: 'in', l: 1 });
  assert.equal(hist.length, 1, 'judged at once, not two minutes later');
  assert.deepEqual(hist[0].l.map((x) => [x.name, x.win]), [['Ann', 0], ['Bob', 0]], "Ann no finish (Bob's own figures are not counted here: no drive seen)");
  assert.equal(hist[0].l[0].dnf, 1);
  delete lobby.dragHist;
});
ok('Q4 a practice asked for in the middle of a race of two: refused', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const run = L('a').run;
  say(A, { op: 'solo', go: Date.now() + 1000 });
  assert.equal(L('a').run, run, 'still the race');
  assert.equal(goes(), 1);
  // nor while waiting for a driver on the way
  fresh();
  const C = sock('c', 'Cid'), D = sock('d', 'Dee');
  say(C, { op: 'ch', id: 'd' }); say(D, { op: 'chok', id: 'c' }); say(C, { op: 'in', l: 0 });
  say(C, { op: 'solo', go: Date.now() + 1000 });
  assert.equal(goes(), 0, 'no practice while Dee is on the way');
});
ok('Q5 a car into the other lane during somebody\'s practice waits; the practice over, the two race', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(lanes(), [['a*', null], [null, 'b']]);
  say(A, { op: 'out' }); say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'b']);
  assert.deepEqual(lanes(), ['a*', 'b*'], 'one pair');
  // and the practice driver back in the same lane as the waiting one: two waiting side by side, no race
  fresh();
  const C = sock('c', 'Cid'), D = sock('d', 'Dee');
  say(C, { op: 'in', l: 1 }); say(C, { op: 'solo', go: Date.now() + 1000 });
  say(D, { op: 'in', l: 1 });
  say(C, { op: 'out' }); say(C, { op: 'in', l: 1 });
  assert.equal(goes(), 1);
  assert.deepEqual(lanes(), [[null, 'd'], [null, 'c']]);
});
ok('Q6 the strip full of drivers waiting in one lane (the strip full): a car into the other lane still races the first of them', () => {
  fresh();
  for (let i = 0; i < PAIRS_MAX; i++) say(sock(`x${i}`, `X${i}`), { op: 'in', l: 0 });
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 });
  assert.equal(got(A, 'no').why, 'full');
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['x0', 'b']);
});
ok('Q7 woken from hibernation: a new pair never takes a number still in use', () => {
  fresh();
  const [A, B, C] = ['a', 'b', 'c'].map((c) => sock(c, c.toUpperCase()));
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 }); say(C, { op: 'in', l: 0 });
  say(B, { op: 'out' });
  desk = new DragDesk(lobby);
  const D = sock('d', 'D');
  say(D, { op: 'in', l: 0 });
  const qs = desk.pairs.map((p) => p.q);
  assert.equal(new Set(qs).size, qs.length, `pair numbers ${qs}`);
  desk = new DragDesk(lobby);
  assert.deepEqual(pairs(), [['a', null], ['c', null], ['d', null]], 'and woken again: the same three');
});
ok('Q8 a challenge to one waiting alone while the challenger waits in the same lane: the challenger is moved across', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 1 }); say(C, { op: 'in', l: 1 });
  say(C, { op: 'ch', id: 'a' }); say(A, { op: 'chok', id: 'c' });
  assert.deepEqual([got(A, 'chgo').l, got(C, 'chgo').l], [0, 1], 'Cid keeps his lane, Ann is moved across');
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'c']);
  say(B, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), [['a*', 'c*'], ['b', null]]);
});
ok('Q9 the feed after a driver was moved into another pair goes to their new opponent only', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'b' }); say(B, { op: 'chok', id: 'a' });
  say(C, { op: 'in', l: 1 });
  say(A, { op: 'in', l: 0 });
  L('b').wait = Date.now() - 1;
  desk.seen('c', ...at(-2.3, -5.5), Date.now() + 2000);
  assert.deepEqual(last('go').l, ['a', 'c']);
  desk.feed(C, JSON.stringify({ t: 'dp', a: [1, -5.5, 2, 3, 4] }));
  assert.deepEqual([A.got.filter((m) => m.t === 'dp').length, B.got.filter((m) => m.t === 'dp').length], [1, 0]);
});

// ---- mixed choices after a race (Martin 2 Dec 2026: "clicked back to the line on one car and rematch on the other. they
// were taken to the same row ... check if the rematch partner is already standing on the line regardless what was chosen
// and pair them up"). After raced(): Ann was in the right lane (0), Bob in the left (1).
const swapTo = (ws) => ws.got.filter((m) => m.op === 'swap').at(-1);
ok('S1 Ann BACK TO THE LINE (her lane), then Bob REMATCH (the other lane: hers): Bob moved across, the race', () => {
  const { A, B } = raced();
  say(A, { op: 'in', l: 0 });
  say(B, { op: 're', id: 'a', l: 0 });
  assert.deepEqual(swapTo(B), { t: 'drag', op: 'swap', l: 1, id: 'a', name: 'Ann' });
  assert.deepEqual(lanes(), ['a', 'b~'], 'the lane opposite Ann kept for Bob');
  say(B, { op: 'in', l: 0 });                   // (his page said in before it heard: moved again)
  assert.equal(swapTo(B).l, 1);
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('S2 Bob REMATCH first, then Ann BACK TO THE LINE into the lane Bob took: Ann moved to the lane kept for her', () => {
  const { A, B } = raced();
  say(B, { op: 're', id: 'a', l: 0 });
  assert.deepEqual(lanes(), ['b~', 'a~']);
  say(B, { op: 'in', l: 0 });
  say(A, { op: 'in', l: 0 });
  assert.equal(swapTo(A).l, 1, 'Ann told her lane');
  assert.equal(A.got.some((m) => m.op === 'no'), false, 'no THAT LANE IS TAKEN');
  say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['b', 'a']);
});
ok('S3 no rematch asked: Ann back on her line, Bob into the same box (H, R, driving in): Bob moved across, the race', () => {
  const { A, B, C } = raced();
  say(A, { op: 'in', l: 0 });
  say(B, { op: 'in', l: 0 });
  assert.equal(swapTo(B).l, 1);
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(lanes(), [['a', 'b~'], [null, 'c']], 'Cid does not take the lane kept for Bob');
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('S4 both into the same lane at once after their race: the second moved across', () => {
  const { A, B } = raced();
  say(B, { op: 'in', l: 1 }); say(A, { op: 'in', l: 1 });
  assert.equal(swapTo(A).l, 0);
  say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'b']);
});
ok('S5 Ann raced Cid since: Bob no longer her partner, no moving across', () => {
  const { A, B, C } = raced();
  say(A, { op: 'in', l: 0 }); say(C, { op: 'in', l: 1 });
  const g = last('go');
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } }); say(A, { op: 'out' });
  say(C, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } }); say(C, { op: 'out' });
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 });
  assert.equal(swapTo(B), undefined);
  assert.deepEqual(lanes(), [['a', null], ['b', null]]);
});
ok('S6 Bob REMATCH while Ann is on a practice run: kept for later; Ann back on a line in Bob\'s lane: moved across', () => {
  const { A, B } = raced();
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  say(B, { op: 're', id: 'a', l: 0 });
  assert.equal(swapTo(B), undefined, 'nothing to move to: Ann is on a run');
  say(B, { op: 'in', l: 0 });
  assert.deepEqual(lanes(), [['a*', null], ['b', null]]);
  say(A, { op: 'out' }); say(A, { op: 'in', l: 0 });       // (R after a practice: the other lane, here hers again)
  assert.equal(swapTo(A).l, 1);
  say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['b', 'a']);
});
ok('S7 Ann waiting, but a lane kept opposite her for a challenge: Bob into her lane is not moved there', () => {
  const { A, B, C } = raced();
  say(A, { op: 'in', l: 0 });
  say(C, { op: 'ch', id: 'a' }); say(A, { op: 'chok', id: 'c' });
  say(B, { op: 'in', l: 0 });
  assert.equal(swapTo(B), undefined);
  assert.deepEqual(lanes(), [['a', 'c~'], ['b', null]]);
});
ok('S8 Bob REMATCH and Ann REMATCH at once, then both BACK TO THE LINE the same way: one race', () => {
  const { A, B } = raced();
  say(A, { op: 're', id: 'b', l: 1 }); say(B, { op: 're', id: 'a', l: 0 });
  say(A, { op: 'in', l: 1 }); say(B, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['b', 'a']);
  assert.equal(goes(), 2);
});

ok('S9 a race of two that one page could not join (off on its own practice run already): called off, the other waits again', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid'), hist = [];
  lobby.dragHist = (e) => hist.push(e);
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  say(C, { op: 'off', run: g.run });
  assert.equal(L('a').run, g.run, 'not by somebody else');
  say(A, { op: 'off', run: g.run });
  assert.deepEqual(last('off'), { t: 'drag', op: 'off', run: g.run, id: 'a' });
  assert.deepEqual(lanes(), [null, 'b'], 'Bob back to waiting, Ann off the strip');
  assert.equal(desk.open.has(g.run), false, 'no history for it');
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } });
  assert.equal(hist.length, 0);
  say(A, { op: 'in', l: 0 });
  assert.equal(last('go').l.join(), 'a,b', 'Ann back after her practice: the race');
  delete lobby.dragHist;
});
ok('S10 NEW OPPONENT: not paired with the last one, whatever lanes; the next car races them', () => {
  const { A, B, C } = raced();
  say(A, { op: 'in', l: 0, x: 'b' });
  say(B, { op: 'in', l: 1 });
  assert.equal(goes(), 1, 'Bob opposite Ann: no race');
  assert.deepEqual(lanes(), [['a', null], [null, 'b']]);
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'c'], 'Cid races Ann');
  // and Bob into her lane, or asking her for a rematch: not moved across to her
  const r = raced();
  say(r.A, { op: 'in', l: 0, x: 'b' });
  say(r.B, { op: 'in', l: 0 });
  assert.equal(swapTo(r.B), undefined);
  say(r.B, { op: 're', id: 'a', l: 1 });
  assert.equal(swapTo(r.B), undefined);
  assert.equal(goes(), 1);
});

ok('S11 Ann REMATCH as Bob presses NEW OPPONENT (3 Dec 2026 flow F48): no race between them, Ann told no', () => {
  const { A, B } = raced();
  say(A, { op: 'in', l: 1 });
  say(A, { op: 're', id: 'b', l: 1 });
  assert.ok(pairs().some((p) => p[0] === 'b~'), 'a lane kept for Bob opposite Ann');
  say(B, { op: 'in', l: 0, x: 'a' });
  assert.equal(goes(), 1, 'no second race between them');
  assert.equal(got(A, 'reno')?.id, 'b', 'Ann told Bob said no');
  assert.ok(!pairs().some((p) => p[0]?.startsWith('b') && p[1]?.startsWith('a')), 'not opposite each other');
});

// ---- ways to cheat (Martin 2 Dec 2026: "find cheat/hacking ways of drag"): the run's figures against where the server
// saw the car (src/race/dragrules.js seenRun)
// places ten a second from 2 s before green: f(t) gives [d, w] at t s after green
const drive = (id, k, f, until = 14) => { const l = L(id); for (let t = -2; t <= until; t += 0.1) { const [d, w] = f(t); desk.seen(id, ...at(d, w), l.go + t * 1000); } };
const honest = (et, lane = 0) => (t) => { const g = Math.max(0, t - 0.3) / et; return [-2.3 + 402.336 * g * g, lane ? -5.5 : 5.5]; };
const fig = { rt: 0.3, et: 12.4, t60: 2.4, t330: 5.2, t8: 8.1, t1000: 10.1, v8: 160, vq: 200, red: 0, foul: 0, dnf: 0, tot: 12.7 };
// a practice whose green was 20 s ago, its places as `f`, its figures `r`
const practice = (A, f, r = fig) => { say(A, { op: 'out' }); say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go'); L('a').go = Date.now() - 13500; if (f) drive('a', 0, f); say(A, { op: 'end', run: g.run, r, inp: 'kb' }); };
ok('H0 an honest run goes on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  practice(A, honest(12.4));
  assert.equal(kept.length, 1, refused.join());
});
ok('H1 figures with no drive behind them (sent by hand): not on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  practice(A, null);
  assert.deepEqual([kept.length, refused], [0, ['unseen']]);
});
ok('H2 the car stood on the line and the figures said it ran: no finish', () => {
  fresh(); const A = sock('a', 'Ann');
  practice(A, () => [-2.3, 5.5]);
  assert.equal(kept.length, 0);
});
ok('H3 the car left before green, the page said no red light: red on both pages, not on the board', () => {
  fresh(); const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = L('b').go = Date.now() - 13500;
  drive('a', 0, (t) => honest(12.4)(t + 1.2));          // (off 0.9 s before green)
  say(A, { op: 'end', run: g.run, r: fig });
  assert.equal(last('res').r.red, 1, 'told as a red light');
  assert.equal(kept.length, 0);
});
ok('H4 out of the lane, the page said not: fouled', () => {
  fresh(); const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = Date.now() - 13500;
  drive('a', 0, (t) => [honest(12.4)(t)[0], t > 5 && t < 7 ? -5.5 : 5.5]);
  say(A, { op: 'end', run: g.run, r: fig });
  assert.equal(last('res').r.foul, 1);
});
ok('H5 a car seen faster than it can go (a tuned car with an honest-looking ET): not on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  practice(A, honest(7));
  assert.deepEqual([kept.length, refused], [0, ['fast']]);
});
ok('H6 a lane held by a car gone 500 m away: freed after 20 s', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 });
  const t0 = Date.now();
  desk.seen('a', ...at(-2.3, 5.5), t0);
  desk.seen('a', ...at(-500, 5.5), t0 + 1000);
  desk.seen('a', ...at(-500, 5.5), t0 + 15000);
  assert.deepEqual(lanes(), ['a', null]);
  desk.seen('a', ...at(-500, 5.5), t0 + 22000);
  assert.deepEqual(lanes(), [null, null]);
});
ok('H7 a slow page (honest, a run of 80 s by the clock that follows real time): judged by its places, on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 82000;
  drive('a', 0, (t) => honest(18)(t / 4.4), 80);
  say(A, { op: 'end', run: g.run, r: { ...fig, et: 80, tot: 80.3, vq: 130 } });
  assert.equal(kept.length, 1, refused.join());
});
ok('H7b slow motion (a run of 80 s of real time called 18 s): not on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 82000;
  drive('a', 0, (t) => honest(18)(t / 4.4), 80);
  say(A, { op: 'end', run: g.run, r: { ...fig, et: 18, tot: 18.3, vq: 130 } });
  assert.equal(kept.length, 0); assert.deepEqual(refused, ['clock']);
});
// the room standing still and its clock with it (Martin 3 Dec 2026: his winning Focus WRC run and R2ssu's F40 beside it
// both refused as "fast", NO WINNER; Kompott's practice seen live with nothing sent for 1.4 s): each place with the
// page's stamp (ms within the minute, here across its wrap); those taken from `a` to `b` s after green all read as
// heard at `a` (or a made-up stamp: `stamp(t)`)
const bunched = (id, f, a, b, stamp = (t) => (59000 + t * 1000) % 60000, until = 14) => {
  const l = L(id);
  for (let t = -2; t <= until; t += 0.1) { const [d, w] = f(t); desk.seen(id, ...at(d, w), l.go + (t >= a && t < b ? a : t) * 1000, Math.round(stamp(t))); }
};
const fig13 = { ...fig, et: 13, tot: 13.3, vq: 190 };
ok('H8 an honest run whose places came in while the room stood still for 1.5 s: judged by the page\'s stamps, on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 14500;
  bunched('a', honest(13), 9, 10.5);
  say(A, { op: 'end', run: g.run, r: fig13, inp: 'kb' });
  assert.equal(kept.length, 1, refused.join());
});
ok('H8b the same bunch with no stamps (an old page): still read as fast by the server\'s clock alone', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 14500;
  bunched('a', honest(13), 9, 10.5, () => NaN);
  say(A, { op: 'end', run: g.run, r: fig13, inp: 'kb' });
  assert.deepEqual(refused, ['fast']);
});
ok('H8c a leap of 200 m with honest stamps: fast', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 14500;
  bunched('a', (t) => { const [d, w] = honest(13)(t); return [d + (t > 6 ? 200 : 0), w]; }, 0, 0);
  say(A, { op: 'end', run: g.run, r: fig13, inp: 'kb' });
  assert.deepEqual(refused, ['fast']);
});
ok('H8d a leap of 200 m with stamps made up to hide it (2 s more before the leap): still fast', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  L('a').go = Date.now() - 14500;
  bunched('a', (t) => { const [d, w] = honest(13)(t); return [d + (t > 6 ? 200 : 0), w]; }, 0, 0, (t) => (59000 + (t > 6 ? t : t - 2) * 1000) % 60000);
  say(A, { op: 'end', run: g.run, r: fig13, inp: 'kb' });
  assert.deepEqual(refused, ['fast']);
});
// ---- a car's release (8 Dec 2026): the new page drove the Murciélago some minutes before the room restarted on the new
// code; the room, still hiding it, had put Martin in a 190E and refused his winning 11.572 at 197 km/h as too quick
// for one: NO WINNER. Now judged as the car it is (worker/index.js hiddenCar, `hc`), the race stands, no board.
ok('H9 a car the room still hides: judged as that car, the race stands, not on the board', () => {
  fresh(); const A = sock('a', 'Ann', { dc: 1, car: 'w201', hc: 'murcielago' }), B = sock('b', 'Bob', { dc: 1, car: 'cgt' });
  let hist = null; lobby.dragHist = (e) => { hist = e; return 0; };
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = L('b').go = Date.now() - 13500;
  drive('a', 0, honest(11.6), 12); drive('b', 1, honest(12.2, 1), 12);
  const mr = { rt: 0.31, et: 11.572, t60: 1.931, t330: 5.023, t8: 7.555, t1000: 9.743, v8: 156, vq: 197, red: 0, foul: 0, dnf: 0, tot: 11.882 };
  say(A, { op: 'end', run: g.run, r: mr, inp: 'kb' });
  assert.equal(last('res').r.dnf, 0, 'a finish on both pages');
  say(B, { op: 'end', run: g.run, r: { ...fig, et: 12.2, tot: 12.5, vq: 200 }, inp: 'kb' });
  delete lobby.dragHist;
  assert.deepEqual([kept.length, refused], [0, ['car']], 'off the board, as a car not shown yet');
  assert.equal(hist.l[0].car, 'murcielago');
  assert.deepEqual([hist.l[0].nc, hist.l[0].dnf, hist.l[0].win, hist.l[1].win], [0, 0, 1, 0], 'the Murciélago won');
});
ok('H9b the same run in the 190E the room took (no hidden car): too quick for one, no finish', () => {
  fresh(); const A = sock('a', 'Ann', { dc: 1, car: 'w201' }), B = sock('b', 'Bob', { dc: 1, car: 'cgt' });
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = L('b').go = Date.now() - 13500;
  drive('a', 0, honest(11.6), 12);
  say(A, { op: 'end', run: g.run, r: { ...fig, et: 11.572, tot: 11.882, vq: 197, t1000: 9.743 }, inp: 'kb' });
  assert.equal(last('res').r.dnf, 1);
  assert.deepEqual(refused, ['et']);
});
ok('H10 a run given up before green (no R/T, no ET): no finish, not refused for its clock', () => {
  fresh(); const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  say(B, { op: 'end', run: g.run, r: { rt: null, et: null, red: 0, foul: 0, dnf: 1 }, inp: 'kb' });
  assert.deepEqual(refused, []);
  assert.equal(desk.open.get(g.run).l[1].nc, false);
});
// ---- N a challenge taken in another city, and the asker not free as its driver arrives (Martin 28 Dec 2026: challenged from
// Malmi while in Tartu, "went there and was not placed with the person. when i clicked wait for others, i was put together
// with the inital requestor": the asker, on the line meanwhile, had been paired with somebody who pulled in)
const K = 'abcdefgh12';
let told = [];
lobby.dragCall = () => 'sent';
lobby.dragCancel = (k) => told.push(['cancel', k]);
// the asker's challenge out and answered yes in the other city
const yes = (A, name = 'Eve') => { A.serializeAttachment({ ...me(A), xa: { k: K, name, at: Date.now(), ok: 0, city: 'tartu' } }); desk.answered(K, true, name); };
const later = (ms, fn) => { const real = Date.now; Date.now = () => real() + ms; try { return fn(); } finally { Date.now = real; } };
// a finished run of a driver, its lane left after it as the page does
const done = (ws, run) => { say(ws, { op: 'end', run, r: { ...fig }, inp: 'kb' }); say(ws, { op: 'out' }); };
const beat = (ms = 0) => later(ms, () => desk.seen('nobody', 0, 0, Date.now()));

ok('N1 the asker on the line is kept for the one on the way: a stranger pulling in is not put opposite', () => {
  fresh();
  const A = sock('a', 'Ann'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 });
  yes(A);
  assert.ok(got(A, 'chway'), 'told: said yes, on the way');
  assert.deepEqual([last('lanes').p[0][0].s, last('lanes').p[0][0].u], [1, 1], 'and nobody is offered a race with Ann');
  say(C, { op: 'in', l: 1 });
  assert.equal(goes(), 0, 'no race with Cid');
  say(C, { op: 'out' }); say(C, { op: 'in', l: 1, to: 'a' });
  assert.equal(goes(), 0, 'nor by RACE from an old page');
  // Eve is here: hers, the lanes kept
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  assert.deepEqual(got(E, 'chgo'), { t: 'drag', op: 'chgo', id: 'a', name: 'Ann', l: 1 });
  assert.equal(got(A, 'chgo').l, 0, 'Ann stays in her lane');
  assert.equal(goes(), 0);
  say(E, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'e'], 'Ann stands there already: the race');
});
ok('N1b the yes first, then the asker onto the line, somebody waiting there already: still kept', () => {
  fresh();
  const A = sock('a', 'Ann'), C = sock('c', 'Cid');
  say(C, { op: 'in', l: 1 });
  yes(A);
  say(A, { op: 'in', l: 0 });
  assert.equal(goes(), 0, 'not put with Cid');
  // (she may: RACE CID pressed)
  say(A, { op: 'in', l: 0, to: 'c' });
  assert.deepEqual(last('go').l, ['a', 'c']);
});
ok('N2 28 Dec 2026 as it was: the asker in a race with a stranger as the other arrives: they race next, by themselves', () => {
  fresh();
  const A = sock('a', 'Ann'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 });
  say(C, { op: 'in', l: 1 });             // (before the yes)
  const g = last('go');
  yes(A);
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  assert.equal(got(E, 'chno'), undefined, 'no BUSY');
  assert.deepEqual(got(E, 'chnext'), { t: 'drag', op: 'chnext', id: 'a', name: 'Ann', on: 1 });
  assert.deepEqual(got(A, 'chnext'), { t: 'drag', op: 'chnext', id: 'e', name: 'Eve' });
  // (nobody else is put with Eve meanwhile, wherever she stands)
  say(E, { op: 'in', l: 0 });
  const D = sock('d', 'Dee');
  say(D, { op: 'in', l: 1 });
  assert.equal(goes(), 1);
  say(D, { op: 'out' });
  L('a').go = L('c').go = Date.now() - 13000;
  done(A, g.run);
  beat(1000);
  assert.equal(got(A, 'chgo'), undefined, 'Cid is still running: the result first');
  done(C, g.run);
  beat(2000); beat(3000);
  assert.equal(got(A, 'chgo'), undefined, 'and a moment to read it');
  // (a REMATCH of Cid's meanwhile: no lane kept for it)
  say(C, { op: 're', id: 'a', l: 1 });
  assert.deepEqual(got(C, 'reno'), { t: 'drag', op: 'reno', id: 'a', name: 'Ann', why: 'next' });
  assert.equal(got(A, 're'), undefined);
  beat(8200);
  assert.equal(got(A, 'chgo').id, 'e');
  assert.equal(got(E, 'chgo').id, 'a');
  assert.equal(got(E, 'chgo').l, 0, 'Eve stays on the line she stands on');
  say(E, { op: 'in', l: 0 }); say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['e', 'a']);
  assert.equal(desk.due.length, 0);
});
ok('N3 the asker on a practice run: next, at once when she is back on the line', () => {
  fresh();
  const A = sock('a', 'Ann');
  yes(A);
  say(A, { op: 'in', l: 1, s: 1 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  const g = last('go');
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  assert.equal(got(E, 'chnext').on, 1);
  L('a').go = Date.now() - 13000;
  done(A, g.run);
  say(A, { op: 'in', l: 1 });
  beat(200);
  assert.equal(got(A, 'chgo')?.l, 1);
  assert.equal(got(E, 'chgo')?.l, 0);
});
ok('N4 PRACTICE RUN picked but not begun as the other arrives: a race of two, not two cars side by side', () => {
  fresh();
  const A = sock('a', 'Ann');
  yes(A);
  say(A, { op: 'in', l: 0, s: 1 });
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  say(A, { op: 'solo', go: Date.now() + 1000 });
  say(E, { op: 'in', l: 1 }); say(A, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['a', 'e']);
});
ok('N5 taken back after the yes: the one arriving is told who and why; and Ann is anybody\'s again', () => {
  fresh();
  const A = sock('a', 'Ann'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 });
  yes(A);
  say(C, { op: 'in', l: 1 });
  assert.equal(goes(), 0);
  say(A, { op: 'chx', id: `x:${K}` });
  assert.deepEqual(last('go').l, ['a', 'c'], 'Cid, who waited on the other line');
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  assert.deepEqual(got(E, 'chno'), { t: 'drag', op: 'chno', id: `x:${K}`, name: 'Ann', why: 'back' });
});
ok('N6 left while waiting for it, by either: the other told', () => {
  for (const who of ['e', 'a']) {
    fresh();
    const A = sock('a', 'Ann');
    yes(A);
    say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 });
    const E = sock('e', 'Eve');
    say(E, { op: 'chin', k: K });
    const [x, y, id] = who === 'e' ? [E, A, 'a'] : [A, E, 'e'];
    say(x, { op: 'chx', id });
    assert.equal(got(y, 'chno').why, 'back');
    assert.equal(got(y, 'chno').id, who);
    assert.equal(got(x, 'chno'), undefined);
    assert.equal(desk.due.length, 0);
  }
});
ok('N7 one of the two gone: 8 s, then the other is told; back within it, they race', () => {
  for (const back of [false, true]) {
    fresh();
    const A = sock('a', 'Ann');
    yes(A);
    say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 });
    const E = sock('e', 'Eve');
    say(E, { op: 'chin', k: K });
    const was = me(A);
    socks = [E]; desk.gone(was);
    beat(1000); beat(5000);
    assert.equal(got(E, 'chno'), undefined, 'a moment for a phone changing cells');
    if (back) {
      const A2 = sock('a', 'Ann'); desk.back('a', A2, null);
      beat(6500); beat(12500);
      assert.equal(got(A2, 'chgo')?.id, 'e');
    } else {
      beat(10000);
      assert.deepEqual([got(E, 'chno').why, got(E, 'chno').name], ['gone', 'Ann']);
    }
  }
});
ok('N8 the asker\'s connection lost and back while the other loads the city: the challenge stands', () => {
  // (the old socket closed first, and the old one still open as the new one says hello)
  for (const first of [true, false]) {
    fresh();
    const A = sock('a', 'Ann');
    yes(A);
    const was = me(A);
    socks = [];
    if (first) desk.gone(was);
    const A2 = sock('a', 'Ann');
    desk.back('a', A2, first ? null : was);
    const E = sock('e', 'Eve');
    say(E, { op: 'chin', k: K });
    assert.equal(got(E, 'chgo')?.id, 'a');
    assert.equal(got(A2, 'chgo')?.id, 'e');
  }
});
ok('N9 the asker gone for good: the one arriving hears who; one who never comes: Ann is anybody\'s again after 150 s', () => {
  fresh();
  const A = sock('a', 'Ann');
  yes(A);
  const was = me(A);
  socks = []; desk.gone(was);
  const E = sock('e', 'Eve');
  say(E, { op: 'chin', k: K });
  assert.deepEqual([got(E, 'chno').why, got(E, 'chno').name], ['gone', 'Ann']);
  fresh();
  const B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(B, { op: 'in', l: 0 });
  yes(B);
  say(C, { op: 'in', l: 1 });
  assert.equal(goes(), 0);
  beat(151000);
  assert.deepEqual(last('go').l, ['b', 'c']);
});
ok('N10 a yes from the same city with the asker on a run: next too; a lane kept and given up: the other told', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'ch', id: 'b' });
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(B, 'chnext').on, 1);
  fresh();
  const C = sock('c', 'Cid'), D = sock('d', 'Dee');
  say(C, { op: 'ch', id: 'd' }); say(D, { op: 'chok', id: 'c' });
  say(C, { op: 'in', l: 0 });
  say(D, { op: 'out', why: 'busy' });
  assert.deepEqual(got(C, 'chno'), { t: 'drag', op: 'chno', id: 'd', name: 'Dee', why: 'busy' });
});
console.log(`OK: ${n} drag scenarios on the server's side`);
