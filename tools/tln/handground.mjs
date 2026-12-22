// The ground Tallinn's hand-made places lay and paint themselves (their own walks, islands, car parks and kerbs), written down
// from the running game, so that the city's pavements and kerbs (tools/tln/pave.py) are not laid over them a second time.
//   node tools/tln/handground.mjs <cells.json> [port=5198] [at=x,z;x,z] [list=1]      then: python3 tools/tln/handground.py <cells.json> ...
// Each stop: the car set down there, the map 500 m round and the places in, then every flat piece of a place's within 40 cm over
// the ground (not the map's own, nor the roads' paint, marks, shadows and lamps) as the metres of a 1 m grid it covers. list=1: which pieces it
// found, and nothing written.
import { createRequire } from 'node:module';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const opt = (k, d) => { const a = process.argv.find((s) => s.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const STOPS = '-6397,1166;-6150,1290;-6590,1290;-5245,2000;-5275,2060;-6900,4200;-11150,4300;-9180,8330;-9640,150;-9560,60;-3680,4215;-3380,4370;-3540,4205;-2600,5230;-9142,5441;-7100,-950;-2135,2124;-2400,4700';
const out = process.argv[2], R = 420;
const stops = opt('at', STOPS).split(';').map((s) => s.split(',').map(Number));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${opt('port', 5198)}/?drive&nointro&city=tallinn&fin=1&forge=0&pave=0&houses=0&xmas=0&nogl=1`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { const r = __game.renderer; if (r) r.render = () => {}; });
const all = existsSync(out) ? JSON.parse(readFileSync(out)) : {};
for (const [x, z] of stops) {
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 600); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  for (let k = 0, calm = 0; k < 40 && calm < 3; k++) { await p.waitForTimeout(350); calm = await p.evaluate(() => { __game.jobs.drain(); return __game.world.pending() === 0 && !__game.jobs.pending; }) ? calm + 1 : 0; }
  const got = await p.evaluate(([cx, cz, R]) => {
    const W = __game.world, found = [], cells = new Set(), V = __game.car.pos ? new __game.car.pos.constructor() : null;
    const NOT = /pavement|terrain|ground|sector|mark|halo|shadow|line|tyre|leaf|water|mist|cloud|ray|grass blades|occlusion/i, GROUND = new Map();
    __game.scene.traverse((m) => {
      if (!m.isMesh || m.isInstancedMesh || !m.geometry?.attributes?.position || !m.geometry.attributes.position.array) return;
      const mat = Array.isArray(m.material) ? m.material[0] : m.material;
      if (!mat || mat.transparent || mat.blending !== 1 || mat.isMeshStandardMaterial) return;
      if (mat.polygonOffset && !mat.map && [0xdedbe6, 0xe6cf78, 0xf2c21b].includes(mat.color?.getHex())) return;      // (the roads' own paint: roads.js, props.js, busstops.js)
      if (!GROUND.has(mat)) GROUND.set(mat, /uMask|uRoad/.test(String(mat.onBeforeCompile)));    // (the map's own ground)
      if (GROUND.get(mat)) return;
      for (let o = m; o; o = o.parent) if (NOT.test(o.name) || o.userData.remoteCar || o === __game.car.object) return;
      const g = m.geometry, pos = g.attributes.position, ix = g.index, n = ix ? ix.count : pos.count;
      m.updateWorldMatrix(true, false);
      g.boundingSphere || g.computeBoundingSphere();
      const c = g.boundingSphere.center.clone().applyMatrix4(m.matrixWorld);
      if (Math.hypot(c.x - cx, c.z - cz) > R + g.boundingSphere.radius || g.boundingSphere.radius > 2000) return;
      const P = [c.clone(), c.clone(), c.clone()];
      let area = 0; const mine = [];
      for (let i = 0; i < n; i += 3) {
        for (let k = 0; k < 3; k++) P[k].fromBufferAttribute(pos, ix ? ix.getX(i + k) : i + k).applyMatrix4(m.matrixWorld);
        const [a, b, d] = P, ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, wx = d.x - a.x, wy = d.y - a.y, wz = d.z - a.z;
        const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.hypot(nx, ny, nz);
        if (l < 1e-4 || Math.abs(ny) < 0.9 * l) continue;
        const mx = (a.x + b.x + d.x) / 3, mz = (a.z + b.z + d.z) / 3, up = (a.y + b.y + d.y) / 3 - W.heightAt(mx, mz);
        if (up < -0.1 || up > 0.4 || Math.abs(mx - cx) > R || Math.abs(mz - cz) > R) continue;
        area += l / 2;
        // (the triangle's cells: points over it, half a metre apart)
        const e = Math.max(1, Math.ceil(Math.max(Math.hypot(ux, uz), Math.hypot(wx, wz), Math.hypot(ux - wx, uz - wz)) / 0.6));
        for (let s = 0; s <= e; s++) for (let t = 0; t <= e - s; t++) mine.push(`${Math.floor(a.x + (ux * s + wx * t) / e)},${Math.floor(a.z + (uz * s + wz * t) / e)}`);
      }
      if (area < 4) return;
      let name = ''; for (let o = m; o && o !== __game.scene; o = o.parent) name = `${o.name || o.type}/${name}`;
      found.push([name.slice(0, 60), mat.name || mat.type.replace('Mesh', '').replace('Material', ''), mat.polygonOffset ? 'laid' : '', Math.round(area), Math.round(c.x), Math.round(c.z)]);
      for (const k of mine) cells.add(k);
    });
    return { found, cells: [...cells] };
  }, [x, z, R]);
  console.log(`${x},${z}: ${got.cells.length} m2`);
  if (opt('list', '')) for (const f of got.found.sort((a, b) => b[3] - a[3]).slice(0, 14)) console.log('   ', f.join(' | '));
  else { all[`${x},${z}`] = got.cells; writeFileSync(out, JSON.stringify(all)); }
}
await b.close();
