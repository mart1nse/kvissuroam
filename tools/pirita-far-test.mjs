// The other carriageway of Merivälja tee and Pirita tee by the Pirita-Kose lap (src/world/tln/piritafar.js, Martin
// 2 Dec 2026: "make sure to not touch penalty areas and tires etc"): does it leave everything of the lap as it was?
//   node tools/pirita-far-test.mjs [port = 5198]        (the vite dev server; about a minute)
// The page is opened twice, without it (?pfar=0) and with it. Compared:
//  - the road pictures (cover and tone, src/world/roadtex.js) of every map square the stretch lies in, painted by a
//    painter of the test's own: every pixel that differs must lie in the file's zone (a pixel's own width of leeway),
//    and the nearest one to the lap is printed with how far past the lap road's edge it is (at least 1 m);
//  - the lap's props, the tyre walls' stacks (Merivälja's rows and Rummu's), the map's line bars that were there
//    (the new ones only follow them), the hand paint that was there, and the penalty lines.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = process.argv[2] || 5198;
const raw = JSON.parse(fs.readFileSync(new URL('../public/data/tln/piritafar.json', import.meta.url)));
const zone = raw.zone.map((a) => { const r = []; for (let i = 0; i < a.length; i += 2) r.push([a[i] / 10, a[i + 1] / 10]); return r; });
const inRing = (r, x, z) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > z) !== (r[j][1] > z) && x < ((r[j][0] - r[i][0]) * (z - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
const distRing = (r, x, z) => { let d = Infinity; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const ax = r[j][0], az = r[j][1], dx = r[i][0] - ax, dz = r[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); d = Math.min(d, Math.hypot(ax + dx * t - x, az + dz * t - z)); } return d; };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function read(q) {
  const p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', (e) => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&tln=1&city=tallinn${q}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.pirita(), null, { timeout: 240000 });
  const out = await p.evaluate(async (zone) => {
    const w = __game.world, S = w.meta.sector.size, G0 = w.meta.sector.grid0, P = __game.pirita();
    await w.loadAround(-900, -280, 700);
    for (let k = 0; k < 600 && !w.ready(-900, -280); k++) await new Promise((r) => setTimeout(r, 100));
    const keys = new Set();
    for (const r of zone) for (const [x, z] of r) keys.add(`${Math.floor((x - G0) / S)}_${Math.floor((z - G0) / S)}`);
    __game.renderer.render = () => {};
    const { createRoadPainter } = await import('/src/world/roadtex.js');
    window.__paint = createRoadPainter(w, 1024);
    window.__grab = async (k, kind) => {
      const [sx, sz] = k.split('_').map(Number), s = w.sectors.get((sx + 512) * 4096 + (sz + 512));
      for (let i = 0; i < 600 && s.state !== 'ready'; i++) await new Promise((r) => setTimeout(r, 100));
      const r = window.__paint(s), c = r[kind].image, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
      let str = '';
      for (let i = 0; i < d.length; i += 4) str += String.fromCharCode(d[i], d[i + 1], d[i + 2]);
      r.cover.dispose(); r.tone.dispose();
      return { x0: s.x0, z0: s.z0, S, n: c.width, d: btoa(str) };
    };
    const pics = [...keys];
    const cuts = await import('/src/race/piritacuts.js');
    const props = (await import('/src/world/tln/pirita.js')).piritaPropsFor(w.vectors);
    const V = w.vectors;
    return { pics, props, kurv: P.kurv.wall, meri: P.meriTyres.wall, back: P.meriTyres.back, W: Array.from(P.lay.W), lap: (await import('/src/race/pirita.json')).default.pts.map((q) => [q[0], q[1]]),
      bars: Array.from(V.extraBars || []), over: (V.overPaint || []).map((a) => [a.cover, a.outer.length, a.outer[0]]), tone: (V.toneOver || []).map((a) => [a.tone, a.outer.length, a.outer[0]]),
      cuts: [cuts.MERI_WALL, cuts.MERI_OUT_LINE, cuts.PIRITA_KESKUS, cuts.RAIDURI_LINE], solids: w.solidsNear ? null : null };
  }, zone);
  const keys = out.pics; out.pics = {};
  for (const k of keys) {
    out.pics[k] = {};
    for (const kind of ['cover', 'tone']) { const g = await p.evaluate(([k, kind]) => window.__grab(k, kind), [k, kind]); out.pics[k][kind] = { n: g.n, d: Buffer.from(g.d, 'base64') }; Object.assign(out.pics[k], { x0: g.x0, z0: g.z0, S: g.S }); }
  }
  await p.close();
  return out;
}
const A = await read('&pfar=0'), B = await read('');
await b.close();
let bad = 0;
const same = (name, x, y) => { const ok = JSON.stringify(x) === JSON.stringify(y); console.log(ok ? 'same   ' : 'DIFFERS', name); if (!ok) bad++; };
same("the lap's props (lamps, signs, boards, barriers)", A.props, B.props);
same("Rummu tyre wall's stacks", A.kurv, B.kurv);
same("Merivälja tyre wall's front row", A.meri, B.meri);
same("Merivälja tyre wall's rows behind", A.back, B.back);
same("the lap road's widths", A.W, B.W);
same('the penalty lines and areas', A.cuts, B.cuts);
// (the new ones go in as one run among the others': with that run taken out the list is the old one)
const without = (x, y, step = 1) => { let i = 0; while (i < x.length && JSON.stringify(x[i]) === JSON.stringify(y[i])) i++; i -= i % step; return [...y.slice(0, i), ...y.slice(i + y.length - x.length)]; };
same('the line bars that were there', A.bars, without(A.bars, B.bars, 6));
same('the hand paint that was there', A.over, without(A.over, B.over));
same('the hand tones that were there', A.tone, without(A.tone, B.tone));
console.log(`new: ${(B.bars.length - A.bars.length) / 6} line bars, ${B.over.length - A.over.length} paint shapes, ${B.tone.length - A.tone.length} tone shapes`);
// the pictures
const lap = A.lap, N = lap.length;
let nearest = { d: Infinity };
for (const k of Object.keys(A.pics)) {
  for (const kind of ['cover', 'tone']) {
    const a = A.pics[k][kind], c = B.pics[k][kind], { x0, z0, S } = A.pics[k], n = a.n, px = S / n;
    let diff = 0, outside = 0, far = 0;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const o = (j * n + i) * 3;
      if (a.d[o] === c.d[o] && a.d[o + 1] === c.d[o + 1] && a.d[o + 2] === c.d[o + 2]) continue;
      diff++;
      const x = x0 + (i + 0.5) * px, z = z0 + (j + 0.5) * px;
      const inside = zone.some((r) => inRing(r, x, z)), off = inside ? 0 : Math.min(...zone.map((r) => distRing(r, x, z)));
      if (off > px * 1.5) outside++;
      far = Math.max(far, off);
      // how far past the lap road's edge
      let bi = 0, bd = Infinity;
      for (let q = 2150; q < 2620; q++) { const d = Math.hypot(lap[q % N][0] - x, lap[q % N][1] - z); if (d < bd) { bd = d; bi = q % N; } }
      const past = bd - A.W[bi] / 2;
      if (past < nearest.d) nearest = { d: past, x, z, i: bi, k, kind };
    }
    console.log(`${outside ? 'OUTSIDE' : 'ok     '} square ${k} ${kind}: ${diff} pixels differ, ${outside} outside the zone (furthest ${far.toFixed(2)} m, a pixel is ${px.toFixed(2)} m)`);
    if (outside) bad++;
  }
}
console.log(`the changed paint nearest the lap: ${nearest.d.toFixed(2)} m past the lap road's edge, at lap point ${nearest.i} (${nearest.kind}, square ${nearest.k})`);
if (!(nearest.d >= 1)) { bad++; console.log('TOO NEAR the lap road'); }
console.log(bad ? `FAILED: ${bad}` : 'PASSED');
process.exit(bad ? 1 : 0);
