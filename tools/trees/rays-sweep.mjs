// How much the light of the sun's rays (src/rays/light.js) swings as the car drives through them.
//
//   node tools/trees/rays-sweep.mjs [q=city=tartu&fin=1] [v=6] [secs=2] [from=440]      (dev server on 5198 or PORT; three minutes)
//
// Martin, 26 Dec 2026, with a recording of a slow drive up K. E. von Baeri on the Toomemägi lap: "perhaps the sunrays a touch flickering". A still
// picture shows nothing of it: a ray near the camera went over a whole dark spruce, light and dark in turn, some twice a second. So this goes
// along that stretch (from: a point of the lap, v: m/s) by a clock of its own, sixty pictures a second however long this machine takes over one, and
// reads the light the finish is given in each. What it holds: how far a patch a tenth of the picture wide goes from its lightest to its darkest
// within a second, on the whole, as a share of all the light. 0.51 before `uRaySweep`, 0.28 with it; some of it is only the trees going by.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.slice(2).find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const q = arg('q', 'city=tartu&fin=1'), v = +arg('v', 6), secs = +arg('secs', 2), from = +arg('from', 440), PORT = process.env.PORT || 5198, MOST = 0.4;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 468 } }), errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.addInitScript(() => {
  localStorage.setItem('kvissuroam.gfx', 'high');
  // the page's own clock until __step is called, then ours
  const raf = window.requestAnimationFrame.bind(window), real = performance.now.bind(performance), waiting = [];
  let own = false, t = 0;
  performance.now = () => (own ? t : real());
  window.requestAnimationFrame = (f) => (own ? waiting.push(f) : raf((x) => (own ? waiting.push(f) : f(x))));
  window.__own = () => { t = real(); own = true; };
  window.__step = () => { t += 1000 / 60; for (const f of waiting.splice(0)) f(t); };
  // while the map comes nothing is drawn into the frame or the sun's shadow (what is painted once, the trees' pictures and the crowns', is): a frame of this machine is a second
  window.__quick = true;
  const P = WebGL2RenderingContext.prototype, { viewport } = P;
  let wide = 0;
  P.viewport = function (x, y, w, h) { wide = w; return viewport.call(this, x, y, w, h); };
  for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) { const was = P[k]; P[k] = function (...a) { if (!(window.__quick && (wide === innerWidth || wide >= 2048))) was.apply(this, a); }; }
});
await p.goto(`http://127.0.0.1:${PORT}/?drive&nointro&aatest&reflect=0&watermirror=0&${q}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async ({ from, v }) => {
  const g = __game, P = g.race().track.P, way = [];
  for (let i = from, d = 0; i < from + 200; i++) { const a = P[i % P.length], c = P[(i + 1) % P.length]; way.push([d, a[0], a[1]]); d += Math.hypot(c[0] - a[0], c[1] - a[1]); }
  const spot = (d) => { let k = 0; while (k < way.length - 2 && way[k + 1][0] < d) k++; const a = way[k], c = way[k + 1], f = (d - a[0]) / (c[0] - a[0]); return [a[1] + (c[1] - a[1]) * f, a[2] + (c[2] - a[2]) * f]; };
  // (as even as a car goes: the mean of 8 m of the lap's points)
  const even = (d) => { let x = 0, z = 0, y = 0; for (let e = -4; e <= 4; e++) { const s = spot(Math.max(0, d + e)); x += s[0] / 9; z += s[1] / 9; y += g.world.heightAt(s[0], s[1]) / 9; } return [x, y, z]; };
  window.__go = (sec) => { const a = even(6 + v * sec), c = even(18 + v * sec); window.__cam = [a[0], a[1] + 2.2, a[2], c[0], c[1] + 1.6, c[2], 55]; };
  const a = P[from], c = P[from + 3];
  await g.world.loadAround(a[0], a[1], 300);
  g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
  __go(0);
}, { from, v });
await p.waitForTimeout(25000);
await p.evaluate(() => { window.__quick = false; __own(); });
const LEAD = 24, n = Math.round(secs * 60), light = [];      // (some frames first, for what is kept over them)
for (let f = 0; f < LEAD + n; f += 12) light.push(...await p.evaluate(({ f, to, LEAD }) => {
  const R = __game.renderer, half = (h) => { const e = (h >> 10) & 31, m = h & 1023; return e ? (1 + m / 1024) * 2 ** (e - 15) : m * 2 ** -24; }, out = [];
  for (let k = f; k < to; k++) {
    __go(k / 60); __step();
    if (k < LEAD) continue;
    // (what is kept is the root of a quarter of the light; ten patches across the upper three quarters and eight up them)
    const t = __game.look.light.kept, W = t.width, H = t.height, fine = t.texture.type === 1016, px = fine ? new Uint16Array(W * H * 4) : new Uint8Array(W * H * 4), y0 = H >> 2, sum = new Array(80).fill(0), no = new Array(80).fill(0);
    R.readRenderTargetPixels(t, 0, 0, W, H, px);
    for (let y = y0; y < H; y++) for (let x = 0; x < W; x++) { const c = px[(y * W + x) * 4], i = Math.min(7, Math.floor((y - y0) / (H - y0) * 8)) * 10 + Math.floor(x / W * 10); sum[i] += (fine ? half(c) : c / 255) ** 2 * 1020; no[i]++; }
    out.push(sum.map((s, i) => s / no[i]));
  }
  return out;
}, { f, to: Math.min(LEAD + n, f + 12), LEAD }));
await b.close();
let all = 0, swing = 0, no = 0;
for (let i = 0; i < 80; i++) {
  const s = light.map((l) => l[i]), soft = s.slice(5).map((_, k) => (s[k] + s[k + 1] + s[k + 2] + s[k + 3] + s[k + 4] + s[k + 5]) / 6);
  for (const x of s) all += x / s.length / 80;
  for (let k = 0; k + 54 <= soft.length; k += 6) { const w = soft.slice(k, k + 54); swing += Math.max(...w) - Math.min(...w); no++; }
}
const share = swing / no / all, ok = all > 5 && share < MOST && !errs.length;
console.log(`${ok ? 'ok  ' : 'FAIL'} at ${Math.round(v * 3.6)} km/h the rays' light is ${all.toFixed(1)} of 255 on the whole and swings by ${(swing / no).toFixed(1)} within a second, ${share.toFixed(2)} of itself (${MOST} at most) ${errs.join(' | ')}`);
process.exit(ok ? 0 : 1);
