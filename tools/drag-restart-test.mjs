// The room restarts in the middle of a drag race (a deploy closes every socket; Martin 3 Dec 2026: TurboHedgehog's car
// vanished just before the finish, the slip waited for him for ever, and the race was in no history: #1404's deploy
// restarted the Tartu room halfway down the strip). The pages say 'back' with their run when welcomed again
// (src/race/drag.js 'welcome'), and the new room puts the pair, the run and its history entry back (worker/drag.js resume):
//  1. both back: one pair again, the place feed going to the other driver, both runs' figures to everyone ('res'), one
//     history entry with both, neither NOT COUNTED, nothing on the board (the room did not see the run);
//  2. one back and ended before the other is back: the race waits for the other's figures;
//  3. 'back' refused: long after the room began, for a driver already holding a lane, a race with no opponent, a green
//     that cannot be this run's, a run already ended here.
//   node tools/drag-restart-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';

const run1 = { rt: 0.146, et: 12.157, t60: 2.247, t330: 5.2, t8: 8.236, t1000: 10.1, v8: 160, vq: 205, red: 0, foul: 0, dnf: 0, tot: 12.303 };
const run2 = { ...run1, rt: 0.402, et: 11.892, vq: 181, tot: 12.294 };

function room() {
  const all = [], socks = [], kept = [], refused = [], hist = [], stats = [];
  const lobby = { broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: (t) => kept.push(t), dragRefused: (m, r, why) => refused.push(why), dragHist: (e) => hist.push(e), dragStat: (e) => stats.push(e) };
  const sock = (id, name, car) => {
    let att = JSON.stringify({ id, name, car, ip: `ip-${id}` });
    const ws = { got: [], send: (s) => ws.got.push(JSON.parse(s)), deserializeAttachment: () => JSON.parse(att), serializeAttachment: (a) => { att = JSON.stringify(a); } };
    socks.push(ws);
    return ws;
  };
  const desk = new DragDesk(lobby);
  const say = (ws, m) => desk.message(ws, ws.deserializeAttachment(), { t: 'drag', ...m });
  return { desk, all, kept, refused, hist, stats, sock, say };
}

// ---- before the restart: Johnson (right lane, 0) and TurboHedgehog (left, 1) paired, green 7 s on
let R = room();
let J = R.sock('j', 'Johnson', 'f40'), T = R.sock('t', 'TurboHedgehog', 'focus');
R.say(T, { op: 'in', l: 1 });
R.say(J, { op: 'in', l: 0 });
const go = R.all.filter((m) => m.op === 'go').at(-1);
assert.deepEqual(go.l, ['j', 't'], 'paired');

// ---- 1. the room restarts on the way down the strip (new desk, new sockets with nothing on them); both pages back
R = room();
J = R.sock('j', 'Johnson', 'f40'); T = R.sock('t', 'TurboHedgehog', 'focus');
const green = Date.now() - 13000;   // (green 13 s before the figures come: the room restarted on the way down the strip)
R.say(J, { op: 'back', run: go.run, l: 0, go: green, opp: 't', on: 'TurboHedgehog' });
assert.deepEqual(R.desk.pairs.map((p) => p.l.map((x) => x?.id || null)), [['j', null]], 'Johnson in a pair again');
R.say(T, { op: 'back', run: go.run, l: 1, go: green, opp: 'j', on: 'Johnson' });
assert.deepEqual(R.desk.pairs.map((p) => p.l.map((x) => x?.id || null)), [['j', 't']], 'TurboHedgehog joins his pair, not a new one');
const lanes = R.all.filter((m) => m.op === 'lanes').at(-1);
assert.deepEqual(lanes.p[0].map((x) => x.run), [1, 1], 'both shown on their run (the other page waits for the figures)');
assert.equal(R.all.filter((m) => m.op === 'go').length, 0, 'no new race started over it');
// the place feed again, to the other driver only
const n = J.got.length;
R.desk.feed(T, JSON.stringify({ t: 'dp', a: [250, -5.5, 50, 3, Date.now(), 0] }));
assert.equal(J.got.length, n + 1, 'feed to Johnson');
assert.equal(J.got.at(-1).id, 't');
// both finish: figures to everyone, one history entry with both
R.say(T, { op: 'end', run: go.run, r: run2, inp: 'touch' });
assert.equal(R.hist.length, 0, 'the race waits for the other run');
assert.equal(R.all.filter((m) => m.op === 'res').at(-1)?.id, 't', 'TurboHedgehog\'s figures to the pages');
R.say(J, { op: 'end', run: go.run, r: run1, inp: 'touch' });
assert.equal(R.all.filter((m) => m.op === 'res').at(-1)?.id, 'j');
assert.equal(R.hist.length, 1, 'one history entry');
const e = R.hist[0];
assert.equal(e.k, 'd');
assert.deepEqual(e.l.map((s) => [s.name, s.et, s.dnf, s.nc, s.win]), [['Johnson', 12.157, 0, 0, 0], ['TurboHedgehog', 11.892, 0, 0, 1]], 'both runs, judged, neither NOT COUNTED');
assert.equal(R.kept.length, 0, 'nothing on the board: the room did not see the run');
assert.deepEqual(R.refused, ['back', 'back']);
assert.equal(R.stats.filter((s) => s.k === 'back').length, 2, 'counted on /stats');
R.say(J, { op: 'out' }); R.say(T, { op: 'out' });
assert.equal(R.desk.pairs.length, 0, 'lanes free after');
// said again (a second welcome): nothing
R.say(J, { op: 'back', run: go.run, l: 0, go: green, opp: 't' });
assert.equal(R.desk.pairs.length, 0, 'a run ended here is not put back');

// ---- 2. one back and over the line before the other is back
R = room();
J = R.sock('j', 'Johnson', 'f40'); T = R.sock('t', 'TurboHedgehog', 'focus');
R.say(J, { op: 'back', run: 'd77123', l: 0, go: Date.now() - 13000, opp: 't', on: 'TurboHedgehog' });
R.say(J, { op: 'end', run: 'd77123', r: run1 });
R.say(J, { op: 'out' });
assert.equal(R.hist.length, 0, 'waits for TurboHedgehog');
R.say(T, { op: 'back', run: 'd77123', l: 1, go: Date.now() - 13000, opp: 'j' });
assert.deepEqual(R.desk.pairs.map((p) => p.l.map((x) => x?.id || null)), [[null, 't']], 'a pair of his own (Johnson left his)');
R.say(T, { op: 'end', run: 'd77123', r: run2 });
assert.equal(R.hist.length, 1);
assert.deepEqual(R.hist[0].l.map((s) => s.name), ['Johnson', 'TurboHedgehog']);

// ---- 3. refused
R = room();
J = R.sock('j', 'Johnson', 'f40'); T = R.sock('t', 'TurboHedgehog', 'focus');
R.say(J, { op: 'back', run: 'd1', l: 0, go: Date.now() - 3000, opp: '' });
assert.equal(R.desk.pairs.length, 0, 'a race with no opponent');
R.say(J, { op: 'back', run: 'd1', l: 0, go: Date.now() + 60000, opp: 't' });
assert.equal(R.desk.pairs.length, 0, 'a green far ahead');
R.say(J, { op: 'back', run: 'd1', l: 0, go: Date.now() - 200000, opp: 't' });
assert.equal(R.desk.pairs.length, 0, 'a green long gone');
R.say(J, { op: 'back', run: 'x1', l: 0, go: Date.now(), opp: 't' });
assert.equal(R.desk.pairs.length, 0, 'not a run name');
R.say(T, { op: 'in', l: 1 });
R.say(T, { op: 'back', run: 'd1', l: 1, go: Date.now() - 3000, opp: 'j' });
assert.equal(R.desk.find('t').e.run, '', 'one holding a lane already is not moved');
R.desk.born -= 61000;
R.say(J, { op: 'back', run: 'd1', l: 0, go: Date.now() - 3000, opp: 't' });
assert.ok(!R.desk.find('j'), 'not a minute after the room began');
// a practice back: its own pair, its figures in the history
R = room();
J = R.sock('j', 'Johnson', 'f40');
R.say(J, { op: 'back', run: 'p4455', l: 1, go: Date.now() - 13000 });
R.say(J, { op: 'end', run: 'p4455', r: run1 });
assert.equal(R.hist.length, 1); assert.equal(R.hist[0].k, 'p'); assert.equal(R.hist[0].l[1].et, 12.157);

console.log('drag restart: OK');
