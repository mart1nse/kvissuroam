// The heavy tyre wall of the last corner of Ahvenisto's rallycross (`HEAVY`, src/world/hml/rxside.js; Martin, 27 Dec 2026: "make the tires in this barrier
// a lot heavier, they can move max 0,5m perhaps?"). No page, some seconds: every fourth stack met from its front and from behind, at four speeds and three
// angles, by a light and a heavy car. No stack goes further than half a metre, no car comes out on the other side, and the garage puts all of it back.
// Run: node tools/rx-wall-test.mjs
import { createServer } from 'vite';

globalThis.location = { search: '?city=hameenlinna', href: 'http://localhost/?city=hameenlinna', hostname: 'localhost' };
const vite = await createServer({ configFile: false, root: new URL('..', import.meta.url).pathname, server: { middlewareMode: true, hmr: false, ws: false, watch: null }, appType: 'custom', optimizeDeps: { noDiscovery: true, include: [] }, logLevel: 'error' });
const { rallycrossSide } = await vite.ssrLoadModule('/src/world/hml/rxside.js');
const { createCar, stepCar } = await vite.ssrLoadModule('/src/cars/physics.js');
const { tickTyreWalls, mendTyreWalls } = await vite.ssrLoadModule('/src/cars/tyrewall.js');
const { CARS } = await vite.ssrLoadModule('/src/cars/specs.js');
const DT = 1 / 60, world = { meta: { riverLevel: -10 }, wheelGround: true, waterLevelAt: () => -100, sdfAt: () => 100, sdfGrad: (x, z, o) => o, heightAt: () => 0, floorAt: () => 0, kerbAt: () => 0, surfaceAt: () => 1, solidsNear: (x, z, r, out) => { out.length = 0; return out; } };
rallycrossSide(world);
const W = world.tyreWalls.find((w) => w.name === 'rallycross' && w.hold > 0 && w.MOST === 0.5);
world.tyreWalls = [W]; W.off = false;
let fails = 0, runs = 0;
const ok = (c, what) => { if (!c) { fails++; console.log('  FAIL', what); } };

// whether a way from a to b goes over the line of the wall as it stood; how near a place is to it
const side3 = (ax, az, bx, bz, x, z) => (bx - ax) * (z - az) - (bz - az) * (x - ax);
function over(ax, az, bx, bz) {
  for (let k = 0; k + 1 < W.n; k++) {
    const px = W.rx[k], pz = W.rz[k], qx = W.rx[k + 1], qz = W.rz[k + 1];
    if (side3(ax, az, bx, bz, px, pz) * side3(ax, az, bx, bz, qx, qz) < 0 && side3(px, pz, qx, qz, ax, az) * side3(px, pz, qx, qz, bx, bz) < 0) return true;
  }
  return false;
}
const near = (x, z) => { let d = 1e9; for (let k = 0; k < W.n; k++) d = Math.min(d, Math.hypot(W.rx[k] - x, W.rz[k] - z)); return d; };

function hit(spec, i, side, kmh, angle) {
  mendTyreWalls(world);
  const bx = W.bx[i] * side, bz = W.bz[i] * side, tx = -bz, tz = bx, a = angle * Math.PI / 180, dx = bx * Math.sin(a) + tx * Math.cos(a), dz = bz * Math.sin(a) + tz * Math.cos(a);
  const car = createCar(spec, { x: 0, z: 0, yaw: Math.atan2(dx, -dz), y: 0 });
  car.crashDice = 0.3; car.vx = kmh / 3.6;
  const far = car.halfLen + W.R + 0.4 + (angle < 90 ? car.halfWid / Math.tan(a) : 0);
  car.x = W.rx[i] - dx * far; car.z = W.rz[i] - dz * far;
  // (the wall goes round a nose: no hit from a place that lies in its other leg)
  if (over(car.x, car.z, W.rx[i] - dx * 0.6, W.rz[i] - dz * 0.6) || near(car.x, car.z) < car.halfLen + W.R) return null;
  let most = 0, jolt = 0, crossed = false, v = car.vx, end = 0, ox = car.x, oz = car.z;
  for (let t = 0; t < 2.5; t += DT) {
    stepCar(car, { up: angle < 60 ? 0.4 : 0, down: 0 }, world, DT); tickTyreWalls(world, car, DT);
    for (let k = 0; k < W.n; k++) most = Math.max(most, Math.hypot(W.dx[k], W.dz[k]));
    // (its middle over the wall's own line)
    crossed ||= over(ox, oz, car.x, car.z); ox = car.x; oz = car.z;
    end = Math.hypot(car.vx, car.vy); jolt = Math.max(jolt, (v - end) / DT / 9.81); v = end;
  }
  runs++;
  return { most, jolt, crossed, end: end * 3.6 };
}
for (const id of ['m3', 'enyaq']) for (const side of [1, -1]) for (const angle of [15, 45, 90]) for (const kmh of [25, 50, 80, 120]) {
  let most = 0, jolt = 0, crossed = 0, end = 0, c = 0;
  for (let i = 3; i < W.n - 3; i += 4) { const h = hit(CARS[id], i, side, kmh, angle); if (!h) continue; most = Math.max(most, h.most); jolt = Math.max(jolt, h.jolt); crossed += h.crossed; end += h.end; c++; }
  ok(most <= 0.501, `${id} ${kmh} km/h at ${angle}: a stack went ${most.toFixed(2)} m`);
  ok(!crossed, `${id} ${kmh} km/h at ${angle} ${side > 0 ? 'from the road' : 'from behind'}: ${crossed} of ${c} through the wall`);
  console.log(`${id} ${side > 0 ? 'road  ' : 'behind'} ${String(angle).padStart(2)} deg ${String(kmh).padStart(3)} km/h: moved ${most.toFixed(2)} m, jolt ${jolt.toFixed(0)} g, ends at ${(end / c).toFixed(0)} km/h (${c} hits)`);
}
mendTyreWalls(world);
ok(!W.dx.some((v) => v) && !W.dz.some((v) => v), 'the garage puts it back');
console.log(fails ? `${fails} FAILED` : `all ok (${runs} hits)`);
await vite.close();
process.exit(fails ? 1 : 0);
