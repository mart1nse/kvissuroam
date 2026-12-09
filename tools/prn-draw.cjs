// What a frame draws in Pärnu (?audru=1&city=parnu): pieces (draw calls) and triangles at views round the Audru lap,
// the rallycross and along the town's routes, at the lowest graphics level and at a desktop's top level.
//   node tools/prn-draw.cjs [port=5198] [level=lowest|top|both] [where=tracks|town|both] [every=450] [json=out.json]
//
// Martin, 9 Dec 2026: "do some extensive perf, stutter and memory tests on the pärnu tracks and the city". Needs the dev
// server. No frame rate can be measured without a graphics card, but these two counts are what an old laptop's chip
// (lowest: light mode + extra low + GRAPHICS LOW) and a fast screen on HIGH pay for in every frame, as the perf check
// counts them at Tartu's Riia and Turu junction (386 pieces, 634 thousand triangles; limits 460 / 760), along the Raadi
// stage (lowest limits 150 / 440, top 800 / 3200) and in the Pirita woods (top 400 / 2100).
// The views: every `every` metres along each line, facing along it, settled (nothing more building or coming in).
const { chromium } = require('playwright');
const fs = require('fs');
const ROUTES = require('./freeze-routes.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const TOWN = ['prntown', 'prnsouth', 'prnold', 'prntammsaare', 'prnriia', 'prnpapiniidu', 'prnhaigla', 'prnharbour', 'prnmole'];

function viewsOf(R, every) {
  const out = []; let d = every;   // (the first view at the line's start)
  for (let i = 1; i < R.length; i++) {
    const [x0, z0] = R[i - 1], [x1, z1] = R[i], len = Math.hypot(x1 - x0, z1 - z0);
    if (len < 1) continue;
    for (; d >= every && len > 0; d -= every) out.push([x0, z0, Math.atan2(x1 - x0, -(z1 - z0))]);
    d += len;
  }
  return out;
}

async function draw({ port = 5198, level = 'lowest', where = 'both', every = 450, log = console.log } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const rows = [];
  try {
    const ctx = await b.newContext({ viewport: { width: 683, height: 350 } });
    await ctx.addInitScript((g) => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', g); }, level === 'top' ? 'high' : 'low');
    const q = await ctx.newPage();
    const errs = []; q.on('pageerror', (e) => errs.push(e.message));
    await q.goto(`http://localhost:${port}/?audru=1&city=parnu${level === 'top' ? '' : '&lite&xlow'}`, { timeout: 180000 });
    await q.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    await q.evaluate(() => __game.startDriving());
    await q.waitForTimeout(6000);
    const settle = async () => {
      let same = 0, last = '';
      for (let k = 0; k < 30 && same < 3; k++) {
        await q.waitForTimeout(2000);
        const st = await q.evaluate(() => [__game.jobs.pending, __game.renderer.info.render.calls, __game.renderer.info.memory.geometries].join('|'));
        same = st === last ? same + 1 : 0; last = st;
      }
      return q.evaluate(() => { const i = __game.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: __game.gfx.level, far: Math.round(__game.camera.far) }; });
    };
    const lines = [];
    if (where !== 'town') {
      lines.push(['audru lap', await q.evaluate(() => __game.race().track.P.filter((_, i) => i % 4 === 0).map((p) => [p[0], p[1]])), Math.min(every, 300)]);
      lines.push(['rallycross', ROUTES.prnrx, Math.min(every, 200)]);
    }
    if (where !== 'tracks') for (const n of TOWN) lines.push([n, ROUTES[n], every]);
    for (const [name, R, ev] of lines) {
      for (const [x, z, yaw] of viewsOf(R, ev)) {
        await q.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        const r = await settle();
        rows.push({ line: name, at: [Math.round(x), Math.round(z)], ...r });
        log(`${level.padEnd(6)} ${name.padEnd(13)} (${String(Math.round(x)).padStart(5)}, ${String(Math.round(z)).padStart(5)})  ${String(r.calls).padStart(5)} pieces  ${String(r.ktris).padStart(5)} thousand triangles   (level ${r.level}, view ${r.far} m)`);
      }
    }
    if (errs.length) log(`page errors ${errs.length}: ${errs.slice(0, 3).join(' | ')}`);
  } finally { await b.close(); }
  return rows;
}

if (require.main === module) (async () => {
  const which = arg('level', 'both'), out = {};
  for (const level of which === 'both' ? ['lowest', 'top'] : [which]) {
    const rows = out[level] = await draw({ port: arg('port', 5198), level, where: arg('where', 'both'), every: +arg('every', 450) });
    const by = new Map(); for (const r of rows) { const o = by.get(r.line) || { calls: 0, ktris: 0, n: 0 }; if (r.calls > o.calls) { o.calls = r.calls; o.at = r.at; } if (r.ktris > o.ktris) { o.ktris = r.ktris; o.tat = r.at; } o.n++; by.set(r.line, o); }
    console.log(`\n${level}: the heaviest view of each line`);
    for (const [k, o] of by) console.log(`  ${k.padEnd(13)} ${o.n} views: most pieces ${o.calls} at (${o.at}), most triangles ${o.ktris} thousand at (${o.tat})`);
    console.log('');
  }
  const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(out, null, 1));
})().catch((e) => { console.error(e); process.exit(1); });

module.exports = { draw };
