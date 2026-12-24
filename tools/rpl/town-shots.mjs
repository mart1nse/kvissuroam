// Rapla's town as its Blender pass has it (Martin, 22 Dec 2026): the same views with and without, for a before and after.
//   node tools/rpl/town-shots.mjs <out dir> [q=<extra query, such as blender=0 for the town as it was>] [phone] [names...]
// (a view of one's own: name:ex,up,ez,tx,ty,tz[,fov], the eye and what it looks at, heights over the ground)
// (vite dev server on PORT, 5198 by default; software drawing: a check of the look only. DPR=2 for pictures to show)
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
export const VIEWS = {
  church: [-2786, 1.7, 1752, -2742, 13, 1751, 62], churchgate: [-2768, 1.7, 1745, -2744, 7, 1753, 65], churchside: [-2738, 1.7, 1786, -2718, 9, 1761, 62],
  bridge: [-2752, 1.8, 1846, -2748, 1.2, 1874, 60], health: [-2797, 1.7, 1772, -2828, 4, 1802, 62], valgre: [-2757, 1.7, 1912, -2740, 3, 1938, 62],
  bank: [-2748, 1.7, 1962, -2778, 5, 1944, 60], state: [-2776, 1.7, 1990, -2820, 5, 1978, 62], konsum: [-2783, 1.7, 2062, -2815, 4, 2046, 65], t15: [-2783, 1.7, 2042, -2758, 3, 2052, 60],
  kultuur: [-2797, 1.7, 2085, -2774, 4, 2100, 66], kultuur2: [-2795, 1.7, 2136, -2776, 4, 2112, 66], square: [-2795, 1.8, 2150, -2752, 2, 2152, 66], squarew: [-2742, 1.8, 2166, -2776, 4, 2128, 66],
  tallinna: [-2822, 1.7, 2196, -2856, 3, 2270, 58], tallinna2: [-2838, 1.7, 2265, -2812, 3, 2230, 60], viljandi: [-2850, 1.7, 2380, -2880, 3, 2470, 58],
  station: [-598, 1.7, 3362, -562, 4, 3344, 62], stationback: [-560, 1.7, 3318, -552, 3, 3346, 62], jaama: [-690, 1.7, 3440, -640, 5, 3408, 62], mill: [-652, 1.7, 3408, -628, 6, 3392, 65],
  ehitus: [-410, 1.7, 3618, -378, 4, 3650, 62], hepa: [-430, 1.7, 3600, -455, 3, 3620, 60], dairy: [-450, 1.7, 3580, -470, 5, 3530, 62], selver: [-2740, 1.7, 1470, -2790, 4, 1522, 62],
  prisma: [-2735, 1.7, 1440, -2690, 4, 1400, 62], loko: [-2690, 1.6, 1500, -2680, 2, 1508, 55], okta: [-2590, 1.7, 2800, -2545, 4, 2795, 60], sadolin: [-1700, 1.7, 2850, -1650, 4, 2826, 60],
  savi: [-945, 1.7, 3170, -915, 4, 3195, 62], trev: [-1040, 1.7, 3300, -1025, 4, 3262, 62],
  homes: [-2470, 1.7, 2068, -2430, 2.5, 2076, 60], homes2: [-3004, 1.7, 2262, -3050, 2.5, 2243, 60], homes3: [-2560, 1.7, 2530, -2557, 4, 2503, 60], homes4: [-3070, 1.7, 2366, -3040, 2.5, 2345, 60], flats: [-2960, 1.7, 2660, -2920, 5, 2640, 60],
};
if (process.argv[1]?.endsWith('town-shots.mjs')) {
  const args = process.argv.slice(2), out = args.shift(), q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
  const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
  mkdirSync(out, { recursive: true });
  const FULL = phone ? { width: 844, height: 390 } : { width: 1280, height: 720 }, SMALL = phone ? { width: 422, height: 195 } : { width: 320, height: 180 };
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const ctx = await b.newContext(phone ? { viewport: SMALL, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: SMALL, deviceScaleFactor: +process.env.DPR || 1 });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => console.log('PAGEERR', e.message, (e.stack || '').split('\n')[1] || ''));
  p.on('console', (m) => { if (m.type() === 'error' && !/WebSocket|404|ERR_/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&city=rapla${q ? '&' + q : ''}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
  await p.waitForTimeout(3000);
  await p.waitForFunction(() => __game.jobs.pending < 1, null, { timeout: 60000, polling: 400 }).catch(() => {});
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e !== __game.renderer.domElement : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  let last = null;
  for (const word of names.length ? names : Object.keys(VIEWS)) {
    const [name, own] = word.split(':'), c = own ? own.split(',').map(Number) : VIEWS[name];
    if (!c) { console.log('no view', name); continue; }
    // (the car stands behind the eye, out of the picture)
    const dx = c[3] - c[0], dz = c[5] - c[2], l = Math.hypot(dx, dz), far = !last || Math.hypot(last[0] - c[0], last[1] - c[2]) > 60;
    await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [c[0] - dx / l * 9, c[2] - dz / l * 9]);
    await p.evaluate(([c]) => { const g = __game, y = (x, z) => g.world.heightAt(x, z); window.__cam = [c[0], c[1] + y(c[0], c[2]), c[2], c[3], c[4] + y(c[3], c[5]), c[5], c[6] || 60]; }, [c]);
    await p.waitForTimeout(far ? 2000 : 500);
    await p.waitForFunction(() => __game.jobs.pending < 1, null, { timeout: 40000, polling: 300 }).catch(() => console.log('still building'));
    await p.waitForTimeout(far ? +process.env.WAIT || 2500 : 800);
    await p.setViewportSize(FULL);
    await p.waitForTimeout(+process.env.SHARP || 3500);
    const r = await p.evaluate(() => { const i = __game.renderer.info.render; return `${i.calls} pieces, ${Math.round(i.triangles / 1000)} k triangles`; });
    await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 90, timeout: 180000 });
    console.log(name.padEnd(9), r);
    await p.setViewportSize(SMALL);
    last = [c[0], c[2]];
  }
  await b.close();
}
