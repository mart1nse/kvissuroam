// Pictures of Tartu's old centre and Karlova from a driver's place, with what a frame draws:
//   node tools/tartu/house-shots.mjs <out dir> [q=<extra query>] [city=tallinn] [phone] [names...]   (dev server on :5198; software drawing, slow)
// Each view names a point: the camera stands on the nearest street there, over its right half, 1.6 m up, looking along it
// (`turn` the other way, `look` degrees to the side, `up` metres higher). A view of one's own: anne:3113,3042 or anne:3113,3042,t30 (turned, 30 degrees). q=toome=0 the page without the preview.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
export const VIEWS = {
  magasini: { p: [1350, 2560] }, magasini2: { p: [1360, 2600], turn: 1 }, munga: { p: [1400, 2650] }, munga2: { p: [1290, 2690], turn: 1 },
  ruutli: { p: [1375, 2700] }, ruutli2: { p: [1395, 2790], turn: 1 }, kompanii: { p: [1450, 2700] }, kompanii2: { p: [1500, 2640], turn: 1 }, gildi: { p: [1400, 2680] },
  kuutri: { p: [1400, 2745] }, ulikooli: { p: [1307, 2785] }, ulikooli2: { p: [1360, 2865], turn: 1 }, vanemuise: { p: [1476, 3030] }, pepleri: { p: [1560, 3090] }, kuuni: { p: [1470, 2900] }, plats: { p: [1480, 2825] }, vabaduse: { p: [1560, 2800] },
  tahe: { p: [1700, 3900] }, tahe2: { p: [1840, 4300], turn: 1 }, kesk: { p: [1640, 4300] }, kesk2: { p: [1600, 4100], turn: 1 }, linda: { p: [1800, 4100] },
  salme: { p: [2050, 4200] }, eha: { p: [1700, 4000] }, lootuse: { p: [1700, 4150] }, kuu: { p: [1750, 4300] }, vaba: { p: [1750, 4400] }, sobra: { p: [1850, 4530] }, alevi: { p: [2100, 4000] },
};
const args = process.argv.slice(2), out = args.shift();
mkdirSync(out, { recursive: true });
const q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const city = (args.find((a) => a.startsWith('city=')) || 'city=tartu').slice(5), names = args.filter((a) => !/^(q|city)=/.test(a) && a !== 'phone');
const SIZE = phone ? { width: 844, height: 390 } : { width: 1280, height: 720 }, TINY = { width: 320, height: 180 };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage(phone ? { viewport: TINY, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: TINY, deviceScaleFactor: +process.env.DPR || 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) console.log('CONSOLE', m.text().slice(0, 900)); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&fin=1&city=${city}&paint=1${q ? '&' + q : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(3000);
for (const name of names.length ? names : Object.keys(VIEWS)) {
  const n = name.match(/^(?:(\w+):)?(-?[\d.]+),(-?[\d.]+)(?:,(t)?(-?\d+)?)?$/), V = n ? { p: [+n[2], +n[3]], turn: n[4] ? 1 : 0, look: +n[5] || 0 } : VIEWS[name];
  if (!V) { console.log('no view', name); continue; }
  const cam = await p.evaluate(async (V) => {
    const W = __game.world;
    await W.loadAround(V.p[0], V.p[1], 300);
    let best = 1e9, a = null, d = null, w = 6, nm = '';
    // (a square past the first map brings its own streets: Tallinn's ring)
    for (const r of [...W.vectors.roads, ...[...W.sectors.values()].flatMap((s) => s.vec?.roads || [])]) {
      if (!/Tänav|Tee|maantee|Põhi|Tugi|Kõrval/i.test(r.type) || r.e) continue;
      for (let i = 1; i < r.pts.length; i++) {
        const [ax, az] = r.pts[i - 1], [bx, bz] = r.pts[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz) || 1;
        const u = Math.max(0, Math.min(1, ((V.p[0] - ax) * dx + (V.p[1] - az) * dz) / l / l)), px = ax + dx * u, pz = az + dz * u, D = Math.hypot(px - V.p[0], pz - V.p[1]);
        if (D < best) { best = D; a = [px, pz]; d = [dx / l, dz / l]; w = r.w; nm = r.name; }
      }
    }
    if (V.turn) d = [-d[0], -d[1]];
    const y = 1.6 + (V.up || 0), e = [a[0] - d[1] * w * 0.22, y, a[1] + d[0] * w * 0.22];
    const g = (V.look || 0) * Math.PI / 180, lx = d[0] * Math.cos(g) - d[1] * Math.sin(g), lz = d[1] * Math.cos(g) + d[0] * Math.sin(g);
    const t = [e[0] + lx * 30, 2.6 + (V.up || 0) * 0.4, e[2] + lz * 30];
    __game.place({ x: e[0], z: e[2], yaw: Math.atan2(t[0] - e[0], -(t[2] - e[2])) });
    return { e, t, nm };
  }, V);
  // (till what stands there is in: the picture kept tiny meanwhile, software drawing is what takes the time)
  let was = -1;
  for (let k = 0, same = 0; k < 60 && same < 4; k++) {
    await p.waitForTimeout(700);
    const n = await p.evaluate(async () => { const i = __game.renderer.info, { jobs } = await import('/src/jobs.js'); if (jobs.pending > 0 || (__game.hmlParts?.()?.state ?? 2) !== 2) return -2; return i.memory.geometries * 1000 + i.memory.textures; });
    if (n === was && n > 0) same++; else { same = 0; was = n; }
  }
  await p.evaluate(({ e, t }) => { const h = (x, z) => __game.world.heightAt(x, z); window.__cam = [e[0], h(e[0], e[2]) + e[1], e[2], t[0], h(e[0], e[2]) + t[1], t[2], 62]; const c = __game.car, l = Math.hypot(t[0] - e[0], t[2] - e[2]); c.x -= (t[0] - e[0]) / l * 16; c.z -= (t[2] - e[2]) / l * 16; }, cam);      // (the car behind the camera: what is set on the houses goes by where it is)
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.setViewportSize(SIZE);
  await p.waitForTimeout(3000);
  const r = await p.evaluate(() => { const i = __game.renderer.info; return [i.render.calls, Math.round(i.render.triangles / 1000), i.programs.length]; });
  await p.screenshot({ path: `${out}/${n?.[1] || name}.jpg`, type: 'jpeg', quality: 88, timeout: 180000 });
  await p.setViewportSize(TINY);
  console.log(name.padEnd(9), cam.nm, r[0], 'pieces', r[1], 'thousand triangles', r[2], 'programs', cam.e.map((v) => +v.toFixed(1)).join(','), await p.evaluate(() => JSON.stringify(__game.hmlParts?.() || '')));
}
if (process.env.SKINNED) console.log('SKINNED', await p.evaluate(async () => { const m = await import('/src/world/houseskin.js'); return JSON.stringify(m.skinned.map((s) => [Math.round(s.x), Math.round(s.z), s.r])); }));
await b.close();
