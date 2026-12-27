// A phone's first drawings behind the bar (src/careful.js; 25 Dec 2026, Martin's Android phone at Riga: "It goes black for a sec and comes back w the
// error"): a little a frame, and when the graphics card dies of one thing the game says which, and opens without it the next time.
//   node tools/careful-test.mjs [q=riga=1&city=riga] [kill=MeshLambertMaterial] [car=murcielago]      (dev server on 5198 or PORT; a minute)
// 1 a plain phone page: no warm-up drawing brings more than MP megapixels of pictures (one thing may be bigger than that by itself: 4 as a rule)
// 2 the same browser with a card that dies at the first real drawing of the program named `kill`: the page is loaded again by itself, draws each new thing
//   by itself, names that one, and the page after it opens and settles without it (a car's surface with a plain paint), saying so in small print. (Where several things are drawn with that
//   program, as `kill=MeshLambertMaterial` at Ahvenisto, a second one is named, and the page after that draws nothing with it)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const q = arg('q', 'riga=1&city=riga'), KILL = arg('kill', 'MeshLambertMaterial'), CAR = arg('car', ''), PORT = process.env.PORT || 5198;
const MP = 7;
let bad = 0;
const say = (ok, what) => { console.log(`${ok ? 'ok  ' : 'NO  '} ${what}`); if (!ok) bad++; };
const b = await chromium.launch();
const phone = { viewport: { width: 904, height: 338 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (Linux; Android 15; Phone) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' };
const url = `http://localhost:${PORT}/?${q}&warmgate=1&realearly=1`;

async function plain() {
  const c = await b.newContext(phone);
  await c.addInitScript(() => {
    const P = WebGL2RenderingContext.prototype, L = window.__frames = [];
    let px = 0;
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) P[k] = () => {};
    const { texSubImage2D, compressedTexSubImage2D } = P, up = (f) => function (...a) { if (a[1] === 0) { const i = a[a.length - 1]; px += a.length > 7 ? a[4] * a[5] : (i?.width || 0) * (i?.height || 0); } return f.apply(this, a); };
    P.texSubImage2D = up(texSubImage2D); P.compressedTexSubImage2D = up(compressedTexSubImage2D);
    localStorage.setItem('kvissuroam.gfx', 'high');
    const t = () => { if (window.__careful?.on) L.push({ mp: px / 1e6 }); px = 0; requestAnimationFrame(t); };
    requestAnimationFrame(t);
  });
  const p = await c.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(String(e).slice(0, 200)));
  await p.goto(url);
  await p.waitForFunction(() => window.__settled && !window.__careful.on, null, { timeout: 60000 }).catch(() => {});
  const r = await p.evaluate(() => ({ L: __frames, n: __careful.frames, on: __careful.on, each: __careful.each }));
  const top = Math.max(...r.L.map((f) => f.mp));
  say(!r.each && !r.on && r.n >= 20, `a plain phone page: ${r.n} warm-up drawings, then three.js draws by itself again`);
  say(top <= MP, `the fullest of them brought ${top.toFixed(1)} megapixels of pictures (at most ${MP}); in all ${r.L.reduce((n, f) => n + f.mp, 0).toFixed(1)}`);
  say(!errs.length, `no errors ${errs.join(' | ')}`);
  await c.close();
}

async function deadly() {
  const c = await b.newContext(phone);
  await c.addInitScript(([KILL, CAR]) => {
    window.__n = +(sessionStorage.getItem('deaths') || 0) + 1;      // (the page after so many deaths)
    const P = WebGL2RenderingContext.prototype, text = new WeakMap(), whole = new WeakMap(), ofView = (gl) => gl.canvas?.id === 'view';
    let now = null, wide = 0, lost = false;
    const { shaderSource, attachShader, useProgram, viewport, isContextLost } = P;
    P.shaderSource = function (s, t) { text.set(s, t); return shaderSource.call(this, s, t); };
    P.attachShader = function (p, s) { whole.set(p, (whole.get(p) || '') + text.get(s)); return attachShader.call(this, p, s); };
    P.useProgram = function (p) { now = p; return useProgram.call(this, p); };
    P.viewport = function (...a) { wide = a[2]; return viewport.apply(this, a); };
    // (as in Chrome: the drawing is taken, a pixel asked for does not come, and only a while later the context says that it is lost)
    P.isContextLost = function () { return lost && ofView(this) ? performance.now() > lost : isContextLost.call(this); };
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) P[k] = function () {
      if (lost || wide < 100 || !ofView(this) || !now) return;
      const t = whole.get(now) || '', id = `${t.length}`, was = sessionStorage.getItem('deadly');
      if (was ? was !== id : !t.includes(`#define SHADER_NAME ${KILL}\n`) && !t.includes(`#define SHADER_TYPE ${KILL}\n`)) return;
      sessionStorage.setItem('deadly', id);          // (a kind of material: the first program of it that is drawn, that one alone from then on)
      lost = performance.now() + 50; sessionStorage.setItem('deaths', window.__n); this.getExtension('WEBGL_lose_context').loseContext();
    };
    localStorage.setItem('kvissuroam.gfx', 'high');
    if (CAR) localStorage.setItem('kvissuroam.car', CAR);
  }, [KILL, CAR]);
  const p = await c.newPage();
  await p.goto(url);
  const note = () => p.evaluate(() => JSON.parse(localStorage.getItem('kvissuroam.notdrawn') || '[]').map((e) => e.say)).catch(() => []);
  const upTo = (n) => p.waitForFunction((n) => window.__n >= n || window.__settled, n, { timeout: 60000, polling: 100 }).then(() => p.evaluate(() => window.__n)).catch(() => 0);
  let at = await upTo(2);
  if (at < 2) { say(false, `nothing was drawn with a program named ${KILL}`); await c.close(); return; }
  say((await note()).length === 0, 'the first page dies in a drawing full of new things: nothing is blamed for it yet');
  at = await upTo(3);
  let n = await note();
  say(at === 3 && n.length === 1, `the second draws them one by one and names what it died of: ${n.join(' | ')}`);
  at = await upTo(4);
  if (at === 4) { n = await note(); say(n.length === 2, `the third dies of another thing with the same program: ${n[1]}`); await upTo(5); }
  const r = await p.evaluate(() => ({ n: window.__n, s: !!window.__settled, w: window.__careful?.without, t: document.getElementById('without')?.textContent }));
  say(r.n <= 4 && r.s, `the next opens (${r.n - 1} deaths before it)`);
  say(!!r.w && r.t?.includes(r.w), `and says what it leaves out: ${r.t}`);
  await c.close();
}
await Promise.all([plain(), deadly()]);
await b.close();
console.log(bad ? `${bad} wrong` : 'all as it should be');
process.exit(bad ? 1 : 0);
