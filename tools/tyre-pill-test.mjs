// The "On gravel: Y for gravel tyres" and "On tarmac: ..." pills over a whole rallycross lap, every city's (Martin, 29 Dec 2026: "do they come up in the
// logical secitons when driving rallycross"; the rule is src/race/tyrenag.js, what shows tyreNag in src/main.js). On a dev server, on the game's own page in
// real time: the car is taken along the course at 22 m/s three times, on road tyres all the way, on gravel tyres all the way, and changing (Y) whenever the
// pill asks. Told: every pill with the metres it was up for and the ground there. Held:
//  - a pill never names other ground than the car is on (over 0.7 s of it: the rule's hold and a slow frame);
//  - each stretch of over 3.5 s on the wrong tyres brings it, some 2 s in, but where that city's lap does not ask (Rapla's tarmac, Biķernieki's pale half);
//  - whoever does as it says is never on the wrong tyres for longer than it takes to ask;
//  - it is short: at most a third of the screen's width on a phone.
//   node --import ./tools/draw-nothing.mjs tools/tyre-pill-test.mjs [track=ahvenisto|audru|rapla|tapa|vantaa|bikrx] [who=road,gravel,swap] [port=5198] [touch]      (some 3 minutes a track)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.slice(2).find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const TRACKS = {
  ahvenisto: ['ahvrx', 'city=hameenlinna', null], audru: ['audrurx', 'city=parnu', null], rapla: ['raplasm', 'city=rapla', 'road'],
  tapa: ['tapacross', 'city=tallinn', null], vantaa: ['vantaa', 'city=helsinki', null], bikrx: ['bikrx', 'riga=1&city=riga', 'gravel'],
};
const name = arg('track', 'ahvenisto'), [file, q, never] = TRACKS[name], touch = process.argv.includes('touch');
const C = JSON.parse(readFileSync(new URL(`../src/race/${file}.json`, import.meta.url)));
let bad = 0;
const check = (ok, what, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}: ${what}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 844, height: 390 }, hasTouch: touch, isMobile: touch });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage(), errs = [];
p.on('pageerror', (e) => errs.push(e.message));
await p.goto(`http://localhost:${arg('port', 5198)}/?drive&nointro&linelog=0&q=low&${q}`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.rx && __game.car && __game.mode === 'drive', null, { timeout: 300000 });
await p.evaluate(() => __game.goRx());
await p.waitForFunction((c) => !document.body.classList.contains('drivego') && [0, 0.25, 0.5, 0.75].every((f) => { const s = c[Math.floor(f * c.length)]; return __game.world.ready(s[0], s[1]); }), C.pts, { timeout: 180000 });
await p.waitForTimeout(2500);

for (const who of arg('who', 'road,gravel,swap').split(',')) {
  const rows = await p.evaluate(async ({ P, F, who }) => {
    const g = __game, N = P.length, e = document.querySelector('#tyretoast'), key = () => dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyY', key: 'y' })), up = () => dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyY', key: 'y' }));
    const step = Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]), frame = () => new Promise((r) => requestAnimationFrame(r)), want = who === 'gravel' ? 'gravel' : 'road';
    const at = (m) => { const i = Math.floor(m / step), a = P[((i % N) + N) % N], c = P[(((i + 1) % N) + N) % N], f = m / step - i; return [a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f, Math.atan2(c[0] - a[0], -(c[1] - a[1]))]; };
    let m = (F - 45) * step; const end = (F + N + 12) * step, [x, z, yaw] = at(m), out = [];
    g.place({ x, z, yaw }); await new Promise((r) => setTimeout(r, 1500));
    if (g.tyres !== want) { key(); up(); await new Promise((r) => setTimeout(r, 2000)); }
    let was = performance.now(), asked = 0;
    while (m < end) {
      await frame();
      const now = performance.now(), dt = Math.min(0.1, (now - was) / 1000), c = g.car; was = now;
      const hint = e.classList.contains('hint'), kind = hint ? (/On gravel/.test(e.textContent) ? 2 : 1) : 0;
      out.push([now, m / step % N, c.surface, g.rx.running, g.tyres, kind, hint ? e.textContent : '', hint ? Math.round(e.getBoundingClientRect().width) : 0]);
      if (who === 'swap' && hint && !asked) asked = now; if (!hint) asked = 0;
      if (asked && now - asked > 400) { key(); up(); asked = 0; }
      m += 22 * dt;
      const [px, pz, py] = at(m); c.x = px; c.z = pz; c.yaw = py; c.vx = 22; c.vy = c.yawRate = 0;
    }
    return out;
  }, { P: C.pts, F: C.finish || 0, who });
  // stretches of one ground while the lap ran, and the pills
  const G = { 1: 'tarmac', 2: 'gravel' }, KIND = { 1: 'road', 2: 'gravel' }, on = rows.filter((r) => r[3]);
  const parts = [], pills = []; let lie = 0, lieMax = 0, last = on[0];
  for (const r of on) {
    const s = G[r[2]] ? r[2] : 0, a = parts[parts.length - 1];
    if (!a || a.s !== s) parts.push({ s, t0: r[0], t1: r[0], from: r[1], to: r[1], wrong: 0, pill: null }); else { a.t1 = r[0]; a.to = r[1]; }
    const q = parts[parts.length - 1], dt = r[0] - last[0];
    if (s && KIND[s] !== r[4]) q.wrong += dt;
    if (r[5]) { const w = pills[pills.length - 1]; if (!w || !last[5] || last[5] !== r[5]) pills.push({ text: r[6], from: r[1], to: r[1], t0: r[0], t1: r[0], wide: r[7], on: G[s] || 'neither' }); else { w.to = r[1]; w.t1 = r[0]; } if (r[5] === s && q.pill === null) q.pill = r[0] - q.t0; }
    lie = r[5] && s && r[5] !== s ? lie + dt : 0; lieMax = Math.max(lieMax, lie); last = r;
  }
  console.log(`---- ${name}, ${who === 'swap' ? 'changing when asked' : `${who} tyres all the way`}: ${on.length} frames of a lap, ${((on.at(-1)?.[0] - on[0]?.[0]) / 1000).toFixed(0)} s; tyres at the end ${on.at(-1)?.[4]}`);
  const long = parts.filter((a) => a.t1 - a.t0 > 700);
  console.log(`     ground: ${long.map((a) => `${G[a.s] || 'neither'} ${a.from.toFixed(0)}-${a.to.toFixed(0)}`).join(', ')}`);
  for (const w of pills) console.log(`     pill "${w.text}" ${w.wide} px, ${w.from.toFixed(0)}-${w.to.toFixed(0)} m, ${((w.t1 - w.t0) / 1000).toFixed(1)} s, came up on ${w.on}`);
  check(on.length > 200, 'the lap runs');
  check(lieMax < 700, 'no pill names other ground than the car is on', `${Math.round(lieMax)} ms at most`);
  const ask = long.filter((a) => a.s && KIND[a.s] !== never);
  if (who !== 'swap') {
    const need = ask.filter((a) => KIND[a.s] !== who && a.t1 - a.t0 > 3500), silent = need.filter((a) => a.pill === null || a.pill > 3200);
    check(!silent.length, 'each long stretch on the wrong tyres brings it', need.map((a) => `${G[a.s]} from ${a.from.toFixed(0)}: ${a.pill === null ? 'never' : `${(a.pill / 1000).toFixed(1)} s in`}`).join(', '));
    check(!never || !pills.some((w) => w.text.includes(never)), 'and none that this lap does not ask for');
  } else check(ask.every((a) => a.wrong < 3700), 'whoever does as it says is on the right tyres', ask.map((a) => `${G[a.s]} ${(a.wrong / 1000).toFixed(1)} s wrong`).join(', '));
  check(pills.every((w) => w.wide < 844 / 3), 'the pill is short', pills[0] && `${pills[0].wide} px of 844`);
}
check(!errs.length, 'no page errors', errs.slice(0, 2).join(' | '));
await b.close();
process.exit(bad ? 1 : 0);
