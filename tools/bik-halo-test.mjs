// Do the glowing edges of Riga's three tracks lie on the ground and run smooth? (Martin, 30 Dec 2026: "check in riga that they track the gound but are smooth on the other hand")
//   node --import ./tools/draw-nothing.mjs tools/bik-halo-test.mjs [port=5198] [q=smallhalo=0]        (dev server, some two minutes)
// Every corner of every band, and the places half way between two, against the ground as it is drawn there: how far over it (never under it, never floating),
// how much the way it goes changes from corner to corner, up and down and to the side, and whether any stretch is missing or meets the next with a step.
// And the drift course's glow ends where that course leaves the circuit and where it comes back to it: no corner of it across the circuit's road, none away from its own border (Martin, 2 Jan 2027:
// "drift track halos extend to the main track and go over it to the grass"; exit 1 if one does).
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const opt = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&linelog=0&riga=1&city=riga&${opt('q', '')}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
const r = await p.evaluate(async () => {
  const G = __game, W = G.world, { jobs } = await import('/src/jobs.js'), sw = await import('/src/world/riga/speedway.js');
  const LAP = (await (await fetch('/src/race/bikernieki.json')).json()).pts, wait = (ms) => new Promise((f) => setTimeout(f, ms));
  const scene = G.scene, groups = () => { const o = {}; scene.traverse((m) => { if (['track edges', 'bikernieki rallycross halo', 'bikernieki rallycross halo on the circuit', 'speedway halo', 'bikernieki drift halo'].includes(m.name) && m.isGroup) o[m.name] = m; }); return o; };
  const shale = sw.shaleTop ? sw.shaleTop(W) : null, out = {}, seen = new Set();
  // the drift course's two borders by metres, and how far inside the circuit's road a place is
  const bik = await (await fetch('/src/race/bikernieki.json')).json(), DRIFT = await (await fetch('/src/world/riga/bikernieki-drift.json')).json();
  const { driftEdges } = await import('/src/world/riga/bikdrifthalo.js'), edges = driftEdges(bik), glow = { n: 0, off: [], over: [] };
  const into = (x, z) => { let v = -1e9; bik.pts.forEach(([a, b], i) => { v = Math.max(v, bik.hw[i] - Math.hypot(a - x, b - z)); }); return v; };
  const ofGlow = (x, z) => {
    let d = 1e9, at = 0; for (const B of [edges.L, edges.R]) for (let s = 0; s < B.length; s++) { const e = Math.hypot(B[s][0] - x, B[s][1] - z); if (e < d) { d = e; at = s; } }
    glow.n++; glow.off.push([d, x, z]); if (at > DRIFT.fork - 10) glow.over.push([into(x, z), x, z]);
  };
  // round the lap, reading each band while the squares under it are in
  for (let k = 0; k < 10; k++) {
    const [x, z] = LAP[Math.round((k / 10) * LAP.length)];
    await W.loadAround(x, z, 420);
    G.place({ x, z, yaw: 0 });
    for (let j = 0; j < 8; j++) { G.rxHalo()?.update(x, z); G.speedHalo()?.update(x, z); G.bikDriftHalo()?.update(x, z); jobs.finishPlaces(); await wait(250); }
    for (const [name, g] of Object.entries(groups())) for (const m of g.children) {
      if (seen.has(m.uuid)) continue;
      const P = m.geometry.attributes.position.array, C = m.geometry.attributes.color.array, n = P.length / 3;
      let far = 0; for (let i = 0; i < n; i += 8) far = Math.max(far, Math.hypot(P[i * 3] - x, P[i * 3 + 2] - z));
      if (far > 400) continue;
      seen.add(m.uuid);
      const S = (out[name] ||= { strips: 0, n: 0, over: [], bend: [], side: [], ends: [] }), top = name.startsWith('speed') ? shale : (a, c) => W.topAt(a, c);
      // the strips: the border's corners are the even ones; a new one where the index leaves off
      const idx = m.geometry.index.array, starts = [0]; for (let i = 6; i < idx.length; i += 6) if (idx[i] !== idx[i - 6] + 2) starts.push(idx[i]);
      starts.push(n);
      for (let s = 0; s + 1 < starts.length; s++) {
        S.strips++;
        for (const e of [0, 1]) {
          const q = []; for (let i = starts[s] + e; i < starts[s + 1]; i += 2) q.push([P[i * 3], P[i * 3 + 1], P[i * 3 + 2], C[(i - e) * 4 + 3]]);
          S.ends.push([q[0], q[q.length - 1]]);
          for (let i = 0; i < q.length; i++) {
            if (q[i][3] < 0.02) continue;
            const [a, y, c] = q[i]; S.n++; S.over.push([y - top(a, c), a, c]);
            if (name === 'bikernieki drift halo' && q[i][3] > 0.05) ofGlow(a, c);
            if (i) { const u = q[i - 1]; for (const f of [0.25, 0.5, 0.75]) { const X = u[0] + (a - u[0]) * f, Z = u[2] + (c - u[2]) * f; S.over.push([u[1] + (y - u[1]) * f - top(X, Z), X, Z]); } }
            if (i > 1) { const u = q[i - 1], v = q[i - 2], l1 = Math.hypot(u[0] - v[0], u[2] - v[2]), l2 = Math.hypot(a - u[0], c - u[2]); if (l1 > 0.05 && l2 > 0.05) { S.bend.push([Math.abs((y - u[1]) / l2 - (u[1] - v[1]) / l1), a, c]); let t = Math.atan2(c - u[2], a - u[0]) - Math.atan2(u[2] - v[2], u[0] - v[0]); t = Math.abs(Math.atan2(Math.sin(t), Math.cos(t))) * 57.3; S.side.push([t, a, c]); } }
          }
        }
      }
    }
  }
  const pc = (l, f) => { const s = l.map((v) => v[0]).sort((a, b) => a - b); return s.length ? +s[Math.min(s.length - 1, Math.floor(f * s.length))].toFixed(3) : null; };
  const worst = (l, sg) => l.slice().sort((a, b) => sg * (b[0] - a[0])).slice(0, 4).map((v) => v.map((w) => +w.toFixed(2)));
  const res = {};
  for (const [k, S] of Object.entries(out)) {
    // every end of a stretch lies on another's
    let step = 0; for (const [i, pair] of S.ends.entries()) for (const e of pair) { let d = 9; for (const [j, o] of S.ends.entries()) if (j !== i) for (const w of o) d = Math.min(d, Math.hypot(e[0] - w[0], e[1] - w[1], e[2] - w[2])); if (d < 2) step = Math.max(step, d); }
    res[k] = { strips: S.strips, corners: S.n, over: { least: pc(S.over, 0), p1: pc(S.over, 0.01), mean: pc(S.over, 0.5), p99: pc(S.over, 0.99), most: pc(S.over, 1) }, low: worst(S.over, -1), high: worst(S.over, 1), bend: [pc(S.bend, 0.5), pc(S.bend, 0.99), pc(S.bend, 1)], side: [pc(S.side, 0.5), pc(S.side, 0.99), pc(S.side, 1)], sideAt: worst(S.side, 1), step: +step.toFixed(3) };
  }
  return { res, rx: G.rxHalo().info(), speed: G.speedHalo()?.info(), drift: G.bikDriftHalo()?.info(), glow: { corners: glow.n, offItsBorder: worst(glow.off, 1)[0], overTheCircuit: worst(glow.over, 1)[0] } };
});
for (const [k, v] of Object.entries(r.res)) console.log(k, JSON.stringify(v));
console.log(JSON.stringify([r.rx, r.speed, r.drift]));
const g = r.glow, fine = g.corners > 400 && g.offItsBorder[0] < 1.3 && g.overTheCircuit[0] < 1.6;
console.log(`the drift course's glow: ${g.corners} corners, at most ${g.offItsBorder[0]} m from its own border, at most ${g.overTheCircuit[0]} m inside the circuit's edge past the fork: ${fine ? 'all right' : 'WRONG'} ${JSON.stringify(g)}`);
await b.close();
process.exit(fine ? 0 : 1);
