// A new phone's first two minutes on AUTO: what stutters?   node tools/phone-first-minutes.cjs [secs=75] [n=18] [port=5198] [slow=40] [city=tallinn|parnu] [q=rich=1 more of the page's address]
//
// A friend's iPhone 15 Pro Max, 29 Nov 2026 (Martin: "quite a lot of stutters"): AUTO, level 6 of 8, 60 FPS, game
// code 3.6 of 16.7 ms, and 34 hitches in its first 65 s of driving, the longest 727 ms (15 graphics card or
// browser, 14 drawing, 3 building, 2 game code). Needs the dev server (npx vite --port 5198).
//
// The page is a phone (touch, AUTO as on a real one: ?gfx=auto, and told its graphics card is a real one), with a
// graphics driver made to behave like an iPhone's (no KHR_parallel_shader_compile, the first question about each
// new shader program waits `slow` ms for it to be built), a made-up lobby of `n` others round the lap, and draw
// calls that do nothing, so the frames come 60 a second without a card and AUTO climbs as it does on a phone that
// has room: a new phone starts on its 4th rung and climbs one in 30 s, and the 6th switches the sun's shadow on.
// The car is put at the lap's start at DRIVE and moved round the lap for `secs` s (its place set each frame, not
// with the game's `place`, which is a move of its own); then START is pressed (the car put at the start again),
// and 10 s more are driven.
//
// What it found, and what is judged (tools/perf-budget.cjs runs it as its part "a new phone's first minutes"):
//   - AUTO switched the shadows on 63 s into the drive: 79 new shader programs, 15 of them first used inside one
//     drawing (a 0.64 s stop), the rest one a frame for five seconds, and the frame rate of that taken for a slow
//     rung (two rungs down, barred for a minute). Now the rung waits for the garage or GETTING READY
//     (src/quality.js `gate`). Judged: shadow switches while driving, and programs first used inside a drawing.
//   - pictures of things built behind the menu, or as the car was put somewhere, went to the card when the camera
//     first faced them: 117 in one drawing 13 s into the lap. Now they are sent ahead, a few a frame
//     (src/world/phonetex.js `ahead`). Judged: the most megapixels sent inside one drawing.
//   - another player's scanned car body went up as its full 2048 px picture and then again small (main.js toCard).
//     Judged: the biggest picture sent in the run.
// "While driving" leaves out the frames under GETTING READY or DRIVE's loading bar and the second after them.
const { chromium, devices } = require('playwright');
const path = require('path');
const fs = require('fs');

const CARS = ['impreza', 'f40', 'w201', 'm3', 'cgt', 'audi200', 'enyaq', 'passat', 'rav4', 'bz4x', 'crv', 'mazda6'];

async function firstMinutes({ port = 5198, secs = 75, n = 18, slow = 40, after = 10, step = 0.35, city = '', q = '' } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  try {
    const ctx = await b.newContext({ ...devices['iPhone 14 Pro Max landscape'], deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    const errs = [], moves = [];
    p.on('pageerror', (e) => errs.push(e.message));
    p.on('console', (m) => { const t = m.text(); if (/^graphics: rung/.test(t)) moves.push(t.replace('graphics: ', '')); });
    await p.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'audi200'); localStorage.setItem('kvissuroam.name', 'Tester'); });
    await p.addInitScript((ms) => {
      const G = WebGL2RenderingContext.prototype;
      // a real phone's graphics card, as far as the game can tell (drawn in software, AUTO would start two rungs lower)
      const gc = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (t, o) { if (o && o.failIfMajorPerformanceCaveat) o = { ...o, failIfMajorPerformanceCaveat: false }; return gc.call(this, t, o); };
      const gp = G.getParameter;
      G.getParameter = function (k) { return k === 0x9246 ? 'Apple GPU' : gp.call(this, k); };
      // an iPhone's driver: see tools/crowd-hitch.cjs slowLink
      const ext = G.getExtension, sup = G.getSupportedExtensions, built = new WeakSet();
      G.getExtension = function (nm) { return nm === 'KHR_parallel_shader_compile' ? null : ext.call(this, nm); };
      G.getSupportedExtensions = function () { return (sup.call(this) || []).filter((nm) => nm !== 'KHR_parallel_shader_compile'); };
      window.__waits = []; Error.stackTraceLimit = 40;
      const wait = (prog) => {
        if (!prog || built.has(prog)) return;
        built.add(prog);
        const st = new Error().stack || '', where = /useFirsts/.test(st) ? 'ahead' : /\.render \(|at render /.test(st) ? 'draw' : 'other';
        const t = performance.now(); while (performance.now() - t < ms);
        __waits.push([t, where]);
      };
      for (const k of ['getProgramParameter', 'getProgramInfoLog', 'getActiveUniform', 'getUniformLocation', 'getActiveAttrib', 'getAttribLocation', 'useProgram']) {
        const f = G[k];
        G[k] = function (prog, ...a) { wait(prog); return f.call(this, prog, ...a); };
      }
      for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {};
      // pictures sent: in this frame, and of them inside the drawing of the scene; the biggest one of the run
      const cur = (window.__cur = { px: 0, inDraw: 0 });
      window.__inR = 0; window.__biggest = 0;
      const size = (a) => { const s = a[a.length - 1]; return s && s.width ? s.width * s.height : 0; };
      const sent = (px) => { cur.px += px; if (window.__inR) cur.inDraw += px; if (window.__rec && px > __biggest) __biggest = px; };
      const wrap = (name, fn) => { const o = G[name]; G[name] = function (...a) { fn(a); return o.apply(this, a); }; };
      wrap('texImage2D', (a) => sent(a.length >= 9 ? a[3] * a[4] : size(a)));
      wrap('texSubImage2D', (a) => sent(a.length >= 9 ? a[4] * a[5] : size(a)));
      const raf = window.requestAnimationFrame.bind(window);
      window.__fr = [];
      // (GETTING READY, or DRIVE's own loading bar over the road: nobody drives under either. Martin, 17 Dec 2026, of
      // the scene drawn round the car at the bar's end being judged as a drive: "i guess yes")
      const ready = () => (document.querySelector('#getready')?.classList.contains('show') || (window.__game?.mode === 'drive' && (!document.querySelector('#loading')?.classList.contains('hidden') || document.body.classList.contains('drivego'))) ? 1 : 0);
      window.requestAnimationFrame = (f) => raf((ts) => {
        const t0 = performance.now(); f(ts);
        if (f.name !== 'frame') return;
        const g = window.__game;
        // [when, level, shadows, GETTING READY, megapixels sent, of them inside the drawing, driving]
        if (window.__rec) __fr.push([t0, g?.gfx?.level ?? -1, g?.renderer?.shadowMap.enabled ? 1 : 0, ready(), cur.px / 1e6, cur.inDraw / 1e6, g?.mode === 'drive' ? 1 : 0]);
        cur.px = 0; cur.inDraw = 0;
      });
    }, slow);
    // (city=tallinn: the same on Tallinn's lap, Pirita-Kose, whose start is its first point: the list is turned so that
    // the start sits where Toomemägi's does, at point 1700)
    // (city=parnu: Pärnu's Audru circuit, ?audru=1, 9 Dec 2026. Its lap is 1585 points, so the list is laid out twice
    // over, turned the same way: the line at point 1700 again)
    const TLN = city === 'tallinn', PRN = city === 'parnu';
    let P = JSON.parse(fs.readFileSync(path.join(__dirname, TLN ? '../src/race/pirita.json' : PRN ? '../src/race/audru.json' : '../src/race/track.json'))).pts;
    if (TLN) P = [...P.slice(-1700), ...P.slice(0, -1700)];
    if (PRN) { const Q = P, n = Q.length; P = Array.from({ length: 2 * n }, (_, i) => Q[(((i - 1700) % n) + n) % n]); }
    // the others: a pack around us and the rest round the lap (as in tools/crowd-hitch.cjs, without the churn)
    await p.addInitScript(([P, N, CARS]) => {
      const I0 = 1700; let seq = 0; const bots = [];
      const mk = (k) => { const id = `bot${seq++}`, pack = k < 8, at = pack ? 8 + k * 7 : Math.round(Math.random() * (P.length - 120)) + 60;
        return { id, name: `Driver${seq}`, car: CARS[(seq * 7) % CARS.length], pl: `${100 + seq} ABC`, w: 'map', pack, at, speed: pack ? 6 : 12 + (seq % 5) * 3, ph: Math.random() * 6 }; };
      for (let k = 0; k < N; k++) bots.push(mk(k));
      const pub = (o) => ({ id: o.id, name: o.name, car: o.car, pl: o.pl, w: o.w });
      class FakeWS {
        constructor() {
          this.readyState = 0;
          setTimeout(() => {
            this.readyState = 1; this.onopen?.();
            const msg = (m) => this.onmessage?.({ data: JSON.stringify(m) });
            msg({ t: 'welcome', id: 'me', players: bots.map(pub) });
            const t0 = performance.now();
            this.timer = setInterval(() => {
              const t = (performance.now() - t0) / 1000, g = window.__game, out = [];
              for (const o of bots) {
                const f = o.pack ? I0 + o.at + 6 + 5 * Math.sin(t * 0.25 + o.ph) : I0 + o.at + (t * o.speed) / 2.045, i = Math.floor(f) % P.length, j = (i + 1) % P.length, u = f - Math.floor(f);
                const x = P[i][0] + (P[j][0] - P[i][0]) * u, z = P[i][1] + (P[j][1] - P[i][1]) * u, yaw = Math.atan2(P[j][0] - P[i][0], -(P[j][1] - P[i][1])), side = ((o.at % 3) - 1) * 2.5;
                const y = g?.world?.heightAt ? g.world.heightAt(x, z) : 0;
                out.push([o.id, [x + Math.cos(yaw) * side, z + Math.sin(yaw) * side, y, yaw, 0, 0, Math.sin(yaw) * o.speed, -Math.cos(yaw) * o.speed, 0, 0, 0, 0, 0.6, 0, 4000, 0, 0, 0, 0, 0, 4, Date.now() % 60000], 20]);
              }
              msg({ t: 'S', b: out });
            }, 100);
          }, 300);
        }
        send() {}
        close() { clearInterval(this.timer); this.readyState = 3; }
      }
      window.WebSocket = FakeWS;
    }, [P, n, CARS]);
    await p.goto(`http://localhost:${port}/?gfx=auto${TLN ? '&city=tallinn' : PRN ? '&audru=1&city=parnu' : ''}${q ? '&' + q : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    await p.waitForFunction(() => __game.warm >= 20, null, { timeout: 120000 }).catch(() => {});
    await p.waitForTimeout(4000);
    const start = await p.evaluate(() => ({ level: __game.gfx.level, levels: __game.gfx.levels.length, auto: __game.gfx.auto, shadow: __game.gfx.levels.map((l) => (l.shadow > 0 ? 1 : 0)) }));
    const I0 = 1700, yaw0 = Math.atan2(P[I0 + 1][0] - P[I0][0], -(P[I0 + 1][1] - P[I0][1]));
    await p.evaluate(async ([x, z, yaw]) => {
      const r = __game.renderer, f = r.render.bind(r);
      r.render = (sc, cam) => { const main = sc === __game.scene; if (main) __inR++; try { return f(sc, cam); } finally { if (main) __inR--; } };
      __game.startDriving(); await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw });
    }, [P[I0][0], P[I0][1], yaw0]);
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
    // round the lap, `step` metres a frame, the car's place set as it is (not through `place`)
    const tDrive = await p.evaluate(([P, I0, step]) => {
      const pts = [...P.slice(I0), ...P.slice(0, I0)], g = __game;
      let seg = 0, d = 0;
      window.__moving = true;
      const tick = () => {
        requestAnimationFrame(tick);
        if (!window.__moving || g.mode !== 'drive') return;
        let left = step;
        while (left > 0 && seg < pts.length - 1) { const a = pts[seg], q = pts[seg + 1], len = Math.hypot(q[0] - a[0], q[1] - a[1]); if (d + left < len) { d += left; left = 0; } else { left -= len - d; seg++; d = 0; } }
        if (seg >= pts.length - 1) { seg = 0; d = 0; }
        const a = pts[seg], q = pts[seg + 1], len = Math.hypot(q[0] - a[0], q[1] - a[1]) || 1, ux = (q[0] - a[0]) / len, uz = (q[1] - a[1]) / len, c = g.car;
        c.x = a[0] + ux * d; c.z = a[1] + uz * d; c.yaw = Math.atan2(ux, -uz); c.y = c.hy = g.world.heightAt(c.x, c.z); c.vx = c.vy = c.yawRate = 0; c.vyUp = 0;
      };
      tick();
      window.__rec = true;
      return performance.now();
    }, [P, I0, step]);
    await p.waitForTimeout(secs * 1000);
    // START: the car put at the lap's start again
    const before = await p.evaluate(([x, z, yaw]) => { const s = { level: __game.gfx.level, eager: !!__game.gfx.eager, shadows: __game.renderer.shadowMap.enabled }; window.__moving = false; __game.place({ x, z, yaw }); return s; }, [P[I0][0], P[I0][1], yaw0]);
    const tPress = await p.evaluate(() => performance.now());
    await p.waitForTimeout(400);
    await p.waitForFunction(() => !document.querySelector('#getready').classList.contains('show'), null, { timeout: 40000, polling: 100 }).catch(() => {});
    const tReady = await p.evaluate(() => { window.__moving = true; return performance.now(); });
    await p.waitForTimeout(after * 1000);
    const out = await p.evaluate(() => { window.__rec = false; return { fr: __fr, waits: __waits, biggest: __biggest, line: __game.hitches.line, level: __game.gfx.level, shadows: __game.renderer.shadowMap.enabled }; });

    // while driving: frames not under GETTING READY, nor within a second after it
    const fr = out.fr.filter((f) => f[0] >= tDrive);
    let lastReady = -1e9;
    const driving = fr.map((f) => { if (f[3] || !f[6]) lastReady = f[0]; return f[0] - lastReady > 1000; });
    const at = (t) => { let lo = 0, hi = fr.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (fr[m][0] <= t) lo = m; else hi = m - 1; } return lo; };
    let switches = 0, late = 0, mostInDraw = 0, inDrawMP = 0, sentMP = 0;
    for (let i = 1; i < fr.length; i++) {
      // (a rung climbed to or left that changes the shadow setting, or the setting itself changing)
      const rung = (start.shadow[fr[i][1]] ?? 0) !== (start.shadow[fr[i - 1][1]] ?? 0);
      if ((rung || fr[i][2] !== fr[i - 1][2]) && driving[i]) switches++;
      if (!driving[i]) continue;
      if (fr[i][0] - fr[i - 1][0] >= 29) late++;
      mostInDraw = Math.max(mostInDraw, fr[i][5]); inDrawMP += fr[i][5]; sentMP += fr[i][4];
    }
    const w = out.waits.filter(([t]) => t >= tDrive && fr.length && driving[at(t)]);
    return {
      errs, moves, start, before, tookShadows: !before.shadows && out.shadows, readyS: +((tReady - tPress) / 1000).toFixed(1), level: out.level, line: out.line,
      frames: fr.length, drivingS: +(driving.filter(Boolean).length / 60).toFixed(0),
      shadowSwitchesDriving: switches, programsInDrawing: w.filter((x) => x[1] === 'draw').length, programsAhead: w.filter((x) => x[1] === 'ahead').length, programs: w.length,
      mostMPInOneDrawing: +mostInDraw.toFixed(2), inDrawingMP: +inDrawMP.toFixed(1), sentMP: +sentMP.toFixed(1), biggestMP: +(out.biggest / 1e6).toFixed(2), lateFrames: late,
    };
  } finally { await b.close(); }
}

module.exports = { firstMinutes };

if (require.main === module) {
  const arg = Object.fromEntries(process.argv.slice(2).map((a) => { const i = a.indexOf('='); return i < 0 ? [a, ''] : [a.slice(0, i), a.slice(i + 1)]; }));
  firstMinutes({ port: +(arg.port || 5198), secs: +(arg.secs || 75), n: +(arg.n || 18), slow: +(arg.slow ?? 40), city: arg.city || '', q: arg.q || '' }).then((r) => {
    console.log(`a new phone on AUTO: started on level ${r.start.level + 1} of ${r.start.levels}; ${r.moves.join('; ') || 'no rung changed'}`);
    console.log(`while driving (${r.drivingS} s): the shadow setting switched ${r.shadowSwitchesDriving} times; new shader programs ${r.programs}, of them first used inside a drawing ${r.programsInDrawing}; pictures sent ${r.sentMP} MP, of them inside a drawing ${r.inDrawingMP} MP, the most in one ${r.mostMPInOneDrawing} MP; the biggest picture ${r.biggestMP} MP; frames of 29 ms and more ${r.lateFrames}`);
    console.log(`START pressed on level ${r.before.level + 1} (the rung with shadows waiting: ${r.before.eager}): GETTING READY for ${r.readyS} s, shadows ${r.tookShadows ? 'came on under it' : r.before.shadows ? 'were on already' : 'did not come on'}; level ${r.level + 1} at the end`);
    console.log(`the game's own line: ${r.line}`);
    if (r.errs.length) console.log('page errors:', r.errs.slice(0, 5).join(' | '));
  }).catch((e) => { console.error(e); process.exit(1); });
}
