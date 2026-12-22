// Pictures of Hämeenlinna's streets from a driver's place, one street of each kind of house, with what a frame draws:
//   node tools/hml-street-shots.mjs <out dir> [q=<extra query>] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each shot names a point: the camera stands on the nearest street there, over its right half, 1.6 m up, looking along
// it (`turn` the other way, `look` degrees to the side, `at` the camera and what it looks at given whole).
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
export const VIEWS = {
  palo: { p: [2700, 990] }, raati: { p: [2440, 915] }, square: { p: [2520, 905] },
  villa: { p: [1082, 1169] }, villa2: { p: [1324, 1657] }, villa3: { p: [4055, 169] },
  vet: { p: [3235, -647] }, vet2: { p: [630, 1638] }, vet3: { p: [2808, -946] },
  row: { p: [-1150, 1748] }, row2: { p: [3020, -1073] }, new: { p: [-2718, 2446] }, new2: { p: [6584, -458] },
  block40: { p: [1753, 927] }, block50: { p: [1511, 966] }, block50b: { p: [2765, 715] }, block70: { p: [2170, 738] },
  block70b: { p: [4241, 251] }, block70c: { p: [3193, -336] }, block90: { p: [2527, -660] }, block20: { p: [1954, 1735] },
};
const args = process.argv.slice(2), out = args.shift();
mkdirSync(out, { recursive: true });
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 900)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&fin=1&city=hameenlinna${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(3000);
for (const name of names.length ? names : Object.keys(VIEWS)) {
  const V = VIEWS[name];
  if (!V) { console.log('no view', name); continue; }
  const cam = await p.evaluate(async (V) => {
    const W = __game.world;
    await W.loadAround(V.p[0], V.p[1], 300);
    let e = V.eye, t = V.to;
    if (!e) {
      let best = 1e9, a = null, d = null, w = 6;
      for (const r of W.vectors.roads) {
        if (!/Tänav|Tee|maantee|Põhi|Tugi|Kõrval/i.test(r.type) || r.e) continue;
        for (let i = 1; i < r.pts.length; i++) {
          const [ax, az] = r.pts[i - 1], [bx, bz] = r.pts[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz) || 1;
          const u = Math.max(0, Math.min(1, ((V.p[0] - ax) * dx + (V.p[1] - az) * dz) / l / l)), px = ax + dx * u, pz = az + dz * u, D = Math.hypot(px - V.p[0], pz - V.p[1]);
          if (D < best) { best = D; a = [px, pz]; d = [dx / l, dz / l]; w = r.w; }
        }
      }
      if (V.turn) d = [-d[0], -d[1]];
      e = [a[0] - d[1] * w * 0.22, 1.6, a[1] + d[0] * w * 0.22];
      const g = (V.look || 0) * Math.PI / 180, lx = d[0] * Math.cos(g) - d[1] * Math.sin(g), lz = d[1] * Math.cos(g) + d[0] * Math.sin(g);
      t = [e[0] + lx * 30, 2.2, e[2] + lz * 30];
    }
    __game.place({ x: e[0], z: e[2], yaw: Math.atan2(t[0] - e[0], -(t[2] - e[2])) });
    return { e, t };
  }, V);
  await p.waitForTimeout(+process.env.WAIT || 12000);
  await p.evaluate(({ e, t }) => { const h = (x, z) => __game.world.heightAt(x, z); window.__cam = [e[0], h(e[0], e[2]) + e[1], e[2], t[0], h(e[0], e[2]) + t[1], t[2], 62]; const c = __game.car; c.x += 400; }, cam);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info; return [i.render.calls, Math.round(i.render.triangles / 1000)]; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  console.log(name.padEnd(9), r[0], 'pieces', r[1], 'thousand triangles', cam.e.map((v) => +v.toFixed(1)).join(','), await p.evaluate(() => JSON.stringify(__game.hmlParts?.() || '')));
}
await b.close();
