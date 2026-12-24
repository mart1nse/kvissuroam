// Vabaduse väljak from Blender (src/world/tln/vabaduseblend.js and the houses in remaster.json, against ?blender=0, the city of before). On a dev server, a minute:
//   node tools/tln-vabaduse-test.mjs [port=5198]
// - a car stands on every floor of the place at that floor's own height (vabaplan.json): the square, the terrace, both pits, the seats;
// - it drives up the granite stairs to the Victory Column, up the hill's stairs beside it and down the seats of the amphitheatre;
// - the column, the pits' walls, the bastion, the church and the City Government stop it; the open square does not;
// - a plain page has the place as it was.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(readFileSync(new URL('../src/world/tln/vabaplan.json', import.meta.url)));
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: -5768, z: 3327, yaw: 0 }); return __game.world.loadAround(-5790, 3330, 250); });
  await p.waitForFunction((fin) => !fin || (__game.vabaduse?.()?.info().there && __game.remaster().info().find((a) => a.name === 'vabafronts').done), !q.includes('blender=0'), { timeout: 240000 });
  await p.waitForTimeout(1500);
  return p;
};
const drives = (p) => p.evaluate((P) => {
  const g = __game, A = [0.9545, 0.298], C = [-5832.6, 3301.4], M = (s, t) => [C[0] + A[0] * s - A[1] * t, C[1] + A[1] * s + A[0] * t];
  // from one spot towards another, at most `v` m/s: where the car ends and how far short of it
  const go = (a, b, secs, v = 7) => {
    const [x, z] = a, [tx, tz] = b, l = Math.hypot(tx - x, tz - z), c = g.car;
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) }); g.sim(0.8, {});
    const from = c.y; let high = c.y, low = c.y, on = 0;
    for (let i = 0; i < secs * 60 && on < l; i++) { g.sim(1 / 60, { up: c.vx < v ? 0.8 : 0 }); high = Math.max(high, c.y); low = Math.min(low, c.y); on = ((c.x - x) * (tx - x) + (c.z - z) * (tz - z)) / l; }
    return { from: +from.toFixed(2), y: +c.y.toFixed(2), high: +high.toFixed(2), low: +low.toFixed(2), left: +(l - on).toFixed(1), at: [+c.x.toFixed(1), +c.z.toFixed(1)] };
  };
  // the car let down on each floor's middle: where it stands against the floor's own height there
  const inside = (p, x, z) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > z) !== (p[j][1] > z) && x < ((p[j][0] - p[i][0]) * (z - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
  const floors = [];
  P.reg.forEach((r, k) => {
    const xs = r.p.map((q) => q[0]), zs = r.p.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs);
    for (let i = 1; i < 6; i++) for (let j = 1; j < 6; j++) {
      const x = x0 + ((x1 - x0) * i) / 6, z = z0 + ((z1 - z0) * j) / 6;
      if (!inside(r.p, x, z) || P.reg.slice(0, k).some((q) => inside(q.p, x, z))) continue;
      let y = r.y; if (r.t) { const q = (x - r.o[0]) * r.d[0] + (z - r.o[1]) * r.d[1], t = r.t; y = t[t.length - 1][1]; for (let m = 1; m < t.length; m++) if (q <= t[m][0]) { y = q <= t[0][0] ? t[0][1] : t[m - 1][1] + ((t[m][1] - t[m - 1][1]) * (q - t[m - 1][0])) / (t[m][0] - t[m - 1][0]); break; } }
      floors.push([k, +x.toFixed(1), +z.toFixed(1), y === undefined || y === null ? null : +(g.world.heightAt(x, z) - y).toFixed(3)]);
    }
  });
  const stood = [['the square', -5768, 3327, 17.4], ['the terrace', ...M(8, -1), 21.4], ['the pit by the hill', -5809.5, 3294, 14.42], ['the pit by the wall', -5814, 3321, 14.75], ['the amphitheatre', -5770, 3384, 13.52]].map(([n, x, z, y]) => { g.place({ x, z, yaw: 0.3 }); g.sim(1.2, {}); return [n, +(g.car.y - y).toFixed(2), +Math.hypot(g.car.x - x, g.car.z - z).toFixed(2)]; });
  return {
    floors, stood,
    stairs: go(M(38, -1), M(9, -1), 9), down: go(M(9, -1), M(38, -1), 9), hill: go([-5798, 3282.6], [-5836, 3284.7], 14),
    seats: go([-5757, 3340], [-5757, 3386], 12, 6), up: go([-5757, 3385], [-5757, 3341], 12, 6),
    column: go(M(9, -0.8), M(-6, -0.8), 6), pit: go(M(8, 16), M(22, 16), 6), low: go([-5811, 3320], [-5822, 3337], 6), bastion: go([-5872, 3376], [-5884, 3357], 6),
    church: go([-5740, 3324.6], [-5716, 3329.7], 6), town: go([-5768, 3292], [-5768, 3265], 6), art: go([-5736, 3290], [-5736, 3265], 6),
    across: [go([-5800, 3308], [-5750, 3308], 10, 9), go([-5764, 3290], [-5764, 3345], 10, 9), go([-5798, 3294], [-5756, 3340], 12, 9)],
  };
}, P);
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
say(await q.evaluate(() => !__game.vabaduse?.()), 'a plain page has the place as before');
const r = await drives(p);
const off = r.floors.filter((f) => f[3] !== null && Math.abs(f[3]) > 0.03);
say(r.floors.length > 60 && !off.length, `${r.floors.length} places on ${P.reg.length} floors at their own heights${off.length ? ` off at ${JSON.stringify(off.slice(0, 10))}` : ''}`);
for (const [n, dy, d] of r.stood) say(Math.abs(dy) < 0.45 && d < 1, `a car stands on ${n} (${dy} m from its height, moved ${d} m)`);
say(r.stairs.left < 0.5 && r.stairs.y > 21, `up the granite stairs ${JSON.stringify(r.stairs)}`);
say(r.down.left < 0.5 && r.down.y < 18.5, `and down ${JSON.stringify(r.down)}`);
say(r.hill.left < 1 && r.hill.y > 23.5, `up the hill's stairs ${JSON.stringify(r.hill)}`);
say(r.seats.left < 1 && r.seats.y < 14.2, `down the seats ${JSON.stringify(r.seats)}`);
say(r.up.left < 1 && r.up.y > 16.8, `and up them ${JSON.stringify(r.up)}`);
for (const [k, n, m] of [['column', 'the column', 4], ['pit', "the pit's wall", 3], ['low', "the pit's far wall", 3], ['bastion', 'the bastion', 5], ['church', 'the church', 1.5], ['town', 'the City Government', 8], ['art', 'the Art Hall', 8]]) say(r[k].left > m, `stopped by ${n} ${JSON.stringify(r[k])}`);
for (const o of r.across) say(o.left < 0.5 && Math.abs(o.high - o.low) < 1.6, `across the square with nothing in the way ${JSON.stringify(o)}`);
say(!errors.length, `no page errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
