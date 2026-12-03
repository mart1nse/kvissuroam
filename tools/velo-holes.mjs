// See-through holes round the Pirita velodrome (src/world/tln/velodroom.js; Martin 3 Dec 2026: "there should not be a
// possibility to see anywhere underground unless it is a tunnel"). Draws the ground round the oval from straight above,
// each mesh with its own depth rules, and finds the 0.25 m squares where the map's coarse ground shows (terrain.js
// draws it first under everything, without depth: it is what shows through any hole in the near ground, big pale
// triangles at another height), where nothing is drawn, or where what shows is well under the ground the cars feel.
//   node tools/velo-holes.mjs [out dir] [size m]   (vite on :5173)
// Writes holes.png (grey fine, red coarse ground, black nothing, magenta under the ground, lilac over it: a wall or a
// roof), source.png (which mesh shows: blue the map's ground, green the velodrome's, red the coarse ground), colour.png.
// Exits 1 when a hole is found.
import { createRequire } from 'module';
import fs from 'fs';
import zlib from 'zlib';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '.', SZ = +(process.argv[3] || 256);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 640, height: 400 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5173/?drive&nointro&tln=1&city=tallinn' + (process.env.Q || ''), { timeout: 300000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 300000 });
await p.evaluate(async () => { await __game.world.loadAround(-850, -10, 500); __game.place({ x: -850, z: 50, yaw: 0 }); });
await p.waitForFunction(() => __game.velodroom()?.info().built, null, { timeout: 400000, polling: 1000 });
await p.waitForTimeout(10000);                    // (the holes go into the map's ground a square a call)
const res = await p.evaluate(async (SZ) => {
  const T = await import('/node_modules/.vite/deps/three.js');
  const g = __game, r = g.renderer, S = 0.25, W = Math.round(SZ / S);
  const C = [-849.67, -9.96];
  const rt = new T.WebGLRenderTarget(W, W, { type: T.FloatType, format: T.RGBAFormat });
  const cam = new T.OrthographicCamera(-SZ / 2, SZ / 2, SZ / 2, -SZ / 2, 1, 400);
  cam.position.set(C[0], 300, C[1]); cam.up.set(0, 0, -1); cam.lookAt(C[0], 0, C[1]); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  // only the ground and what lies on it: no cars, trees, sprites, nothing see-through
  const hidden = [], swaps = [], list = [];
  const terr = new Set(); for (const s of g.world.sectors.values()) for (const ch of s.chunks || []) if (ch.mesh) terr.add(ch.mesh);
  let velo = null; g.scene.traverse((o) => { if (o.name === 'velodrome track') velo = o.parent; });
  const inVelo = (o) => { for (let q = o; q; q = q.parent) if (q === velo) return true; return false; };
  g.scene.traverse((o) => {
    if (!o.visible) return;
    const m = o.material, m0 = Array.isArray(m) ? m[0] : m;
    if (o.isSprite || o.isPoints || o.isLine || o.isInstancedMesh || o === g.car?.mesh || (o.isMesh && m0 && (m0.transparent || (m0.depthWrite === false && o.renderOrder !== -8) || m0.colorWrite === false))) { o.visible = false; hidden.push(o); return; }
    if (o.isMesh) list.push(o);
  });
  list.forEach((o, i) => {
    const m0 = Array.isArray(o.material) ? o.material[0] : o.material;
    const h = new T.ShaderMaterial({
      vertexShader: 'varying float wy; void main(){ vec4 w = modelMatrix * vec4(position,1.0); wy = w.y; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: `varying float wy; void main(){ gl_FragColor = vec4(wy, ${o.renderOrder === -8 ? '2.0' : '1.0'}, ${i + 1}.0, 1.0); }`,
    });
    for (const k of ['depthWrite', 'depthTest', 'polygonOffset', 'polygonOffsetFactor', 'polygonOffsetUnits', 'side']) h[k] = m0[k];
    swaps.push([o, o.material]); o.material = h;
  });
  const prevBg = g.scene.background, prevFog = g.scene.fog;
  g.scene.background = null; g.scene.fog = null;
  r.setRenderTarget(rt); r.setClearColor(0x000000, 0); r.clear(); r.render(g.scene, cam);
  const px = new Float32Array(W * W * 4); r.readRenderTargetPixels(rt, 0, 0, W, W, px);
  for (const [o, m] of swaps) o.material = m;
  const rt8 = new T.WebGLRenderTarget(W, W);
  r.setRenderTarget(rt8); r.setClearColor(0x000000, 1); r.clear(); r.render(g.scene, cam);
  const colr = new Uint8Array(W * W * 4); r.readRenderTargetPixels(rt8, 0, 0, W, W, colr);
  r.setRenderTarget(null); g.scene.background = prevBg; g.scene.fog = prevFog;
  for (const o of hidden) o.visible = true;
  rt.dispose(); rt8.dispose();
  // which mesh shows, and its height against the ground the cars feel
  const cnt = new Map(), ids = new Uint8Array(W * W * 3), map = new Uint8Array(W * W), holes = [];
  const nameOf = (o) => { const a = []; for (let q = o; q && a.length < 3; q = q.parent) a.push(q.name || q.type); return a.join(' < ') + (terr.has(o) ? ' [map ground]' : '') + (inVelo(o) ? ' [velo]' : '') + ` v${o.geometry.attributes.position.count} ro${o.renderOrder} ${o.geometry.boundingSphere ? o.geometry.boundingSphere.center.toArray().map(Math.round) + ' r' + Math.round(o.geometry.boundingSphere.radius) : ''}`; };
  for (let j = 0; j < W; j++) {
    for (let i = 0; i < W; i++) {
      const k = j * W + i, q = (W - 1 - j) * W + i, x = C[0] - SZ / 2 + (i + 0.5) * S, z = C[1] + SZ / 2 - (j + 0.5) * S;   // (row 0 at the bottom: +z)
      const n = Math.round(px[k * 4 + 2]), o = list[n - 1];
      if (o) cnt.set(o, (cnt.get(o) || 0) + 1);
      const c = !o ? [0, 0, 0] : o.renderOrder === -8 ? [255, 0, 0] : terr.has(o) ? [50, 90, 255] : inVelo(o) ? [50, 190, 60] : [((n * 97) % 200) + 40, ((n * 57) % 120) + 40, ((n * 31) % 120) + 80];
      ids.set(c, q * 3);
      const h = g.world.heightAt(x, z);
      let m = 0;
      if (px[k * 4 + 1] < 0.5) m = 2;                   // nothing drawn
      else if (px[k * 4 + 1] > 1.5) m = 1;              // the coarse ground: a hole in the near ground
      else if (px[k * 4] < h - 0.35) m = 4;             // what shows is well under the ground
      else if (px[k * 4] > h + 0.6) m = 3;              // something over the ground (a wall, a roof: fine)
      map[q] = m;
      if (m === 1 || m === 2 || m === 4) holes.push([+x.toFixed(2), +z.toFixed(2), m, +(px[k * 4] - h).toFixed(2)]);
    }
  }
  const flip = (a) => { const o = new Uint8Array(W * W * 3); for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) for (let c = 0; c < 3; c++) o[((W - 1 - j) * W + i) * 3 + c] = a[(j * W + i) * 4 + c]; return o; };
  const b64 = (a) => { let s = ''; for (let i = 0; i < a.length; i += 0x8000) s += String.fromCharCode.apply(null, a.subarray(i, i + 0x8000)); return btoa(s); };
  const legend = [...cnt].sort((a, b) => b[1] - a[1]).slice(0, 20).map(([o, c]) => c + ' ' + nameOf(o));
  return { legend, W, map: b64(map), holes, colr: b64(flip(colr)), ids: b64(ids) };
}, SZ);
const { W, holes } = res;
const crcT = []; for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; crcT[n] = c >>> 0; }
const crc = (buf) => { let r = 0xffffffff; for (const v of buf) r = crcT[(r ^ v) & 255] ^ (r >>> 8); return (r ^ 0xffffffff) >>> 0; };
const chunk = (type, data) => { const l = Buffer.alloc(4); l.writeUInt32BE(data.length); const td = Buffer.concat([Buffer.from(type), data]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td)); return Buffer.concat([l, td, c]); };
const png = (file, rgb) => {
  const rw = Buffer.alloc((W * 3 + 1) * W);
  for (let y = 0; y < W; y++) rgb.copy(rw, y * (W * 3 + 1) + 1, y * W * 3, (y + 1) * W * 3);
  const ih = Buffer.alloc(13); ih.writeUInt32BE(W, 0); ih.writeUInt32BE(W, 4); ih[8] = 8; ih[9] = 2;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ih), chunk('IDAT', zlib.deflateSync(rw)), chunk('IEND', Buffer.alloc(0))]));
};
const map = Buffer.from(res.map, 'base64'), COL = [[150, 150, 150], [255, 0, 0], [0, 0, 0], [200, 200, 255], [255, 0, 255]];
const mrgb = Buffer.alloc(W * W * 3); for (let k = 0; k < W * W; k++) mrgb.set(COL[map[k]], k * 3);
png(`${out}/holes.png`, mrgb); png(`${out}/source.png`, Buffer.from(res.ids, 'base64')); png(`${out}/colour.png`, Buffer.from(res.colr, 'base64'));
fs.writeFileSync(`${out}/holes.json`, JSON.stringify(holes));
console.log(res.legend.join('\n'));
const n = (m) => holes.filter((h) => h[2] === m).length;
console.log(`holes: ${n(1)} squares of coarse ground showing, ${n(2)} with nothing drawn, ${n(4)} under the ground (0.25 m squares, ${SZ} m round the oval's middle)`);
await b.close();
process.exit(holes.length ? 1 : 0);
