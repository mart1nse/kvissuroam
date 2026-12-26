// What a car would meet on the tracks where trams and trains drive (tram lines: tools/riga/lines.py): the walls, the hand-made places' solids and ledges, tree
// trunks and raised pavements of the running game, looked for along every line. Dev server first; some three minutes for Tallinn, in parts side by side.
//
//     node tools/riga/lines-clear.mjs city=tln <out.json> [part=1/2] [trains]        (riga without city=; trains: along their lines instead)        PORT=5198
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import { Line } from '../../src/world/riga/timetable.js';

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch { ({ chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright')); }
const args = process.argv.slice(2), TLN = args.includes('city=tln'), TRAINS = args.includes('trains'), WIDE = TRAINS ? 0.6 : 0, out = args.find((a) => a.endsWith('.json')), [part, of] = (args.find((a) => a.startsWith('part=')) || 'part=1/1').slice(5).split('/').map(Number);
const lines = JSON.parse(readFileSync(new URL(`../../public/data/${TLN ? 'tln/tramlines' : 'riga/lines'}.json`, import.meta.url))).filter((d) => !!d.tram === !TRAINS).map((d) => new Line(d));
// the points 2 m apart, each place once; and stops some 180 m apart that see all of them
const pts = [], seen = new Set(), o = [0, 0, 0];
for (const l of lines) for (let s = 0; s < l.metres; s += 2) {
  l.place(s, o, 0);
  const k = `${Math.round(o[0])},${Math.round(o[2])}`;
  if (!seen.has(k)) { seen.add(k); pts.push([o[0], o[1], o[2]]); }
}
let stops = [];
const left = new Set(pts);
while (left.size) {
  const p = left.values().next().value, near = [...left].filter((q) => Math.hypot(q[0] - p[0], q[2] - p[2]) < 170);
  stops.push([p[0], p[2], near]);
  for (const q of near) left.delete(q);
}
stops = stops.filter((_, i) => i * of >= (part - 1) * stops.length && i * of < part * stops.length);
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 320, height: 180 } });
await page.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&xmas=0&linelog=0&norender&city=${TLN ? 'tallinn' : 'riga&riga=1'}`, { timeout: 200000 });
await page.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 200000 });
await page.evaluate(() => { __game.renderer.render = () => {}; });
const finds = [];
for (const [x, z, near] of stops) {
  const got = await page.evaluate(async ([x, z, near, wide]) => {
    const { world, renderer } = __game, { jobs } = await import('/src/jobs.js');
    renderer.render = () => {};
    await world.loadAround(x, z, 260);
    __game.place({ x, z, yaw: 0 });
    for (let k = 0, calm = 0; k < 120 && calm < 4; k++) { jobs.finishPlaces(); await new Promise((r) => setTimeout(r, 100)); calm = jobs.pending ? 0 : calm + 1; }
    const out = [], S = [], T = [], L = [0, 0, 0];
    for (const [px, py, pz] of near) {
      const say = (what, by, extra) => out.push([what, +px.toFixed(1), +pz.toFixed(1), +by.toFixed(2), extra]);
      const d = world.sdfAt(px, pz), own = world.deckUnder?.(px, pz, py + 0.5);
      if (d < 1.2 + wide && !(own > -1e3 && py > world.heightAt(px, pz) + 1.5)) say('wall', d, +(world.heightAt(px, pz) - py).toFixed(1));
      for (const b of world.solidsNear(px, pz, 1.3 + wide, S)) {
        // (the box's own nearest corner or side to the point)
        const dx = b.x - px, dz = b.z - pz, u = Math.cos(b.yaw), w = Math.sin(b.yaw), X = Math.abs(dx * u - dz * w), Z = Math.abs(dx * w + dz * u), g = Math.hypot(Math.max(0, X - b.hx), Math.max(0, Z - b.hz));
        if (g < 1.25 + wide) say('solid', g, [+b.x.toFixed(1), +b.z.toFixed(1), +b.hx.toFixed(1), +b.hz.toFixed(1), b.y, b.high]);
      }
      world.trunksNear(px, pz, 1.7 + wide, T);
      for (let i = 0; i < T.length; i += 3) say('tree', Math.hypot(T[i] - px, T[i + 1] - pz), [+T[i].toFixed(1), +T[i + 1].toFixed(1)]);
      const up = world.kerbAt(px, pz);
      if (up > 0.03) say('pavement', up, null);
      if (world.ledgePush(px, pz, py, 1.1 + wide, L)) say('ledge', 0, null);
    }
    return { out, jobs: jobs.pending };
  }, [x, z, near, WIDE]).catch((e) => ({ out: [['error', x, z, 0, e.message.slice(0, 200)]] }));
  finds.push(...got.out);
  console.log(`${x.toFixed(0)}, ${z.toFixed(0)}: ${got.out.length}${got.jobs ? ' (still building)' : ''}`);
}
writeFileSync(out, JSON.stringify(finds));
await browser.close();
