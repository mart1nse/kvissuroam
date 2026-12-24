// The seaplane harbour from Blender (src/world/tln/lennusadamblend.js, against ?blender=0, the city of before). On a dev server, five minutes:
//   node tools/tln-harbour-test.mjs [port=5198]
// - the quay and its pier carry a car at the height its setts are drawn at, everywhere, and there is water right outside the wall;
// - what a ship, a buoy, a mast stops a car with stands inside what is drawn there: a car driven at each stops at it, not before it;
// - the ways through the square are open: along the quay, out on the pier and back, between the ships, round the hangar, over the playground;
// - a plain page has the square as it was.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const port = +arg('port', 5198), PLAN = JSON.parse(readFileSync(new URL('../src/world/tln/harbourplan.json', import.meta.url)));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: -6120, z: 1225, yaw: 0 }); return __game.world.loadAround(-6150, 1240, 330); });
  await p.waitForFunction((fin) => { const i = __game.lennusadam?.()?.info?.(); return i && i.built && (!fin || (i.done && i.solid)); }, !q.includes('blender=0'), { timeout: 240000 });
  await p.waitForTimeout(2500);
  return p;
};
// from a towards b at most v m/s: how far short of b the car's middle stays, and where
const go = (p, list) => p.evaluate((list) => {
  const g = __game, c = g.car, out = {};
  for (const [name, a, b, secs, v = 7] of list) {
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), yaw = Math.atan2(b[0] - a[0], -(b[1] - a[1]));
    g.place({ x: a[0], z: a[1], yaw }); g.sim(0.6, {});
    const from = c.y; let on = 0, slow = 0, high = c.y, low = c.y;
    for (let t = 0; t < secs * 60 && on < l; t++) {
      const off = ((c.x - a[0]) * (b[1] - a[1]) - (c.z - a[1]) * (b[0] - a[0])) / l, want = yaw + Math.max(-0.3, Math.min(0.3, off * 0.15)), d = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw));
      g.sim(1 / 60, { up: c.vx < v ? 0.8 : 0, down: c.vx > v + 1.5 ? 0.4 : 0, left: d < -0.02, right: d > 0.02 });
      on = ((c.x - a[0]) * (b[0] - a[0]) + (c.z - a[1]) * (b[1] - a[1])) / l; high = Math.max(high, c.y); low = Math.min(low, c.y);
      if (t > 90 && c.vx < 1 && ++slow > 150) break;
    }
    out[name] = { left: +(l - on).toFixed(1), from: +from.toFixed(2), y: +c.y.toFixed(2), high: +high.toFixed(2), low: +low.toFixed(2) };
  }
  return out;
}, list);
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
const flat = await p.evaluate((P) => {
  const w = __game.world, bad = [], edge = (x) => P.edge[1] + (x - P.edge[0]) * P.edge[2], west = (z) => P.west[0] + (z - P.west[1]) * P.west[2], east = (z) => P.east[0] + Math.max(0, z - P.east[1]) * P.east[2];
  let n = 0;
  const near = (x, z) => P.solids.some((s) => Math.hypot(x - s[0], z - s[1]) < Math.max(s[3], s[4]) + 1);
  const on = (x, z) => { if (near(x, z)) return; n++; const y = w.groundAt(x, z, 5, 5); if (Math.abs(y - P.top) > 0.04) bad.push([x, +z.toFixed(1), +y.toFixed(2)]); };
  const wet = (x, z) => { n++; const y = w.heightAt(x, z); if (y > 0.3) bad.push(['wet', x, +z.toFixed(1), +y.toFixed(2)]); };
  for (let x = -6284; x < -6058; x += 1.5) { for (let z = edge(x) + 0.1; z < 1208.4; z += 1.5) on(x, z); if (x > -6282) wet(x, edge(x) - 0.4); }
  for (let z = 1121; z < 1214; z += 1.5) { for (let x = west(z) + 0.1; x < east(z); x += 1.5) if (z < 1192 || x > -6056) if (z < 1209) on(x, z); if (z < 1190) wet(west(z) - 0.4, z); wet(east(z) + 0.4, z); }
  return { n, bad: bad.slice(0, 8), k: bad.length };
}, PLAN);
say(!flat.k, `${flat.n} places on the quay and beside it, ${flat.k} wrong ${JSON.stringify(flat.bad)}`);
const ways = [['quay', [-6278, 1194], [-6070, 1201], 40, 9], ['pier', [-6053.6, 1206], [-6053, 1122], 24, 7], ['pierBack', [-6048.2, 1122], [-6048.5, 1206], 24, 7], ['ring', [-6140, 1215], [-6140, 1262], 14, 7], ['ships', [-6268, 1233], [-6254, 1205], 14, 6], ['ships2', [-6196, 1240], [-6187.2, 1206], 14, 6], ['play', [-6150, 1279], [-6160.5, 1279.5], 10, 4], ['hangar', [-6151, 1262], [-6149, 1375], 30, 7], ['square', [-6160, 1206], [-6075, 1258], 20, 8]];
const [f, o] = await Promise.all([go(p, ways), go(q, ways)]);
for (const [k] of ways) say(f[k].left < 1, `${k}: ${JSON.stringify(f[k])} plain ${JSON.stringify(o[k])}`);
// driven at from 9 m off, along whichever of 16 ways has nothing else on it: the bumper is 2.2 m ahead of the car's middle, so it ends
// that far and up to 1.2 m more from the thing's side
const size = (s) => Math.max(s[3], s[4]), off = (s, a, c) => { const l = 9, t = Math.max(0, Math.min(l, (s[0] - c[0]) * a[0] + (s[1] - c[1]) * a[1])); return Math.hypot(s[0] - c[0] - a[0] * t, s[1] - c[1] - a[1] * t) - size(s); };
const hits = PLAN.solids.filter((s) => s[5] > 2.9 && s[2] === 0 && s[3] === s[4] && !(s[0] > -6064 && s[1] < 1200)).map((s, i) => {
  let best = null;
  for (let k = 0; k < 16; k++) {
    const w = (k * Math.PI) / 8, a = [Math.cos(w), Math.sin(w)]; if (s[0] + a[0] * 12 > -6046) continue;          // (not from the water)
    const c = [s[0] + a[0] * (s[3] + 1), s[1] + a[1] * (s[3] + 1)], free = Math.min(...PLAN.solids.filter((q) => q !== s).map((q) => off(q, a, c))); if (!best || free > best.free) best = { free, a };
  }
  const r = s[3] * Math.min(1 / Math.abs(best.a[0] || 1e-9), 1 / Math.abs(best.a[1] || 1e-9));
  return [`${i} at ${s[0]}, ${s[1]}`, [s[0] + best.a[0] * (r + 9), s[1] + best.a[1] * (r + 9)], [s[0], s[1]], 9, 4, [s[0], s[1], 0, r, r], best.free];
}).filter((x) => x[6] > 1.7);
const h = await go(p, hits.map((x) => x.slice(0, 5))), past = (x) => { const l = h[x[0]].left - x[5][4]; return !(l > 1.4 && l < 4.2); };
// (a flag pole of 24 cm: a car off its line by its own half width brushes past; driven at once more from a quarter round)
const again = hits.filter((x) => x[5][4] < 0.2 && past(x)).map((x) => [x[0], [x[2][0] + x[1][1] - x[2][1], x[2][1] - x[1][0] + x[2][0]], ...x.slice(2, 5)]);
if (again.length) Object.assign(h, await go(p, again));
const wrong = hits.filter(past).map((x) => `${x[0]}: ${h[x[0]].left} m off its middle, its half ${x[5][4]}`);
say(wrong.length === 0, `${hits.length} things driven at, ${wrong.length} not met where they stand ${wrong.slice(0, 6).join(' | ')}`);
const ships = await go(p, [['M414', [-6288, 1228], [-6282.5, 1215], 10, 4], ['105', [-6236, 1230], [-6243.5, 1216], 10, 4], ['P421', [-6200, 1207.5], [-6207, 1218.5], 10, 4], ['P401', [-6172, 1236], [-6178.6, 1222], 10, 4], ['trawler', [-6153, 1238], [-6160.5, 1226.8], 10, 4]]);
for (const [k, v] of Object.entries(ships)) say(v.left > 3 && v.left < 9 && v.high < 3.6, `${k}'s side stops a car: ${JSON.stringify(v)}`);
say(await q.evaluate(() => !__game.lennusadam().info().done), 'a plain page has the square as before');
say(!errors.length, `no errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all fine');
process.exit(bad ? 1 : 0);
