// Helsinki's landmarks as a car meets them (src/world/hel/plan.json; vite dev server, a minute):
//   node tools/hel/marks-test.mjs [port=5198] [only=<part of a name>] [city=hameenlinna]          (CITY=riga, tartu or parnu: that city's, tools/<city, parnu: prn>/drives/<place>.json, `only` a part of a place's or a drive's name)
// A line of DRIVES: a car set down at (x, z) and driven straight at (tx, tz). `y`: it gets there and stands at that height; `stop`: it is stopped within that many
// metres of the way; `over`: it gets there, whatever the height; `at`: the height it is set down at (on a bridge); `round: [x, z, r]`: it comes up to that round thing and is never inside it. A new landmark gets a line for each way up, wall and doorway that matters.
import { readdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
export const DRIVES = [
  ['the great steps to the Cathedral\'s terrace', 366, 9932, 366, 9884, { y: 18.65 }],
  ['the Cathedral\'s south porch stops it', 366, 9932, 366, 9850, { stop: 70 }],
  ['the great steps near their west end', 352, 9932, 352, 9896, { over: 1 }],
  ['the terrace\'s wall beside the steps stops it', 341, 9915, 341, 9890, { stop: 24 }],
  ['the statue stops it', 378.6, 9975, 378.6, 9930, { stop: 25 }],
  ['the Government Palace\'s front stops it', 440, 9925, 475, 9925, { stop: 23 }],
  ['the University\'s steps', 315, 9950, 299.5, 9950, { y: 9.95 }],
  ['the merchants\' houses stop it', 420, 9990, 420, 10025, { stop: 18 }],
  ['in at the station\'s doors, under the great arch', -214, 9822, -214, 9790, { over: 1 }],          // (the sights one drives into: tools/tartu/malls-test.mjs city=helsinki)
  ['the station\'s clock tower stops it', -142, 9762, -175, 9762, { stop: 25 }],
  ['from the station\'s hall out along a platform', -213.2, 9738, -215.1, 9630, { y: 4.2 }],
  ['a platform\'s edge stops a car down on the tracks', -229, 9560, -212, 9560, { stop: 9 }],
  ['a train at its platform stops it', -205, 9738, -205.5, 9690, { stop: 33 }],
  ['the station\'s east office steps', -140, 9685.3, -156.6, 9685.3, { over: 1 }],
  ['Uspenski\'s steps from the south', 782.5, 10106, 782.5, 10086, { over: 1 }],
  ['Uspenski\'s bell tower stops it', 790, 10110, 799, 10094, { stop: 14 }],
  ['in at Uspenski\'s bell tower and up the covered stairs', 800.9, 10111, 800, 10085, { y: 18.8 }],
  ['Uspenski\'s west porch stops it', 783.5, 10091, 783.5, 10060, { stop: 20 }],
  ['past Uspenski\'s west porch', 779, 10088, 779, 10060, { over: 1 }],
  ['Uspenski\'s wall by the steps stops it', 776.4, 10106, 776.4, 10080, { stop: 15 }],
  ['over the Market Square to the quay\'s edge', 544, 10142, 544, 10222, { y: 1.6 }],
  ['a tent on the Market Square stops it', 403.5, 10138, 403.5, 10153, { stop: 13 }],
  ['the Presidential Palace\'s fence stops it', 600, 10134, 600, 10104, { stop: 22 }],
  ['in at the Old Market Hall\'s door to the street', 372, 10322.5, 388, 10322.8, { over: 1 }],
  ['the Old Market Hall\'s wall stops it', 372, 10350, 396, 10350, { stop: 20 }],
  ['up Parliament\'s great steps', -620, 9559.6, -653, 9568.8, { y: 18.66 }],
  ['Parliament\'s columns stop it', -620, 9559.6, -668, 9572.9, { stop: 42 }],
  ['Kallio church stops it', 268, 8344, 268, 8300, { stop: 40 }],
  ['round the station\'s west end', -277, 9800, -277, 9690, { over: 1 }],
  ['down the garage ramp on Elielinaukio', -316.9, 9801, -316.9, 9772, { y: 2.78 }],
  ['up the National Theatre\'s steps to a side door', -73.1, 9682, -73.1, 9648, { stop: 28.5 }],
  ['against the plinth of Kivi\'s statue before it', -77.4, 9690, -77.4, 9655, { stop: 24 }],
  ['up the office wing\'s steps to the first tower\'s door', -144.6, 9680, -144.6, 9645, { stop: 29 }],
  ['through the lane between the wing and the theatre', -103.6, 9662, -105.2, 9556, { over: 1 }],
  ['the casino\'s front stops it', -9, 9684, 12, 9684, { stop: 15 }],
  ['the brick house closing Kaivokatu stops it', 16, 9792, 16, 9816, { stop: 12 }],
  ['the tram stop\'s glass railing before the station stops it', -245, 9814, -245, 9834, { stop: 13 }],
  ['Vltava stops it', -311, 9746, -311, 9712, { stop: 30 }],
  ['Sokos stops it', -334, 9800, -384, 9800, { stop: 35 }],
  ['City-Center stops it', -222, 9844, -222, 9880, { stop: 30 }],
  ['the Ateneum stops it', -60, 9836, -60, 9866, { stop: 20 }],
  ['up the Ateneum\'s steps', -74.3, 9838, -74.3, 9849.2, { over: 1 }],
  ['the Ateneum\'s doors stop it', -74.3, 9838, -74.3, 9862, { stop: 16 }],
  ['into the Olympic Stadium beside its tower', -1030, 8046, -985, 8024, { y: 10.14 }],
  ['over the stadium\'s pitch', -952, 7930, -944, 7990, { y: 10.14 }],
  ['the stadium\'s first row stops it', -940, 7960, -890, 7960, { stop: 40 }],
  ['the wooden coaster\'s fence stops it', -98, 7829, -135, 7827, { stop: 25 }],
  // (Linnanmäki: tools/hel/blender/linna*.py)
  ['park: in by the gate over the striped court', -224, 7708, -249, 7736, { over: 1 }],
  ['park: over the square before the gate, along the street', -209.7, 7708.9, -217.4, 7696.9, { over: 1 }],
  ['park: from the square where a car is set down in by the gate', -211, 7701, -233, 7721, { over: 1 }],
  ['park: the red ticket kiosk stops it', -205, 7706, -216.2, 7713.1, { stop: 12.5 }],
  ['park: the blue ticket kiosk stops it', -219.5, 7694, -230.1, 7699.4, { stop: 11 }],
  ['park: the ticket hall\'s front stops it', -240, 7728, -258, 7712, { stop: 20 }],
  ['park: between the cup carousel and the theatre', -236, 7752, -223, 7769, { over: 1 }],
  ['park: the brick water tank stops it', -222, 7856, -221, 7890, { stop: 14 }],
  ['park: the big wheel stops it', -302, 7893, -280, 7878, { stop: 17 }],
  ['park: up the steps of the round sea world', -103, 7840, -93, 7840, { over: 1 }],
  ['park: the chain carousel\'s railing stops it', -180, 7847, -164.5, 7835.1, { stop: 15 }],
  ['park: the ponies\' railing stops it', -162, 7904, -172, 7928, { stop: 18 }],
  ['park: past the round restaurant towards the rides', -211, 7767, -211, 7793, { over: 1 }],
  ['park: the covered bridge\'s boards stop a car beneath it', -263, 7936, -245, 7951, { stop: 12 }],
  ['in at Oodi\'s door to the square', -428, 9460.1, -404, 9460.1, { over: 1 }],
  ['Oodi\'s glass stops it', -440, 9440, -386, 9425, { stop: 45 }],
  ['the chapel stops it', -527, 9880, -527, 9928, { stop: 42 }],
  ['the Rock Church\'s wall stops it', -1110, 9470, -1110, 9514, { stop: 30 }],
  ['the pools\' long hall stops it', 727, 10236, 727, 10270, { stop: 30 }],
  ['Kiasma stops it', -520, 9690, -471, 9678, { stop: 40 }],
  ['Finlandia Hall stops it', -560, 9200, -640, 9215, { stop: 60 }],
  ['in at the National Museum\'s street door', -710.4, 9292.2, -726.3, 9300.8, { over: 1 }],
  ['the National Museum\'s street wing stops it', -721.9, 9271, -737.8, 9279.6, { stop: 14 }],
  ['Stockmann stops it', -250, 10070, -195, 10066, { stop: 40 }],
  ['the National Library\'s columns stop it', 306, 9853.5, 276, 9853.5, { stop: 14 }],
  ['Crown Bridges: up the long one by the tracks', 2704.9, 9269.0, 2750.6, 9279.6, { y: 7.33, at: 4.49 }],
  ['Crown Bridges: up it by the walk', 2702.6, 9278.0, 2748.4, 9288.6, { y: 7.33, at: 4.49 }],
  ['Crown Bridges: the tower stops it', 3110.3, 9479.7, 3158.7, 9514.5, { stop: 40, at: 20.65 }],
  ['Crown Bridges: past the tower by the cycle lane', 3120.9, 9492.2, 3166.0, 9524.8, { y: 21.27, at: 20.86 }],
  ['Crown Bridges: the fence stops it from the tracks', 3031.4, 9418.1, 3027.6, 9423.9, { stop: 4, at: 18.76 }],
  ['Crown Bridges: the fence stops it from the walk', 3027.6, 9423.9, 3032.0, 9417.2, { stop: 4, at: 18.76 }],
  ['Crown Bridges: the outer railing stops it', 2943.8, 9370.0, 2938.2, 9379.4, { stop: 5, at: 15.94 }],
  ['Crown Bridges: the railing by the tracks stops it', 2948.4, 9362.2, 2953.0, 9354.5, { stop: 4, at: 15.94 }],
  ['Crown Bridges: down to the landing in Kruunuvuorenranta', 3583.8, 9943.0, 3614.2, 9987.7, { over: 1, at: 6.63 }],
  ['Crown Bridges: from the landing up the tracks', 3623.4, 9981.4, 3598.1, 9945.4, { y: 6.1, at: 3.6 }],
  ['Crown Bridges: up Finkensilta', 1775.4, 8995.6, 1896.4, 9079.0, { y: 7.8, at: 3.3 }],
  ['Crown Bridges: down Finkensilta', 1896.4, 9079.0, 2006.0, 9146.0, { over: 1, at: 7.85 }],
  ['Crown Bridges: off Finkensilta to the street', 2006.0, 9146.0, 2034.0, 9154.0, { at: 2.9 }],
  ['Crown Bridges: up Merihaansilta', 1012.0, 8996.0, 1121.5, 8961.0, { y: 5.25, at: 2.3 }],
  ['Crown Bridges: on over Merihaansilta', 1121.5, 8961.0, 1222.3, 8949.6, { y: 6.4, at: 5.3 }],
  ['Crown Bridges: down Merihaansilta', 1222.3, 8949.6, 1452.0, 8990.0, { over: 1, at: 6.45 }],
  // bridges and underpasses (mend.py)
  ['bridges: Itäväylä into the Redi centre, eastwards', 1812.9, 8027.9, 1899.6, 8050.3, { y: 13.6, at: 12.3 }],
  ['bridges: Itäväylä out of the Redi centre, eastwards', 1917.7, 8054.0, 2016.4, 8078.8, { y: 14.1, at: 14.0 }],
  ['bridges: Itäväylä through the Redi centre, westwards', 1986.3, 8059.5, 1835.3, 8020.8, { y: 12.5, at: 14.6 }],
  // where car people meet (blender/cars_*.py): the way in each keeps open, and what stands there
  ['cars: along the quay of the Market Square', 545, 10203.7, 500, 10203.7, { over: 1 }],
  ['cars: the band\'s stage on the Market Square stops it', 492, 10201, 477, 10195.8, { stop: 14 }],
  ['cars: the shore road at Kaivopuisto', 690, 11576.5, 735, 11549.5, { over: 1 }],
  ['cars: past the Mutteri kiosk', 268, 11509.5, 312, 11541.5, { over: 1 }],
  ['cars: the Mutteri kiosk stops it', 282, 11534, 296, 11549, { stop: 13 }],
  ['cars: over Ruoholahdentori', -1720, 10553, -1717, 10502, { over: 1 }],
  ['cars: over Lepakonaukio', -1773.5, 10421.4, -1741, 10421.4, { over: 1 }],
  ['cars: down Nordis\' burnout strip', -1146.3, 7550.1, -1101.1, 7522.4, { over: 1 }],
  ['cars: through the rod builders\' yard', 6611, 574.3, 6657.6, 586.1, { over: 1 }],
  ['cars: under the gate on Malmi\'s runway', 5678.2, 642.7, 5686.3, 585.2, { over: 1 }],
  ['cars: Malmi drag strip, the left lane', 5687.1, 579.3, 5711.6, 406, { over: 1 }],
  ['cars: Malmi drag strip, the left lane, on to the runway\'s end', 5709.5, 420.9, 5741.6, 193.1, { over: 1 }],
  ['cars: Malmi drag strip, the right lane', 5694.5, 580.3, 5718.9, 407, { over: 1 }],
  ['cars: Malmi drag strip, the right lane, on to the runway\'s end', 5716.8, 421.9, 5749, 194.1, { over: 1 }],
  ['cars: down to the garage in the rock', 7320, 267, 7302.5, 297, { over: 1 }],
  ['cars: the boom across the garage in the rock stops it', 7302.5, 293, 7294.5, 308, { stop: 12 }],
  ['cars: the Kyläsaari straight', 1664.8, 6931.5, 1633.1, 6892.8, { over: 1 }],
  ['cars: past the Taivas terrace', -2419.5, 6132, -2419.5, 6180, { over: 1 }],
  ['cars: through the gate of Haltiala\'s yard', 749.5, -1836.5, 747.5, -1886, { over: 1 }],
  ['cars: over the exhibition centre\'s forecourt', -386.4, 6340, -391, 6301, { over: 1 }],
  ['cars: through Heureka\'s car park', 5860, -3056, 5849.2, -3013, { over: 1 }],
  ['cars: by the hot rods at Ring III', 3241, -3259, 3240.8, -3202, { over: 1 }],
  ['cars: over the grid at Keimola', -4802, -6383.6, -4757, -6390.1, { over: 1 }],
  ['cars: round Keimola\'s tower, not through it', -4740, -6400, -4775, -6400, { round: [-4763, -6400, 1.5] }],
  ['cars: over Vermo\'s drift pad', -5700.5, 4712.2, -5702.5, 4769.2, { over: 1 }],
  ['cars: over the drift course on Malmi\'s runway', 5672.5, 692, 5665, 741, { over: 1 }],
  ['cars: past the drift hall\'s door', -338, 6034, -296, 6025.5, { over: 1 }],
  ['cars: down the techno yard', 3403.9, -5443.5, 3403.9, -5478.5, { over: 1 }],
  ['cars: the techno lorry stops it', 3403.5, -5479.5, 3384, -5479.5, { stop: 15 }],
  ['cars: through the straight six yard', -4513.7, -3578.3, -4494.3, -3524.7, { over: 1 }],
  ['cars: past the rolling road', -4500, 441.8, -4545, 434, { over: 1 }],
  ['cars: into the import yard', 550.4, -4350, 550.4, -4398, { over: 1 }],
  ['cars: the import hall stops it', 552.4, -4400, 552.4, -4420, { stop: 18 }],
  ['cars: through Tammisto\'s Thursday', 1836.6, -2460.9, 1870.6, -2472.6, { over: 1 }],
  ['cars: through the show in the ice hall\'s yard', -1134.3, 7621.8, -1163.6, 7653.2, { over: 1 }],
  ['cars: up the lane to the shared garage', 6755, 18.5, 6798.4, 3.3, { over: 1 }],
];
// (city=hameenlinna: its places are recipes of the same kind)
const HML_DRIVES = [
  ['cars: down to the drive-in at Kantola', 3888, 2146.2, 3834, 2150, { over: 1 }],
  ['cars: the drive-in\'s screen stops it', 3820, 2130, 3812, 2106, { stop: 24 }],
  ['cars: over the market square', 2519.9, 860.5, 2539.8, 915, { over: 1 }],
  ['cars: through the gate of tyres before the castle', 2306, 232.3, 2344, 236.5, { over: 1 }],
  ['cars: along the walk at Tiiriö', 31.1, -1193, 4, -1170.8, { over: 1 }],
  ['cars: between Pulleri\'s halls', 746.8, -163.8, 790.6, -185.7, { over: 1 }],
  ['cars: into the yard of the Vanaja works', 5499, 2828, 5531, 2864, { over: 1 }],
  ['cars: along the night garage\'s bays', -457.9, -1493.3, -471.5, -1547.7, { over: 1 }],
  ['cars: over the gravel lot of 1992', 2032.8, 1043.4, 2073.3, 1027.5, { over: 1 }],
  ['cars: through Pulleri\'s tuner show', 791.5, -163.8, 832.7, -184.4, { over: 1 }],
  ['cars: the winner\'s stage stops it', 832.7, -184.4, 845, -190.6, { stop: 12 }],
  ['cars: through the drift camp', 3890, 2082, 3920.7, 2131.2, { over: 1 }],
  ['the road out to the works, past the old edge of the map', 5001.8, 2677.8, 5088.5, 2655.5, { over: 1 }],
  ['cars: the works\' hall stops it', 5535, 2850, 5575, 2845, { stop: 38 }],
  // (sights one drives into, 27 Dec 2026)
  ['castle: by the old doorway into the vaulted hall', 2299.3, 109.1, 2291.3, 101.6, { over: 1 }],
  ['church: in by the west door', 2611.9, 859.8, 2625.0, 854.8, { over: 1 }],
  ['church: its wall stops it', 2614.1, 865.4, 2627.1, 860.4, { stop: 12 }],
  ['station: through to the platform', 3259.2, 285.8, 3276.3, 268.9, { over: 1 }],
  ['museum: into the yellow granary', 3094.7, 762.8, 3083.4, 766.9, { over: 1 }],
  ['museum: into the red granary', 3135.7, 745.0, 3146.9, 740.7, { over: 1 }],
  ['Vanaja church: in by the west door', 4512.8, 2933.1, 4526.1, 2935.3, { over: 1 }],
  // (the castle's moat, 27 Dec 2026: each bridge, the rail along the street, the car put back in the water's bed below its banks)
  ['moat: over the south bridge from the star', 2307.6, 230.6, 2300.6, 204, { over: 1 }],
  ['moat: and out over it', 2300.6, 204, 2307, 228.4, { over: 1 }],
  ['moat: over the long bridge to the castle', 2167.6, 43.8, 2192.8, 69.1, { over: 1 }],
  ['moat: down the long bridge', 2191.4, 67.7, 2167.6, 43.8, { over: 1 }],
  ['moat: over the arched bridge to the prison', 2167.6, 152.8, 2188, 139.9, { over: 1 }],
  ['moat: over the footbridge beside the corner', 2227, 223.6, 2247, 216.4, { over: 1 }],
  ['moat: over the shore bridge in the north', 2211.4, -29.2, 2231.7, -19.4, { over: 1 }],
  ['moat: over the shore bridge in the east', 2383.4, 168.6, 2374.4, 148.4, { over: 1 }],
  ['moat: over the stone bridge into the yard', 2370, 169.3, 2340.6, 180, { over: 1 }],
  ['moat: the rail along the street stops it', 2140, 132, 2147.5, 121, { stop: 8 }],
  ['prison: through the hall of cells', 2264.4, 201.0, 2238.5, 158.2, { over: 1 }],
  ['prison: its long wall stops it', 2242.9, 196.5, 2254.9, 189.2, { stop: 12 }],
];
const only = arg('only', ''), city = arg('city', process.env.CITY || 'helsinki'), ROOM = new URL(`../${city === 'parnu' ? 'prn' : city}/drives/`, import.meta.url);
// (Riga's, Tartu's and Pärnu's stand beside their recipes, a file a place)
const LIST = ['riga', 'tartu', 'parnu'].includes(city) ? readdirSync(ROOM).filter((f) => f.endsWith('.json')).flatMap((f) => JSON.parse(readFileSync(new URL(f, ROOM))).map((d) => [`${f.slice(0, -5)}: ${d[0]}`, ...d.slice(1)])) : city === 'helsinki' ? DRIVES : HML_DRIVES;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 400, height: 225 } })).newPage(), errors = [];
p.on('pageerror', (e) => { errors.push(e.message); console.log('error', String(e.stack).split('\n').slice(0, 5).join(' ')); });
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=${city}${city === 'tartu' ? '' : city === 'riga' ? '&riga=1' : '&fin=1'}&gfx=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
for (const [name, x, z, tx, tz, want] of LIST.filter((d) => d[0].includes(only))) {
  const r = await p.evaluate(async ([x, z, tx, tz, y, round, stop]) => {
    const g = __game, c = g.car, l = Math.hypot(tx - x, tz - z), ux = (tx - x) / l, uz = (tz - z) / l;
    await g.world.loadAround(x, z, 160);
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)), y });
    for (let i = 0; i < 200 && (i < 12 || g.jobs.pending); i++) await new Promise((r) => setTimeout(r, 100));          // (what is built, and stops a car, as it comes near)
    g.sim(0.8, {});
    // (a car at a wall leans along it and in the end round its corner: what it goes once it is a metre off its line is not through the wall)
    let far = 0, roll = 0, near = 99;
    for (let i = 0; i < 60 * (6 + l / 4) && far < l; i++) { g.sim(1 / 60, { up: c.vx < 6 ? 0.8 : 0 }); if (!stop || Math.abs((c.x - x) * uz - (c.z - z) * ux) < 1) far = Math.max(far, (c.x - x) * ux + (c.z - z) * uz); roll = Math.max(roll, Math.abs(c.roll || 0)); if (round) near = Math.min(near, Math.hypot(c.x - round[0], c.z - round[1])); }
    return { l: +l.toFixed(1), far: +far.toFixed(1), at: [+c.x.toFixed(1), +c.z.toFixed(1)], y: +c.y.toFixed(2), ground: +g.world.heightAt(c.x, c.z).toFixed(2), roll: +roll.toFixed(2), ...(round ? { near: +near.toFixed(2) } : {}) };
  }, [x, z, tx, tz, want.at, want.round, !!want.stop]);
  const there = r.far > r.l - 0.5;
  say(want.round ? r.near > want.round[2] + 0.7 && r.near < want.round[2] + 3.2 : want.stop ? r.far < want.stop : there && (want.y === undefined || Math.abs(r.y - want.y) < 0.2), `${name} ${JSON.stringify(r)}`);
}
// the drift pads' lock (src/race/driftpads.js; all, rear driven, hot, degrees a second): Rapla's in their middle, the town's own on the streets beside them
if (city === 'helsinki' && 'cars: pads'.includes(only)) {
  const at = [['Vermo', -5706, 4766, 1], ['Malmi', 5672, 740, 1], ['the street by Vermo', -5612, 4700, 0], ['the kart track', 60, -8290, 1], ['Mannerheimintie', -580, 9598, 0]];
  const r = await p.evaluate((at) => at.map(([, x, z]) => { const w = __game.world, d = (v) => Math.round((v || 0) * 180 / Math.PI); w.lockZone(x, z); return [w.oppLock, w.oppLockRwd, w.oppLockHot, w.oppRate].map(d); }), at);
  for (let i = 0; i < at.length; i++) say(String(r[i]) === (at[i][3] ? '60,70,85,70' : '50,50,50,0'), `cars: pads, the wheels' lock at ${at[i][0]} ${r[i]}`);
}
say(!errors.length, `no errors ${errors.slice(0, 2)}`);
await b.close();
process.exit(bad ? 1 : 0);
