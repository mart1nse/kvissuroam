// The ground round the ERM as the running game has it, for its recipe (tools/tartu/blender/erm.py): heights every metre in the house's own
// frame (s along it, v across), read off the page of before, whose west end has no floor of its own over the map's. Run it again after a new
// bake of the map squares there, then the recipe.
//   node tools/tartu/erm-ground.mjs <out.json> [port=5198]      (dev server; half a minute)
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { ermAt } from '../../src/world/ermroof.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...rest] = process.argv.slice(2), port = (rest.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
if (!out) throw new Error('where to: node tools/tartu/erm-ground.mjs <out.json>');
const S = [-260, -40], V = [-90, 90];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tartu&gfx=low&blender=0`, { timeout: 120000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
const rows = Array.from({ length: S[1] - S[0] + 1 }, (_, i) => Array.from({ length: V[1] - V[0] + 1 }, (_, j) => ermAt(S[0] + i, V[0] + j)));
const h = await p.evaluate(async ([at, rows]) => {
  __game.renderer.render = () => {};
  await __game.world.loadAround(at[0], at[1], 320);
  return rows.map((r) => r.map(([x, z]) => Math.round(__game.world.heightAt(x, z) * 1000) / 1000));
}, [ermAt(-150, 0), rows]);
writeFileSync(out, JSON.stringify({ s0: S[0], v0: V[0], step: 1, h }));
await b.close();
console.log(`${h.length} by ${h[0].length} heights, ${Math.min(...h.flat())} to ${Math.max(...h.flat())} m`);
