// Helsinki's landmarks as a car meets them (src/world/hel/plan.json; vite dev server, a minute):
//   node tools/hel/marks-test.mjs [port=5198] [only=<part of a name>]
// A line of DRIVES: a car set down at (x, z) and driven straight at (tx, tz). `y`: it gets there and stands at that height; `stop`: it is stopped within that many
// metres of the way; `over`: it gets there, whatever the height. A new landmark gets a line for each way up, wall and doorway that matters.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
export const DRIVES = [
  ['the great steps to the Cathedral\'s terrace', 366, 9932, 366, 9884, { y: 18.65 }],
  ['the Cathedral\'s south porch stops it', 366, 9932, 366, 9850, { stop: 70 }],
  ['the great steps near their west end', 352, 9932, 352, 9896, { over: 1 }],
  ['the terrace\'s wall beside the steps stops it', 341, 9915, 341, 9890, { stop: 24 }],
  ['the statue stops it', 378.6, 9975, 378.6, 9930, { stop: 25 }],
  ['the Government Palace\'s front stops it', 440, 9925, 475, 9925, { stop: 23 }],
  ['the University\'s steps', 315, 9950, 299.5, 9950, { y: 9.95 }],
  ['the merchants\' houses stop it', 420, 9990, 420, 10025, { stop: 18 }],
  ['the station\'s doors stop it', -214, 9822, -214, 9780, { stop: 30 }],
  ['the station\'s clock tower stops it', -142, 9762, -175, 9762, { stop: 25 }],
  ['between the rows of the station\'s glass roof', -219, 9540, -219, 9700, { over: 1 }],
  ['the station\'s east office steps', -140, 9685.3, -156.6, 9685.3, { over: 1 }],
  ['Uspenski\'s steps from the south', 782.5, 10106, 782.5, 10086, { over: 1 }],
  ['Uspenski\'s bell tower stops it', 790, 10112, 797, 10098, { stop: 14 }],
  ['Uspenski\'s west porch stops it', 783.5, 10091, 783.5, 10060, { stop: 20 }],
  ['past Uspenski\'s west porch', 779, 10091, 779, 10060, { over: 1 }],
  ['over the Market Square to the quay\'s edge', 540.5, 10142, 540.5, 10222, { y: 1.6 }],
  ['a tent on the Market Square stops it', 403.5, 10138, 403.5, 10153, { stop: 13 }],
  ['the Presidential Palace\'s fence stops it', 600, 10134, 600, 10104, { stop: 22 }],
  ['the Old Market Hall stops it', 372, 10323, 396, 10323, { stop: 22 }],
  ['up Parliament\'s great steps', -620, 9559.6, -653, 9568.8, { y: 18.66 }],
  ['Parliament\'s columns stop it', -620, 9559.6, -668, 9572.9, { stop: 42 }],
  ['Kallio church stops it', 268, 8344, 268, 8300, { stop: 40 }],
  ['round the station\'s west end', -290, 9820, -290, 9640, { over: 1 }],
];
const only = arg('only', '');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 400, height: 225 } })).newPage(), errors = [];
p.on('pageerror', (e) => errors.push(e.message));
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=helsinki&fin=1&gfx=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
for (const [name, x, z, tx, tz, want] of DRIVES.filter((d) => d[0].includes(only))) {
  const r = await p.evaluate(async ([x, z, tx, tz]) => {
    const g = __game, c = g.car, l = Math.hypot(tx - x, tz - z), ux = (tx - x) / l, uz = (tz - z) / l;
    await g.world.loadAround(x, z, 160);
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) }); g.sim(0.8, {});
    let far = 0, roll = 0;
    for (let i = 0; i < 60 * (6 + l / 4) && far < l; i++) { g.sim(1 / 60, { up: c.vx < 6 ? 0.8 : 0 }); far = Math.max(far, (c.x - x) * ux + (c.z - z) * uz); roll = Math.max(roll, Math.abs(c.roll || 0)); }
    return { l: +l.toFixed(1), far: +far.toFixed(1), y: +c.y.toFixed(2), ground: +g.world.heightAt(c.x, c.z).toFixed(2), roll: +roll.toFixed(2) };
  }, [x, z, tx, tz]);
  const there = r.far > r.l - 0.5;
  say(want.stop ? r.far < want.stop : there && (want.y === undefined || Math.abs(r.y - want.y) < 0.2), `${name} ${JSON.stringify(r)}`);
}
say(!errors.length, `no errors ${errors.slice(0, 2)}`);
await b.close();
process.exit(bad ? 1 : 0);
