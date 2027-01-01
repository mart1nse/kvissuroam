// A car driven through a city's fences that give way (`bays` of plan.json, tools/loose/fences.mjs): every length is known to the page, and of every place a few
// are driven through at 50 km/h: the car gets through, the length falls, comes to rest lying flat on the ground, and a car goes over it there.
//   node --import ./tools/draw-nothing.mjs tools/loose/fence-test.mjs city=tartu [port=5198] [each=8] [touch]        (dev server, a minute)
import { createRequire } from 'node:module';
import fs from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), city = arg('city', 'tartu'), each = +arg('each', 8), touch = process.argv.includes('touch');
const PLAN = JSON.parse(fs.readFileSync(`src/world/${city}/plan.json`)), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: touch ? { width: 844, height: 390 } : { width: 400, height: 225 }, hasTouch: touch, isMobile: touch })).newPage();
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
p.on('pageerror', (e) => say(false, `error ${e.message}`));
p.on('console', (m) => { if (/baked anew/.test(m.text())) say(false, m.text()); });
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=${city}&gfx=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
for (const [name, { bays }] of Object.entries(PLAN).filter(([, q]) => q.bays)) {
  const pick = Array.from({ length: Math.min(each, bays.length) }, (_, i) => Math.floor(((i + 0.5) * bays.length) / Math.min(each, bays.length)));
  const r = await p.evaluate(async ([name, bays, pick]) => {
    const g = __game, c = g.car, P = g.props(), out = [], wait = async (x, z) => { await g.world.loadAround(x, z, 160); };
    for (const i of pick) {
      const [x0, z0, x1, z1] = bays[i], L = Math.hypot(x1 - x0, z1 - z0), x = (x0 + x1) / 2, z = (z0 + z1) / 2, id = `f:${name}_${i}`;
      await wait(x, z);
      let best = null;
      for (const s of [1, -1]) {                                             // (from whichever side there is room)
        const nx = (-(z1 - z0) / L) * s, nz = ((x1 - x0) / L) * s;
        g.place({ x: x - nx * 11, z: z - nz * 11, yaw: Math.atan2(nx, -nz) });
        for (let k = 0; k < 200 && (k < 8 || g.jobs.pending); k++) await new Promise((r) => setTimeout(r, 60));
        const had = P.given().filter((e) => e.id.startsWith(`f:${name}_`)).length;
        g.sim(0.3, {}); c.vx = 14;
        let far = 0, v = 14, aside = 0;
        for (let k = 0; k < 150 && far < 18; k++) { g.sim(1 / 60, {}); P.update(c, 1 / 60); far = Math.max(far, (c.x - x) * nx + (c.z - z) * nz + 11); if (Math.abs(far - 14) < 0.3) v = c.vx; if (far < 11) aside = Math.abs((c.x - x) * nz - (c.z - z) * nx); }
        for (let k = 0; k < 600 && P.moving(); k++) P.update(c, 1 / 60);
        const l = P.loose(id), q = l?.q, up = q ? Math.abs(1 - 2 * (q[0] * q[0] + q[2] * q[2])) : null;
        best = { i, had, through: far > 14 && aside < L / 2 + 0.5,             // (past it on one side: thrown off by something firm before it)
          v: +v.toFixed(1), fell: !!l, asleep: !!l?.asleep, up, gone: l ? Math.hypot(l.p[0] - x, l.p[2] - z) : 0, over: l ? l.p[1] - g.world.heightAt(l.p[0], l.p[2]) : 0 };
        if (best.fell && best.through) break;
      }
      out.push(best);
    }
    return out;
  }, [name, bays, pick]);
  say(r.every((q) => q.had === bays.length), `${name}: the page knows ${r[0].had} of ${bays.length} lengths`);
  const held = r.filter((q) => !q.through).map((q) => q.i), not = r.filter((q) => (q.through && !q.fell) || (q.fell && (!q.asleep || q.up > 0.5 || q.over < -0.15 || q.over > 0.9)));
  say(!not.length, `${name}: ${r.length - not.length} of ${r.length} fell as they should${held.length ? ` (something firm stands behind ${held})` : ''}, lying ${Math.max(...r.map((q) => q.gone)).toFixed(1)} m off at most, the car 14 to ${Math.min(...r.map((q) => q.v))} m/s ${not.length ? JSON.stringify(not) : ''}`);
}
await b.close();
process.exit(bad ? 1 : 0);
