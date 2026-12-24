// What an iPhone 13 holds on a timed lap of a race track: Tallinn's Pirita-Kose lap, Pärnu's Audru circuit and Tartu's
// Toomemägi lap (10 Dec 2026: the same iPhone reloading there).
//   node tools/phone-lap-memory.cjs [track=kose|audru|toome|rapla|ahvenisto|thunder|bikernieki|both|all|<a route of tools/freeze-routes.cjs, its city in q=>] [laps=1] [port=5198] [q=extra&query] [json=out.json]
//
// Martin, 9 Dec 2026: his son's iPhone 13 "keeps refreshing/crashing when going on the racetrack", Pirita-Kose and Audru
// alike, "was able to drive a bit". A timed lap is what the other phone passes of tools/perf-budget.cjs do not drive:
// they hop the car round a lap with `place`, so no lap runs, and what the game keeps only while somebody laps (main.js
// piritaHold: every map square round the lap, and Audru's sharp ground) was never on their phone. That hold was about
// 100 MB more on an iPhone for as long as the laps went on (Pirita-Kose 703 MB against 610, Audru 665 against 560), and
// iPhones do not keep it since. Needs the dev server (npx vite --port 5198).
//
// The page is the perf check's phone (Chromium dressed as an iPhone 13, sideways; light mode, small pictures) and the
// count is the check's own (tools/perf-budget.cjs `tracker`): canvases + what is on the graphics card + the page's
// scripts' memory, MB. A fresh page, DRIVE, 15 s, then the car is moved along the lap from the last 250 m before the
// line (so the game times a lap from early on), as tools/pirita-audit.cjs moves it (no physics), drawing one frame in
// four to keep the run short. Read after each lap (after a garbage collection), and the most it held on the way (every
// quarter of a second, garbage included: a phone's browser counts that too until it is collected).
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'perf-budget.cjs'), 'utf8');
const tracker = eval(`(${src.slice(src.indexOf('const tracker = ') + 16, src.indexOf('\n};', src.indexOf('const tracker = ')) + 2)})`);
const { HOOKS } = require('./pirita-audit.cjs');
const LINES = require('./freeze-routes.cjs');              // (a drive that is no lap: track=karlova "q=city=tartu")
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };

// one track on a fresh page: { track, laps: [{ total, canvas, gl, heap, running }], most, glPeak, errors }
async function lapMemory({ port = 5198, track = 'kose', laps = 1, extra = '', log = () => {} } = {}) {
  // (track=rapla: the kart track of the fourth city, behind ?rapla=1, 12 Dec 2026)
  const where = track === 'rapla' ? 'rapla=1&city=rapla' : track === 'audru' ? 'audru=1&city=parnu' : track === 'toome' ? 'city=tartu' : track === 'ahvenisto' ? 'fin=1&city=hameenlinna' : track === 'thunder' ? 'fin=1&city=helsinki' : track === 'bikernieki' ? 'riga=1&city=riga' : LINES[track] ? '' : 'tln=1&city=tallinn';
  // (metres a frame: Audru's bends are tight and its lap 3 km, Pirita-Kose's 6.7 km, Toomemägi's through Tartu's centre 2.4)
  const step = track === 'rapla' ? 0.6 : track === 'audru' || track === 'toome' || track === 'ahvenisto' || track === 'thunder' || track === 'bikernieki' || LINES[track] ? 1.2 : 2;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
  const errors = [];
  try {
    const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
    await ctx.addInitScript(tracker);
    await ctx.addInitScript(HOOKS);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => errors.push(e.message));
    await p.goto(`http://localhost:${port}/?gfx=auto&${where}${extra ? '&' + extra : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.race?.()?.track, null, { timeout: 180000 });
    await p.waitForTimeout(8000);
    const read = () => p.evaluate(async () => {
      try { window.gc?.(); } catch {}
      await new Promise((r) => setTimeout(r, 300));
      const m = __perf();
      return { total: m.canvas + m.gl + m.heap, canvas: m.canvas, gl: m.gl, heap: m.heap };
    });
    const ROUTE = LINES[track] || await p.evaluate(() => __game.race().track.P.filter((_, i) => i % 4 === 0).map((q) => [q[0], q[1]]));
    const lead = []; if (LINES[track]) lead.push(ROUTE[0]); else for (let i = ROUTE.length - 1, d = 0; i > 0 && d < 250; i--) { lead.unshift(ROUTE[i]); d += Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]); }
    await p.evaluate(async (r) => {
      const R = __game.renderer, real = R.render.bind(R); let n = 0;
      R.render = (...a) => { if (n++ % 4 === 0) real(...a); };
      __game.startDriving();
      await __game.world.loadAround(r[0][0], r[0][1], 260); __game.place({ x: r[0][0], z: r[0][1], yaw: 0 });
    }, lead);
    await p.waitForTimeout(15000);
    const drive = await read();
    log(`${track}: DRIVE + 15 s ${drive.total} MB`);
    await p.evaluate(() => {
      __perfPeak(); window.__most = 0;
      setInterval(() => { const m = __perf(); __most = Math.max(__most, m.canvas + m.gl + m.heap); }, 250);
    });
    const loop = LINES[track] ? ROUTE : ROUTE.concat([ROUTE[0]]), out = [];
    for (let k = 0; k < laps; k++) {
      await p.evaluate(({ r, step }) => __drive(r, step), { r: k ? loop : lead.concat(loop), step });
      let n = 0, run = 0;
      while (!(await p.evaluate(() => __flyStat.done))) {
        n++; if (await p.evaluate(() => !!__game.race()?.running)) run++;
        await p.waitForTimeout(1000);
      }
      const r = { ...(await read()), running: +(run / Math.max(1, n)).toFixed(2) };
      log(`${track}: after lap ${k + 1} ${r.total} MB (canvases ${r.canvas}, card ${r.gl}, scripts ${r.heap}; timed lap running ${Math.round(r.running * 100)}% of it)`);
      out.push(r);
    }
    const most = await p.evaluate(() => __most), glPeak = (await p.evaluate(() => __perf())).glPeak;
    log(`${track}: the most on the way ${most} MB, card peak ${glPeak}`);
    return { track, drive, laps: out, most, glPeak, errors };
  } finally { await browser.close(); }
}

module.exports = { lapMemory };

if (require.main === module) {
  (async () => {
    const which = arg('track', 'both'), laps = +arg('laps', 1), port = arg('port', 5198), extra = arg('q', '');
    const out = [];
    for (const track of which === 'both' ? ['kose', 'audru'] : which === 'all' ? ['kose', 'audru', 'toome'] : [which]) out.push(await lapMemory({ port, track, laps, extra, log: console.log }));
    for (const r of out) if (r.errors.length) console.log(`${r.track}: page errors ${r.errors.length}: ${r.errors.slice(0, 2).join(' | ')}`);
    const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(out, null, 1));
  })().catch((e) => { console.error(e); process.exit(1); });
}
