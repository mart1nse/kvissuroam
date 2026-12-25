// Tallinn airport's departures deck (src/world/tln/airport.js), on the real map in node: a car driven up the ramp
// from the roundabout onto the deck, along the forecourt and down the way out at the north end, and back; a car on
// the deck driven at a wing's edge stays on; a car on the ground driven at the ramp's side is kept out from under it.
//   node tools/airport-test.mjs [--verbose] [--old]
// with what stands on the deck since Blender made it (none with --old, a page with ?blender=0: the stairs' hoods, the covered walk's posts, the lamp masts:
// src/world/tln/airportplan.json), and drives at and between those.
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';
import { writeWorld } from './world-node.mjs';

const verbose = process.argv.includes('--verbose');
const dt = 1 / 120;
let fails = 0, checks = 0;
const check = (ok, what, detail = '') => { checks++; if (!ok) fails++; if (!ok || verbose) console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${detail ? `  (${detail})` : ''}`); };

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const DATA = join(root, 'public/data/tln/');
globalThis.fetch = async (name) => {
  let buf;
  try { buf = readFileSync(join(DATA, String(name).replace(/^data\//, ''))); } catch { return { ok: false }; }
  if (buf[0] === 0x1f && buf[1] === 0x8b) buf = gunzipSync(buf);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  return { ok: true, arrayBuffer: async () => ab, json: async () => JSON.parse(buf.toString('utf8')) };
};
const dir = mkdtempSync(join(tmpdir(), 'lr-'));
writeFileSync(join(dir, 'jobs.mjs'), 'export const jobs = { add(f) { const g = f(); if (g && g.next) for (const _ of g); }, late: () => false };\n');
writeFileSync(join(dir, 'city.mjs'), "export const DATA = '', ATTACHED = '', TOWN_DATA = '', RIGA = false, TARTU = false, TOWN_GREEN = false;\n");
writeWorld(root, dir);
const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
const world = await loadWorldData();
const { airportDeck, DECK } = await import(pathToFileURL(join(root, 'src/world/tln/airportdeck.js')));
await world.loadAround(-2660, 5230, 700);
const deck = airportDeck(world);
deck.update({ x: -2600, z: 5230 });
check(deck.ledged, 'the deck\'s and the ramps\' walls are laid');
const spec = Object.values(CARS)[0], FIN = !process.argv.includes('--old');
const PLAN = JSON.parse(readFileSync(join(root, 'src/world/tln/airportplan.json'), 'utf8')), WING = Math.atan2(0.533, 0.846);
if (FIN) world.addSolids([...PLAN.hoods.map(([x, z, k]) => ({ x, z, yaw: k ? 0 : WING, hx: 2.65, hz: 2.0, tall: 3.2 })), ...PLAN.posts.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.18, hz: 0.3, tall: 3 })), ...PLAN.masts.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.12, hz: 0.12, tall: 9 }))]);

// drive through the points at a held speed; returns the track [x, z, y, ground under]
function drive(car, pts, kmh, tmax = 60) {
  const out = [];
  let i = 0;
  for (let t = 0; t < tmax && i < pts.length; t += dt) {
    const [tx, tz] = pts[i];
    if (Math.hypot(tx - car.x, tz - car.z) < 4) { i++; continue; }
    const want = Math.atan2(tx - car.x, -(tz - car.z));
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    stepCar(car, { up: Math.max(0, Math.min(1, (kmh / 3.6 + 0.3 - car.vx) * 0.5)), down: car.vx > kmh / 3.6 + 2 ? 0.4 : 0, steer: Math.max(-1, Math.min(1, d * 2.5)) }, world, dt);
    out.push([car.x, car.z, car.y]);
  }
  return { out, done: i >= pts.length };
}
const onDeck = (x, z) => x < -2641.5 && x > -2690 && z > 5118 && z < 5322;

// ---- 1. up the south ramp, along the forecourt, down the north end
for (const kmh of [30, 60]) {
  const car = createCar(spec, { x: -2638.8, z: 5384, yaw: -0.3, y: world.heightAt(-2638.8, 5384) });
  const r = drive(car, [[-2642.5, 5369], [-2646, 5356], [-2648.5, 5338], [-2650, 5300], [-2650, 5200], [-2652, 5130], [-2655, 5100], [-2656, 5072], [-2656, 5055]], kmh);
  const deck = r.out.filter(([x, z]) => onDeck(x, z));
  const low = deck.reduce((m, q) => Math.min(m, q[2]), 1e9);
  check(r.done, `${kmh} km/h: up from the roundabout, over the deck and down at the north end`, `at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, y ${car.y.toFixed(2)}`);
  check(deck.length > 100 && low > DECK - 0.4, `${kmh} km/h: on the deck all along it`, `lowest ${low.toFixed(2)}`);
  check(Math.abs(car.y - world.heightAt(car.x, car.z)) < 0.8, `${kmh} km/h: back on the ground after the way down`, `y ${car.y.toFixed(2)} ground ${world.heightAt(car.x, car.z).toFixed(2)}`);
}
// ---- 2. the other way: up at the north end, down the ramp to the roundabout
{
  const car = createCar(spec, { x: -2656, z: 5055, yaw: Math.PI, y: world.heightAt(-2656, 5055) });
  const r = drive(car, [[-2655, 5100], [-2650, 5140], [-2650, 5300], [-2649, 5332], [-2647, 5350], [-2643, 5368], [-2640, 5380]], 40);
  const deck = r.out.filter(([x, z]) => onDeck(x, z));
  check(r.done && deck.length > 100 && deck.every((q) => q[2] > DECK - 0.4), 'the other way: up at the north end, down to the roundabout', `at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, y ${car.y.toFixed(2)}`);
}
// ---- 3. on the deck, driven at a wing's outer edge and at the deck's south edge: stays on top
for (const [name, from, to] of [['a wing\'s edge', [-2700, 5160], [-2760, 5196]], ['the south edge over the lower road', [-2670, 5290], [-2670, 5345]], ['the corner by the ramp', [-2660, 5300], [-2658, 5345]]]) {
  const car = createCar(spec, { x: from[0], z: from[1], yaw: Math.atan2(to[0] - from[0], -(to[1] - from[1])), y: DECK + 0.05 });
  drive(car, [to], 45, 6);
  check(car.y > DECK - 0.5, `on the deck, at ${name}: kept on top`, `at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, y ${car.y.toFixed(2)}`);
}
// ---- 4. on the ground beside the ramp, driven at its side: kept out from under it
{
  const car = createCar(spec, { x: -2668, z: 5352, yaw: Math.PI / 2, y: world.heightAt(-2668, 5352) });
  drive(car, [[-2630, 5348]], 40, 6);
  check(car.x < -2652.5 && car.y < DECK - 2, 'on the ground beside the ramp: kept out from under it', `at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, y ${car.y.toFixed(2)}`);
}
// ---- 5. (not with --old) a stair's hood and a post stop a car, the gaps between the posts let it through
if (FIN) {
  const at = (from, to, kmh = 30) => { const car = createCar(spec, { x: from[0], z: from[1], yaw: Math.atan2(to[0] - from[0], -(to[1] - from[1])), y: DECK + 0.05 }); const r = drive(car, [to], kmh, 5); return { car, r }; };
  for (const [x, z, k] of PLAN.hoods) {
    const w = k ? [1, 0] : [0.846, -0.533], { car, r } = at([x + w[0] * 9, z + w[1] * 9], [x - w[0] * 3, z - w[1] * 3], 20);
    check(!r.done && Math.hypot(car.x - x, car.z - z) > 2.4 && car.y > DECK - 0.4, `the hood at ${x}, ${z} stops a car`, `at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, y ${car.y.toFixed(2)}`);
  }
  const [px, pz] = PLAN.posts[4], a = at([px - 8, pz], [px + 12, pz]);
  check(!a.r.done && a.car.x < px, 'a post of the covered walk stops a car', `at ${a.car.x.toFixed(1)}`);
  const row = PLAN.posts.filter(([x]) => x < -2662).map(([, z]) => z).sort((q, p) => q - p);
  for (const g of [5180, 5225, 5270]) { const i = row.findIndex((z) => z > g), z = (row[i - 1] + row[i]) / 2, b = at([-2671, z], [-2652, z]); check(b.r.done, `between the posts by the crossing at ${g}`, `at ${b.car.x.toFixed(1)}, ${b.car.z.toFixed(1)}`); }
}
console.log(`${checks - fails}/${checks} checks passed`);
process.exit(fails ? 1 : 0);
