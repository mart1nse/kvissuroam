// The drag strip's server side (worker/drag.js) through the scenarios of 2 Dec 2026 (Martin: "do some drag scenario
// testing. Find ways when multiple drags are happening and starting. Also when rematch is declined, when it is
// approved"; the list: /mnt/project-files/drag-tests/SCENARIOS.md): several drivers at once, challenges from the
// online list, rematches, drivers leaving, the lobby waking from hibernation. Fast (node, no browser):
//   node tools/drag-scenarios-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';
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
const lanes = () => desk.view().map((l) => l && `${l.id}${l.run ? '*' : ''}${l.w ? '~' : ''}`);
const goes = () => all.filter((m) => m.op === 'go').length;
const fresh = () => { all = []; socks = []; kept = []; refused = []; desk = new DragDesk(lobby); };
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
  assert.equal(got(A, 'chno').why, 'cannot', 'a ghost is nobody');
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
// ---- C6 / C7 / C3 the strip in use
ok('C6 C7 a strip in use by others: busy for both, nobody moved; asked while busy: told at once', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'b' });
  say(C, { op: 'in', l: 1 });                    // (Cid waits on a line, idle)
  say(B, { op: 'chok', id: 'a' });
  assert.equal(got(A, 'chno').why, 'strip'); assert.equal(got(B, 'chno').why, 'strip');
  assert.deepEqual(lanes(), [null, 'c'], 'nobody kicked off a line');
  desk.chAt.clear();
  say(A, { op: 'ch', id: 'b' });
  assert.equal(got(A, 'chno').why, 'strip', 'asked with the strip in use: told at once');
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
ok('C9 a third car cannot take a kept lane; C16 a kept lane freed after a minute', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'ch', id: 'b' });
  say(B, { op: 'chok', id: 'a' });
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(got(C, 'no'), { t: 'drag', op: 'no', l: 1 });
  say(A, { op: 'in', l: 0 });
  desk.lanes[1].wait = Date.now() - 1;
  say(C, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'c'], 'Bob never came: Cid races Ann');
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
ok('C10 rematch asked: a third car cannot take the lane kept for the other', () => {
  const { A, B, C } = raced();
  say(A, { op: 're', id: 'b', l: 0 });
  say(A, { op: 'in', l: 0 });
  say(C, { op: 'in', l: 1 });
  assert.equal(got(C, 'no').l, 1);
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
  desk.lanes[1].wait = Date.now() - 1;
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
ok('a rematch with the other lane taken meanwhile: asked, nothing kept', () => {
  const { A, B, C } = raced();
  say(C, { op: 'in', l: 1 });
  say(A, { op: 're', id: 'b', l: 0 });
  assert.equal(got(B, 're').id, 'a');
  assert.deepEqual(lanes(), [null, 'c']);
});
// ---- C1 the same box at once, C2 a third car during a race, C3 a practice beside
ok('C1 C2 C3 several drivers at once', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 });
  assert.equal(got(B, 'no').l, 0);
  say(B, { op: 'in', l: 1 });
  const g = last('go');
  say(C, { op: 'in', l: 0 }); say(C, { op: 'in', l: 1 });
  assert.equal(C.got.filter((m) => m.op === 'no').length, 2, 'a third car: no lane during the race');
  // Ann ends and leaves her lane while Bob still runs: Cid may wait in it, no race till Bob is out
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, red: 0, foul: 0, dnf: 0 } }); say(A, { op: 'out' });
  say(C, { op: 'in', l: 0 });
  assert.equal(goes(), 1);
  say(B, { op: 'out' }); say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['c', 'a']);
  // a practice in one lane, a car into the other: the race after the practice
  fresh();
  const D = sock('d', 'Dee'), E = sock('e', 'Eve');
  say(D, { op: 'in', l: 0 }); say(D, { op: 'solo', go: Date.now() + 1000 });
  say(E, { op: 'in', l: 1 });
  assert.equal(goes(), 1, 'only the practice');
  say(D, { op: 'out' }); say(D, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['d', 'e']);
});
ok('a challenge to a driver on a practice run: strip busy', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(B, { op: 'in', l: 0 }); say(B, { op: 'solo', go: Date.now() + 1000 });
  say(A, { op: 'ch', id: 'b' });
  assert.equal(got(A, 'chno').why, 'strip');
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

// ---- ways to cheat (Martin 2 Dec 2026: "find cheat/hacking ways of drag"): the run's figures against where the server
// saw the car (src/race/dragrules.js seenRun)
const at = (d, w) => [STRIP_O[0] + STRIP_U[0] * d - STRIP_U[1] * w, STRIP_O[1] + STRIP_U[1] * d + STRIP_U[0] * w];
// places ten a second from 2 s before green: f(t) gives [d, w] at t s after green
const drive = (id, k, f, until = 14) => { const l = desk.lanes[k]; for (let t = -2; t <= until; t += 0.1) { const [d, w] = f(t); desk.seen(id, ...at(d, w), l.go + t * 1000); } };
const honest = (et, lane = 0) => (t) => { const g = Math.max(0, t - 0.3) / et; return [-2.3 + 402.336 * g * g, lane ? -5.5 : 5.5]; };
const fig = { rt: 0.3, et: 12.4, t60: 2.4, t330: 5.2, t8: 8.1, t1000: 10.1, v8: 160, vq: 200, red: 0, foul: 0, dnf: 0, tot: 12.7 };
// a practice whose green was 20 s ago, its places as `f`, its figures `r`
const practice = (A, f, r = fig) => { say(A, { op: 'out' }); say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go'); desk.lanes[0].go = Date.now() - 20000; if (f) drive('a', 0, f); say(A, { op: 'end', run: g.run, r, inp: 'kb' }); };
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
  desk.lanes[0].go = desk.lanes[1].go = Date.now() - 20000;
  drive('a', 0, (t) => honest(12.4)(t + 1.2));          // (off 0.9 s before green)
  say(A, { op: 'end', run: g.run, r: fig });
  assert.equal(last('res').r.red, 1, 'told as a red light');
  assert.equal(kept.length, 0);
});
ok('H4 out of the lane, the page said not: fouled', () => {
  fresh(); const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  desk.lanes[0].go = Date.now() - 20000;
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
ok('H7 a slow-motion page (honest, 18 s run taking 80 s): still judged by its places, on the board', () => {
  fresh(); const A = sock('a', 'Ann');
  say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go');
  desk.lanes[0].go = Date.now() - 90000;
  drive('a', 0, (t) => honest(18)(t / 4.4), 80);
  say(A, { op: 'end', run: g.run, r: { ...fig, et: 18, tot: 18.3, vq: 130 } });
  assert.equal(kept.length, 1, refused.join());
});
console.log(`OK: ${n} drag scenarios on the server's side`);
