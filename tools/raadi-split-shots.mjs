// Raadi stage split times on the screen (Martin 30 Nov 2026: three split lines, src/race/raadirules.js SPLITS):
// a recorded run (tools/fixtures/replays-raadi) fed to the stage's judge, a picture at each split line: the first
// run in the car (only its time), then the same run 1.5 s slower against it (ME) and a record set in the board (BEST),
// on desktop and on phones.
//   npm run build, then node tools/raadi-split-shots.mjs [out dir]   (starts wrangler dev on 8791 itself)
import { createRequire } from 'module';
import fs from 'fs';
import { gunzipSync } from 'node:zlib';
import { spawn } from 'node:child_process';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const PORT = 8791, base = `http://127.0.0.1:${PORT}`, CAR = 'impreza';
const OUT = process.argv[2] || '/tmp/raadi-split-shots';
fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const a = gunzipSync(fs.readFileSync(new URL(`./fixtures/replays-raadi/${CAR}.gz`, import.meta.url))).toString().split(',').map(Number);
const pts = []; { let x = 0, z = 0; for (let i = 0; i < a[3]; i++) { x += a[4 + i * 21] / 100; z += a[5 + i * 21] / 100; pts.push([x, z]); } }
for (let i = 1; i <= 30; i++) { const e = pts.at(-1), q = pts.at(-2); pts.push([e[0] + (e[0] - q[0]), e[1] + (e[1] - q[1])]); }

const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--persist-to', `/tmp/split-shots-${process.pid}`],
  { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
const stop = () => { try { process.kill(-dev.pid); } catch { /* gone */ } };
process.on('exit', stop);
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const check = (ok, text) => { if (!ok) bad++; console.log(`${ok ? 'OK  ' : 'FAIL'} ${text}`); };
for (const [name, opts] of [['desktop', { viewport: { width: 1280, height: 720 } }],
  ['844x390', { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 }],
  ['800x304', { viewport: { width: 800, height: 304 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 }]]) {
  const p = await (await b.newContext(opts)).newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`${base}/?raadi=1&q=low&trees=old`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.stage?.(), null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, CAR);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 });
  // a run fed to the stage's judge at 0.1 s a step, `slow` s later at each step's end; stops `upTo` split lines in
  const run = async (slow, upTo) => {
    await p.evaluate(() => { const s = __game.stage(); if (window.__stUpdate) s.update = window.__stUpdate; s.goStart(); });
    await p.waitForFunction(() => { const s = __game.stage(); s.countLeft = 0; return s.phase === 'run'; }, null, { timeout: 180000, polling: 200 });
    return p.evaluate(({ pts, slow, upTo }) => {
      const s = __game.stage(), car = __game.car, id = car.spec.id, mp = __game.mp();
      window.__stUpdate ||= s.update;
      mp.submitLap = () => {};
      s.update = () => {};
      let time = car.time;
      car.vx = car.vy = 0;
      const k = slow / pts.length;
      for (let i = 0; i < pts.length && s.phase === 'run'; i++) {
        car.x = pts[i][0]; car.z = pts[i][1]; car.time = time += 0.1 + k;
        window.__stUpdate.call(s, car, id, id.toUpperCase(), 0.1, 'kb');
        if (s.splits.length >= upTo) break;
      }
      return { phase: s.phase, splits: s.splits.slice(), run: s.runs.at(-1), pill: document.querySelector('#stagesplit')?.textContent, hidden: document.querySelector('#stagesplit')?.classList.contains('hidden'), msg: document.querySelector('#stage .msg')?.textContent };
    }, { pts, slow, upTo });
  };
  const shot = async (f) => { await p.waitForTimeout(400); await p.screenshot({ path: `${OUT}/${name}-${f}.png` }); };
  // the first run: times only
  const r1 = await run(0, 1);
  check(!r1.hidden && /^SPLIT 1\/3/.test(r1.pill) && !/ME|BEST/.test(r1.pill), `${name} first run, split 1: "${r1.pill}"`);
  await shot('1-first');
  const r1b = await run(0, 9);
  check(r1b.phase === 'done' && r1b.run?.splits?.length === 3 && r1b.run.cp === '117,309,705', `${name} first run finished with splits ${JSON.stringify(r1b.run?.splits)}`);
  // the same run 1.5 s slower: ME + at each line; a record 2 s faster than it in the board: BEST
  await p.evaluate(({ car, run }) => {
    const bd = __game.mp().board || {};
    bd.raadi ||= { allTime: [], today: [] };
    bd.raadi.allTime = [{ car, name: 'Fastest', ms: run.ms - 2000, at: run.at }];
    bd.raadi.refs = [{ car, cp: run.cp, name: 'Fastest', ms: run.ms - 2000, splits: run.splits.map((v, k) => v - 600 * (k + 1)) }];
  }, { car: CAR, run: r1b.run });
  for (const n of [1, 2, 3]) {
    const r = await run(1.5, n);
    check(!r.hidden && new RegExp(`^SPLIT ${n}/3`).test(r.pill) && /ME\+/.test(r.pill) && /BEST\+/.test(r.pill), `${name} second run, split ${n}: "${r.pill}" · panel "${r.msg}"`);
    await shot(`2-split${n}`);
  }
  await p.waitForTimeout(3300);
  const left = await p.evaluate(() => ({ hidden: document.querySelector('#stagesplit').classList.contains('hidden'), msg: document.querySelector('#stage .msg')?.textContent }));
  check(left.hidden && /^SPLIT 3\/3/.test(left.msg), `${name} after 3 s: the pill gone, the panel line keeps it ("${left.msg}")`);
  await shot('3-after');
  // pill inside the screen
  const box = await p.evaluate(() => { const s = __game.stage(); const r = document.querySelector('#stage').getBoundingClientRect(); return { w: innerWidth, r: r.right, b: r.bottom }; });
  check(box.r <= box.w, `${name} stage panel inside the screen (${JSON.stringify(box)})`);
  check(!errs.length, `${name} no page errors ${errs.slice(0, 2).join(' | ')}`);
  await p.context().close();
}
await b.close(); stop();
process.exit(bad ? 1 : 0);
