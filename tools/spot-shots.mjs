// The small pictures of the map spots (Tallinn's src/world/tln/spots.js, Tartu's src/world/spots.js, Pärnu's
// src/world/prn/spots.js): public/spots/<id>.webp, 384x216.
//   node tools/spot-shots.mjs [id,id...] [city=tartu|parnu|rapla|helsinki|riga] [q=fin=1] [port=5173]
// Needs the vite dev server on :5173, Playwright and Python with Pillow (for the webp). Each spot: the car put
// there, its picture taken from just above and behind it (or from the camera below), with the HUD hidden.
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import { mkdirSync } from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).filter((a) => a.includes('=')).map((a) => a.split('=')));
const only = process.argv.slice(2).find((a) => !a.includes('='))?.split(',');
const tartu = arg.city === 'tartu', parnu = arg.city === 'parnu', rapla = arg.city === 'rapla', helsinki = arg.city === 'helsinki';
const out = new URL('../public/spots/', import.meta.url).pathname;
mkdirSync(out, { recursive: true });
// a camera of its own: eye and look as [x, height over the car, z]
const CAM = {
  oldtown: { eye: [-5699, 5, 2893], look: [-5704, 15, 2960] },
  kadriorg: { eye: [-3051.9, 6, 2793.1], look: [-3116.5, 6, 2772.0] },
  teletorn: { eye: [2262, 6, -1190], look: [2307, 95, -940], fov: 72 },
  airport: { eye: [-2560, 36, 5380], look: [-2625, 4, 5215] },
  nomme: { eye: [-9155, 4, 8421], look: [-9196, 5, 8311] },
  fkkart: { eye: [-12474, 11, 6399], look: [-12530, -2, 6362] },
  kopli: { eye: [-9514.7, 5, 18.1], look: [-9559.4, 0, 34.3] },
  // (q=fin=1) Tapa's autocross: along the bank to the finish, its tyres, boards and flags, the race trucks behind
  tapacross: { eye: [13577.8, 6.8, 3399.2], look: [13563.1, 1.6, 3446.6], fov: 56 },
  // Tapa's station over the end of its first platform, the bus yard behind the camera
  tapajaam: { eye: [15720, 11, 2473], look: [15668, 1.5, 2449], fov: 58 },
  // Tartu: the museum from over the runway, its roof plates and the long roof up to the west edge
  erm: { eye: [3020, 14, 880], look: [2800, 10, 1020], fov: 60 },
  // Rõngu: the bakery's pub from across the highway
  rongupagar: { eye: [-8398, 4, 14232], look: [-8374.5, 4.4, 14256], fov: 46 },
  // Pärnu: the Mud Baths from the garden (behind the spot stand the park's trees)
  prnmud: { eye: [2748, 4, 3046], look: [2737, 6, 3088], fov: 62 },
  // Endla over the flag lawn, the two towers at the edges
  endla: { eye: [2730, 7, 1790], look: [2744, 5, 2048], fov: 36 },
  // Rapla: the kart track from over the grid's end, up the wrapped bundles to the S-bends
  raplakart: { eye: [14, 9, 92], look: [-4, 0, 50], fov: 62 },
  // the church's twin spires from the stone bridge; the station over its flower bed; the octagon; the steam engine
  raplakirik: { eye: [-2772, 8, 1812], look: [-2742, 20, 1752], fov: 64 },
  raplajaam: { eye: [-584, 5, 3354], look: [-548, 3, 3320], fov: 60 },
  // (city=helsinki q=fin=1) Vantaa's kart track: into the bends under the rock
  vantaa: { eye: [50, 5, -8407.7], look: [87.5, 3, -8425.3], fov: 62 },
  // Helsinki: the Cathedral over its steps, the station's stone men, Oodi from the square, the tower from the track, the coaster over its fence, MyStar from the quay
  senaatintori: { eye: [388, 7, 9998], look: [366, 17, 9880], fov: 52 },
  kauppatori: { eye: [512, 9, 10139], look: [600, 3, 10166], fov: 58 },
  rautatientori: { eye: [-204, 4, 9834], look: [-216, 11, 9780], fov: 62 },
  kansalaistori: { eye: [-462, 6, 9474], look: [-386, 9, 9425], fov: 60 },
  stadion: { eye: [-942, 5, 7878], look: [-990, 21, 8010], fov: 64 },
  linnanmaki: { eye: [-176, 9, 7706], look: [-196, 12, 7790], fov: 62 },
  kallio: { eye: [277, 6, 8386], look: [268, 24, 8300], fov: 62 },
  lansisatama: { eye: [-1785, 12, 11990], look: [-1560, 14, 12010], fov: 58 },
  heureka: { eye: [5786, 7, -3006], look: [5778, 1, -3080], fov: 58 },
  malmi: { eye: [5683, 6, 706], look: [5689, 3, 590], fov: 56 },
  raplaloko: { eye: [-2676, 2.6, 1505], look: [-2665, 1.6, 1494], fov: 52 },
};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 768, height: 432 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${arg.port || 5173}/?drive&nointro${tartu ? '' : parnu ? '&audru=1&city=parnu' : rapla ? '&rapla=1&city=rapla' : helsinki ? '&city=helsinki' : arg.city === 'riga' ? '&riga=1&city=riga' : '&tln=1&city=tallinn'}${arg.q ? `&${process.argv.find((a) => a.startsWith('q=')).slice(2)}` : ''}&q=high`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(4000);
const spots = await p.evaluate(() => __game.spots.map(({ id, x, z, y, yaw }) => ({ id, x, z, y, yaw })));
for (const s of spots) {
  if (only && !only.includes(s.id)) continue;
  await p.evaluate(async (s) => { await __game.world.loadAround(s.x, s.z, 400); __game.place({ x: s.x, z: s.z, y: s.y, yaw: s.yaw }); }, s);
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
