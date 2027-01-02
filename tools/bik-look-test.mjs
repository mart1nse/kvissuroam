// Biķernieki's own look inside Riga's (src/world/riga/biklook.js, src/placelook.js), on the real page:
//   node tools/bik-look-test.mjs [port=5198] [only=computer|phone|rain]        (dev server; a minute a part)
// Held: his line whole on the circuit, the rallycross and the speedway; the city's own values past it; between them an even way over with
// no jump (under STAR SILK, which it was made for and which opens the page; `rain`: under AFTER RAIN that sky's own values stay); a theme or a value set by hand goes before it, and RESET's `again` brings it back.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const LINE = /const LINE = '([^']+)'/.exec(readFileSync(new URL('../src/world/riga/biklook.js', import.meta.url), 'utf8'))[1].split(',').map((s) => s.split(':')).map(([k, v]) => [k, +v]);
const mid = (f) => JSON.parse(readFileSync(new URL(`../src/race/${f}.json`, import.meta.url))).pts;
const KEEPS = /const RAIN_KEEPS = new Set\(\[([^\]]+)/.exec(readFileSync(new URL('../src/world/riga/biklook.js', import.meta.url), 'utf8'))[1].split(',').map((k) => k.trim().replace(/'/g, ''));
let bad = 0;
const ok = (c, say) => { console.log(c ? '  ok  ' : '  BAD ', say); if (!c) bad++; };
if (arg('only', 'rain') === 'rain') {
  console.log('rain');
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 400, height: 225 } });
  p.on('pageerror', (e) => ok(false, 'page error: ' + e.message));
  await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga&sky=after+rain`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.world && __game.car && __game.placeLook?.share === 1, null, { timeout: 120000 });
  const r = await p.evaluate((n) => { const g = () => Object.fromEntries(n.map((k) => [k, __game.lookGet(k)])), here = g(), L = __game.placeLook; L.off(); L.frame(-3000, 0); return { here, city: g() }; }, LINE.map(([k]) => k));
  const off = LINE.filter(([k, v]) => typeof r.here[k] === 'number' && Math.abs(r.here[k] - (KEEPS.includes(k) ? r.city[k] : v)) > 1e-3).map(([k, v]) => `${k} ${r.here[k]} (city ${r.city[k]}, line ${v})`);
  ok(!off.length, `at the circuit his line, but for what is the sky's own ${off.join(', ')}`);
  await b.close();
}
for (const part of ['computer', 'phone']) {
  if (arg('only', part) !== part) continue;
  const phone = part === 'phone', keeps = phone ? ['rroad', 'topsky', 'cdapple'] : [];
  console.log(part);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 400, height: 225 } });
  p.on('pageerror', (e) => ok(false, 'page error: ' + e.message));
  await p.goto(`http://127.0.0.1:${arg('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga&tune=1`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.world && __game.car && __game.placeLook?.share === 1, null, { timeout: 120000 });
  const names = LINE.map(([k]) => k), all = () => p.evaluate((n) => Object.fromEntries(n.map((k) => [k, __game.lookGet(k)])), names);
  // (the look alone is asked at a place: the car and its map stay)
  const at = (x, z) => p.evaluate(([x, z]) => { __game.placeLook.frame(x, z); return __game.placeLook.share; }, [x, z]);
  const same = (o, skip = []) => LINE.filter(([k, v]) => typeof o[k] === 'number' && !skip.includes(k) && Math.abs(o[k] - v) > 1e-3).map(([k, v]) => `${k} ${o[k]} for ${v}`);
  const spawn = await all();
  ok(!same(spawn, keeps).length, `his line where the car starts, at the circuit ${same(spawn, keeps).join(', ')}`);
  if (phone) ok(spawn.rroad === 1.8 && spawn.topsky === 1.8 && spawn.cdapple === 1, "a phone's own car mirror kept");
  // every step in one go of the page, so that no frame of its own comes between
  const r = await p.evaluate(([names, tracks]) => {
    const L = __game.placeLook, g = () => Object.fromEntries(names.map((k) => [k, __game.lookGet(k)])), on = {};
    for (const [n, pts] of tracks) on[n] = Math.min(...pts.map(([x, z]) => { L.frame(x, z); return L.share; }));
    const [x, z] = tracks[0][1].reduce((a, c) => (c[0] > a[0] ? c : a)), way = [];      // (the circuit's most easterly point, and out from it)
    for (let d = 0; d <= 700; d += 2) { L.frame(x + d, z); way.push([d, L.share, __game.lookGet('haze1'), __game.lookGet('srays')]); }
    const city = g(); L.frame(x, z); const back = g(); L.frame(x + 5000, z); const city2 = g(); L.frame(x, z);
    return { on, way, city, back, city2 };
  }, [names, [['circuit', mid('bikernieki')], ['rallycross', mid('bikrx')], ['speedway', mid('speedway')]]]);
  ok(Object.values(r.on).every((v) => v === 1), `whole on all three tracks ${JSON.stringify(r.on)}`);
  ok(r.way.filter(([d]) => d <= 290).every((w) => w[1] === 1) && r.way.filter(([d]) => d >= 602).every((w) => w[1] === 0), 'whole to 300 m, none from 600 m');
  ok(r.way.every((w, i) => !i || Math.abs(w[2] - r.way[i - 1][2]) < 4), 'the haze goes over by under 4 m in 2 m of way');
  ok(r.city.haze1 === (await p.evaluate(() => __game.placeLook.base('haze1'))) && Math.abs(r.city.haze1 - 360) < 1 && Math.abs(r.city.haze0 - 220) < 1 && r.city.fdark === 0.55, `the city's own values past it (haze ${r.city.haze0} to ${r.city.haze1}, ${r.city.haze2})`);
  ok(JSON.stringify(r.city) === JSON.stringify(r.city2) && JSON.stringify(r.back) === JSON.stringify(spawn), 'there and back again to the last figure');
  // (No program is made by it: a page crossing over and back five times and one standing still had the same 155, 29 Dec 2026. Not held here: the
  // place goes on bringing in its own things, each with its program, for a minute after the road opens.)
  const pts = mid('bikernieki'), X = Math.max(...pts.map((q) => q[0])), Z = pts.find((q) => q[0] === X)[1];
  // by hand, and a theme
  await p.evaluate(() => { __game.placeLook.free('srays'); __game.lookPut('srays', 0.7); });
  await at(X + 450, Z); await at(X, Z);
  ok((await all()).srays === 0.7, 'a value set by hand stays');
  await p.evaluate(() => { __game.placeLook.again(); });
  await at(X, Z);
  ok(Math.abs((await all()).haze1 - 530) < 1, 'and all of it is back after RESET');
  const theme = await p.evaluate(() => { const S = __game.newSky; S.put('sky', S.names.indexOf('NEBULA')); return __game.lookGet('haze1'); });
  ok(Math.abs(theme - 360) < 1, 'another theme begins from the city\'s own values');
  await b.close();
}
console.log(bad ? `${bad} BAD` : 'all as it should be');
process.exit(bad ? 1 : 0);
