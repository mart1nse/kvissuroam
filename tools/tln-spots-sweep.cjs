// Tallinn's map spots: what does arriving at each, and the first half minute of driving from it, send to the graphics card
// in one frame?   node tools/tln-spots-sweep.cjs [spots=oldtown,lauluvaljak] [secs=30] [step=0.35] [port=5198] [out=file.json] [touch] [q=blender=0 more of the address]
// city=tartu: Tartu's spots instead (src/world/spots.js: toome, raadi, drag, erm); city=parnu: Pärnu's (src/world/prn/spots.js: prnmud, endla, audru).
// touch: as a phone held sideways (844x390, touch, light mode and small pictures), as tools/freeze-profile.cjs touch.
//
// Martin 29 Nov 2026 (Mac, MEDIUM, level 6 of 9): started driving in front of the song festival stage (the Lauluväljak
// spot) and got a hitch of 817 ms, three in the first 30 s, two of them "graphics card or browser", one "drawing". The
// test drives draw in software and cannot feel a real card; what they can count is what the page hands it in a frame.
// So here, for each spot on a fresh page (Tallinn, desktop): DRIVE at the start, the spot's star clicked (main.js
// dropAt, as on the big map), GETTING READY waited out, and then `secs` s of driving on from the spot along the way it
// faces and its roads, `step` metres a frame (the car's place set as it is, not with `place`). Draw calls do nothing,
// so frames come 60 a second. Counted in every frame while driving (not under GETTING READY nor the second after it):
//   - shader programs used for the first time inside the drawing of the scene (each one a wait for the driver: on a
//     Mac a program three.js asks about before it is built stands the page still until it is), and all new ones
//   - pictures sent (megapixels), of them inside the drawing (a picture first used there: the card takes it then)
//   - model buffers sent (MB), of them inside the drawing
//   - the page's own time in the frame (game code and the calls into the browser)
// The frames that stand out are listed with what was sent in them, and the run's worst of each.
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const arg = Object.fromEntries(process.argv.slice(2).filter((a) => a.includes('=')).map((a) => [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)]));
const TARTU = arg.city === 'tartu', PARNU = arg.city === 'parnu', TOUCH = 'touch' in arg || process.argv.includes('touch');
const ALL = TARTU ? ['toome', 'raadi', 'drag', 'erm'] : PARNU ? ['prnmud', 'endla', 'audru'] : ['oldtown', 'lennusadam', 'kadriorg', 'lauluvaljak', 'lapstart', 'teletorn', 'airport', 'kopli', 'nomme', 'fkkart', 'linnahall', 'tartumnt'];

const INIT = () => {
  const G = WebGL2RenderingContext.prototype;
  // a real desktop card as far as the game can tell (software drawing would put it on a lower setting)
  const gc = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (t, o) { if (o && o.failIfMajorPerformanceCaveat) o = { ...o, failIfMajorPerformanceCaveat: false }; return gc.call(this, t, o); };
  const gp = G.getParameter;
  G.getParameter = function (k) { return k === 0x9246 ? 'ANGLE (Apple, ANGLE Metal Renderer: Apple M3 Pro, Unspecified Version)' : gp.call(this, k); };
  for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) G[k] = function () {};
  const cur = (window.__cur = { sub: 0, px: 0, pxIn: 0, buf: 0, bufIn: 0, link: 0, firstIn: 0, first: 0, what: [] });
  window.__inR = 0;
  const used = new WeakSet();
  Error.stackTraceLimit = 50;
  const stackName = () => {
    // the first of the game's own functions on the way in (for "what was it")
    const st = (new Error().stack || '').split('\n').slice(3);
    for (const l of st) { const m = /at (?:([\w$.<>]+) )?\(?https?:\/\/[^/]+\/(src\/[^?:)]+)[^:]*:(\d+)/.exec(l); if (m && !/three|warm\.js/.test(m[2])) return `${m[1] || '?'} ${m[2]}:${m[3]}`; }
    return '';
  };
  const firstUse = (prog) => {
    if (!prog || used.has(prog)) return;
    used.add(prog); cur.first++;
    if (window.__inR) { cur.firstIn++; by('prog', 1); if (window.__rec) cur.what.push('program ' + window.__objName(window.__obj)); }
  };
  for (const k of ['getProgramParameter', 'getActiveUniform', 'getUniformLocation', 'useProgram']) {
    const f = G[k]; G[k] = function (prog, ...a) { firstUse(prog); return f.call(this, prog, ...a); };
  }
  const lk = G.linkProgram; G.linkProgram = function (...a) { cur.link++; return lk.apply(this, a); };
  const size = (a, k) => { const s = a[a.length - 1]; return a.length >= 9 && typeof a[k] === 'number' ? a[k] * a[k + 1] : s && s.width ? (s.videoWidth || s.width) * (s.videoHeight || s.height) : 0; };
  const tex = (a, k) => {
    if (a[1] !== 0) return;
    const n = size(a, k); cur.px += n;
    if (window.__inR) { cur.pxIn += n; by('pic', n); if (window.__rec && n >= 2e5) cur.what.push(`pic ${(n / 1e6).toFixed(2)} MP ${window.__objName(window.__obj)}`); }
  };
  const wrap = (name, fn) => { const o = G[name]; G[name] = function (...a) { fn(a); return o.apply(this, a); }; };
  wrap('texImage2D', (a) => tex(a, 3));
  wrap('texSubImage2D', (a) => tex(a, 4));
  wrap('texStorage2D', () => {});
  // (which object a drawing was at when it sent something: renderBufferDirect wrapped below)
  window.__objName = (o) => {
    if (!o) return '';
    const names = []; for (let q = o; q && names.length < 4; q = q.parent) names.push(q.name || q.type);
    const e = o.matrixWorld?.elements, m = [o.material].flat()[0], g = o.geometry;
    const keys = g ? Object.keys(g.attributes).join('+') : '';
    return `${names.join('<')} [${m?.type || ''}${m?.name ? ' ' + m.name : ''}${m?.vertexColors ? ' vc' : ''}${m?.transparent ? ' tr' : ''}${m?.side === 2 ? ' 2s' : ''} ${keys} ${g?.attributes?.position?.count || 0}v]${e ? ` @${Math.round(e[12])},${Math.round(e[14])}` : ''}`;
  };
  // (a buffer sent while the scene is walked, before any piece is drawn: whose array it is)
  const owner = (arr) => {
    const sc = window.__game?.scene; let hit = null;
    if (!sc || !arr) return null;
    sc.traverse((o) => { if (hit || !o.geometry) return; const g = o.geometry; if (g.index?.array === arr) hit = o; else for (const k in g.attributes) if (g.attributes[k].array === arr || g.attributes[k].data?.array === arr) { hit = o; break; } if (!hit && o.isInstancedMesh && o.instanceMatrix.array === arr) hit = o; });
    return hit;
  };
  window.__by = new Map();
  const by = (k, n) => { if (!window.__rec || !window.__inR) return; const name = window.__objName(window.__obj); const key = k + ' ' + name; __by.set(key, (__by.get(key) || 0) + n); };
  const buf = (a) => {
    const d = a[1]; const n = typeof d === 'number' ? d : d?.byteLength || 0; cur.buf += n;
    if (!window.__inR) return;
    cur.bufIn += n;
    if (!window.__rec) return;
    const o = window.__obj || (n >= 2e5 ? owner(d) : null), name = window.__objName(o);
    __by.set('buf ' + name, (__by.get('buf ' + name) || 0) + n);
    if (n >= 1e6) cur.what.push(`buffer ${(n / 1e6).toFixed(1)} MB ${name}`);
  };
  wrap('bufferData', buf);
  wrap('bufferSubData', (a) => { const d = a[2]; cur.sub += typeof d === 'number' ? 0 : (a[4] ? a[4] * (d.BYTES_PER_ELEMENT || 1) : d?.byteLength || 0); });
  const raf = window.requestAnimationFrame.bind(window);
  window.__fr = [];
  const ready = () => (document.querySelector('#getready')?.classList.contains('show') ? 1 : 0);
  window.requestAnimationFrame = (f) => raf((ts) => {
    // (a computer's frame builds after its picture, in a task of its own, src/buildroom.js: that time is the frame's too)
    if (f.name === 'frame' && window.__rec && __fr.length) { const r = __fr[__fr.length - 1]; r[1] = Math.max(r[1], +(__game.lastFrame?.all || 0).toFixed(1)); }
    const t0 = performance.now(); f(ts); const ms = performance.now() - t0;
    if (f.name !== 'frame') return;
    const g = window.__game;
    // [when, ms, GETTING READY, MP, MP in drawing, MB, MB in drawing, new programs linked, first used, of them in drawing, what, x, z, jobs, held]
    if (window.__rec) __fr.push([t0, +ms.toFixed(1), ready(), cur.px / 1e6, cur.pxIn / 1e6, cur.buf / 1e6, cur.bufIn / 1e6, cur.link, cur.first, cur.firstIn, cur.what, g?.car?.x | 0, g?.car?.z | 0, g?.jobs?.pending | 0, g?.warmer?.waiting | 0, cur.sub / 1e6]);
    window.__cur = Object.assign(cur, { sub: 0, px: 0, pxIn: 0, buf: 0, bufIn: 0, link: 0, first: 0, firstIn: 0, what: [] });
  });
};

// the main thread's busy stretches over 30 ms in the CPU profile, each split into the game's frame and the rest (work outside
// the frame: a message, a loaded file's handling, the browser's own), by what ran
function busyRuns(profile) {
  const nodes = new Map(); for (const n of profile.nodes) nodes.set(n.id, n);
  const parent = new Map(); for (const n of profile.nodes) for (const c of n.children || []) parent.set(c, n.id);
  const lab = (n) => `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.replace(/https?:\/\/[^/]+\//, '').replace(/\?.*/, '').replace(/node_modules\/\.vite\/deps\//, '')}:${n.callFrame.lineNumber + 1}`;
  const memo = new Map();
  const info = (id) => {
    let r = memo.get(id); if (r) return r;
    const st = []; for (let k = id; k !== undefined; k = parent.get(k)) st.unshift(lab(nodes.get(k)));
    const inFrame = st.some((x) => /^frame src\/main\.js/.test(x));
    const own = st.filter((x) => / src\//.test(x) && !/^(frame|scope|tick|\(anon\)) src\/(main|warm|jobs)\.js/.test(x));
    const fn = nodes.get(id).callFrame.functionName;
    r = { inFrame, key: fn === '(garbage collector)' ? '(garbage collector)' : (own.slice(-2).join(' > ') || st.slice(-2).join(' > ')) };
    memo.set(id, r); return r;
  };
  const idle = (id) => { const f = nodes.get(id).callFrame.functionName; return f === '(idle)' || f === '(program)'; };
  let t = profile.startTime, cur = null; const runs = [];
  for (let i = 0; i < profile.samples.length; i++) {
    t += profile.timeDeltas[i];
    const id = profile.samples[i], dt = profile.timeDeltas[i + 1] ?? 500;
    if (idle(id)) { if (cur) { runs.push(cur); cur = null; } continue; }
    if (!cur) cur = { t: (t - profile.startTime) / 1e6, ms: 0, frame: 0, out: 0, by: new Map() };
    const f = info(id);
    cur.ms += dt / 1000; if (f.inFrame) cur.frame += dt / 1000; else cur.out += dt / 1000;
    const k = (f.inFrame ? '' : 'OUT ') + f.key; cur.by.set(k, (cur.by.get(k) || 0) + dt / 1000);
  }
  if (cur) runs.push(cur);
  return runs.filter((r) => r.ms > 30).map((r) => ({ t: +r.t.toFixed(2), ms: Math.round(r.ms), frame: Math.round(r.frame), out: Math.round(r.out), by: [...r.by].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([k, v]) => `${Math.round(v)} ${k}`) }));
}

async function sweepSpot(b, id, { port, secs, step }) {
  const ctx = await b.newContext(TOUCH ? { ...devices['Pixel 7'], viewport: { width: 844, height: 390 }, deviceScaleFactor: 1 } : { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  try {
    await p.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'enyaq'); localStorage.setItem('kvissuroam.name', 'Tester'); });
    await p.addInitScript(INIT);
    await p.goto(`http://localhost:${port}/${TARTU ? '' : PARNU ? '?audru=1&city=parnu' : '?tln=1&city=tallinn'}${arg.q ? (TARTU ? '?' : '&') + arg.q : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
    await p.waitForFunction(() => __game.warm >= 20, null, { timeout: 120000 }).catch(() => {});
    await p.waitForTimeout(3000);
    await p.evaluate(() => {
      const r = __game.renderer, f = r.render.bind(r);
      const rb = r.renderBufferDirect.bind(r);
      r.renderBufferDirect = (cam, sc, geo, mat, obj, grp) => { window.__obj = obj; try { return rb(cam, sc, geo, mat, obj, grp); } finally { window.__obj = null; } };
      r.render = (sc, cam) => { const main = sc === __game.scene; if (main) __inR++; try { return f(sc, cam); } finally { if (main) __inR--; } };
      __game.startDriving();
    });
    await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
    await p.waitForTimeout(4000);
    const cdp = await ctx.newCDPSession(p);
    await cdp.send('Profiler.enable');
    await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
    await cdp.send('Profiler.start');
    // the spot's star clicked on the big map
    const spot = await p.evaluate(async (id) => {
      const s = __game.spots.find((q) => q.id === id);
      window.__rec = true;
      window.__tClick = performance.now();
      __game.dropAt(s.x, s.z, s);
      return s;
    }, id);
    await p.waitForTimeout(500);
    await p.waitForFunction(() => !document.querySelector('#getready').classList.contains('show'), null, { timeout: 60000, polling: 100 }).catch(() => {});
    const readyS = await p.evaluate(() => (performance.now() - __tClick) / 1000);
    // on from the spot: the way it faces, then along the road ahead (the nearest road's line, re-picked every 40 m)
    const tDrive = await p.evaluate(([step]) => {
      const g = __game, c = g.car, bm = g.bigmap();
      let yaw = c.yaw, x = c.x, z = c.z, since = 0;
      window.__moving = true;
      const tick = () => {
        requestAnimationFrame(tick);
        if (!window.__moving || g.mode !== 'drive') return;
        since += step;
        if (since > 40) {
          since = 0;
          const r = bm.nearestRoad(x + Math.sin(yaw) * 30, z - Math.cos(yaw) * 30, 40);
          if (r) { let ry = r.yaw; let d = ((ry - yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI; if (Math.abs(d) > Math.PI / 2) { ry += Math.PI; d = ((ry - yaw + Math.PI * 3) % (Math.PI * 2)) - Math.PI; } yaw += Math.max(-0.6, Math.min(0.6, d)); }
        }
        x += Math.sin(yaw) * step; z -= Math.cos(yaw) * step;
        c.x = x; c.z = z; c.yaw = yaw; c.y = c.hy = g.world.heightAt(x, z); c.vx = c.vy = c.yawRate = 0; c.vyUp = 0;
      };
      tick();
      return performance.now();
    }, [step]);
    await p.waitForTimeout(secs * 1000);
    const out = await p.evaluate(() => { window.__rec = false; window.__moving = false; return { by: [...__by].sort((a, b) => b[1] - a[1]).slice(0, 25), fr: __fr, line: __game.hitches.line, slow: __game.jobs.slow.slice(-40), level: __game.gfx.level }; });
    const { profile } = await cdp.send('Profiler.stop');
    const runs = busyRuns(profile);
    const fr = out.fr;
    let lastReady = -1e9;
    const rows = fr.map((f) => { if (f[2]) lastReady = f[0]; return { t: +((f[0] - fr[0][0]) / 1000).toFixed(2), drive: f[0] >= tDrive, gr: !!f[2], after: f[0] - lastReady > 0, ms: f[1], mp: f[3], mpIn: f[4], mb: f[5], mbIn: f[6], link: f[7], first: f[8], firstIn: f[9], what: f[10], x: f[11], z: f[12], jobs: f[13], held: f[14], sub: f[15] }; });
    const gaps = fr.map((f, i) => (i ? f[0] - fr[i - 1][0] : 0));
    rows.forEach((r, i) => { r.gap = +gaps[i].toFixed(1); });
    const all = rows.filter((r) => r.after);           // not under GETTING READY (felt by the player: src/hitches.js)
    const grRows = rows.filter((r) => !r.after);
    const sum = (a, k) => +a.reduce((s, r) => s + r[k], 0).toFixed(2);
    const most = (a, k) => a.reduce((m, r) => Math.max(m, r[k]), 0);
    const bad = all.filter((r) => r.firstIn > 0 || r.mpIn >= 0.25 || r.mbIn >= 4 || r.mp >= 2 || r.ms >= 25 || r.link >= 8);
    return {
      id, name: spot.name, readyS: +readyS.toFixed(1), frames: all.length, errs,
      programsInDrawing: sum(all, 'firstIn'), programsNew: sum(all, 'link'), mostLinkedInFrame: most(all, 'link'),
      mpInDrawing: sum(all, 'mpIn'), mostMPInDrawing: +most(all, 'mpIn').toFixed(2), mostMP: +most(all, 'mp').toFixed(2), mp: sum(all, 'mp'),
      mbInDrawing: sum(all, 'mbIn'), mostMBInDrawing: +most(all, 'mbIn').toFixed(1), mostMB: +most(all, 'mb').toFixed(1),
      over25: all.filter((r) => r.ms >= 25).length, longest: most(all, 'ms'),
      runs, by: out.by, bad: bad.slice(0, 40), subMB: sum(all, 'sub'),
      gr: { frames: grRows.length, programsInDrawing: sum(grRows, 'firstIn'), mostMPInDrawing: +most(grRows, 'mpIn').toFixed(2), mostMBInDrawing: +most(grRows, 'mbIn').toFixed(1), longest: most(grRows, 'ms') }, slow: out.slow, line: out.line,
    };
  } finally { await ctx.close(); }
}

async function main() {
  const port = +(arg.port || 5198), secs = +(arg.secs || 30), step = +(arg.step || 0.35);
  const ids = arg.spots ? arg.spots.split(',') : ALL;
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--enable-precise-memory-info'] });
  const res = [];
  try {
    for (const id of ids) {
      const t0 = Date.now();
      let r;
      try { r = await sweepSpot(b, id, { port, secs, step }); } catch (e) { r = { id, error: String(e.message || e).slice(0, 300) }; }
      res.push(r);
      if (r.error) { console.log(`${id}: FAILED ${r.error}`); continue; }
      console.log(`${r.name}: ready in ${r.readyS} s; ${r.frames} frames driving: programs first used in a drawing ${r.programsInDrawing} (new ${r.programsNew}, most linked in a frame ${r.mostLinkedInFrame}); pictures ${r.mp} MP, in drawings ${r.mpInDrawing} MP (most ${r.mostMPInDrawing}), most in a frame ${r.mostMP}; buffers in drawings ${r.mbInDrawing} MB (most ${r.mostMBInDrawing}), most in a frame ${r.mostMB} MB; updates ${r.subMB} MB; frames over 25 ms ${r.over25}, longest ${r.longest} ms; under GETTING READY ${r.gr.frames} frames, programs in drawing ${r.gr.programsInDrawing}, most MP ${r.gr.mostMPInDrawing}, most MB ${r.gr.mostMBInDrawing}, longest ${r.gr.longest} ms  [${Math.round((Date.now() - t0) / 1000)} s]`);
      for (const f of r.bad.slice(0, 12)) console.log(`   ${f.t}s ${f.drive ? 'drive' : 'stand'}${f.gr ? ' GR' : ''} ${f.x},${f.z} ${f.ms}ms gap ${f.gap} | prog ${f.firstIn}/${f.link} | ${f.mp.toFixed(2)} MP (${f.mpIn.toFixed(2)} in draw) | ${f.mb.toFixed(1)} MB (${f.mbIn.toFixed(1)} in draw) | jobs ${f.jobs} held ${f.held} ${f.what.slice(0, 4).join('; ')}`);
      for (const u of r.runs.slice(0, 12)) console.log(`   busy ${u.ms} ms at ${u.t}s (frame ${u.frame}, outside ${u.out}): ${u.by.join(' | ')}`);
      console.log('   sent inside drawings, by object: ' + r.by.slice(0, 10).map(([k, n]) => `${k} ${k.startsWith('buf') ? (n / 1e6).toFixed(1) + ' MB' : k.startsWith('pic') ? (n / 1e6).toFixed(2) + ' MP' : n}`).join(' | '));
      const slow = r.slow.filter((s) => s[2] > 20).slice(-8);
      if (slow.length) console.log(`   slow steps: ${slow.map((s) => `${s[0]}#${s[1]} ${s[2]}ms`).join(', ')}`);
      if (r.errs.length) console.log(`   page errors: ${r.errs.slice(0, 3).join(' | ')}`);
    }
  } finally { await b.close(); }
  if (arg.out) fs.writeFileSync(arg.out, JSON.stringify(res, null, 1));
  return res;
}

module.exports = { sweepSpot };
if (require.main === module) main().catch((e) => { console.error(e); process.exit(1); });
