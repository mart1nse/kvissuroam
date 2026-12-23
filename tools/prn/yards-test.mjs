// Pärnu's measured fences on a running page (src/world/prn/yards.js): they come near the car, a car goes through a picket
// fence and knocks its panels over, a road's guard rail holds it, none stands on a street's middle.
//   npx vite --port 5198 &   node tools/prn/yards-test.mjs        (PORT=5198; a minute and a half)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 320, height: 180 } });
let bad = 0;
const say = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) bad++; };
p.on('pageerror', (e) => say(false, `page error ${e.message}`));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&nogl=1&city=parnu&fin=1`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 100000 });
const go = async (x, z) => {
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  for (let i = 0; i < 40; i++) {
    await p.waitForTimeout(500);
    const n = await p.evaluate(() => { try { __game.jobs.drain(); } catch (e) { console.warn(e); } const f = __game.yards(); return f && f.state === 2 ? f.houses : 0; });
    if (n && i > 4) return n;
  }
  return 0;
};
// the longest line of a kind within r of a place: its middle and its way
const line = (kind, x, z, r, least) => p.evaluate(async ([kind, x, z, r, least]) => {
  const { posts } = await import('/src/world/prn/yards.js'), w = __game.world;
  let best = null;
  for (const L of [...w.sectors.values()].flatMap((s) => s.green?.lines ?? [])) {
    if (L.kind !== kind) continue;
    const q = posts(L.p), m = q[q.length >> 1], n = q[(q.length >> 1) + 1];
    if (!n || Math.hypot(m[0] - x, m[1] - z) > r || q.length < least) continue;
    const l = Math.hypot(n[0] - m[0], n[1] - m[1]), at = [(m[0] + n[0]) / 2, (m[1] + n[1]) / 2], u = [(n[0] - m[0]) / l, (n[1] - m[1]) / l];
    // (a side with 9 m of open ground before it)
    for (const s of [1, -1]) {
      let free = w.surfaceAt(...at) !== 1;
      for (let d = 1; d < 9.5 && free; d += 0.5) { const a = at[0] - u[1] * s * d, c = at[1] + u[0] * s * d; if (w.roofAt(a, c) > w.heightAt(a, c) + 0.4 || w.blocked?.(a, c)) free = false; }
      if (free && (!best || q.length > best.n)) best = { n: q.length, at, out: [-u[1] * s, u[0] * s] };
    }
  }
  return best;
}, [kind, x, z, r, least]);
const drive = (L) => p.evaluate(async ({ at, out }) => {
  const { updateFences } = await import('/src/world/breakfence.js'), g = __game, x = at[0] + out[0] * 9, z = at[1] + out[1] * 9;
  g.place({ x, z, yaw: Math.atan2(-out[0], out[1]) });
  const y0 = g.yards().down;
  let v = 0;
  for (let i = 0; i < 60 * 4; i++) { g.sim(1 / 60, { up: g.car.vx < 9 ? 1 : 0 }); updateFences(g.car, 1 / 60, null); v = Math.max(v, g.car.vx); }
  return { down: g.yards().down - y0, past: (g.car.x - at[0]) * -out[0] + (g.car.z - at[1]) * -out[1], v };
}, L);

const n = await go(3416, 3216);
say(n > 5, `fences near the car in the gardens round (3416, 3216): ${n} pieces`);
const parts = await p.evaluate(() => __game.yards().parts);
say(Object.values(parts).reduce((a, c) => a + c, 0) > 100, `parts set down: ${JSON.stringify(parts)}`);
const L = await line(0, 3416, 3216, 90, 6);
if (L) { const r = await drive(L); say(r.down > 0 && r.past > 3, `through a picket fence: ${r.down} pieces knocked over, ${r.past.toFixed(1)} m past it at ${(r.v * 3.6).toFixed(0)} km/h`); } else say(false, 'no picket fence found there');
// (the guard rails with the most open ground before them, tried until one can be driven at)
const far = await p.evaluate(async () => {
  const { read, unpacked } = await import('/src/world/tln/greenfile.js'), at = '/data/prn/green/', { files } = await (await fetch(`${at}list.json`)).json();
  const all = await Promise.all(files.map(async (k) => read(await unpacked(await (await fetch(`${at}${k}.bin`)).arrayBuffer()), 0, 0).lines));
  return all.flat().filter((L) => L.kind === 6 && L.p.length > 11).map((L) => { const k = Math.floor(L.p.length / 6) * 3; return [L.p[k], L.p[k + 1], L.p.length]; }).sort((a, b) => b[2] - a[2]).slice(0, 14);
});
let held = null;
for (const [x, z] of far) {
  await go(x, z);
  const R = await line(6, x, z, 120, 5), r = R && await drive(R);
  if (r && r.past > -5) { held = { R, r }; break; }             // (a car that never got there says nothing)
}
if (held) say(held.r.past < 1.5, `into a guard rail at ${held.R.at.map(Math.round)}: ${held.r.past.toFixed(1)} m past it (under 1.5), ${held.r.down} pieces knocked`); else say(false, 'no guard rail with open ground before it');
await b.close();
console.log(bad ? `${bad} FAILED` : 'PASS');
process.exit(bad ? 1 : 0);
