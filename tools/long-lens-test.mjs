// Cars seen through the drone's long lens have their whole look from as far off as they look near (src/longlens.js; Martin, 1 Jan 2027).
// A row of parked cars by the track and four other players' cars, a camera 150 m off left standing there (9) with a lens of 8, then with none.
//   node tools/long-lens-test.mjs [city=tartu] [shots=<dir>] [q=longlens=0: as it was, to compare]      (dev server on 5198, a minute or two)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d = '') => { const a = process.argv.find((s) => s.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const city = arg('city', 'tartu'), dir = arg('shots'), off = arg('q').includes('longlens=0');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 800, height: 450 } })).newPage();
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}  (${note})`); if (!ok) bad++; };
p.on('pageerror', (e) => check('no page error', false, e.message));
await p.addInitScript(() => {
  const who = ['m3', 'f40', 'w201', 'passat'].map((car, k) => ({ id: `bot${k}`, name: `Driver${k}`, car, w: 'map' }));
  window.WebSocket = class { constructor() { this.readyState = 0; setTimeout(() => { this.readyState = 1; this.onopen?.(); const msg = (m) => this.onmessage?.({ data: JSON.stringify(m) });
    msg({ t: 'welcome', id: 'me', players: who });
    this.timer = setInterval(() => { const at = window.__bots; if (at) msg({ t: 'S', b: who.map((o, k) => { const [x, z, y, yaw] = at[k]; return [o.id, [x, z, y, yaw, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 900, 0, 0, 0, 0, 0, 1, Date.now()]]; }) }); }, 100); }, 300); }
    send() {} close() { clearInterval(this.timer); this.readyState = 3; } };
  window.WebSocket.OPEN = 1;
});
await p.goto(`http://localhost:5198/?off=100&hidden=1&gfx=high&nointro&city=${city}&${arg('q')}`, { timeout: 180000 });
await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
const key = (c) => p.evaluate((c) => { for (const k of ['keydown', 'keyup']) document.body.dispatchEvent(new KeyboardEvent(k, { code: c, bubbles: true, cancelable: true })); }, c);
const state = (s) => p.waitForFunction((s) => __game.drone().pose.state === s, s, { timeout: 60000 }).then(() => true, () => false);
await p.waitForFunction(() => __game.parked().bodies.length > 15 && !__game.parked().busy, null, { timeout: 60000 }).catch(() => {});
// the spot with the most parked cars round it that one sees from 150 m off
const at = await p.evaluate(() => { const g = __game, w = g.world, S = g.parked().bodies.filter((s) => !s.s.order); let best = null;
  for (const s of S) { const n = S.filter((t) => (t.x - s.x) ** 2 + (t.z - s.z) ** 2 < 400).length; if (best && n <= best.n) continue;
    for (let a = 0; a < 16; a++) { const yaw = a * Math.PI / 8, x = s.x - Math.sin(yaw) * 150, z = s.z + Math.cos(yaw) * 150; if (!w.ready(x, z)) continue;
      const y = w.heightAt(x, z) + 50, ty = s.y + 0.8; let free = true;
      for (let k = 0.02; k < 0.99 && free; k += 0.02) { const qx = x + (s.x - x) * k, qz = z + (s.z - z) * k, r = w.roofAt(qx, qz); if (r != null && k < 0.93 && r > y + (ty - y) * k - 1) free = false; }
      if (free) { best = { n, cx: s.x, cz: s.z, cy: s.y, x, y, z, yaw, tilt: Math.atan2(ty - y, 150) }; break; } } }
  return best; });
console.log('at', JSON.stringify(at));
await p.evaluate((a) => { const w = __game.world, fx = Math.sin(a.yaw), fz = -Math.cos(a.yaw); __game.place({ x: a.cx - fx * 12, z: a.cz - fz * 12, yaw: a.yaw });
  window.__bots = [-7, -3.5, 3.5, 7].map((k) => { const x = a.cx - fx * 9 - fz * k, z = a.cz - fz * 9 + fx * k; return [x, z, w.heightAt(x, z), a.yaw + 0.6]; }); }, at);
await p.waitForTimeout(6000);
await key('Digit7'); await state('fly'); await key('Digit9'); await state('spot');
// (the sign of a tilt: whichever has the cars in the picture)
const look = async (lens, name) => {
  await p.evaluate(([a, lens]) => { const s = __game.drone().spot; Object.assign(s, { x: a.x, y: a.y, z: a.z, yaw: a.yaw, tilt: a.tilt, lens }); }, [at, lens]);
  await key('Digit7'); await state(''); await key('Digit9'); await state('spot'); await p.waitForTimeout(8000);
  if (lens > 2 && !off) await p.waitForFunction(() => [0, 1, 2, 3].every((k) => __game.mp().remote(`bot${k}`)?.near), null, { timeout: 30000 }).catch(() => {});
  const r = await p.evaluate((a) => { const g = __game, V = g.camera.position.constructor, seen = (x, y, z) => { const v = new V(x, y, z).project(g.camera); return v.z < 1 && Math.abs(v.x) < 1 && Math.abs(v.y) < 1; };
    const B = g.parked().bodies.filter((s) => s.g.visible || s.copy), I = B.filter((s) => seen(s.x, s.y + 0.7, s.z)), who = [0, 1, 2, 3].map((k) => g.mp().remote(`bot${k}`)).filter(Boolean);
    return { fov: +g.camera.fov.toFixed(1), parked: I.length, whole: I.filter((s) => s.isNear).length, plain: I.filter((s) => s.isLow).length, wholeAll: B.filter((s) => s.isNear).length, others: who.length, othersWhole: who.filter((o) => o.near).length, othersLight: who.filter((o) => o.lod).length,
      calls: g.renderer.info.render.calls, tris: g.renderer.info.render.triangles }; }, at);
  console.log(name, JSON.stringify(r));
  if (dir) await p.screenshot({ path: `${dir}/${name}.jpg`, type: 'jpeg', quality: 88, timeout: 120000 });
  return r;
};
const far = await look(1, 'plain'), near = await look(8, off ? 'before' : 'after');
check('without the lens they are plain, as ever', far.whole === 0 && far.othersWhole === 0, `${far.whole}, ${far.othersWhole}`);
check('through it the parked cars are whole', near.whole >= Math.min(near.parked, 6) && near.whole > 0, `${near.whole} of ${near.parked}`);
check('and none there is the plainest', near.plain === 0, near.plain);
check('and the other players\' cars', near.othersWhole === 4 && near.othersLight === 0, `${near.othersWhole} of ${near.others}`);
// the low and the medium mist: round the cars through the lens, round the camera again at the car (Martin, 2 Jan 2027)
const mists = (c) => p.evaluate((c) => ['ground mist', 'medium mist'].map((k) => { const m = __game.scene.getObjectByName(k); if (!m) return null; const a = m.geometry.attributes.aInst.array, q = c || __game.camera.position; let n = 0, off = 0;
  for (let i = 0; i < m.geometry.instanceCount; i++) { n += a[i * 4 + 3] > 0.01 ? 1 : 0; off = Math.max(off, Math.abs(a[i * 4] - (q.cx ?? q.x)), Math.abs(a[i * 4 + 2] - (q.cz ?? q.z))); } return { n, off: Math.round(off) }; }), c);
if (!off && !arg('q').includes('lensmist=0')) { const m = await mists(at); check('both mists lie round the cars through the lens', m.every((k) => k && k.n > 4 && k.off < 130), JSON.stringify(m)); }
// what it is sharp at: ours, somebody's once ours is gone from the picture, a parked one or none with them gone too
const sharp = () => p.evaluate(() => { const g = __game, s = g.drone().sharp; return { who: !s ? 'none' : s === g.car ? 'ours' : s.id ? s.id : 'parked', d: g.drone().sight, real: s ? Math.hypot(s.x - g.camera.position.x, s.y + 0.7 - g.camera.position.y, s.z - g.camera.position.z) : 0 }; });
let f = await sharp(); check('sharp at our car', f.who === 'ours' && Math.abs(f.d - f.real) < 3, JSON.stringify(f));
await p.evaluate((a) => { const c = __game.car, fx = Math.sin(a.yaw), fz = -Math.cos(a.yaw); c.x -= fz * 60; c.z += fx * 60; c.vx = c.vy = 0; }, at); await p.waitForTimeout(9000);
f = await sharp(); check('ours gone from the picture: at another player\'s', /^bot/.test(f.who) && Math.abs(f.d - f.real) < 3, JSON.stringify(f));
await p.evaluate(() => { for (const q of window.__bots) { q[0] += 400; } }); await p.waitForTimeout(9000);
f = await sharp(); check('nobody there: at a parked one or what stands there', f.who === 'parked' || f.who === 'none', JSON.stringify(f));
await key('Digit7'); await state(''); await p.waitForTimeout(1500);
{ let m; for (let i = 0; i < 20; i++) { m = await mists(null); if (m.every((k) => k && k.off < 48)) break; await p.waitForTimeout(1000); } check('the mists round the camera again', m.every((k) => k && (k.off < 48 || k.n === 0)), JSON.stringify(m)); }
check('back at the car as before', await p.evaluate(() => __game.parked().bodies.every((b) => b.e === b.d)));
console.log(bad ? `${bad} FAILED` : 'all ok');
await b.close(); process.exit(bad ? 1 : 0);
