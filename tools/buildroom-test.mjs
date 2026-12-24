// The building of a frame after its picture, and only as much of it as the frame has left (src/buildroom.js, src/jobs.js): the
// figures, and a laptop made up of a processor, a small graphics card and a screen, driven past places that build themselves with
// the building before the drawing, as it was, and after it. Run: node tools/buildroom-test.mjs [log]   (no page, a second)
let clock = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => clock }, configurable: true });
const { room, keep, createOwed, createTurn } = await import('../src/buildroom.js');
const { jobs } = await import('../src/jobs.js');
const log = process.argv.includes('log');
let bad = 0;
const ok = (what, y, got = '') => { if (!y) bad++; console.log(`${y ? 'ok  ' : 'FAIL'} ${what}${got !== '' ? `: ${got}` : ''}`); };

// ---- how much
ok('plenty left: the usual share, no more', room(5, 12, 0) === 5);
ok('less left than the share: what is left', room(5, 3, 0) === 3);
ok('nothing left: a third of the share, so that the city still comes', Math.abs(room(5, -4, 0) - 1.65) < 0.01);
ok('the whole share again once something has waited two seconds', room(5, -4, 2100) === 5);
ok('and never more than it', room(5, -4, 60000) === 5 && room(5, 40, 60000) === 5);
ok('at 30 a second more is kept for the browser', keep(33.3) > keep(16.7) && keep(8.3) === 1.5);

// ---- whose late picture it was: a frame of 5 ms at 0, its building from 5 on, the next refresh at 16.7
{
  const near = (x, y) => Math.abs(x - y) < 0.01, frame = (o, ts, js, build, what) => {
    // (as main.js has it: the next frame asked for at ts, the frame's own js, then its building)
    o.asked(ts, f); const seen = { js: f.js, build: f.build, what: f.bwhat };
    const own = js; f.build = o.ms; f.bwhat = o.what; f.js = own + o.ms;
    const from = Math.max(ts, at) + js; if (build) { f.build = build; f.bwhat = what; o.done(from, from + build, f); f.js = own + f.build; }
    at = from + build;
    return seen;
  };
  const f = { js: 0, build: 0, bwhat: '' }; let at = 0;
  let o = createOwed();
  frame(o, 0, 5, 4, 'a wall'); let s = frame(o, 16.7, 5, 0, '');
  ok('a building done before the next refresh is that frame\'s', near(s.build, 4) && near(s.js, 9) && s.what === 'a wall' && o.ms === 0);
  o = createOwed(); at = 0;
  frame(o, 0, 5, 1700, 'a big place'); s = frame(o, 16.7, 5, 3, 'a wall');
  ok('one that ran on past the refresh: the gap before it had only its beginning', near(s.build, 11.7) && near(s.js, 16.7), `${s.build.toFixed(1)} ms`);
  s = frame(o, 1716.7, 5, 0, '');
  ok('and the long gap after it has the rest, with its name', near(s.build, 1688.3 + 3) && near(s.js, 1688.3 + 8) && s.what === 'a big place', `${s.build.toFixed(1)} ms, ${s.what}`);
  s = frame(o, 1733.4, 5, 0, '');
  ok('told once', near(s.build, 0) && s.what === '');
  o = createOwed(); at = 0;
  frame(o, 0, 5, 1700, 'a big place'); s = frame(o, 1716.7, 5, 0, '');
  ok('a browser that asks for the frame only then: all of it in the gap it was in', near(s.build, 1700) && s.what === 'a big place' && o.ms === 0);
}

// ---- the laptop. A frame: the game's own work, the drawing's calls (the card may begin half way through them), the building before or
// after. The card draws one picture after the other. A picture is seen at the first refresh after the card is through with it and the page has
// handed it over (at the end of the frame's own work). The page may be two pictures ahead of the card, then it waits.
const R = 1000 / 60;
function drive({ game, draw, card, last, secs = 60, every = 1, burst = 1.5 }) {
  clock = 1e6; jobs.setLive(true);
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const busy = (ms) => { clock += ms; };
  // a place every `burst` seconds: 40 to 90 ms of rows, a page of paint of 7 ms in the middle that cannot be cut
  const place = () => jobs.add(function* () {
    const rows = 150 + rnd() * 250;
    for (let i = 0; i < rows; i++) { busy(0.2); if (jobs.late()) yield; }
    yield 'frame'; busy(7); yield;
    for (let i = 0; i < 60; i++) { busy(0.2); if (jobs.late()) yield; }
  }, 'place');
  const step = R * every, end = clock + secs * 1000, seen = [];
  let free = 0, next = clock, placeAt = clock + 500, longest = 0, pace = step;
  const ends = [];
  while (clock < end) {
    // (the next refresh the page is asked at: not before the last frame's work is over, nor two pictures ahead of the card)
    const wait = ends.length > 1 ? ends[ends.length - 2] : 0;
    while (next < Math.max(clock, wait)) next += R;
    const from = next;
    clock = Math.max(clock, from); next += step;
    if (clock > placeAt) { placeAt += burst * 1000; place(); }
    const share = Math.max(2.5, Math.min(14, pace * 0.3)), build = () => jobs.tick(last ? room(share, from + pace - keep(pace) - clock, jobs.waited) : share, Math.max(12, pace * 0.25), false, last);
    busy(game);
    if (!last) build();
    const began = clock + draw / 2; busy(draw);
    const handed = clock;
    // (what a picture weighs drifts with the view, by a third either way over some seconds, and a little from one to the next)
    const g = card * (1 + 0.33 * Math.sin(clock / 2100) + 0.04 * (rnd() - 0.5));
    free = Math.max(free, began) + g; ends.push(free); if (ends.length > 4) ends.shift();
    seen.push(Math.ceil((Math.max(free, handed) + 1) / R - 1e-6));
    if (last) build();
    longest = Math.max(longest, jobs.waited);
  }
  jobs.setLive(false);
  // (pictures that stay another number of refreshes than they are meant to)
  let off = 0; for (let i = 1; i < seen.length; i++) if (seen[i] - seen[i - 1] !== every) off++;
  return { pictures: seen.length, off, share: off / seen.length, longest };
}
// ---- something a frame may leave to the next (the scene drawn again for the car's mirror): it goes in a frame with room, and goes on where none has
{
  // `frames` frames with left(i) ms each, a job of 8 ms due in all of them: how often it went, and how often in a frame without room
  const go = (left, frames) => {
    const t = createTurn(20); let n = 0, late = 0;
    for (let i = 0; i < 30; i++) t.took(8);
    for (let i = 0; i < frames; i++) if (!t.waits(left(i))) { n++; if (left(i) < t.ms) late++; t.took(8); }
    return { n, late, full: t.full };
  };
  const roomy = go(() => 12, 200), never = go(() => 2, 210), mixed = go((i) => (i % 5 === 3 ? 10 : 1), 200), rare = go((i) => (i % 40 === 0 ? 10 : 1), 400);
  ok('a frame with room for it: never waits', roomy.n === 200 && roomy.full === 0);
  ok('no frame with room: once in 21 frames, not never', never.n === 10, `${never.n} times in 210 frames`);
  ok('one frame in five with room: in those alone', mixed.late === 0 && mixed.n === 40, `${mixed.n} times, ${mixed.late} in a full frame`);
  ok('one in forty: at the end of its wait in a full one', rare.n >= 18 && rare.n <= 21, `${rare.n} times in 400 frames, ${rare.late} in a full one`);
}

const CASES = [
  ['a T480: the page 8 ms, the card 7 to 15 of 16.7', { game: 4, draw: 4, card: 11 }, 0.5],
  ['a busier T480: the page 10 ms, the card 7 to 13', { game: 5, draw: 5, card: 10 }, 0.75],
  ['an Iris Xe: the page 5 ms, the card 8 to 16', { game: 2.5, draw: 2.5, card: 12 }, 0.5],
  ['a T440s held at 30: the page 20 ms, the card 15 to 29 of 33', { game: 10, draw: 10, card: 22, every: 2 }, 0.5],
];
for (const [what, laptop, most] of CASES) {
  // (none: the same drive past no places at all, whose uneven pictures are the card's own drift)
  const none = drive({ ...laptop, last: false, burst: 1e9 }), was = drive({ ...laptop, last: false }), now = drive({ ...laptop, last: true });
  if (log) console.log('    ', JSON.stringify(none), JSON.stringify(was), JSON.stringify(now));
  const a = was.off - none.off, b = Math.max(0, now.off - none.off);
  ok(`${what}: pictures at the wrong refresh because of building in a minute, ${a} with it before the drawing, ${b} after it`, b <= a * most);
  ok('  and the places are there about as soon', now.longest < Math.max(1000, was.longest * 2.5), `the longest wait ${Math.round(was.longest)} and ${Math.round(now.longest)} ms`);
}
console.log(bad ? `${bad} FAILED` : 'ALL OK');
process.exit(bad ? 1 : 0);
