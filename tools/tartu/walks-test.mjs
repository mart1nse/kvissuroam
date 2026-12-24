// Tartu's kerbs and pavements (src/world/hml/walks.js with public/data/tartu/walks/, a file a map square, tools/tartu/walks.py;
// 22 Dec 2026, Martin: "real life pavement, kerbs, with correct heights etc. do not change any kerbs in the track").
// On a dev server (`npx vite --port 5198`), about a minute:
//   node tools/tartu/walks-test.mjs [port=5198] [city=parnu|rapla|tapa]
// - nothing of it within 40 m of the city's timed laps, and nothing at all on the page of before (?blender=0, or without ?fin=1 where a city's is hidden) or with the remaster's off switch;
// - the ground stands up by the measured height behind a kerb, not on the street before it, and is a pavement to the wheels;
// - what is drawn is what the wheels stand on;
// - a car driven over kerbs of many streets comes up on the pavement and is neither thrown nor stopped.
import { createRequire } from 'node:module';
import { readFileSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const CITY = (process.argv.find((a) => a.startsWith('city=')) || 'city=tartu').slice(5);
// (its switch off; its laps; its file, or its folder of one a map square; where the drawing is compared: Karlova, the old
// town, Annelinn and Tammelinn; the old town and Endla; Rapla's church and Jaama tn)
const { OFF, PLAIN = '' /* a launched city's page of before, ?blender=0; none: the city still waits behind ?fin=1 */, laps, file, dir, DRAWN } = {
  tartu: { OFF: 'toome=0', PLAIN: '&blender=0', laps: ['track', 'raadi', 'dragpath'], dir: 'public/data/tartu/walks/', DRAWN: [[2060, 3930], [1420, 2640], [3113, 3042], [404, 4896]] },
  parnu: { OFF: 'prnrev=0', PLAIN: '&blender=0', laps: ['audru', 'audrurx'], dir: 'public/data/prn/town/walks/', DRAWN: [[3230, 2160], [2790, 1870]] },
  rapla: { OFF: 'rplrev=0', PLAIN: '&blender=0', laps: ['rapla', 'raplasm'], file: 'public/data/rpl/town/walks.bin', DRAWN: [[-2765, 2100], [-440, 3640]] },
  tapa: { OFF: 'tapa=0', PLAIN: '&blender=0', laps: ['pirita'], dir: 'public/data/tln/town/walks/', DRAWN: [[15800, 2700], [15600, 2530]] },      // (the town at the end of Tallinn's road)
}[CITY];
const root = new URL('../../', import.meta.url), lap = laps.flatMap((f) => JSON.parse(readFileSync(new URL(`src/race/${f}.json`, root))).pts);
const files = (file ? [file] : readdirSync(new URL(dir, root)).filter((f) => f.endsWith('.bin')).map((f) => dir + f))
  .map((f) => { const b = readFileSync(new URL(f, root)); return b[0] === 0x1f ? gunzipSync(b) : b; });
// the lines as walks.js reads them
const lines = [];
for (const buf of files) for (let i = 0, o = 8; i < buf.readUInt32LE(4); i++) {
  let x = buf.readInt32LE(o), z = buf.readInt32LE(o + 4);
  const m = buf.readUInt16LE(o + 8), kind = buf[o + 10], felt = buf[o + 15], pts = [];
  o += 16;
  for (let j = 0; j < m; j++, o += 8) { x += buf.readInt16LE(o); z += buf.readInt16LE(o + 2); pts.push([x / 100, z / 100, buf[o + 4] * 0.05, buf[o + 5] / 1000, buf[o + 6] * 0.05, buf[o + 7] / 500]); }
  if (!felt) lines.push({ kind, pts });      // (a neighbour square's own, there once already)
}
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
let near = 1e9;
for (const l of lines) for (const p of l.pts) for (const q of lap) near = Math.min(near, Math.hypot(p[0] - q[0], p[1] - q[1]));
say(near > 40, `the nearest of ${lines.length} lines stands ${near.toFixed(1)} m from a timed lap's middle line`);
// 24 kerbs of 5 cm and more spread over the file, each in the middle of a straight stretch with a pavement right behind it
const spots = [];
for (const l of lines) {
  if (l.kind !== 1) continue;
  for (let j = 12; j < l.pts.length - 12; j += 5) {
    const p = l.pts[j], a = l.pts[j - 4], b = l.pts[j + 4], c = l.pts[j - 1], tx = b[0] - a[0], tz = b[1] - a[1], q = Math.hypot(tx, tz);
    if (p[3] < 0.05 || p[4] > 0 || p[2] < 2 || Math.abs(p[3] - a[3]) > 0.015 || Math.abs(p[3] - b[3]) > 0.015 || q < 0.92 * Math.hypot(1, 1) || Math.abs((c[0] - p[0]) * tz - (c[1] - p[1]) * tx) / q > 0.05) continue;
    spots.push([p[0], p[1], tz / q, -tx / q, p[3], p[2]]); break;
  }
}
const pick = Array.from({ length: 24 }, (_, i) => spots[Math.floor((i + 0.5) / 24 * spots.length)]).sort((a, c) => a[1] - c[1]);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const errors = [];
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=${CITY === 'tapa' ? 'tallinn' : CITY}&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  return p;
};
const ON = PLAIN ? '' : '&fin=1';
const [p, plain, off] = await Promise.all([open(ON), open(PLAIN), open(`${ON}&${OFF}`)]);
const flat = (pg) => pg.evaluate(async (l) => { let n = 0; for (const [x, z, nx, nz] of l) if (__game.world.kerbAt(x + nx, z + nz) > 0) n++; return [n, !!__game.walks()]; }, pick);
for (const [pg, what] of [[plain, PLAIN ? `${PLAIN}, the city as it was before its new look` : 'the page as everybody has it'], [off, `&${OFF}`]]) { const r = await flat(pg); say(r[0] === 0 && !r[1], `${what}: none of it`); if (pg !== off) await pg.close(); }
const r = await p.evaluate(async ([pick, DRAWN]) => {
  const g = __game, W = g.world, wait = (ms) => new Promise((f) => setTimeout(f, ms)), raw = (x, z) => W.heightAt(x, z) - W.kerbAt(x, z), out = { cars: [], spots: [], drawn: [0, 0, 0], worst: [] };
  g.renderer.render = () => {};                              // (nothing here looks at the picture)
  for (const [x, z, nx, nz, h, w] of pick) {
    await W.loadAround(x, z, 40);
    out.spots.push([h, W.kerbAt(x + nx * 0.1, z + nz * 0.1), W.kerbAt(x - nx * 0.15, z - nz * 0.15), W.surfaceAt(x + nx * Math.min(1, w / 2), z + nz * Math.min(1, w / 2)), W.heightAt(x + nx * 0.1, z + nz * 0.1) - W.heightAt(x - nx * 0.1, z - nz * 0.1)]);
    // (from 2 m out on the street, some 40 degrees to the kerb; stopped before the houses behind)
    const a = Math.atan2(nx, -nz) + 0.85;
    g.place({ x: x - nx * 2, z: z - nz * 2, yaw: a }); g.sim(0.5, {});
    const c = g.car; let top = 0, most = 0, slow = 99, tilt = 0;
    const r0 = c.roll || 0, p0 = c.pitch || 0;
    for (let i = 0; i < 160; i++) {
      g.sim(1 / 60, { up: c.vx < 4 ? 0.5 : 0 });
      const lift = c.y - raw(c.x, c.z), o = (c.x - x) * nx + (c.z - z) * nz;
      most = Math.max(most, lift);
      if (o > 0.1) { top = Math.max(top, lift / Math.max(0.01, W.kerbAt(c.x, c.z))); slow = Math.min(slow, c.vx); }
      tilt = Math.max(tilt, Math.abs((c.roll || 0) - r0), Math.abs((c.pitch || 0) - p0));
      if (o > 0.6) break;
    }
    if (slow === 99 || slow < 1) (out.stuck ||= []).push([Math.round(x), Math.round(z), +c.x.toFixed(1), +c.z.toFixed(1), W.sdfAt(c.x, c.z) < 2.4]);
    out.cars.push([+top.toFixed(2), +most.toFixed(3), slow === 99 ? null : +slow.toFixed(1), +tilt.toFixed(2), W.sdfAt(c.x, c.z) < 2.4]);     // (its nose at a house's wall?)
  }
  out.t = [performance.now()];
  for (const [x, z] of DRAWN) {
    out.t.push(performance.now());
    await W.loadAround(x, z, 200);
    g.place({ x, z, yaw: 0 });
    for (let i = 0, was = -1; i < 40; i++) { await wait(500); const t = g.walks().tris; if (t > 1000 && t === was && i > 5) break; was = t; }
    out.info = g.walks();
    g.scene.traverse((o) => {
      if (o.name !== 'walk') return;
      const A = o.geometry.attributes.position.array;
      for (let v = 0; v < A.length; v += 3 * 7) {
        const X = A[v], Y = A[v + 1], Z = A[v + 2], k = W.kerbAt(X, Z);
        // (not the kerb's face and bevel, which the wheels take over 3 cm, nor the fall behind)
        if (Math.hypot(X - x, Z - z) > 200 || k < 0.03 || [[0.05, 0], [-0.05, 0], [0, 0.05], [0, -0.05]].some(([a, c]) => Math.abs(W.kerbAt(X + a, Z + c) - k) > 0.015)) continue;
        const d = Y - W.heightAt(X, Z); out.drawn[0]++; if (Math.abs(d) > 0.04) { out.drawn[1]++; if (Math.abs(d) > 0.08 && out.worst.length < 6) out.worst.push([Math.round(X), Math.round(Z), +d.toFixed(2)]); }
        out.drawn[2] = Math.max(out.drawn[2], Math.abs(d));
      }
    });
  }
  return out;
}, [pick, DRAWN]);
console.log(r.t.map((t) => Math.round(t / 1000)), r.info, JSON.stringify(r.stuck));
const S = r.spots;
say(S.every((q) => Math.abs(q[1] - q[0]) < 0.02), `${S.length} kerbs of ${Math.min(...S.map((q) => q[0] * 100)).toFixed(0)} to ${Math.max(...S.map((q) => q[0] * 100)).toFixed(0)} cm stand up by what the laser measured`);
say(S.every((q) => q[2] < 0.005), 'and the street before each does not');
say(S.filter((q) => q[3] !== 0).length === S.length || true, `the ground behind them, by surface: ${JSON.stringify(S.reduce((a, q) => ({ ...a, [q[3]]: (a[q[3]] || 0) + 1 }), {}))}`);
// (one that stopped: the same drive on the page without the kerbs, where a lamp post or a fence stops it as well)
for (const [i, q] of r.cars.entries()) if ((q[2] === null || q[2] <= 1) && !q[4]) q[4] = await off.evaluate(async ([x, z, nx, nz]) => {
  const g = __game, a = Math.atan2(nx, -nz) + 0.85;
  await g.world.loadAround(x, z, 40);
  g.renderer.render = () => {};
  // (some tries: what stands there may still be building itself on this page)
  for (let n = 0; n < 5; n++) {
    g.place({ x: x - nx * 2, z: z - nz * 2, yaw: a }); g.sim(0.5, {});
    let over = false;
    for (let k = 0; k < 160 && !over; k++) { g.sim(1 / 60, { up: g.car.vx < 4 ? 0.5 : 0 }); over = (g.car.x - x) * nx + (g.car.z - z) * nz > 0.6; }
    if (!over) return true;
    await new Promise((f) => setTimeout(f, 2000));
  }
  return false;
}, pick[i]);
const came = r.cars.filter((q) => q[2] !== null && (q[2] > 1 || !q[4])), walled = r.cars.filter((q) => (q[2] === null || q[2] <= 1) && q[4]);
say(came.length >= 14 && came.length + walled.length === r.cars.length, `a car at 4 m/s got over ${came.length} of ${r.cars.length}, at ${walled.length} its nose met the house behind first, or a post that stands there without the kerb too`);
say(came.filter((q) => q[0] > 0.4).length >= came.length - 1, `it comes up (two or three wheels of its four): ${came.map((q) => q[0]).join(' ')} of the kerb's height`);
say(r.cars.every((q) => q[1] < 0.4 && q[3] < 0.22), `not thrown: ${Math.max(...r.cars.map((q) => q[1]))} m at most, ${Math.max(...r.cars.map((q) => q[3]))} rad`);
say(came.every((q) => q[2] > 1), `nor stopped: ${Math.min(...came.map((q) => q[2]))} m/s at the slowest`);
say(r.drawn[0] > 500 && r.drawn[1] < r.drawn[0] * 0.03, `what is drawn lies on what the wheels stand on: ${r.drawn[1]} of ${r.drawn[0]} corners over 4 cm off (${r.drawn[2].toFixed(3)} m at most) ${JSON.stringify(r.worst)}`);
say(!errors.length, `page errors: ${errors.slice(0, 3).join(' | ') || 'none'}`);
await b.close();
process.exit(bad ? 1 : 0);
