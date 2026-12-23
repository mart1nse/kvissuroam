// Tartu's hand-made places written down from the game itself, for Blender (tools/tartu/blender/forge.py). Every place that
// builds its boxes, tubes and small shapes with Parts (src/race/landmarks.js) gives them as one merged piece; this takes each
// as it was made (corners, normals, colours, where each shape begins), the ground under it and the map's walls near it.
//   node tools/tartu/forge-dump.mjs <dir> [port=5198] [at=lap|places|list|x,z;x,z...] [from=0] [to=2430] [every=60] [touch] [q=...]
//        [city=parnu|tallinn|rapla]
//     at=lap: along the Toomemägi lap; places: every hand-made place of the Tartu map (the middles and houses its modules name,
//     the fuel stations and the stores), a stop each 150 m or so; list: print those and stop
// Pärnu's and Rapla's places are written down the same way (their modules are in src/world/prn/ and rpl/). Most of them build with the other small
// builder, shapes() of src/world/tln/piritasild.js: that one is served to this page with a few lines more, which note what
// each call made (`calls`: 'box', 'bar', 'post' and their figures), so Blender gets a box as a box and a post as a post.
// Tallinn's too (city=tallinn; at=places: along its drives of tools/freeze-routes.cjs and round its map spots, a stop each 250 m),
// but for what stands within 30 m of the Pirita-Kose lap, which stays as it is.
// <dir>/index.json: [{ key, name, n, s: [sums the game knows it by], marks, ground, env }], <dir>/<key>.f32: positions,
// normals, colours, the walls' triangles. Run it again into the same folder and what is there already stays.
import { createRequire } from 'node:module';
import { createHash } from 'node:crypto';
import { mkdirSync, writeFileSync, existsSync, readFileSync, readdirSync } from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), dir = args[0], opt = (k, d) => { const a = args.find((s) => s.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const port = opt('port', 5198), at = opt('at', 'lap'), touch = args.includes('touch'), city = opt('city', 'tartu'), TLN = city === 'tallinn', OWN = { parnu: 'prn', rapla: 'rpl' }[city], DATA = `public/data/${OWN ? OWN + '/' : TLN ? 'tln/' : ''}`;
const RPL_TOWN = /^(jaama|centre|north|sights|roads)\./;               // (Rapla's town alone: its kart track and supermoto loop stay as they are)
const here = (f) => new URL(`../../${f}`, import.meta.url), P = JSON.parse(readFileSync(here('src/race/track.json'))).pts;
function places() {
  if (TLN) return tallinn();
  const all = [];
  for (const d of OWN ? [`src/world/${OWN}/`] : ['src/world/', 'src/race/']) for (const f of readdirSync(here(d)).filter((n) => n.endsWith('.js') && (city !== 'rapla' || RPL_TOWN.test(n)))) {
    const text = readFileSync(here(d + f), 'utf8');
    if (!/landmarks\.js|streetkit|handbuilt|houseskin|piritasild/.test(text)) continue;
    for (const m of text.matchAll(/\b(?:C|CENTRE|centre|at|AT|MID)\s*[:=]\s*\[\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\s*\]/g)) all.push([+m[1], +m[2]]);
    const x = text.match(/\bCX = (-?[\d.]+), CZ = (-?[\d.]+)/);
    if (x) all.push([+x[1], +x[2]]);
  }
  for (const s of JSON.parse(readFileSync(here(`${DATA}fuel.json`))).st) all.push([s.p[0], s.p[1]]);
  for (const s of JSON.parse(readFileSync(here(`${DATA}stores.json`))).st) all.push([s.p[0], s.p[2]]);
  // one stop for what lies within 150 m, then each time the nearest one not yet seen
  const kept = [];
  for (const q of all) if (Math.hypot(q[0], q[1]) > 5 && !kept.some((k) => Math.hypot(k[0] - q[0], k[1] - q[1]) < 150)) kept.push(q);
  const way = [kept.shift()];
  while (kept.length) { const [x, z] = way.at(-1); let b = 0; kept.forEach((k, i) => { if (Math.hypot(k[0] - x, k[1] - z) < Math.hypot(kept[b][0] - x, kept[b][1] - z)) b = i; }); way.push(...kept.splice(b, 1)); }
  return way;
}
function tallinn() {
  const R = createRequire(import.meta.url)('../freeze-routes.cjs'), kept = [], take = (q) => { if (!kept.some((k) => Math.hypot(k[0] - q[0], k[1] - q[1]) < 250)) kept.push(q); };
  for (const m of readFileSync(here('src/world/tln/spots.js'), 'utf8').matchAll(/\bx: (-?[\d.]+), z: (-?[\d.]+)/g)) take([+m[1], +m[2]]);
  for (const f of readdirSync(here('src/world/tln/')).filter((n) => n.endsWith('.js'))) for (const m of readFileSync(here(`src/world/tln/${f}`), 'utf8').matchAll(/\b(?:C|O|CENTRE|centre|at|MID)\s*[:=]\s*\[\s*(-?\d{3,5}(?:\.\d+)?),\s*(-?\d{2,5}(?:\.\d+)?)\s*\]/g)) take([+m[1], +m[2]]);
  for (const [k, l] of Object.entries(R)) if (k.startsWith('tln')) for (let i = 0; i < l.length; i++) {
    take(l[i]);
    if (i) { const [a, b] = [l[i - 1], l[i]], n = Math.floor(Math.hypot(b[0] - a[0], b[1] - a[1]) / 250); for (let j = 1; j <= n; j++) take([a[0] + (b[0] - a[0]) * j / (n + 1), a[1] + (b[1] - a[1]) * j / (n + 1)]); }
  }
  const way = [kept.shift()];
  while (kept.length) { const [x, z] = way.at(-1); let b = 0; kept.forEach((k, i) => { if (Math.hypot(k[0] - x, k[1] - z) < Math.hypot(kept[b][0] - x, kept[b][1] - z)) b = i; }); way.push(...kept.splice(b, 1)); }
  return way;
}
const LAP = TLN ? JSON.parse(readFileSync(here('src/race/pirita.json'))).pts : [], byLap = (r) => LAP.some(([x, z]) => x > r.lo[0] - 30 && x < r.hi[0] + 30 && z > r.lo[2] - 30 && z < r.hi[2] + 30);
const part = (l) => l.filter((_, i) => i >= +opt('from', 0) && i < +opt('to', l.length));
if (at === 'list') { const l = places(); console.log(l.map((q) => q.map(Math.round).join(',')).join(' '), l.length); process.exit(0); }
const stops = at === 'lap' ? part(P).filter((_, i) => i % +opt('every', 60) === 0) : at === 'places' ? part(places()) : at.split(';').map((s) => s.split(',').map(Number));
mkdirSync(dir, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(touch ? { ...devices['iPhone 13'], viewport: { width: 844, height: 390 }, screen: { width: 844, height: 390 } } : { viewport: { width: 320, height: 180 } });
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.addInitScript(() => {
  window.__rec = [];
  import('/src/race/landmarks.js').then(({ Parts }) => {
    const { put, meshSteps } = Parts.prototype;
    Parts.prototype.put = function (...a) { (this.marks ||= []).push(this.count); return put.apply(this, a); };
    // (mesh(mat) runs the same steps at once, so this sees both)
    Parts.prototype.meshSteps = function* (mat) {
      const n = this.count, marks = this.marks || [], P = this.P.slice(0, n * 3), N = this.N.slice(0, n * 3), C = this.C.slice(0, n * 3);
      this.marks = [];
      const m = yield* meshSteps.call(this, mat);
      // (who asked: the first line of the call's stack outside landmarks.js and the kits' own wrappers)
      const who = new Error().stack.split('\n').slice(2).map((l) => l.match(/src\/([\w/.-]+?)\.js[^:]*:(\d+)/)).filter(Boolean).map((k) => [k[1].replace(/^(race|world)\//, ''), +k[2]]);
      const own = who.find(([f]) => !/landmarks|streetkit|handbuilt|jobs|houseskin/.test(f)) || who[0] || ['?', 0];
      if (m) window.__rec.push({ m, g: m.geometry, P, N, C, raw: C.slice(), marks, n, name: own[0], line: own[1] });
      return m;
    };
    window.__wrapped = performance.now();
  });
  // shapes(): what every call from outside made, and at mesh() the piece with its corners taken apart into triangles
  window.__shapes = (K, pos, col, idx) => {
    const calls = [], F = Math.fround;
    for (const f of ['quad', 'tri', 'wall', 'box', 'bar', 'post', 'flat', 'prism', 'hip', 'gable', 'win']) {
      const make = K[f];
      K[f] = (...a) => { calls.push([f, idx.length, /box|bar|post/.test(f) ? a : null]); return make(...a); };
    }
    const mesh = K.mesh;
    K.mesh = (...a) => {
      const m = mesh(...a);
      if (!m) return m;
      const n = idx.length, P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), nor = m.geometry.attributes.normal.array;
      for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) { P[i * 3 + c] = pos[idx[i] * 3 + c]; N[i * 3 + c] = nor[idx[i] * 3 + c]; C[i * 3 + c] = col[idx[i] * 3 + c]; }
      // the sums the game will know it by (src/world/forge.js `offer`, over its shared corners)
      const s = [0, 0, 0, 0], own = pos.length / 3;
      for (let i = 0; i < own; i++) { const w = ((Math.floor(i / 36) * 40503) & 65535) / 65536 - 0.5; for (let c = 0; c < 3; c++) { s[c] += pos[i * 3 + c] * w; s[3] += col[i * 3 + c] * w; } }
      const who = new Error().stack.split('\n').slice(1).map((l) => l.match(/src\/([\w/.-]+?)\.js[^:]*:(\d+)/)).filter(Boolean).map((k) => [k[1].replace(/^(race|world)\//, ''), +k[2]]).find(([f]) => !/jobs|houseskin/.test(f)) || ['?', 0];
      window.__rec.push({ m, g: m.geometry, P, N, C, marks: calls.map((c) => c[1]), calls: calls.map(([f, , a]) => (a ? [f, ...a] : [f])), sums: { n: own, s }, corner: [...idx], n, name: who[0], line: who[1] });
      return m;
    };
    return K;
  };
});
await p.route('**/world/tln/piritasild.js*', async (r) => {
  const got = await r.fetch(), text = await got.text(), was = 'return { quad, tri, wall, box, bar, post, flat, prism, hip, gable, win, mesh, count }';
  if (!text.includes(was)) console.log('!! piritasild.js: the end of shapes() is not as this tool knows it');
  await r.fulfill({ response: got, body: text.replace(was, `return window.__shapes({ quad, tri, wall, box, bar, post, flat, prism, hip, gable, win, mesh, count }, pos, col, idx)`) });
});
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=${city}&fin=1&forge=0&nogl=1${opt('q', '') ? '&' + opt('q', '') : ''}`);
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__wrapped, null, { timeout: 240000 });
await p.evaluate(() => { const r = __game.renderer; if (r) r.render = () => {}; });      // (nothing is looked at)
// (a place builds as soon as the squares it asks about are in, and what of it stands past them took its height from the
// coarse map: up to 1.6 m off at the Kaubamaja. Here every square within 1100 m is in first, and stays)
await p.evaluate(() => { const W = __game.world, u = W.update; W.update = function (x, z, load, keep, ...r) { return u.call(this, x, z, load, 1500, ...r); }; });
await p.waitForTimeout(3000);
const index = existsSync(`${dir}/index.json`) ? JSON.parse(readFileSync(`${dir}/index.json`)) : [], have = new Set(index.map((e) => e.key));
let left = 0;
for (const [x, z] of stops) {
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 1100); __game.place({ x, z, yaw: 0 }); }, [x, z]);
  for (let k = 0, calm = 0; k < 40 && calm < 2; k++) { await p.waitForTimeout(350); calm = await p.evaluate(() => { __game.jobs.drain(); return __game.world.pending() === 0 && !__game.jobs.pending; }) ? calm + 1 : 0; }
  const got = await p.evaluate(async () => {
    const W = __game.world, scene = __game.scene, out = [], held = [];
    const inScene = (o) => { for (; o; o = o.parent) if (o === scene) return true; return false; };
    const b64 = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
    for (const r of window.__rec) {
      if (r.done) continue;
      const { m, g, P, N, C, n } = r, why = !inScene(m) ? 'not in the scene' : m.geometry !== g ? 'another geometry now' : !m.material || Array.isArray(m.material) || !m.material.isMeshLambertMaterial && !m.material.isMeshStandardMaterial ? `material ${m.material?.type}` : m.material.transparent ? 'see-through' : g.attributes.position.usage !== 35044 ? 'moves' : null;
      if (why === 'not in the scene' && !r.wait) { r.wait = 1; held.push(r); continue; }
      // (only with the map in under all of it: what was built as the page opened waits for a stop near it)
      if (!why) {
        g.boundingBox || g.computeBoundingBox(); m.updateWorldMatrix(true, false);
        const w = g.boundingBox.clone().applyMatrix4(m.matrixWorld);
        let inn = true;
        for (let i = 0; i <= 4 && inn; i++) for (let j = 0; j <= 4 && inn; j++) inn = W.ready(w.min.x + (w.max.x - w.min.x) * i / 4, w.min.z + (w.max.z - w.min.z) * j / 4);
        if (!inn) continue;
      }
      r.done = true;
      let moved = false;
      const now = g.attributes.position.array;
      if (!why && now) for (let i = 0; i < P.length; i += 97) if (now[r.corner ? r.corner[Math.floor(i / 3)] * 3 + i % 3 : i] !== P[i]) { moved = true; break; }
      const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
      for (let i = 0; i < P.length; i++) { const k = i % 3; if (P[i] < lo[k]) lo[k] = P[i]; if (P[i] > hi[k]) hi[k] = P[i]; }
      const L0 = [...lo], L1 = [...hi];
      m.updateWorldMatrix(true, false);
      const e = m.matrixWorld.elements, plain = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1].every((v, i) => Math.abs(e[i] - v) < 1e-9);
      // (turned and set down as a whole, a mesh of its own: written down with its place, its corners as it has them)
      const len = (i) => Math.hypot(e[i], e[i + 1], e[i + 2]), rigid = Math.abs(len(0) - len(4)) < 1e-3 && Math.abs(len(8) - len(4)) < 1e-3 && e[5] > 0.999 * len(4) && !m.isInstancedMesh;
      if (!plain && rigid) for (const [box, side] of [[lo, 0], [hi, 1]]) box.splice(0, 3, ...[0, 1, 2].map((k) => { const all = [0, 1, 2, 3, 4, 5, 6, 7].map((c) => { const q = [c & 1 ? L1[0] : L0[0], c & 2 ? L1[1] : L0[1], c & 4 ? L1[2] : L0[2]]; return e[k] * q[0] + e[k + 4] * q[1] + e[k + 8] * q[2] + e[k + 12]; }); return side ? Math.max(...all) : Math.min(...all); }));
      const rec = { name: r.name, line: r.line, n, marks: r.marks, lo, hi, why: why || (moved ? 'moved' : plain || rigid ? null : 'placed'), matrix: plain ? null : e.map((v) => +v.toFixed(7)), grain: m.material?.userData?.grain || null, side: m.material?.side };
      if (!rec.why) {
        // (the card's colours may be slim ones, four 16-bit figures a corner: src/world/slim.js)
        const c4 = g.attributes.color, slim = c4 && (c4.itemSize !== 3 || !(c4.array instanceof Float32Array));
        let col = c4 ? (slim ? Float32Array.from({ length: c4.count * 3 }, (_, i) => c4.getComponent((i / 3) | 0, i % 3)) : c4.array) : C;
        if (r.corner) { const all = col; col = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) col[i] = all[r.corner[Math.floor(i / 3)] * 3 + i % 3]; rec.calls = r.calls; rec.sums = r.sums; }
        else {
          // (a city whose colours are softened as a piece is added: the sums are of the colours it was made with)
          let off = false; for (let i = 0; i < col.length && !off; i += 31) off = Math.abs(col[i] - r.raw[i]) > 2e-5;
          if (off) { const s = [0, 0, 0, 0]; for (let i = 0; i < n; i++) { const w = ((Math.floor(i / 36) * 40503) & 65535) / 65536 - 0.5; for (let c = 0; c < 3; c++) { s[c] += P[i * 3 + c] * w; s[3] += r.raw[i * 3 + c] * w; } } rec.sums = { n, s }; }
        }
        // the ground under it, half a metre apart (a metre where it is wide)
        const st = Math.max(hi[0] - lo[0], hi[2] - lo[2]) > 260 ? 2 : Math.max(hi[0] - lo[0], hi[2] - lo[2]) > 90 ? 1 : 0.5, x0 = Math.floor(lo[0]) - 2, z0 = Math.floor(lo[2]) - 2;
        const nx = Math.ceil((hi[0] + 2 - x0) / st) + 1, nz = Math.ceil((hi[2] + 2 - z0) / st) + 1;
        if (nx * nz < 1.2e6) { const H = new Float32Array(nx * nz); for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) H[j * nx + i] = W.heightAt(x0 + i * st, z0 + j * st); rec.ground = [x0, z0, st, nx, nz]; rec.H = b64(H); }
        // the map's houses within its box (their walls and roofs as the squares keep them)
        // (but for a house a place has hidden or cut to model it itself: the white house on Kuperjanovi's corner lost its rounded corner's
        // windows behind the map's own square one, 23 Dec 2026; the same choice of an entry as buildingGeometrySteps in src/world/scenery.js)
        const T = [], gone = (s) => {
          const key = `${s.sx}_${s.sz}`, own = s.vec?.colours || [], hand = W.walls?.sectors?.[key] || [], extra = W.walls?.extra?.[key] || {}, by = new Map(), { nv, buf, offset } = s.buildings;
          const add = (l, i, e) => { const at = by.get(l[i]) || []; by.set(l[i], at); at.push({ x: l[i + 1] * 0.1, z: l[i + 2] * 0.1, ...e }); };
          for (let i = 0; i < hand.length; i += 4) add(hand, i, extra[i / 4]);
          for (let i = 0; i < own.length; i += 4) if (!(by.get(own[i]) || []).some((e) => Math.hypot(e.x - own[i + 1] * 0.1, e.z - own[i + 2] * 0.1) < 30)) add(own, i, {});
          const kind = new Uint8Array(buf, offset + nv * 12, nv), base = new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15));
          return (t, q) => {
            const x = (q[0] + q[3] + q[6]) * 0.05 / 3, z = (q[2] + q[5] + q[8]) * 0.05 / 3;
            let e = null, best = 1e18;
            for (const k of by.get(base[t]) || []) { const d = (k.x - x) ** 2 + (k.z - z) ** 2; if (d < best && !(k.reach && d > k.reach * k.reach)) { best = d; e = k; } }
            return !!e && !!(e.hide || e.cut?.(s.x0 + x, s.z0 + z, Math.max(q[1], q[4], q[7]) * 0.01, Math.min(q[1], q[4], q[7]) * 0.01, kind[t]));
          };
        };
        for (const s of W.sectors.values()) {
          if (!s.buildings?.nv || s.x1 < lo[0] - 1 || s.x0 > hi[0] + 1 || s.z1 < lo[2] - 1 || s.z0 > hi[2] + 1) continue;
          const { nv, buf, offset } = s.buildings, q = new Int16Array(buf.slice(offset, offset + nv * 6));
          const x0 = (lo[0] - 1 - s.x0) / 0.05, x1 = (hi[0] + 1 - s.x0) / 0.05, z0 = (lo[2] - 1 - s.z0) / 0.05, z1 = (hi[2] + 1 - s.z0) / 0.05;
          for (let t = 0; t < nv * 3; t += 9) {
            if (Math.max(q[t], q[t + 3], q[t + 6]) < x0 || Math.min(q[t], q[t + 3], q[t + 6]) > x1 || Math.max(q[t + 2], q[t + 5], q[t + 8]) < z0 || Math.min(q[t + 2], q[t + 5], q[t + 8]) > z1) continue;
            if ((s.goneOf ||= gone(s))(t / 3, q.subarray(t, t + 9))) continue;
            for (let c = 0; c < 9; c += 3) T.push(s.x0 + q[t + c] * 0.05, q[t + c + 1] * 0.01, s.z0 + q[t + c + 2] * 0.05);
          }
        }
        rec.env = T.length / 9;
        rec.data = [P, N, col, new Float32Array(T)].map(b64);
      }
      out.push(rec);
    }
    return out;
  });
  for (const r of got) {
    const { data, H, ...e } = r;
    if (!r.why && byLap(r)) r.why = 'by the lap';
    if (r.why) { left++; console.log(`   left out: ${r.name}:${r.line} ${r.n} corners, ${r.why}`); continue; }
    const bufs = data.map((s) => Buffer.from(s, 'base64'));
    e.key = `${r.name.replace(/\W+/g, '-')}-${createHash('sha1').update(bufs[0]).update(bufs[2]).digest('hex').slice(0, 8)}`;
    if (have.has(e.key)) continue;
    have.add(e.key); index.push(e);
    writeFileSync(`${dir}/${e.key}.f32`, Buffer.concat([...bufs, H ? Buffer.from(H, 'base64') : Buffer.alloc(0)]));
    console.log(`${e.key.padEnd(34)} ${r.marks.length} shapes, ${r.n / 3} triangles, ${r.env} of walls${r.grain ? `, ${r.grain}` : ''}`);
  }
  writeFileSync(`${dir}/index.json`, JSON.stringify(index));
}
const never = await p.evaluate(() => window.__rec.filter((r) => !r.done).map((r) => `${r.name}:${r.line} ${r.n}`));
if (never.length) console.log('never with the map under it (visit it): ' + never.join(', '));
console.log(`${index.length} pieces, ${Math.round(index.reduce((s, e) => s + e.n, 0) / 3000)} thousand triangles; ${left} left out`);
await b.close();
