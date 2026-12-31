// The small pictures of the map spots (Tallinn's src/world/tln/spots.js, Tartu's src/world/spots.js, Pärnu's
// src/world/prn/spots.js): public/spots/<id>.webp, 384x216.
//   node tools/spot-shots.mjs [id,id...] [city=tartu|parnu|rapla|helsinki|hameenlinna|riga] [q=fin=1] [port=5173]
// Needs the vite dev server on :5173, Playwright and Python with Pillow (for the webp). Each spot: the car put
// there, its picture taken from just above and behind it (or from the camera below), with the HUD hidden.
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import { mkdirSync } from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).filter((a) => a.includes('=')).map((a) => a.split('=')));
const only = process.argv.slice(2).find((a) => !a.includes('='))?.split(',');
const tartu = arg.city === 'tartu', parnu = arg.city === 'parnu', rapla = arg.city === 'rapla', helsinki = arg.city === 'helsinki' || arg.city === 'hameenlinna';
const out = new URL('../public/spots/', import.meta.url).pathname;
mkdirSync(out, { recursive: true });
// a camera of its own: eye and look as [x, height over the car, z]
const CAM = {
  // the SkyWheel over its street, a car's gondola waiting at the deck
  skywheel: { eye: [806, 5, 10256], look: [771, 15, 10277], fov: 74 },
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
  // Tartu's five sights: up the ruins' nave; the town hall over the square; the west front with its clay faces; the tower up the street; the station from its yard
  toomkirik: { eye: [965, 2.2, 2850], look: [1000, 8, 2850], fov: 72 },
  raekoda: { eye: [1431, 3.6, 2836], look: [1398, 9, 2856], fov: 58 },
  jaani: { eye: [1229, 3, 2577.5], look: [1258, 14, 2572.5], fov: 74 },
  tigutorn: { eye: [2160, 5, 3118], look: [2222, 28, 3214], fov: 50 },
  vaksal: { eye: [543, 5, 3558], look: [534, 5, 3588], fov: 66 },
  // the arch bridge from over the river; the barge yard's halls; St Paul's from across Riia; the house on its roof from the boardwalk
  tamme: { eye: [994, 3.2, 4470], look: [930, 1, 4384], fov: 62 },
  kaarsild: { eye: [1628, 2.5, 2806], look: [1622, 4, 2768], fov: 74 },
  lodjakoda: { eye: [866, 3, 1657], look: [886, 4.5, 1632], fov: 66 },
  pauluse: { eye: [1104.5, 2.6, 3838.5], look: [1080, 17, 3802], fov: 78 },
  tagurpidi: { eye: [2517, 2, 1307], look: [2495, 5, 1305], fov: 58 },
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
  rautatientori: { eye: [-204, 4, 9834], look: [-216, 11, 9780], fov: 62 },
  kansalaistori: { eye: [-462, 6, 9474], look: [-386, 9, 9425], fov: 60 },
  stadion: { eye: [-978, 6, 8112], look: [-1012, 42, 8042], fov: 66 },          // (its tower with the lift's light and the deck, over the forecourt)
  linnanmaki: { eye: [-213.6, 4.6, 7695.2], look: [-232, 7, 7728], fov: 68 },
  kallio: { eye: [277, 6, 8386], look: [268, 24, 8300], fov: 62 },
  // (four one drives into, 27 Dec 2026: the wooden doors under the dome; the tower over the covered stairs; the gable to the street; granite, gable and tower)
  temppeli: { eye: [-1082, 5, 9566], look: [-1101, 3, 9530], fov: 58 },
  uspenski: { eye: [797, 3, 10127], look: [799, 16, 10075], fov: 66 },
  halli: { eye: [371.5, 3.2, 10337], look: [391, 5, 10318], fov: 66 },
  museo: { eye: [-700, 3, 9276], look: [-724, 15, 9301], fov: 68 },
  lansisatama: { eye: [-1785, 12, 11990], look: [-1560, 14, 12010], fov: 58 },
  // where car people meet (tools/hel/blender/cars_*.py), Helsinki's and (city=hameenlinna q=fin=1) Hämeenlinna's
  kauppatori: { eye: [492, 2.2, 10201], look: [478, 2.3, 10196], fov: 60 },
  heureka: { eye: [5877, 1.5, -3022], look: [5882, 1, -3019], fov: 55 },
  malmi: { eye: [5688.4, 1.4, 593.2], look: [5685.4, 4.2, 612.4], fov: 62 },
  ruoholahti: { eye: [-1726, 1.8, 10512.5], look: [-1743, 2.4, 10526], fov: 66 },
  kaivopuisto: { eye: [683, 2.4, 11580], look: [706, 2.2, 11566], fov: 62 },
  nordis: { eye: [-1141.7, 1.7, 7569.1], look: [-1160, 3.6, 7578.3], fov: 66 },
  messu: { eye: [-384, 1.9, 6347], look: [-396, 4, 6318], fov: 58 },
  taivas: { eye: [-2418.5, 2, 6142], look: [-2406, 3.8, 6151.5], fov: 60 },
  kylasaari: { eye: [1664.9, 2.6, 6931.6], look: [1630, 6, 6889], fov: 64 },
  tattarisuo: { eye: [6130, 1.9, 440], look: [6112, 2.3, 424], fov: 62 },
  hotrod: { eye: [6601, 1.5, 570.5], look: [6640, 2.2, 578], fov: 60 },
  luola: { eye: [7299.6, 1.7, 295.6], look: [7296.6, 2, 303.5], fov: 66 },
  haltiala: { eye: [751.5, 2.2, -1831.5], look: [753, 4, -1846], fov: 55 },
  keha: { eye: [3240.3, 1.5, -3248], look: [3236.4, 0.7, -3244.4], fov: 45 },
  keimola: { eye: [-4796, 1.8, -6384], look: [-4767, 5.5, -6394], fov: 62 },
  vermo: { eye: [-5709, 2.2, 4712], look: [-5705, 3.4, 4745], fov: 60 },
  malmidrift: { eye: [5676, 2, 698], look: [5688, 1.6, 735], fov: 58 },
  drifthall: { eye: [-309, 2.4, 6031], look: [-303, 3.4, 6058], fov: 62 },
  tekno: { eye: [3404, 3.4, -5449], look: [3390, 3.2, -5476], fov: 50 },
  uutis: { eye: [-4513, 2, -3578], look: [-4497, 1.6, -3548], fov: 60 },
  ohjelma: { eye: [-4501, 1.9, 440], look: [-4516, 1.8, 447], fov: 62 },
  tuonti: { eye: [550.8, 1.9, -4378], look: [552.2, 2.6, -4415], fov: 52 },
  tammisto: { eye: [1842.5, 1.8, -2463], look: [1857, 1.2, -2474], fov: 62 },
  tallifinaali: { eye: [-1137, 1.9, 7624.6], look: [-1158, 1.9, 7647], fov: 60 },
  kimppa: { eye: [6793, 1.8, 3], look: [6806, 2.1, 1], fov: 60 },
  hmltori: { eye: [2545.5, 1.6, 892], look: [2553.5, 0.6, 882.5], fov: 66 },
  hmllinna: { eye: [2309, 1.8, 232.2], look: [2322, 3.2, 234.8], fov: 72 },
  // its sights one drives into: the prison's gate to the castle, the yard between the two granaries, the west gable and the bell tower
  hmlvankila: { eye: [2275, 2.2, 213], look: [2258.5, 5.6, 188], fov: 66 },
  taidemuseo: { eye: [3122, 2.2, 751.5], look: [3146, 4.4, 741], fov: 66 },
  vanajakirkko: { eye: [4499, 2.2, 2938], look: [4522, 7.5, 2932], fov: 66 },
  kantola: { eye: [3826, 1.9, 2147], look: [3813, 4.5, 2112], fov: 62 },
  areena: { eye: [776.5, 1.5, -174.8], look: [777.3, 1.7, -165.4], fov: 62 },
  tiirio: { eye: [8.4, 1.6, -1158.5], look: [-1.8, 5.5, -1147.5], fov: 80 },
  vanaja: { eye: [5545, 1.7, 2858], look: [5553.5, 1.5, 2856], fov: 50 },
  tolkki: { eye: [-459.5, 1.9, -1503], look: [-463, 1.6, -1530], fov: 62 },
  rinksa: { eye: [2055, 1.7, 1034.7], look: [2080, 3, 1025.6], fov: 60 },
  pulleri: { eye: [806, 1.9, -171.2], look: [839.8, 2, -188], fov: 56 },
  driftcamp: { eye: [3893, 2, 2087], look: [3908, 1.4, 2112], fov: 62 },
  raplaloko: { eye: [-2676, 2.6, 1505], look: [-2665, 1.6, 1494], fov: 52 },
  // Riga (city=riga): its five sights, and where car people meet (tools/riga/blender/cars_*.py)
  melngalvji: { eye: [472, 2.5, 452], look: [498, 12, 494], fov: 62 },
  brivibas: { eye: [858, 4, 51], look: [893, 17, 8], fov: 62 },
  tirgus: { eye: [880, 6, 790], look: [952, 7, 852], fov: 62 },
  gaisma: { eye: [-133, 3.4, 1041], look: [-146, 20, 1172], fov: 66 },
  alberta: { eye: [541, 1.7, -862], look: [538, 11, -845], fov: 64 },
  // the landmarks one drives into (tools/riga/blender/*in.py)
  doms: { eye: [377, 1.8, 212], look: [352, 13, 264], fov: 70 },
  petera: { eye: [594, 2, 462], look: [616, 10, 453], fov: 78 },
  opera: { eye: [918, 2, 203], look: [932, 8, 235], fov: 78 },
  katedrale: { eye: [1074, 2, -226], look: [1048, 13, -248], fov: 75 },
  stacija: { eye: [1352, 2, 468], look: [1330, 6.5, 510], fov: 66 },
  // the Old Town's: the Cat House's turrets, the Three Brothers from across their lane, the gate's arch from the lane that leads out by it
  kakunams: { eye: [583, 2, 133], look: [606, 14, 152], fov: 66 },
  trisbrali: { eye: [357, 1.8, 113.5], look: [347.5, 5.2, 131], fov: 56 },
  zviedruvarti: { eye: [470.8, 1.8, 28], look: [470.6, 4.2, 14], fov: 62 },
  sezona: { eye: [2838.9, 2, 1915.9], look: [2765, 2.6, 1882], fov: 62 },
  nakts: { eye: [4747.1, 2, 2978.1], look: [4787, 2.6, 3033], fov: 62 },
  ziedi: { eye: [1218.2, 1.7, -129.5], look: [1198, 2.2, -124.9], fov: 62 },
  kalnciema: { eye: [-1702.5, 2, 819.5], look: [-1713, 3.4, 840], fov: 66 },
  dumi: { eye: [1112.2, 2, 2772.5], look: [1090, 2.6, 2747], fov: 62 },
  patilte: { eye: [1055.6, 2, 2331.5], look: [1082, 2.6, 2355.8], fov: 62 },
  garazas: { eye: [3516.9, 2, 2763.2], look: [3470, 2.6, 2806.6], fov: 62 },
  salidojums: { eye: [1425.2, 2, -1907.9], look: [1420.6, 2.6, -1918.5], fov: 62 },
  autosovs: { eye: [-1123, 2, -383], look: [-1122.9, 2.6, -403], fov: 62 },
  retro: { eye: [7936, 2, -2126], look: [7922.5, 2.6, -2118.5], fov: 62 },
  motosezona: { eye: [172.8, 2, 281.5], look: [186.7, 2.6, 273.5], fov: 62 },
  businu: { eye: [1996.6, 2, -4150.6], look: [1978.7, 2.6, -4166], fov: 62 },
  kongresu: { eye: [541.6, 2, -404.9], look: [545.5, 2.6, -392], fov: 62 },
};
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 768, height: 432 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${arg.port || 5173}/?drive&nointro${tartu ? '' : parnu ? '&audru=1&city=parnu' : rapla ? '&rapla=1&city=rapla' : helsinki ? `&city=${arg.city}` : arg.city === 'riga' ? '&riga=1&city=riga' : '&tln=1&city=tallinn'}${arg.q ? `&${process.argv.find((a) => a.startsWith('q=')).slice(2)}` : ''}&q=high`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(4000);
const spots = await p.evaluate(() => __game.spots.map(({ id, x, z, y, yaw }) => ({ id, x, z, y, yaw })));
let first = true;
for (const s of spots) {
  if (only && !only.includes(s.id)) continue;
  await p.evaluate(async (s) => { await __game.world.loadAround(s.x, s.z, 400); __game.place({ x: s.x, z: s.z, y: s.y, yaw: s.yaw }); }, s);
  await p.waitForTimeout(first ? 60000 : 20000); first = false;       // (the first one while the page still sends everything to the card)
  await p.waitForFunction(() => !(__game.jobs?.pending > 0), null, { timeout: 120000, polling: 500 }).catch(() => console.log('still building at', s.id));       // (a place of its own can take longer than that)
  await p.waitForTimeout(3000);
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
