// Tallinn's town wall and its towers from Blender (tools/tln/blender/citywall.py, src/world/tln/citywalls.js; against ?blender=0, the city of before). On a dev server, a minute:
//   node tools/tln-wall-test.mjs [port=5198]
// - a car drives through the gate tower at the foot of Pikk jalg and under the great arch of Suur-Kloostri street, both ways;
// - their piers, the wall and a tower stop it, as they did; on a plain page the gate tower is shut, as the map has it.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
  p.on('pageerror', (e) => say(false, e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
  await p.evaluate(async () => { __game.place({ x: -5868, z: 2800, yaw: 0 }); await __game.world.loadAround(-5868, 2800, 300); });
  for (let i = 0, calm = 0; i < 150 && calm < 4; i++) { await p.waitForTimeout(400); calm = await p.evaluate(() => !__game.jobs.pending && !__game.world.pending()) ? calm + 1 : 0; }
  return p;
};
const drives = (p) => p.evaluate(() => {
  const g = __game;
  // from one spot towards another at 6 m/s at most: how far short of it the car stays
  const go = (a, b, secs = 9) => {
    const [x, z] = a, [tx, tz] = b, l = Math.hypot(tx - x, tz - z), c = g.car;
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) }); g.sim(0.8, {});
    let on = 0;
    for (let i = 0; i < secs * 60 && on < l; i++) { g.sim(1 / 60, { up: c.vx < 6 ? 0.8 : 0 }); on = ((c.x - x) * (tx - x) + (c.z - z) * (tz - z)) / l; }
    return +(l - on).toFixed(1);
  };
  const T = [-5855.28, 2895.33], u = [0.7844, -0.6203], M = (s, t) => [T[0] + u[0] * s - u[1] * t, T[1] + u[1] * s + u[0] * t];
  const A = [-5882.1, 2707.6], v = [-0.9956, 0.0937], K = (s, t) => [A[0] + v[0] * s - v[1] * t, A[1] + v[1] * s + v[0] * t];
  return {
    'Pikk jalg down through its gate': go(M(-11, 0), M(10, 0)), 'and up': go(M(10, 0), M(-11, 0)),
    'under the arch of Suur-Kloostri out of the town': go(K(-12, 0), K(12, 0)), 'and in': go(K(12, 0), K(-12, 0)),
    // (on its other side the tower's front leads a car round into the way)
    'against the gate tower beside its way': -go(M(-11, -4.2), M(10, -4.2), 5), 'against a pier of the arch': -go(K(-10, 5.3), K(10, 5.3), 5),
    'against the wall by the Nunna tower': -go([-5871, 2676], [-5896, 2672], 5), 'against the Kuldjala tower': -go([-5852, 2640], [-5890, 2640], 6),
  };
});
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
const [r, s] = await Promise.all([drives(p), drives(q)]);
for (const [k, left] of Object.entries(r)) say(k.startsWith('against') ? left < -4 : left <= 0.1, `${k}: ${k.startsWith('against') ? `stopped ${-left} m short` : left <= 0.1 ? 'through' : `stuck ${left} m short`}`);
say(s['Pikk jalg down through its gate'] > 4, 'a plain page has the gate tower shut, as before');
console.log(JSON.stringify(s));
await b.close();
console.log(bad ? `${bad} WRONG` : 'all well');
process.exit(bad ? 1 : 0);
