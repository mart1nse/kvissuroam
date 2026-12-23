// Is a page painted by the worker (src/world/paper.js, packfront.worker.js) the page's own to the eye?
//   node tools/paper-test.mjs [port=5198] [city=tallinn] [fin=1] [at=x,z ...] [touch]      (dev server; about a minute a city)
// A city's page is opened and driven to a few places. Everything the painters ask of a `Paper` is asked of a real canvas too, there
// and then; the worker's picture of it is then compared with that canvas, pixel by pixel. Also says how many pages had to be
// painted by the page after all (something the painters did that cannot be noted down), and that none failed.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), cities = arg('city', 'tallinn').split(','), fin = arg('fin', '1'), touch = process.argv.includes('touch');
const AT = { tallinn: ['-5160,2240', '-5250,3380', '-4050,3000'], tartu: ['300,1500', '780,968'], parnu: ['2912,1967', '3397,1289'], rapla: ['-2580,1372'], hameenlinna: ['0,0'] };
let bad = 0;
const say = (ok, text) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${text}`); };

const watch = async () => {
  const [{ Paper, replay, tileData }, { papers }] = await Promise.all(['/src/world/paper.js', '/src/world/packfront.js'].map((m) => import(/* @vite-ignore */ m)));
  const seen = window.__paper = { list: [], papers, real: {} };
  const get = Paper.prototype.getContext, list = Paper.prototype.list, tiles = [];
  // both(ink, ctx): one thing that asks both
  Paper.prototype.getContext = function () {
    if (this.both) return this.both;
    const ink = get.call(this), cv = document.createElement('canvas');
    cv.width = this.width; cv.height = this.height;
    const ctx = cv.getContext('2d', { willReadFrequently: true }), pair = new WeakMap();
    this.twin = cv;
    const two = (a, b) => { const o = { addColorStop(t, c) { a.addColorStop(t, c); b.addColorStop(t, c); }, setTransform(m) { a.setTransform(m); b.setTransform(m); } }; pair.set(o, [a, b]); return o; };
    return (this.both = new Proxy(ink, {
      get(_, k) {
        const v = ink[k];
        if (typeof v !== 'function') return v;
        if (typeof ctx[k] !== 'function') return v.bind(ink);
        return (...args) => {
          const was = ink.live, r = ink[k](...args), q = ctx[k](...args);
          if (!was && ink.live) seen.real[k] = (seen.real[k] || 0) + 1;
          return /^create.*(Gradient|Pattern)$/.test(k) ? two(r, q) : r;
        };
      },
      set(_, k, v) { const p = pair.get(v); ink[k] = p ? p[0] : v; ctx[k] = p ? p[1] : v; return true; },
    }));
  };
  Paper.prototype.list = function () {
    const l = list.call(this);
    if (this.twin) seen.list.push({ w: this.width, h: this.height, twin: this.twin, l: { ops: l.ops.slice(), words: l.words.slice(), patterns: l.patterns } });
    return l;
  };
  seen.compare = async () => {
    const w = new Worker(new URL('/src/world/packfront.worker.js?worker_file&type=module', location.href), { type: 'module' }), out = [];
    const all = []; for (let k = 0; tileData(k); k++) all.push({ k, ...tileData(k) });
    let first = true;
    for (const q of seen.list.splice(0)) {
      const r = await new Promise((f) => { w.onmessage = (e) => f(e.data); w.onerror = (e) => f({ error: e.message }); w.postMessage({ id: 1, w: q.w, h: q.h, list: q.l, tiles: first ? all : [], pack: false }); });
      first = false;
      if (r.error) { out.push({ w: q.w, h: q.h, error: r.error }); continue; }
      const c = document.createElement('canvas'); c.width = q.w; c.height = q.h;
      const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(r.picture, 0, 0);
      const a = x.getImageData(0, 0, q.w, q.h).data, b = q.twin.getContext('2d').getImageData(0, 0, q.w, q.h).data;
      let far = 0, most = 0;
      for (let i = 0; i < a.length; i++) { const d = Math.abs(a[i] - b[i]); if (d > most) most = d; if (d > 3) far++; }
      const o = { w: q.w, h: q.h, far: far / a.length, most, ops: q.l.ops.length, words: q.l.words.length };
      if (far / a.length > 1e-4) o.pictures = [c.toDataURL('image/png').length, 0];
      out.push(o);
      q.twin.width = 0;
    }
    w.terminate();
    return out;
  };
};

const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const city of cities) {
  const ctx = await browser.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36' } : { viewport: { width: 640, height: 360 } });
  const p = await ctx.newPage();
  try {
    p.on('pageerror', (e) => console.log('page:', e.message.slice(0, 160)));
    p.on('console', (m) => { if (m.type() === 'error' || /house fronts/.test(m.text())) console.log('page:', m.text().slice(0, 200)); });
    await p.goto(`http://localhost:${port}/?drive&nointro&city=${city}${fin === '1' ? '&fin=1' : ''}`);
    await p.waitForFunction(() => { let k = 0; window.__game?.world?.eachGroundMask?.(() => k++); return k > 1 && __game.car; }, null, { timeout: 120000 });
    await p.evaluate(watch);
    await p.evaluate(() => { __game.renderer.render = () => {}; });
    let pages = 0, far = 0, most = 0; const wrong = [];
    for (const at of process.argv.some((x) => x.startsWith('at=')) ? process.argv.filter((x) => x.startsWith('at=')).map((x) => x.slice(3)) : AT[city]) {
      await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw: 0 }); }, at.split(',').map(Number));
      await p.waitForTimeout(12000);
      for (const r of await p.evaluate(() => __paper.compare())) { pages++; far = Math.max(far, r.far || 0); most = Math.max(most, r.most || 0); if (r.error || r.far > 2e-3) wrong.push(`${r.w}x${r.h} ${r.error || `${(r.far * 100).toFixed(2)} % of its figures apart`}`); }
    }
    const { papers, real } = await p.evaluate(() => ({ papers: { ...__paper.papers }, real: __paper.real }));
    say(pages > 0, `${city}: ${pages} pages compared`);
    say(!wrong.length, `${city}: the same pictures (at most ${(far * 100).toFixed(3)} % of a page's figures over 3 of 255 apart, ${most} the most)${wrong.length ? ': ' + wrong.slice(0, 6).join('; ') : ''}`);
    say(papers.failed === 0, `${city}: ${papers.done} painted by the worker, ${papers.failed} failed, ${papers.real} painted by the page ${JSON.stringify(real)}`);
  } catch (err) { say(false, `${city}: ${err.message.split('\n')[0]}`); }
  await ctx.close();
}
await browser.close();
process.exit(bad ? 1 : 0);
