// The drag strip's server side (worker/drag.js) against a player with the console or a script on the socket (Martin
// 2 Dec 2026: "once the 50 done, continue on hacking and cheat cases"; the list: /mnt/project-files/drag-tests/
// TESTPLAN-2.md, H numbers). Each case sends what a changed page could and says what must not get through.
// Fast (node, no browser):   node tools/drag-cheat-test.mjs
import assert from 'node:assert/strict';
import { DragDesk } from '../worker/drag.js';
import { STRIP_O, STRIP_U } from '../src/race/dragrules.js';

let all = [], socks = [], kept = [], refused = [], hist = [];
const lobby = { broadcast: (m) => all.push(m), ctx: { getWebSockets: () => socks }, dragTime: (t) => kept.push(t), dragRefused: (m, r, why) => refused.push(why), dragHist: (e) => hist.push(e) };
const sock = (id, name, extra = {}) => {
  let att = JSON.stringify({ id, name, car: 'f40', ip: `ip-${id}`, dc: 1, ...extra });
  const ws = { id, got: [], send: (s) => ws.got.push(JSON.parse(s)), deserializeAttachment: () => JSON.parse(att), serializeAttachment: (a) => { att = JSON.stringify(a); } };
  socks.push(ws);
  return ws;
};
const me = (ws) => ws.deserializeAttachment();
let desk;
const say = (ws, m) => desk.message(ws, me(ws), { t: 'drag', ...m });
const fresh = () => { all = []; socks = []; kept = []; refused = []; hist = []; desk = new DragDesk(lobby); };
const at = (d, w) => [STRIP_O[0] + STRIP_U[0] * d - STRIP_U[1] * w, STRIP_O[1] + STRIP_U[1] * d + STRIP_U[0] * w];
// the server's clock, ours to move
let T = Date.now();
Date.now = () => T;
// a run as the server hears it: the car's middle from d0 (2 m behind the line) to past the finish in et s from rt after green
const drive = (id, lane, go, { rt = 0.3, et = 12, d0 = -2, upTo = 402.4 } = {}) => {
  const w = lane ? -5.5 : 5.5;
  for (let t = -1; t <= rt + et + 0.25; t += 0.1) {
    const s = Math.max(0, t - rt);
    T = Math.round(go + t * 1000);
    desk.seen(id, ...at(Math.min(d0 + (upTo - d0) * (s / et) ** 2, upTo + 20), w), T);
  }
};
const duel = () => { fresh(); const A = sock('a', 'Ann'), B = sock('b', 'Bob'); say(A, { op: 'in', l: 0 }); say(B, { op: 'in', l: 1 }); return { A, B, g: all.filter((m) => m.op === 'go').at(-1) }; };
const solo = (extra) => { fresh(); const A = sock('a', 'Ann', extra); say(A, { op: 'in', l: 0 }); say(A, { op: 'solo', go: T + 1000 }); return { A, g: all.filter((m) => m.op === 'go').at(-1) }; };
const res = (id) => all.filter((m) => m.op === 'res' && m.id === id).at(-1)?.r;
// both drive a race of two: a in `ea` s, b in `eb` s; the clock ends where a's run does
const both = (g, ea, eb, ra = 0.3, rb = 0.3) => { const t0 = T; drive('b', 1, g.go, { rt: rb, et: eb }); T = t0; drive('a', 0, g.go, { rt: ra, et: ea }); };
let n = 0;
const ok = (name, fn) => { fn(); n++; console.log(`  ok ${name}`); };

ok('an honest race of two and an honest practice still count', () => {
  const { A, B, g } = duel();
  both(g, 12.6, 12.0);
  T = g.go + 12400; say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, vq: 200, tot: 12.3 } });
  T = g.go + 13000; say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 12.6, vq: 195, tot: 12.9 } });
  assert.equal(res('a').tot, 12.9); assert.equal(res('b').tot, 12.3);
  assert.equal(res('a').dnf + res('b').dnf, 0);
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1]);
  assert.equal(kept.length, 2, 'both on the board');
  const s = solo();
  drive('a', 0, s.g.go, { et: 11.8 }); T = s.g.go + 12200; say(s.A, { op: 'end', run: s.g.run, r: { rt: 0.3, et: 11.8, vq: 215 } });
  assert.equal(kept.length, 1); assert.deepEqual(refused, []);
});
ok('H1 a made-up total does not win: the total is R/T + ET', () => {
  const { A, B, g } = duel();
  both(g, 13, 12, 0.5, 0.3);
  T = g.go + 12400; say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, vq: 200, tot: 12.3 } });
  T = g.go + 13600; say(A, { op: 'end', run: g.run, r: { rt: 0.5, et: 13, vq: 190, tot: 1.0 } });
  assert.equal(res('a').tot, 13.5);
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1]);
});
ok('H1b a made-up ET in a race of two is no finish on the pages, as in the history', () => {
  const { A, B, g } = duel();
  both(g, 13, 12);
  T = g.go + 12400; say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, vq: 200, tot: 12.3 } });
  T = g.go + 13400; say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 3, vq: 190, tot: 3.3 } });
  assert.equal(res('a').dnf, 1); assert.equal(res('a').tot, null);
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1]);
});
ok('H2 a race cannot be called off once it is under way', () => {
  const { A, B, g } = duel();
  both(g, 14, 12);
  T = g.go + 11000; say(A, { op: 'off', run: g.run });
  assert.ok(!all.some((m) => m.op === 'off'), 'not called off');
  T = g.go + 12400; say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, vq: 200, tot: 12.3 } });
  assert.equal(kept.length, 1, "the honest driver's time on the board");
  say(A, { op: 'out' });
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1], 'and the race in the history, lost by the one who left');
});
ok('H2b called off in its first seconds (the page was on a practice run): still off, no history', () => {
  const { A, B, g } = duel();
  T += 800; say(A, { op: 'off', run: g.run });
  assert.ok(all.some((m) => m.op === 'off'));
  assert.equal(hist.length, 0);
  assert.equal(desk.find('b').e.run, '');
});
ok('H4 a car changed for the Rocket after taking the line gets no race and no practice', () => {
  fresh();
  const A = sock('a', 'Ann'), B = sock('b', 'Bob');
  say(A, { op: 'in', l: 0 });
  const a = me(A); a.car = 'rocket'; A.serializeAttachment(a);
  say(B, { op: 'in', l: 1 });
  assert.ok(!all.some((m) => m.op === 'go'), 'no race');
  assert.equal(desk.find('a'), null, 'off the line');
  assert.ok(desk.find('b'), 'the other waits on');
  const s = solo();
  const x = me(s.A); x.car = 'rocket'; s.A.serializeAttachment(x);
  drive('a', 0, s.g.go, { et: 11.8 }); T = s.g.go + 12200; say(s.A, { op: 'end', run: s.g.run, r: { rt: 0.3, et: 11.8, vq: 215 } });
  assert.equal(kept.length, 0);
});
ok('H9 made-up places are not passed on to the other driver', () => {
  const { A, B } = duel();
  const sent = () => B.got.filter((m) => m.t === 'dp').length;
  desk.feed(A, JSON.stringify({ t: 'dp', a: [1e300, -1e300, 9e99, 1, T, 0, 0] }));
  desk.feed(A, JSON.stringify({ t: 'dp', a: [100, 500, 40, 1, T, 0, 0] }));
  desk.feed(A, JSON.stringify({ t: 'dp', a: [100, 5.5, 40, 1, T, 0, 99] }));
  assert.equal(sent(), 0);
  desk.feed(A, JSON.stringify({ t: 'dp', a: [100.25, 5.5, 40.1, 1.2, T, 0, -0.012] }));
  assert.equal(sent(), 1, 'an honest place goes through');
});
ok('H10 figures once a run: not twice, not after leaving it', () => {
  const { A, B, g } = duel();
  both(g, 13, 12);
  T = g.go + 13400;
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 13, vq: 190, tot: 13.3 } });
  say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 11.5, vq: 215, tot: 11.8 } });
  assert.equal(all.filter((m) => m.op === 'res' && m.id === 'a').length, 1);
  say(B, { op: 'out' });
  say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 11.5, vq: 215, tot: 11.8 } });
  assert.equal(all.filter((m) => m.op === 'res' && m.id === 'b').length, 0, 'left the run: no figures after');
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [1, 0]);
});
ok('H12 a run begun 60 m down the strip is not a quarter mile', () => {
  const { A, g } = solo();
  drive('a', 0, g.go, { et: 11.5, d0: 60 }); T = g.go + 11900; say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 11.5, vq: 215 } });
  assert.equal(kept.length, 0); assert.deepEqual(refused, ['start']);
});
ok('H12b the longest car (the bus, its middle 6 m behind the line) starts on the line', () => {
  const { A, g } = solo({ car: 'bus' });
  drive('a', 0, g.go, { et: 27, d0: -6 }); T = g.go + 27400; say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 27, vq: 80 } });
  assert.equal(kept.length, 1);
});
ok('H5 H13 slow motion or a shaved time: a run much longer in real time than its figures say is refused, and no finish in a race of two', () => {
  const s = solo();
  drive('a', 0, s.g.go, { et: 60 }); T = s.g.go + 60500; say(s.A, { op: 'end', run: s.g.run, r: { rt: 0.05, et: 11.5, vq: 215 } });
  assert.equal(kept.length, 0); assert.deepEqual(refused, ['clock']);
  const { A, B, g } = duel();
  both(g, 17, 12);
  T = g.go + 12400; say(B, { op: 'end', run: g.run, r: { rt: 0.3, et: 12, vq: 200, tot: 12.3 } });
  T = g.go + 17400; say(A, { op: 'end', run: g.run, r: { rt: 0.3, et: 11.6, vq: 215, tot: 11.9 } });
  assert.equal(res('a').dnf, 1);
  assert.deepEqual(hist.at(-1).l.map((x) => x.win), [0, 1]);
  // (an honest slow page: its clock 2 s behind real time, heard a second late)
  const h = solo();
  drive('a', 0, h.g.go, { et: 16 }); T = h.g.go + 17300; say(h.A, { op: 'end', run: h.g.run, r: { rt: 0.3, et: 14, vq: 200 } });
  assert.equal(kept.length, 1, refused.join());
});
ok('H21 lanes from one address: eight at most', () => {
  fresh();
  const got = [];
  for (let i = 0; i < 10; i++) { const s = sock('s' + i, 'S' + i, { ip: 'one' }); say(s, { op: 'in', l: 0, x: 'nobody' }); got.push(s.got.some((m) => m.op === 'no')); }
  assert.equal(got.filter(Boolean).length, 2, 'the ninth and tenth refused');
  const V = sock('v', 'Vic'); say(V, { op: 'in', l: 0, x: 'nobody' });
  assert.ok(desk.find('v'), 'another address still gets a lane');
});
console.log(`drag cheats: ${n} ok`);
