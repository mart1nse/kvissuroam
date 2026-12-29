// Tartu's shopping centres and halls one drives into (src/world/tartu/halls.js, tools/tartu/blender/<name>.py): a robot goes in and out by every
// door, along the ways between them, at every wall it can reach at full throttle, and is dropped on the roofs.
//   node tools/tartu/malls-test.mjs [name ...] [port=5198] [q=<extra query>] [touch] [only=drives|walls|roofs]
//     [way=<a drive's words>] [city=tartu|helsinki|hameenlinna|tallinn|parnu|rapla|riga]
// (another city's: src/world/<map>/halls/*.json, their ways through, roofs and short runs in src/world/<map>/halls/drives.mjs)
// (dev server; a page a house, two at once; the drives need no drawing. No name: all of them.)
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), touch = args.includes('touch'), only = opt('only', '');
const CITY = opt('city', 'tartu'), MAP = { helsinki: 'hel', hameenlinna: 'hml', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', riga: 'riga' }[CITY];
const DIR = new URL(MAP ? `../../src/world/${MAP}/halls/` : '../../src/world/tartu/', import.meta.url), read = (n) => JSON.parse(readFileSync(new URL(MAP ? `${n}.json` : `${n}plan.json`, DIR)));
const ALL = MAP ? readdirSync(DIR).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)) : [...readFileSync(new URL('malls.js', DIR), 'utf8').matchAll(/from '\.\/(\w+)plan\.json'/g)].map((m) => m[1]);
const names = args.filter((a) => ALL.includes(a)), LIST = names.length ? names : ALL;
// the ways through, from door to door (in the house's frame, u and v)
const DRIVES = {
  tasku: {
    'Turu by Riia, the middle, the curve': [[57, -9], [57, 3], [57, 16], [61, 23.4], [68, 23.8], [73.6, 27], [77.6, 34], [83, 40.4], [95, 41.8]],
    'Soola, past the round escalators, the curve': [[-10, 24.4], [3, 24.4], [14, 24.4], [26, 25.4], [36, 24.6], [47, 26.6], [53, 25], [61, 23.4], [68, 23.8], [73.6, 27], [77.6, 34], [83, 40.4], [95, 41.8]],
    'Turu by Soola, the middle, the yard': [[10, -9], [10, 3], [10, 15], [13.4, 22.6], [20, 25], [30, 25.2], [41, 24.4], [46.4, 27.6], [45.4, 33], [44.4, 41], [44.4, 50], [44.2, 68]],
  },
  aura: {
    'Turu, through the pool, the lawn': [[21.5, 9], [21.5, -4], [21.5, -20], [17, -31.6], [10.6, -37.6], [10, -45], [10, -58]],
    'Turu, along the pool, the foyer, the promenade': [[21.5, 9], [21.5, -2], [27, -5.6], [40, -5.9], [55, -5.8], [64, -5.6], [71, -9], [75.4, -17], [79.5, -27], [82.8, -36], [84, -43], [84, -59]],
    'the main door, under the slides, along the big pool, the lawn': [[95, -26.4], [85, -31], [79.6, -30], [73.6, -27.6], [69, -22], [60, -18.5], [46, -18.5], [24, -19], [15, -29], [10.6, -37.6], [10, -45], [10, -58]],
  },
  ahhaa: {
    'the canopy, past the tickets, under the big dome, the yard': [[80, 2.8], [66, 3.6], [57, 4.4], [48.6, 5.4], [46.8, 11], [42, 18], [41, 30], [36, 41], [28.4, 47.4], [27, 54], [27, 63], [27, 72]],
    'the plaza, under both domes, the car park': [[78, 27], [64.5, 30], [56, 30], [47, 27], [41, 23], [33.4, 20.6], [25, 22], [14, 21.4], [4, 20.8], [-4, 21.4], [-12.9, 22.1], [-26, 15.8]],
    'the promenade, past the café, round the globe, the yard': [[12, -9.5], [12, 1], [11.4, 11], [14, 20], [24, 21.6], [33.4, 20.6], [41, 24], [41.6, 32], [36, 41], [28.4, 47.4], [27, 54], [27, 72]],
  },
  kaubamaja: {
    'Küüni, the upper floor, down the ramp, Turu': [[112, -21.4], [99, -21.4], [83.6, -21.6], [83.4, -32], [80, -43], [66, -43], [44, -43], [30, -43], [21, -44], [21, -54], [10, -55.8], [0, -55.8], [-9, -55.8]],
    'the park, the upper floor, Küüni': [[65, 14], [65, 3], [65, -10], [65.2, -30], [66.4, -40], [72, -43], [80, -42.4], [83.4, -36], [84, -26], [88, -21.6], [99, -21.4], [112, -21.4]],
    'Küüni, the terrace on Riia': [[110, -73], [101, -74], [90, -74.4], [79, -75.6], [68, -75.8]],
    'Turu, past the stalls, the car park, the park': [[-9, -55.8], [0, -55.8], [12, -55.8], [21, -54], [21, -44], [21, -36], [21, -24], [30, -15.6], [38.6, -11], [39.1, -3], [39.1, 5], [39.1, 14]],
    'one way: the park, through the glass railing upstairs, down into the food hall, Turu': [[65, 14], [65, 3], [65, -10], [65.2, -40], [66, -50], [62.4, -58], [56, -59], [50, -58.6], [40, -57.6], [32, -56], [21, -55.4], [10, -55.8], [0, -55.8], [-9, -55.8]],
  },
  kvartal: {
    'Turu by Riia, the atrium, the south hall, Turu by Soola': [[110, -75], [99, -75], [92, -75], [86, -71], [79.6, -63.4], [72, -62.4], [58, -62.4], [50, -60], [46.4, -53], [46.4, -40], [48.4, -30], [58, -27.6], [66, -26.6], [90, -13.6], [99, -13.5], [110, -13.5]],
    'the corner of Riia, the upper street, down the ramp, the loading gate': [[4.4, -93], [4.4, -82], [5, -70], [10, -65], [18, -64.4], [24, -60.6], [32, -54.4], [37, -53.5], [38.9, -49], [38.9, -34], [41, -28.4], [48, -27.4], [53, -22], [53.4, -12], [53.4, 0], [53.2, 8]],
    'Aleksandri, the upper street, down the ramp, Riia under the canopy': [[-9, -69.4], [0, -69.4], [5, -68], [10, -65], [18, -64.4], [24, -60.6], [32, -54.4], [37, -53.5], [38.9, -49], [38.9, -34], [41, -28.6], [45, -30], [46.4, -36], [46.4, -53], [50, -60], [58, -62.4], [65, -66], [67, -74], [67, -87], [67, -98]],
  },
  lounakeskus: {
    'the eastern portal, the front street, the western portal': [[-26.3, 9], [-26.3, -3], [-25, -13], [-14, -17], [20, -17], [70, -17], [88, -17], [97, -17.6], [99.4, -8], [99.4, 0], [99.4, 9]],
    'the western portal, round the ice, the back street, the yard': [[99.4, 9], [99.4, -3], [99.4, -20], [101, -29], [106, -30], [114, -33], [119, -41], [128, -41], [150, -34], [169, -36], [172, -44], [160, -49], [140, -46], [125, -42], [117, -45], [112, -53], [106, -53], [99.5, -58], [99.5, -72], [97, -84], [90, -88], [86, -95], [86, -120], [86, -137.9], [86, -150]],
    'Coop, the tills, the diagonal, the back street, under the deck': [[-82, -53.5], [-72, -53.5], [-60, -53.5], [-30, -53.5], [-20, -54.5], [-14, -66], [-11, -80], [-6, -88], [-4, -95], [-4, -120], [-4, -137.9], [-4, -150]],
    'up the ramp, round the parking deck': [[-70, -151.8], [-60, -151.8], [-40, -151.8], [-26, -151.4], [-14, -149.5], [40, -149.5], [60, -152], [62, -162], [50, -167], [0, -167], [-30, -167, 46.2]],
  },
  magaziin: {
    'the road, past the tills, the goods gate': [[19.8, 14], [19.8, 3], [19.8, -8], [20.2, -24], [23, -29.6], [32, -29], [40, -28.5], [50, -28.5]],
    'round all the rows': [[19.8, 9], [19.8, -4], [17, -7.6], [6.5, -8], [5, -12], [5, -26], [7, -30.6], [14, -31], [27, -30.4], [33, -29.6], [35.3, -26], [35.3, -11], [33, -8.4], [24.5, -8], [20.4, -5], [19.8, 4], [19.8, 12]],
  },
  jaanihall: {
    'the street, the great doorway, the nave, the north door': [[-34, 0], [-26, 0], [-20, 0], [-10, 0], [-3, 1.5], [3, 2.2], [6.4, -0.5], [7.3, -4], [7.3, -8], [7.3, -13], [7.3, -16]],
    'in by the north door, between the benches, to the altar': [[7.3, -16], [7.3, -11], [7.4, -5], [8.6, -1.6], [12, 0], [20, 0], [27, 0]],
  },
  raekodahall: {
    'the square, the steps, the hall, the yard behind': [[18.2, 11], [18.2, 6], [18.2, -1], [19.5, -8], [22, -14], [22.6, -18], [22.6, -21.5], [22.6, -25]],
    'the steps, round the visitors\' room, out to the yard': [[18.2, 7], [18.2, 1], [17.6, -4], [14, -13], [11, -15], [7.6, -14.4], [5.6, -10], [7.4, -5.6], [11, -4.4], [15, -5.4], [20, -11], [22.6, -17], [22.6, -21.5]],
    'the yard, round the pharmacy, out to the square': [[22.6, -24], [22.6, -19], [23, -15.6], [26, -14.9], [29.4, -13.6], [31.2, -9.8], [29.4, -5.8], [25.6, -4.4], [21, -4.6], [18.4, -1.5], [18.2, 3], [18.2, 9]],
  },
  jaaaeg: {
    'the glass doors, round the mammoth, the goods door': [[51.4, 29], [51.4, 24], [51.3, 19], [49.4, 16.4], [45, 15.4], [40, 15.4], [37.8, 17.6], [35.4, 19.8], [30, 20], [23, 19.8], [17.4, 19], [14.6, 16.4], [14, 11.65], [13.9, 7.4], [11.4, 4.3], [7.4, 3.9], [4, 5.6], [1.6, 7.7], [-1, 8], [-7, 8]],
    'the square, through the cafe, along the garden wall, the side door': [[57.6, 20], [57.6, 14], [57.6, 10], [56.2, 6.8], [52, 4.8], [44, 4.8], [38, 4.8], [31, 4], [24, 4.4], [17.4, 4.2], [14.2, 7.4], [14, 14.6], [11, 17.8], [6, 18.4], [3.2, 20.6], [2.8, 24], [2.8, 28.6]],
    'the goods door, past the elk, the lobby, out by the cafe': [[-7, 8], [1, 8], [3.6, 9.6], [3.8, 14.6], [5.4, 18], [9, 19.8], [22, 20], [30, 20], [35.4, 19.4], [38.4, 16.6], [42, 15.5], [46, 14.4], [48.4, 11], [50.6, 7], [54, 5.4], [57, 7.4], [57.6, 11], [57.6, 19]],
  },
  vanemuinehall: {
    'one way: up the steps, the middle door, the east aisle, over the stage, the west aisle, the west door': [[-17, 1.95], [-12, 1.95], [-6, 1.95], [1, 1.9], [6, 2.5], [10.5, 2.4], [14.2, 0.2], [15, -3.5], [14, -7], [12.6, -10], [12.5, -14], [12.4, -19], [12.4, -27], [12.4, -33], [13.4, -36], [16, -37.8], [20, -38], [24, -37.8], [26.6, -36], [27.6, -33], [27.6, -27], [27.6, -19], [27.5, -14], [27, -10], [25.6, -5], [25.1, 0], [25.1, 3]],
    'one way: the west door, along the foyer, the east door': [[25.1, 3.4], [25.1, -1], [23.6, -6], [19, -9.6], [13, -9.4], [8.4, -7.4], [5.9, -3.6], [5.5, 0], [5.5, 3]],
  },
  pyssihall: {
    'the west doorway, past the bar, along the vault, out by the east doorway': [[7, -9], [7, -3], [7, 2], [8.2, 5.2], [11.6, 8], [16, 8.4], [20, 7.9], [23, 5.8], [24.5, 2], [24.5, -3], [24.4, -9]],
    'the middle doorway, before the stage, round by the bar, out by the west doorway': [[15.9, -9], [15.9, -2], [15.9, 2], [15.4, 5.6], [12.6, 8.2], [9.6, 7.8], [7.4, 5.4], [7, 1], [7, -4], [7.4, -9]],
    'one way: down the drive, the yard, the middle doorway, under the east gallery, the east doorway': [[31, -26], [30.5, -19], [27, -13.6], [20, -10.4], [16.4, -6], [15.9, -1], [15.9, 3], [17.4, 6.8], [20, 8.2], [22.8, 7], [24.4, 4], [24.5, 0], [24.5, -5]],
    'one way: along the hill over it': [[7, 8, 30], [13, 8], [19, 8], [25, 8]],
  },
  lennujaamhall: {
    'in by the porch, past the desks, security, out by the gate onto the apron': [[12.2, -24], [12.2, -14], [12.15, -8.6], [12.1, -1], [10.6, 5], [7.6, 9], [5.8, 13], [5.9, 17], [6, 23], [6, 30.6], [5.6, 38], [6.4, 45]],
    'the apron, the arrivals, the baggage, the hall, out by the porch': [[18.6, 45], [18.4, 38], [18.4, 30.6], [18.6, 25], [19.9, 19], [20.4, 13], [18.4, 7.6], [13.8, 2.6], [12.15, -3], [12.15, -8.6], [12.2, -15], [12.2, -23]],
  },
  tahetorn: {
    'the main door, the east hall, round by the telescope, out by its door': [[0, -14], [0, -8], [0, -2], [0.2, 2.6], [2, 5.6], [5, 6.5], [8.6, 6.7], [11.6, 6.4], [13.4, 4.2], [13.6, 1], [13.6, -3], [13.4, -8]],
    'the west door, the hall of the stars, the foyer, out by the main door': [[-13.6, -8], [-13.6, -3], [-13.6, 1], [-13.4, 4.2], [-11.4, 6.6], [-8.6, 6.8], [-5, 6.5], [-2, 5.6], [-0.2, 2.6], [0, -2], [0, -8], [0, -14]],
  },
  alecoq: {
    'the shop, out by the crossing': [[-29, -19.6], [-22, -19.4], [-14, -18.6], [-8.6, -18.2], [-6.2, -15], [-5.8, -10], [-6, -7]],
    'the time tunnel, round under the malt tower, between the drums, out of the pub': [[-5, 3.3], [2, 3.3], [11, 3.3], [16, 4.0], [21, 4.2], [25.6, 4.2], [28.4, 5.8], [29.5, 8.8], [28.9, 11.8], [26.2, 13.4], [21.8, 13], [10.5, 12.55], [3, 12.55], [-4, 12.55]],
    'the pub, the drums, the oldest beer, out under the red canopy': [[-4, 12.55], [5, 12.55], [16, 12.4], [22, 12.9], [26.2, 13.2], [28.9, 11.4], [29.3, 8.6], [27.8, 6.2], [24.8, 5], [21, 4.6], [18.6, 3.2], [18.2, 0], [18.2, -5]],
  },
  aparaat: {
    'the gateway from Kastani, round the yard, out to Riia': [[-10, 52.7], [-3, 52.7], [8, 52.7], [19, 52.8], [25, 55], [30, 60], [31.5, 70], [30, 79], [24.5, 82.4], [19.4, 78], [19, 68], [21.5, 58], [27, 50], [30.5, 42], [31.4, 32], [31, 24], [31, 18], [32.5, 13], [35.6, 7], [37.5, 2], [37.5, -4]],
    'the way between Riia and the yard, into the bookshop and back, the cafe': [[37.5, -4], [37.5, 1], [35.6, 5], [31, 5.6], [25.5, 4.4], [21, 5.4], [17.8, 7], [21, 12], [25, 14], [30, 14], [36, 14], [42, 13.9], [46.6, 12.6], [47.2, 8], [45, 4.6], [41, 4.2], [36, 6], [32, 12], [31, 17], [31, 24]],
    'Kolm Tilli: in by the first door, past the bar, out by the terrace': [[32, 48.9], [38, 48.9], [41.6, 49], [43.8, 50.6], [44.8, 54], [44.8, 57.6], [43.8, 60.6], [41, 62.2], [38, 62.2], [32, 62.2]],
    'Armastuse saal, through to the gallery and out': [[17.6, 86], [17.6, 93], [18.4, 96.4], [21.6, 98.7], [25, 99.4], [29, 98.9], [32, 97.8], [33.2, 95], [33.2, 88]],
  },
  turg: {
    'the river side, between the stalls, down to the fish and out': [[13, -10], [17, -8], [21.6, -5], [23.6, -1], [23.6, 8], [23.6, 20], [23.6, 30], [23.4, 35], [20.6, 38.6], [15, 39.2], [7, 39], [-3, 39]],
    'Vabaduse, the long way, the goods end': [[-10, 16.15], [-1, 16.15], [12, 16.15], [30, 16.15], [44, 16.15], [51, 16.15], [60, 16.15]],
    'the goods end, round the fruit, out to the river': [[60, 16.15], [51, 16.15], [42, 16.15], [33, 16.15], [27, 17], [24.4, 19.6], [22.4, 22.8], [18, 23.8], [12, 23.6], [8.4, 21], [8.2, 17], [12, 15.6], [19, 14.6], [23, 9], [23.6, 2], [23, -4], [17, -9]],
  },
  ulikoolhall: {
    'Jakobi, the gate, the yard, the lobby, the forecourt, Ülikooli': [[15.5, -73], [18, -65.5], [19, -56], [19.5, -44], [21, -34], [27, -30], [31.2, -27], [31.5, -23], [31.3, -18], [32, -9.5], [35.2, -4.6], [36.25, -1], [36.25, 5], [34.4, 9], [31, 10.4], [25, 8.2], [12, 7.4], [3, 7], [-5, 7]],
    'the columns, past the stair, the yard by the museum': [[36.25, 10.4], [36.25, 9], [36.25, 3], [36, -4], [32.4, -8.4], [31.2, -13], [31.4, -19], [31.5, -24], [31.5, -29]],
    'the yard, past the cloakroom, out between the columns': [[39.9, -29], [39.9, -24], [40, -19], [40.4, -13], [39.4, -8], [36.8, -4], [36.25, 2], [36.25, 6], [36.25, 9.4]],
    'the columns, the hall of statues, the mummies, the yard': [[36.25, 10.4], [36.25, 4], [36.25, -1], [35.8, -4.6], [33.4, -6.8], [29, -6.4], [23, -5], [12, -5.4], [7, -6.6], [4.6, -11], [6.6, -15.6], [12, -16.4], [22, -16.6], [27.4, -17.6], [31, -20.4], [31.5, -24], [31.5, -29]],
  },
  vaksalhall: {
    'one way: the square, the porch, the middle hall, over the platform to the tracks': [[-5, -36], [-5, -28], [-5, -21], [-5, -16], [-5, -9], [-5, -3], [-5, 1], [-5, 6]],
    'one way: the middle hall, the benches, the west door': [[-5, -28], [-5, -21], [-5, -15], [-6, -11], [-9, -8.7], [-13, -8.2], [-16.4, -6.4], [-18.1, -3], [-18.3, 1], [-18.3, 6]],
    'one way: the middle hall, the buffet, the east door': [[-5, -28], [-5, -21], [-5, -15], [-4, -11], [-1, -8.7], [2, -7.8], [4.6, -5.4], [5.6, -2], [5.8, 1], [5.9, 6]],
    'one way: along the platform, round the west room and the middle hall, down the steps': [[-34, 0.6], [-26, 0.4], [-21, 0], [-18.6, -3], [-16.4, -6.4], [-13, -8.2], [-9, -8.7], [-6, -11], [-5, -15], [-5, -21], [-5, -30]],
  },
  sirelihall: {
    'one way: the lawn, the ramp, through the gable, the living room, the kitchen': [[-24, -7.7], [-15, -7.7], [-10, -7.7], [-4, -7.6], [0.5, -7.6], [3.2, -7.6]],
    'one way: the ramp, the living room, the dining table': [[-24, -8.2], [-15, -8.2], [-10, -8.2], [-4, -8.2], [0, -7.9], [2.4, -6.2], [2.9, -4.6]],
  },
};
// (doors with less than the usual run before them: how many metres there are)
const SHORT = { aparaat: { 'Riia': 4.6 }, pyssihall: { 'the west doorway': 6, 'the middle doorway': 8, 'the east doorway': 8 }, vanemuinehall: { 'the west door': 2, 'the middle door': 2, 'the east door': 2 }, turg: { 'the river side': 5 }, ulikoolhall: { 'the main door': 10 }, vaksalhall: { 'the door to the square': 12, 'the middle door to the platform': 2.4, 'the west room\'s door to the platform': 2.4, 'the east room\'s door to the platform': 2.4 } };
// (roofs: u, v, how high)
const ROOFS = {
  tasku: [[70, 12, 23.8], [2.5, 30, 20.1], [2, 12, 12.8], [80, 70, 23.8]],
  aura: [[27.7, -18, 10], [84, -44, 8.4], [14, -42, 6.7], [68.6, -42, 5.1]],
  ahhaa: [[-12, 38, 8.8], [27, 54, 8.8], [58, 30, 8.8], [56, 55.6, 4.95]],
  kaubamaja: [[50, -38, 21.8], [30, -8, 21.8], [68.3, -19.9, 28.3], [63.5, -62.3, 27.7]],
  kvartal: [[88, -40, 28.8], [10, -40, 21.4], [63, -45, 21.65], [21, -55, 14.4], [55, -15, 28.8], [80, -96, 9.3]],
  lounakeskus: [[60, -6, 47.2], [60, -17, 50.1], [60, -50, 47.8], [-55, -60, 47.9], [150, -41, 55.42], [-55, -130, 69.5], [20, -160, 46.2], [60, -100, 57.5], [-45, -151.8, 44.99], [-15, -60, 52.7]],
  lennujaamhall: [[12, 6, 39.9], [22, 20, 39.9], [12.2, -5, 34.25], [12, 32.5, 34]],
  tahetorn: [[8, 6, 39.6], [-10, 11, 39.6]],
  alecoq: [[8, 9, 41.75], [30, 14, 42.8], [28.2, 1.5, 45], [-10, -19, 28.1], [-27, -18, 26.3]],
  aparaat: [[30, 5, 43.6], [25, 10, 45.8], [12, 30, 42.6], [45, 40, 37.5], [47, 80, 38.8]],
  jaaaeg: [[20, 11.6, 33.21], [48, 16, 26.81], [55, 4, 29.61]],
  magaziin: [[10, -20, 16.85], [30, -8, 16.85], [35, -33, 16.85]],
};
if (MAP && existsSync(new URL('drives.mjs', DIR))) { const m = await import(new URL('drives.mjs', DIR)); Object.assign(DRIVES, m.DRIVES); Object.assign(SHORT, m.SHORT); Object.assign(ROOFS, m.ROOFS); }
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let wrong = 0;
async function test(name) {
  const PLAN = read(name), said = [], bad = [], say = (ok, word, ...rest) => { if (!ok) bad.push(rest.join(' ')); said.push(`${ok ? 'ok   ' : word} ${rest.join(' ')}`); };
  const ctx = await b.newContext(touch ? { viewport: { width: 422, height: 195 }, hasTouch: true, isMobile: true } : { viewport: { width: 320, height: 180 } });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => say(false, 'ERROR', 'the page:', e.message));
  await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&city=${CITY}${CITY === 'riga' ? '&riga=1' : ''}&xmas=0&gfx=low${opt('q', '')}`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
  await p.evaluate(async ([x, z, r]) => { __game.renderer.render = () => {}; __game.place({ x: x + r + 12, z, yaw: 0 }); await __game.world.loadAround(x, z, r + 120); }, [...PLAN.c, PLAN.r]);
  await p.waitForTimeout(1500);
  const R = await p.evaluate(({ PLAN, DRIVES, ROOFS, SHORT, only, way }) => {
    const g = __game, c = g.car, { o: O, yaw } = PLAN, C = Math.cos(yaw), S = Math.sin(yaw), X = (u, v) => O[0] + u * C + v * S, Z = (u, v) => O[1] - u * S + v * C;
    const uv = () => { const x = c.x - O[0], z = c.z - O[1]; return [x * C - z * S, x * S + z * C]; }, r1 = (q) => q.map((t) => +t.toFixed(1));
    const turn = (tx, tz) => { const a = Math.atan2(tx - c.x, -(tz - c.z)) - c.yaw; return Math.atan2(Math.sin(a), Math.cos(a)); };
    const start = (a, to) => {
      g.place({ x: X(...a), z: Z(...a), yaw: Math.atan2(X(...to) - X(...a), -(Z(...to) - Z(...a))) });
      const y = a[2] || (PLAN.hill && a[1] > 0 ? PLAN.hill.y : 0) || upon(a[0], a[1]);      // (a way that begins up on a deck, or in a hall under a hill)
      if (y) { c.airborne = true; c.airTime = 0.1; c.hy = c.y = y + 0.4; }
      g.sim(y ? 1 : 0.5, {});
    };
    const drive = (W, jump = false, most = 8) => {
      start(W[0], W[1]);
      const OVER = PLAN.hill && W[0][2] > PLAN.hill.y + 5 ? PLAN.hill.y + 5 : 0;
      let k = 1, t = 0, low = 99, up = -99, tilt = 0, off = null;
      for (; t < 60 && k < W.length; t += 1 / 60) {
        const tx = X(...W[k]), tz = Z(...W[k]);
        if (Math.hypot(tx - c.x, tz - c.z) < 2.6) { k++; continue; }
        const e = turn(tx, tz), fast = Math.abs(e) > 0.35 ? 3.5 : most;
        g.sim(1 / 60, { up: c.vx < fast ? 0.7 : 0, down: c.vx > fast + 1 ? 0.6 : 0, left: Math.max(0, Math.min(1, -e * 3)), right: Math.max(0, Math.min(1, e * 3)) });
        up = Math.max(up, c.y); low = Math.min(low, c.y); tilt = Math.max(tilt, Math.abs(c.roll || 0));
        if (!off && t > 0.5) { const q = uv(), y = OVER ? [c.y > OVER ? c.y : W[0][2]] : floorsAt(...q); if (y.length && !y.some((h) => Math.abs(h - c.y) < 1.4 || (jump && c.y > h))) off = [...r1(q), +c.y.toFixed(1), +y[0].toFixed(1)]; }      // (in the cellar under a hall, not in it, but for a way that jumps down from an upper floor; or fallen through the hill it was to drive over)
      }
      return { off, got: k, of: W.length, at: r1(uv()), t: +t.toFixed(1), y: [+low.toFixed(2), +up.toFixed(2)] };
    };
    const out = { drives: {}, walls: [], roofs: [], tried: 0 };
    const within = (P, u, v) => { let on = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > v) !== (P[j][1] > v) && u < ((P[j][0] - P[i][0]) * (v - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) on = !on; return on; };
    const curved = ({ c: m, w, t }, u, v) => { const d = Math.hypot((u - m[0]) * w[0], (v - m[1]) * w[1]), i = t.findIndex((q) => d <= q[0]); return i < 1 ? t[i < 0 ? t.length - 1 : 0][1] : t[i - 1][1] + ((t[i][1] - t[i - 1][1]) * (d - t[i - 1][0])) / (t[i][0] - t[i - 1][0]); };
    const roofAt = (y, u, v) => (typeof y === 'number' ? y : y.t ? curved(y, u, v) : y[0] + y[1] * u + y[2] * v);
    const inside = (p, u, v) => { let q = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { const a = p[i], b = p[j]; if ((a[1] > v) !== (b[1] > v) && u < ((b[0] - a[0]) * (v - a[1])) / (b[1] - a[1]) + a[0]) q = !q; } return q; };
    const floorsAt = (u, v) => [...PLAN.floors, ...(PLAN.decks || [])].filter((f) => inside(f.p, u, v)).map((f) => roofAt(f.y, u, v));      // (a footbridge or a gallery is a deck)
    // a way begins on a hall's own floor, or before its door on what lies there: a house on a terrace has the map's ground metres under both
    const upon = (u, v) => {
      const y = floorsAt(u, v); if (y.length) return y[0];
      const d = PLAN.doors.reduce((m, q) => { const l = Math.hypot(q.a[0] + (q.d[0] * q.w) / 2 - u, q.a[1] + (q.d[1] * q.w) / 2 - v); return l < m.l ? { l, q } : m; }, { l: 40 }).q;
      const x = X(u, v), z = Z(u, v), top = d ? g.world.floorAt(x, z, d.g + 1) : 0;
      return top > g.world.heightAt(x, z) + 1.5 ? top : 0;
    };
    if (!only || only === 'drives') {
      for (const d of way ? [] : PLAN.doors) {
        const m = [d.a[0] + d.d[0] * d.w / 2, d.a[1] + d.d[1] * d.w / 2], at = (t) => [m[0] + d.n[0] * t, m[1] + d.n[1] * t], W = [[...at(SHORT[d.name] || d.far + 6), d.g], at(1), [...at(-4), d.y]];      // (each on its own floor: a house may stand on a deck)
        out.drives[`the door '${d.name || r1(m)}'`] = [drive(W), drive([...W].reverse())];
      }
      for (const [n, W] of Object.entries(DRIVES)) if (n.includes(way)) out.drives[n] = n.startsWith('one way') ? [drive(W, n.includes('railing'))] : [drive(W), drive([...W].reverse())];
    }
    // every wall a car can stand before: from 5 m off (or 3), square on, at full throttle for as long as it takes to reach it twice over
    if (!only || only === 'walls') for (const [u0, v0, u1, v1, top, foot] of PLAN.walls) {
      const l = Math.hypot(u1 - u0, v1 - v0), nu = (v1 - v0) / l, nv = -(u1 - u0) / l, m = [(u0 + u1) / 2, (v0 + v1) / 2];
      if (l < 1.5) continue;
      for (const away of [6, 3.4]) {
        const a = [m[0] + nu * away, m[1] + nv * away];
        if (PLAN.walls.some(([p0, q0, p1, q1, t, f = -99], j) => { const s = Math.max(0, Math.min(1, ((a[0] - p0) * (p1 - p0) + (a[1] - q0) * (q1 - q0)) / ((p1 - p0) ** 2 + (q1 - q0) ** 2))); return f < top - 2 && t > top - 6 && Math.hypot(a[0] - p0 - s * (p1 - p0), a[1] - q0 - s * (q1 - q0)) < 0.5; })) continue;      // (in the thick of another wall)
        start(a, m);
        const q = uv();
        if (Math.hypot(q[0] - a[0], q[1] - a[1]) > 0.4 || c.y > top - 1 || foot > c.y + 1.2 || g.world.floorAt(c.x, c.z, c.y + 2.2) > c.y + 0.6) continue;     // (something stands there, that is a roof, the wall is the one over a door, or it was put into the earth under a floor)
        for (let t = 0; t < 2.2; t += 1 / 60) g.sim(1 / 60, { up: 1 });
        const e = uv(), past = (e[0] - m[0]) * nu + (e[1] - m[1]) * nv;
        out.tried++;
        if (past < -0.3 && Math.abs((e[0] - m[0]) * nv - (e[1] - m[1]) * nu) < l / 2 + 1) out.walls.push({ wall: r1([u0, v0, u1, v1]), from: r1(a), at: r1(e), past: +past.toFixed(1), y: +c.y.toFixed(1) });
        break;
      }
    }
    if (!only || only === 'roofs') for (const [u, v, y] of ROOFS) {
      start([u, v], [u + 1, v]); c.airborne = true; c.airTime = 0.5; c.hy = c.y = y + 4; g.sim(2.5, {});
      // (a pitched roof lets the car slide: then what counts is the roof where it stands now, its lowest and highest under a car's length)
      const dx = c.x - PLAN.o[0], dz = c.z - PLAN.o[1], u1 = dx * Math.cos(PLAN.yaw) - dz * Math.sin(PLAN.yaw), v1 = dx * Math.sin(PLAN.yaw) + dz * Math.cos(PLAN.yaw);
      const top = [[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]].map(([a, b]) => Math.max(...PLAN.roofs.filter((r) => within(r.p, u1 + a, v1 + b)).map((r) => roofAt(r.y, u1 + a, v1 + b)))).filter((h) => h > -Infinity);
      out.roofs.push([u, v, y, +c.y.toFixed(2), +u1.toFixed(1), +v1.toFixed(1), +Math.min(y, ...top).toFixed(2), +Math.max(...top, top.length ? -Infinity : y).toFixed(2)]);
    }
    return out;
  }, { PLAN, DRIVES: DRIVES[name] || {}, ROOFS: ROOFS[name] || [], SHORT: SHORT[name] || {}, only, way: opt('way', '') });
  for (const [n, L] of Object.entries(R.drives)) L.forEach((r, i) => say(r.got === r.of && !r.off, r.off ? 'UNDER' : 'STUCK', i ? 'back:' : '     ', n, r.off ? `at ${r.off.slice(0, 2)} the car was ${r.off[2]} high, the floor there is ${r.off[3]}` : r.got === r.of ? `${r.t} s, floor ${r.y.join(' to ')}` : `${r.got} of ${r.of}, at ${r.at}, ${r.y}`));
  for (const w of R.walls) say(false, 'THROUGH', 'the wall', w.wall.join(','), 'from', w.from.join(','), 'stood at', w.at.join(','), `${-w.past} m past it, ${w.y} high`);
  if (R.tried) say(!R.walls.length, 'WALLS', R.tried, 'walls at full throttle,', R.walls.length, 'driven through');
  for (const [u, v, y, at, u1, v1, lo, hi] of R.roofs) say(Math.abs(at - y) < 0.6 || (hi > lo + 0.1 && at > lo - 0.4 && at < hi + 0.7 && at > hi - 3), 'WRONG', 'dropped on the roof at', u, v, y, 'stands at', at, ...(Math.hypot(u1 - u, v1 - v) > 1 ? ['having slid to', u1, v1] : []), ...(hi > lo + 0.1 ? [`(a roof of ${lo} to ${hi})`] : []));
  await ctx.close();
  console.log(`\n${name}\n${said.join('\n')}\n${bad.length ? `${bad.length} wrong` : 'all right'}`); wrong += bad.length;
}
const wait = [...LIST];
await Promise.all([0, 1].map(async () => { while (wait.length) await test(wait.shift()); }));
await b.close();
process.exit(wrong ? 1 : 0);
