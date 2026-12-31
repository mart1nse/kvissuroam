// A car change at the velodrome with others about, as a phone:   node tools/velo-car-change.cjs [port=5198] [from=impreza] [to=f40] [slow=40]
//
// Martin's Xiaomi, 3 Dec 2026: a drag run, Tallinn, the VELODROME button, a lap in the F40, the garage, the 22B, and
// then "these hitches": 21 in 54 s of driving, the longest 724 ms (9 graphics card or browser, 8 drawing, 4 building),
// all in the first 30 s after a start. Needs a dev server (npx vite --port 5198).
//
// The page is a phone on AUTO in Tallinn with a graphics driver made to behave like an iPhone's (as in
// tools/phone-first-minutes.cjs: no KHR_parallel_shader_compile, the first question about each new shader program
// waits `slow` ms, draw calls that do nothing) and five others going round the velodrome in the car we start in and
// in others. VELODROME, 25 s round its middle line (a timed lap: the others there fade as ghosts), the garage, the
// other car, DRIVE, 20 s round again.
//
// What it found (all fixed 3 Dec 2026):
//   - a ghost fading near our car was drawn in two goes until src/still.js turned it to one, and that one-go shader
//     was built inside a drawing: six programs, a 300 ms stop, mid-lap (multiplayer.js `see`: in one go at once);
//   - things made ready ahead (src/warm.js, the scene at DRIVE) had their two-go shaders built, and the one-go ones
//     came in the first frame after DRIVE (the rocket jets, a sign): still.js `onePassOf` before compiling;
//   - the car change freed what other players' cars wear: the cars' shared paint, glass and palette, and the 22B's
//     scanned body while others drove one (4 megapixels and 7 MB sent again inside a drawing). main.js freeModel.
// The others are on a timed lap (their flags HOT, as anybody on the velodrome is), so the glow under their cars shows:
// its shader was first made inside a drawing as they came into view (Martin, 18 Dec 2026, src/warmkinds.js).
// Judged in tools/perf-budget.cjs: shader programs first used inside a drawing while driving, and the megapixels of
// pictures sent inside a drawing from the car change to the end.
const { chromium, devices } = require('playwright');

async function carChange({ port = 5198, from = 'impreza', to = 'f40', slow = 40, bots = ['impreza', 'impreza', 'm3', 'impreza', 'f40'], lapS = 25, afterS = 20, q = '' } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  try {
    const ctx = await b.newContext({ ...devices['Pixel 7 landscape'], deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    const errs = [];
    p.on('pageerror', (e) => errs.push(e.message));
    await p.addInitScript(([c, list]) => { localStorage.setItem('kvissuroam.car', c); localStorage.setItem('kvissuroam.name', 'Tester'); window.__botCars = list; }, [from, bots]);
    await p.addInitScript((ms) => {
      const G = WebGL2RenderingContext.prototype;
      const gc = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (t, o) { if (o && o.failIfMajorPerformanceCaveat) o = { ...o, failIfMajorPerformanceCaveat: false }; return gc.call(this, t, o); };
      const gp = G.getParameter;
      G.getParameter = function (k) { return k === 0x9246 ? 'Adreno (TM) 740' : gp.call(this, k); };
      const ext = G.getExtension, sup = G.getSupportedExtensions, built = new WeakSet();
      G.getExtension = function (nm) { return nm === 'KHR_parallel_shader_compile' ? null : ext.call(this, nm); };
      G.getSupportedExtensions = function () { return (sup.call(this) || []).filter((nm) => nm !== 'KHR_parallel_shader_compile'); };
      window.__inR = 0;
      const cur = { px: 0, progs: [] };
      // (what was being drawn when a program was first used: the object three.js called onBeforeRender on last)
      const who = () => { const lo = window.__lastObj; if (!lo) return '?'; const path = []; for (let q = lo[0]; q && path.length < 4; q = q.parent) path.push(q.name || q.type); return `${lo[1]?.type} '${lo[1]?.name}' on ${path.join(' < ')}`; };
      const wait = (prog) => {
        if (!prog || built.has(prog)) return;
        built.add(prog);
        const t = performance.now(); while (performance.now() - t < ms);
        if (window.__inR) cur.progs.push(who());
      };
      for (const k of ['getProgramParameter', 'useProgram']) { const f = G[k]; G[k] = function (prog, ...a) { wait(prog); return f.call(this, prog, ...a); }; }
      for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {};
      const size = (a) => { const s = a[a.length - 1]; return s && s.width ? s.width * s.height : 0; };
      const sent = (px) => { if (window.__inR) cur.px += px; };
      const wrap = (name, fn) => { const o = G[name]; G[name] = function (...a) { fn(a); return o.apply(this, a); }; };
      // (one made empty, nothing in its last place, is no picture sent: the sheet the sun's shadow is drawn into, a megapixel, the
      // first time AUTO's level has it, 31 Dec 2026)
      wrap('texImage2D', (a) => sent(a.length >= 9 ? (a[8] ? a[3] * a[4] : 0) : size(a)));
      wrap('texSubImage2D', (a) => sent(a.length >= 9 ? a[4] * a[5] : size(a)));
      const raf = window.requestAnimationFrame.bind(window);
      window.__fr = [];
      let last = 0;
      window.requestAnimationFrame = (f) => raf((ts) => {
        const t0 = performance.now(); f(ts);
        if (f.name !== 'frame') return;
        const g = window.__game;
        if (window.__rec) __fr.push({ dt: last ? t0 - last : 0, ready: document.querySelector('#getready')?.classList.contains('show') ? 1 : 0, drive: g?.mode === 'drive' ? 1 : 0, mpD: cur.px / 1e6, progs: cur.progs, tag: window.__tag || '' });
        last = t0; cur.px = 0; cur.progs = [];
      });
      // the others: round the velodrome's middle line (src/race/veloline.js, loaded once the game is up)
      const BOTS = (window.__botCars || []).map((car, k) => ({ id: 'bot' + k, name: 'Driver' + k, car, pl: `${100 + k} ABC`, w: 'map', s0: k * 40, sp: 18 + (k % 3) * 3, lat: ((k % 3) - 1) * 3 }));
      class FakeWS {
        constructor() {
          this.readyState = 0;
          setTimeout(() => {
            this.readyState = 1; this.onopen?.();
            const msg = (m) => this.onmessage?.({ data: JSON.stringify(m) });
            msg({ t: 'welcome', id: 'me', players: BOTS.map(({ id, name, car, pl, w }) => ({ id, name, car, pl, w })) });
            const t0 = performance.now();
            this.timer = setInterval(() => {
              const V = window.__V, g = window.__game;
              if (!V || !BOTS.length) return;
              const t = (performance.now() - t0) / 1000, out = [];
              for (const o of BOTS) {
                const a = V.at(o.s0 + t * o.sp, o.lat), y = g?.world?.heightAt ? g.world.heightAt(a.x, a.z) : 0;
                out.push([o.id, [a.x, a.z, y, a.yaw, 0, 0, Math.sin(a.yaw) * o.sp, -Math.cos(a.yaw) * o.sp, 0, 0, 0, 0, 0.6, 0, 4000, 0, 0, 0, 0, 0, 12, Date.now() % 60000], 20]);
              }
              msg({ t: 'S', b: out });
            }, 100);
          }, 300);
        }
        send() {}
        close() { clearInterval(this.timer); this.readyState = 3; }
      }
      window.WebSocket = FakeWS;
    }, slow);
    await p.goto(`http://localhost:${port}/?gfx=auto&city=tallinn${q ? `&${q}` : ''}`, { timeout: 240000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
    await p.waitForFunction(() => __game.warm >= 20, null, { timeout: 120000 }).catch(() => {});
    await p.waitForTimeout(4000);
    await p.evaluate(async () => {
      window.__V = await import('/src/race/veloline.js');
      const O = Object.getPrototypeOf(Object.getPrototypeOf(__game.scene));
      O.onBeforeRender = function (r, sc, cam, geo, mat) { window.__lastObj = [this, mat]; };
      const R = __game.renderer, f = R.render.bind(R);
      R.render = (sc, cam) => { const main = sc === __game.scene; if (main) __inR++; try { return f(sc, cam); } finally { if (main) __inR--; } };
      // round the velodrome's middle line while __velo, 0.4 m a frame (the car's place set, not through `place`)
      let s = 0;
      const tick = () => {
        requestAnimationFrame(tick);
        const g = __game;
        if (!window.__velo || g.mode !== 'drive') return;
        s += 0.4;
        const a = __V.at(s, 0), c = g.car;
        c.x = a.x; c.z = a.z; c.yaw = a.yaw; c.y = c.hy = g.world.heightAt(c.x, c.z); c.vx = c.vy = c.yawRate = 0; c.vyUp = 0;
      };
      tick();
      window.__rec = true; window.__tag = 'start';
      __game.startDriving();
    });
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
    await p.waitForTimeout(6000);
    await p.evaluate(() => { window.__tag = 'velodrome'; document.querySelector('[data-act="track-velo"]').click(); });
    await p.waitForTimeout(500);
    await p.waitForFunction(() => !document.querySelector('#getready').classList.contains('show'), null, { timeout: 60000, polling: 100 }).catch(() => {});
    await p.evaluate(() => { window.__velo = true; });
    await p.waitForTimeout(lapS * 1000);
    await p.evaluate(() => { window.__velo = false; window.__tag = 'garage'; document.querySelector('[data-act="garage"]').click(); });
    await p.waitForTimeout(2500);
    await p.evaluate((c) => __game.setCar(c), to);
    await p.waitForTimeout(6000);
    await p.evaluate(() => { window.__tag = 'after'; __game.startDriving(); window.__velo = true; });
    await p.waitForTimeout(afterS * 1000);
    const out = await p.evaluate(() => { window.__rec = false; return { fr: __fr, line: __game.hitches.line }; });
    // while driving: not under GETTING READY, nor in the second after it
    let lastReady = -1, t = 0;
    const fr = out.fr.map((f) => { t += f.dt; if (f.ready || !f.drive) lastReady = t; return { ...f, driving: f.drive && t - lastReady > 1000 }; });
    const drv = fr.filter((f) => f.driving), change = fr.filter((f) => f.tag === 'garage' || f.tag === 'after');
    const progs = drv.flatMap((f) => f.progs.map((w) => `${f.tag}: ${w}`));
    return {
      errs, line: out.line,
      programsInDrawing: progs.length, programsWhere: [...new Set(progs)].slice(0, 12),
      changeMPInDrawing: +change.reduce((a, f) => a + f.mpD, 0).toFixed(2),
      lateAfter: fr.filter((f) => f.tag === 'after' && f.driving && f.dt >= 29).length,
      longestAfter: Math.round(Math.max(0, ...fr.filter((f) => f.tag === 'after' && f.driving).map((f) => f.dt))),
      drivingS: Math.round(drv.reduce((a, f) => a + f.dt, 0) / 1000),
    };
  } finally { await b.close(); }
}

module.exports = { carChange };

if (require.main === module) {
  const arg = Object.fromEntries(process.argv.slice(2).map((a) => [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)]));
  carChange({ port: +(arg.port || 5198), from: arg.from || 'impreza', to: arg.to || 'f40', slow: +(arg.slow ?? 40), ...(arg.bots ? { bots: arg.bots.split(',') } : {}), q: arg.q || '' }).then((r) => {
    console.log(`while driving (${r.drivingS} s): shader programs first used inside a drawing ${r.programsInDrawing}${r.programsWhere.length ? `:\n  ${r.programsWhere.join('\n  ')}` : ''}`);
    console.log(`from the car change on: pictures sent inside drawings ${r.changeMPInDrawing} MP; after DRIVE ${r.lateAfter} frames of 29 ms and more, the longest ${r.longestAfter} ms`);
    console.log(`the game's own line: ${r.line}`);
    if (r.errs.length) console.log('page errors:', r.errs.slice(0, 5).join(' | '));
  }).catch((e) => { console.error(e); process.exit(1); });
}
