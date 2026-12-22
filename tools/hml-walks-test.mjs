// Hämeenlinna's kerbs and raised walks (src/world/hml/walks.js, tools/fin/walks.py; 22 Dec 2026, Martin: "city kerbs also
// should actually impact car so that it drives actually over them"). On a dev server (`npx vite --port 5198`), a minute:
//   node tools/hml-walks-test.mjs [port=5198]
// - the ground is raised by the kerb's height behind the kerb, not on the carriageway, and is down at a zebra;
// - what is drawn is the ground the wheels stand on, in the squares round the car;
// - a car driven slowly over kerbs of several streets comes up on the walk, and down again; it is not stopped or thrown;
// - the walks of the squares left behind go, `?walks=0` has none.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const zebras = JSON.parse(readFileSync(new URL('./fin/marks.json', import.meta.url))).filter((m) => m[2] === 'z').map((m) => [m[0], m[1]]);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
const errors = [];
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
p.on('pageerror', (e) => errors.push(e.message));
const open = async (q) => {
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&fin=1&city=hameenlinna&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
};
await open('');
const r = await p.evaluate(async (zebras) => {
  const W = __game.world, g = __game, wait = (ms) => new Promise((f) => setTimeout(f, ms));
  const raw = (x, z) => W.heightAt(x, z) - W.kerbAt(x, z), out = { cars: [] };
  // where a street's middle has a walk to its side: the first rise on the way out from it
  const kerb = (x, z, dx, dz) => { for (let r = 1.5; r < 9; r += 0.02) if (W.kerbAt(x + dx * r, z + dz * r) > 0.05) return r; return 0; };
  const places = [];
  for (const [cx, cz] of [[1749, 917], [2440, 915], [2165, 735]]) {
    await W.loadAround(cx, cz, 300);
    let n = 0;
    for (const q of W.vectors.roads) {
      if (q.type !== 'Tänav' || q.e || n >= 4) continue;
      for (let i = 1; i < q.pts.length && n < 4; i++) {
        const [ax, az] = q.pts[i - 1], [bx, bz] = q.pts[i], l = Math.hypot(bx - ax, bz - az), mx = (ax + bx) / 2, mz = (az + bz) / 2;
        if (l < 25 || Math.hypot(mx - cx, mz - cz) > 200) continue;
        const nx = -(bz - az) / l, nz = (bx - ax) / l;
        for (const s of [1, -1]) {
          const r = kerb(mx, mz, nx * s, nz * s);
          if (!r || W.kerbAt(mx + nx * s * (r + 1), mz + nz * s * (r + 1)) < 0.11) continue;
          places.push({ x: mx, z: mz, dx: nx * s, dz: nz * s, r, at: W.kerbAt(mx + nx * s * (r + 1), mz + nz * s * (r + 1)), road: Math.max(W.kerbAt(mx, mz), W.kerbAt(mx + nx * s * (r - 0.1), mz + nz * s * (r - 0.1))) });
          n++; break;
        }
      }
    }
  }
  out.places = places.map((q) => [+q.r.toFixed(2), +q.at.toFixed(3), +q.road.toFixed(3)]);
  // the zebras: how high the way across them stands, at the most, on both sides
  out.zebra = [];
  for (const [x, z] of zebras) {
    if (Math.hypot(x - 2440, z - 915) > 260) continue;
    let best = null, bd = 1e9;
    for (const q of W.vectors.roads) for (let i = 1; i < q.pts.length; i++) {
      if (q.type === 'Kergliiklustee' || q.type === 'Rada') continue;
      const [ax, az] = q.pts[i - 1], [bx, bz] = q.pts[i], ex = bx - ax, ez = bz - az, l2 = ex * ex + ez * ez || 1, u = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l2)), d = Math.hypot(ax + ex * u - x, az + ez * u - z);
      if (d < bd) { bd = d; const l = Math.sqrt(l2); best = [ax + ex * u, az + ez * u, -ez / l, ex / l]; }
    }
    if (bd > 4) continue;
    for (const s of [1, -1]) { let h = 0; for (let r = 2; r < 7; r += 0.1) h = Math.max(h, W.kerbAt(best[0] + best[2] * s * r, best[1] + best[3] * s * r)); out.zebra.push(+h.toFixed(3)); if (h > 0.03) (out.high ||= []).push([Math.round(x), Math.round(z), s, +h.toFixed(2)]); }
  }
  // a car over each kerb, from the street's middle, 4 m/s, some 60 degrees to it
  for (const q of places) {
    await W.loadAround(q.x, q.z, 150);
    const a = Math.atan2(q.dx, -q.dz) + 0.5;
    g.place({ x: q.x, z: q.z, yaw: a }); g.sim(0.8, {});
    const c = g.car; let most = 0, top = 0, slow = 99, tilt = 0;
    for (let i = 0; i < 200; i++) {
      g.sim(1 / 60, { up: c.vx < 4 ? 0.5 : 0 });
      const lift = c.y - raw(c.x, c.z); most = Math.max(most, lift); if (W.kerbAt(c.x, c.z) > 0.1) { top = Math.max(top, lift); slow = Math.min(slow, c.vx); }
      tilt = Math.max(tilt, Math.abs(c.roll || 0), Math.abs(c.pitch || 0));
      if (Math.hypot(c.x - q.x, c.z - q.z) > q.r + 2.2) break;
    }
    out.cars.push([+top.toFixed(3), +most.toFixed(3), slow === 99 ? null : +slow.toFixed(1), +tilt.toFixed(2)]);
  }
  // what is drawn against what the wheels stand on
  g.place({ x: 1749, z: 917, yaw: 0 });
  await wait(9000);
  out.info = g.hmlKerbs();
  let off = 0, far = 0, n = 0;
  g.scene.traverse((o) => {
    if (o.name !== 'hml walk') return;
    const A = o.geometry.attributes.position.array;
    for (let v = 0; v < A.length / 3; v += 14) { const x = A[(v + 7) * 3], y = A[(v + 7) * 3 + 1], z = A[(v + 7) * 3 + 2], d = Math.abs(y - W.heightAt(x, z)); n++; far = Math.max(far, d); if (d > 0.04) off++; if (d > 0.1 && (out.worst ||= []).length < 6) out.worst.push([Math.round(x), Math.round(z), +(y - W.heightAt(x, z)).toFixed(2)]); }
  });
  out.drawn = [n, off, +far.toFixed(3)];
  g.place({ x: -2700, z: 2440, yaw: 0 });
  await wait(5000);
  out.left = g.hmlKerbs();
  return out;
}, zebras);
say(r.places.length >= 8 && r.places.every((q) => q[1] > 0.11 && q[1] < 0.13 && q[2] === 0), `${r.places.length} kerbs: the walk 12 cm up a metre behind each, the street beside it at 0`);
say(r.zebra.length > 4 && r.zebra.filter((h) => h <= 0.03).length >= r.zebra.length * 0.8, `${r.zebra.length} ends of zebras: ${r.zebra.filter((h) => h <= 0.03).length} let a wheel over at 3 cm or less ${JSON.stringify((r.high || []).slice(0, 5))}`);
const up = r.cars.filter((q) => q[0] > 0.055);         // (its middle, two wheels of the four up)
say(up.length >= r.cars.length - 1, `a car at 4 m/s comes up on ${up.length} of ${r.cars.length} walks (${r.cars.map((q) => q[0]).join(' ')} m)`);
say(r.cars.every((q) => q[1] < 0.35 && q[3] < 0.2), `and is not thrown: ${Math.max(...r.cars.map((q) => q[1]))} m up at most, ${Math.max(...r.cars.map((q) => q[3]))} rad of lean`);
say(r.cars.every((q) => q[2] === null || q[2] > 1), `nor stopped: ${Math.min(...r.cars.filter((q) => q[2] !== null).map((q) => q[2]))} m/s at the slowest`);
say(r.info.tris > 1000, `drawn round the car: ${r.info.squares} squares, ${r.info.tris} triangles`);
say(r.drawn[0] > 100 && r.drawn[1] < r.drawn[0] * 0.03, `what is drawn lies on what the wheels stand on: ${r.drawn[1]} of ${r.drawn[0]} sections over 4 cm off (${r.drawn[2]} m at most) ${JSON.stringify(r.worst || [])}`);
say(r.left.squares < r.info.squares, `left behind, they go: ${r.left.squares} squares at the town's edge`);
await open('&walks=0');
say(await p.evaluate(async () => { await __game.world.loadAround(1749, 917, 200); return __game.world.kerbAt(1750, 922) === 0 && !__game.hmlKerbs()?.points; }), '?walks=0 has none');
say(!errors.length, `page errors: ${errors.slice(0, 3).join(' | ') || 'none'}`);
await b.close();
process.exit(bad ? 1 : 0);
