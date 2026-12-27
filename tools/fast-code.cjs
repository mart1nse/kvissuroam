// Does the page's busiest code stay in the browser's fast code while somebody laps?
//
//   node tools/fast-code.cjs [q=rapla=1&audru=1&city=rapla] [step=2] [json=out.json]
//   (a dev server on 5198: npx vite --port 5198 --host 127.0.0.1; about a minute)
//
// Why (15 Dec 2026, the Rapla pass: the page made 104 KB of new memory a frame on a lap, for the collector to clear
// away every few seconds). Two things no frame time showed, both in every city:
//  - A function too big. Chrome's V8 gives a function of over 60 KB of its bytecode (61,440 bytes) to none but its
//    simpler compilers, however often it runs. The physics' `substep` (src/cars/physics.js) had grown to 64.5 KB, over
//    since about 5 Dec 2026: a frame's physics took 46 millionths of a second where 7 do, and made 9 KB of numbers a
//    frame. It is two functions now (`substep` and `moved`). The game's `frame` (src/main.js) stood at 54.6 KB that
//    day, 9 % under: the next to go over, and it is all of a frame's work on the page.
//  - A function thrown out again and again. The car's check against the tyre walls (`wallContacts`,
//    src/cars/tyrewall.js) was compiled and thrown out 7,175 times a lap (2.6 times a frame), so it ran as the
//    slowest code there is and made half of those 104 KB. It read a wall's grid from a small object written
//    `{ nx, nz, start, items }`, and V8 keeps one shape for all objects written with the same first names: a house
//    front's `{ nx, nz, d, tris }` with fractions in it (src/world/houseskin.js), made after a wall, sent the compiled
//    code out at its read of `grid.nx` (had again in Node: such an object made after the walls starts the loop, made
//    before them it does not). The grid's four values are the wall's own now.
//
// It opens the page with V8 saying each function's bytecode as it is first run, each function it marks as worth
// compiling better and each time it throws compiled code out (--print-bytecode, --trace-opt, --trace-deopt), then
// flies a lap with the drawing off and the browser's profiler on. Judged:
//  - the biggest function that runs often (one V8 marked, or one that a two-hundredth of the lap's samples or more
//    were inside: V8 does not even mark a function that is too big; one that runs once, as `boot`, may be any size),
//    in KB of 1024 bytes: at most 58 (`code` in tools/perf-budget.json). Over that, a whole section of it moves into
//    a function of its own, as `moved` did, before anything more is added to it;
//  - the most times one function was thrown out during the lap: at most 40 (a handful is how V8 learns; hundreds
//    are a loop). Leaving a loop that has run long enough is not counted (a page's loading loops do that).
// Exit code 1 when one of them does not hold.
const { spawn } = require('child_process');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const LIMIT_KB = 60, HOLD_KB = 58, HOLD_OUT = 40;

// the page itself (run with DEBUG=pw:browser, so the browser's own output reaches this process's stderr)
async function child() {
  const { chromium } = require('playwright');
  const FLY = require('./freeze-fly.cjs');
  const [port, q, step] = process.argv.slice(3);
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--enable-logging=stderr', '--js-flags=--print-bytecode --trace-opt --trace-deopt'] });
  try {
    const p = await (await b.newContext({ viewport: { width: 960, height: 540 } })).newPage();
    p.on('pageerror', (e) => process.stderr.write(`FAST-CODE PAGE ERROR ${e.message}\n`));
    await p.addInitScript(FLY);
    await p.addInitScript(() => { localStorage.setItem('kvissuroam.gfx', 'high'); });
    await p.goto(`http://localhost:${port}/?${q}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
    await p.waitForTimeout(2000);
    // (the drawing off: in software a frame is a second, and a function is only marked after hundreds of runs)
    await p.evaluate(async () => {
      const r = (window.__lapLine = __game.race().track.P.filter((_, i) => i % 4 === 0).map((q) => [q[0], q[1]]));
      __game.renderer.render = () => {};
      __game.startDriving();
      await __game.world.loadAround(r[0][0], r[0][1], 260);
      __game.place({ x: r[0][0], z: r[0][1], yaw: 0 });
      await new Promise((ok) => setTimeout(ok, 4000));
    });
    // (which functions the lap is spent in: V8 does not even mark a function that is too big for its compilers, so
    // the marks alone would call the very function looked for one that runs seldom)
    const cdp = await p.context().newCDPSession(p);
    await cdp.send('Profiler.enable');
    await cdp.send('Profiler.setSamplingInterval', { interval: 500 });
    await cdp.send('Profiler.start');
    const frames = await p.evaluate(async (step) => {
      console.log('FAST-CODE LAP BEGINS');
      __fly(__lapLine, step);
      let n = 0; const count = () => { n++; if (!__flyStat.done) requestAnimationFrame(count); };
      count();
      await new Promise((ok) => { const t = setInterval(() => { if (__flyStat.done) { clearInterval(t); ok(); } }, 250); });
      console.log('FAST-CODE LAP ENDS');
      return n;
    }, +step);
    const { profile } = await cdp.send('Profiler.stop');
    const byId = new Map(profile.nodes.map((n) => [n.id, n])), seen = new Map();
    let busy = 0;
    const walk = (n, path) => {
      const name = n.callFrame.functionName || '(no name)', own = !n.callFrame.url ? 0 : n.hitCount || 0, mine = !path.has(name);
      if (mine) path.add(name);
      let sum = own;
      for (const id of n.children || []) sum += walk(byId.get(id), path);
      if (mine) { path.delete(name); if (n.callFrame.url) seen.set(name, (seen.get(name) || 0) + sum); }
      return sum;
    };
    busy = walk(profile.nodes[0], new Set());
    const often = [...seen].filter(([, v]) => v >= Math.max(3, busy * 0.005)).map(([k]) => k);
    process.stderr.write(`FAST-CODE OFTEN ${JSON.stringify(often)}\n`);
    process.stderr.write(`FAST-CODE FRAMES ${frames}\n`);
  } finally { await b.close(); }
}

// (also a part of the perf check, tools/perf-budget.cjs)
function fastCode({ port = 5198, q = 'rapla=1&audru=1&city=rapla', step = 2 } = {}) {
  return new Promise((resolve, reject) => {
    const c = spawn(process.execPath, [__filename, 'child', String(port), q, String(step)], { env: { ...process.env, DEBUG: 'pw:browser' }, stdio: ['ignore', 'ignore', 'pipe'] });
    const size = new Map(), hot = new Set(), out = new Map(), errors = [];
    let rest = '', name = null, lap = false, frames = 0, bare = 0;          // bare: the size of a nameless function whose place in its file is not read yet
    const FILE = "(a file's own top level)";
    const flush = () => { if (bare) size.set('(no name)', Math.max(size.get('(no name)') || 0, bare)); bare = 0; };
    const line = (l) => {
      let m;
      if ((m = /generated bytecode for function: (\S*) \(0x/.exec(l))) { flush(); name = m[1] || '(no name)'; }
      else if (name != null && (m = /Bytecode length: (\d+)/.exec(l))) { if (name === '(no name)') bare = +m[1]; else size.set(name, Math.max(size.get(name) || 0, +m[1])); name = null; }
      // (a file's own top level has no name either, and runs once as the file loads: main.js's 60.2 KB stood under "(no name)"
      // beside the lap's little nameless functions and read as a busy one, 27 Dec 2026. It is told by where it begins:
      // the first place in the source that its bytecode names is 0, the file's first letter)
      else if (bare && (m = /\s(\d+) [ES]> 0x[0-9a-f]+ @/.exec(l))) { const k = +m[1] === 0 ? FILE : '(no name)'; size.set(k, Math.max(size.get(k) || 0, bare)); bare = 0; }
      else if ((m = /\[(?:marking|completed (?:compiling|optimizing)) 0x[0-9a-f]+ <JSFunction (\S*) \(sfi/.exec(l))) hot.add(m[1] || '(no name)');
      else if ((m = /bailout \(kind: [a-z-]+, reason: ([^)]*)\): begin\. deoptimizing 0x[0-9a-f]+ <JSFunction (\S*) \(sfi/.exec(l))) {
        if (lap && !/OSR/.test(m[1])) { const k = m[2] || '(no name)', o = out.get(k) || { n: 0, why: new Map() }; o.n++; o.why.set(m[1], (o.why.get(m[1]) || 0) + 1); out.set(k, o); }
      } else if (/FAST-CODE LAP BEGINS/.test(l)) lap = true;
      else if (/FAST-CODE LAP ENDS/.test(l)) lap = false;
      else if ((m = /FAST-CODE FRAMES (\d+)/.exec(l))) frames = +m[1];
      else if ((m = /FAST-CODE OFTEN (.*)/.exec(l))) { try { for (const k of JSON.parse(m[1])) hot.add(k); } catch {} }
      else if ((m = /FAST-CODE PAGE ERROR (.*)/.exec(l))) errors.push(m[1]);
    };
    c.stderr.setEncoding('utf8');
    c.stderr.on('data', (d) => { const ls = (rest + d).split('\n'); rest = ls.pop(); for (const l of ls) line(l); });
    c.on('error', reject);
    c.on('close', (code) => {
      if (rest) line(rest);
      flush();
      if (code !== 0 || !size.size || !frames) return reject(new Error(`the page did not run (exit ${code}, ${size.size} functions read, ${frames} frames)`));
      const kb = (n) => Math.round(n / 102.4) / 10;
      const all = [...size].sort((a, b) => b[1] - a[1]);
      const often = all.filter(([n]) => hot.has(n)).slice(0, 6).map(([n, v]) => ({ name: n, kb: kb(v) }));
      const once = all.filter(([n]) => !hot.has(n)).slice(0, 3).map(([n, v]) => ({ name: n, kb: kb(v) }));
      const thrown = [...out].sort((a, b) => b[1].n - a[1].n).slice(0, 5).map(([n, o]) => ({ name: n, times: o.n, why: [...o.why].sort((a, b) => b[1] - a[1])[0][0] }));
      const r = { frames, functions: size.size, marked: hot.size, biggestKB: often[0]?.kb ?? null, biggest: often[0]?.name ?? null, often, once,
        mostThrownOut: thrown[0]?.times ?? 0, mostThrownOutName: thrown[0]?.name ?? null, thrown, pageErrors: errors.length };
      r.lines = [
        `fast code: a lap of ${frames} frames, ${size.size} functions run, ${hot.size} of them often; V8's best compiler takes none over ${LIMIT_KB} KB of bytecode`,
        ...often.map((f) => `  ${String(f.kb).padStart(5)} KB  ${f.name}${f.kb > LIMIT_KB ? '   OVER THE LIMIT: it runs in the simpler compilers\' code' : f.kb > HOLD_KB ? '   at the limit: move a section of it into a function of its own' : ''}`),
        `  (run once or seldom, any size will do: ${once.map((f) => `${f.name} ${f.kb} KB`).join(', ')})`,
        `  thrown out of compiled code during the lap, the most: ${thrown.length ? thrown.map((f) => `${f.name} ${f.times}x (${f.why})`).join(', ') : 'none'}`,
        ...(r.mostThrownOut > HOLD_OUT ? [`  ${r.mostThrownOutName} IS IN A LOOP of being compiled and thrown out: it runs as the slowest code and makes memory for the collector`] : []),
        ...errors.map((e) => `  PAGE ERROR ${e}`),
      ];
      resolve(r);
    });
  });
}
module.exports = { fastCode };

if (require.main === module) {
  if (process.argv[2] === 'child') child().catch((e) => { console.error(e); process.exit(2); });
  else fastCode({ port: +(process.env.PORT || 5198), q: arg('q', 'rapla=1&audru=1&city=rapla'), step: +arg('step', 2) }).then((r) => {
    console.log(r.lines.join('\n'));
    const out = arg('json'); if (out) require('fs').writeFileSync(out, JSON.stringify(r, null, 1));
    process.exit(r.biggestKB > HOLD_KB || r.mostThrownOut > HOLD_OUT || r.pageErrors ? 1 : 0);
  }).catch((e) => { console.error(e.message); process.exit(2); });
}
