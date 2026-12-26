// Pictures of the Ahvenisto circuit as the player sees it, with what each frame draws (as tools/rapla-look-shots.mjs):
//   node tools/ahvenisto-shots.mjs <out dir> [q=<extra query>] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each shot: the car set on a lap point facing along the lap, the game's own chase camera (`wide` and `bridge` a camera of
// their own), the HUD hidden. `q=rich=0` the pictures without the look; `phone` as a phone of 844 by 390.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url)));
const P = LAP.pts, N = P.length;
// name: [lap point, camera of its own or none]  (its own: the eye ahead, up and to the right of the point, as the lap
// goes; what it looks at the same; fov)
const TOWN = [[25, -60], [40, -90]];        // (the gate by Poltinahontie)
const SHOTS = { start: [1390], first: [120], stadium: [320], over: [552], drop: [700], low: [800], under: [962], climb: [1030], last: [1250], wide: [1390, [-40, 9, -30, 60, 0, 40, 55]], bridge: [962, [-30, 4, 8, 10, 0, 0, 55]], close: [966, [-8, 1.7, 0, 20, 2.5, 0, 70]], gate: [-1],
  // the crossing from every side (Martin, 20 Dec 2026: "review all under and oerpasses so that they make sense")
  under2: [986, [30, 4, -3, -10, 0, 0, 55]], underlow: [966, [-16, 1.3, 0, 20, 1.5, 0, 70]], underlow2: [984, [18, 1.3, 0, -20, 1.5, 0, 70]],
  decklow: [558, [-14, 1.5, 0, 20, 1, 0, 70]], decklow2: [574, [14, 1.5, 0, -20, 1, 0, 70]], top: [974, [0.5, 48, 0, 0, 0, 0, 55]], side: [974, [0, 7, -34, 0, 2, 0, 50]],
  // the ground beside the lap: the wood's shade by the pond, the banks outside the south bend (Martin, 22 Dec 2026: "some
  // parts are very dark", "in some places the asphalt is running down the hill")
  shade1: [690, [-8, 5, 2, 25, 0, -9, 62]], shade2: [704, [-14, 24, 0, 16, 0, -4, 60]], bank1: [140, [0, 2.5, 2, 18, 2, -14, 65]], bank2: [168, [0, 2.5, 2, 18, 2, -14, 65]],
  // the plants shaped in Blender, near: the bank outside the south bend, the wood's floor and its edge by the pond (`q=finPlants=0` the painted ones)
  plantbank: [150, [0, 1.6, -3, 14, 1.6, -15, 55]], plantwood: [700, [0, 1.5, 6, 12, 0.5, 15, 55]], plantpond: [735, [0, 1.5, -5, 16, 0.4, -12, 55]],
  // the wear on the barriers and the kerbs (src/world/hml/wear.js; `q=wear=0` without)
  hit1: [1097, [-7, 1.4, -4, 3, 0.5, -11.5, 55]], hit2: [874, [-8, 1.5, 1, 2, 0.6, 8, 55]], hit3: [1382, [-7, 1.4, 1, 3, 0.6, 7, 55]], kerbwear: [757, [-5, 1.2, -1, 4, 0, -6, 60]], kerbwear2: [126, [-6, 1.5, 0, 6, 0, -9, 60]],
  // the kerbs, rails and walls (Martin, 21 Dec 2026: "review the placement and sizing of all the track furniture")
  kerb1: [748], kerb2: [778], kerbpit: [1322, [-10, 1.5, 1, 8, 0.1, 6, 55]], kerbpittop: [1322, [0.5, 26, 5, 0, 0, 5, 55]], kerblow: [752, [-6, 1.2, 0, 12, 0.2, -4, 60]], pitwall: [1384, [-12, 1.5, -1, 20, 1, 4, 60]], hairtop: [110, [0.5, 70, 0, 0, 0, 0, 55]], railwood: [1180, [-8, 1.6, 0, 16, 0.6, 3, 65]],
  tyreclose: [100, [0, 1.3, -3, 7, 0.5, -11, 60]], fenceback: [1392, [6, 2, 18, 12, 1.5, 9, 60]], wallclose: [1392, [0, 1.3, 2, 9, 0.6, 7.5, 60]], railclose: [1180, [0, 1.3, 1, 8, 0.5, 7, 60]], standfar: [1384, [-12, 1.5, -1, 20, 2, -6, 40]],
  tyres: [96, [-6, 1.6, -2, 16, 0.4, -9, 65]], sandrun: [1352], sandlow: [1356, [-4, 1.5, -1, 30, 0.2, -8, 62]], sandkerb: [1366, [-7, 1.3, -1, 8, 0, -4, 60]], sandend: [1390, [-6, 1.7, -1, 30, 0.2, -7, 62]], sandkt: [1376, [0.3, 7, -9.5, 0, 0, -9.5, 55]], sandstrip: [1395, [-8, 1.8, -8, 8, 0, -8, 62]], sandnear: [1376, [-6, 1.8, -8, 8, 0.1, -11.5, 62]], sandside: [1372, [-14, 2.2, -2.5, 14, 0.2, -5.5, 62]], sandtop: [1376, [0.5, 62, -4, 0, 0, -4, 60]], ptop: [30, [0.5, 60, 0, 0, 0, 0, 55]], ptop2: [1360, [0.5, 60, 0, 0, 0, 0, 55]],
  // the race grid's boxes, the boards before the first hairpin, a marshal post (ChatGPT's places, Martin: "lets try yes")
  grid: [1362, [-2, 7, 0, 34, 0, 0, 60]],
  board: [66, [0, 2, 0, 40, 2, -14, 60]],
  post: [122, [0, 1.6, 0, 20, 1, 9, 55]],
  // the paddock's buildings and the grandstand
  stand: [8, [0, 2, 4, 45, 3, -16, 60]], paddock: [40, [0, 3, -3, 40, 2, 40, 70]], stadium: [60, [-90, 70, 70, 60, 0, -10, 55]], hallview: [70, [0, 2, -4, 30, 4, 50, 60]],
  // from a drone, straight down, part by part round the lap (the white lines are the game's own edges)
  // the pond inside the bend left of the lap at 1,860 m and its reeds; the braking wear and patched apron at the first
  // hairpin (ChatGPT's realism review, Martin "Do all except of the memory runs")
  pond: [920, [-6, 3, 4, 30, 0, -22, 60]], wear: [112, [-5, 1.6, 0, 16, 0, 1, 60]], wear2: [700, [-5, 1.6, 0, 16, 0, 0, 60]],
  // in town, a camera of its own in the world: [-2, [car x, car z, eye x, y over the ground, z, target x, y, z, fov]]
  z150: [75, [0.5, 28, 0, 0, 0, 0, 50]], z450: [225, [0.5, 28, 0, 0, 0, 0, 50]], z900: [450, [0.5, 28, 0, 0, 0, 0, 50]], z1600: [800, [0.5, 28, 0, 0, 0, 0, 50]], z2300: [1150, [0.5, 28, 0, 0, 0, 0, 50]],
  roadtop: [-2, [-12, -640, -12.3, 30, -650, -12, 0, -650, 50]], tracktop: [-2, [-300, 300, -300.3, 30, 270, -300, 0, 270, 50]],
  signclose: [-2, [-10, -640, -13.7, 2.2, -645.3, -19, 2.4, -648, 40]], signs: [-2, [-12, -655, -40, 1.7, -640, 10, 1.5, -660, 60]], signs2: [-2, [4070, 1005, 4040, 1.7, 1030, 4080, 2, 1000, 60]],
  skogster: [-2, [2660, 895, 2664, 1.7, 893, 2705, 7, 868, 62]], timber: [-2, [2399, 1205, 2392, 1.7, 1210, 2402, 3, 1180, 60]],
  d0: [0, [0.5, 130, 0, 0, 0, 0, 60]], d128: [128, [0.5, 130, 0, 0, 0, 0, 60]], d256: [256, [0.5, 130, 0, 0, 0, 0, 60]], d384: [384, [0.5, 130, 0, 0, 0, 0, 60]], d512: [512, [0.5, 130, 0, 0, 0, 0, 60]], d640: [640, [0.5, 130, 0, 0, 0, 0, 60]], d768: [768, [0.5, 130, 0, 0, 0, 0, 60]], d896: [896, [0.5, 130, 0, 0, 0, 0, 60]], d1024: [1024, [0.5, 130, 0, 0, 0, 0, 60]], d1152: [1152, [0.5, 130, 0, 0, 0, 0, 60]], d1280: [1280, [0.5, 130, 0, 0, 0, 0, 60]], d1408: [1408, [0.5, 130, 0, 0, 0, 0, 60]] };
// from the driver's height, every 250 m round the lap (v0 ... v1375; a lap point is 2 m)
// the shops and fuel stations read off the street photos (tools/fin/shops.py)
Object.assign(SHOTS, {
  goodman: [-2, [2330, 1300, 2345, 1.7, 1300, 2295, 4, 1322, 62]], citym: [-2, [2350, 1380, 2360, 1.7, 1395, 2335, 5, 1350, 60]],
  st1: [-2, [20, -440, 15, 2, -432, 40, 3, -465, 62]], nestecm: [-2, [100, -310, 95, 2, -302, 118, 3, -335, 62]], nestelk: [-2, [3770, 445, 3765, 2, 440, 3785, 3, 472, 62]],
  walkeye: [-2, [2700, 990.5, 2693, 1.2, 993.2, 2730, 1.0, 979, 60]], walklow: [-2, [2700, 990.5, 2712, 0.5, 986.0, 2740, 0.3, 975.6, 55]], walkzebra: [-2, [2690, 995, 2672, 1.4, 998, 2655, 0.2, 1008, 60]], walkdrive: [-2, [2700, 990.5, 2738, 1.0, 965.2, 2750, 0.2, 959, 60]], walkkerb: [-2, [2700, 990.5, 2716, 0.7, 979.0, 2736, 0.1, 966.7, 50]], wetter: [-2, [2700, 990.5, 2722, 1.7, 990.5, 2752, 5.0, 966, 70]], wetter2: [-2, [2700, 990.5, 2722, 1.7, 979.0, 2743, 4.0, 960.5, 75]], wetter3: [-2, [2700, 990.5, 2760, 1.7, 966.5, 2741, 4.0, 948.0, 75]], southside: [-2, [2700, 990.5, 2730, 1.7, 974.0, 2740, 3.0, 998, 75]], bayeast: [-2, [2700, 990.5, 2785, 1.6, 963, 2740, 0.8, 985.5, 62]], baytop: [-2, [2700, 990.5, 2730, 45, 990, 2730, 0, 986, 60]], bktower: [-2, [25.5, 2.1, 28.0, 3.2, 6.5, 13.3, 3.6, 1.6, 62]], bktower2: [-2, [25.5, 2.1, 22.0, 2.0, 14.0, 14.0, 3.5, 0.0, 60]], bkgar: [-2, [34.9, 83.3, 34.9, 2.0, 83.3, 28.1, 1.5, 99.1, 62]], bkgarclose: [-2, [30.7, 90.8, 30.7, 1.4, 90.8, 27.7, 1.2, 95.2, 55]], bkhall: [-2, [144.0, 142.6, 144.0, 2.2, 142.6, 174.0, 3.0, 150.9, 62]], bksouth: [-2, [100.0, 211.5, 100.0, 2.0, 211.5, 79.0, 3.0, 226.5, 62]], bkstand: [-2, [79.0, 86.4, 79.0, 2.0, 86.4, 109.4, 4.0, 96.6, 62]], bkstandclose: [-2, [93.7, 88.8, 93.7, 1.6, 88.8, 99.0, 2.6, 87.8, 60]], bluetop: [-2, [2700, 990.5, 2660, 60, 1000.3, 2660, 0, 1000, 60]], walktop: [-2, [2700, 990.5, 2724, 40, 981.3, 2724, 0, 981, 55]],
  teboil: [-2, [2340, 1270, 2330, 1.7, 1265, 2358, 3, 1285, 62]], square: [-2, [2500, 915, 2505, 1.7, 905, 2468, 4, 925, 62]],
  torikatu: [-2, [2460, 960, 2470, 1.7, 1000, 2458, 4, 970, 62]], abc: [-2, [60, -1180, 60, 1.7, -1175, 25, 3, -1200, 62]],
  aulanko: [-2, [3600, 225, 3605, 1.7, 228, 3580, 3, 198, 62]], supermarket: [-2, [3600, 420, 3610, 1.7, 430, 3580, 4, 392, 62]],
  goodfront: [-2, [2110, 1345, 2112, 1.7, 1350, 2106, 6, 1310, 60]], cityfront: [-2, [2330, 1375, 2326, 1.7, 1385, 2336, 6, 1346, 60]],
  raati: [-2, [2560, 900, 2575, 1.7, 880, 2470, 4, 930, 50]],
});
for (let i = 0; i < 1400; i += 125) SHOTS['v' + i] = [i, [-6, 1.5, 0, 30, 0.9, 0, 62]];
const args = process.argv.slice(2), out = args.shift();
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 400)); });
await p.goto(`http://127.0.0.1:5198/?drive&nointro&fin=1&city=hameenlinna${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const [i, cam] = SHOTS[name];
  if (i === -2) {
    await p.evaluate(async (c) => { await __game.world.loadAround(c[0], c[1], 300); __game.place({ x: c[0], z: c[1], yaw: 0 }); }, cam);
    await p.waitForTimeout(+process.env.WAIT || 14000);
    await p.evaluate((c) => { const g = __game.world, h = (x, z) => g.heightAt(x, z); window.__cam = [c[2], h(c[2], c[4]) + c[3], c[4], c[5], h(c[5], c[7]) + c[6], c[7], c[8]]; }, cam);
    await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
    await p.waitForTimeout(6000);
    await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
    console.log(name);
    continue;
  }
    const a = i < 0 ? TOWN[0] : P[i], c = i < 0 ? TOWN[1] : P[(i + 1) % N];
  await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [a[0], a[1], Math.atan2(c[0] - a[0], -(c[1] - a[1]))]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  if (cam) await p.evaluate(([c, x, z, fx, fz]) => { const h = __game.world.heightAt(x, z), at = (f, r) => [x + fx * f - fz * r, z + fz * f + fx * r], e = at(c[0], c[2]), t = at(c[3], c[5]); window.__cam = [e[0], h + c[1], e[1], t[0], h + c[4], t[1], c[6]]; }, [cam, a[0], a[1], (c[0] - a[0]) / Math.hypot(c[0] - a[0], c[1] - a[1]), (c[1] - a[1]) / Math.hypot(c[0] - a[0], c[1] - a[1])]);
  else await p.evaluate(() => { window.__cam = null; });
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(6000);
  const r = await p.evaluate(() => { const g = __game, i = g.renderer.info; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: g.gfx.level, far: Math.round(g.camera.far), fog: [Math.round(g.scene.fog.near), Math.round(g.scene.fog.far)], left: g.haze.left, lens: g.look?.lensRead?.() }; });
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(name.padEnd(8), `${r.calls} pieces, ${r.ktris} thousand triangles, ${r.left} left out by the haze, lens ${r.lens} (level ${r.level}, view ${r.far} m, haze ${r.fog[0]} to ${r.fog[1]} m)`);
}
await b.close();
