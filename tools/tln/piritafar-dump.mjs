// The running game's own account of the Pirita-Kose lap for tools/tln/piritafar.py: the lap road's width at each lap
// point, every tyre stack of the Merivälja and Rummu walls, the lap's props.
//   node tools/tln/piritafar-dump.mjs lap.json [port = 5198]        (the vite dev server, with ?pfar=0)
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
await p.goto(`http://127.0.0.1:${process.argv[3] || 5198}/?drive&nointro&tln=1&city=tallinn&pfar=0`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.pirita(), null, { timeout: 240000 });
const d = await p.evaluate(async () => {
  const P = __game.pirita();
  return { W: Array.from(P.lay.W), kurv: P.kurv.wall, meri: P.meriTyres.wall, back: P.meriTyres.back, props: (await import('/src/world/tln/pirita.js')).piritaPropsFor(__game.world.vectors) };
});
fs.writeFileSync(process.argv[2], JSON.stringify(d));
console.log(`${d.W.length} widths, ${d.kurv.length + d.meri.length + d.back.length} tyre stacks, ${d.props.length} props`);
await b.close();
