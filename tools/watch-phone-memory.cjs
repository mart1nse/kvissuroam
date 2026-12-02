// What a phone holds while watching another player (Martin 2 Dec 2026: "the player's own world is loaded and then
// watching loads even more and it might go over our limit and the older iphones might start restarting").
// An iPhone 13-like page stands in the centre (the heaviest part of the map), a desktop player drives at Raadi, 3 km
// off. Read with the perf check's counter (canvases + graphics card + JS heap, MB): standing in the centre, watching
// (settled, and the card's peak on the way), back in the own car; then the same spot reached by a map jump, for
// comparison. `keep` runs it as before this change (?watchkeep=1: the own surroundings stay loaded while watching).
// Needs the built game and its server: npm run build; npx wrangler dev --port 8787. Usage: node tools/watch-phone-memory.cjs [keep]
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'perf-budget.cjs'), 'utf8');
const tracker = eval(`(${src.slice(src.indexOf('const tracker = ') + 16, src.indexOf('\n};', src.indexOf('const tracker = ')) + 2)})`);
const keep = process.argv.includes('keep');
(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
  await ctx.addInitScript(tracker);
  await ctx.addInitScript(() => localStorage.setItem('kvissuroam.name', 'Phone'));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  const dctx = await browser.newContext({ viewport: { width: 960, height: 540 } });
  await dctx.addInitScript(() => localStorage.setItem('kvissuroam.name', 'Bee'));
  const d = await dctx.newPage();
  const up = async (pg, q) => {
    await pg.goto(`http://localhost:8787/?${q}`, { timeout: 180000 });
    await pg.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
    await pg.evaluate(() => __game.startDriving());
    await pg.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  };
  await Promise.all([up(p, `gfx=auto${keep ? '&watchkeep=1' : ''}`), up(d, 'q=low&trees=old')]);
  await d.evaluate(() => { const r = __game.renderer; r.render = () => {}; __game.dropAt(2660, 470); });
  const take = async () => { await p.evaluate(() => window.gc && gc()); const f = await p.evaluate(() => __perf()); return { ...f, total: f.canvas + f.gl + f.heap }; };
  const row = (what, f) => console.log(`${what.padEnd(34)} total ${String(f.total).padStart(4)} MB   canvases ${String(f.canvas).padStart(3)}  card ${String(f.gl).padStart(3)} (peak ${String(f.glPeak).padStart(3)})  heap ${String(f.heap).padStart(3)}`);
  const settle = () => p.waitForFunction(() => !document.querySelector('#getready').classList.contains('show') && __game.world.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  await p.evaluate(() => __game.dropAt(1558, 3168));          // the centre
  await p.waitForTimeout(3000); await settle(); await p.waitForTimeout(20000);
  console.log(keep ? 'AS BEFORE (own surroundings kept while watching)' : 'ONE PLACE AT A TIME (this change)');
  row('own car in the centre', await take());
  await p.evaluate(() => __perfPeak());
  await p.evaluate(() => { const w = __game.watch(); const o = __game.mp().players().find((q) => q.id); w.start(o.id); });
  await p.waitForFunction(() => __game.watch().view, null, { timeout: 240000 });
  await p.waitForTimeout(25000);
  row('watching at Raadi, 3 km away', await take());
  console.log(`   own surroundings still loaded: ${await p.evaluate(() => __game.world.ready(__game.car.x, __game.car.z))}`);
  await p.evaluate(() => { __perfPeak(); __game.watch().stop(); });
  await p.waitForTimeout(2000); await settle(); await p.waitForTimeout(20000);
  row('back in the own car', await take());
  await p.evaluate(() => { __perfPeak(); __game.dropAt(2660, 470); });
  await p.waitForTimeout(3000); await settle(); await p.waitForTimeout(22000);
  row('for comparison: a map jump there', await take());
  await browser.close();
})();
