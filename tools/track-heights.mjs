// The height along each timed lap, for the garage's picked track card (Martin 20 Dec 2026, the garage revamp's layout B:
// "the picked track carries its top 5 and height"). Each city's page is opened as it is (dev server on 5198) and its
// ground asked at 64 points along each lap from its start line; written to src/race/heights.json as metres over the
// lap's lowest point, to a tenth (a few hundred bytes). The velodrome and the drag strip are flat and have none.
// Run it again after a new bake of a lap's squares or a lap's new course: node tools/track-heights.mjs
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const J = (f) => JSON.parse(readFileSync(new URL(`../src/race/${f}.json`, import.meta.url)));
const from = (pts, i) => [...pts.slice(i), ...pts.slice(0, i)];
const raadi = J('raadi'), rx = J('audrurx'), sm = J('raplasm'), ax = J('ahvrx');
const LAPS = {
  tartu: { toome: J('track').pts, rx: J('vanamoisa').pts, raadi: raadi.pts.slice(raadi.start, raadi.finish + 1) },
  tallinn: { toome: J('pirita').pts },
  parnu: { toome: J('audru').pts, rx: from(rx.pts, rx.finish) },
  rapla: { toome: J('rapla').pts, rx: from(sm.pts, sm.finish) },
  hameenlinna: { toome: J('ahvenisto').pts, rx: from(ax.pts, ax.finish) },          // (a ?fin=1 page)
  helsinki: { toome: J('thunder').pts, rx: J('vantaaline').pts },          // (a ?fin=1 page)
  riga: { toome: J('bikernieki').pts, rx: J('bikrxline').pts },          // (a ?riga=1 page)
};
// (node tools/track-heights.mjs rapla,hameenlinna: only those cities, the others kept as they are in the file)
const ONLY = process.argv[2]?.split(',');
const N = 64;
// 64 points evenly along the way (by distance, not by index: the files' steps differ)
function along(pts) {
  const d = [0];
  for (let i = 1; i < pts.length; i++) d.push(d[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = d[d.length - 1], out = [];
  for (let k = 0, i = 0; k < N; k++) {
    const t = (k / (N - 1)) * L;
    while (i < pts.length - 2 && d[i + 1] < t) i++;
    const f = Math.min(1, Math.max(0, (t - d[i]) / ((d[i + 1] - d[i]) || 1)));
    out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f]);
  }
  return out;
}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const OUT = new URL('../src/race/heights.json', import.meta.url);
const out = ONLY ? JSON.parse(readFileSync(OUT)) : {};
for (const [city, laps] of Object.entries(LAPS)) {
  if (ONLY && !ONLY.includes(city)) continue;
  const p = await (await b.newContext({ viewport: { width: 800, height: 500 } })).newPage();
  await p.goto(`http://localhost:5198/?off=100&q=low&trees=old&lite=1${city === 'tartu' ? '' : `&city=${city}${city === 'hameenlinna' || city === 'helsinki' ? '&fin=1' : city === 'riga' ? '&riga=1' : ''}`}`, { timeout: 300000 });
  await p.waitForFunction(() => window.__game?.world?.heightAt, null, { timeout: 600000, polling: 500 });
  for (const [id, pts] of Object.entries(laps)) {
    const pos = along(pts);
    // the map's squares where they are loaded, else its coarse ground (the same ground under a lap to well under a metre;
    // not in Helsinki, whose coarse ground still has the quarry's old rock where Vantaa's kart track is: its squares first)
    if (city === 'helsinki' || city === 'riga') await p.evaluate(async (pos) => { for (let i = 0; i < pos.length; i += 4) await __game.world.loadAround(...pos[i], 60); }, pos);
    const h = await p.evaluate((pos) => pos.map(([x, z]) => __game.world.heightAt(x, z)), pos);
    const lo = Math.min(...h);
    out[`${city}:${id}`] = h.map((v) => Math.round((v - lo) * 10) / 10);
    console.log(city, id, `rise ${(Math.max(...h) - lo).toFixed(1)} m`);
  }
  await p.close();
}
await b.close();
writeFileSync(OUT, JSON.stringify(out) + '\n');
