// What a place put on the graphics card leaves it with the place: a phone's page hops along a route and back to where it began, and every list of a shape it handed to the card is
// watched by a weak reference. One that nobody freed and that no script can reach any more lies there until the browser's garbage collector clears it, which
// an iPhone's does seldom (Riga, 27 Dec 2026: 88 MB after fourteen hops, src/cardfree.js). Some MB are the last frames' own; over `most` fails.
//   node tools/card-free-test.mjs [port=5198] [q=city=riga&riga=1] [route=rigatown] [hops=6] [most=5]        (dev server; Playwright; a minute and a half)
// `q=city=riga&riga=1&freeahead=0` shows it as it was, which has to fail.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), q = arg('q', 'city=riga&riga=1'), hops = +arg('hops', 6), most = +arg('most', 5);
const route = require('./freeze-routes.cjs')[arg('route', 'rigatown')];

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--js-flags=--expose-gc'] });
const ctx = await b.newContext({ ...devices['iPhone 13 landscape'] });
let bad = 0;
await ctx.addInitScript(() => {
  const GL = WebGL2RenderingContext.prototype, sent = new Map(), key = new WeakMap(), { bufferData, deleteBuffer } = GL;
  let last = 0;
  GL.bufferData = function (target, data, ...rest) {
    const buffer = this.getParameter(target === this.ELEMENT_ARRAY_BUFFER ? this.ELEMENT_ARRAY_BUFFER_BINDING : this.ARRAY_BUFFER_BINDING);
    if (buffer) {
      if (!key.has(buffer)) key.set(buffer, ++last);
      sent.set(key.get(buffer), { ref: new WeakRef(buffer), bytes: typeof data === 'number' ? data : data?.byteLength || 0 });
    }
    return bufferData.call(this, target, data, ...rest);
  };
  GL.deleteBuffer = function (buffer) { if (buffer) sent.delete(key.get(buffer)); return deleteBuffer.call(this, buffer); };
  window.__lists = () => {
    let all = 0, lost = 0, n = 0;
    for (const { ref, bytes } of sent.values()) { all += bytes; if (!ref.deref()) { lost += bytes; n++; } }
    return { all: all / 1048576, lost: lost / 1048576, n };
  };
});
const p = await ctx.newPage();
p.on('pageerror', (e) => { console.log('PAGE ERROR', e.message); bad++; });
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&gfx=auto&${q}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 240000 });
const start = await p.evaluate(() => [__game.car.x, __game.car.z]);
for (let i = 0; i <= hops; i++) {
  const [x, z] = i < hops ? route[Math.floor(i * route.length / hops)] : start;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  await p.waitForTimeout(5000);
}
// (a weak reference is let go of between two tasks of the page, so the collector is asked a few times)
for (let i = 0; i < 4; i++) { await p.evaluate(() => gc()); await p.waitForTimeout(300); }
const got = await p.evaluate(() => __lists());
const ok = got.lost <= most;
console.log(`${ok ? 'ok  ' : 'FAIL'} after ${hops} hops the card holds ${got.all.toFixed(0)} MB of shapes, ${got.lost.toFixed(1)} MB of them (${got.n} lists) lost to everybody, ${most} at most`);
await b.close();
process.exit(ok && !bad ? 0 : 1);
