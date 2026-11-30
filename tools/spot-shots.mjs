// The small pictures of the map spots (Tallinn's src/world/tln/spots.js, Tartu's src/world/spots.js):
// public/spots/<id>.webp, 384x216.
//   node tools/spot-shots.mjs [id,id...] [city=tartu]
// Needs the vite dev server on :5173, Playwright and Python with Pillow (for the webp). Each spot: the car put
// there, its picture taken from just above and behind it (or from the camera below), with the HUD hidden.
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import { mkdirSync } from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).filter((a) => a.includes('=')).map((a) => a.split('=')));
const only = process.argv.slice(2).find((a) => !a.includes('='))?.split(',');
const tartu = arg.city === 'tartu';
const out = new URL('../public/spots/', import.meta.url).pathname;
mkdirSync(out, { recursive: true });
// a camera of its own: eye and look as [x, height over the car, z]
const CAM = {
  oldtown: { eye: [-5699, 5, 2893], look: [-5704, 15, 2960] },
  kadriorg: { eye: [-3185, 14, 2842], look: [-3105, 5, 2776] },
  teletorn: { eye: [2262, 6, -1190], look: [2307, 95, -940], fov: 72 },
  airport: { eye: [-2560, 36, 5380], look: [-2625, 4, 5215] },
  rocca: { eye: [-12047, 5, 3111], look: [-12057, 7, 3040] },
  nomme: { eye: [-9098, 4, 8565], look: [-9135, 6, 8474] },
  fkkart: { eye: [-12474, 11, 6399], look: [-12530, -2, 6362] },
  kopli: { eye: [-9612.4, 6, 49.7], look: [-9555.9, 0, 33.1] },
  // Tartu: the museum from over the runway, its roof plates and the long roof up to the west edge
  erm: { eye: [3020, 14, 880], look: [2800, 10, 1020], fov: 60 },
};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 768, height: 432 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:5173/?drive&nointro${tartu ? '' : '&tln=1&city=tallinn'}&q=high`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(4000);
const spots = await p.evaluate(() => __game.spots.map(({ id, x, z, yaw }) => ({ id, x, z, yaw })));
for (const s of spots) {
  if (only && !only.includes(s.id)) continue;
  await p.evaluate(async (s) => { await __game.world.loadAround(s.x, s.z, 400); __game.place({ x: s.x, z: s.z, yaw: s.yaw }); }, s);
  await p.waitForTimeout(16000);
  await p.evaluate(([s, c]) => {
    const g = __game, y = g.car.y, fx = Math.sin(s.yaw), fz = -Math.cos(s.yaw);
    window.__cam = c ? [c.eye[0], y + c.eye[1], c.eye[2], c.look[0], y + c.look[1], c.look[2], c.fov || 60]
      : [s.x - fx * 14, y + 7, s.z - fz * 14, s.x + fx * 60, y + 4, s.z + fz * 60, 60];
    for (const el of document.body.children) if (!el.contains(g.renderer.domElement)) el.style.visibility = 'hidden';
  }, [s, CAM[s.id]]);
  await p.waitForTimeout(3000);
  const png = `${out}${s.id}.png`;
  await p.screenshot({ path: png, timeout: 180000 });
  await p.evaluate(() => { window.__cam = null; for (const el of document.body.children) el.style.visibility = ''; });
  execFileSync('python3', ['-c', `from PIL import Image; import os; im = Image.open('${png}').convert('RGB').resize((384, 216), Image.LANCZOS); im.save('${out}${s.id}.webp', quality=72, method=6); os.remove('${png}')`]);
  console.log('spot', s.id);
}
await b.close();
