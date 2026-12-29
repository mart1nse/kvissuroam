// What a phone holds in Pärnu (?audru=1&city=parnu): at DRIVE on the Audru circuit, round its lap, round the rallycross,
// and through the town route by route.   node tools/prn-phone-memory.cjs [port=5198] [part=tracks|town|both|check|centre] [q=rich=1] [json=out.json] [city=hml|hel] [routes=helshore,helmalmi]
//
// Martin, 9 Dec 2026: "do some extensive perf, stutter and memory tests on the pärnu tracks and the city". Needs the dev
// server (npx vite --port 5198). The page is the perf check's phone (Chromium dressed as an iPhone 13, sideways; light
// mode, small pictures) and the count is the check's own (tools/perf-budget.cjs `tracker`): canvases + what is on the
// graphics card + the page's scripts' memory, MB. As there: a fresh page, DRIVE, 15 s, then hops (the map loaded round
// the spot, the car put there, 4 s for the places to build themselves and for what was left behind to rest).
//   tracks  DRIVE at the Audru start (and the peak in its first 5 s), hops of 150 m round the lap, then round the
//           rallycross course (the prnrx route)
//   town    a fresh page, then the town's routes of tools/freeze-routes.cjs one after another without a reload, about
//           18 km in hops of 120 m: the beach and Supeluse to the centre (prntown), south of the bridge, the old town,
//           Tammsaare pst, Riia mnt, Papiniidu, the hospital. Read after each: a phone that visits them all in one go.
//   check   what tools/perf-budget.cjs runs each night (Martin, 9 Dec 2026: "yes add"; about 6 minutes): the tracks as
//           above and then, on the same page, 2.1 km on through the centre south of the Kesklinna bridge (prnsouth: the
//           flag lawn, the library, Endla, Akadeemia; the town's heaviest stretch that day). Its readings are in
//           `read` (drive, lap, rx, centre: each the check's counts and `total`), `tracksGlPeak` and `driveSpike`.
// For comparison (tools/perf-budget.json, 9 Dec 2026): Tartu at DRIVE 820, through its centre 870 (the iPhone 13's
// limit as known), Tallinn's old town 760, the Pirita-Kose lap 630, card peaks 445 / 400 / 200.
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'perf-budget.cjs'), 'utf8');
const tracker = eval(`(${src.slice(src.indexOf('const tracker = ') + 16, src.indexOf('\n};', src.indexOf('const tracker = ')) + 2)})`);
const ROUTES = require('./freeze-routes.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
// (city=hml: Hämeenlinna's centre behind ?fin=1, its town route; 21 Dec 2026)
// (city=hel: Helsinki's centre and 18 km through the town, behind ?fin=1 too; city=riga Riga's, 26 km, behind ?riga=1; 24 Dec 2026)
const CITY_ARG = ['hml', 'hel', 'riga'].find((c) => process.argv.includes('city=' + c)) || '';
// (part=centre, 29 Dec 2026: what the nightly check runs of those three, 2 to 3 minutes a city: DRIVE at the circuit, then the 2 km of the centre its town drive takes)
const CENTRE = { hml: 'hmltown', hel: 'helcity', riga: 'rigacity' };

// hops along a line of [x, z]: every `every` metres, facing along it
function hopsOf(R, every) {
  const out = [];
  for (let i = 1; i < R.length; i++) {
    const [x0, z0] = R[i - 1], [x1, z1] = R[i], d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / every);
    for (let k = 1; k <= n; k++) out.push([x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, Math.atan2(x1 - x0, -(z1 - z0))]);
  }
  return out;
}

// (Hämeenlinna's routes have a point every 10 to 40 m, and each was a hop: 40 minutes; 22 Dec 2026)
function thin(R, every) {
  const out = [R[0]];
  for (const q of R) if (Math.hypot(q[0] - out[out.length - 1][0], q[1] - out[out.length - 1][1]) >= every * 0.9) out.push(q);
  return out;
}

// (extra: more of the address, e.g. rich=1 for the Audru circuit's trial of the richer look, 14 Dec 2026)
async function measure({ port = 5198, part = 'both', extra = '', log = console.log, city = CITY_ARG } = {}) {
  const HML = city === 'hml', HEL = city === 'hel', RIGA = city === 'riga';
  const PLACE = RIGA ? 'Bikernieki' : HEL ? 'Thunder' : HML ? 'Ahvenisto' : 'Audru';
  const TOWN = arg('routes') ? arg('routes').split(',') : RIGA ? ['rigacentre', 'rigatown'] : HEL ? ['helcentre', 'heltown'] : HML ? ['hmltown', 'hmlwide'] : ['prntown', 'prnsouth', 'prnold', 'prntammsaare', 'prnriia', 'prnpapiniidu', 'prnhaigla'];
  const url = `http://localhost:${port}/?gfx=auto&${RIGA ? 'riga=1&city=riga' : HEL ? 'fin=1&city=helsinki' : HML ? 'fin=1&city=hameenlinna' : 'audru=1&city=parnu'}${extra ? '&' + extra : ''}`;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
  const out = { when: new Date().toISOString(), errors: [], rows: [], read: {} };
  const row = (what, f, extra = '', key = '') => {
    const total = f.canvas + f.gl + f.heap; out.rows.push({ what, total, ...f });
    if (key) out.read[key] = { ...f, total };
    log(`${what.padEnd(46)} total ${String(total).padStart(4)} MB   canvases ${String(f.canvas).padStart(3)}  card ${String(f.gl).padStart(3)} (pictures ${String(f.tex).padStart(3)}, models ${String(f.buf).padStart(3)}; peak ${String(f.glPeak).padStart(3)})  scripts ${String(f.heap).padStart(3)}${extra}`);
  };
  const fresh = async (tag) => {
    const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
    await ctx.addInitScript(tracker);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => out.errors.push(`${tag}: ${e.message}`));
    await p.goto(url, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.race?.()?.track, null, { timeout: 180000 });
    await p.waitForTimeout(8000);
    const take = async () => { await p.evaluate(() => window.gc && gc()); return p.evaluate(() => __perf()); };
    const hop = async (hops) => {
      let worst = 0;
      for (const h of hops) {
        await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, h);
        await p.waitForTimeout(4000);
        // (the most held at any hop, garbage and all: what the phone must have room for on the way)
        const f = await p.evaluate(() => __perf()); worst = Math.max(worst, f.canvas + f.gl + f.heap);
      }
      return worst;
    };
    return { ctx, p, take, hop };
  };
  try {
    if (part !== 'town') {
      const { ctx, p, take, hop } = await fresh('tracks');
      row(`menu (${PLACE})`, await take());
      // the first 5 s after DRIVE, every 50 ms without collecting garbage (the iPhone 13 of 20 Nov reloaded 1-2 s after DRIVE)
      await p.evaluate(() => {
        __perfPeak(); window.__spike = 0;
        const id = setInterval(() => { const f = __perf(); __spike = Math.max(__spike, f.canvas + f.glPeak + f.heap); }, 50);
        setTimeout(() => clearInterval(id), 5000);
        __game.startDriving();
      });
      await p.waitForTimeout(15000);
      out.driveSpike = await p.evaluate(() => __spike);
      row(`DRIVE at the ${PLACE} start`, await take(), `   (peak in the first 5 s ${out.driveSpike})`, 'drive');
      out.canvasesAtDrive = await p.evaluate(() => __perfCanvases());
      if (part !== 'centre') {
      const lap = await p.evaluate(() => {
        const P = __game.race().track.P, o = [];
        for (let i = 0, d = 0; i < P.length - 3; i++) {
          if (i) d += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
          if (d >= 150) { d = 0; o.push([P[i][0], P[i][1], Math.atan2(P[i + 3][0] - P[i][0], -(P[i + 3][1] - P[i][1]))]); }
        }
        return o;
      });
      await p.evaluate(() => __perfPeak());
      let worst = await hop(lap);
      row(`round the ${PLACE} lap (${lap.length} hops)`, await take(), `   (most at a hop ${worst})`, 'lap');
      if (PLACE === 'Audru') {
      await p.evaluate(() => __perfPeak());
      const rx = hopsOf(ROUTES.prnrx.filter((_, i) => i % 6 === 0), 150);
      worst = await hop(rx);
      row(`round the rallycross (${rx.length} hops)`, await take(), `   (most at a hop ${worst})`, 'rx');
      }   // (Hämeenlinna has no rallycross)
      out.tracksGlPeak = Math.max(out.read.lap.glPeak, out.read.rx?.glPeak || 0);
      out.canvasesTracks = await p.evaluate(() => __perfCanvases());
      }
      if (part === 'check' || part === 'centre') {
        const hops = part === 'centre' ? hopsOf(thin(ROUTES[CENTRE[city]], 120), 120) : hopsOf(ROUTES.prnsouth, 120);
        await p.evaluate(() => __perfPeak());
        worst = await hop(hops);
        row(`then ${part === 'centre' ? 'the city centre' : 'the centre south of the bridge'} (${hops.length} hops)`, await take(), `   (most at a hop ${worst})`, 'centre');
        out.canvasesCentre = await p.evaluate(() => __perfCanvases());
      }
      await ctx.close();
    }
    if (part !== 'tracks' && part !== 'check' && part !== 'centre') {
      const { ctx, p, take, hop } = await fresh('town');
      await p.evaluate(() => __game.startDriving());
      await p.waitForTimeout(15000);
      row('DRIVE (before the town)', await take());
      for (const name of TOWN) {
        const hops = hopsOf(PLACE !== 'Audru' ? thin(ROUTES[name], 120) : ROUTES[name], 120);
        await p.evaluate(() => __perfPeak());
        const worst = await hop(hops);
        row(`then ${name} (${hops.length} hops)`, await take(), `   (most at a hop ${worst})`);
        out['canvases_' + name] = await p.evaluate(() => __perfCanvases());
      }
      // and what is still held 25 s after a jump back to the circuit
      await p.evaluate(async () => { const s = __game.race().track.P[0]; await __game.world.loadAround(s[0], s[1], 260); __game.place({ x: s[0], z: s[1], yaw: 0 }); });
      await p.waitForTimeout(25000);
      row(`back at ${PLACE} 25 s later`, await take());
      out.canvasesTown = await p.evaluate(() => __perfCanvases());
      await ctx.close();
    }
  } finally { await browser.close(); }
  return out;
}

if (require.main === module) (async () => {
  const out = await measure({ port: arg('port', 5198), part: arg('part', 'both'), extra: arg('q', '') });
  if (out.errors.length) console.log(`page errors ${out.errors.length}: ${out.errors.slice(0, 4).join(' | ')}`);
  for (const k of Object.keys(out).filter((k) => k.startsWith('canvases'))) console.log(`\nbiggest canvas makers (${k}):\n` + out[k].join('\n'));
  const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(out, null, 1));
})().catch((e) => { console.error(e); process.exit(1); });

module.exports = { measure };
