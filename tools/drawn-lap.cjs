// A lap with the drawing ON: what reaches the graphics card INSIDE a drawing while somebody drives.
//
//   node tools/drawn-lap.cjs [q=rapla=1&audru=1&city=rapla] [n=400] [step=3] [touch] [gfx=high: a phone with HIGH picked by hand] [json=out.json] [raw=<file>: every new state of the card, for tools/gl-states.cjs] [route=velo|sm|a freeze route] [port=5198]
//   (a dev server on 5198: npx vite --port 5198 --host 127.0.0.1)
//
// Why (14 Dec 2026, Rapla; Martin's options window: "3 hitches in the last 2 min of driving, longest 116 ms
// (3 graphics card or browser)"): the test drives of tools/freeze-profile.cjs do not draw, so whatever happens at a
// thing's FIRST DRAWING is never seen by them. Here the first lap linked three shader programs inside a drawing, all
// in the sun's shadow pass (three.js makes a depth program for each new kind of shadow caster when it is first
// drawn there, and renderer.compile never makes those). src/warm.js makes them ahead now (shadowPrograms); this
// tool is how such a thing is found again.
//
// It flies the lap's line at `step` m a frame, drawing every frame at the top level, and notes each shader program
// linked, each picture of over 0.1 MP and each buffer of over 60 KB sent, and whether that happened inside a drawing
// (drawScene, the car's look round, the finish) or ahead of it (the work queue, the warmer).
//
// The clock is faked: this machine draws in software, a frame takes a second or more, and the game reads frames of
// over 0.2 s as a page that crawls (`crawl` in src/main.js), which stops the work queue's sending ahead. Then every
// picture goes in a drawing and the readings are the test's own making (41 MP "inside drawings" before the clock was
// faked, 0 after). The page's clock leaves out the waits between frames, so the game sees 60 frames a second.
//
// Judged: programs linked inside a drawing (0), pictures inside a drawing (0 MP). Buffers are only shown: three.js
// sends a mesh's buffers at its first drawing, and the trees' places go each time they are filled again.
// They are named by the model whose data they are, found in the scene at the lap's end.
// Exit code 1 when a program or a picture went inside a drawing.
const { chromium, devices } = require('playwright');
const FLY = require('./freeze-fly.cjs');
const STATES = require('./gl-states.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };

// (also a part of the perf check, tools/perf-budget.cjs: gives the figures and the report's lines)
async function drawnLap({ port = 5198, q = 'audru=1&rapla=1&city=rapla', n = 400, step = 3, touch = false, route = '', raw = '', gfx = touch ? '' : 'high' } = {}) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const errors = [];
  let r;
  try {
  const ctx = await b.newContext(touch ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 2 } : { viewport: { width: 960, height: 540 } });
  await ctx.addInitScript((g) => { localStorage.setItem('kvissuroam.car', 'm3'); if (g) localStorage.setItem('kvissuroam.gfx', g); }, gfx);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { errors.push(e.message); console.log('PAGE ERROR', e.message); });
  await p.addInitScript(FLY);
  await p.addInitScript(STATES);
  await p.addInitScript(() => {
    window.__log = []; window.__n = 0; Error.stackTraceLimit = 80;
    const raf = window.requestAnimationFrame.bind(window);
    // the clock without the waits for the software card between frames
    const real = performance.now.bind(performance);
    let skipped = 0, end = real();
    performance.now = () => real() - skipped;
    window.__progs = new Map();
    window.requestAnimationFrame = (f) => raf(() => {
      if (f.name !== 'frame') return f(performance.now());
      const gap = real() - end; if (gap > 8) skipped += gap - 8;
      f(performance.now());
      end = real();
      try { for (const pr of __game.renderer.info.programs) if (!__progs.has(pr.id)) __progs.set(pr.id, [window.__rec ? __n : -1, pr.name, pr.cacheKey]); } catch {}
      if (window.__rec) __n++;
    });
    const GL = WebGL2RenderingContext.prototype;
    const stack = () => {
      const st = (new Error().stack || '').split('\n').slice(3);
      const draw = st.some((l) => /drawScene|reflect\.js|look\.js/.test(l));
      const src = st.filter((l) => /\/src\//.test(l)).slice(0, 3).map((l) => (l.match(/\/src\/([^?:]+)(?:\?[^:]*)?:(\d+)/) || []).slice(1).join(':')).join(' < ');
      return [draw, src];
    };
    const wrap = (name, fn) => { const o = GL[name]; GL[name] = function (...a) { if (window.__rec) fn(a); return o.apply(this, a); }; };
    const area = (a, k) => { const s = a[a.length - 1]; return typeof a[k] === 'number' && typeof a[k + 1] === 'number' && a.length >= 9 ? [a[k], a[k + 1]] : s && s.width ? [s.videoWidth || s.width, s.videoHeight || s.height] : [0, 0]; };
    // (the picture's source is kept, to say at the end which material in the scene it belongs to)
    window.__imgs = [];
    const tex = (a, k) => { if (a[1] !== 0) return; const [w, h] = area(a, k); if (w * h < 1e5) return; const [d, s] = stack(); const src = a[a.length - 1]; __imgs.push(src && typeof src === 'object' ? src : null); __log.push([__n, 'picture', `${w}x${h}`, d, s, window.__lastObj || '', __imgs.length - 1]); };
    wrap('texImage2D', (a) => tex(a, 3));
    wrap('texSubImage2D', (a) => tex(a, 4));
    wrap('compressedTexImage2D', (a) => tex(a, 3));
    wrap('compressedTexSubImage2D', (a) => tex(a, 4));
    // (and a buffer's data, to say at the end whose it is: three.js sends a model's buffers when it is first put in a
    // frame's list, before anything of that frame is drawn, so "what was being drawn" is the frame before's last thing)
    window.__bufs = [];
    // (one sent inside a drawing is looked for there and then: a shape swapped for another since has no owner at the end)
    const whose = (arr) => {
      let nm = '';
      __game.scene.traverse((o) => {
        if (nm || !o.geometry) return;
        const has = (at) => at && (at.isInterleavedBufferAttribute ? at.data.array : at.array) === arr, G = o.geometry;
        for (const k in G.attributes) if (has(G.attributes[k])) nm = k;
        if (has(G.index)) nm = 'index';
        if (!nm) return;
        let top = o; while (top.parent && top.parent !== __game.scene) top = top.parent;
        const c = G.boundingSphere?.center;
        nm = `${top.name || top.type}/${o.name || o.type}${o.name || !c ? '' : ` at ${Math.round(c.x + o.matrixWorld.elements[12])},${Math.round(c.z + o.matrixWorld.elements[14])}`}/${nm}`;
      });
      return nm;
    };
    wrap('bufferData', (a) => { const nb = typeof a[1] === 'number' ? a[1] : a[1]?.byteLength || 0; if (nb < 60e3) return; const [d, s] = stack(); __bufs.push(a[1] && a[1].buffer ? a[1] : null); const own = d && a[1]?.buffer ? whose(a[1]) : ''; __log.push([__n, 'buffer', Math.round(nb / 1024) + ' KB', d, s, window.__lastObj || '', __bufs.length - 1, own]); });
    wrap('linkProgram', () => { const [d, s] = stack(); __log.push([__n, 'program', '', d, s, window.__lastObj || '']); });
  });
  await p.goto(`http://127.0.0.1:${port}/?nointro&aatest${q ? '&' + q : ''}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
  // (route=velo: a Tallinn page's first seconds, off the start pad to the velodrome and twice round inside it;
  // Martin, 17 Dec 2026: "spawned in tallinn and drove to velodrome, a few stutters")
  const pts = route === 'velo'
    ? await p.evaluate(async () => { const m = await import('/src/world/tln/velodroom.js'); const out = m.START_DRIVE.slice(); for (let k = 0; k <= 96; k++) { const a = Math.PI + (k / 48) * Math.PI * 2; out.push([-849.67 + Math.cos(a) * 62, -9.96 + Math.sin(a) * 30]); } return out; })
    : route === 'sm'      // (Rapla's SUPERMOTO lap, its bridge too: q=rapla=1&city=rapla route=sm)
      ? await p.evaluate(async () => (await import('/src/race/raplasm.json')).default.pts.map((q) => [q[0], q[1]]))
      : route ? require('./freeze-routes.cjs')[route]     // (a test drive's line: route=hmltown, Hämeenlinna's centre)
      : await p.evaluate(() => __game.race().track.P.map((q) => [q[0], q[1]]));
  await p.evaluate(async (r) => {
    // what is being drawn when something is sent: the place's name, the piece's and its material's
    const g = __game, R = g.renderer, rb = R.renderBufferDirect.bind(R);
    R.renderBufferDirect = (cam, sc, geo, mat, obj, grp) => { let top = obj; while (top.parent && top.parent !== g.scene) top = top.parent; window.__lastObj = `${top.name || top.type}/${obj.name || obj.type}/${mat.name || mat.type}`; return rb(cam, sc, geo, mat, obj, grp); };
    g.startDriving(); await g.world.loadAround(r[0], r[1], 260); g.place({ x: r[0], z: r[1], yaw: 0 });
  }, pts[0]);
  await p.waitForTimeout(25000);
  await p.evaluate(([pts, step]) => { window.__rec = true; __fly(pts.concat([pts[0], pts[1]]), step); }, [pts, step]);
  await p.waitForFunction((n) => window.__n >= n || window.__flyStat?.done, n, { timeout: 3000000, polling: 1000 });
  r = await p.evaluate(() => {
    // whose picture: every texture of every material in the scene, by its image and by its size
    const who = new Map(), bySize = {}, g = __game;
    const note = (t, what) => { if (!t || !t.isTexture) return; const im = t.image || t.source?.data; if (!im) return; const nm = `${what} ${t.name || ''} (${t.constructor.name}, version ${t.version})`; if (!who.has(im)) who.set(im, nm); (bySize[`${im.width}x${im.height}`] ||= new Set()).add(nm); };
    g.scene.traverse((o) => {
      let top = o; while (top.parent && top.parent !== g.scene) top = top.parent;
      for (const m of [o.material].flat()) { if (!m) continue; const nm = `${top.name || top.type}/${o.name || o.type}/${m.name || m.type}`; for (const k in m) note(m[k], `${nm}.${k}`); if (m.uniforms) for (const k in m.uniforms) note(m.uniforms[k]?.value, `${nm}.u.${k}`); }
    });
    // whose buffer: every list of every model in the scene, by its data
    const owner = new Map();
    g.scene.traverse((o) => {
      let top = o; while (top.parent && top.parent !== g.scene) top = top.parent;
      const nm = `${top.name || top.type}/${o.name || o.type}`, put = (at, k) => { const arr = at?.isInterleavedBufferAttribute ? at.data?.array : at?.array; if (arr && !owner.has(arr)) owner.set(arr, `${nm}/${k}`); };
      const geo = o.geometry;
      if (geo?.attributes) { for (const k in geo.attributes) put(geo.attributes[k], k); put(geo.index, 'index'); }
      put(o.instanceMatrix, 'places'); put(o.instanceColor, 'colours');
    });
    for (const l of __log) if (l[1] === 'buffer') { const arr = __bufs[l[6]]; l[6] = (arr && owner.get(arr)) || ''; }
    for (const l of __log) if (l[1] === 'picture') { const im = __imgs[l[6]]; l[6] = (im && who.get(im)) || [...(bySize[l[2]] || ['?'])].slice(0, 3).join(' or '); }
    return { log: __log, frames: __n, programs: g.renderer.info.programs.length, level: g.gfx?.level, late: [...__progs.values()].filter((q) => q[0] >= 0).length,
      vs: [...__gls.vs.values()], fs: [...__gls.fs.values()], pipes: [...__gls.pipes.values()] };
  });
  } finally { await b.close().catch(() => {}); }

  if (raw) require('fs').writeFileSync(raw, JSON.stringify(r));
  const inDraw = r.log.filter((l) => l[3]), ahead = r.log.filter((l) => !l[3]);
  const mpOf = (ls) => ls.filter((l) => l[1] === 'picture').reduce((s, l) => { const [w, h] = l[2].split('x').map(Number); return s + w * h / 1e6; }, 0);
  const kbOf = (ls) => ls.filter((l) => l[1] === 'buffer').reduce((s, l) => s + parseInt(l[2]), 0);
  const progIn = inDraw.filter((l) => l[1] === 'program'), progAhead = ahead.filter((l) => l[1] === 'program');
  const most = {}; for (const l of inDraw) if (l[1] === 'buffer') most[l[0]] = (most[l[0]] || 0) + parseInt(l[2]);
  const res = {
    q, touch, frames: r.frames, step, level: r.level, programs: r.programs,
    programsInDrawing: progIn.length, programsAhead: progAhead.length,
    picturesInDrawingMP: +mpOf(inDraw).toFixed(2), picturesAheadMP: +mpOf(ahead).toFixed(2),
    buffersInDrawingMB: +(kbOf(inDraw) / 1024).toFixed(1), buffersMostInAFrameKB: Math.max(0, ...Object.values(most)),
    pageErrors: errors.length,
  };
  const L = [];
  L.push(`DRAWN LAP  ${q}${touch ? '  (phone)' : ''}: ${r.frames} frames at ${step} m, ${r.programs} shader programs in all`);
  L.push(`  shader programs linked inside a drawing: ${res.programsInDrawing}   (ahead: ${res.programsAhead})   ${res.programsInDrawing ? 'OVER (0)' : 'ok'}`);
  for (const l of progIn) L.push(`     frame ${l[0]}  ${l[5]}  ${l[4]}`);
  L.push(`  pictures sent inside a drawing: ${res.picturesInDrawingMP} MP   (ahead: ${res.picturesAheadMP} MP)   ${res.picturesInDrawingMP ? 'OVER (0)' : 'ok'}`);
  for (const l of inDraw.filter((l) => l[1] === 'picture')) L.push(`     frame ${l[0]}  ${l[2]}  its material: ${l[6]}  (drawn just before: ${l[5]})  ${l[4]}`);
  L.push(`  buffers of over 60 KB sent inside a drawing: ${res.buffersInDrawingMB} MB, at most ${res.buffersMostInAFrameKB} KB in a frame (shown, not judged)`);
  // (by the model it belongs to; one gone from the scene by the lap's end, or sent from data made for the sending, by where it was sent from)
  const by = {}; for (const l of inDraw) if (l[1] === 'buffer') { const k = l[7] || l[6] ? (l[7] || l[6]).split('/').slice(0, 2).join('/') : `(not in the scene at the end) ${l[4]}`; by[k] = (by[k] || 0) + parseInt(l[2]); }
  for (const [k, v] of Object.entries(by).sort((a, c) => c[1] - a[1]).slice(0, 8)) L.push(`     ${Math.round(v)} KB  ${k}`);
  // (what a card's driver makes at a first drawing though the program is ready: tools/gl-states.cjs. The stand-ins of src/firstdraw.js, seen by nobody, are not counted)
  const met = (l) => l.filter((x) => x[1] && !/first drawings/.test(x[2]));
  const news = met(r.pipes), perFrame = {}; for (const x of news) perFrame[x[0]] = (perFrame[x[0]] || 0) + 1;
  Object.assign(res, { pipelines: r.pipes.length, pipelinesOnTheWay: news.length, cornerProgramsAgain: r.vs.length, cornerProgramsAgainOnTheWay: met(r.vs).length });
  L.push(`  kinds of drawing (a program with its lists, blending and target) first met on the way: ${res.pipelinesOnTheWay} of ${res.pipelines}, at most ${Math.max(0, ...Object.values(perFrame))} in a frame (shown, not judged)`);
  for (const x of news.slice(0, 12)) L.push(`     frame ${x[0]}  ${x[2]}`);
  L.push(`  corner programs Windows makes a second time, for whole numbers: ${res.cornerProgramsAgain}, on the way ${res.cornerProgramsAgainOnTheWay} (shown, not judged)`);
  if (errors.length) L.push(`  page errors: ${errors.length}`);
  return { ...res, lines: L };
}

module.exports = { drawnLap };
if (require.main === module) {
  const out = arg('json', '');
  drawnLap({ port: +arg('port', 5198), q: arg('q', 'audru=1&rapla=1&city=rapla'), n: +arg('n', 400), step: +arg('step', 3), touch: process.argv.includes('touch'), route: arg('route', ''), raw: arg('raw', ''), ...(arg('gfx', '') ? { gfx: arg('gfx', '') } : {}) }).then((r) => {
    const { lines, ...res } = r;
    console.log('\n' + lines.join('\n'));
    if (out) require('fs').writeFileSync(out, JSON.stringify(res, null, 1));
    process.exit(res.programsInDrawing || res.picturesInDrawingMP || res.pageErrors ? 1 : 0);
  }).catch((e) => { console.error(e); process.exit(2); });
}
