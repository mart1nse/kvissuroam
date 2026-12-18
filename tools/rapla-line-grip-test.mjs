// The KART track's tarmac grip by the racing line (Martin, 18 Dec 2026: "make the ideal line part as a 4-5m wide strip
// which is with 100% grip and then make it fade away 1m = 1% until 90% and never go below it"; src/race/linegrip.js,
// world.verge in src/world/rpl/kart.js). On a Rapla page, across the track at every point of the lap, what a wheel's
// grip share is (world.verge.at, as the physics reads it):
//  - whole within 2.25 m of the line, then a hundredth less a metre from there, to the hundredth of a percent;
//  - never under 0.9, and rising towards the line, never falling;
//  - the grass beside it as it was (the tall grass's share), the pit lane's tarmac whole;
// and what a read costs. Ends with exit code 1 when one does not hold.
//   node tools/rapla-line-grip-test.mjs [port=5198]        (vite dev server; Playwright)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const here = (p) => new URL(p, import.meta.url);
const LAP = JSON.parse(readFileSync(here('../src/race/rapla.json')));
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 360 } });
const errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.goto(`http://localhost:${arg('port', '5198')}/?drive&nointro&linelog=0&q=low&rapla=1&city=rapla`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world?.verge && window.__game.world.lineGrip && window.__game.car, null, { timeout: 300000 });
await p.waitForFunction(() => { const w = __game.world; return typeof w.surfaceAt.map === 'function' && w.surfaceAt.map(__game.car.x, __game.car.z) === 1; }, null, { timeout: 120000 });
await p.waitForTimeout(5000);
const r = await p.evaluate(({ P, HW }) => {
  const w = __game.world, N = P.length, wrap = (i) => ((i % N) + N) % N, out = new Float64Array(3);
  const NR = P.map((q, i) => { const a = P[wrap(i - 1)], c = P[wrap(i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]); return [-(c[1] - a[1]) / l, (c[0] - a[0]) / l]; });
  let reads = 0, wrong = 0, under = 0, falls = 0, worst = 0, lowest = 1, onLine = 0, lineMax = 0, kept = 0, grass = 0, grassWrong = 0;
  const hist = {};
  for (let i = 0; i < N; i++) {
    let prevD = Infinity, prevG = 0;
    const row = [];
    for (let lat = -HW[i] + 0.1; lat <= HW[i] - 0.1; lat += 0.1) {
      const x = P[i][0] + NR[i][0] * lat, z = P[i][1] + NR[i][1] * lat;
      if (w.surfaceAt(x, z) !== 1) continue;
      w.verge.at(x, z, out, 0);
      const d = w.lineGrip.dist(x, z), want = d <= 2.25 ? 1 : Math.max(0.9, 1 - (d - 2.25) * 0.01);
      reads++;
      if (Math.abs(out[0] - want) > 1e-4 || out[1] !== 0 || out[2] !== 0) wrong++;
      if (out[0] < 0.9) under++;
      worst = Math.max(worst, Math.abs(out[0] - want)); lowest = Math.min(lowest, out[0]);
      if (d < 0.05) onLine++;
      if (out[0] === 1) lineMax = Math.max(lineMax, d);
      row.push([d, out[0]]);
      const k = Math.round(out[0] * 100); hist[k] = (hist[k] || 0) + 1;
    }
    // nearer the line never less grip
    for (const [d, g] of row.sort((a, c) => a[0] - c[0])) { if (g > prevG + 1e-9 && d > prevD + 1e-9) falls++; prevD = d; prevG = g; }
    // the grass 1 m past each white line: the tall grass's share as before (unless it is no grass there)
    for (const s of [-1, 1]) {
      const x = P[i][0] + NR[i][0] * s * (HW[i] + 1.5), z = P[i][1] + NR[i][1] * s * (HW[i] + 1.5);
      if (w.surfaceAt(x, z) === 0) { grass++; w.verge.at(x, z, out, 0); if (Math.abs(out[0] - 0.9) > 1e-9 || Math.abs(out[2] - 0.03) > 1e-9) grassWrong++; }
    }
  }
  // the pit lane's tarmac on the right past the start (lap points 475 to 36, the map's own): whole
  let pit = 0, pitWhole = 0;
  for (const i of [480, 490, 500, 505, 510, 2, 10, 20, 30]) for (const off of [2, 3, 4, 6]) {
    const x = P[i][0] + NR[i][0] * (HW[i] + off), z = P[i][1] + NR[i][1] * (HW[i] + off);
    if (w.surfaceAt(x, z) !== 1) continue;
    pit++; w.verge.at(x, z, out, 0); if (out[0] === 1) pitWhole++;
  }
  // a read's cost
  const t0 = performance.now(); let s = 0;
  for (let k = 0; k < 200000; k++) { const i = k % N; w.verge.at(P[i][0] + NR[i][0] * 2.7, P[i][1] + NR[i][1] * 2.7, out, 0); s += out[0]; }
  const us = (performance.now() - t0) / 200000 * 1000;
  return { reads, wrong, under, falls, worst, lowest, onLine, lineMax, grass, grassWrong, pit, pitWhole, us, hist };
}, { P: LAP.pts, HW: Array.isArray(LAP.hw) ? LAP.hw : LAP.pts.map(() => LAP.hw) });
console.log(`${r.reads} reads on the track's tarmac; the share of it by grip (%): ${Object.entries(r.hist).sort((a, c) => c[0] - a[0]).map(([k, v]) => `${k} ${(100 * v / r.reads).toFixed(1)}`).join(', ')}`);
check('grip as the rule has it at every read', r.wrong === 0, `${r.wrong} off, worst by ${r.worst.toExponential(1)}`);
check('never under 0.9', r.under === 0, `lowest on the track ${r.lowest.toFixed(3)}`);
check('whole out to 2.25 m from the line and no further', r.lineMax <= 2.25 + 1e-9 && r.lineMax > 2.1, `${r.lineMax.toFixed(2)} m`);
check('the line crosses every lap point\'s width', r.onLine > 0);
check('nearer the line never less grip', r.falls === 0, `${r.falls}`);
check('the grass beside the track as it was', r.grass > 300 && r.grassWrong === 0, `${r.grass} reads, ${r.grassWrong} off`);
check('the pit lane\'s tarmac whole', r.pit > 0 && r.pitWhole === r.pit, `${r.pitWhole} of ${r.pit}`);
check('a read costs under 2 µs', r.us < 2, `${r.us.toFixed(2)} µs`);
check('no page errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
process.exit(bad ? 1 : 0);
