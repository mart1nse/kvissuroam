// Who drag races at Ülenurme now (src/race/draglive.js, Martin 3 Dec 2026): the rows worked out from the strip's pairs
// and the runs judged, and RACE on a waiting driver on the server (worker/drag.js 'in' with `to`: their pair, not the
// one waiting longest).
//   node tools/draglive-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';

// ---- the rows (no page: document is only touched by createDragLive)
const { dragRows } = await import('../src/race/draglive.js');
const P = (id, name, run = '', w = false) => ({ id, name, run, w });
const near = (m) => (id) => (id in m ? m[id] : null);
let r = dragRows([], [], 0, 'me', near({}));
assert.deepEqual([r.prog.length, r.wait.length, r.n], [0, 0, 0], 'nobody: nothing');

r = dragRows([[P('a', 'Ann', 1), P('b', 'Bob', 1)], [P('c', 'Cid'), null], [null, P('d', 'Dee', 1)], [P('e', 'Eve'), P('f', 'Fay', '', true)], [null, P('me', 'Me')]], [], 0, 'me', near({}));
assert.deepEqual(r.prog.map((x) => x.k), ['run', 'solo', 're'], 'racing, practice, a rematch kept');
assert.deepEqual(r.wait.map((w) => [w.id, w.lane, !!w.me]), [['c', 0, false], ['me', 1, true]], 'waiting: Cid in the right lane, ourselves');
assert.equal(r.n, 7, 'seven hold a lane');

r = dragRows([[P('a', 'Ann'), P('b', 'Bob')]], [], 0, 'me', near({}));
assert.deepEqual(r.prog.map((x) => x.k), ['line'], 'both lanes held before the start: lined up');

// judged runs: a minute, while one of them is within 1 km; not while its drivers are on the strip's next run
const e = { k: 'd', l: [{ name: 'Ann', et: 11.2, win: 1 }, { name: 'Bob', et: 11.9, win: 0 }] };
const run = (ids, doneAt) => ({ run: 'd1', ids, names: ['Ann', 'Bob'], e, doneAt, best: false });
assert.equal(dragRows([], [run(['a', 'b'], 0)], 30000, 'me', near({ a: true, b: false })).prog.length, 1, 'finished 30 s ago, Ann still near: in progress');
assert.equal(dragRows([], [run(['a', 'b'], 0)], 30000, 'me', near({ a: false, b: false })).prog.length, 0, 'both over 1 km away: gone');
assert.equal(dragRows([], [run(['a', 'b'], 0)], 30000, 'me', near({})).prog.length, 1, 'cannot tell where they are: shown its minute');
assert.equal(dragRows([], [run(['a', 'b'], 0)], 61000, 'me', near({ a: true })).prog.length, 0, 'over a minute: gone');
assert.equal(dragRows([[P('a', 'Ann', 1), P('b', 'Bob', 1)]], [run(['a', 'b'], 0)], 5000, 'me', near({ a: true })).prog.length, 1, 'racing again: the result gives way to the race');
assert.equal(dragRows([], [run([null, null], 0)], 5000, 'me', near({})).prog.length, 1, 'a judged run never heard start: its minute');

// ---- the server: RACE on a driver waiting joins their pair
const all = [], socks = [];
const lobby = { broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: () => {}, dragRefused: () => {}, dragHist: () => {} };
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
const ids = () => last('lanes').p.map((p) => p.map((x) => x?.id || null));

say(A, { op: 'in', l: 0 });
say(B, { op: 'in', l: 0 });
assert.deepEqual(ids(), [['a', null], ['b', null]], 'Ann and Bob wait in the right lane, a pair each');
// Cid comes for Bob, who waited less long: their race, not Ann's
say(C, { op: 'in', l: 1, to: 'b' });
assert.deepEqual(last('go').l, ['b', 'c'], 'Cid races Bob, whom he came for');
assert.deepEqual(ids(), [['a', null], ['b', 'c']]);

// on a line already, RACE on somebody else: out of one's own pair, into theirs
const F = sock('f', 'Fay'), G = sock('g', 'Gus');
say(F, { op: 'in', l: 1, x: 'a' });          // (Fay waits in the left lane, not paired with Ann: NEW OPPONENT)
say(G, { op: 'in', l: 0, x: 'f' });          // (Gus waits in the right lane, not paired with Fay: NEW OPPONENT)
assert.ok(ids().some((p) => p[0] === 'g' && !p[1]) && ids().some((p) => p[1] === 'f' && !p[0]), 'Gus and Fay each alone');
say(G, { op: 'in', l: 0, to: 'f' });          // (Gus on his line, RACE on Fay: said again, now with whom he came for)
assert.ok(ids().some((p) => p[0] === 'g' && p[1] === 'f'), 'RACE from a line: into the pair of the one he came for');

// the one come for gone off on a run meanwhile: an ordinary 'in', no harm
const H = sock('h', 'Hal');
say(H, { op: 'in', l: 1, to: 'a' });
assert.ok(ids().some((p) => p[0] === 'a' && p[1] === 'h'), 'Hal races Ann');
const I = sock('i', 'Ida');
say(I, { op: 'in', l: 1, to: 'a' });
assert.ok(ids().some((p) => p[1] === 'i' && !p[0]), 'Ann taken already: Ida waits in a pair of her own');
console.log('OK: the live drag rows (in progress, waiting, results for a minute within 1 km) and RACE on a waiting driver on the server');
