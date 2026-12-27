// The halls one drives into (src/world/tartu/halls.js) while a timed lap is counted: a car on the lap builds none of them, however near it passes,
// and a car that has left the lap and stands in a doorway has the hall round it (Martin, 27 Dec 2026, a picture from inside Tartu's town hall, all of it
// air: the halls waited for the lap to end, and a lap goes on for 300 m beside the track).
//   node tools/tartu/halls-lap-test.mjs [city=tartu|tallinn|...] [touch] [port=5198]      (dev server; one to three minutes a city, nothing drawn)
import { readFileSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), touch = args.includes('touch'), CITY = opt('city', 'tartu');
const MAP = { helsinki: 'hel', hameenlinna: 'hml', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', riga: 'riga' }[CITY];
const DIR = new URL(MAP ? `../../src/world/${MAP}/halls/` : '../../src/world/tartu/', import.meta.url);
const NAMES = MAP ? readdirSync(DIR).filter((f) => f.endsWith('.json')) : [...readFileSync(new URL('malls.js', DIR), 'utf8').matchAll(/from '\.\/(\w+plan\.json)'/g)].map((m) => m[1]);
const PLANS = NAMES.map((n) => JSON.parse(readFileSync(new URL(n, DIR))));
// 3 m inside a hall's first door, on the map; the middle of its first floor where another recipe has the doors
const middle = (f) => ({ a: [0, 1].map((k) => f.p.reduce((s, q) => s + q[k], 0) / f.p.length), d: [0, 0], n: [0, 0], w: 0, y: typeof f.y === 'number' ? f.y : null });
const within = (p) => { const d = p.doors[0] || middle(p.floors[0]), C = Math.cos(p.yaw), S = Math.sin(p.yaw), u = d.a[0] + (d.d[0] * d.w) / 2 - d.n[0] * 3, v = d.a[1] + (d.d[1] * d.w) / 2 - d.n[1] * 3; return [p.o[0] + u * C + v * S, p.o[1] - u * S + v * C, d.y]; };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(touch ? { viewport: { width: 422, height: 195 }, hasTouch: true, isMobile: true } : { viewport: { width: 320, height: 180 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage(); let wrong = 0;
const say = (ok, ...w) => { if (!ok) wrong++; console.log(ok ? 'ok   ' : 'WRONG', ...w); };
p.on('pageerror', (e) => say(false, 'the page:', e.message));
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&city=${CITY}${CITY === 'riga' ? '&riga=1' : ''}&xmas=0&gfx=low`, { timeout: 150000 });
await p.waitForFunction(() => window.__game?.world && __game.car && __game.race && __game.halls?.(), null, { timeout: 150000 });
await p.waitForTimeout(1000);
// (the lap is said to run whatever the car does: a car put somewhere ends a real one)
await p.evaluate(() => { __game.renderer.render = () => {}; Object.defineProperty(__game.race(), 'running', { get: () => true }); });
const built = async ([x, z, y]) => {
  await p.evaluate(async ([x, z, y]) => { const c = __game.car; await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); if (y != null && c.y < y - 1) { c.airborne = true; c.airTime = 0.1; c.hy = c.y = y + 0.4; } }, [x, z, y]);
  for (let k = 0, calm = 0; k < 80 && calm < 3; k++) { await p.waitForTimeout(300); calm = (await p.evaluate(() => __game.world.pending() === 0 && !__game.jobs.pending)) ? calm + 1 : 0; }
  return p.evaluate(() => __game.halls().filter((h) => h.halls && h.n).map((h) => h.name));
};
const LAP = await p.evaluate(() => __game.race().track.P.map((q) => [q[0], q[1]]));
const near = PLANS.map((q) => { const at = LAP.reduce((m, l) => (Math.hypot(l[0] - q.c[0], l[1] - q.c[1]) < Math.hypot(m[0] - q.c[0], m[1] - q.c[1]) ? l : m)); return { q, at, d: Math.round(Math.hypot(at[0] - q.c[0], at[1] - q.c[1]) - q.r) }; }).filter((n) => n.d < 230);
// (what the page had built round the start before its lap began is no lap's work)
const BEFORE = new Set(near.length ? await built(LAP[await p.evaluate(() => __game.race().track.spawnI)]) : []);
for (const { q, at, d } of near) { const l = (await built(at)).filter((n) => !BEFORE.has(n)); say(!l.length, `on the lap, ${d} m from ${q.name}:`, l.length ? `built ${l}` : 'nothing built'); }
for (const q of PLANS) { const l = await built(within(q)); say(l.includes(q.name), `inside ${q.name}, the lap still counted:`, l.includes(q.name) ? 'the hall is there' : 'NO HALL'); }
await b.close();
console.log(wrong ? `${wrong} wrong` : 'all right');
process.exit(wrong ? 1 : 0);
