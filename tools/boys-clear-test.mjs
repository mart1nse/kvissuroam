// The car can never run into the Äksi jogger, the two boys with him, or the two boys in Kärkna (Martin 10 Dec 2026:
// "make sure that you cannot run into them"). node tools/boys-clear-test.mjs [port]   (vite dev server, Playwright)
// For each of them: the car put down right on him, and the car coasting at him from 35 m at 30, 60 and 100 km/h,
// head on and sliding sideways. Each frame, how far he is from the car's body (its half length and width); a
// figure is about 0.25 m round, so anything under 0.3 m fails. Prints the nearest per case and FAIL / ok.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [port = '5173'] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${port}/?drive&nointro`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
// (drawing off, as in tools/freeze-profile.cjs: the game then runs at 60 frames a second without a graphics card)
await p.evaluate(() => { __game.renderer.render = () => {}; });
await p.waitForTimeout(5000);
const figs = (where) => p.evaluate((where) => {
  const g = __game;
  if (where === 'karkna') return g.karkna().boys.map((b, i) => ({ name: `Kärkna boy ${i + 1}`, i }));
  return [{ name: 'Äksi jogger', i: -1 }, ...g.aksi().boys.map((b, i) => ({ name: `Äksi boy ${i + 1}`, i }))];
}, where);
async function go(x, z, yaw) {
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
  await p.waitForTimeout(12000);
}
// one case: put the car `back` metres from the figure, heading `turn` off straight at him, at `kmh`, sliding `slide` m/s
async function run(where, f, back, kmh, slide) {
  return p.evaluate(async ([where, i, back, kmh, slide]) => {
    const g = __game, car = g.car;
    const fig = () => (where === 'karkna' ? g.karkna().boys[i].fig : i < 0 ? g.aksi().man : g.aksi().boys[i].fig).group.position;
    if (where === 'aksi') window.__joggerS = 60;                // (held still on the loop so the car can aim at them)
    await new Promise((r) => setTimeout(r, 600));
    const P = fig();
    // the way the car travels points at him; sliding, its nose is turned off that by the slide
    const aim = where === 'karkna' ? 2.6 : 0.4, yaw = aim - Math.atan2(slide, Math.max(1, kmh / 3.6));
    const fx = Math.sin(aim), fz = -Math.cos(aim);
    g.place({ x: P.x - fx * back, z: P.z - fz * back, yaw });
    await new Promise((r) => setTimeout(r, 2500));          // (GETTING READY holds the car a moment)
    car.vx = kmh / 3.6; car.vy = slide;
    let near = Infinity, moved = 0;
    const x0 = car.x, z0 = car.z;
    const t0 = performance.now();
    await new Promise((done) => {
      const tick = () => {
        // (driven along a set line straight through where he stood and 8 m past, the nose held, physics or not)
        const gone = Math.hypot(kmh / 3.6, slide) * (performance.now() - t0) / 1000;
        if (back > 0 && gone < back + 8) { car.x = x0 + fx * gone; car.z = z0 + fz * gone; car.yaw = yaw; car.vx = kmh / 3.6; car.vy = slide; car.yawRate = 0; }
        const Q = fig(), s = Math.sin(car.yaw), c = Math.cos(car.yaw), px = Q.x - car.x, pz = Q.z - car.z;
        const along = Math.abs(px * s - pz * c) - car.halfLen, across = Math.abs(px * c + pz * s) - car.halfWid;
        const d = along > 0 && across > 0 ? Math.hypot(along, across) : Math.max(along, across);
        if (Math.abs(Q.y - car.y) < 3) near = Math.min(near, d);
        moved = Math.max(moved, Math.hypot(car.x - x0, car.z - z0));
        if (performance.now() - t0 < 5000) requestAnimationFrame(tick); else done();
      };
      requestAnimationFrame(tick);
    });
    return [near, moved];
  }, [where, f.i, back, kmh, slide]);
}
let fails = 0;
for (const [where, at] of [['karkna', [-3010, -5915, -1.1]], ['aksi', [-1760, -13175, 0]]]) {
  await go(...at);
  for (const f of await figs(where)) {
    for (const [back, kmh, slide, what] of [[0, 0, 0, 'put down on him'], [35, 30, 0, '30 km/h at him'], [35, 60, 0, '60 km/h at him'], [45, 100, 0, '100 km/h at him'], [35, 50, 6, '50 km/h sliding at him']]) {
      const [d, moved] = await run(where, f, back, kmh, slide);
      const bad = !(d >= 0.3) || (back > 0 && moved < back * 0.8);      // (a car that never got there tests nothing)
      fails += bad;
      console.log(`${bad ? 'FAIL' : 'ok  '} ${f.name}, ${what}: nearest ${d.toFixed(2)} m from the car's body, the car went ${moved.toFixed(0)} m`);
    }
  }
}
await p.evaluate(() => { delete window.__joggerS; });
console.log(fails ? `${fails} FAILED` : 'all clear');
await b.close();
process.exit(fails ? 1 : 0);
