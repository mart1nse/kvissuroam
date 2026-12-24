// Many players online: does the picture hitch?   node tools/crowd-hitch.cjs [n=60] [secs=30] [port=5198] [touch] [top=12] [churn=2]
//                                                 [draw] [dry] [kinds=1] [arrive=1] [q=fin=1] [fly=0.35] [settle=0] [race=30] [onlook] [menu] [slowLink=150] [city=tallinn|parnu|rapla|helsinki] [count]
//
// Martin 2026-11-24: with 55 to 78 online, desktop at 59 FPS and the top level, "late frames 1 per 2 s,
// longest 67 ms". Needs the dev server (npx vite --port 5198). No game server: the page's WebSocket is a fake
// lobby that welcomes n made-up drivers and sends their positions in bundles ten times a second, as the real one
// does (worker/index.js TICK), and keeps the crowd moving the way a full server does: every `churn` seconds one
// driver leaves or another joins in a random car, now and then one changes car, steps into the garage and
// back, or gets a spectator. Drawing is off (as in freeze-profile.cjs), so frames run at 60 a second without
// a graphics card, and our car stands on the race track with the pack around it. A CPU profile runs meanwhile.
// Printed: the gaps between frames, the stretches of over 25 ms in which the page was busy, and what ran in them.
// tools/perf-budget.cjs runs this as its many-players part (crowd()).
// More (Martin 2026-11-25, stutters with 85 to 95 online that his frame times did not show):
//   draw dry   everything is made ready and sent to the graphics card as in play, but the draw calls do nothing, so
//              frames still come 60 a second: printed, the frames that sent pictures, model buffers or new programs
//   kinds=1    everybody starts in one kind of car, and the pack's drivers change to the other kinds one by one:
//              what a kind of car first met while playing costs
//   fly=0.35   our car drives the lap (metres a frame) instead of standing
//   settle=0   record from the moment the car is put down (the first cars of each kind arriving)
//   onlook     with race=N: a race of N under way that we are not in (Martin 2026-11-26: every page follows the
//              racers for the places over their cars)
// and the game's own hitch account (src/hitches.js) at the end.
//   count      (with draw) what the graphics card is given a frame while recording: draw calls and triangles by the
//              picture drawn into (the frame, the sun's shadow, the car's look round ...), and the other players'
//              cars' part of it (Martin, 19 Dec 2026, Rapla with a crowd: "seems a bit hitchy", the card at its limit)
//   arrive=1   nobody is there at first: the n drivers come onto the grid one after another, a second apart, each kind of
//              car among them, and when the last is in, their race starts, us in it (Martin, 23 Dec 2026: a nightly
//              rehearsal of 30 cars arriving at Rapla's KART; q=fin=1 more of the page's address)
//   city=helsinki the crowd on Helsinki Thunder (a hidden city: ?fin=1 is said by itself), laid out twice over as Pärnu's
//   city=rapla the crowd on Rapla's KART lap at the top level with the richer look (its lap is 512 points, about 2 m
//              apart, laid out five times over, the line at point 1700 again)
const { chromium, devices } = require('playwright');
const { stretches } = require('./freeze-profile.cjs');

const CARS = ['impreza', 'f40', 'w201', 'm3', 'cgt', 'audi200', 'enyaq', 'passat', 'rav4', 'bz4x', 'crv', 'mazda6', 'focus', 'lfa', 'murcielago'];   // (the Focus WRC since it went live, 30 Nov; the LFA, 6 Dec; the Murciélago, 8 Dec)

async function crowd({ port = 5198, n = 60, secs = 30, touch = false, churn = 2, draw = false, shot = '', race = 0, onlook = false, slowLink = 0, menu = false, fly = 0, dry = false, settle = -1, kinds = 0, city = '', count = false, arrive = 0, q = '' } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  try {
    const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: draw && !dry ? { width: 480, height: 270 } : { width: 1280, height: 720 } });
    const p = await ctx.newPage();
    const errs = [];
    p.on('pageerror', (e) => errs.push(e.message));
    await p.addInitScript((rpl) => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.name', 'Tester'); if (rpl) localStorage.setItem('kvissuroam.gfx', 'high'); }, city === 'rapla' || city === 'helsinki');
    // shader programs linked while drawing (draw only): when, how long the link and its first check took, and
    // what three.js named it (a phone links them on its own thread only where the browser can, and iPhones
    // cannot: 24 Nov 2026, 172 of 235 phone freezes of 1 s or more drew new shaders, 30+ others online)
    // slowLink: a graphics driver like an iPhone's (draw only): no KHR_parallel_shader_compile, and the first
    // question about a new program (its build, its uniforms, its first use) waits `slowLink` ms for the build
    if (slowLink) await p.addInitScript((ms) => {
      const G = window.WebGL2RenderingContext?.prototype;
      if (!G) return;
      const ext = G.getExtension, sup = G.getSupportedExtensions, built = new WeakSet();
      G.getExtension = function (n) { return n === 'KHR_parallel_shader_compile' ? null : ext.call(this, n); };
      G.getSupportedExtensions = function () { return (sup.call(this) || []).filter((n) => n !== 'KHR_parallel_shader_compile'); };
      window.__waits = []; Error.stackTraceLimit = 40;
      // (where each wait came: inside the drawing of a frame, or ahead in the game's own first use, src/warm.js)
      const wait = (prog) => {
        if (!prog || built.has(prog)) return;
        built.add(prog);
        const st = new Error().stack || '', where = /useFirsts/.test(st) ? 'ahead' : /\.render \(|at render /.test(st) ? 'draw' : 'other';
        const t = performance.now(); while (performance.now() - t < ms);
        __waits.push([t, where, prog]);
      };
      for (const k of ['getProgramParameter', 'getProgramInfoLog', 'getActiveUniform', 'getUniformLocation', 'getActiveAttrib', 'getAttribLocation', 'useProgram']) {
        const f = G[k];
        G[k] = function (prog, ...a) { wait(prog); return f.call(this, prog, ...a); };
      }
    }, slowLink);
    await p.addInitScript(() => {
      window.__links = [];
      const G = window.WebGL2RenderingContext?.prototype;
      if (!G) return;
      const link = G.linkProgram;
      G.linkProgram = function (prog) {
        let name = '?';
        try { for (const sh of this.getAttachedShaders(prog) || []) { const m = (this.getShaderSource(sh) || '').match(/#define SHADER_NAME (\S+)/); if (m) { name = m[1]; break; } } } catch {}
        __links.push([performance.now(), name]);
        return link.call(this, prog);
      };
    });
    await p.addInitScript(require('./freeze-fly.cjs'));
    // dry: everything is prepared and sent to the graphics card as in play (programs, pictures, buffers), but the
    // draw calls themselves do nothing, so that without a graphics card the frames still come 60 a second
    if (dry) await p.addInitScript(() => {
      const G = window.WebGL2RenderingContext?.prototype;
      if (!G) return;
      for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {};
    });
    // what each frame sends to the graphics card (draw only): pictures (megapixels), buffers (MB), new programs
    await p.addInitScript(() => {
      const cur = (window.__cur = { px: 0, buf: 0, link: 0, tex: 0 });
      window.__gl = [];
      const G = window.WebGL2RenderingContext?.prototype;
      if (!G) return;
      const wrap = (name, fn) => { const o = G[name]; G[name] = function (...a) { fn(a); return o.apply(this, a); }; };
      const size = (a, k) => { const s = a[a.length - 1]; if (a.length >= 9 && typeof a[k] === 'number' && typeof a[k + 1] === 'number') return a[k] * a[k + 1]; return s && s.width ? (s.videoWidth || s.width) * (s.videoHeight || s.height) : 0; };
      wrap('texImage2D', (a) => { cur.tex++; cur.px += a.length >= 9 ? a[3] * a[4] : size(a, 0); });
      wrap('texSubImage2D', (a) => { cur.tex++; cur.px += a.length >= 9 ? a[4] * a[5] : size(a, 0); });
      wrap('texStorage2D', (a) => { cur.px += 0; });
      wrap('bufferData', (a) => { cur.buf += (a[1] && a[1].byteLength) || (typeof a[1] === 'number' ? a[1] : 0); });
      wrap('bufferSubData', (a) => { cur.sub = (cur.sub || 0) + ((a[2] && a[2].byteLength) || 0); });
      wrap('linkProgram', () => { cur.link++; });
    });
    await p.addInitScript(() => {
      const raf = window.requestAnimationFrame.bind(window);
      window.__fr = [];
      // long animation frames (Chrome): how much of each went to scripts and how much to the page's style and
      // layout, and which scripts (invoker, function, source)
      window.__loaf = [];
      try {
        new PerformanceObserver((l) => {
          if (!window.__rec) return;
          for (const e of l.getEntries()) {
            __loaf.push({ dur: Math.round(e.duration), block: Math.round(e.blockingDuration), render: Math.round(e.startTime + e.duration - e.renderStart), style: Math.round(e.startTime + e.duration - e.styleAndLayoutStart),
              scripts: e.scripts.map((x) => ({ inv: x.invoker, fn: x.sourceFunctionName, src: (x.sourceURL || '').replace(/^https?:\/\/[^/]+\//, '').replace(/\?.*/, '') + ':' + x.sourceCharPosition, dur: Math.round(x.duration), layout: Math.round(x.forcedStyleAndLayoutDuration) })) });
          }
        }).observe({ type: 'long-animation-frame', buffered: false });
      } catch { /* not in this browser */ }
      window.requestAnimationFrame = (f) => raf((ts) => {
        const t0 = performance.now(); f(ts);
        if (window.__rec && f.name === 'frame') __fr.push([t0, performance.now() - t0]);
        const c = window.__cur;
        if (c && f.name === 'frame') { if (window.__rec && (c.px > 20000 || c.buf > 100000 || c.link)) __gl.push([Math.round(t0), +(c.px / 1e6).toFixed(2), +(c.buf / 1e6).toFixed(2), c.link, +((c.sub || 0) / 1e6).toFixed(2)]); c.px = c.buf = c.link = c.tex = c.sub = 0; }
      });
    });
    // (city=tallinn: the crowd on Tallinn's lap, Pirita-Kose, whose start is its first point: the list is turned so that
    // the start sits where Toomemägi's does, at point 1700)
    // (city=parnu: Pärnu's Audru circuit, ?audru=1, 9 Dec 2026. Its lap is 1585 points, so the list is laid out twice
    // over, turned the same way: the line at point 1700 again)
    const TLN = city === 'tallinn', PRN = city === 'parnu', RPL = city === 'rapla', HEL = city === 'helsinki', RIX = city === 'riga';
    let P = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, TLN ? '../src/race/pirita.json' : PRN ? '../src/race/audru.json' : RPL ? '../src/race/rapla.json' : HEL ? '../src/race/thunder.json' : RIX ? '../src/race/bikernieki.json' : '../src/race/track.json'))).pts;
    if (TLN) P = [...P.slice(-1700), ...P.slice(0, -1700)];
    if (PRN || RPL || HEL || RIX) { const Q = P, n = Q.length; P = Array.from({ length: (RPL ? 5 : 2) * n }, (_, i) => Q[(((i - 1700) % n) + n) % n]); }
    await p.addInitScript(([P, N, CARS, CHURN, RACE, KINDS, ONLOOK, ARRIVE]) => {
      const I0 = 1700;
      let seq = 0;
      const bots = [];
      const STRIDE = [7, 5, 11, 13].find((k) => CARS.length % k) || 1;
      const mk = (k) => {
        const id = `bot${seq++}`;
        // a pack around us (16 to 130 m), the rest spread round the lap
        // (arrive: all of them on the grid behind and ahead of us, two abreast, some 5 m a row)
        const pack = ARRIVE > 0 || k < 8, at = ARRIVE ? 2 + (k >> 1) * 2.5 : pack ? 8 + k * 7 : Math.round(Math.random() * (P.length - 120)) + 60;
        // (kinds: everybody starts in the first `kinds` kinds of car, and the others arrive one by one in the pack
        // as its drivers change cars: what a kind of car first met while playing costs)
        // (each with a number plate of their own, 25 Nov: a picture per car on the page)
        // (STRIDE: the drivers go through the kinds in steps of 7, so every kind is there from the start; with 14 kinds,
        // the LFA added on 6 Dec, steps of 7 gave all sixty one of two kinds, and the other twelve arrived one by one
        // inside the measured half minute, each sending its pictures to the graphics card then: a step with no
        // factor in common with the number of kinds, 7 as long as that holds)
        return { id, name: `Driver${String(seq).padStart(3, '0')}`, car: CARS[(seq * STRIDE) % (KINDS || CARS.length)], pl: `${String(100 + (seq % 900))} ÄBC`, w: 'map', pack, at, speed: ARRIVE ? 0 : pack ? 6 : 12 + (seq % 5) * 3, ph: Math.random() * 6 };
      };
      for (let k = 0; k < N; k++) bots.push(mk(k));
      const pub = (o) => ({ id: o.id, name: o.name, car: o.car, pl: o.pl, w: o.w });
      class FakeWS {
        constructor() {
          this.readyState = 0;
          window.__fakeWs = this;
          // (arrive: who has come so far, a list a socket: the dev server's own page opens one too and is given this fake;
          // window.__come lets them start coming, once the test is recording)
          const here = [];
          setTimeout(() => {
            this.readyState = 1;
            this.onopen?.();
            const msg = (m) => this.onmessage?.({ data: JSON.stringify(m) });
            msg({ t: 'welcome', id: 'me', players: ARRIVE ? [] : bots.map(pub) });
            const t0 = performance.now();
            let lastChurn = 0, step = 0;
            this.timer = setInterval(() => {
              const t = (performance.now() - t0) / 1000;
              const g = window.__game;
              const out = [];
              if (ARRIVE && window.__come) {
                this.c0 ??= t;
                while (here.length < N && t - this.c0 > here.length * ARRIVE) { const o = bots[here.length]; here.push(o); msg({ t: 'join', ...pub(o) }); }
                // (the last is in: three seconds on, their race, its lights out eight seconds later)
                if (here.length === N && !this.raced && t - this.c0 > N * ARRIVE + 3) {
                  this.raced = true;
                  const g = Date.now() + 8000;
                  msg({ t: 'race', r: { id: 1, on: true, seed: 1, tGrid: Date.now(), tGreen: g, racers: [{ id: 'me', name: 'Tester', car: 'm3' }, ...here.map((o) => ({ id: o.id, name: o.name, car: o.car }))], vote: { kind: 'none', ids: [], need: 1 } } });
                }
              }
              for (const o of ARRIVE ? here : bots) {
                if (o.w !== 'map') continue;
                const f = ARRIVE ? I0 + o.at : o.pack ? I0 + o.at + 6 + 5 * Math.sin(t * 0.25 + o.ph) : I0 + o.at + (t * o.speed) / 2.045;
                const i = Math.floor(f) % P.length, j = (i + 1) % P.length, u = f - Math.floor(f);
                const x = P[i][0] + (P[j][0] - P[i][0]) * u, z = P[i][1] + (P[j][1] - P[i][1]) * u;
                const yaw = Math.atan2(P[j][0] - P[i][0], -(P[j][1] - P[i][1])), side = ARRIVE ? (bots.indexOf(o) & 1 ? 2 : -2) : ((o.at % 3) - 1) * 2.5;
                const y = g?.world?.heightAt ? g.world.heightAt(x, z) : 0;
                // (the pack slides now and then, as people do: tyre marks, smoke and squeal for their cars)
                const sl = !ARRIVE && o.pack && Math.sin(t * 0.7 + o.ph * 3) > 0.4 ? 1 : 0;
                out.push([o.id, [x + Math.cos(yaw) * side, z + Math.sin(yaw) * side, y, yaw, 0, 0, Math.sin(yaw) * o.speed, -Math.cos(yaw) * o.speed, 0.1 * sl, 0, 0, 0, 0.6 + 0.4 * sl, 0, 4000 + 2500 * sl, 3 * sl, 0.3 * sl, 0.8 * sl, 0.4 * sl, 0.9 * sl, 4, Date.now() % 60000], 20]);
              }
              msg({ t: 'S', b: out });
              // a race vote filling up, one vote a second, then over (each vote changes every row's mark in the list)
              // or (race=N) a race of N under way, us in it (onlook: not), as the server tells it: started 10 s ago
              if (RACE && !ARRIVE && !this.raced) {
                this.raced = true;
                const g = Date.now() - 10000;
                const racers = [...(ONLOOK ? [] : [{ id: 'me', name: 'Tester', car: 'm3' }]), ...bots.slice(0, RACE - (ONLOOK ? 0 : 1)).map((o) => ({ id: o.id, name: o.name, car: o.car }))];
                msg({ t: 'race', r: { id: 1, on: true, seed: 1, tGrid: g - 10000, tGreen: g, racers, vote: { kind: 'none', ids: [], need: 1 } } });
              }
              const vt = Math.floor(t) % 20;
              if (!RACE && !ARRIVE && vt !== this.vt) {
                this.vt = vt;
                const ids = vt < 12 ? bots.slice(0, vt).map((o) => o.id) : [];
                msg({ t: 'race', r: { id: 1, on: false, racers: [], vote: { kind: ids.length ? 'start' : 'none', ids, need: 12 } } });
              }
              // a full server: people come and go, change cars, step into the garage, get watched
              if (CHURN > 0 && !ARRIVE && t - lastChurn >= CHURN) {
                lastChurn = t; step++;
                const r = step % 4;
                if (r === 0 || r === 2) {       // one leaves, another joins (the pack stays a pack)
                  const k = 8 + Math.floor(Math.random() * (bots.length - 8));
                  const gone = bots[k];
                  msg({ t: 'leave', id: gone.id });
                  const nb = mk(k); if (!KINDS) nb.car = CARS[Math.floor(Math.random() * CARS.length)];
                  bots[k] = nb;
                  msg({ t: 'join', ...pub(nb) });
                } else if (r === 1) {           // someone changes car
                  const o = KINDS ? bots[this.nk = ((this.nk ?? -1) + 1) % 8] : bots[Math.floor(Math.random() * bots.length)];
                  o.car = KINDS ? CARS[(KINDS + (this.nc = (this.nc ?? -1) + 1)) % CARS.length] : CARS[(CARS.indexOf(o.car) + 1 + Math.floor(Math.random() * 5)) % CARS.length];
                  msg({ t: 'car', id: o.id, car: o.car });
                  // and someone else their plate (a new picture for that car)
                  const q = bots[Math.floor(Math.random() * 8)];
                  q.pl = `${String(100 + Math.floor(Math.random() * 900))} XYZ`;
                  msg({ t: 'plate', id: q.id, pl: q.pl });
                } else {                        // into the garage and back, or a spectator
                  const o = bots[8 + Math.floor(Math.random() * (bots.length - 8))];
                  o.w = o.w === 'map' ? 'garage' : 'map';
                  msg({ t: 'at', id: o.id, w: o.w });
                  msg({ t: 'wn', id: bots[Math.floor(Math.random() * bots.length)].id, n: step % 3 });
                }
              }
            }, 100);
          }, 300);
        }
        send() {}
        close() { clearInterval(this.timer); this.readyState = 3; }
      }
      window.WebSocket = FakeWS;
    }, [P, n, CARS, churn, race, kinds, onlook, arrive]);
    await p.goto(`http://localhost:${port}/${TLN ? '?city=tallinn' : PRN ? '?audru=1&city=parnu' : RPL ? '?city=rapla&nointro' : HEL ? '?fin=1&city=helsinki&nointro' : RIX ? '?riga=1&city=riga&nointro' : ''}${q ? `${TLN || PRN || RPL || HEL || RIX ? '&' : '?'}${q}` : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    const I0 = 1700, yaw0 = Math.atan2(P[I0 + 1][0] - P[I0][0], -(P[I0 + 1][1] - P[I0][1]));
    // menu: as a player comes in, the menu's warm-up frames first, then DRIVE where the game puts the car
    if (menu) {
      await p.waitForFunction(() => __game.warm >= 20, null, { timeout: 120000 });
      await p.waitForTimeout(3000);
      await p.evaluate(() => { window.__drive0 = performance.now(); __game.startDriving(); });
    } else await p.evaluate(async ([x, z, yaw, draw]) => { if (!draw) __game.renderer.render = () => {}; window.__drive0 = performance.now(); window.__progs0 = __game.renderer.info.programs?.length || 0; __game.startDriving(); await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, [P[I0][0], P[I0][1], yaw0, draw]);
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
    // the place built and the first cars of each kind made (worker build, warm-up)
    // (settle: seconds to wait instead, 0 to see the first cars of each kind arrive)
    await p.waitForTimeout(settle >= 0 ? settle * 1000 : touch ? 25000 : 20000);
    // (and the place around has finished building, so what is left to see is the other players)
    if (settle < 0) {
      await p.waitForFunction(() => !__game.jobs?.pending && !__game.warmer?.waiting, null, { timeout: 60000, polling: 500 }).catch(() => {});
      await p.waitForTimeout(2000);
    }
    const cdp = await ctx.newCDPSession(p);
    await cdp.send('Profiler.enable');
    await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
    await cdp.send('Profiler.start');
    const linksBefore = await p.evaluate(() => __links.length);
    const tStart = await p.evaluate(() => { window.__rec = true; window.__come = true; return performance.now(); });
    // fly: our car drives the lap from where it stands, `fly` metres a frame, the crowd all round the lap
    if (fly) await p.evaluate(([P, I0, step]) => { __fly([...P.slice(I0), ...P.slice(0, I0)], step); }, [P, I0, fly]);
    // (count: every piece three.js draws while recording, by the picture it goes into and whether it is another player's car)
    if (count) await p.evaluate(() => {
      const R = __game.renderer, by = (window.__by = new Map());
      window.__nf = 0;
      const tick = () => { if (!window.__rec) return; __nf++; requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
      const draw = R.renderBufferDirect;
      R.renderBufferDirect = function (cam, sc, geo, mat, obj, grp) {
        if (window.__rec) {
          const t = R.getRenderTarget();
          let car = false;
          for (let q = obj; q && !car; q = q.parent) car = !!q.userData?.remoteCar;
          const into = !t ? 'screen' : `${t.isWebGLCubeRenderTarget ? 'cube ' : ''}${t.width}x${t.height}`;
          const k = `${mat.isMeshDepthMaterial || mat.isMeshDistanceMaterial ? 'shadow ' : ''}${into}${car ? ' · other cars' : ''}`;
          const n = Math.min(geo.index ? geo.index.count : geo.attributes.position?.count || 0, geo.drawRange.count) / 3;
          const e = by.get(k) || by.set(k, [0, 0]).get(k);
          e[0]++; e[1] += n * (obj.isInstancedMesh ? obj.count : geo.isInstancedBufferGeometry ? geo.instanceCount : 1);
        }
        return draw.call(this, cam, sc, geo, mat, obj, grp);
      };
    });
    await p.waitForTimeout(secs * 1000);
    const drawn = count ? await p.evaluate(() => ({ frames: __nf, by: [...__by] })) : null;
    const { profile } = await cdp.send('Profiler.stop');
    if (shot) await p.screenshot({ path: shot });
    const { fr, online, loaf, links, t0, progs, waits, gl, hitches } = await p.evaluate(() => { window.__rec = false; if (window.__flyStat) __flyStat.done = true; return { fr: __fr, gl: window.__gl || [], hitches: __game.hitches ? { ...__game.hitches.recent, line: __game.hitches.line } : null, online: __game.mp().count, loaf: __loaf, links: __links, t0: window.__drive0 || 0, waits: (window.__waits || []).map(([t, w, g]) => { const q = (__game.renderer.info.programs || []).find((x) => x.program === g); return [t, w, q ? `${q.name || ''} ${String(q.cacheKey).split(',').filter((x) => x && x !== 'false' && x !== 'undefined' && x !== '0').slice(0, 3).join(' ')} ${String(q.cacheKey).slice(-60).replace(/\s+/g, ' ')}` : '(gone)']; }),
      progs: (__game.renderer.info.programs || []).slice(window.__progs0 || 0).map((q) => [q.name, q.cacheKey.split(',').filter((x) => x && x !== 'false' && x !== 'undefined' && x !== '0').slice(0, 40).join(' ')]) }; });
    return { drawn, errs, fr, profile, tStart, online, secs, loaf, links, linksBefore, t0, progs, waits, gl, hitches };
  } finally { await b.close(); }
}

// the online code's part of a busy stretch: the player list, the other cars (positions, copies, name tags, the
// minimap's arrows), their sounds and tyre marks
const ONLINE = /src\/net\/|src\/race\/racemode|updateRemotes|updateOthers|setOverlay|playerArrow/;
const onlineMs = (r) => { let t = 0; for (const [k, v] of r.by) if (ONLINE.test(k)) t += v; return t / 1000; };

// gaps between frames, busy stretches and the short hitches, as freeze-profile.cjs counts them for a drive
function summarise({ fr, profile, secs }) {
  const all = stretches(profile);
  const on = all.map(onlineMs);
  const gaps = [];
  for (let i = 1; i < fr.length; i++) gaps.push(fr[i][0] - fr[i - 1][0]);
  const runs = all;
  const busy = runs.filter((r) => r.dur > 25000);
  const longest = busy.reduce((a, r) => Math.max(a, r.dur), 0) / 1000;
  const sorted = [...gaps].sort((a, b) => a - b);
  return {
    frames: fr.length, secs,
    over33: gaps.filter((g) => g > 33).length, over50: gaps.filter((g) => g > 50).length,
    longestGap: Math.round(sorted[sorted.length - 1] || 0), p99: Math.round(sorted[Math.floor(sorted.length * 0.99)] || 0),
    busy25: busy.length, busyLongest: Math.round(longest), profileOk: runs.ok,
    // (stretches in which the online code alone kept the page for over 5 ms, and its most in one stretch)
    online5: on.filter((x) => x > 5).length, onlineMax: +Math.max(0, ...on).toFixed(1),
    onlineMsPerFrame: +(on.reduce((a, x) => a + x, 0) / (fr.length || 1)).toFixed(2),
    frameMsAvg: +(fr.reduce((a, f) => a + f[1], 0) / (fr.length || 1)).toFixed(2),
  };
}

// what ran in the busy stretches, in all (top functions by time)
function report({ profile }, top = 12) {
  const runs = stretches(profile).filter((r) => r.dur > 25000);
  const by = new Map();
  for (const r of runs) for (const [k, v] of r.by) by.set(k, (by.get(k) || 0) + v);
  const lines = [...by].sort((a, b) => b[1] - a[1]).slice(0, top).map(([k, v]) => `  ${(v / 1000).toFixed(0).padStart(5)} ms  ${k}`);
  const each = runs.sort((a, b) => b.dur - a.dur).slice(0, 6).map((r) => `  ${(r.dur / 1000).toFixed(0)} ms: ${[...r.by].sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => `${k} ${(v / 1000).toFixed(0)}`).join(' | ')}`);
  const onl = stretches(profile).filter((r) => onlineMs(r) > 5).sort((a, b) => onlineMs(b) - onlineMs(a)).slice(0, 6)
    .map((r) => `  ${onlineMs(r).toFixed(1)} ms of ${(r.dur / 1000).toFixed(1)}: ${[...r.by].filter(([k]) => ONLINE.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => `${k} ${(v / 1000).toFixed(1)}`).join(' | ')}`);
  return `the online code over 5 ms in one stretch:\n${onl.join('\n')}\nbusy stretches over 25 ms, by what ran in them:\n${lines.join('\n')}\nlongest ones:\n${each.join('\n')}`;
}

module.exports = { crowd, summarise, report };

if (require.main === module) {
  const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
  (async () => {
    const r = await crowd({ city: arg('city', ''), port: +arg('port', 5198), n: +arg('n', 60), secs: +arg('secs', 30), touch: process.argv.includes('touch'), churn: +arg('churn', 2), draw: process.argv.includes('draw'), shot: arg('shot', ''), race: +arg('race', 0), onlook: process.argv.includes('onlook'), slowLink: +arg('slowLink', 0), menu: process.argv.includes('menu'), fly: +arg('fly', 0), dry: process.argv.includes('dry'), settle: +arg('settle', -1), kinds: +arg('kinds', 0), count: process.argv.includes('count'), arrive: +arg('arrive', 0), q: arg('q', '') });
    if (r.errs.length) console.log('PAGE ERRORS', r.errs.slice(0, 5));
    if (r.drawn) {
      const f = r.drawn.frames || 1;
      let c = 0, t = 0, oc = 0, ot = 0;
      console.log(`what the card was given a frame (${r.drawn.frames} frames): draw calls, thousand triangles, into`);
      for (const [k, [n, tri]] of r.drawn.by.sort((a, b) => b[1][1] - a[1][1])) {
        c += n; t += tri; if (k.includes('other cars')) { oc += n; ot += tri; }
        console.log(`  ${(n / f).toFixed(1).padStart(6)} ${(tri / f / 1000).toFixed(1).padStart(7)}  ${k}`);
      }
      console.log(`  in all ${(c / f).toFixed(0)} calls, ${(t / f / 1000).toFixed(0)} thousand triangles; the other cars ${(oc / f).toFixed(0)} and ${(ot / f / 1000).toFixed(0)}`);
    }
    console.log(JSON.stringify({ online: r.online, ...summarise(r) }));
    console.log(report(r, +arg('top', 12)));
    if (r.hitches) console.log(`the game's own hitch account (src/hitches.js): ${r.hitches.line || 'nothing yet'}`);
    if (r.gl?.length) {
      console.log(`frames that sent something to the graphics card: ${r.gl.length} (at ms, pictures MP, buffers MB, new programs, buffer updates MB)`);
      for (const g of [...r.gl].sort((a, b) => (b[1] + b[2] + b[3]) - (a[1] + a[2] + a[3])).slice(0, 25)) console.log('  ' + JSON.stringify(g));
      console.log(`  in all: pictures ${r.gl.reduce((a, g) => a + g[1], 0).toFixed(1)} MP, buffers ${r.gl.reduce((a, g) => a + g[2], 0).toFixed(1)} MB, programs ${r.gl.reduce((a, g) => a + g[3], 0)}`);
    }
    const lf = r.loaf.filter((e) => e.dur > 33).sort((a, b) => b.dur - a.dur);
    console.log(`long animation frames over 33 ms: ${lf.length}`);
    for (const e of lf.slice(0, +arg('loaf', 8))) console.log(`  ${e.dur} ms (render ${e.render}, style+layout ${e.style}): ${e.scripts.filter((x) => x.dur >= 2).map((x) => `${x.inv} ${x.fn} ${x.src} ${x.dur}${x.layout ? ` [forced layout ${x.layout}]` : ''}`).join(' | ')}`);
  })().catch((e) => { console.error(e); process.exit(1); });
}
