// What an iPhone 13 holds when the car is put across town: a drive in Tartu's centre, a map jump out to the ERM and
// a drive about it, then H back to the centre.
//   node tools/phone-jump-memory.cjs [port=5198] [q=extra&query] [json=out.json]
//
// Martin, 11 Dec 2026: "Iphone 13 update. In Tartu driving around, I think it was in ERM and then respawned in city
// center and it crashed. however it seems to be happening in quite a bit of different places". The perf check's phone
// passes hop along one part of the map, or make one jump from the start; none puts the car back into the centre from
// a place it has been driving in, when the pictures and models of the place left behind and those of the centre coming
// back are on the phone together.
//
// The page is the perf check's phone (Chromium dressed as an iPhone 13, sideways) and the count is the check's own
// (tools/perf-budget.cjs `tracker`): canvases + what is on the graphics card + the page's scripts' memory, MB. Read
// after each part (after a garbage collection), and the most it held in each part, read every 100 ms with the
// garbage included (a phone's browser counts that too until it is collected). Needs the dev server.
const { chromium, devices } = require('playwright');
const fs = require('fs'), path = require('path');
const src = fs.readFileSync(path.join(__dirname, 'perf-budget.cjs'), 'utf8');
const tracker = eval(`(${src.slice(src.indexOf('const tracker = ') + 16, src.indexOf('\n};', src.indexOf('const tracker = ')) + 2)})`);
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };

// { parts: { name: { total, canvas, gl, heap, most, glPeak } }, most, errors }
async function jumpMemory({ port = 5198, extra = '', log = () => {} } = {}) {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
  const errors = [], parts = {};
  try {
    const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
    await ctx.addInitScript(tracker);
    const p = await ctx.newPage();
    p.on('pageerror', (e) => errors.push(e.message));
    await p.goto(`http://localhost:${port}/?gfx=auto&city=tartu${extra ? '&' + extra : ''}`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
    await p.waitForTimeout(8000);
    await p.evaluate(() => {
      window.__most = 0; window.__mostAt = null;
      setInterval(() => { const m = __perf(), t = m.canvas + m.gl + m.heap; if (t > __most) { __most = t; __mostAt = m; } }, 100);
      __game.startDriving();
    });
    const part = async (name) => {
      const r = await p.evaluate(async () => {
        const most = __most, at = __mostAt, glPeak = __perf().glPeak;
        try { window.gc?.(); } catch {}
        await new Promise((r) => setTimeout(r, 300));
        const m = __perf();
        __most = 0; __mostAt = null; __perfPeak();
        const t = __game.tex?.() || {};
        return { total: m.canvas + m.gl + m.heap, canvas: m.canvas, gl: m.gl, heap: m.heap, most, mostAt: at, glPeak, packed: t.packed ?? null, packedMB: Math.round(t.packedMB ?? 0), restingMB: Math.round(t.restingMB ?? 0) };
      });
      parts[name] = r;
      log(`${name}: ${r.total} MB after it (canvases ${r.canvas}, card ${r.gl}, scripts ${r.heap}); the most ${r.most}${r.mostAt ? ` (canvases ${r.mostAt.canvas}, card ${r.mostAt.gl}, scripts ${r.mostAt.heap})` : ''}, card peak ${r.glPeak}; ${r.packed} pictures packed in ${r.packedMB} MB, ${r.restingMB} MB resting`);
    };
    const hops = async (R, far, each = 4000) => {
      const out = [];
      for (let i = 1, d0 = 0; i < R.length && d0 < far; i++) {
        const [x0, z0] = R[i - 1], [x1, z1] = R[i], d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / 120);
        for (let k = 1; k <= n; k++) out.push([x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, Math.atan2(x1 - x0, -(z1 - z0))]);
        d0 += d;
      }
      for (const h of out) {
        await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, h);
        await p.waitForTimeout(each);
      }
    };
    await p.waitForTimeout(15000);
    await part('DRIVE');
    await hops(require('./freeze-routes.cjs').centre, 1200);
    await part('1.2 km through the centre');
    // out to the ERM by its star on the map, and about it: the runway, the foot of the roof, up on the roof, the far end
    const erm = await p.evaluate(() => { const s = __game.spots.find((q) => q.id === 'erm'); return s && { x: s.x, z: s.z, to: s.to }; });
    if (!erm) throw new Error('no ERM spot');
    await p.evaluate(() => { const s = __game.spots.find((q) => q.id === 'erm'); return __game.dropAt(s.x, s.z, s); });
    await p.waitForTimeout(15000);
    await part('map jump to the ERM');
    const [tx, tz] = erm.to, dx = tx - erm.x, dz = tz - erm.z, L = Math.hypot(dx, dz);
    await hops([[erm.x, erm.z], [tx, tz], [tx + dx / L * 300, tz + dz / L * 300], [tx - dz / L * 150, tz + dx / L * 150], [erm.x, erm.z]], 5000);
    await part('about the ERM');
    // H: back to the lap's start in the centre
    await p.evaluate(() => __game.goHome());
    await p.waitForTimeout(30000);
    await part('H back to the centre');
    await hops(require('./freeze-routes.cjs').centre, 600);
    await part('600 m on through the centre');
    const most = Math.max(...Object.values(parts).map((r) => r.most));
    return { parts, most, errors };
  } finally { await browser.close(); }
}

module.exports = { jumpMemory };

if (require.main === module) {
  (async () => {
    const r = await jumpMemory({ port: arg('port', 5198), extra: arg('q', ''), log: console.log });
    console.log(`the most on the way ${r.most} MB`);
    if (r.errors.length) console.log(`page errors ${r.errors.length}: ${r.errors.slice(0, 3).join(' | ')}`);
    const j = arg('json', ''); if (j) fs.writeFileSync(j, JSON.stringify(r, null, 1));
  })().catch((e) => { console.error(e); process.exit(1); });
}
