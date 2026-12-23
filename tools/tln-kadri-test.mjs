// Kadriorg from Blender (src/world/tln/kadriblend.js, against ?blender=0, the city of before). On a dev server, a minute:
//   node tools/tln-kadri-test.mjs [port=5198]
// - the forecourt's terraces, stairs and walks stand where they are drawn, and the car is lifted onto them;
// - a car drives up the steps from the forecourt and on up the side stairs to the walk; walls, balustrades and houses stop it;
// - a plain page and `&blender=0` have the place as it was.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const C = JSON.parse(readFileSync(new URL('../src/world/tln/kadriplan.json', import.meta.url))).court;
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const open = async (q) => {
  const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
  await p.evaluate(() => { __game.place({ x: -3130, z: 2790, yaw: 0 }); return __game.world.loadAround(-3130, 2790, 200); });
  await p.waitForFunction((from) => { const i = __game.kadripalace?.()?.info(); return i && i.built && (!from || i.blender); }, !q.includes('blender=0'), { timeout: 240000 }).catch(() => {});
  return p;
};
const drives = (p) => p.evaluate(async (C) => {
  const M = await import('/src/world/tln/kadrimesh.js'), g = __game, W = g.world;
  // from (a, b) towards (ta, tb), `secs` at some 5 m/s: where the car ends, in the garden's own frame
  const go = (a, b, ta, tb, secs, gas = 0.6) => {
    const [x, z] = M.L(a, b), [tx, tz] = M.L(ta, tb), l = Math.hypot(tx - x, tz - z);
    g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)) }); g.sim(0.8, {});
    const c = g.car, y0 = c.y;
    let most = 0;
    for (let i = 0; i < secs * 60; i++) { g.sim(1 / 60, { up: c.vx < 5 ? gas : 0 }); most = Math.max(most, Math.abs(c.roll || 0)); if (Math.hypot(c.x - x, c.z - z) > l) break; }
    const [ea, eb] = M.frameOf(c.x, c.z);
    return { a: +ea.toFixed(2), b: +eb.toFixed(2), y: +c.y.toFixed(2), y0: +y0.toFixed(2), roll: +most.toFixed(2), ground: +W.heightAt(c.x, c.z).toFixed(2) };
  };
  const out = {};
  for (const [k, K] of Object.entries(C)) {
    const s = K.sg, m = (K.mid[0] + K.mid[1]) / 2, w = (K.ai + K.ao) / 2;
    out[k] = {
      steps: go(-31, s * m, K.ai, s * m, 5), stairIn: go(w, s * (K.si[1] + 4), w, s * (K.si[0] - 1.5), 5, 0.9), stairOut: go(w, s * (K.so[0] - 4), w, s * (K.so[1] + 1.5), 5, 0.9),
      outer: go(-31, s * (K.mid[0] - 3), K.ai, s * (K.mid[0] - 3), 5), rail: go(K.ai + 9, s * (K.b0 + 6), K.ai - 4, s * (K.b0 + 6), 5),
      gate: go(-31, s * 62, -10, s * 62, 6),
    };
  }
  out.palace = go(-31, 8, 0, 8, 6);
  out.landing = go(14, 0, 1, 0, 5);
  return out;
}, C);
const drawn = (p) => p.evaluate(async (C) => {
  const M = await import('/src/world/tln/kadrimesh.js'), W = __game.world;
  // every upward triangle of the forecourt's models near a way a car takes: how far its middle is from the ground there
  const off = [];
  let n = 0;
  __game.scene.traverse((m) => {
    if (!m.isMesh || m.isInstancedMesh || !/^kadriorg court[ns] /.test(m.name)) return;
    const P = m.geometry.attributes.position, I = m.geometry.index, v = (k) => m.localToWorld(new (m.position.constructor)(P.getX(k), P.getY(k), P.getZ(k)));
    for (let t = 0; t < I.count; t += 3) {
      const [a, b, c] = [v(I.getX(t)), v(I.getX(t + 1)), v(I.getX(t + 2))], ar = (b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x);
      if (-ar < 0.3) continue;
      const x = (a.x + b.x + c.x) / 3, z = (a.z + b.z + c.z) / 3, y = (a.y + b.y + c.y) / 3, [fa, fb] = M.frameOf(x, z), K = fb < 0 ? C.n : C.s, r = Math.abs(fb);
      if (fa < K.ao + 0.5 || fa > K.ai - 0.5 || r > K.so[1] || r < K.si[0]) continue;
      n++;
      const e = y - W.heightAt(x, z);
      if (Math.abs(e) > 0.12) off.push([+fa.toFixed(1), +fb.toFixed(1), +e.toFixed(2)]);
    }
  });
  return { n, off };
}, C);
const [p, q] = await Promise.all([open(''), open('&blender=0')]);
say(await p.evaluate(() => __game.kadripalace().info().blender === true), 'the flagged page has the place from Blender');
say(await q.evaluate(() => !__game.kadripalace().info().blender), 'a plain page has the one before');
const [r, d] = [await drives(p), await drawn(p)];
for (const [k, K] of Object.entries(C)) {
  const o = r[k], side = k === 'n' ? 'north' : 'south';
  say(o.steps.a > K.ao && Math.abs(o.steps.y - K.floor) < 0.15, `${side}: up the steps onto the terrace ${JSON.stringify(o.steps)}`);
  say(o.stairIn.y > K.up - 0.2 && o.stairOut.y > K.up - 0.2, `${side}: up both side stairs to the walk ${JSON.stringify([o.stairIn, o.stairOut])}`);
  say(o.outer.a < K.ao && o.rail.a > K.ai && o.gate.a < -20, `${side}: the outer wall, the balustrade and the gatehouse stop it ${JSON.stringify([o.outer, o.rail, o.gate])}`);
}
say(r.palace.a < -8 && r.landing.a > 0, `the palace's front stops it, and it drives up to the garden door ${JSON.stringify([r.palace, r.landing])}`);
say(d.n > 20 && d.off.length <= d.n * 0.03, `what is drawn is what it stands on: ${d.off.length} of ${d.n} off ${JSON.stringify(d.off.slice(0, 6))}`);
say(!errors.length, `no errors ${errors.slice(0, 2)}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all well');
process.exit(bad ? 1 : 0);
