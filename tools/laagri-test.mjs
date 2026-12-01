// The Laagri kart centre's roof (src/world/tln/laagrideck.js), on the real map in node: a car driven in under the
// north tower, up the old car park ramp and onto the deck; back down; a car on the deck driven at its edges stays on;
// a car on the ground driven at the building's wall and at the ramp's side is kept out; a car on the deck meets the
// tyre stacks.
//   node tools/laagri-test.mjs [--verbose]
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { CARS } from '../src/cars/specs.js';
import { createCar, stepCar } from '../src/cars/physics.js';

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
writeFileSync(join(dir, 'city.mjs'), "export const DATA = '';\n");
writeFileSync(join(dir, 'data.mjs'), readFileSync(join(root, 'src/world/data.js'), 'utf8').replace('import.meta.env.BASE_URL', "''").replace("'../city.js'", "'./city.mjs'").replace("'../jobs.js'", "'./jobs.mjs'").replace("'../cars/tops.js'", `'${pathToFileURL(join(root, 'src/cars/tops.js')).href}'`));
const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
const world = await loadWorldData();
const L = await import(pathToFileURL(join(root, 'src/world/tln/laagrideck.js')));
const { DECK, at, uvOf, RAMP, GATE, BW, BD } = L;
await world.loadAround(L.MID[0], L.MID[1], 500);
const t0 = performance.now();
const deck = L.laagriDeck(world);
const made = performance.now() - t0;
deck.update({ x: L.MID[0], z: L.MID[1] });
check(deck.ledged, 'the deck\'s and the ramp\'s walls are laid', `set up in ${made.toFixed(0)} ms`);
const spec = Object.values(CARS)[0];
const yawTo = (a, b) => Math.atan2(b[0] - a[0], -(b[1] - a[1]));
const carAt = (u, v, to, y) => { const p = at(u, v), q = at(to[0], to[1]); return createCar(spec, { x: p[0], z: p[1], yaw: yawTo(p, q), y: y ?? world.heightAt(p[0], p[1]) }); };

// drive through the points (in the building's frame) at a held speed, or at a point's own (its third number);
// returns the track [u, v, y]
function drive(car, pts, kmh, tmax = 60) {
  const out = [];
  let i = 0;
  for (let t = 0; t < tmax && i < pts.length; t += dt) {
    const [tx, tz] = at(pts[i][0], pts[i][1]);
    if (Math.hypot(tx - car.x, tz - car.z) < 2.5) { i++; continue; }
    const want = Math.atan2(tx - car.x, -(tz - car.z)), sp = (pts[i][2] ?? kmh) / 3.6;
    let d = want - car.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    stepCar(car, { up: Math.max(0, Math.min(1, (sp + 0.3 - car.vx) * 0.5)), down: car.vx > sp + 1 ? 0.5 : 0, steer: Math.max(-1, Math.min(1, d * 2.5)) }, world, dt);
    const [u, v] = uvOf(car.x, car.z);
    out.push([u, v, car.y]);
  }
  return { out, done: i >= pts.length };
}
const where = (car) => { const [u, v] = uvOf(car.x, car.z); return `at u ${u.toFixed(1)}, v ${v.toFixed(1)}, y ${car.y.toFixed(2)}`; };
const mid = (RAMP.u0 + RAMP.u1) / 2;

// ---- 1. in under the tower, up the ramp, onto the deck and along its north-east side
for (const kmh of [20, 40]) {
  const car = carAt(mid, -14, [mid, 0]);
  const r = drive(car, [[mid, 0], [mid, 20], [mid, 44], [mid, 55, 14], [5.5, 59.5, 12], [9.5, 61, 12], [13.5, 63.5, 15], [18, 67, 15], [26, 67.5, 20], [36, 67.5, 20]], kmh);
  const onRamp = r.out.filter(([u, v]) => v > 2 && v < 55 && u < 8);
  const smooth = onRamp.every(([, v, y], k) => k === 0 || Math.abs(y - onRamp[k - 1][2]) < 0.12);
  check(r.done, `${kmh} km/h: in under the tower, up the ramp and onto the deck`, where(car));
  check(onRamp.length > 50 && smooth, `${kmh} km/h: a steady climb, no step on the way`, `${onRamp.length} steps on the ramp`);
  check(Math.abs(car.y - DECK) < 0.4, `${kmh} km/h: on the deck at the end, along the track's south-west straight`, where(car));
}
// ---- 2. back down
{
  const car = carAt(34, 67.5, [20, 67.5], DECK + 0.05);
  const r = drive(car, [[24, 67.5, 15], [18, 66.5, 12], [13.5, 63, 12], [9.5, 60.5, 10], [6, 58.5, 10], [mid, 53, 12], [mid, 45], [mid, 20], [mid, 2], [mid, -14]], 30);
  check(r.done && Math.abs(car.y - world.heightAt(car.x, car.z)) < 0.5, 'down the ramp and out under the tower', where(car));
}
// ---- 3. on the deck, driven at its edges: stays on top
for (const [name, from, to] of [['the north-east edge', [40, 20], [40, -12]], ['the south-east edge', [50, 22], [86, 22]], ['the south-west edge', [30, 55], [30, 86]], ['the ramp\'s side', [25, 40], [-8, 40]], ['the corner by the frame', [55, 20], [80, 0]]]) {
  for (const kmh of [45, 90]) {
    const car = carAt(from[0], from[1], to, DECK + 0.05);
    drive(car, [to], kmh, 5);
    const [u, v] = uvOf(car.x, car.z);
    check(car.y > DECK - 0.3 && u > RAMP.wall && u < BW && v > 0 && v < BD, `on the deck at ${name}, ${kmh} km/h: kept on top`, where(car));
  }
}
// ---- 4. on the ground: at the building's wall, at the ramp's outer side, at the ramp's lane from the side of the door
for (const [name, from, to] of [['the north-east wall', [40, -25], [40, 20]], ['the ramp\'s outer side', [-20, 40], [12, 40]], ['the south-west wall', [30, 95], [30, 50]]]) {
  const car = carAt(from[0], from[1], to);
  drive(car, [to], 60, 6);
  const [u, v] = uvOf(car.x, car.z);
  check(!(u > 0.3 && u < BW - 0.3 && v > 0.3 && v < BD - 0.3) && Math.abs(car.y - world.heightAt(car.x, car.z)) < 0.6, `on the ground at ${name}: kept out`, where(car));
}
// ---- 5. on the ramp, driven at its sides: stays in the lane
for (const [name, to] of [['its outer wall', [-12, 44]], ['the wall under the deck', [20, 44]]]) {
  const car = carAt(mid, 30, [mid, 36], L.rampY(30, deck.footY()) + 0.05);
  drive(car, [[mid, 36], to], 35, 6);
  const [u, v] = uvOf(car.x, car.z);
  check(u > RAMP.u0 - 0.5 && u < RAMP.wall && Math.abs(car.y - L.rampY(v, deck.footY())) < 0.5, `on the ramp at ${name}: kept in the lane`, where(car));
}
// ---- 6. the tyre stacks: a car on the deck driven square into a row stops at it; a car on the ground under them does not feel them
{
  const car = carAt(30, 68, [30, 80], DECK + 0.05);
  drive(car, [[30, 80]], 40, 4);
  const [, v] = uvOf(car.x, car.z);
  check(v < 70.9 - 0.2 && car.y > DECK - 0.3, 'on the deck, square into the row along the south-west edge: stopped by the tyres', where(car));
}
console.log(`${checks - fails} of ${checks} checks passed`);
process.exit(fails ? 1 : 0);
