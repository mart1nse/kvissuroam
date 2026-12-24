// A lap DRIVEN, not flown: the game's own frame with its physics, its keys held by a robot, every frame drawn
// (19 Dec 2026, the night's pass over Rapla's spray, drift score and halos: `drawn-lap.cjs` flies the camera along a
// line, so nothing that the car's own driving sets off ever ran in a test: the wheels' spray and wake, tyre smoke and
// marks, the drift score's counter and pool of light, the wet car, the bridge's glass).
//
//   node tools/driven-lap.cjs [q=rapla=1&city=rapla] [route=sm] [secs=75] [touch] [slow=4] [car=m3] [port=5198]
//        [json=out.json] [prof=out.cpuprofile] [w=640 h=360] [weigh] [slide=0] [gfx=high] [from=metres] [twice]
//
// `from`: start that many metres along the lap's line (not just before its line). `twice` (ChatGPT's mailbox note of 21 Dec
// 2026, Hämeenlinna: "Drive the same bridge and underpass route twice, record p99 frame time"): half `secs` from `from`,
// then the car put back there and the other half again on the same page; the frame figures are given for each pass, the
// first a cold one (nothing of the stretch built or sent before), the second warm.
//
// The clock: this machine draws in software, a frame of the scene takes a fifth of a second and more. The time spent
// inside `renderer.render` and between frames is taken out of `performance.now` (2 ms a drawing and 22 ms a frame are
// left in), so the game reads frames of its own code's length plus some 30 ms (30 frames a second): it drives at its real pace and its work
// queue, warmer and graphics level behave as on a computer with a card. `slow=4` makes the processor four times slower
// (an old laptop's, a cheap phone's): the game's own code takes four times as long by that clock.
//
// The robot: holds the throttle and steers by keys (the game's own keyboard steering) at a point of the lap's line
// ahead, lifts where the line bends; with `slide` (default on) it keeps its foot down out of bends, so a rear-driven
// car slides and the drift score counts.
//
// Says: (1) the game's own time a frame (median, 95 %, the longest, frames over 8 / 16 / 33 ms and what the longest
// did), (2) shader programs linked, pictures and big buffers sent INSIDE a drawing while driving (0 programs and 0
// pictures wanted), (3) where the page's own code spent its time (the processor's profile, by function, three.js
// apart), (4) memory made a frame and who made it (the collector's work), (5) layouts and style recalculations a
// frame (HTML that changes while driving), (6) what the car did (m driven, s sliding, s on wet, drift points), so a
// run that drove nothing is seen as such.
// Exit code 1 on a program or a picture inside a drawing, or a page error.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };

async function drivenLap({ port = 5198, q = 'rapla=1&city=rapla', route = '', secs = 75, touch = false, slow = 1, car = 'm3', w = 640, h = 360, prof = '', slide = true, gfx = 'high', weigh = false, from = -1, twice = false } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--js-flags=--expose-gc', '--enable-precise-memory-info'] });
  const errors = [];
  let r;
  try {
    const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: w, height: h } });
    await ctx.addInitScript(([t, c, g]) => { localStorage.setItem('kvissuroam.car', c); if (!t && g) localStorage.setItem('kvissuroam.gfx', g); }, [touch, car, gfx]);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => { errors.push(e.message); console.log('PAGE ERROR', e.message); });
    await p.addInitScript(() => {
      window.__log = []; window.__n = 0; window.__fr = []; Error.stackTraceLimit = 60;
      const raf = window.requestAnimationFrame.bind(window);
      const real = performance.now.bind(performance);
      let skipped = 0, end = real();
      window.__skip = (ms) => { skipped += ms; };
      window.__real = real;
      performance.now = () => real() - skipped;
      window.__progs = new Set();
      window.requestAnimationFrame = (f) => raf(() => {
        if (f.name !== 'frame') return f(performance.now());
        const gap = real() - end; if (gap > 22) skipped += gap - 22;
        // (a computer's frame builds after its picture, in a task of its own, src/buildroom.js: that time is the frame's too)
        if (window.__rec && __fr.length) __fr[__fr.length - 1] = Math.max(__fr[__fr.length - 1], __game.lastFrame?.all || 0);
        if (window.__bot) window.__bot();
        const t0 = performance.now();
        f(t0);
        const ms = performance.now() - t0;
        end = real();
        if (window.__rec) { __fr.push(ms); __n++; }
      });
      const GL = WebGL2RenderingContext.prototype;
      const stack = () => {
        const st = (new Error().stack || '').split('\n').slice(3);
        const draw = st.some((l) => /drawScene|reflect\.js|look\.js|watermirror\.js/.test(l));
        const src = st.filter((l) => /\/src\//.test(l)).slice(0, 3).map((l) => (l.match(/\/src\/([^?:]+)(?:\?[^:]*)?:(\d+)/) || []).slice(1).join(':')).join(' < ');
        return [draw, src];
      };
      const wrap = (name, fn) => { const o = GL[name]; GL[name] = function (...a) { if (window.__rec) fn(a); return o.apply(this, a); }; };
      const area = (a, k) => { const s = a[a.length - 1]; return typeof a[k] === 'number' && typeof a[k + 1] === 'number' && a.length >= 9 ? [a[k], a[k + 1]] : s && s.width ? [s.videoWidth || s.width, s.videoHeight || s.height] : [0, 0]; };
      const tex = (a, k) => { if (a[1] !== 0) return; const [w, h] = area(a, k); if (w * h < 2e4) return; const [d, s] = stack(); __log.push([__n, 'picture', `${w}x${h}`, d, s, window.__lastObj || '']); };
      wrap('texImage2D', (a) => tex(a, 3));
      wrap('texSubImage2D', (a) => tex(a, 4));
      wrap('compressedTexImage2D', (a) => tex(a, 3));
      wrap('bufferData', (a) => { const nb = typeof a[1] === 'number' ? a[1] : a[1]?.byteLength || 0; if (nb < 30e3) return; const [d, s] = stack(); __log.push([__n, 'buffer', Math.round(nb / 1024) + ' KB', d, s, nb]); });
      wrap('bufferSubData', (a) => { const nb = a.length >= 5 && a[4] ? a[4] * (a[2].BYTES_PER_ELEMENT || 1) : a[2]?.byteLength || 0;   // (a part of a list: only its length is sent)
        if (nb < 30e3) return; const [d, s] = stack(); __log.push([__n, 'buffer', Math.round(nb / 1024) + ' KB (part)', d, s, nb]); });
      wrap('linkProgram', () => { const [d, s] = stack(); __log.push([__n, 'program', '', d, s, window.__lastObj || '']); });
    });
    await p.goto(`http://127.0.0.1:${port}/?nointro${weigh ? '' : '&aatest'}${q ? '&' + q : ''}`, { timeout: 240000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
    const pts = route === 'sm'
      ? await p.evaluate(async () => (await import('/src/race/raplasm.json')).default.pts.map((q) => [q[0], q[1]]))
      : await p.evaluate(() => __game.race().track.P.map((q) => [q[0], q[1]]));
    await p.evaluate((f) => { window.__from = f; }, from);
    await p.evaluate(async ([P, route, weigh]) => {
      const g = __game, R = g.renderer, rb = R.renderBufferDirect.bind(R);
      // (`weigh`: the software card's time for each kind of piece, a finish before and after its drawing, every 12th frame:
      // no card's real time, but what is heavy for this one (pixels blended over each other most of all) is heavy for any)
      const gl = R.getContext(), W = window.__weigh = new Map(), px = new Uint8Array(4); window.__weighN = 0; let wf = -1;
      R.renderBufferDirect = (cam, sc, geo, mat, obj, grp) => {
        let top = obj; while (top.parent && top.parent !== g.scene) top = top.parent;
        window.__lastObj = `${top.name || top.type}/${obj.name || obj.type}/${mat.name || mat.type}`;
        if (!weigh || !window.__rec || window.__n % 12) return rb(cam, sc, geo, mat, obj, grp);
        if (wf !== window.__n) { wf = window.__n; window.__weighN++; }
        // (reading a pixel back is what waits for the card here: gl.finish returns at once)
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const t = __real();
        const v = rb(cam, sc, geo, mat, obj, grp);
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        const k = `${mat.transparent ? 'blended' : 'solid  '} ${top.name || top.type}/${obj.name || obj.type}/${mat.name || mat.type}${obj.isPoints ? ' (points)' : ''}`, e = W.get(k) || [0, 0];
        e[0] += __real() - t; e[1]++; W.set(k, e);
        return v;
      };
      // (the software card's time out of the clock: 2 ms a drawing left in)
      const rr = R.render.bind(R);
      R.render = (...a) => { const t = __real(); const v = rr(...a); const d = __real() - t; if (d > 2) __skip(d - 2); return v; };
      g.startDriving();
      if (route === 'sm') document.querySelector('[data-act="track-rx"]')?.click();
      let s0 = P.length - 12;
      if (window.__from >= 0) for (let k = 1, d = 0; k < P.length; k++) { d += Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]); if (d >= window.__from) { s0 = k; break; } }
      window.__s0 = s0;
      const a = P[s0], c = P[(s0 + 2) % P.length];
      await g.world.loadAround(a[0], a[1], 260);
      g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) });
    }, [pts, route, weigh]);
    await p.waitForTimeout(20000);
    const cdp = await ctx.newCDPSession(p);
    if (slow > 1) await cdp.send('Emulation.setCPUThrottlingRate', { rate: slow });
    await cdp.send('Performance.enable');
    const met = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map((m) => [m.name, m.value]));
    await cdp.send('Profiler.enable');
    await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
    await cdp.send('HeapProfiler.enable');
    // the robot, each frame before the game's own
    await p.evaluate(([P, slide]) => {
      const g = __game, car = g.car, N = P.length;
      const held = {};
      // (a held key is said again each frame: GETTING READY and a lost focus let go of every key)
      const key = (code, on) => { if (!on && !held[code]) return; held[code] = on; window.dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', { code, key: code, bubbles: true, repeat: true })); };
      const curv = (i) => { const a = P[(i - 4 + N) % N], b = P[i % N], c = P[(i + 4) % N]; let d = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]); while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return Math.abs(d) / (Math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6); };
      let i = 0, best = 1e9;
      for (let k = 0; k < N; k++) { const d = Math.hypot(P[k][0] - car.x, P[k][1] - car.z); if (d < best) { best = d; i = k; } }
      const S = window.__stat = { m: 0, slide: 0, wet: 0, off: 0, stuck: 0, resets: 0, vmax: 0, lx: car.x, lz: car.z, t: performance.now() };
      window.__bot = () => {
        const now = performance.now(), dt = Math.min(0.1, (now - S.t) / 1000); S.t = now;
        for (let k = 0; k < 12; k++) { const j = (i + 1) % N; if (Math.hypot(P[j][0] - car.x, P[j][1] - car.z) < Math.hypot(P[i][0] - car.x, P[i][1] - car.z)) i = j; else break; }
        const off = Math.hypot(P[i][0] - car.x, P[i][1] - car.z);
        const v = Math.hypot(car.vx || 0, car.vy || 0);
        S.m += Math.hypot(car.x - S.lx, car.z - S.lz); S.lx = car.x; S.lz = car.z; S.vmax = Math.max(S.vmax, v);
        if (Math.abs(car.vy || 0) > 2.5) S.slide += dt;
        if (off > 9) S.off += dt;
        // (stuck against something or far off the line: put back on it)
        S.stuck = v < 1.2 || off > 16 ? S.stuck + dt : 0;
        if (S.stuck > 8) { const a = P[i], c = P[(i + 2) % N]; g.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }); S.stuck = 0; S.resets++; return; }
        let sp = 34;
        for (let j = 0; j < 44; j += 2) sp = Math.min(sp, Math.sqrt((slide ? 9.5 : 6) / Math.max(curv(i + j), 1e-3) + 2 * 5 * j));
        const la = 3 + Math.round(v * 0.35), t = P[(i + la) % N];
        let d = Math.atan2(t[0] - car.x, -(t[1] - car.z)) - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
        key('ArrowLeft', d < -0.06); key('ArrowRight', d > 0.06);
        key('ArrowUp', v < sp); key('ArrowDown', v > sp + 3);
        S.dbg = { rpm: Math.round(car.rpm), gear: car.gear, sp: +sp.toFixed(1), d: +d.toFixed(2), i, off: +off.toFixed(1), up: !!held.ArrowUp, dt: +dt.toFixed(3), mode: g.mode };
      };
      window.__botSeek = () => { best = 1e9; for (let k = 0; k < N; k++) { const d = Math.hypot(P[k][0] - car.x, P[k][1] - car.z); if (d < best) { best = d; i = k; } } };
      window.__botOff = () => { for (const c in held) key(c, false); window.__bot = null; };
    }, [pts, slide]);
    await p.waitForTimeout(3000);
    await p.evaluate(() => { window.gc?.(); });
    const m0 = await met();
    await cdp.send('HeapProfiler.startSampling', { samplingInterval: 16384, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true });
    await cdp.send('Profiler.start');
    await p.evaluate(() => { window.__rec = true; window.__t0 = performance.now(); window.__stat.m = 0; window.__stat.slide = 0; });
    // (secs of the game's own clock)
    for (let t0 = Date.now(); ;) {
      const [at, n, m] = await p.evaluate(() => [(performance.now() - window.__t0) / 1000, window.__n, window.__stat.m]);
      if (at > secs) break;
      if (twice && at > secs / 2 && !(await p.evaluate(() => window.__pass2 != null))) {
        // (the second pass: the car back where the first began, the bot looking for its place on the line again)
        await p.evaluate(() => { const P = __game.race().track.P, a = P[__s0], c = P[(__s0 + 2) % P.length]; window.__pass2 = __n; __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }); window.__botSeek?.(); });
      }
      if (Date.now() - t0 > 3600e3) throw new Error('an hour and not done');
      process.stderr.write(`  ${at.toFixed(0)} s of ${secs}, ${n} frames, ${Math.round(m)} m\n`);
      await p.waitForTimeout(20000);
    }
    await p.evaluate(() => { window.__rec = false; window.__botOff(); });
    const { profile } = await cdp.send('Profiler.stop');
    const heap = (await cdp.send('HeapProfiler.stopSampling')).profile;
    const m1 = await met();
    if (prof) fs.writeFileSync(prof, JSON.stringify(profile));
    r = await p.evaluate(() => {
      const g = __game, fr = __fr.slice().sort((a, b) => a - b), q = (x) => fr[Math.min(fr.length - 1, Math.floor(fr.length * x))] || 0;
      // (the longest frames and what was logged in them)
      const worst = __fr.map((ms, n) => [ms, n]).sort((a, b) => b[0] - a[0]).slice(0, 8).map(([ms, n]) => ({ ms: +ms.toFixed(1), n, did: __log.filter((l) => l[0] === n).map((l) => `${l[1]} ${l[2]} ${l[4]}`).slice(0, 4) }));
      // (a buffer sent is known by its size alone: the scene's attributes of that many bytes say whose it is)
      const sizes = new Map();
      g.scene.traverse((o) => { const ge = o.geometry; if (!ge) return; const at = { ...ge.attributes }; if (o.instanceMatrix) at.instanceMatrix = o.instanceMatrix; if (o.instanceColor) at.instanceColor = o.instanceColor; if (ge.index) at.index = ge.index;
        for (const k in at) { const a = at[k].isInterleavedBufferAttribute ? at[k].data : at[k], nb = a.array?.byteLength; if (!(nb >= 30e3)) continue; let top = o; while (top.parent && top.parent !== g.scene) top = top.parent; const n = `${top.name || top.type}/${o.name || o.type}.${k}`; const e = sizes.get(nb) || new Set(); if (e.size < 3) e.add(n); sizes.set(nb, e); } });
      for (const l of __log) if (l[1] === 'buffer') l[5] = [...(sizes.get(l[5]) || ['?'])].join(' or ');
      const msOf = (a) => { const f = a.slice().sort((x, y) => x - y), qq = (x) => f[Math.min(f.length - 1, Math.floor(f.length * x))] || 0; return { frames: f.length, p50: +qq(0.5).toFixed(2), p95: +qq(0.95).toFixed(2), p99: +qq(0.99).toFixed(2), max: +(f[f.length - 1] || 0).toFixed(1), over16: f.filter((x) => x > 16.7).length, over33: f.filter((x) => x > 33).length }; };
      const passes = window.__pass2 != null ? [msOf(__fr.slice(0, __pass2)), msOf(__fr.slice(__pass2))] : null;
      return { passes, frames: __n, log: __log, ms: { p50: +q(0.5).toFixed(2), p95: +q(0.95).toFixed(2), p99: +q(0.99).toFixed(2), max: +(fr[fr.length - 1] || 0).toFixed(1), over8: fr.filter((x) => x > 8).length, over16: fr.filter((x) => x > 16.7).length, over33: fr.filter((x) => x > 33).length }, worst,
        stat: __stat, programs: g.renderer.info.programs.length, level: g.gfx?.level, hitches: (() => { try { return g.hitches?.line?.() || g.hitches?.text?.() || null; } catch { return null; } })(),
        drift: document.querySelector('#lap .ld .s')?.textContent || null, weigh: [...window.__weigh].map(([k, e]) => [k, +(e[0] / Math.max(1, window.__weighN)).toFixed(2), +(e[1] / Math.max(1, window.__weighN)).toFixed(1)]).sort((a, b) => b[1] - a[1]), heapMB: performance.memory ? +(performance.memory.usedJSHeapSize / 1e6).toFixed(0) : null };
    });
    // ---- the processor's profile: self time by function
    const nodes = new Map(profile.nodes.map((n) => [n.id, n])), self = new Map();
    const dts = profile.timeDeltas || [];
    profile.samples.forEach((id, k) => { self.set(id, (self.get(id) || 0) + (dts[k] || 0)); });
    const byFn = new Map(); let total = 0, idle = 0, three = 0, gcMs = 0, prog = 0;
    for (const [id, us] of self) {
      const cf = nodes.get(id).callFrame, ms = us / 1000;
      if (cf.functionName === '(idle)') { idle += ms; continue; }
      total += ms;
      if (cf.functionName === '(garbage collector)') { gcMs += ms; continue; }
      if (cf.functionName === '(program)') { prog += ms; continue; }
      const file = (cf.url.match(/\/(src\/[^?]+|node_modules\/[^?]+|tools\/[^?]+)/) || [, cf.url.split('/').pop() || '(native)'])[1].replace(/^node_modules\/\.vite\/deps\//, 'dep:');
      if (/^dep:|node_modules/.test(file)) three += ms;
      const k = `${cf.functionName || '(anon)'}  ${file}:${cf.lineNumber + 1}`;
      byFn.set(k, (byFn.get(k) || 0) + ms);
    }
    const top = [...byFn].sort((a, b) => b[1] - a[1]);
    r.cpu = { totalMs: Math.round(total), gcMs: Math.round(gcMs), threeMs: Math.round(three), ownMs: Math.round(total - three - gcMs - prog), perFrame: +((total - prog) / r.frames).toFixed(2),
      own: top.filter(([k]) => !/dep:|node_modules|\(native\)/.test(k)).slice(0, 28).map(([k, ms]) => [k, +(ms / r.frames).toFixed(3)]),
      lib: top.filter(([k]) => /dep:|node_modules/.test(k)).slice(0, 10).map(([k, ms]) => [k, +(ms / r.frames).toFixed(3)]) };
    // ---- memory made, by function
    const alloc = new Map(); let bytes = 0;
    const walk = (n) => { if (n.selfSize) { const cf = n.callFrame; const file = (cf.url.match(/\/(src\/[^?]+)/) || [, /node_modules/.test(cf.url) ? 'dep' : cf.url.split('/').pop() || '(native)'])[1]; const k = `${cf.functionName || '(anon)'}  ${file}:${cf.lineNumber + 1}`; alloc.set(k, (alloc.get(k) || 0) + n.selfSize); bytes += n.selfSize; } for (const c of n.children || []) walk(c); };
    walk(heap.head);
    r.alloc = { kbPerFrame: +(bytes / 1024 / r.frames).toFixed(1), top: [...alloc].sort((a, b) => b[1] - a[1]).slice(0, 18).map(([k, v]) => [k, +(v / 1024 / r.frames).toFixed(2)]) };
    r.dom = { layoutsPerFrame: +((m1.LayoutCount - m0.LayoutCount) / r.frames).toFixed(2), stylesPerFrame: +((m1.RecalcStyleCount - m0.RecalcStyleCount) / r.frames).toFixed(2), layoutMsPerFrame: +(((m1.LayoutDuration - m0.LayoutDuration) * 1000) / r.frames).toFixed(3), styleMsPerFrame: +(((m1.RecalcStyleDuration - m0.RecalcStyleDuration) * 1000) / r.frames).toFixed(3) };
  } finally { await b.close(); }
  const inDraw = r.log.filter((l) => l[3]);
  const mp = (ls) => ls.filter((l) => l[1] === 'picture').reduce((s, l) => { const [w, h] = l[2].split('x').map(Number); return s + w * h / 1e6; }, 0);
  const kb = (ls) => ls.filter((l) => l[1] === 'buffer').reduce((s, l) => s + parseInt(l[2], 10), 0);
  const res = { q, route, touch, slow, secs, from, passes: r.passes, frames: r.frames, ms: r.ms, worst: r.worst, stat: { m: Math.round(r.stat.m), slideS: +r.stat.slide.toFixed(1), offS: +r.stat.off.toFixed(1), resets: r.stat.resets, vmax: +(r.stat.vmax * 3.6).toFixed(0), drift: r.drift },
    programs: r.programs, level: r.level, programsInDrawing: inDraw.filter((l) => l[1] === 'program').length, programsOutside: r.log.filter((l) => l[1] === 'program' && !l[3]).length,
    picturesInDrawingMP: +mp(inDraw).toFixed(3), picturesOutsideMP: +mp(r.log.filter((l) => !l[3])).toFixed(2), buffersInDrawingKB: kb(inDraw), buffersOutsideKB: kb(r.log.filter((l) => !l[3])),
    cpu: r.cpu, alloc: r.alloc, dom: r.dom, weigh: r.weigh, heapMB: r.heapMB, pageErrors: errors.length };
  const L = [];
  L.push(`DRIVEN LAP  ${q}${route ? ' route=' + route : ''}${touch ? '  (phone)' : ''}${slow > 1 ? `  (processor ${slow}x slower)` : ''}: ${res.frames} frames in ${secs} s of the game's clock, level ${res.level}, ${res.programs} programs`);
  L.push(`  the car: ${res.stat.m} m driven, ${res.stat.slideS} s sliding, ${res.stat.offS} s off the line, ${res.stat.resets} put back, top ${res.stat.vmax} km/h, drift ${res.stat.drift}`);
  if (process.argv.includes('dbg')) L.push('  ' + JSON.stringify(r.stat));
  L.push(`  the game's own time a frame: median ${res.ms.p50} ms, 95 % ${res.ms.p95}, 99 % ${res.ms.p99}, longest ${res.ms.max}; over 8 ms ${res.ms.over8}, over 16.7 ms ${res.ms.over16}, over 33 ms ${res.ms.over33}`);
  if (res.passes) res.passes.forEach((m, k) => L.push(`  pass ${k + 1} (${k ? 'warm' : 'cold'}): ${m.frames} frames, median ${m.p50} ms, 95 % ${m.p95}, 99 % ${m.p99}, longest ${m.max}; over 16.7 ms ${m.over16}, over 33 ms ${m.over33}`));
  for (const wf of res.worst.slice(0, 5)) L.push(`     frame ${wf.n}: ${wf.ms} ms  ${wf.did.join(' | ')}`);
  L.push(`  inside a drawing: ${res.programsInDrawing} programs, ${res.picturesInDrawingMP} MP of pictures, ${res.buffersInDrawingKB} KB of buffers   (outside: ${res.programsOutside} programs, ${res.picturesOutsideMP} MP, ${res.buffersOutsideKB} KB)`);
  for (const l of inDraw.filter((l) => l[1] !== 'buffer').slice(0, 12)) L.push(`     frame ${l[0]}  ${l[1]} ${l[2]}  (drawing: ${l[5]})  ${l[4]}`);
  const bufBy = new Map(); for (const l of r.log.filter((l) => l[1] === 'buffer')) { const k = `${l[3] ? 'in ' : 'out'} ${l[2]} of ${l[5]}  ${l[4]}`; const e = bufBy.get(k) || [0, 0]; e[0]++; e[1] += parseInt(l[2], 10); bufBy.set(k, e); }
  for (const [k, e] of [...bufBy].sort((a, b) => b[1][1] - a[1][1]).slice(0, 8)) L.push(`     buffers ${e[1]} KB in ${e[0]} sends  ${k}`);
  L.push(`  processor a frame: ${res.cpu.perFrame} ms in all (own code ${(res.cpu.ownMs / res.frames).toFixed(2)}, three.js and drawing calls ${(res.cpu.threeMs / res.frames).toFixed(2)}, collector ${(res.cpu.gcMs / res.frames).toFixed(2)})`);
  for (const [k, ms] of res.cpu.own.slice(0, 22)) L.push(`     ${ms.toFixed(3)} ms  ${k}`);
  L.push('   three.js:'); for (const [k, ms] of res.cpu.lib.slice(0, 8)) L.push(`     ${ms.toFixed(3)} ms  ${k}`);
  L.push(`  memory made a frame: ${res.alloc.kbPerFrame} KB`);
  for (const [k, v] of res.alloc.top.slice(0, 14)) L.push(`     ${v.toFixed(2)} KB  ${k}`);
  L.push(`  HTML a frame: ${res.dom.layoutsPerFrame} layouts (${res.dom.layoutMsPerFrame} ms), ${res.dom.stylesPerFrame} style recalculations (${res.dom.styleMsPerFrame} ms)`);
  if (res.weigh.length) {
    const all = res.weigh.reduce((s, e) => s + e[1], 0), bl = res.weigh.filter((e) => e[0].startsWith('blended')).reduce((s, e) => s + e[1], 0);
    L.push(`  the software card's time a frame by piece (all drawings of a frame, the looks too): ${all.toFixed(0)} ms, ${bl.toFixed(0)} of it blended pieces`);
    for (const [k, ms, n] of res.weigh.slice(0, 26)) L.push(`     ${ms.toFixed(2).padStart(7)} ms  ${String(n).padStart(5)} drawings  ${k}`);
  }
  if (errors.length) L.push(`  PAGE ERRORS: ${errors.slice(0, 3).join(' | ')}`);
  res.lines = L;
  return res;
}

module.exports = { drivenLap };

if (require.main === module) {
  (async () => {
    const res = await drivenLap({ port: +arg('port', 5198), q: arg('q', 'rapla=1&city=rapla'), route: arg('route', ''), secs: +arg('secs', 75), touch: process.argv.includes('touch'), slow: +arg('slow', 1), car: arg('car', 'm3'), w: +arg("w", 640), h: +arg("h", 360), prof: arg('prof', ''), slide: arg('slide', '1') !== '0', gfx: arg('gfx', 'high'), weigh: process.argv.includes('weigh'), from: +arg('from', -1), twice: process.argv.includes('twice') });
    console.log(res.lines.join('\n'));
    if (arg('json', '')) fs.writeFileSync(arg('json', ''), JSON.stringify(res, null, 1));
    process.exit(res.programsInDrawing || res.picturesInDrawingMP || res.pageErrors ? 1 : 0);
  })().catch((e) => { console.error(e); process.exit(2); });
}
