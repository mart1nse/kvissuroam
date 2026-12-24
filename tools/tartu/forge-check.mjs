// Is every piece of the forge taken by the game? (Tallinn, 23 Dec 2026: 26 of its 115 pieces had stood plain since the day they were
// made, because the dump had written their colours' sum down wrong, and nothing said so.)
//   node tools/tartu/forge-check.mjs city=tartu|tallinn|parnu|rapla [port=5198] [only=part of a key,...]
// (dev server.) It goes to each piece's place in turn as a player's page does, waits until everything there is built, and lists the
// pieces of public/data/<city>/bake/forge/index.json that no shape in the scene took.
import fs from 'fs';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => process.argv.slice(2).find((a) => a.startsWith(k + '='))?.slice(k.length + 1) ?? d;
const city = arg('city', 'tartu'), port = arg('port', '5198'), only = arg('only', '').split(',').filter(Boolean);
const dir = { tartu: 'tartu', tallinn: 'tln', parnu: 'prn', rapla: 'rpl' }[city];
const all = JSON.parse(fs.readFileSync(new URL(`../../public/data/${dir}/bake/forge/index.json`, import.meta.url)));
const left = new Map(Object.entries(all).filter(([k]) => !only.length || only.some((o) => k.includes(o))));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 160, height: 90 } });
p.on('pageerror', (e) => console.log('ERR', e.message));
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=${city}${city === 'tartu' ? '&fin=1' : ''}&rich=0`, { timeout: 300000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
const total = left.size, never = [];
while (left.size) {
  const [key, e] = left.entries().next().value, [x, z] = e.g?.[0] || [0, 0];
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  let got = [];
  for (let i = 0, calm = 0; i < 60 && calm < 6; i++) {
    await p.waitForTimeout(400);
    [calm, got] = await p.evaluate((calm) => {
      const got = []; __game.jobs.drain?.(); __game.scene.traverse((o) => { if (o.userData.forged) got.push(o.userData.forged); });
      return [!__game.jobs.pending && !__game.world.pending() ? calm + 1 : 0, got];
    }, calm);
    if (got.includes(key)) break;
  }
  for (const k of got) left.delete(k);
  if (left.delete(key)) { never.push(key); console.log(`not taken: ${key} (${e.n} corners, at ${x}, ${z})`); }
  if (process.stdout.isTTY) console.log(`${left.size} to go`);
}
console.log(`${city}: ${total - never.length} of ${total} pieces taken${never.length ? `, ${never.length} not` : ''}`);
await b.close();
process.exit(never.length ? 1 : 0);
