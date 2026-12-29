// Pictures of a lap's worn line and tyre marks (src/race/lapline.js), with and without (?pline=0).
//   [TRACK=toome] node tools/lap-line-shots.mjs <out dir> <lap point>[:view][,...] [base=http://127.0.0.1:5198]
//   view: drv (a driver's height, looking along the lap: the default), air (30 m up, looking down the lap), top (22 m
//   straight over the point), high (70 m straight over it: a whole corner), chase (a follow camera's height, 7 m
//   behind), both. SHOW=band or SHOW=marks leaves only that in the picture.
// Needs the vite dev server and Playwright. Files: <point>-<view>.png and off-<point>-<view>.png.
import { createRequire } from 'module';
import { readFileSync, mkdirSync } from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const EXTRA = process.env.Q || '';                       // (more of the page's address, Q='&x=1')
const out = process.argv[2], places = (process.argv[3] || '380').split(',').map((s) => s.split(':')), base = process.argv[4] || 'http://127.0.0.1:5198';
mkdirSync(out, { recursive: true });
const TRACKS = {
  pirita: { lap: '../src/race/pirita.json', q: '&tln=1&city=tallinn', line: () => __game.pirita()?.line, label: 'pirita line' },
  toome: { lap: '../src/race/track.json', q: '', line: () => __game.toomeLine?.(), label: 'toome line' },
  // (the Pirita velodrome: its line is made once the velodrome is built, so the car goes there first; points every ~0.5 m
  // round the oval from the middle of the home straight's far end, src/race/velopath.json)
  velo: { lap: '../src/race/velopath.json', q: '&tln=1&city=tallinn', line: () => __game.velodroom()?.line(), label: 'velo line', go: [-850, -10] },
  // (the Audru circuit in Pärnu, src/world/prn/audruline.js)
  audru: { lap: '../src/race/audru.json', q: '&audru=1&city=parnu', line: () => __game.audru()?.line, label: 'audru line' },
  // (Ahvenisto, src/world/hml/tarmac.js: to hold another lap's strength against)
  ahvenisto: { lap: '../src/race/ahvenisto.json', q: '&city=hameenlinna', line: () => { const i = __game.ahv?.()?.info(); return i?.line?.loaded && { info: () => i.line }; }, label: 'ahvenisto line' },
  // (Rapla's KART and SUPERMOTO laps, src/world/rpl/kartline.js and smline.js: the SUPERMOTO line over the bridge's deck too)
  rapla: { lap: '../src/race/rapla.json', q: '&rapla=1&city=rapla', line: () => __game.rplKart()?.line, label: 'rapla kart line' },
  sm: { lap: '../src/race/raplasm.json', q: '&rapla=1&city=rapla', line: () => __game.rplSm()?.line, label: 'rapla supermoto line' },
  // (Helsinki Thunder, src/world/hel/thunderline.js)
  thunder: { lap: '../src/race/thunder.json', q: '&city=helsinki', line: () => { const i = __game.thunder?.(); return i?.line?.loaded && { info: () => i.line }; }, label: 'thunder line' },
  drag: { lap: '../src/race/dragpath.json', q: '&drag=1', line: () => __game.drag?.()?.wear, label: 'drag line' },     // (points every 2 m from 60 m behind the start line)
};
const TR = TRACKS[process.env.TRACK || 'pirita'];
const LAP = JSON.parse(readFileSync(new URL(TR.lap, import.meta.url))).pts, N = LAP.length;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const [tag, q] of [['', ''], ['off-', '&pline=0']]) {
  if (tag && process.env.NO_OFF) break;
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  p.on('console', (m) => { if (m.type() === 'error' && /shader|program|WebGL/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 600)); });
  await p.goto(`${base}/?drive&nointro${TR.q}${q}${EXTRA}`, { timeout: 240000 });
  if (TR.go) {
    await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
    await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 500); __game.place({ x, z, yaw: 0 }); }, TR.go);
    await p.waitForFunction(`window.__game.velodroom()?.info().built`, null, { timeout: 400000, polling: 1000 });
  }
  await p.waitForFunction(`window.__game?.world && window.__game.car && (${TR.line})()`, null, { timeout: 240000 });
  await p.waitForTimeout(4000);
  await p.addStyleTag({ content: 'body * { visibility: hidden !important; } canvas { visibility: visible !important; }' });
  await p.evaluate(() => { for (const c of document.querySelectorAll('canvas')) if (c.clientWidth < 600) c.style.setProperty('display', 'none', 'important'); });   // (not the small map)
  for (const [pt, view] of places) {
    const i0 = +pt, back = view === 'air' ? 10 : 8, i = ((i0 - back) % N + N) % N, a = LAP[i], c = LAP[(i + 6) % N], m = LAP[i0 % N];
    const yaw = Math.atan2(c[0] - a[0], -(c[1] - a[1]));
    await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw }); }, [a[0], a[1], yaw]);
    await p.waitForFunction(([x, z]) => __game.world.ready(x, z), [m[0], m[1]], { timeout: 120000, polling: 250 }).catch(() => {});
    await p.waitForTimeout(12000);
    for (const v of view === 'both' ? ['drv', 'air'] : [view || 'drv']) {
      await p.evaluate(([x, z, yaw, mx, mz, v]) => {
        const g = __game, y = g.car.y, fx = Math.sin(yaw), fz = -Math.cos(yaw);
        g.car.x = x - fx * 25; g.car.z = z - fz * 25;                     // (the car out of the picture, behind)
        window.__cam = v === 'chase' ? [x - fx * 7, y + 2.6, z - fz * 7, x + fx * 20, y + 0.6, z + fz * 20, 60] : v === 'high' ? [mx - fx * 0.5, y + 70, mz - fz * 0.5, mx, y, mz, 60] : v === 'top' ? [mx - fx * 0.5, y + 22, mz - fz * 0.5, mx, y, mz, 60] : v === 'air' ? [x - fx * 6, y + 30, z - fz * 6, mx + fx * 10, y, mz + fz * 10, 50] : [x - fx * 2, y + 1.6, z - fz * 2, x + fx * 40, y + 0.4, z + fz * 40, 60];
      }, [a[0], a[1], yaw, m[0], m[1], v]);
      if (process.env.SHOW) await p.evaluate(([f, s]) => (0, eval)(f)()?.show(s !== 'marks', s !== 'band'), [`(${TR.line})`, process.env.SHOW]);
      await p.waitForTimeout(2500);
      await p.screenshot({ path: `${out}/${tag}${pt}-${v}.png`, timeout: 180000 });
      console.log('shot', tag + pt, v, JSON.stringify(await p.evaluate(`(${TR.line})()?.info()`)));
    }
  }
  await p.close();
}
await b.close();
