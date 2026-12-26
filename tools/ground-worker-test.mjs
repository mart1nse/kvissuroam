// Are the map squares the background worker paints (src/world/groundfar.js) the page's own to the pixel?
//   node tools/ground-worker-test.mjs [port=5198] [city=tartu,tallinn] [n=4] [at=x,z]      (dev server; under a minute a city)
// In each city `n` squares near the start: the road picture, its tone and the ground's mask, painted on the page and by the
// worker, compared pixel by pixel; and the mask the square wears, made by terrain.js maskSteps when it came (half a percent
// may differ: a place built since may have changed the ground under it). Then a worker that fails: the page has to say so once and paint its squares itself.
// Run it after a change to what roadtex.js, groundmask.js or feet.js paint, or to strokes.js.
// (`at` puts the car somewhere else than the city's start: in Tallinn at=-5160,2240 has the ground its own map tells, which the laps' squares have not)
// (There the tone reads up to 1 % apart, with and without that: the edges of streets laid in stone, which the page and the worker soften a little
// otherwise under a clip.)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const port = arg('port', '5198'), cities = arg('city', 'tartu,tallinn').split(','), n = +arg('n', 4);
let bad = 0;
const say = (ok, text) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${text}`); };

const compare = async (n) => {
  const w = __game.world, meta = w.meta, out = [], car = __game.car, far = (s) => Math.hypot(s.x0 + 320 - car.x, s.z0 + 320 - car.z);
  const [{ createRoadPainter }, { askSquare, farSquares }, { feetFor }, { wholeMask }] = await Promise.all(['/src/world/roadtex.js', '/src/world/groundfar.js', '/src/world/feet.js', '/src/world/groundmask.js'].map((f) => import(f)));
  const read = (img) => { const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0); return x.getImageData(0, 0, c.width, c.height).data; };
  // (how many of its numbers are over 8 of 255 apart: a curve's edge may round otherwise here and there)
  const apart = (a, b) => { if (a.length !== b.length) return 1; let k = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > 8) k++; return k / a.length; };
  const full = Math.max(...[...w.sectors.values()].map((q) => q.mask?.cover?.image?.width || 0)) || 1024;     // (a worker's picture is let go once sent: no size)
  for (const s of [...w.sectors.values()].filter((q) => q.state === 'ready' && q.mask?.tex.image.data)
    .sort((a, b) => far(a) - far(b)).slice(0, n)) {
    const size = full, paint = createRoadPainter(w, size), road = paint(s);
    const it = paint.steps(s, true); let r; do r = it.next(); while (!r.done);
    const sn = meta.surface.n, q = { size, S: meta.sector.size, x0: s.x0, z0: s.z0, sn, grid: s.S.slice(), field: s.D.slice(), sdf: { ...meta.sdf }, shore: true, feet: feetFor(s, sn, meta.lowres || 0.5) };
    const own = s.mask.tex.image.data.slice(), page = wholeMask(q, road.hard), a = askSquare({ ...q, ...r.value }, []);
    while (a.got === undefined) await new Promise((f) => setTimeout(f, 10));
    if (!a.got) { out.push([`${s.sx}_${s.sz}`, 1, 1, 1, 1]); break; }
    out.push([`${s.sx}_${s.sz}`, apart(read(road.cover.image), read(a.got.cover)), apart(read(road.tone.image), read(a.got.tone)), apart(page, a.got.px), apart(own, a.got.px), [0, 1, 2, 3].map((c) => apart(own.filter((_, i) => (i & 3) === c), a.got.px.filter((_, i) => (i & 3) === c)))]);
  }
  // a worker that fails
  const a = askSquare({ size: 64, S: 1, x0: 0, z0: 0, cover: null }, []);
  while (a.got === undefined) await new Promise((f) => setTimeout(f, 10));
  const after = askSquare({}, []);
  return { out, fell: a.got === null && !farSquares.on && after.got === null };
};

const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const city of cities) {
  const p = await browser.newPage({ viewport: { width: 640, height: 360 } });
  try {
    const warned = []; p.on('console', (m) => { if (/ground worker/.test(m.text())) warned.push(m.text()); });
    await p.goto(`http://localhost:${port}/?drive&nointro&${city === 'riga' ? 'riga' : 'fin'}=1&city=${city}`);
    await p.waitForFunction(() => { let k = 0; window.__game?.world?.eachGroundMask?.(() => k++); return k > 1; }, null, { timeout: 120000 });
    await p.evaluate(() => { __game.renderer.render = () => {}; });
    if (arg('at', '')) await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 400); __game.place({ x, z, yaw: 0 }); }, arg('at').split(',').map(Number));
    await p.waitForFunction(({ n, at: [x, z] }) => [...__game.world.sectors.values()].filter((q) => (!x || Math.hypot(q.x0 + 320 - x, q.z0 + 320 - z) < 900) && q.state === 'ready' && q.mask?.tex.image.data).length >= n,
      { n: Math.min(n, 2), at: arg('at', '0,0').split(',').map(Number) }, { timeout: 120000 });
    await p.waitForTimeout(10000);               // (the garden fences, lamps and signs come by files of their own, and go into the masks then)
    const { out, fell } = await p.evaluate(compare, n);
    say(out.length > 0, `${city}: ${out.length} squares compared`);
    for (const [k, roads, tone, mask, own, by] of out) say(roads < 1e-4 && tone < 1e-4 && mask < 1e-5 && own < 5e-3, `${city} ${k}: apart in roads ${(roads * 100).toFixed(3)} %, tone ${(tone * 100).toFixed(3)} %, mask ${(mask * 100).toFixed(3)} %; from the one it wears ${(own * 100).toFixed(3)} % (paving, walls, shore, feet: ${by?.map((x) => (x * 100).toFixed(2)).join(', ')})`);
    say(fell && warned.length === 1, `${city}: a worker that fails is left at once, the page paints by itself (said ${warned.length} time)`);
  } catch (err) { say(false, `${city}: ${err.message.split('\n')[0]}`); }
  await p.close();
}
await browser.close();
process.exit(bad ? 1 : 0);
