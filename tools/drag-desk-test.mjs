// The drag strip's two lanes on the server (worker/drag.js, behind ?drag=1 from 27 Nov 2026): who holds which lane,
// the race of two starting by itself when both are in, a practice on one's own, the results passed on, the 30 Hz
// place feed going to the other driver only, a lane freed when its page goes, and which runs go on the board.
//   node tools/drag-desk-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';
import { STRIP_O, STRIP_U } from '../src/race/dragrules.js';
const STRIP = { at: (d, w) => [STRIP_O[0] + STRIP_U[0] * d - STRIP_U[1] * w, STRIP_O[1] + STRIP_U[1] * d + STRIP_U[0] * w] };

const all = [], socks = [];
const kept = [], refused = [];
const hist = [];
const lobby = { broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: (t) => kept.push(t), dragRefused: (m, r, why) => refused.push(why), dragHist: (e) => hist.push(e), dragStat: (e) => (globalThis.__dragStats ||= []).push(e) };
const sock = (id, name) => {
  let att = JSON.stringify({ id, name, car: 'f40', ip: `ip-${id}` });
  const ws = { got: [], send: (s) => ws.got.push(JSON.parse(s)), deserializeAttachment: () => JSON.parse(att), serializeAttachment: (a) => { att = JSON.stringify(a); } };
  socks.push(ws);
  return ws;
};
const desk = new DragDesk(lobby);
const A = sock('a', 'Ann'), B = sock('b', 'Bob'), C = sock('c', 'Cid');
const me = (ws) => ws.deserializeAttachment();
const say = (ws, m) => desk.message(ws, me(ws), { t: 'drag', ...m });
const last = (op) => all.filter((m) => m.op === op).at(-1);
// (the races on the strip are pairs of lanes, Martin 2 Dec 2026; here there is one at most: its two lanes)
const one = (m) => { assert.ok(m.p.length <= 1, JSON.stringify(m.p)); return m.p[0] || [null, null]; };
const L = (id) => desk.find(id).e;

assert.equal(desk.message(A, me(A), { t: 'race', op: 'x' }), false, 'not a drag message');
// Ann into the right lane: everyone told
say(A, { op: 'in', l: 0 });
assert.deepEqual(one(last('lanes')), [{ id: 'a', name: 'Ann', run: 0 }, null]);
// Cid into Ann's lane too: shared, a pair of his own (waiting for somebody in the other lane); out again
say(C, { op: 'in', l: 0 });
assert.equal(C.got.filter((m) => m.op === 'no').length, 0);
assert.deepEqual(last('lanes').p.map((p) => p.map((x) => x?.id || null)), [['a', null], ['c', null]]);
say(C, { op: 'out' });
// Ann practises: her own green, clamped to 0.4..6 s ahead, her lane busy
const t0 = Date.now();
say(A, { op: 'solo', go: t0 + 60000 });
const solo = last('go');
assert.ok(solo.go - t0 <= 6100 && solo.go - t0 >= 5900, 'a practice green no later than 6 s');
assert.deepEqual(solo.l, ['a', null]);
assert.equal(one(last('lanes'))[0].run, 1, 'lane on a run');
// Bob pulls in beside: no race while Ann is on her practice run
const goes = all.filter((m) => m.op === 'go').length;
say(B, { op: 'in', l: 1 });
assert.equal(all.filter((m) => m.op === 'go').length, goes, 'no race of two during a practice');
// Ann's practice ends at once, before its green has come here: not on the board (and a practice's figures go to nobody)
const run1 = { rt: 0.31, et: 12.4, t60: 2.4, t330: 5.2, t8: 8.1, t1000: 10.1, v8: 160, vq: 200, red: 0, foul: 0, dnf: 0, tot: 12.71 };
say(A, { op: 'end', run: solo.run, r: run1, inp: 'kb' });
assert.equal(all.filter((m) => m.op === 'res').length, 0, 'a practice run is told to nobody');
assert.deepEqual(kept, []); assert.deepEqual(refused, ['clock'], 'a time faster than the server\'s own clock is refused');
say(A, { op: 'end', run: solo.run, r: run1 });
assert.equal(refused.length, 1, 'a run is judged once');
// the next practice, its figures after its R/T + ET has passed here: on the board (Bob out of his lane meanwhile, or
// Ann back in hers would race him)
say(B, { op: 'out' });
// (the car's places on its run as the server hears them, ten a second: on the line until green, then to the quarter
// mile in `et` s, as worker/drag.js seen keeps them)
const drive = (id, k, et = 12.4) => { const l = L(id); for (let t = -2; t <= et + 1; t += 0.1) { const f = Math.max(0, t) / et; desk.seen(id, ...STRIP.at(-2.3 + 402.336 * f * f, k ? -5.5 : 5.5), l.go + t * 1000); } };
const practise = (r, ago = 13500, slow = false, seen = true) => { say(A, { op: 'out' }); say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: Date.now() + 1000 }); const g = last('go'); L('a').go = Date.now() - ago; if (slow) L('a').at = L('a').go - 1000; if (seen) drive('a', 0, r.et || 12.4); say(A, { op: 'end', run: g.run, r, inp: 'pad' }); };
practise(run1);
assert.equal(kept.length, 1, 'a clean run on the board');
assert.deepEqual([kept[0].name, kept[0].car, kept[0].inp, kept[0].r.et, kept[0].r.vq], ['Ann', 'f40', 'pad', 12.4, 200]);
// what an F40 cannot do, and runs that were not clean: none on the board
practise({ ...run1, et: 9.9, tot: 10.21 });
practise({ ...run1, vq: 260 });
practise({ ...run1, t330: 11 });
practise({ ...run1, red: 1, rt: -0.2 });
practise({ ...run1, foul: 1 });
practise({ ...run1, dnf: 1, et: null });
practise(run1, 150000);
assert.equal(kept.length, 1, 'nothing more on the board');
assert.deepEqual(refused.slice(1), ['et', 'trap', 'splits', 'clock'], 'too quick, too fast through the trap, splits out of order, figures far too late');
// a page under 20 frames a second drives in slow motion and its run's clock follows real time (3 Dec 2026): a run whose
// green was 90 s ago, 88 s by its figures, still has its lane and goes on the board; called 12.4 s it does not
practise({ ...run1, et: 88, tot: 88.31 }, 90000, true);
assert.equal(kept.length, 2, 'a slow page\'s run on the board');
practise(run1, 90000, true);
assert.equal(kept.length, 2, 'slow motion called a quick run: not on the board');
assert.equal(refused.pop(), 'clock');
// a car with no limits worked out (a new one) puts nothing on the board
A.serializeAttachment({ ...me(A), car: 'newcar' });
practise(run1);
assert.equal(kept.length, 2); assert.equal(refused.at(-1), 'car');
// an electric car holds no lane at all (Martin 2 Dec: no EVs on the drag strip, dragrules.js DRAG_NO_CARS)
A.serializeAttachment({ ...me(A), car: 'rocket' });
say(A, { op: 'out' }); say(A, { op: 'in', l: 0 });
assert.equal(A.got.filter((m) => m.op === 'no').at(-1)?.l, 0, 'a Rocket is told no'); assert.ok(!desk.find('a'), 'and holds no lane');
A.serializeAttachment({ ...me(A), car: 'f40' });
// Bob back in the left lane, Ann out and in again: the race of two starts by itself
say(A, { op: 'out' });
say(B, { op: 'in', l: 1 });
say(A, { op: 'out' });
assert.equal(one(last('lanes'))[0], null);
say(A, { op: 'in', l: 0 });
const duel = last('go');
assert.deepEqual(duel.l, ['a', 'b']);
assert.ok(duel.go - Date.now() >= 6900 && duel.go - Date.now() <= 8000, 'green 7 to 7.9 s ahead (the pages hold the start first)');
// a race of two's figures go to everyone (each page judges the race), only the timeslip's
say(B, { op: 'end', run: duel.run, r: { ...run1, junk: 'x' } });
assert.equal(last('res').id, 'b');
assert.equal(last('res').r.et, 12.4);
assert.equal(last('res').r.t330, 5.2); assert.equal(last('res').r.t1000, 10.1);
assert.equal(last('res').r.junk, undefined, 'only the timeslip figures passed on');
// the place feed goes to Bob only, and only well-formed
const n = B.got.length;
desk.feed(A, JSON.stringify({ t: 'dp', a: [12.5, 5.5, 8, 9.1, Date.now(), 0] }));
assert.equal(B.got.length, n + 1);
assert.deepEqual(B.got.at(-1).a, [12.5, 5.5, 8, 9.1, B.got.at(-1).a[4], 0]);
assert.equal(B.got.at(-1).id, 'a');
desk.feed(A, '{"t":"dp","a":[1,"x"]}');
desk.feed(A, '{"t":"dp","a":[1,2,3,4,5,6,7]}');
desk.feed(C, JSON.stringify({ t: 'dp', a: [1, 2] }));
assert.equal(B.got.length, n + 1, 'bad or stray feed dropped');
// the feed's own allowance: 45 a second
for (let k = 0; k < 60; k++) desk.feed(A, JSON.stringify({ t: 'dp', a: [k] }));
assert.ok(B.got.length - n <= 45, `feed held to 45 a second (${B.got.length - n})`);
// the lobby hibernates mid-race and wakes with both pages still connected: the lanes and the race as they were
const woke = new DragDesk(lobby);
assert.deepEqual(woke.view(), desk.view(), 'lanes back after hibernation');
assert.equal(woke.find('a').e.opp, 'b'); assert.equal(woke.find('b').e.run, duel.run); assert.equal(woke.find('b').k, 1);
const nb = B.got.length;
woke.feed(A, JSON.stringify({ t: 'dp', a: [20, 5.5, 9, 9, Date.now(), 0] }));
assert.equal(B.got.length, nb + 1, 'the feed goes on after hibernation');
// Bob's page goes: his lane free
desk.gone(me(B));
assert.equal(one(last('lanes'))[1], null);
// a ghost (spectator) cannot take a lane
desk.message(C, { id: 'c', ghost: true }, { t: 'drag', op: 'in', l: 1 });
assert.equal(one(last('lanes'))[1], null);
// a lane on a run for over two minutes is freed by the next message
L('a').at -= 129000;
say(C, { op: 'in', l: 1 });
assert.equal(one(last('lanes'))[0], null, 'a run gone quiet is freed');
// a late joiner hears who holds the lanes
const D = sock('d', 'Dee');
desk.sendTo(D);
assert.deepEqual(one(D.got.at(-1)), [null, { id: 'c', name: 'Cid', run: 0 }]);
// saying 'in' again for a lane already held, not on a run, changes nothing (said again after a reconnect)
const nl = all.length;
say(C, { op: 'in', l: 1 });
assert.equal(all.length, nl, 'nothing new to tell');
// a lane let go is wiped from its socket: a later wake-up does not bring it back
say(C, { op: 'out' });
assert.deepEqual(new DragDesk(lobby).view().p, [], 'no lanes after all are out');
assert.equal(C.deserializeAttachment().dl, undefined);
// a rematch: Ann asks Bob, whom she raced last; only Bob hears it, with her name; Cid, who never raced Ann, cannot ask her
const reN = all.length;
say(A, { op: 're', id: 'b' });
assert.deepEqual(B.got.at(-1), { t: 'drag', op: 're', id: 'a', name: 'Ann' });
assert.equal(all.length, reN, 'a rematch is told to nobody else');
const nA = A.got.length;
say(C, { op: 're', id: 'a' });
assert.equal(A.got.length, nA, 'only a last opponent may ask');
// asked again at once: held back (one question in a few seconds); Bob's no goes back to Ann
const nB = B.got.length;
say(A, { op: 're', id: 'b' });
assert.equal(B.got.length, nB, 'one question in a few seconds');
say(B, { op: 'reno', id: 'a' });
assert.deepEqual(A.got.at(-1), { t: 'drag', op: 'reno', id: 'b', name: 'Bob' });

// ---- the history (Martin 2 Dec 2026): each race of two judged by the server once both runs are in, practices that
// got to their figures; a time the board refused shows as not counted
{
  const run = { rt: 0.4, et: 12.5, vq: 198, red: 0, foul: 0, dnf: 0, tot: 12.9 };
  for (const ws of [A, B, C, D]) say(ws, { op: 'out' });
  hist.length = 0;
  const race = (ra, rb, inp = ['kb', 'wheel']) => {
    say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
    const g = last('go');
    L('a').go = L('b').go = Date.now() - 14500;
    // (the cars seen driving their runs, as the server holds the figures against that)
    if (ra) drive('a', 0, ra.et); if (rb) drive('b', 1, rb.et);
    if (ra) say(A, { op: 'end', run: g.run, r: ra, inp: inp[0] });
    if (rb) say(B, { op: 'end', run: g.run, r: rb, inp: inp[1] });
    say(A, { op: 'out' }); say(B, { op: 'out' });
    return g;
  };
  // Bob quicker by R/T + ET: his win, the lanes as they were, cars and controllers kept
  race(run, { ...run, rt: 0.35, tot: 12.85 });
  assert.equal(hist.length, 1, 'a race of two kept once both runs are in');
  const [h] = hist;
  assert.equal(h.k, 'd');
  assert.deepEqual(h.l.map((x) => [x.name, x.car, x.inp, x.win, x.tot]), [['Ann', 'f40', 'kb', 0, 12.9], ['Bob', 'f40', 'wheel', 1, 12.85]]);
  // a red light loses whatever the clock says; leaving the lane loses to a clean run
  race({ ...run, red: 1, rt: -0.1, tot: 12.4 }, { ...run, tot: 13.5 });
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1], 'a red light loses');
  race({ ...run, foul: 1 }, { ...run, tot: 14 });
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1], 'out of lane loses');
  // Bob drives off his line in the middle of the run (no figures): no finish, Ann wins once hers is in
  race(run, null);
  assert.deepEqual(hist.at(-1).l.map((x) => [x.win, x.dnf]), [[1, 0], [0, 1]], 'a run that never came is no finish');
  // a time the board did not believe (quicker than an F40 can): not counted, no figures shown, and it loses
  race({ ...run, et: 9, tot: 9.4 }, run);
  assert.deepEqual(hist.at(-1).l.map((x) => [x.win, x.nc, x.et]), [[0, 1, null], [1, 0, 12.5]], 'a refused time is not counted');
  // a page gone mid-race: judged at once with what is in
  const n0 = hist.length;
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const g = last('go');
  L('a').go = Date.now() - 14500;
  drive('a', 0, run.et);
  say(A, { op: 'end', run: g.run, r: run, inp: 'pad' });
  assert.equal(hist.length, n0, 'waits for the other run');
  desk.gone(me(B));
  assert.equal(hist.length, n0 + 1, 'judged when the other driver goes');
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [1, 0]);
  say(A, { op: 'out' });
  // practices: one that finished (kept, its win = clean), one driven off before its figures (not kept)
  say(A, { op: 'in', l: 1 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  let p = last('go');
  L('a').go = Date.now() - 14500;
  drive('a', 1, run.et);
  say(A, { op: 'end', run: p.run, r: run, inp: 'kb' });
  assert.equal(hist.at(-1).k, 'p');
  assert.equal(hist.at(-1).l[0], null); assert.equal(hist.at(-1).l[1].win, 1);
  const n1 = hist.length;
  say(A, { op: 'out' }); say(A, { op: 'in', l: 1 }); say(A, { op: 'solo', go: Date.now() + 1000 });
  say(A, { op: 'out' });
  assert.equal(hist.length, n1, 'a practice with no figures is no history');
  // a race whose runs never come is judged when it has run too long (the next message sweeps it)
  say(A, { op: 'in', l: 0 }); say(C, { op: 'in', l: 1 });
  p = last('go');
  for (const [, o] of desk.open) o.at -= 200000;
  say(D, { op: 'in', l: 5 });
  assert.equal(hist.length, n1 + 1, 'a stale race judged');
  assert.deepEqual(hist.at(-1).l.map((x) => [x.dnf, x.win]), [[1, 0], [1, 0]], 'nobody finished: no winner');
}
// /stats' drag group (Martin 4 Dec 2026): on a run or a line, or done with a run under a minute ago (worker/drag.js pool)
{
  const now = Date.now();
  for (const ws of [A, B, C]) say(ws, { op: 'out' });
  const E = sock('e', 'Eve'), F = sock('f', 'Fay');
  assert.equal(desk.pool(me(E), now), null, 'not at the strip: no drag group');
  say(E, { op: 'in', l: 0 });
  assert.equal(desk.pool(me(E)), 'line', 'on a line');
  say(E, { op: 'solo', go: Date.now() + 1000 });
  assert.equal(desk.pool(me(E)), 'prac', 'on a practice run');
  say(E, { op: 'out' });
  assert.ok(Date.now() - me(E).dd < 1000, 'a run ended: when, on the socket');
  assert.equal(desk.pool(me(E)), 'done', 'done under a minute ago');
  assert.equal(desk.pool(me(E), Date.now() + 61000), null, 'a minute later: out of the group');
  say(E, { op: 'in', l: 0 }); say(F, { op: 'in', l: 1 });
  assert.equal(desk.pool(me(E)), 'race', 'on a race of two');
  assert.equal(desk.pool(me(F)), 'race');
}
console.log('OK: the drag desk holds the lanes, starts the race of two, passes on results, the feed and the rematch question, puts clean runs on the board and keeps the history of the races');
