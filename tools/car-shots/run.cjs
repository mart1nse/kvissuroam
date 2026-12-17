// usage: PORT=5198 node tools/car-shots/run.cjs <outdir> <id...> [--q=env=room]  (dev server running)
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const args = process.argv.slice(2), q = (args.find((a) => a.startsWith('--q=')) || '--q=').slice(4);
  const [out, ...ids] = args.filter((a) => !a.startsWith('--q='));
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1200, height: 640 } });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/tools/car-shots/index.html?${q}`);
  await p.waitForFunction(() => window.ready, null, { timeout: 300000 });
  for (const id of ids) {
    const url = await p.evaluate(async (id) => window.shot(id), id);
    fs.writeFileSync(`${out}/${id}.png`, Buffer.from(url.split(',')[1], 'base64')); console.log('shot', id);
  }
  await b.close();
})();
