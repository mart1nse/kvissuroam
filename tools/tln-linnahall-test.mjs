// Linnahall from Blender (src/world/tln/linnahallblend.js, against ?blender=0, the city of before). On a dev server, a minute:
//   node tools/tln-linnahall-test.mjs [port=5198] [map=file.json]
// - what is drawn on top of the hall is what a car stands on there: every 1.5 m over the whole block, the model's highest face against
//   the ground, roof or slab under a car let down on it;
// - the car drives up the south stairs, over both walkways' flights to the wings by the helipad and back, through the tunnel, up to the walls
//   beside the stairs, on the plain page and on this one, to the same places;
// - a plain page has the hall as it was.
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const port = +arg('port', 5198);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: -5244, z: 2010, yaw: 0 }); return __game.world.loadAround(-5250, 1950, 330); });
  await p.waitForFunction((fin) => { const i = __game.linnahall?.()?.info(); return i && i.built && i.top && (!fin || i.blend.done); }, !q.includes('blender=0'), { timeout: 100000 });
  await p.waitForTimeout(1500);
  return p;
};
const drives = (p, fin) => p.evaluate((fin) => {
  const g = __game, YP = 0.0806, xz = (s, v) => [-5262 + Math.sin(YP) * s + Math.cos(YP) * v, 1890 + Math.cos(YP) * s - Math.sin(YP) * v];
  // from (s, v) towards another such, at most `v` m/s: where the car ends and how far short of it
  const go = (a, c2, secs, v = 7, y = null) => {
    const [x, z] = xz(...a), [tx, tz] = xz(...c2), l = Math.hypot(tx - x, tz - z), c = g.car;
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)), ...(y === null ? {} : { y }) }); g.sim(0.8, {});
    const from = c.y; let high = c.y, on = 0, slow = 0, t = 0;
    for (; t < secs * 60 && on < l; t++) {
      // (a hand on the wheel: towards the line it is to drive)
      const off = ((c.x - x) * (tz - z) - (c.z - z) * (tx - x)) / l, want = Math.atan2(tx - x, -(tz - z)) + Math.max(-0.3, Math.min(0.3, off * 0.15)), d = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw));
      g.sim(1 / 60, { up: c.vx < v ? 0.8 : 0, down: c.vx > v + 1.5 ? 0.4 : 0, left: d < -0.02, right: d > 0.02 });
      high = Math.max(high, c.y); on = ((c.x - x) * (tx - x) + (c.z - z) * (tz - z)) / l;
      if (t > 90 && c.vx < 1 && ++slow > 240) break;
    }
    return { from: +from.toFixed(2), y: +c.y.toFixed(2), high: +high.toFixed(2), left: +(l - on).toFixed(1), slow, secs: +(t / 60).toFixed(1) };
  };
  return {
    southW: go([236, -3], [180, -3], 24, 6), southE: go([236, 17], [150, 17], 24, 6),
    overW: go([90, -8.5], [-140, -10], 70, 6, 10.4), overE: go([90, 25.4], [-140, 27], 70, 6, 10.4),
    backW: go([-140, -10], [90, -8.5], 70, 6, 5.6), backE: go([-140, 27], [90, 25.4], 70, 6, 5.6),
    deck: go([-141, -12], [-141, 30], 12, 6, 5.6), pier: go([-160, -14.6], [-186, -14.6], 12, 6, 5.6),
    tunnelE: go([176.6, 60], [176.6, -40], 24, 9), tunnelW: go([176.6, -40], [176.6, 60], 24, 9),
    hall: go([-10, -9], [-10, -40], 6, 5, 20.7),
    ...(fin ? { ringS: go([61.7, -25], [61.7, -66], 12, 5, 10.5), ringN: go([-58, 40], [-58, 80], 12, 5, 10.4), ringW: go([-58, -40], [-58, -68], 12, 5, 10.4), edge: go([61.7, -40], [50, -40], 6, 4, 10.5), bankSW: go([84, -34.8], [63, -34.8], 14, 5), bankSE: go([84, 52], [63, 52], 14, 5), bankNW: go([-81, -34.8], [-59, -34.8], 14, 5), bankNE: go([-81, 52], [-59, 52], 14, 5),
      courtW: go([46.3, -18], [46.3, -58], 14, 5, 6), courtE: go([46.3, 34.8], [46.3, 74], 14, 5, 6), roof: go([-20, -57], [30, -57], 14, 5, 13.9), low: go([20, -50], [-30, -50], 14, 5, 16.2) } : {}),
  };
}, fin);
// the model's highest face in every 1.5 m against what a car let down there would stand on
const tops = (p) => p.evaluate(() => {
  const YP = 0.0806, C = Math.cos(YP), S = Math.sin(YP), S0 = -120, S1 = 235, V0 = -72, V1 = 92, D = 1.5, W = Math.round((V1 - V0) / D), H = Math.round((S1 - S0) / D), top = new Float32Array(W * H).fill(-99);
  let n = 0;
  __game.scene.traverse((o) => {
    if (!o.isMesh || !/^linnahall (north|hall|south) /.test(o.name)) return;
    n++;
    const P = o.geometry.attributes.position, I = o.geometry.index, q = [];
    o.updateWorldMatrix(true, false);
    const at = (i) => { const v = o.position.clone().fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld), dx = v.x + 5262, dz = v.z - 1890; return [(dx * S + dz * C - S0) / D - 0.5, (dx * C - dz * S - V0) / D - 0.5, v.y]; };
    for (let i = 0, m = I ? I.count : P.count; i < m; i += 3) {
      for (let k = 0; k < 3; k++) q[k] = at(I ? I.getX(i + k) : i + k);
      const [a, b2, c] = q, A = (b2[0] - a[0]) * (c[1] - a[1]) - (b2[1] - a[1]) * (c[0] - a[0]);
      if (Math.abs(A) < 1e-6) continue;
      for (let s = Math.max(0, Math.ceil(Math.min(a[0], b2[0], c[0]))); s <= Math.min(H - 1, Math.max(a[0], b2[0], c[0])); s++) for (let v = Math.max(0, Math.ceil(Math.min(a[1], b2[1], c[1]))); v <= Math.min(W - 1, Math.max(a[1], b2[1], c[1])); v++) {
        const w1 = ((s - a[0]) * (c[1] - a[1]) - (v - a[1]) * (c[0] - a[0])) / A, w2 = ((b2[0] - a[0]) * (v - a[1]) - (b2[1] - a[1]) * (s - a[0])) / A;
        if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue;
        const y = a[2] + w1 * (b2[2] - a[2]) + w2 * (c[2] - a[2]), j = s * W + v;
        if (y > top[j]) top[j] = y;
      }
    }
  });
  const out = [];
  for (let i = 0; i < H; i++) for (let j = 0; j < W; j++) {
    const s = S0 + (i + 0.5) * D, v = V0 + (j + 0.5) * D, x = -5262 + S * s + C * v, z = 1890 + C * s - S * v, met = __game.world.groundAt(x, z, 40, 40);
    // (nothing drawn there: a car is to stand on the ground, not on a roof nobody sees)
    if (top[i * W + j] < -90) { if (met > __game.world.heightAt(x, z) + 0.5 && s > -62 && s < 65 && v > -62 && v < 79) out.push([+s.toFixed(2), +v.toFixed(2), 0, +met.toFixed(2)]); continue; }
    out.push([+s.toFixed(2), +v.toFixed(2), +top[i * W + j].toFixed(2), +met.toFixed(2)]);
  }
  return { n, out };
});
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
say(await q.evaluate(() => !__game.linnahall().info().blend), 'a plain page has the hall as before');
const [t, r, o] = await Promise.all([tops(p), drives(p, true), drives(q, false)]);
if (arg('map', '')) writeFileSync(arg('map', ''), JSON.stringify(t.out));
const air = t.out.filter((c) => !c[2]), key = (s2, v) => `${Math.round(s2 / 1.5)},${Math.round(v / 1.5)}`;
// (a wall's top is a cell wide, and a car stands beside it: what counts is a patch of two by two. The stairwells of the promenade and the
// two flights against the terraces are solid to a car, as they were; the blue barrel over the sea doors is nothing to stand on)
const off = new Set(t.out.filter((c) => c[2] && Math.abs(c[2] - c[3]) > 0.35 && !(c[0] > 160 && c[0] < 175) && !(c[0] > -2 && c[0] < 6 && (c[1] < -60 || c[1] > 77)) && !(c[0] > -69 && c[0] < -61 && c[1] > -5 && c[1] < 22)).map((c) => key(c[0], c[1])));
const patch = t.out.filter((c) => [[0, 0], [1.5, 0], [0, 1.5], [1.5, 1.5]].every(([a, b2]) => off.has(key(c[0] + a, c[1] + b2)))).map((c) => c.join(' '));
say(t.n > 5 && t.out.length > 11000 && patch.length < 12, `drawn and stood on: ${t.out.length} places, ${patch.length} patches of 3 m apart by over 0.35 m${patch.length ? ': ' + patch.slice(0, 14).join(' | ') : ''}`);
say(air.length < 40, `${air.length} places stand on a roof that is not drawn`);
for (const k of Object.keys(o)) {
  const a = r[k], c = o[k], same = Math.abs(a.left - c.left) < 2.5 && Math.abs(a.y - c.y) < 0.4 && Math.abs(a.high - c.high) < 0.5;
  say(same, `${k}: ${JSON.stringify(a)} plain ${JSON.stringify(c)}`);
}
say(r.edge.left > 8 && r.edge.y > 10, `the parapet over the court stops it: ${JSON.stringify(r.edge)}`);
for (const k of ['ringS', 'ringN', 'ringW', 'bankSW', 'bankSE', 'bankNW', 'bankNE', 'courtW', 'courtE', 'roof', 'low']) say(r[k].left < 1 && r[k].y > { ring: 10, bank: 10, cour: 13.4, roof: 13.4, low: 15.8 }[k.slice(0, 4)], `${k}: ${JSON.stringify(r[k])}`);
for (const k of ['southW', 'southE', 'overW', 'overE', 'backW', 'backE', 'deck', 'tunnelE', 'tunnelW']) say(r[k].left < 1, `${k} gets there (${r[k].left} m short)`);
say(!errors.length, `no errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all fine');
process.exit(bad ? 1 : 0);
