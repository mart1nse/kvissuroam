// Holds that a page without the town at the end of the city's road asks for none of its files, and that one with it does (Tartu's as
// everybody has it since 24 Dec 2026, ?blender=0 the one of before; elsewhere ?fin=1 brings the town; dev server;
// half a minute): node tools/attach/files-test.mjs [port=5198] [town=rongu] [city=tartu] [at=x,z,bearing: a spot by the city's old edge]
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const opt = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const town = opt('town', 'rongu'), city = opt('city', 'tartu'), [x, z, deg] = opt('at', '-5560,11272,210').split(',').map(Number);
const T = JSON.parse(readFileSync(new URL(`./${town}.json`, import.meta.url))), added = new Set(T.new.map((s) => s.join('_')));
const theirs = (u) => u.includes(`/data/${town}/`) || (/\/(sec|sv|ortho|houses|walks|green)\/(x\/|top\/)?(-?\d+_-?\d+)/.exec(u) || [])[3] && added.has(/\/(?:x\/|top\/)?(-?\d+_-?\d+)[^/]*$/.exec(u)?.[1]);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const run = async (q, want) => {
  const p = await b.newPage({ viewport: { width: 640, height: 360 } }), asked = [], errors = [];
  p.on('request', (r) => { if (theirs(r.url())) asked.push(r.url().replace(/.*\/data\//, '')); });
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&dry=1&city=${city}${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, (deg * Math.PI) / 180]);
  await p.waitForTimeout(6000);
  const ok = want ? asked.length > 0 : asked.length === 0;
  if (!ok || errors.length) bad++;
  console.log(ok && !errors.length ? 'ok  ' : 'FAIL', q || '(plain)', `${asked.length} of the town's files asked for`, asked.slice(0, 6).join(' '), errors.join(' | '));
  await p.close();
};
const [OLD, NEW] = city === 'tartu' ? ['&blender=0', ''] : ['', '&fin=1'];
await Promise.all([run(OLD, false), run(`${NEW}&${town}=0`, false), run(NEW, true)]);
await b.close();
process.exit(bad ? 1 : 0);
