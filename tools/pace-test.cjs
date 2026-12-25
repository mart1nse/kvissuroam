// Does the office laptop's drive read the game and not the machine?   node tools/pace-test.cjs [port=5198]
//
// Needs the dev server (npx vite --port 5198) and the machine to itself; some 7 to 13 minutes. The drive of tools/perf-budget.cjs (4.5 km
// through the centre as an office laptop, tools/freeze-profile.cjs) three ways, judged as the check judges it: by the limits in
// tools/perf-budget.json, driven a second time when a figure is over, over only what is over both times.
//   the game as it is                                      must be inside
//   the same on this machine made 1.3 times slower         must be inside: the pace follows the machine (tools/pace.cjs)
//   the same with every frame's own work 40 in 100 longer  must be over: a slower game is not hidden by it
// A machine too slow for that laptop by itself cannot say anything: the test says so and fails.
const fs = require('fs');
const path = require('path');
const { drive, summarise } = require('./freeze-profile.cjs');
const { FIGURES, counts, overIn } = require('./pace.cjs');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const limits = JSON.parse(fs.readFileSync(path.join(__dirname, 'perf-budget.json'), 'utf8')).drive.laptop;

// (in the page: the game's own frame made longer by so much of what it took, kept busy inside the frame; it must be called `frame` too,
// that is how the drive knows the game's frames)
const LONGER = `(() => {
  const ask = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = (f) => {
    if (f.name !== 'frame') return ask(f);
    const longer = { frame: (ts) => { const t0 = performance.now(); f(ts); const end = performance.now() + (performance.now() - t0) * 0.4; while (performance.now() < end); } };
    return ask(longer.frame);
  };
})()`;

const WAYS = [
  ['the game as it is', {}, false],
  ['on this machine made 1.3 times slower', { machine: 1.3 }, false],
  ["with every frame's work 40 in 100 longer", { more: LONGER }, true],
];

(async () => {
  let bad = 0;
  for (const [name, how, wanted] of WAYS) {
    const drives = [];
    for (let i = 0; i < 2 && (!i || !counts(drives[0]) || overIn(drives, limits).length); i++) {
      const once = () => drive({ port, route: 'centre', laptop: true, ...how });
      let r = await once();
      if (summarise(r).busyFrom !== 'profile') r = await once();
      const D = { ...summarise(r), pace: r.pace };
      drives.push(D);
      console.log(`${name}: ${Object.entries(FIGURES).map(([k, l]) => `${l} ${D[k]} of ${limits[l]}`).join(', ')}; made ${r.pace.rate} times slower (${r.pace.least} to ${r.pace.most})${counts(D) ? '' : ', THE MACHINE TOO SLOW'}`);
    }
    const over = overIn(drives, limits), can = drives.some(counts), ok = can && !!over.length === wanted;
    if (!ok) bad++;
    console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${!can ? 'the machine was too slow to say' : over.length ? 'over: ' + over.map((k) => FIGURES[k]).join(', ') : 'inside'}\n`);
  }
  console.log(bad ? `${bad} of ${WAYS.length} not as they should be` : 'all as they should be');
  process.exit(bad ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
