// The same things are drawn whether whole places are asked about at once (src/groupcull.js) or every piece by itself: at some spots of a city, looking four ways each, the pieces that reach the graphics
// card in the frame, in the sun's shadow and in the car's look round are written down with it on and off. A piece that is drawn only without it is a piece it took out of the picture.
//   node tools/group-cull-test.mjs [port=5198] [q=city=tartu] [route=<a route of tools/freeze-routes.cjs>] [spots=5] [touch]        (dev server; a minute)
// The drawing calls themselves do nothing here (which pieces are asked for is the question), so no answer comes about what stands behind what (`?occlude=0`), and the sun's shadow is drawn whole in every frame (`?shadowcache=0`), not in turns.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const touch = process.argv.includes('touch'), q = arg('q', 'city=tartu'), route = arg('route', ''), port = arg('port', '5198'), spots = +arg('spots', 5);
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: 960, height: 540 } });
await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high'); });
const p = await ctx.newPage();
let bad = 0;
p.on('pageerror', (e) => { console.log('PAGE ERROR', e.message); bad++; });
await p.addInitScript(() => {
  const GL = WebGL2RenderingContext.prototype;
  for (const k of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'clear', 'blitFramebuffer', 'generateMipmap']) { const o = GL[k]; GL[k] = function (...a) { if (!window.__dry) return o.apply(this, a); }; }
});
await p.goto(`http://127.0.0.1:${port}/?nointro&occlude=0&shadowcache=0&${q}`, { timeout: 240000 });
await p.evaluate(() => { window.__dry = true; });
await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 300000 });
const line = route ? require('./freeze-routes.cjs')[route] : await p.evaluate(() => __game.race().track.P.map((c) => [c[0], c[1]]));
await p.evaluate(() => {
  const g = __game, R = g.renderer, was = R.renderBufferDirect;
  window.__drawn = null;
  // (what is no part of the city, the box by which a look is written down among them, comes and goes by its own steps)
  const inCity = (o) => { while (o.parent) o = o.parent; return o === g.scene; };
  R.renderBufferDirect = function (cam, scene, geo, mat, o, group) { if (window.__drawn && inCity(o)) { const e = cam.matrixWorld.elements, kind = cam === g.camera ? 'frame' : cam.isOrthographicCamera ? 'shadow' : `look(${Math.round(e[8] * 2)},${Math.round(e[9] * 2)},${Math.round(e[10] * 2)})`; const m = window.__drawn, k = kind + ' ' + o.id; m.kinds.add(kind); if (!m.has(k)) m.set(k, o); } return was.apply(this, arguments); };
  g.startDriving();
});
let asked = 0, left = 0;
for (let i = 0; i < spots; i++) {
  const at = line[Math.floor((i + 0.3) / spots * line.length)];
  for (let turn = 0; turn < (i ? 2 : 4); turn++) {
    const r = await p.evaluate(async ([x, z, yaw]) => {
      const g = __game, C = g.groupCull(), wait = (n) => new Promise((ok) => { const f = () => (n-- > 0 ? requestAnimationFrame(f) : ok()); f(); });
      await g.world.loadAround(x, z, 260); g.place({ x, z, yaw });
      const t0 = performance.now(); while (performance.now() - t0 < 9000 && (g.jobs?.busy || performance.now() - t0 < 2500)) await wait(10);
      const take = async (on) => { C.on = on; await wait(4); const m = window.__drawn = new Map(); m.kinds = new Set(); await wait(34); window.__drawn = null; m.left = C.left; return m; };
      // (with, without, with, without: what comes and goes by itself is in both; a look one way is held against the same look alone, they take turns)
      const a = await take(true), b1 = await take(false), c = await take(true), d = await take(false); C.on = true;
      const lost = []; for (const [k, o] of b1) if (d.has(k) && !a.has(k) && !c.has(k) && (a.kinds.has(k.split(' ')[0]) || c.kinds.has(k.split(' ')[0]))) { let t = o; const names = []; while (t && t !== g.scene) { names.push(t.name || t.type + t.id); t = t.parent; } lost.push(k.split(' ')[0] + ': ' + names.join(' in ')); }
      return { lost, n: b1.size, left: a.left, kinds: a.kinds.size };
    }, [at[0], at[1], turn * Math.PI / 2 + 0.4]);
    asked += r.n; left += r.left; bad += r.lost.length;
    console.log(`${r.lost.length ? 'XX' : 'ok'} at ${at.map((v) => Math.round(v)).join(', ')} turn ${turn}: ${r.n} drawings of pieces (${r.kinds} kinds of drawing), ${r.left} things not gone over, ${r.lost.length} missing${r.lost.length ? '\n   ' + r.lost.slice(0, 12).join('\n   ') : ''}`);
  }
}
await b.close();
if (!left) { console.log('XX nothing was left out at all: is src/groupcull.js on?'); bad++; }
console.log(bad ? `FAILED: ${bad}` : `ok: ${asked} drawings of pieces compared, none missing`);
process.exit(bad ? 1 : 0);
