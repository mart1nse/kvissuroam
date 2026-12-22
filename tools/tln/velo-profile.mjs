// The velodrome's two tunnels as the game works them out (their middle line, clear width, floor and the ground beside
// them), written down for the Blender recipe that dresses their walls (tools/tln/blender/velodrome.py). Run it again
// after a change to TUN, TUN2 or the bank in src/world/tln/velodroom.js, then the recipe. Dev server on 5173 (or base=).
//   node tools/tln/velo-profile.mjs
import fs from 'fs';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const base = (process.argv.find((a) => a.startsWith('base=')) || 'base=http://127.0.0.1:5173').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 480, height: 270 } });
await p.goto(`${base}/?drive&nointro&city=tallinn`, { timeout: 120000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
await p.evaluate(async () => { await __game.world.loadAround(-850, -10, 400); __game.place({ x: -850, z: -10, yaw: 0 }); });
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 120000, polling: 500 });
const t = await p.evaluate(() => __game.velodroom().tunnels());
const file = new URL('./blender/velo-tunnels.json', import.meta.url).pathname;
fs.writeFileSync(file, `[\n${t.map((q) => ` {"clear": ${q.clear}, "tops": ${JSON.stringify(q.tops)}, "fieldY": ${q.fieldY}, "rows": [\n${q.rows.map((r) => `  ${JSON.stringify(r)}`).join(',\n')}\n ]}`).join(',\n')}\n]\n`);
console.log(file, t.map((q) => q.rows.length));
await b.close();
