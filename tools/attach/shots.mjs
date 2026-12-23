// Pictures of a town at the end of a city's road, as the player sees it (dev server on :5198, or port=; software drawing, slow):
//   node tools/attach/shots.mjs <out dir> [q=<extra query>] [phone] [port=5198] name:x,z,bearing[,height,back] ...
// Each: the car set down on x, z facing the bearing (degrees by the compass) under the game's own chase camera; with a height the
// camera stands that many metres over the ground there instead, `back` metres behind the spot (20), looking at it.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), out = args.shift();
const opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const q = opt('q', 'city=tartu&fin=1'), phone = args.includes('phone'), port = opt('port', '5198'), wait = +opt('wait', '9000');
const shots = args.filter((a) => /^[\w-]+:-?[\d.]/.test(a)).map((a) => { const [n, v] = a.split(':'); return [n, ...v.split(',').map(Number)]; });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (/shader|WebGL|THREE|Failed to load|not finite/i.test(m.text()) && m.type() !== 'info') console.log('CONSOLE', m.text().slice(0, 300)); });
p.on('response', (r) => { if (r.status() >= 400) console.log(r.status(), r.url()); });
const t0 = Date.now();
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&${q}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(5000);
console.log('page up', Math.round((Date.now() - t0) / 1000), 's');
for (const [name, x, z, deg, height = 0, back = 20] of shots) {
  const yaw = (deg * Math.PI) / 180;
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
  await p.waitForTimeout(wait);
  // (the houses made in Blender come through the work queue, a step a frame, and a frame of software drawing is a second long)
  await p.waitForFunction(() => { const a = window.__game.remaster?.()?.info(); return !a || a.every((q) => q.done || !q.built); }, null, { timeout: 90000, polling: 1000 }).catch(() => console.log(name, 'not all built'));
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  if (height) {
    await p.evaluate(([x, z, yaw, h, back]) => {
      const g = __game, c = g.camera, y = g.world.heightAt(x, z);
      const put = () => { c.position.set(x - Math.sin(yaw) * back, y + h, z + Math.cos(yaw) * back); c.lookAt(x, y + 1.5, z); c.updateMatrixWorld(); };
      window.__held = put; const r = g.renderer, f = r.render.bind(r);
      if (!r.__was) { r.__was = f; r.render = (s, cam) => { if (cam === c && window.__held) window.__held(); f(s, cam); }; }
    }, [x, z, yaw, height, back]);
  } else await p.evaluate(() => { window.__held = null; });
  await p.waitForTimeout(3000);
  const r = await p.evaluate(() => { const g = __game, i = g.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: g.gfx.level, y: +g.car.pos?.y?.toFixed?.(2), ready: g.world.inMap?.(g.car.pos.x, g.car.pos.z) }; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  console.log(name, JSON.stringify(r), Math.round((Date.now() - t0) / 1000), 's');
}
await b.close();
