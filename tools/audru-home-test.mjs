// Audru's general spawn (Pärnu, ?audru=1; Martin 8 Dec 2026: one spawn where both the rallycross and the circuit are
// right ahead, with Tallinn's floating pills and arrows; src/world/prn/audruhome.js): DRIVE, START and H put the car
// there, the AUDRU CIRCUIT button on the circuit's own spot before its last corner, RALLYCROSS on the gravel before its finish;
// the two pills are built near the spawn; the spare start spots are on paved ground off the circuit's road.
//   node tools/audru-home-test.mjs        (vite dev server on PORT, 5198 by default; Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
const where = () => p.evaluate(() => ({ x: __game.car.x, z: __game.car.z, yaw: __game.car.yaw }));
const H = await p.evaluate(async () => (await import('/src/world/prn/audruhome.js')).HOME);
const near = (a, q, r = 1) => Math.hypot(a.x - q.x, a.z - q.z) < r;
const s0 = await where();
check(near(s0, H) && Math.abs(s0.yaw - H.yaw) < 0.05, 'DRIVE puts the car on the junction spawn', JSON.stringify(s0));
await p.waitForTimeout(8000);
const pills = await p.evaluate(() => __game.scene.getObjectByName('audru spawn pills')?.children.length ?? 0);
check(pills === 2, 'the two pills are up over the spawn', `${pills}`);
await p.click('[data-act="track-toome"]'); await p.waitForTimeout(500);
const c = await where();
check(Math.hypot(c.x - 203, c.z - 226) < 8, 'AUDRU CIRCUIT: the circuit\'s own spot before its last corner', `${c.x.toFixed(1)}, ${c.z.toFixed(1)}`);
await p.click('[data-act="track-rx"]'); await p.waitForTimeout(500);
const r = await where();
// (on the gravel before the finish since Martin's 8 Dec 2026 19:05 ask, rxrules.js spawnPose; the start corridor's line until then)
const rs = await p.evaluate(async () => (await import('/src/race/rxrules.js')).spawnPose());
check(Math.hypot(r.x - rs.x, r.z - rs.z) < 2 && Math.hypot(r.x - 111.8, r.z - 136.9) > 50, 'RALLYCROSS: on the gravel before its finish', `${r.x.toFixed(1)}, ${r.z.toFixed(1)}`);
// H far from both tracks: back to the junction (on or just off one of them H goes to its own spot, main.js audruBack)
await p.evaluate(() => __game.place({ x: -60, z: 300, yaw: 0 })); await p.waitForTimeout(11000);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h = await where();
check(near(h, H, 12), 'H from the far side of the circuit: back on the junction', `${h.x.toFixed(1)}, ${h.z.toFixed(1)}`);
// H by where the car is (Martin 9 Dec 2026: a circuit lap, a car change, H, "it took me to cross track"; main.js audruBack)
const cp = await p.evaluate(async () => { const A = (await import('/src/race/audru.json')).default; const [x, z] = A.pts[A.spawn]; return { x, z }; });
const onCircuitSpot = (q) => Math.hypot(q.x - cp.x, q.z - cp.z) < 8;
// (at the spawn, which is on the rallycross's course where it joins the circuit: H stays there, never to the gravel)
await p.keyboard.press('h'); await p.waitForTimeout(1500);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h2 = await where();
check(near(h2, H, 12), 'H at the spawn, twice: still the junction, not the rallycross', `${h2.x.toFixed(1)}, ${h2.z.toFixed(1)}`);
// (just past the circuit's line, the garage, another car, DRIVE, H: the circuit's own spot, as the AUDRU CIRCUIT button)
const L = await p.evaluate(async () => (await import('/src/race/audru.json')).default.pts.slice(18, 22));
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), [L[0], L[2]]);
await p.waitForTimeout(2000);
await p.keyboard.press('Escape'); await p.waitForTimeout(1000);
const was = await p.evaluate(() => __game.car.spec.id);
await p.evaluate((id) => __game.setCar(id === 'lfa' ? 'w201' : 'lfa'), was); await p.waitForTimeout(1000);
await p.evaluate(() => __game.startDriving(true)); await p.waitForTimeout(1500);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h3 = await where();
check(onCircuitSpot(h3), 'H after a circuit lap and a car change: the circuit\'s own spot', `${h3.x.toFixed(1)}, ${h3.z.toFixed(1)}`);
// (on the circuit's stretch the rallycross shares, come from the circuit: the circuit; on the gravel: the rallycross)
const sh = await p.evaluate(async () => { const A = (await import('/src/race/audru.json')).default.pts; return [A[1080], A[1082], A[1240], A[1242]]; });
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), [sh[0], sh[1]]);
await p.waitForTimeout(1500);
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }, true), [sh[2], sh[3]]);
await p.waitForTimeout(1500);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h4 = await where();
check(onCircuitSpot(h4), 'H on the shared stretch, come along the circuit: the circuit\'s own spot', `${h4.x.toFixed(1)}, ${h4.z.toFixed(1)}`);
const gr = await p.evaluate(async () => { const R = await import('/src/race/rxrules.js'); return [R.P[300], R.P[302]]; });
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), gr);
await p.waitForTimeout(1500);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h5 = await where();
check(Math.hypot(h5.x - rs.x, h5.z - rs.z) < 2, 'H on the rallycross\'s gravel: its own spot', `${h5.x.toFixed(1)}, ${h5.z.toFixed(1)}`);
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), gr);
await p.waitForTimeout(1500);
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }, true), [sh[2], sh[3]]);
await p.waitForTimeout(1500);
await p.keyboard.press('h'); await p.waitForTimeout(500);
const h6 = await where();
check(Math.hypot(h6.x - rs.x, h6.z - rs.z) < 2, 'H on the shared stretch, come off the rallycross: the rallycross', `${h6.x.toFixed(1)}, ${h6.z.toFixed(1)}`);
// (Martin 10 Dec 2026: the rallycross, the garage, H, "it puts me to the circuit spawn before the first corner (gravel tires
// also on)". Off the gravel where the circuit runs near, or on the circuit's half of the stretch they share after
// touching the circuit's road where the two meet, H went to the circuit; and the garage's minutes ran out the 10 s)
const rxPose = (i, off = 0) => p.evaluate(async ([i, off]) => {
  const R = await import('/src/race/rxrules.js'), a = R.P[i], c = R.P[(i + 2) % R.N];
  const dx = c[0] - a[0], dz = c[1] - a[1], l = Math.hypot(dx, dz);
  return { x: a[0] - (dz / l) * off, z: a[1] + (dx / l) * off, yaw: Math.atan2(dx, -dz) };
}, [i, off]);
const tyresNow = () => p.evaluate(() => __game.tyres);
const garageH = async () => {
  await p.keyboard.press('Escape'); await p.waitForTimeout(12000);
  await p.evaluate(() => __game.startDriving(true)); await p.waitForTimeout(1500);
  await p.keyboard.press('h'); await p.waitForTimeout(2500);
  return where();
};
const offRx = [[130, 12, 'beside the gravel after the finish, by the circuit'], [80, -15, 'in the hook hairpin\'s island'], [40, 14, 'off the diagonal towards the circuit']];
for (const [i, off, what] of offRx) {
  await p.evaluate((q) => __game.place(q), await rxPose(300)); await p.waitForTimeout(1200);
  await p.evaluate((q) => __game.place(q, true), await rxPose(i, off)); await p.waitForTimeout(800);
  const part = await p.evaluate(() => __game.audruPart?.(__game.car.x, __game.car.z));
  const g = await garageH();
  check(Math.hypot(g.x - rs.x, g.z - rs.z) < 2, `the rallycross, stopped ${what} (${part}), the garage, H: the rallycross`, `${g.x.toFixed(1)}, ${g.z.toFixed(1)}`);
}
check(await tyresNow() === 'gravel', 'and its gravel tyres', await tyresNow());
// (along the course from the gravel through where it meets the circuit, 8 m to the circuit's side, then the garage and H)
await p.evaluate((q) => __game.place(q), await rxPose(480)); await p.waitForTimeout(800);
for (let i = 490; i <= 700; i += 10) { await p.evaluate((q) => __game.place(q, true), await rxPose(i, 8)); await p.waitForTimeout(120); }
const g2 = await garageH();
check(Math.hypot(g2.x - rs.x, g2.z - rs.z) < 2, 'the rallycross onto the shared stretch on the circuit\'s side, the garage, H: the rallycross', `${g2.x.toFixed(1)}, ${g2.z.toFixed(1)}`);
// (and the circuit: H there from the rallycross's own spot puts its road tyres on)
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), [L[0], L[2]]);
await p.waitForTimeout(1000);
await p.keyboard.press('h'); await p.waitForTimeout(2500);
check(onCircuitSpot(await where()) && await tyresNow() === 'road', 'H on the circuit after the rallycross: its own spot on road tyres', await tyresNow());
// (Martin 10 Dec 2026: the circuit driven, the garage still showed the rallycross card and DRIVE said RALLYCROSS: the
// garage's track follows where H would go)
const garageCard = async () => {
  await p.keyboard.press('Escape'); await p.waitForTimeout(800);
  const r = await p.evaluate(() => ({ t: __game.board().track, d: document.querySelector('#drivecar')?.textContent || '' }));
  await p.evaluate(() => __game.startDriving(true)); await p.waitForTimeout(1200);
  return r;
};
await p.evaluate((q) => __game.place(q), await rxPose(300)); await p.waitForTimeout(1200);
const k1 = await garageCard();
check(k1.t === 'rx' && /RALLYCROSS/.test(k1.d), 'the garage from the rallycross: its card and DRIVE say RALLYCROSS', `${k1.t} · ${k1.d}`);
await p.evaluate(([a, c]) => __game.place({ x: a[0], z: a[1], yaw: Math.atan2(c[0] - a[0], -(c[1] - a[1])) }), [L[0], L[2]]);
await p.waitForTimeout(1200);
const k2 = await garageCard();
check(k2.t === 'toome' && !/RALLYCROSS/.test(k2.d), 'then from the circuit: the circuit\'s card, DRIVE without RALLYCROSS', `${k2.t} · ${k2.d}`);
const at2 = await where();
check(onCircuitSpot(at2) || Math.hypot(at2.x - L[0][0], at2.z - L[0][1]) < 3, 'and DRIVE leaves the car on the circuit', `${at2.x.toFixed(1)}, ${at2.z.toFixed(1)}`);
// (the circuit's card picked in the garage while at the circuit: the next garage still follows the car)
await p.keyboard.press('Escape'); await p.waitForTimeout(800);
await p.evaluate(() => document.querySelector('#menu .tcard[data-track="toome"]')?.click());
await p.evaluate(() => __game.startDriving(true)); await p.waitForTimeout(1200);
await p.evaluate((q) => __game.place(q), await rxPose(300)); await p.waitForTimeout(1200);
const k3 = await garageCard();
check(k3.t === 'rx', 'a circuit pick at the circuit, then the rallycross: the garage follows it', `${k3.t} · ${k3.d}`);
const slots = await p.evaluate(async () => {
  const { HOME_SLOTS } = await import('/src/world/prn/audruhome.js'), A = (await import('/src/race/audru.json')).default, w = __game.world;
  return HOME_SLOTS.map((s) => {
    const f = [Math.sin(s.yaw), -Math.cos(s.yaw)], rr = [-f[1], f[0]];
    let paved = 0; for (const a of [-2.2, 0, 2.2]) for (const k of [-0.9, 0.9]) paved += w.surfaceAt(s.x + f[0] * a + rr[0] * k, s.z + f[1] * a + rr[1] * k) === 1 ? 1 : 0;
    return { paved, lap: Math.min(...A.pts.map((q) => Math.hypot(q[0] - s.x, q[1] - s.z))) };
  });
});
check(slots.every((s) => s.paved === 6 && s.lap > 7), 'spare start spots on paved ground off the circuit\'s road', JSON.stringify(slots));
console.log(fails ? `${fails} failed` : 'all ok');
await b.close();
process.exit(fails ? 1 : 0);
