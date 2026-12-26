// Tallinn's real pavements and kerbs (src/world/tln/pave.js, tools/tln/pave.py; none with ?blender=0). On a dev server, two minutes:
//   node tools/tln-pave-test.mjs [port=5198]
// - the ground is up by the kerb's height behind a kerb, level on the carriageway and where the kerb is let down;
// - what is drawn is the ground the wheels stand on;
// - on a phone, whose ground is drawn in larger triangles, none of the paving lies under them;
// - a car driven slowly over the kerbs of several streets comes up on the pavement; it is not stopped or thrown;
// - the pavements left behind go, and `&pave=0` and a plain page have none.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
const errors = [];
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
p.on('pageerror', (e) => errors.push(e.message));
const open = async (q) => {
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
};
const settle = (n) => p.waitForFunction((n) => { const i = __game.pave().info(); return i.built >= n && i.built === i.tiles && !i.easing; }, n, { timeout: 120000 });
await open('&cover=0');                                  // (the ground between the streets as the plain page has it: a car rolls further on what the city's map knows as tarmac)
await p.evaluate(() => __game.place({ x: -5560, z: 2792, yaw: Math.PI / 2 }));
await settle(6);
{ // the shape worker's pieces against the page's own, list by list (src/world/tln/pavetile.js), every tile of the square
  const r = await p.evaluate(async () => {
    const T = await import('/src/world/tln/pavetile.js'), S = await import('/src/world/shapework.js'), { ShapeUtils } = await import('/node_modules/three/src/extras/ShapeUtils.js');
    const W = __game.world, c = __game.car, sx = Math.floor((c.x - T.G0) / T.S), sz = Math.floor((c.z - T.G0) / T.S), sq = W.paveOf(sx, sz), out = { used: S.shapeWork.done, on: S.shapeWork.on, tiles: 0, own: 0, off: 0, ms: 0, page: 0 };
    for (const rec of sq.tiles) {
      const x0 = T.G0 + sx * T.S + rec.tx * T.TILE, z0 = T.G0 + sz * T.S + rec.tz * T.TILE, H = W.groundOf(x0, z0, T.TILE);
      if (!H) { out.own++; continue; }
      const raw = (x, z) => { const a = Math.min(x0 + T.TILE - 0.001, Math.max(x0, x)), b = Math.min(z0 + T.TILE - 0.001, Math.max(z0, z)); return W.heightAt(a, b) - W.kerbAt(a, b); };
      let t = performance.now();
      const it = T.tileSteps(T.readTile(sq.view, rec.at), x0, z0, raw, ShapeUtils.triangulateShape, () => false);
      let d; do d = it.next(); while (!d.done);
      out.page += performance.now() - t;
      t = S.shapeWork.ms;
      const a = S.askShape({ kind: 'pave', bytes: sq.view.buffer.slice(rec.at, rec.end), H: H.H, hs: H.hs, hoff: H.hoff, ox: x0, oz: z0 });
      while (a.got === undefined) await new Promise((ok) => setTimeout(ok, 5));
      out.ms += S.shapeWork.ms - t; out.tiles++;
      const cmp = (A, B) => { for (const k in A) { const u = A[k], v = B[k]; if (typeof u === 'object') { if (u.length !== undefined) { if (u.length !== v.length || u.constructor !== v.constructor) out.off = Infinity; else for (let i = 0; i < u.length; i++) out.off = Math.max(out.off, Math.abs(u[i] - v[i])); } else cmp(u, v); } } };
      if (a.got) cmp(d.value, a.got); else out.off = Infinity;
    }
    return out;
  });
  say(r.on && r.used >= 6 && r.tiles > 6 && r.off < 1e-4, `the pieces come from the browser's other core (${r.used} so far) and are the page's own to ${r.off.toExponential(1)}: ${r.tiles} tiles, ${Math.round(r.ms)} ms there, ${Math.round(r.page)} on the page (${r.own} the page makes itself)`);
}
{ // a phone draws the ground from every second of its points (terrainStride 2): its paving lies on those larger triangles, nowhere under them
  const r = await p.evaluate(async () => {
    const T = await import('/src/world/tln/pavetile.js'), { ShapeUtils } = await import('/node_modules/three/src/extras/ShapeUtils.js');
    const W = __game.world, c = __game.car, sx = Math.floor((c.x - T.G0) / T.S), sz = Math.floor((c.z - T.G0) / T.S), sq = W.paveOf(sx, sz), out = { m2: 0, under: [0, 0] };
    for (const rec of sq.tiles) {
      const ox = T.G0 + sx * T.S + rec.tx * T.TILE, oz = T.G0 + sz * T.S + rec.tz * T.TILE, H = W.groundOf(ox, oz, T.TILE);
      if (!H) continue;
      const y = (i, j) => H.H[j * (T.G + 1) + i] * H.hs + H.hoff;
      const drawn = (x, z) => {
        const u = Math.min(39.9999, Math.max(0, x / 4)), v = Math.min(39.9999, Math.max(0, z / 4)), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j;
        const A = y(i * 2, j * 2), B = y(i * 2 + 2, j * 2), C = y(i * 2, j * 2 + 2), D = y(i * 2 + 2, j * 2 + 2);
        return a + b <= 1 ? A + (B - A) * a + (C - A) * b : D + (C - D) * (1 - a) + (B - D) * (1 - b);
      };
      for (const stride of [1, 2]) {
        const { pos: P, index: I, feel } = T.wholeTile({ bytes: sq.view.buffer.slice(rec.at, rec.end), H: H.H, hs: H.hs, hoff: H.hoff, ox, oz, stride }, ShapeUtils.triangulateShape);
        for (let t = 0; t < feel.tv.length; t += 3) {
          const a = I[t] * 3, b = I[t + 1] * 3, d = I[t + 2] * 3, m2 = Math.abs((P[b] - P[a]) * (P[d + 2] - P[a + 2]) - (P[b + 2] - P[a + 2]) * (P[d] - P[a])) / 2;
          if (stride === 2) out.m2 += m2;
          if (drawn((P[a] + P[b] + P[d]) / 3, (P[a + 2] + P[b + 2] + P[d + 2]) / 3) > (P[a + 1] + P[b + 1] + P[d + 1]) / 3) out.under[stride - 1] += m2;
        }
      }
    }
    return out;
  });
  say(r.m2 > 5000 && r.under[0] > 0.02 * r.m2 && r.under[1] < 0.001 * r.m2, `on a phone's coarser ground ${Math.round(r.under[1])} of ${Math.round(r.m2)} m2 of paving lie under it (${Math.round(r.under[0])} laid as on a computer's)`);
}
// Each kerb driven at from 2.6 to 5 m before it, for four seconds or until the whole car is up. Driven on the plain page
// too: where a wall or a post stands behind the kerb the car stops on both, and only what differs between the two is the
// kerb's doing.
const drives = (places) => p.evaluate((places) => {
  const W = __game.world, g = __game;
  return places.map((q) => {
    g.place({ x: q.x, z: q.z, yaw: q.yaw }); g.sim(0.8, {});
    const c = g.car, rise = () => c.y - (W.heightAt(c.x, c.z) - W.kerbAt(c.x, c.z)), before = rise();
    const under = () => { let k = 0; for (const [f, s] of [[1.3, 0.75], [1.3, -0.75], [-1.3, 0.75], [-1.3, -0.75]]) k += W.kerbAt(c.x + Math.sin(c.yaw) * f + Math.cos(c.yaw) * s, c.z - Math.cos(c.yaw) * f + Math.sin(c.yaw) * s) / 4; return k; };
    let most = 0, tilt = 0;
    for (let i = 0; i < 240 && (c.x - q.x) * q.dx + (c.z - q.z) * q.dz < q.r + 2; i++) {
      g.sim(1 / 60, { up: c.vx < 4 ? 0.5 : 0 });
      most = Math.max(most, rise() - before);
      tilt = Math.max(tilt, Math.abs(c.roll || 0), Math.abs(c.pitch || 0));
    }
    const climbed = under(), far = (c.x - q.x) * q.dx + (c.z - q.z) * q.dz - q.r, v = c.vx;
    // the height by itself: set down standing two metres past the kerb, the same place on both pages
    g.place({ x: q.x + q.dx * (q.r + 2), z: q.z + q.dz * (q.r + 2), yaw: q.yaw }); g.sim(1.2, {});
    const stand = { y: c.y, at: [c.x, c.z], under: under() };
    return { far, v, climbed, most, tilt, stand };
  });
}, places);
const r = await p.evaluate(async () => {
  const W = __game.world, g = __game, out = { places: [] }, raw = (x, z) => W.heightAt(x, z) - W.kerbAt(x, z);
  // from a street's middle to its side: the first rise on the way
  const kerb = (x, z, dx, dz) => { for (let r = 1; r < 9; r += 0.01) if (W.kerbAt(x + dx * r, z + dz * r) > 0.05) return r; return 0; };
  const places = [], roads = [...W.vectors.roads];
  for (const q of roads) {
    if (q.w < 3 || places.length >= 14) continue;
    for (let i = 1; i < q.pts.length; i++) {
      const [ax, az] = q.pts[i - 1], [bx, bz] = q.pts[i], l = Math.hypot(bx - ax, bz - az), mx = (ax + bx) / 2, mz = (az + bz) / 2;
      if (l < 14 || Math.hypot(mx + 5560, mz - 2792) > 220) continue;
      const nx = -(bz - az) / l, nz = (bx - ax) / l;
      for (const s of [1, -1]) {
        const r = kerb(mx, mz, nx * s, nz * s);
        const wide = (o) => W.kerbAt(mx + nx * s * (r + 0.5) - nz * s * o, mz + nz * s * (r + 0.5) + nx * s * o) > 0.1;
        if (r < 3 || !wide(-2) || !wide(2) || W.kerbAt(mx + nx * s * (r + 0.5), mz + nz * s * (r + 0.5)) < 0.1 || W.kerbAt(mx + nx * s * (r + 1.3), mz + nz * s * (r + 1.3)) < 0.1) continue;        // (room for a car before it and on it)
        places.push({ x: mx, z: mz, dx: nx * s, dz: nz * s, r });
        out.places.push([+r.toFixed(2), +W.kerbAt(mx + nx * s * (r + 0.5), mz + nz * s * (r + 0.5)).toFixed(3), +Math.max(W.kerbAt(mx, mz), W.kerbAt(mx + nx * s * (r - 0.06), mz + nz * s * (r - 0.06))).toFixed(3)]);
        break;
      }
    }
  }
  // and kerbs with room for a whole car before them and on them, whichever way they face (few along these narrow streets)
  out.at = [];
  const up = (x, z) => W.kerbAt(x, z) > 0.1;
  for (let gx = -220; gx <= 220 && out.at.length < 12; gx += 3) for (let gz = -220; gz <= 220; gz += 3) {
    const x = -5560 + gx, z = 2792 + gz;
    if (W.kerbAt(x, z) > 0.02 || W.surfaceAt(x, z) !== 1 || out.at.some((q) => Math.hypot(q.x - x, q.z - z) < 25)) continue;
    for (let k = 0; k < 8; k++) {
      const yaw = k * Math.PI / 4, dx = Math.sin(yaw), dz = -Math.cos(yaw), at = (f, s) => [x + dx * f - dz * s, z + dz * f + dx * s];
      const e = kerb(x, z, dx, dz);
      if (e < 2.6 || e > 5) continue;
      let ok = true;
      for (const s of [-1.1, 0, 1.1]) { for (let f = -2.4; f < e - 1.2; f += 0.6) if (W.kerbAt(...at(f, s)) > 0.02) ok = false; for (let f = e + 1.2; f < e + 5; f += 0.6) if (!up(...at(f, s))) ok = false; }
      if (ok) { out.at.push({ x, z, dx, dz, r: e, yaw }); break; }
    }
  }
  return out;
});
const cars = await drives(r.at);
await p.evaluate(() => __game.place({ x: -5560, z: 2792, yaw: Math.PI / 2 }));
await settle(6);
const d = await p.evaluate(() => {
  // (what the wheels stand on, and where the ground's two triangles a cell are drawn as a ridge over that, the ridge)
  const W = __game.world, off = [], own = (x, z) => W.heightAt(x, z) - W.kerbAt(x, z);
  const under = (x, z) => { const i = Math.floor(x / 2) * 2, j = Math.floor(z / 2) * 2, a = (x - i) / 2, b = (z - j) / 2; return W.heightAt(x, z) + Math.max(0, own(i + 2, j) + own(i, j + 2) - own(i, j) - own(i + 2, j + 2)) * Math.min(a * b, (1 - a) * (1 - b)); };
  let n = 0;
  for (const m of __game.scene.getObjectByName('pavements').children) {
    const P = m.geometry.attributes.position, L = m.geometry.attributes.aLayer;
    const I = m.geometry.index;
    for (let t = 0; t < I.count; t += 21) {
      const [a, b, c] = [I.getX(t), I.getX(t + 1), I.getX(t + 2)];
      if (L.getX(a) === 6 || m.geometry.attributes.normal.getY(a) < 0.99) continue;
      if (Math.abs((P.getX(b) - P.getX(a)) * (P.getZ(c) - P.getZ(a)) - (P.getZ(b) - P.getZ(a)) * (P.getX(c) - P.getX(a))) < 0.2) continue;       // (a sliver on the kerb's own 3 cm of face)
      const x = (P.getX(a) + P.getX(b) + P.getX(c)) / 3 + m.position.x, z = (P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3 + m.position.z, e = (P.getY(a) + P.getY(b) + P.getY(c)) / 3 - under(x, z);
      n++;
      if (e < -0.02 || e > 0.05) off.push([+x.toFixed(1), +z.toFixed(1), +e.toFixed(3)]);
    }
  }
  return { n, off: off.length, ex: off.slice(0, 5), info: __game.pave().info() };
});
say(r.places.length >= 6 && r.places.every((q) => q[1] > 0.1 && q[1] < 0.13 && q[2] < 0.03), `${r.places.length} kerbs: the pavement up behind each, the street beside it level ${JSON.stringify(r.places)}`);
say(d.n > 500 && d.off < d.n * 0.02, `what is drawn lies on what the wheels stand on, or the ground's own ridge over it: ${d.off} of ${d.n} triangles off ${JSON.stringify(d.ex)}`);
// (pavements are laid all over the city: what must be gone is every tile that stood round the first place, 1.5 km back)
const before = await p.evaluate(() => { const k = __game.pave().info().keys; __game.place({ x: -4000, z: 2737, yaw: 0 }); return k; });
await p.waitForTimeout(4000);
const left = await p.evaluate((b) => __game.pave().info().keys.filter((k) => b.includes(k)), before);
say(before.length > 5 && !left.length, `left behind, they go: ${before.length} tiles before, ${left.length} of them left`);
await open('&pave=0');
say(await p.evaluate(async () => { await __game.world.loadAround(-5560, 2792, 200); return !__game.pave() && __game.world.kerbAt(-5574, 2796) === 0; }), '&pave=0 has none');
await open('&blender=0');
say(await p.evaluate(() => !__game.pave()), 'nor has a plain page');
await p.evaluate(() => __game.place({ x: -5560, z: 2792, yaw: Math.PI / 2 }));
await p.evaluate(() => __game.world.loadAround(-5560, 2792, 300));
await p.waitForTimeout(12000);                                 // (the square's own things, which build themselves near the car)
const bare = await drives(r.at), f2 = (v) => +v.toFixed(2);
const free = cars.filter((c, i) => bare[i].far > 1.9), whole = free.filter((c) => c.climbed > 0.11 && c.v > 2);
say(cars.length >= 6 && free.length >= 4 && whole.length === free.length, `of ${cars.length} cars the plain page lets ${free.length} through, and all four wheels of ${whole.length} of those are up on the pavement, still rolling`);
const lift = cars.map((c, i) => [Math.hypot(c.stand.at[0] - bare[i].stand.at[0], c.stand.at[1] - bare[i].stand.at[1]), c.stand.y - bare[i].stand.y - c.stand.under]);
// (4.5 cm: on a bank a car rolls back by a hand while it is set down, and one wheel of the four off the paving is a quarter of a kerb's 12 cm: the slope of Sulevimägi, 26 Dec 2026)
say(lift.every(([d, v]) => d < 0.1 && Math.abs(v) < 0.045), `set down standing there, each stands higher than on the plain page by what is under its wheels, within ${Math.max(...lift.map(([, v]) => Math.abs(v))).toFixed(3)} m (moved ${Math.max(...lift.map(([d]) => d)).toFixed(2)} m apart at most)`);
const row = cars.map((c, i) => [f2(c.far), f2(bare[i].far), f2(c.v), f2(bare[i].v), +c.climbed.toFixed(3), +lift[i][1].toFixed(3)]);
say(cars.every((c, i) => c.far > bare[i].far - 0.6), 'and none stopped short of where it gets without the kerbs [m past the kerb: with, without; speed: with, without; under the wheels; standing height off] ' + JSON.stringify(row));
say(cars.every((c) => c.most < 0.3 && c.tilt < 0.25), `nor thrown: ${Math.max(...cars.map((c) => c.most)).toFixed(3)} m up at most, ${Math.max(...cars.map((c) => c.tilt)).toFixed(2)} rad of lean`);
say(!errors.length, `page errors: ${errors.slice(0, 3).join(' | ') || 'none'}`);
await b.close();
process.exit(bad ? 1 : 0);
