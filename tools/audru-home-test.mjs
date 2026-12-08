// Audru's general spawn (Pärnu, ?audru=1; Martin 8 Dec 2026: one spawn where both the rallycross and the circuit are
// right ahead, with Tallinn's floating pills and arrows; src/world/prn/audruhome.js): DRIVE, START and H put the car
// there, the AUDRU CIRCUIT button on the circuit's own spot before its last corner, RALLYCROSS on the gravel before its finish;
// the two pills are built near the spawn; the spare start spots are on paved ground off the circuit's road.
//   node tools/audru-home-test.mjs        (vite dev server on PORT, 5198 by default; Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
const where = () => p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, yaw: __game.car.yaw }));
const H = await p.evaluate(async () => (await import('/src/world/prn/audruhome.js')).HOME);
const near = (a, q, r = 1) => Math.hypot(a.x - q.x, a.z - q.z) < r;
const s0 = await where();
check(near(s0, H) && Math.abs(s0.yaw - H.yaw) < 0.05, 'DRIVE puts the car on the junction spawn', JSON.stringify(s0));
await p.waitForTimeout(8000);
const pills = await p.evaluate(() => __game.scene.getObjectByName('audru spawn pills')?.children.length ?? 0);
check(pills === 2, 'the two pills are up over the spawn', `${pills}`);
await p.click('[data-act="track-toome"]'); await p.waitForTimeout(500);
const c = await where();
check(Math.hypot(c.x - 203, c.z - 226) < 8, 'AUDRU CIRCUIT: the circuit\'s own spot before its last corner', `${c.x.toFixed(1)}, ${c.z.toFixed(1)}`);
await p.click('[data-act="track-rx"]'); await p.waitForTimeout(500);
const r = await where();
// (on the gravel before the finish since Martin's 8 Dec 2026 19:05 ask, rxrules.js spawnPose; the start corridor's line until then)
const rs = await p.evaluate(async () => (await import('/src/race/rxrules.js')).spawnPose());
check(Math.hypot(r.x - rs.x, r.z - rs.z) < 2 && Math.hypot(r.x - 111.8, r.z - 136.9) > 50, 'RALLYCROSS: on the gravel before its finish', `${r.x.toFixed(1)}, ${r.z.toFixed(1)}`);
// H far from the rallycross: back to the junction (on the rallycross or just off it H goes to its corridor, rxBack)
await p.evaluate(() => __game.place({ x: -60, z: 300, yaw: 0 })); await p.waitForTimeout(11000);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h = await where();
check(near(h, H, 12), 'H from the far side of the circuit: back on the junction', `${h.x.toFixed(1)}, ${h.z.toFixed(1)}`);
const slots = await p.evaluate(async () => {
  const { HOME_SLOTS } = await import('/src/world/prn/audruhome.js'), A = (await import('/src/race/audru.json')).default, w = __game.world;
  return HOME_SLOTS.map((s) => {
    const f = [Math.sin(s.yaw), -Math.cos(s.yaw)], rr = [-f[1], f[0]];
    let paved = 0; for (const a of [-2.2, 0, 2.2]) for (const k of [-0.9, 0.9]) paved += w.surfaceAt(s.x + f[0] * a + rr[0] * k, s.z + f[1] * a + rr[1] * k) === 1 ? 1 : 0;
    return { paved, lap: Math.min(...A.pts.map((q) => Math.hypot(q[0] - s.x, q[1] - s.z))) };
  });
});
check(slots.every((s) => s.paved === 6 && s.lap > 7), 'spare start spots on paved ground off the circuit\'s road', JSON.stringify(slots));
console.log(fails ? `${fails} failed` : 'all ok');
await b.close();
process.exit(fails ? 1 : 0);
