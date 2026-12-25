// How fast is this machine now, and how much slower must a page be made to stand for a slower computer?
//
// tools/freeze-profile.cjs drives the game as an office laptop: the page's processor made 2.5 times slower than the test machine's.
// But the test machine is a rented one and has no pace of its own: on the morning of 25 Dec 2026 the same game was busy for over 33 ms
// 1,347, 1,121, 128 and 1,696 times on that drive (limit 180) within an hour and forty minutes, nothing else running beside it. What
// was measured was the machine's neighbours.
//
// So a second browser beside the drive does one fixed piece of work, some 20 ms of it every 0.7 s, made as much slower as the game's
// page is, and the slowdown is set so that this work always takes TARGET ms: more on a fast machine, less on a slow one. The game's
// page then meets the same laptop whatever machine stands under it. The work is of a frame's own kind: matrices multiplied down a tree
// of 700 things, a list sorted, objects read all over 10 MB of memory (a busy neighbour takes the memory first). It is in a browser of
// its own, so nothing the game does can make it slower: a slower game still reads as a slower game (tools/pace-test.cjs).
// What it cannot take away is the unevenness inside a second, so a single long stretch still comes and goes (tools/perf-budget.cjs
// drives a second time before it says over).
//
// TARGET says which laptop. It was picked by driving, the limits in tools/perf-budget.json left as they stood (180 and 14 times over 33
// and 50 ms): times over 33 / 50 ms with the game of 25 Dec 2026, with every frame's work made a fifth longer, and with the game of the
// day before (5247d163, before #2468 made it light for such laptops: what the limits are to say no to):
//   5.4   3 to 29 / 1 to 7      31 / 4                   61 and 73 / 4 and 3      too quick a laptop: nothing slower is over
//   6.8   31 to 100 / 0 to 20   194 and 208 / 18 and 15  239 and 273 / 11 and 18
//   7.6   49 to 200 / 2 to 21   437 and 430 / 41 and 39  361 and 417 / 49 and 57  too slow a one: over 33 ms today's game is over too
// At 6.8 one or another figure of today's game was still over in 2 of 10 drives (20 times over 50 ms; one stretch of 165 ms, limit 140),
// never the same one twice: hence the second drive. It belongs to those limits: whoever moves it makes them mean another laptop.
//
//   const pace = await createPace({ rate: 2.5 });     // rate: where to begin
//   pace.follow(cdp)      this page is made slower as the pace asks, from now on (a CDP session of it)
//   await pace.settle()   a score of readings first
//   pace.start()          the summary's figures count from here
//   await pace.stop()     -> { rate, least, most, work, floor }: the slowdown given (mean, least, most), the fixed work's time (ms, its
//                         mean), and the share of the readings in which the machine was too slow for it even when not slowed at all
const { chromium } = require('playwright');

const TARGET = 6.8, MOST = 12, KEEP = 14, EVERY = 700;

const WORK = () => {
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, N = 700, tree = [], far = [], order = [];
  for (let i = 0; i < N; i++) tree.push({ id: i, m: new Float32Array(16).map(rnd), w: new Float32Array(16), p: i ? tree[Math.floor(rnd() * i)] : null, x: rnd() * 1e3, z: rnd() * 1e3, mat: 'k' + (i % 37), d: 0 });
  for (let i = 0; i < 60000; i++) { far.push({ v: i, next: null, a: [i, i + 1], m: new Float32Array(4) }); order.push(i); }
  for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [order[i], order[j]] = [order[j], order[i]]; }
  for (let i = 0; i < order.length; i++) far[order[i]].next = far[order[(i + 1) % order.length]];
  let at = far[0];
  const mul = (a, b, c) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) c[j * 4 + i] = a[i] * b[j * 4] + a[4 + i] * b[j * 4 + 1] + a[8 + i] * b[j * 4 + 2] + a[12 + i] * b[j * 4 + 3]; };
  const once = () => {
    const t0 = performance.now(); let s = 0;
    for (let k = 0; k < 8; k++) {
      for (const o of tree) if (o.p) mul(o.p.w, o.m, o.w); else o.w.set(o.m);
      const list = []; for (const o of tree) { const dx = o.x - k * 50, dz = o.z - k * 40; o.d = dx * dx + dz * dz; list.push(o); }
      list.sort((a, b) => (a.mat < b.mat ? -1 : a.mat > b.mat ? 1 : a.d - b.d)); s += list[3].d;
    }
    let o = at; for (let i = 0; i < 25000; i++) { s += o.v + o.m[1]; o = o.next; } at = o;
    window.__sum = s; return performance.now() - t0;
  };
  window.__pace = () => { const t = []; for (let i = 0; i < 3; i++) t.push(once()); return t.sort((a, b) => a - b)[1]; };
};
const mid = (l) => [...l].sort((a, b) => a - b)[l.length >> 1];
// (the mean without the highest sixth: a core shared with a neighbour goes at two speeds in turns, and the middle reading jumps from one to the other)
const usual = (l) => { const s = [...l].sort((a, b) => a - b).slice(0, Math.max(1, Math.ceil(l.length * 5 / 6))); return s.reduce((a, x) => a + x, 0) / s.length; };

async function createPace({ rate = 2.5, target = TARGET, every = EVERY, machine = 1 } = {}) {
  // (machine: this machine played so many times slower than it is, for tools/pace-test.cjs: both pages get that on top, the rule is not told)
  const b = await chromium.launch(), p = await (await b.newContext()).newPage();
  await p.goto('about:blank'); await p.evaluate(WORK);
  const cdp = await p.context().newCDPSession(p), pages = [], unit = [], log = [];
  let on = true, from = Infinity, slower = machine;
  const give = (r) => Promise.all([cdp, ...pages].map((c) => c.send('Emulation.setCPUThrottlingRate', { rate: r * slower }).catch(() => {})));
  // one reading: what the work would take unslowed, as the last KEEP readings have it, and the slowdown that brings it to TARGET
  const read = async () => {
    const ms = await p.evaluate(() => __pace());
    unit.push(ms / rate); if (unit.length > KEEP) unit.shift();
    const want = target / usual(unit), next = Math.min(MOST, Math.max(1, want));
    log.push({ t: Date.now(), ms, rate, want });
    if (Math.abs(next / rate - 1) > 0.02) { rate = next; await give(rate); }
  };
  for (let i = 0; i < 10; i++) await p.evaluate(() => __pace());   // (the browser's own fast code first)
  await give(rate);
  let loop = Promise.resolve();
  const run = async () => { while (on) { await new Promise((r) => setTimeout(r, every)); if (on) await read().catch(() => { on = false; }); } };
  return {
    log, get rate() { return rate; },
    async follow(c) { pages.push(c); await give(rate); },
    async settle(n = 20) { for (let i = 0; i < n; i++) await read(); loop = run(); },
    start() { from = Date.now(); },
    machineIs(k) { slower = k; return give(rate); },
    async stop() {
      on = false; await loop; await b.close().catch(() => {});
      const L = log.filter((x) => x.t >= from), l = L.length ? L : log, r = l.map((x) => x.rate);
      return { rate: +(r.reduce((a, x) => a + x, 0) / r.length).toFixed(2), least: +Math.min(...r).toFixed(2), most: +Math.max(...r).toFixed(2), work: +usual(l.map((x) => x.ms)).toFixed(1), floor: +(l.filter((x) => x.want < 1).length / l.length).toFixed(2) };
    },
  };
}

// What the laptop's drive is judged by: its figures (summarise in tools/freeze-profile.cjs) and their names among the limits
// (`drive.laptop` in tools/perf-budget.json). A drive counts unless the machine was slower than that laptop for over a quarter of it;
// a figure is over when it is over in every drive. (One that does not count can say that the game is inside, as too slow a machine
// only makes the figures higher; by itself it can never say over.)
const FIGURES = { busy33: 'busyOver33ms', busy50: 'busyOver50ms', busyLongest: 'busyLongestMs', jsP95: 'jsP95Ms', pauses100: 'gapsOver100ms' };
const counts = (D) => !!D && !(D.pace?.floor > 0.25);
const overIn = (drives, limits) => { const l = drives.filter(Boolean); return l.some(counts) ? Object.keys(FIGURES).filter((k) => l.every((D) => D[k] > limits[FIGURES[k]])) : []; };

module.exports = { createPace, TARGET, FIGURES, counts, overIn };
