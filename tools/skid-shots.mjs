// Pictures of tyre marks on different ground (src/skidmarks.js, Martin 22 Nov 2026: marks on hand-laid paving,
// grass and gravel). Lays marks with a made-up sliding car along a line, then looks at them.
//   node tools/skid-shots.mjs <out dir> <name:x,z,heading-deg,length[,mode]> ...
// mode: slide (default, the rear sliding, the front a little), vary (the rear's slide builds and eases), roll (no slide: only a muddy tyre leaves prints),
// mud (slides over the first third, rolls after), arc (a hard slide round a circle of radius len/6).
// On grass (29 Dec 2026), all on one line's length: light (rolling, half the weight), land (rolls, flies 5 m, comes down hard, twice), start (the rear spins off from
// standing), brake (all four locked), side (broadside), cross (rolls out and slides back over it), all (the lot, side by side, 5 m apart).
// SKID_QUERY=city=hameenlinna adds to the page's address, SKID_PHONE=1 is a phone. Needs the vite dev server on :5173 and Playwright.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...spots] = process.argv.slice(2);
const args = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
const b = await chromium.launch({ args });
const p = await (await b.newContext(process.env.SKID_PHONE ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36' } : { viewport: { width: 1280, height: 720 } })).newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error') console.log('console', m.type(), m.text().slice(0, 200)); });
await p.goto(`http://127.0.0.1:5173/?drive&nointro${process.env.SKID_QUERY ? '&' + process.env.SKID_QUERY : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.skids, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const spot of spots) {
  const [name, rest] = spot.split(':');
  const [x, z, hd, len, mode = 'slide'] = rest.split(',');
  const yaw = +hd * Math.PI / 180;
  // the car itself out of the way, the place loaded and built
  await p.evaluate(async ([x, z, yaw]) => {
    await __game.world.loadAround(x, z, 300);
    __game.place({ x: x - Math.sin(yaw) * 40, z: z + Math.cos(yaw) * 40, yaw });
  }, [+x, +z, yaw]);
  await p.waitForTimeout(14000);
  const looks = await p.evaluate(([x0, z0, yaw, len, mode0, top]) => {
    const g = __game, sk = g.skids(), fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = -fz, rz = fx;
    const h = (a, b, y) => (top ? g.world.groundAt(a, b, y ?? 999) : g.world.heightAt(a, b));
    const seen = [], modes = mode0 === 'all' ? ['light', 'roll', 'land', 'start', 'brake', 'slide', 'side'] : [mode0];
    modes.forEach((mode, n) => {
      const off = mode0 === 'all' ? (n - 3) * 5 : 0, x = x0 + rx * off, z = z0 + rz * off;
      const car = { x, z, y: h(x, z), yaw, steer: 0, a: 1.3, b: 1.4, spec: { track: 1.55, wheelbase: 2.7, tyreWidth: [0.225, 0.245] }, skidF: 0, skidR: 0, rubF: 0, rubR: 0, load: 1, airborne: false, airTime: 0, landed: 0, ax: 0, vx: 14, vy: 0 };
      const step = 0.08;
      for (let pass = 0; pass < (mode === 'cross' ? 2 : 1); pass++) for (let q = 0; q <= len; q += step) {
        const d = pass ? len - q : q, face = pass ? yaw + Math.PI : yaw;
        const slide = pass || ['slide', 'vary', 'side'].includes(mode) || (mode === 'mud' && d < len / 3), bend = ['slide', 'vary', 'mud', 'side', 'cross'].includes(mode) ? 1.2 : 0.25;
        const dx = Math.sin(d / 5 + pass) * bend;
        car.x = x + fx * d + rx * dx; car.z = z + fz * d + rz * dx;
        car.yaw = face + (mode === 'side' ? 1.15 : slide ? 0.35 * Math.sin(d / 5) : 0);
        car.vx = mode === 'start' ? 1 + d * 0.5 : 14; car.ax = mode === 'start' ? 4 : mode === 'brake' ? -6 : 0;
        car.load = mode === 'light' ? 0.45 : 1;
        car.skidR = slide ? (mode === 'vary' ? 0.12 + 0.7 * Math.abs(Math.sin(d / 9)) : 0.75) : 0; car.rubR = slide ? 8 : 0; car.skidF = slide ? 0.3 : 0; car.rubF = slide ? 4 : 0;
        if (mode === 'side') { car.skidF = car.skidR = 0.9; car.rubF = car.rubR = 12; }
        if (mode === 'start') { car.skidR = Math.max(0, 1 - d / 16); car.rubR = 12 * car.skidR; }
        if (mode === 'brake') { car.skidF = 0.85; car.skidR = 0.5 + 0.4 * Math.sin(d); car.rubF = car.rubR = 9; }
        if (mode === 'arc') {           // round a circle ahead, the tail out
          const R = len / 6, th = d / R, cx = x + fx * R * 2, cz = z + fz * R * 2;
          car.x = cx - Math.cos(th) * R; car.z = cz - Math.sin(th) * R; car.yaw = th + 0.6; car.skidR = 0.9; car.rubR = 11; car.vx = 7; car.skidF = 0.25;
        }
        const fly = mode === 'land' && ((d > 6 && d < 11) || (d > 21 && d < 24));
        if (fly) { car.airborne = true; car.airTime += step / 14; car.load = 0; } else { if (car.airborne) car.landed = d < 15 ? 5 : 2.5; car.airborne = false; car.airTime = 0; }
        car.y = h(car.x, car.z, car.y + 1) + (fly ? 1 : 0);
        sk.update(car);
        if (!n && Math.abs(d % 2) < step) seen.push(sk.lookAt(car.x, car.z, car.y));
      }
      car.inWater = true; sk.update(car);
    });
    return seen.join('');
  }, [+x, +z, yaw, +len, mode, !!process.env.SKID_TOP]);
  // looking along the marks from behind and above, then down on them
  for (const [view, back, up, ahead] of [['along', 6, 1.8, 0.5], ['high', 3, 4.5, 0.35], ['close', -2, 1.6, 0.25]]) {
    await p.evaluate(([x, z, yaw, len, back, up, ahead, top]) => {
      const g = __game, fx = Math.sin(yaw), fz = -Math.cos(yaw);
      const ex = x - fx * back, ez = z - fz * back, tx = x + fx * len * ahead, tz = z + fz * len * ahead;
      // SKID_TOP=1: marks on a roof or bridge deck (the topmost drivable ground there)
      const h = top ? (a, b) => g.world.groundAt(a, b, 999) : (a, b) => g.world.heightAt(a, b);
      const y0 = h(ex, ez), y1 = h(tx, tz);
      window.__cam = [ex, y0 + up, ez, tx, y1, tz, 55];
    }, [+x, +z, yaw, +len, back, up, ahead, !!process.env.SKID_TOP]);
    await p.waitForTimeout(5000);
    const file = `${out}/${name}-${view}.png`;
    await p.screenshot({ path: file, timeout: 180000 });
    console.log(file, 'looks every 2 m:', looks, '(1 tarmac, 2 setts/blocks, 3 grass, 4 gravel, 5 dirt, 0 water)');
  }
  await p.evaluate(() => { window.__cam = null; });
}
await b.close();
