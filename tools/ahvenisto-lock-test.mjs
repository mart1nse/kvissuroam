// Rapla's opposite lock and faster steering against a slide in Ahvenisto's stadium area, the town's own everywhere else (src/race/ahvlock.js; Martin, 23 Dec
// 2026, then "check also H and other changes coming and going from other cities"). On the built page and its rooms:
//  - which part of the lap has it, all of the drift layout inside it, and no step anywhere along the lap;
//  - in place: a car taken out of the area and into it by each way there is (H, R, a jump on the map, the AHVENISTO button,
//    the garage's DRIVE, another car, watching somebody and jumping to them, driving over the line), the figures the physics
//    read and how far the wheels really turn against a slide there, for a powerful rear-drive car, a tame one and a 4WD one;
//  - Rapla on the page everybody plays: its lock, and its own steering speed for wide slides alone (?opprate=0 the game's own);
//  - from city to city: by the city button and by the garage, to each of the other four and back, each page with its own.
//   npm run build, then node tools/ahvenisto-lock-test.mjs [only=inplace,rapla,trips,trips2] [port=]   (starts wrangler dev on 8795 itself; some 4 minutes)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { stadiumShare } from '../src/race/ahvlock.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const ONLY = arg.only ? arg.only.split(',') : ['inplace', 'rapla', 'trips', 'trips2'];
const PORT = +(arg.port || 8795), base = `http://127.0.0.1:${PORT}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const J = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url)));
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

// ---- where it is
const LAP = J('../src/race/ahvenisto.json'), DRIFT = J('../src/world/hml/ahvenisto-drift.json');
{
  const s = LAP.pts.map((p) => stadiumShare(p[0], p[1])), n = s.length;
  const step = Math.max(...s.map((v, i) => { const a = LAP.pts[i], b = LAP.pts[(i + 1) % n]; return Math.abs(s[(i + 1) % n] - v) / Math.hypot(b[0] - a[0], b[1] - a[1]); }));
  check('all of the drift layout has it, and the start', DRIFT.mid.every((p) => stadiumShare(p[0], p[1]) === 1) && s[0] === 1);
  check('the lap has it in the stadium and nowhere else', s.filter((v) => v === 1).length > 400 && s.filter((v) => v === 0).length > 800 && s.map((v, i) => v !== s[(i + 1) % n] && (v === 1 || s[(i + 1) % n] === 1)).filter(Boolean).length === 2, `${s.filter((v) => v === 1).length} of ${n} points`);
  check('and it fades over 30 m, with no step', step < 0.034, `${(step * 100).toFixed(1)} % a metre at most`);
}

let dev = null;
if (!arg.port) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/ahvlock-test-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const until = async (p, fn, ms = 60000, a) => { for (let t0 = Date.now(); Date.now() - t0 < ms; await sleep(150)) { try { if (await p.evaluate(fn, a)) return true; } catch { /* the page is changing */ } } return false; };
// (no drawing: a computer without a graphics card draws two frames a second, and nothing here is looked at)
const still = () => { const iv = setInterval(() => { if (window.__game?.renderer && window.__game.mode) { window.__game.renderer.render = () => {}; clearInterval(iv); } }, 30); };
const settle = async (p) => { await sleep(300); await until(p, () => { const g = document.querySelector('#getready'); return (!g || !g.classList.contains('show')) && __game.world.ready(__game.car.x, __game.car.z); }, 90000); await sleep(400); };
const driving = (p) => until(p, () => window.__game?.race?.() && __game.mode === 'drive' && !__game.flying && __game.mp().online && !document.querySelector('#ghost, #cityfade'), 240000);
async function open(name, q, car) {
  const p = await (await b.newContext({ viewport: { width: 1200, height: 700 } })).newPage();
  p.errs = []; p.on('pageerror', (e) => p.errs.push(String(e.message).slice(0, 300)));
  await p.addInitScript((n) => { if (!localStorage.getItem('kvissuroam.name')) localStorage.setItem('kvissuroam.name', n); }, name);
  await p.addInitScript(still);
  await p.goto(`${base}/?q=low&trees=old&hidden=1&${/^fin=/.test(q) ? '' : 'fin=1&'}${q}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await driving(p); await settle(p);
  return p;
}
// the lock as the page's own frames left it: [every car's, a rear-drive one's, a powerful one's], degrees (0: none of its own), and
// how fast the wheels turn against a slide, degrees a second (0: the game's own)
const lock = (p) => p.evaluate(() => { const w = __game.world, d = (v) => Math.round((v || 0) * 180 / Math.PI); return { is: [d(w.oppLock), d(w.oppLockRwd), d(w.oppLockHot), d(w.oppRate), d(w.oppFrom)].join(' '), at: [Math.round(__game.car.x), Math.round(__game.car.z)], tyres: __game.car.tyres, car: __game.car.spec.id }; });
const AREA = '60 70 85 90 0', KART = '60 70 85 70 20', TOWN = '50 50 50 0 0', at = (l) => `${l.is} at ${l.at}, ${l.car}, ${l.tyres} tyres`;
// how far the wheels turn against a slide where the car stands, held on that spot: into a right hander at 75 km/h for half a
// second to 1.6, floored or on the handbrake, then the key against the slide (as tools/drift-score-test.mjs)
const turn = (p) => p.evaluate(() => {
  const g = __game, c = g.car, x = c.x, z = c.z, yaw = c.yaw, on = (inp) => { g.sim(1 / 60, inp); c.x = x; c.z = z; }; let most = 0;
  const tyres = c.tyres;
  for (const kind of ['road', 'gravel']) for (const tin of [30, 48, 72, 96]) for (const hb of [0, 1]) {
    c.tyres = kind; g.place({ x, z, yaw }); g.sim(0.3); c.vx = 75 / 3.6;
    for (let k = 0; k < tin; k++) on({ right: 1, up: hb ? 0 : 1, handbrake: hb });
    for (let k = 0; k < 200; k++) { const al = Math.atan2(c.vy + c.a * c.yawRate, c.vx); on({ right: al > 0.05 ? 1 : 0, left: al < -0.05 ? 1 : 0, up: 1 }); if (c.steer * al > 0) most = Math.max(most, Math.abs(c.steer)); }
  }
  c.tyres = tyres; g.place({ x, z, yaw });
  return Math.round(most * 180 / Math.PI);
});
// (the start stands at the hairpin's exit since 25 Dec 2026, outside the stadium: the town's lock there, Rapla's a few hundred metres on)
const TOWNSQ = [2620, 960], LINE = LAP.pts[0], START = stadiumShare(...LAP.pts[LAP.spawn]) === 1 ? AREA : TOWN;
const garage = async (p) => { for (let k = 0; k < 5 && (await p.evaluate(() => __game.mode)) !== 'menu'; k++) { await p.keyboard.press('KeyG'); await until(p, () => __game.mode === 'menu', 5000); } await sleep(700); };
const drive = async (p) => { await p.click('#drive'); await driving(p); await settle(p); };
const jump = async (p, x, z) => { await p.evaluate(([x, z]) => __game.dropAt(x, z), [x, z]); await settle(p); };

if (ONLY.includes('inplace')) {
  console.log('\nIN PLACE');
  const A = await open('LockA', 'city=hameenlinna', 'm3');
  const see = async (n, want) => { await sleep(300); const l = await lock(A); check(n, l.is === want, at(l)); return l; };
  await see('at the start: the place\'s own', START); await jump(A, ...LINE); await see('at the line: Rapla\'s', AREA);
  const wheels = async (car, area, town) => {
    await A.evaluate((c) => __game.setCar(c, true), car); await sleep(500);
    await jump(A, ...LINE); const a = await turn(A);
    await jump(A, ...TOWNSQ); const t = await turn(A);
    // (a 4WD car need not swing far enough here to use its last degrees: tools/drift-score-test.mjs drives it to them)
    check(`${car}: the wheels against a slide`, (car === 'impreza' || a > town + 2) && a <= area && t <= town && t > 40, `${a} degrees in the stadium of ${area}, ${t} in the town of ${town}`);
  };
  await wheels('w201', 70, 50); await wheels('impreza', 60, 50); await wheels('m3', 85, 50);
  await see('a jump on the map to the town: the town\'s', TOWN);
  await A.keyboard.press('KeyH'); await settle(A); await see('H from the town: the start\'s own', START);
  await jump(A, ...LAP.pts[700]); await see('a jump to the lap\'s far side in the woods: the town\'s', TOWN);
  await A.evaluate(() => __game.sim(0.2)); await A.keyboard.press('KeyR'); await settle(A); await see('R there: still the town\'s', TOWN);
  await garage(A); await drive(A); await see('the garage and DRIVE there: as where the car then stands', stadiumShare(...(await lock(A)).at) === 1 ? AREA : TOWN);
  await jump(A, ...LAP.pts[700]); await garage(A); await A.evaluate(() => __game.setCar('f40')); await sleep(900); await drive(A);
  await see('another car taken there: the same', stadiumShare(...(await lock(A)).at) === 1 ? AREA : TOWN);
  await A.click('[data-act="track-toome"]'); await settle(A); await see('the AHVENISTO button: the start\'s own', START);
  await jump(A, ...DRIFT.mid[Math.round(DRIFT.mid.length * 0.4)]); await see('a jump onto the drift loop: Rapla\'s', AREA);
  await A.keyboard.press('KeyR'); await settle(A); await see('R there: Rapla\'s', AREA);
  // over the line on the lap, out and in again, a step at a time as the frame does it
  const over = await A.evaluate((P) => {
    const g = __game, c = g.car, d = (v) => v * 180 / Math.PI, out = [], n = P.length;
    for (const [a, b] of [[370, 420], [1240, 1290]]) {
      const seen = [];
      for (let i = a; i < b; i++) { const [x, z] = P[i % n], [x1, z1] = P[(i + 1) % n]; g.place({ x, z, yaw: Math.atan2(x1 - x, -(z1 - z)) }, true); g.sim(1 / 60); seen.push(d(g.world.oppLockHot)); }
      out.push({ from: Math.round(seen[0]), to: Math.round(seen.at(-1)), step: +Math.max(...seen.slice(1).map((v, k) => Math.abs(v - seen[k]))).toFixed(1) });
    }
    return out;
  }, LAP.pts);
  check('along the lap over the line it goes down and comes back a few degrees at a time', over[0].from === 85 && over[0].to === 50 && over[1].from === 50 && over[1].to === 85 && over.every((o) => o.step < 3), JSON.stringify(over));
  // somebody else out in the town: watching them changes nothing of ours, jumping to them does
  const B = await open('LockB', 'city=hameenlinna', 'w201'); await jump(B, ...TOWNSQ);
  await jump(A, ...LINE);
  const id = await B.evaluate(() => __game.mp().id);
  await until(A, (i) => !!__game.mp().poseOf(i), 20000, id);
  await A.evaluate((i) => __game.watch().start(i), id); await until(A, () => __game.watch().active, 10000); await sleep(1500);
  await see('watching somebody in the town: our car\'s own spot counts', AREA);
  await until(A, () => __game.watch().view && !document.querySelector('#watch .jump').classList.contains('off'), 30000);
  await A.keyboard.press('KeyJ'); await until(A, () => !__game.watch().active, 20000); await settle(A);
  await see('jumping to them: the town\'s', TOWN);
  check('no page errors', !A.errs.length && !B.errs.length, [...A.errs, ...B.errs].join(' | '));
  await A.context().close(); await B.context().close();
  const C = await open('LockC', 'city=hameenlinna&opprate=0', 'm3'); await jump(C, ...LINE); const l = await lock(C);
  check('?opprate=0: the lock alone, the wheels as quick as everywhere else', l.is === '60 70 85 0 0', at(l));
  await C.context().close();
}
// ---- Rapla as everybody plays it (no ?fin=1): the wheels quicker against a wide slide alone, and not as quick as Ahvenisto's (Martin, 23 Dec 2026)
if (ONLY.includes('rapla')) for (const [q, want] of [['', KART], ['&opprate=0', '60 70 85 0 20'], ['&opprate=90&oppfrom=0', AREA]]) {
  const p = await open('LockR', `fin=0&city=rapla${q}`, 'm3'), l = await lock(p);
  check(`Rapla as everybody plays it${q ? ` with ${q}` : ''}`, l.is === want && !p.errs.length, `${at(l)} ${p.errs.join(' | ')}`);
  await p.context().close();
}

const cityOf = (p) => p.evaluate(() => (['rpl', 'prn', 'tln', 'hml'].find((c) => document.body.classList.contains(c)) || 'trt'));
const BODY = { tartu: 'trt', tallinn: 'tln', parnu: 'prn', rapla: 'rpl', hameenlinna: 'hml' }, WANT = { tartu: '50 0 0 0 0', tallinn: '50 0 0 0 0', parnu: '50 0 0 0 0', rapla: KART, hameenlinna: START };
async function trips(name, from, list) {
  const p = await open(name, `city=${from}`, 'm3');
  let l = await lock(p); check(`${from}: its own lock`, l.is === WANT[from] && (await cityOf(p)) === BODY[from], at(l));
  for (const [to, how, far] of list) {
    await p.evaluate(() => { window.__left = false; });                 // (a mark that goes with the page: its address can read the same in both cities)
    if (far) { await jump(p, ...far); l = await lock(p); check('  (left from the town, the town\'s lock there)', l.is === TOWN, at(l)); }
    if (how === 'garage') { await garage(p); await p.click(`[data-country="${to === 'hameenlinna' ? 'fi' : 'ee'}"]`); await sleep(500); await p.click(`.tcity [data-city="${to}"]`); await sleep(900); await p.click('#drive'); }
    else {
      if (!(await p.$(`[data-act="city"][data-city="${to}"]`))) { for (const f of await p.$$('#trackpills [data-act="land"]')) { await f.click(); await sleep(300); if (await p.$(`[data-act="city"][data-city="${to}"]`)) break; } }
      await p.click(`[data-act="city"][data-city="${to}"]`);
    }
    await until(p, () => window.__left === undefined && !!window.__game?.car, 240000); await driving(p); await settle(p); await sleep(500);
    l = await lock(p); check(`to ${to} by the ${how === 'garage' ? 'garage' : 'city button'}`, l.is === WANT[to] && (await cityOf(p)) === BODY[to], at(l));
    if (to === 'hameenlinna') { await p.keyboard.press('KeyH'); await settle(p); l = await lock(p); check('  and H there', l.is === START, at(l)); await jump(p, ...LINE); l = await lock(p); check('  and Rapla\'s at the line', l.is === AREA, at(l)); }
  }
  check(`${name}: no page errors`, !p.errs.length, p.errs.join(' | '));
  await p.context().close();
}
const go = [];
if (ONLY.includes('trips')) go.push(trips('Trips1', 'rapla', [['hameenlinna', 'button'], ['tartu', 'button', TOWNSQ], ['hameenlinna', 'garage'], ['rapla', 'garage']]));
if (ONLY.includes('trips2')) go.push(trips('Trips2', 'hameenlinna', [['tallinn', 'garage'], ['hameenlinna', 'button'], ['parnu', 'button', TOWNSQ], ['hameenlinna', 'garage']]));
if (go.length) { console.log('\nFROM CITY TO CITY'); await Promise.all(go); }
await b.close();
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
