// What an iPhone 13 holds on a long jump off the ERM's roof: the run-up on the runway, 2.3 km of bounces over the town, the
// landing.
//   node tools/phone-flight-memory.cjs [port=5198] [q=extra&query] [json=out.json] [v]          (dev server; a minute and a half)
//
// Martin, 24 Dec 2026: "iphone 13 on chrome. got a crash during the air phase (or landing) of the erm jump. with the bumps ... do an
// erm jump run and boing over the city to 2000m". At 100 m/s the map, the houses, the places and the parked cars of half the town
// come and go under the car in half a minute, which no other phone pass does. And those count the page alone: the car worker's
// own memory (120 MB here, 240 in Safari's engine, which every browser on an iPhone is) was in none of their figures.
//
// The page is the perf check's phone (Chromium dressed as an iPhone 13, sideways), the car a Rocket set along the path of a real jump at its
// own pace (tools/fixtures/ermflight.json). Counted four times a second, garbage included: canvases, what is on the graphics
// card, the page's scripts and every worker's, MB; and for how many seconds a car worker was there at all, from 5 s after the
// roof to the last touch at 27 s (a phone builds no parked cars in the air, src/flying.js, and that worker ends with its job: 23 s before, 0 since). Safari's
// engine clears a worker's memory far later than this one does, so the megabytes compare one build with another; they are not a phone's own.
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'perf-budget.cjs'), 'utf8');
const tracker = eval(`(${src.slice(src.indexOf('const tracker = ') + 16, src.indexOf('\n};', src.indexOf('const tracker = ')) + 2)})`);
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const PATH = JSON.parse(fs.readFileSync(path.join(__dirname, 'fixtures/ermflight.json'))).at;

// in the page: the car goes from where it stands to the path's start, faster and faster, and then along the path
const fly = (P) => new Promise((done) => {
  const car = __game.car, x0 = car.x, z0 = car.z, dx = P[0] - x0, dz = P[1] - z0, run = Math.hypot(dx, dz), T0 = run / 60, n = P.length / 6, t0 = performance.now();
  const turn = (a, b, f) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * f;
  const step = () => {
    const t = (performance.now() - t0) / 1000 - T0, c = __game.car;
    window.__flight = t;
    if (t < 0) {
      const f = 1 + t / T0;
      c.x = x0 + dx * f * f; c.z = z0 + dz * f * f; c.yaw = Math.atan2(dx, -dz); c.vx = 2 * f * run / T0; c.vy = 0;
    } else {
      const k = Math.min(n - 2, Math.floor(t * 10)), a = k * 6, b = a + 6, f = Math.min(1, t * 10 - k), at = (i) => P[a + i] + (P[b + i] - P[a + i]) * f;
      const vx = (P[b] - P[a]) * 10, vz = (P[b + 1] - P[a + 1]) * 10;
      c.x = at(0); c.z = at(1); c.y = at(2); c.yaw = turn(P[a + 3], P[b + 3], f); c.pitch = turn(P[a + 4], P[b + 4], f); c.roll = turn(P[a + 5], P[b + 5], f);
      c.vx = vx * Math.sin(c.yaw) - vz * Math.cos(c.yaw); c.vy = vx * Math.cos(c.yaw) + vz * Math.sin(c.yaw); c.vyUp = (P[b + 2] - P[a + 2]) * 10;
      if (t * 10 >= n - 1) { done(Math.round(t * 10) / 10); return; }
    }
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
});

// { before, landed: { total, canvas, gl, heap, workers }, most: { ..., t }, workersMost, carWorkerS, errors }
async function flightMemory({ port = 5198, extra = '', log = () => {} } = {}) {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
  const errors = [];
  try {
    const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
    await ctx.addInitScript(tracker);
    // (nothing is drawn: the software card's frames of a second each would leave out most of what a flight builds)
    await ctx.addInitScript(() => { const P = WebGL2RenderingContext.prototype; for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) P[k] = function () {}; });
    const p = await ctx.newPage();
    p.on('pageerror', (e) => errors.push(e.message)); p.on('crash', () => errors.push('the page crashed'));
    // the page's workers, each asked through the inspector for what its own scripts hold
    const cdp = await ctx.newCDPSession(p), workers = new Map(), wait = new Map();
    let key = 0;
    cdp.on('Target.attachedToTarget', (e) => workers.set(e.sessionId, e.targetInfo.url));
    cdp.on('Target.detachedFromTarget', (e) => workers.delete(e.sessionId));
    cdp.on('Target.receivedMessageFromTarget', (e) => { const m = JSON.parse(e.message); wait.get(m.id)?.(m.result); wait.delete(m.id); });
    await cdp.send('Target.setAutoAttach', { autoAttach: true, waitForDebuggerOnStart: false, flatten: false });
    const ask = (sessionId, method) => new Promise((go) => {
      const id = ++key;
      wait.set(id, go);
      setTimeout(() => { if (wait.delete(id)) go(null); }, 1000);
      cdp.send('Target.sendMessageToTarget', { sessionId, message: JSON.stringify({ id, method }) }).catch(() => { if (wait.delete(id)) go(null); });
    });
    const MB = (r) => (r ? (r.usedSize + (r.backingStorageSize || 0)) / 1e6 : 0);
    const read = async () => {
      const [m, h, ...w] = await Promise.all([p.evaluate(() => ({ ...__perf(), t: window.__flight ?? null })), cdp.send('Runtime.getHeapUsage'), ...[...workers.keys()].map((s) => ask(s, 'Runtime.getHeapUsage'))]);
      const heap = Math.round(MB(h)), own = Math.round(w.reduce((a, r) => a + MB(r), 0));
      return { total: m.canvas + m.gl + heap + own, canvas: m.canvas, gl: m.gl, heap, workers: own, t: m.t };
    };
    const settled = async () => {
      await cdp.send('HeapProfiler.collectGarbage');
      for (const s of workers.keys()) await ask(s, 'HeapProfiler.collectGarbage');
      await p.waitForTimeout(300);
      return read();
    };
    const say = (r) => `${r.total} MB (canvases ${r.canvas}, card ${r.gl}, scripts ${r.heap}, workers ${r.workers})`;

    // (the first DRIVE at the foot of the runway, as after a jump there on the map)
    await p.goto(`http://localhost:${port}/?gfx=auto&city=tartu&here=3426,749,0${extra ? '&' + extra : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
    await p.waitForTimeout(6000);
    await p.evaluate(() => { __game.setCar('rocket', true); });
    await p.waitForTimeout(3000);
    await p.evaluate(() => { __game.startDriving(); });
    await p.waitForTimeout(12000);
    const before = await settled();
    log(`on the runway: ${say(before)}`);
    let most = null, workersMost = 0, carWorkerS = 0, on = true, last = performance.now();
    // (src/cars/models/worker.js, or worker-xxxx.js in a built game)
    const carWorker = () => [...workers.values()].some((u) => /\/(models\/worker\.js|worker-[\w-]+\.js)/.test(u));
    const watch = (async () => {
      while (on) {
        const r = await read().catch(() => null), now = performance.now();
        if (r?.t > 5 && r.t < 28 && carWorker()) carWorkerS += (now - last) / 1000;
        last = now;
        if (r) {
          if (!most || r.total > most.total) most = r;
          workersMost = Math.max(workersMost, r.workers);
          if (process.argv.includes('v')) log(`  ${String(r.t === null ? '' : r.t.toFixed(1)).padStart(6)} s  ${say(r)}`);
        }
        await new Promise((go) => setTimeout(go, 250));
      }
    })();
    await p.evaluate(`(${fly})(${JSON.stringify(PATH)})`);
    await p.waitForTimeout(3000);
    on = false;
    await watch;
    log(`the most, ${most.t?.toFixed(1)} s from the roof's edge: ${say(most)}; the workers' most ${workersMost} MB; a car worker there for ${carWorkerS.toFixed(1)} s of the flight`);
    const landed = await settled();
    log(`landed: ${say(landed)}`);
    return { before, most, workersMost, carWorkerS: +carWorkerS.toFixed(1), landed, errors };
  } finally { await browser.close(); }
}

module.exports = { flightMemory };

if (require.main === module) {
  (async () => {
    const r = await flightMemory({ port: arg('port', 5198), extra: arg('q', ''), log: console.log });
    if (r.errors.length) console.log(`page errors ${r.errors.length}: ${r.errors.slice(0, 3).join(' | ')}`);
    const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(r, null, 1));
  })().catch((e) => { console.error(e); process.exit(1); });
}
