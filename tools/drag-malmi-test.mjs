// The drag strip on Malmi's runway in Helsinki, the server's side (worker/drag.js with src/race/dragrules.js MALMI; Martin, 26 Dec
// 2026: "you are given an option to wait for others, challenge someone or practice run. multiple races can happen simultaneously ...
// rematch option"): two who wait race whichever line each took, a practice run picked there is nobody's race, the eighth of a mile
// is what a run is judged over, races go into the history and clean times on LAP TIMES (Martin, that evening: "actually add then to
// the lap times part the malmi drag too").
//   node tools/drag-malmi-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';
import { DRAG_QUARTER, dragStripOf, MALMI, stripDW, ULENURME } from '../src/race/dragrules.js';

const S = dragStripOf('helsinki');
assert.equal(S, MALMI); assert.equal(dragStripOf('tartu'), ULENURME); assert.equal(S.len, DRAG_QUARTER / 2);
const at = (d, w) => [S.o[0] + S.u[0] * d - S.u[1] * w, S.o[1] + S.u[1] * d + S.u[0] * w];
{ const [d, w] = stripDW(...at(50, 3.7), S); assert.ok(Math.abs(d - 50) < 1e-6 && Math.abs(w - 3.7) < 1e-6); }

let all = [], socks = [], hist = [], kept = [], refused = [];
const lobby = { city: 'helsinki', broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: (t) => kept.push(t), dragRefused: (m, r, why) => refused.push(why), dragHist: (e) => { hist.push(e); return hist.length; } };
const sock = (id, car = 'f40') => {
  let att = JSON.stringify({ id, name: id.toUpperCase(), car, ip: `ip-${id}`, dc: 1 });
  const ws = { got: [], send: (s) => ws.got.push(JSON.parse(s)), deserializeAttachment: () => JSON.parse(att), serializeAttachment: (a) => { att = JSON.stringify(a); } };
  socks.push(ws);
  return ws;
};
let desk;
const fresh = () => { all = []; socks = []; hist = []; kept = []; refused = []; desk = new DragDesk(lobby); };
const say = (ws, m) => desk.message(ws, ws.deserializeAttachment(), { t: 'drag', ...m });
const last = (op) => all.filter((m) => m.op === op).at(-1);
const gos = () => all.filter((m) => m.op === 'go');
const told = (ws, op) => ws.got.filter((m) => m.op === op).at(-1);
const T = Date.now; let clock = T(); Date.now = () => clock;

// 1. two waiting, both on the right line: the second is sent over to the left one and the race starts once they are there
fresh();
{
  const A = sock('a'), B = sock('b');
  say(A, { op: 'in', l: 0 });
  clock += 1000; say(B, { op: 'in', l: 0 });
  assert.equal(told(B, 'swap')?.l, 1, 'sent to the other lane'); assert.equal(told(B, 'swap').id, 'a');
  assert.equal(gos().length, 0);
  say(B, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['a', 'b']);
  assert.equal(all.filter((m) => m.op === 'lanes').at(-1).p.length, 1);
}
// 2. a practice run picked: nobody is put opposite it, whoever waits, and it is told as such
fresh();
{
  const A = sock('a'), B = sock('b'), C = sock('c');
  say(A, { op: 'in', l: 0, s: 1 });
  assert.equal(last('lanes').p[0][0].s, 1);
  say(B, { op: 'in', l: 1 }); say(C, { op: 'in', l: 1, to: 'a' });
  assert.equal(gos().length, 0, 'nobody races the one practising');
  // (b waited in the left lane and c came into it: c is sent to the right one)
  assert.equal(told(C, 'swap')?.l, 0);
  say(C, { op: 'in', l: 0 });
  assert.deepEqual(last('go').l, ['c', 'b']);
  say(A, { op: 'solo', go: clock + 1500 });
  assert.deepEqual(last('go').l, ['a', null]);
}
// 3. a whole race over the eighth of a mile: judged, in the history, both times for the board; then the rematch in swapped lanes
fresh();
{
  const A = sock('a'), B = sock('b', 'm3');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 });
  const go = last('go'), run = go.run;
  const cars = [[A, 'a', 0, 7.9, 170, 0.30], [B, 'b', 1, 8.6, 152, 0.25]];
  const place = (rt, et, t) => (t < rt ? 0 : Math.min(S.len + 60, S.len * ((t - rt) / et) ** 1.6));
  for (let t = -1; t < 10; t += 0.1) { clock = go.go + t * 1000; for (const [, id, l, et, , rt] of cars) desk.seen(id, ...at(place(rt, et, t) - 2, S.lanes[l]), clock); }
  for (const [ws, , , et, vq, rt] of cars) say(ws, { op: 'end', run, r: { rt, et, t60: et * 0.25, t330: et * 0.66, vq, red: 0, foul: 0, dnf: 0, tot: rt + et }, inp: 'kb' });
  assert.deepEqual(refused, [], 'believed'); assert.deepEqual(kept.map((t) => [t.name, t.car, t.r.et]), [['A', 'f40', 7.9], ['B', 'm3', 8.6]], 'on the board');
  assert.equal(hist.length, 1); assert.equal(hist[0].k, 'd'); assert.equal(hist[0].l[0].win, 1); assert.equal(hist[0].l[0].et, 7.9);
  say(A, { op: 'out' }); say(B, { op: 'out' });
  clock += 3000; say(A, { op: 're', id: 'b', l: 1 });
  assert.equal(told(B, 're')?.id, 'a');
  say(B, { op: 'in', l: 0 }); say(A, { op: 'in', l: 1 });
  assert.deepEqual(last('go').l, ['b', 'a']);
}
// 4. too quick for the eighth is not believed; over the line of the lane is a foul the server sees
fresh();
{
  const A = sock('a', 'w201');
  say(A, { op: 'in', l: 0, s: 1 }); say(A, { op: 'solo', go: clock + 1500 });
  const go = last('go');
  for (let t = -1; t < 9; t += 0.1) { clock = go.go + t * 1000; desk.seen('a', ...at(t < 0.2 ? -2 : Math.min(260, S.len * ((t - 0.2) / 6) ** 1.6) - 2, S.lanes[0]), clock); }
  say(A, { op: 'end', run: go.run, r: { rt: 0.2, et: 6, t60: 1.6, t330: 4, vq: 170, red: 0, foul: 0, dnf: 0, tot: 6.2 } });
  assert.equal(refused.length, 1); assert.equal(kept.length, 0);
}
// (and a clean one of a page whose address changes how the car drives is judged and goes on no board)
fresh();
{
  const A = sock('a', 'w201');
  say(A, { op: 'in', l: 0, s: 1 }); say(A, { op: 'solo', go: clock + 1500 });
  const go = last('go');
  for (let t = -1; t < 13; t += 0.1) { clock = go.go + t * 1000; desk.seen('a', ...at(t < 0.2 ? -2 : Math.min(260, S.len * ((t - 0.2) / 11) ** 1.6) - 2, S.lanes[0]), clock); }
  say(A, { op: 'end', run: go.run, nb: 1, r: { rt: 0.2, et: 11, t60: 2.9, t330: 7.2, vq: 112, red: 0, foul: 0, dnf: 0, tot: 11.2 } });
  assert.deepEqual(refused, []); assert.equal(kept.length, 0); assert.equal(hist.length, 1);
}
// 5. three races at once, and the ninth and tenth driver wait for each other
fresh();
{
  const W = [...'abcdefgh'].map((c) => sock(c));
  W.slice(0, 6).forEach((ws, i) => { say(ws, { op: 'in', l: i & 1 }); clock += 200; });
  assert.equal(gos().length, 3); assert.equal(new Set(gos().map((g) => g.run)).size, 3);
  say(W[6], { op: 'in', l: 1 }); assert.equal(gos().length, 3); say(W[7], { op: 'in', l: 0 }); assert.equal(gos().length, 4);
}
// 6. Ülenurme goes on as it was: two in one lane wait there, each in a pair of their own
fresh(); lobby.city = 'tartu'; desk = new DragDesk(lobby);
{
  const A = sock('a'), B = sock('b');
  say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 0 });
  assert.equal(told(B, 'swap'), undefined); assert.equal(last('lanes').p.length, 2);
}
Date.now = T;
console.log('OK: Malmi\'s drag strip on the server: whoever waits races, a practice alone, the eighth judged, history and board, rematch, several races at once; Ülenurme as before');
