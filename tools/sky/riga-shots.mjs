// Pictures of a sky over Riga, out of the game itself (dev server on :5198; software drawing, some 2 minutes a view):
//   node tools/sky/riga-shots.mjs <out dir> sky+gate [seraph ...] [views=skyline,quay] [phone] [scale=1]
// skyline, east: a camera over the roofs (towards the sun, and away from it); the others the game's own chase camera, the car set down on a street.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
// a chase view: x, z, heading in degrees; a free one has the camera's height over the ground, its pitch and its field of view after them
const VIEWS = { skyline: [660, 545, 312, 22, 12, 70], quay: [742, 925, 312], street: [738.8, 504.1, 318], alberta: [752, -796, 294], east: [420, 560, 60, 24, 12, 70], bulvaris: [913.8, -40.7, 310] };
const args = process.argv.slice(2), out = args.shift(), opt = (k, d) => (args.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const phone = args.includes('phone'), views = opt('views', 'skyline,quay,street,east').split(','), skies = args.filter((a) => !a.includes('=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const sky of skies) {
  const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 }, deviceScaleFactor: +opt('scale', 1) });
  p.on('pageerror', (e) => console.log(sky, 'PAGEERR', e.message));
  p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log(sky, m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:5198/?drive&nointro&riga=1&city=riga&tune=1&sky=${sky}${opt('q', '') && '&' + opt('q', '')}`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
  await p.evaluate(() => {
    const c = __game.camera, was = Object.getPrototypeOf(c).updateMatrixWorld;
    c.updateMatrixWorld = function (f) {
      const v = window.__free;
      if (v) { c.position.set(v[0], v[1], v[2]); c.rotation.set(v[4], -v[3], 0, 'YXZ'); if (c.fov !== v[5]) { c.fov = v[5]; c.updateProjectionMatrix(); } }
      was.call(this, f);
      if (v) { const e = c.matrixWorld.elements; e[12] = v[0]; e[13] = v[1]; e[14] = v[2]; c.matrixWorldInverse.copy(c.matrixWorld).invert(); }
    };
  });
  await p.waitForTimeout(5000);
  for (const name of views) {
    const v = VIEWS[name];
    await p.evaluate(async ([x, z, deg, up, pitch, fov]) => {
      const R = Math.PI / 180;
      window.__free = null;
      await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw: deg * R });
      if (up) window.__free = [x, __game.world.heightAt(x, z) + up, z, deg * R, pitch * R, fov];
    }, v);
    // (all that belongs to the spot first, with nothing drawn meanwhile: a software card has seconds a frame)
    await p.evaluate(() => { const r = __game.renderer; r.was ??= r.render; r.render = () => {}; });
    await p.waitForTimeout(6000);
    await p.waitForFunction(() => !__game.jobs.pending, null, { timeout: 60000, polling: 1000 }).catch(() => console.log(name, 'still building'));
    await p.waitForTimeout(3000);
    await p.evaluate(() => { __game.renderer.render = __game.renderer.was; });
    await p.waitForTimeout(3000);
    await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
    // (the great clouds come in over five seconds of the game's clock, which goes slowly here)
    await p.evaluate(() => __game.scene.traverse((o) => { if (o.material?.uniforms?.uIn) o.material.uniforms.uIn.value = 1; }));
    const f0 = await p.evaluate(() => __game.renderer.info.render.frame);
    await p.waitForFunction((f) => __game.renderer.info.render.frame > f + 50, f0, { timeout: 200000 }).catch(() => {});
    await p.screenshot({ path: `${out}/${sky.replace(/\W/g, '-')}-${name}${phone ? '-phone' : ''}.png`, timeout: 180000 });
    console.log(sky, name, await p.evaluate(() => __game.renderer.info.render.calls), 'pieces');
  }
  await p.close();
}
await b.close();
