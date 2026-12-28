// Two surfaces in one place flicker: the card picks another of the two from pixel to pixel and from frame to frame. A hall one drives into is put
// together from files that know nothing of one another (its outside, its shell, its inside, the map's own walls, the stones before its door), so what
// is clean in each of them can lie in the plane of a neighbour, most of all in a doorway (Martin, 28 Dec 2026, coming out of the Old Prison beside
// Häme Castle: "flickering here ... have seen some flickering in other insides too"). This goes to every hall in the running game, takes all that is
// drawn round it as it stands there and says which faces lie in one another, where, and which of the two files each is from.
//   node --import ./tools/draw-nothing.mjs tools/same-place.mjs [city=helsinki|hameenlinna|tallinn|parnu|rapla|riga|tartu] [hall ...] [port=5198] [mend] [all]
// (dev server; a page a city, some 10 to 20 s a hall. all: those that nobody sees flicker too, of one colour and kind or 3 to 6 mm apart. One file alone, without a page:
// tools/coplanar.mjs)
// A hall's own surfaces stand 8 mm nearer than they are (NEARER in src/world/halllight.js), so an inside lies before the outside's face in the same place by itself. What is
// left is two faces of one file, and `mend` puts those right in the file (tools/apart.mjs), some seconds a hall: after every bake of a hall or of the house round it, or the
// new file has them again. No light has to be baked anew for it.
import { readFileSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { apart, fileOf } from './apart.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1);
const CITY = opt('city', 'tartu'), MAP = { helsinki: 'hel', hameenlinna: 'hml', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', riga: 'riga' }[CITY];
const DIR = new URL(MAP ? `../src/world/${MAP}/halls/` : '../src/world/tartu/', import.meta.url), read = (n) => JSON.parse(readFileSync(new URL(MAP ? `${n}.json` : `${n}plan.json`, DIR)));
const ALL = MAP ? readdirSync(DIR).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)) : [...readFileSync(new URL('malls.js', DIR), 'utf8').matchAll(/from '\.\/(\w+)plan\.json'/g)].map((m) => m[1]);
const names = args.filter((a) => ALL.includes(a)), LIST = names.length ? names : ALL;

/** In the page: every pair of faces round one hall that lie in one plane over one another, seen from somewhere, by the two pieces they belong to. */
function look({ PLAN, GAP, every }) {
  const O = PLAN.o, C = Math.cos(PLAN.yaw), S = Math.sin(PLAN.yaw), U = [...PLAN.hide.map((q) => q[0]), ...PLAN.doors.map((d) => d.a[0])], V = [...PLAN.hide.map((q) => q[1]), ...PLAN.doors.map((d) => d.a[1])];
  const u0 = Math.min(...U) - 3, u1 = Math.max(...U) + 3, v0 = Math.min(...V) - 3, v1 = Math.max(...V) + 3, floor = Math.min(...(PLAN.doors.length ? PLAN.doors.map((d) => d.y) : PLAN.floors.map((f) => (typeof f.y === 'number' ? f.y : 1e9)))) - 1.5, top = floor + 40;
  const cx = (u0 + u1) / 2, cz = (v0 + v1) / 2, X = O[0] + cx * C + cz * S, Z = O[1] - cx * S + cz * C, R = Math.hypot(u1 - u0, v1 - v0) / 2;
  const F = [], pieces = [], col = [0, 0, 0], v = new Float64Array(9);
  // ---- all that stands there, as triangles in the hall's own frame
  __game.scene.updateMatrixWorld();
  __game.scene.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position || o.userData.shadowOnly || o.count === 0) return;
    for (let p = o; p; p = p.parent) if (!p.visible && !(p === o && o.userData.within)) return;
    const g = o.geometry, P = g.attributes.position, K = g.attributes.color, I = g.index, mats = Array.isArray(o.material) ? o.material : [o.material];
    if (!P.array && !P.data?.array) return;
    if (mats[0].depthTest === false || mats[0].colorWrite === false || mats[0].isShaderMaterial) return;
    if (!g.boundingSphere) g.computeBoundingSphere();
    const n = o.isInstancedMesh ? o.count : 1; if (o.isInstancedMesh && !o.instanceMatrix?.array) return;
    const id = pieces.length; let any = false;
    const from = g.drawRange.start, to = Math.min(I ? I.count : P.count, from + g.drawRange.count);
    if (I && !I.array) return;
    const M = o.matrixWorld.clone();
    for (let c = 0; c < n; c++) {
      if (o.isInstancedMesh) { o.getMatrixAt(c, M); M.premultiply(o.matrixWorld); }
      const e = M.elements, b = g.boundingSphere, k = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10]));
      const bx = e[0] * b.center.x + e[4] * b.center.y + e[8] * b.center.z + e[12], bz = e[2] * b.center.x + e[6] * b.center.y + e[10] * b.center.z + e[14];
      if (!(b.radius > 0) || Math.hypot(bx - X, bz - Z) > b.radius * k + R) { if (b.radius > 0) continue; }
      for (let t = from; t + 2 < to; t += 3) {
        let ulo = 1e9, uhi = -1e9, vlo = 1e9, vhi = -1e9, ylo = 1e9, yhi = -1e9; col[0] = col[1] = col[2] = 0;
        for (let q = 0; q < 3; q++) {
          const i = I ? I.getX(t + q) : t + q, x = P.getX(i), y = P.getY(i), z = P.getZ(i), wx = e[0] * x + e[4] * y + e[8] * z + e[12] - O[0], wy = e[1] * x + e[5] * y + e[9] * z + e[13], wz = e[2] * x + e[6] * y + e[10] * z + e[14] - O[1];
          const a = wx * C - wz * S, d = wx * S + wz * C; v[q * 3] = a; v[q * 3 + 1] = wy; v[q * 3 + 2] = d;
          ulo = Math.min(ulo, a); uhi = Math.max(uhi, a); vlo = Math.min(vlo, d); vhi = Math.max(vhi, d); ylo = Math.min(ylo, wy); yhi = Math.max(yhi, wy);
          if (K) { col[0] += K.getX(i) / 3; col[1] += K.getY(i) / 3; col[2] += K.getZ(i) / 3; } else col[0] = col[1] = col[2] = 1;
        }
        if (ulo > u1 || uhi < u0 || vlo > v1 || vhi < v0 || ylo > top || yhi < floor || uhi - ulo > 80 || vhi - vlo > 80) continue;
        const ax = v[3] - v[0], ay = v[4] - v[1], az = v[5] - v[2], bx_ = v[6] - v[0], by = v[7] - v[1], bz_ = v[8] - v[2], nx = ay * bz_ - az * by, ny = az * bx_ - ax * bz_, nz = ax * by - ay * bx_, l = Math.hypot(nx, ny, nz);
        if (l < 0.004) continue;
        const s = e[0] * (e[5] * e[10] - e[6] * e[9]) - e[4] * (e[1] * e[10] - e[2] * e[9]) + e[8] * (e[1] * e[6] - e[2] * e[5]) < 0 ? -1 : 1;
        F.push({ m: id, t: t / 3, v: v.slice(), n: [nx / l * s, ny / l * s, nz / l * s], d: (nx * v[0] + ny * v[1] + nz * v[2]) / l * s, lo: [ulo, ylo, vlo], hi: [uhi, yhi, vhi], c: [...col] }); any = true;
      }
    }
    const m = mats[0], w = o.userData;
    let up = o.name; for (let p = o.parent; !up && p; p = p.parent) up = p.name; 
    pieces.push({ name: `${up || o.type}${o.name ? '' : ' (' + (m.name || m.type) + ')'}`, any, two: m.side === 2, back: m.side === 1, off: m.polygonOffset ? m.polygonOffsetFactor * 100 + m.polygonOffsetUnits : 0, near: w.beyond || 0, far: w.within || 1e9, mat: m.uuid, lift: m.customProgramCacheKey() === 'hall light' ? 0.008 : 0, count: [P.count, (I ? I.count : P.count) / 3], file: !o.isInstancedMesh && m.userData.pastel ? o.name : null, frame: o.matrixWorld.elements.map((q) => q.toFixed(3)).join(), clear: m.transparent, basic: m.isMeshBasicMaterial, added: m.transparent && !m.depthWrite });
  });
  // ---- by cells of a metre
  const cell = (a, b, c) => (a + 600) * 4e6 + (b + 600) * 2e3 + c + 600, CELLS = new Map(), clip = (f, k) => [Math.max([u0 - 1, floor - 1, v0 - 1][k], f.lo[k]), Math.min([u1 + 1, top + 1, v1 + 1][k], f.hi[k])];
  const over = (f, fn) => { const [a, A] = clip(f, 0), [b, B] = clip(f, 1), [c, D] = clip(f, 2); for (let i = Math.floor(a - 0.01); i <= A + 0.01; i++) for (let j = Math.floor(b - 0.01); j <= B + 0.01; j++) for (let k = Math.floor(c - 0.01); k <= D + 0.01; k++) fn(cell(i, j, k), i, j, k); };
  F.forEach((f, i) => { const N = f.n; over(f, (key, a, b, c) => {
    const m = N[0] * (a + 0.5) + N[1] * (b + 0.5) + N[2] * (c + 0.5) - f.d; if (Math.abs(m) > (Math.abs(N[0]) + Math.abs(N[1]) + Math.abs(N[2])) * 0.5 + 0.02) return;
    const l = CELLS.get(key); if (l) l.push(i); else CELLS.set(key, [i]); }); });
  // (is it seen from anywhere: a way of 2 m out of it that nothing stands in)
  const DIRS = []; for (let i = 0; i < 60; i++) { const y = 1 - (i + 0.5) / 30, r = Math.sqrt(1 - y * y), a = i * 2.39996; DIRS.push([r * Math.cos(a), y, r * Math.sin(a)]); }
  const free = (p, d, far) => {
    const seen = new Set();
    for (let t = 0; t <= far; t += 0.35) {
      const l = CELLS.get(cell(Math.floor(p[0] + d[0] * t), Math.floor(p[1] + d[1] * t), Math.floor(p[2] + d[2] * t))); if (!l) continue;
      for (const i of l) {
        if (seen.has(i)) continue; seen.add(i);
        const f = F[i], q = pieces[f.m], k = f.n[0] * d[0] + f.n[1] * d[1] + f.n[2] * d[2]; if (Math.abs(k) < 1e-5 || q.clear || q.near) continue;
        const s = (f.d - f.n[0] * p[0] - f.n[1] * p[1] - f.n[2] * p[2]) / k; if (s < 0 || s > far) continue;
        // (looked at from the far end back towards p: one-sided faces turned away from there hide nothing)
        if (!q.two && (q.back ? k < 0 : k > 0)) continue;
        const h = [p[0] + d[0] * s, p[1] + d[1] * s, p[2] + d[2] * s], w = f.v; let a = 0;
        for (let e = 0; e < 3; e++) { const x = e * 3, y = ((e + 1) % 3) * 3, ex = w[y] - w[x], ey = w[y + 1] - w[x + 1], ez = w[y + 2] - w[x + 2], hx = h[0] - w[x], hy = h[1] - w[x + 1], hz = h[2] - w[x + 2]; const g = (ey * hz - ez * hy) * f.n[0] + (ez * hx - ex * hz) * f.n[1] + (ex * hy - ey * hx) * f.n[2]; a |= g >= 0 ? 1 : 2; }
        if (a !== 3) return false;
      }
    }
    return true;
  };
  const cut = (a, b) => { let p = a; for (let i = 0; i < 3 && p.length; i++) { const [x0, y0] = b[i], [x1, y1] = b[(i + 1) % 3], side = (q) => (x1 - x0) * (q[1] - y0) - (y1 - y0) * (q[0] - x0), out = []; for (let k = 0; k < p.length; k++) { const s = p[k], e = p[(k + 1) % p.length], a_ = side(s), b_ = side(e); if (a_ >= 0) out.push(s); if (a_ * b_ < 0) { const t = a_ / (a_ - b_); out.push([s[0] + (e[0] - s[0]) * t, s[1] + (e[1] - s[1]) * t]); } } p = out; } return p; };
  const turn = (t) => ((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) < 0 ? [t[0], t[2], t[1]] : t);
  const hits = new Map(), done = new Set(), own = [];
  for (const l of CELLS.values()) for (let x = 0; x < l.length; x++) for (let y = x + 1; y < l.length; y++) {
    const f = F[l[x]], g = F[l[y]], A = pieces[f.m], B = pieces[g.m], same = f.n[0] * g.n[0] + f.n[1] * g.n[1] + f.n[2] * g.n[2];
    if (Math.abs(same) < 0.9998) continue;
    if (same < 0 && !A.two && !B.two && !A.back && !B.back) continue;                   // (back to back: from either side one of them is not drawn)
    if (A.off !== B.off || A.near >= B.far || B.near >= A.far || (A.added && B.added)) continue;
    let far = 0; for (let k = 0; k < 9; k += 3) far = Math.max(far, Math.abs(f.n[0] * g.v[k] + f.n[1] * g.v[k + 1] + f.n[2] * g.v[k + 2] - f.d)); if (far > GAP + Math.abs(A.lift - B.lift)) continue;
    const key = l[x] * F.length + l[y]; if (done.has(key)) continue; done.add(key);
    const n = f.n, k = Math.abs(n[1]) < 0.9 ? Math.hypot(n[0], n[2]) : 0, a = k ? [n[2] / k, 0, -n[0] / k] : [1, 0, 0], b = [n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]], b_ = Math.hypot(...b);
    const flat = (q) => turn([0, 3, 6].map((i) => [q.v[i] * a[0] + q.v[i + 1] * a[1] + q.v[i + 2] * a[2], (q.v[i] * b[0] + q.v[i + 1] * b[1] + q.v[i + 2] * b[2]) / b_])), P = cut(flat(f), flat(g)); if (P.length < 3) continue;
    let area = 0; for (let i = 0; i < P.length; i++) { const s = P[i], e = P[(i + 1) % P.length]; area += (s[0] * e[1] - s[1] * e[0]) / 2; } if (area < 0.0015) continue;
    // (how far apart they are over that ground: a card tells some 2 mm apart as far off as a hall is seen, so only what is nearer, or goes through one another, flickers)
    const sgn = same < 0 ? -1 : 1, off = P.map((q) => { const w = [0, 1, 2].map((i) => a[i] * q[0] + (b[i] / b_) * q[1] + n[i] * f.d); return (g.d - g.n[0] * w[0] - g.n[1] * w[1] - g.n[2] * w[2]) * sgn; }), raw = Math.min(...off), lift = same > 0 ? B.lift - A.lift : B.lift + A.lift, lo = raw + lift, hi = Math.max(...off) + lift;
    // (what was plain to see a few mm before a hall's own surface, and lies behind it now that the surface stands nearer: told as well)
    const gone = lift && lo * hi > 0 && raw * lo < 0 && Math.abs(raw) > 0.0022 ? (lift > 0 ? 1 : 2) : 0;
    if (!gone && !every && lo * hi > 0 && Math.min(Math.abs(lo), Math.abs(hi)) > 0.0022) continue;
    const alike = A.mat === B.mat && Math.max(...[0, 1, 2].map((i) => Math.abs(f.c[i] - g.c[i]))) < 0.03; if (alike && !every) continue;
    const s = P.reduce((q, r) => [q[0] + r[0] / P.length, q[1] + r[1] / P.length], [0, 0]), at = [0, 1, 2].map((i) => a[i] * s[0] + (b[i] / b_) * s[1] + n[i] * f.d);
    let seen = 0;
    for (const side of A.two || B.two ? [1, -1] : [1]) for (const d of DIRS) if ((d[0] * n[0] + d[1] * n[1] + d[2] * n[2]) * side > 0.12 && free([0, 1, 2].map((i) => at[i] + n[i] * side * (GAP + 0.004)), d, 2)) seen++;
    if (!seen) continue;
    if (A.file || B.file) own.push([f.m, f.t, g.m, g.t, gone, A.frame === B.frame]);
    const pair = [A.name, B.name].sort().join('  ><  ') + (gone ? '   HIDDEN' : ''), way = Math.abs(n[1]) > 0.7 ? (n[1] > 0 ? 'floor' : 'ceiling') : 'wall', h = hits.get(pair) || { area: 0, n: 0, alike: true, spots: new Map() };
    hits.set(pair, h); h.area += area; h.n++; h.alike &&= alike; const q = [Math.round(at[0]), Math.round(at[2]), Math.round(at[1] * 2) / 2].join(','), w = h.spots.get(q) || { area: 0, at, way, gap: (lo + hi) / 2, c: [f.c, g.c] }; w.area += area; h.spots.set(q, w);
  }
  const r2 = (q) => +q.toFixed(2), hex = (c) => c.map((q) => Math.round(Math.min(1, q) * 255).toString(16).padStart(2, '0')).join('');
  return { own, list: own.length ? pieces.map((p) => ({ file: p.file, count: p.count, lift: p.lift, clear: p.clear })) : [], faces: F.length, pieces: pieces.filter((p) => p.any).length, hits: [...hits].map(([pair, h]) => ({ pair, area: r2(h.area), n: h.n, alike: h.alike, spots: [...h.spots.values()].sort((a, b) => b.area - a.area).slice(0, every ? 40 : 6).map((s) => ({ at: s.at.map(r2), way: s.way, area: r2(s.area), mm: Math.round(s.gap * 1000), c: s.c.map(hex).join('/') })), of: h.spots.size })).sort((a, b) => b.area - a.area) };
}

/** The pairs of one file each, put right in that file; and where a hall's own face lies in one of the house's, the map's or a place's, the hall's comes forward. */
async function mend(R) {
  const by = new Map(), add = (path, q) => { const l = by.get(path) || []; by.set(path, l); l.push(q); }, one = (q) => (q.file ? fileOf(CITY, q, q) : null);
  const mine = (f) => !!f && (/.halls./.test(f.path.split('public')[1]) || f.path.endsWith(`/${R.name}in.bin`) || f.path.endsWith(`/${R.name}.bin`));
  for (const [a, s, c, t, gone, still] of R.own) {
    const A = R.list[a], B = R.list[c], f = still && A.file && B.file && fileOf(CITY, A, B); if (f) { add(f.path, [f.a, s, f.b, t, gone]); continue; }
    // (a rib, a frame of the house's fine model that stood a few mm before it stands before it again)
    if (gone) { const q = gone === 1 ? A : B, g = /^\S+ fine/.test(q.file || '') && one(q); if (g) add(g.path, [g.a, gone === 1 ? s : t, -1, -1, 1]); continue; }
    const x = one(A), y = one(B), first = mine(x) !== mine(y) ? mine(x) : A.lift !== B.lift ? A.lift > 0 : A.clear !== B.clear ? A.clear : null; if (first === null || !(first ? x : y)) continue;
    add(...(first ? [x.path, [x.a, s, -1, -1, 0]] : [y.path, [y.a, t, -1, -1, 0]]));
  }
  for (const [path, l] of by) console.log(`  mended ${path.replace(/.*public.data./, '')}: ${apart(path, l)}`);
}

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 320, height: 180 } }); await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage(); p.on('pageerror', (e) => console.log('the page:', e.message));
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&city=${CITY}${CITY === 'riga' ? '&riga=1' : ''}&xmas=0&gfx=high${opt('q', '')}`, { timeout: 150000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 150000 });
let wrong = 0;
for (const name of LIST) {
  // (before its first door; in its middle, where a hall says none because its gates are simply open)
  const PLAN = read(name), d = PLAN.doors[0], at = (t) => { if (!d) return [PLAN.c[0] + t, PLAN.c[1]]; const u = d.a[0] + d.d[0] * d.w / 2 + d.n[0] * t, v = d.a[1] + d.d[1] * d.w / 2 + d.n[1] * t, C = Math.cos(PLAN.yaw), S = Math.sin(PLAN.yaw); return [PLAN.o[0] + u * C + v * S, PLAN.o[1] - u * S + v * C]; };
  await p.evaluate(async ({ a, b, c, r }) => { __game.place({ x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) }); await __game.world.loadAround(c[0], c[1], r + 60); }, { a: at((d?.far || 0) + 4), b: at(0), c: PLAN.c, r: PLAN.r });
  const there = await p.waitForFunction((n) => { const h = __game.halls()?.find((q) => q.name === n); return h?.halls && h.n > 0; }, name, { timeout: 90000 }).then(() => true, () => false);
  if (!there) { console.log(`\n${name}: its hall did not come`); wrong++; continue; }
  let n = -1, calm = 0; for (let i = 0; i < 60 && calm < 3; i++) { const m = await p.evaluate(() => { let k = 0; __game.scene.traverse(() => k++); return k; }); calm = Math.abs(m - n) < 4 ? calm + 1 : 0; n = m; await p.waitForTimeout(1200); }
  const R = await p.evaluate(`(${look})(${JSON.stringify({ PLAN, GAP: +opt('gap', 0.006), every: args.includes('all') })})`);
  console.log(`\n${name}: ${R.faces} faces of ${R.pieces} pieces, ${R.hits.length} pairs of pieces lie in one another`);
  for (const h of R.hits) { console.log(`  ${String(h.area).padStart(7)} m2  ${h.pair}${h.alike ? '  (alike)' : ''}`); for (const s of h.spots) console.log(`            ${s.way.padEnd(8)} u ${s.at[0]}  v ${s.at[2]}  y ${s.at[1]}   ${s.area} m2, ${s.mm} mm, ${s.c}`); if (h.of > h.spots.length) console.log(`            and ${h.of - h.spots.length} places more`); }
  wrong += R.hits.length;
  R.name = name; if (args.includes('mend') && R.own.length) await mend(R);
}
await b.close();
process.exit(wrong ? 1 : 0);
