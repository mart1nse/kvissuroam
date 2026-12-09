// Gear change sounds in a lap record's replay (Martin 9 Dec 2026: "replays and watching are missing the gear change
// sounds"; src/audio-shift.js remoteShift). In a desktop browser, with the fastest record lap of Toomemägi from the live
// site's board (a replay from before 9 Dec: no gear in it, so its changes are read off the revs):
//  - our own car's positions now carry its gear (multiplayer.js gearOfPose);
//  - watched, the replay's car is heard changing gear: its synthesiser is told of blips (downshifts) and barks (upshifts)
//    and of the gear it is in, and the dial shows that gear;
//  - the same replay with the gear written into it (as a replay made from now on has it) is heard the same way.
// Run with the dev server on 5198: node tools/replay-shift-test.mjs
import { createRequire } from 'node:module';
import { gunzipSync, gzipSync } from 'node:zlib';
import { CARS } from '../src/cars/specs.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const base = 'http://localhost:5198', LIVE = 'https://www.linnaring.com';
let bad = 0;
const check = (name, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note ? `  (${note})` : ''}`); if (!ok) bad++; };

const board = await (await fetch(`${LIVE}/api/board`)).json();
const TRACK = 'toomemagi';
const CAR = Object.keys(board.rp?.[TRACK] || {}).filter((c) => CARS[c] && CARS[c].engine.type !== 'ev' && CARS[c].gears.length > 1)
  .sort((a, b) => board.rp[TRACK][a] - board.rp[TRACK][b])[0];
if (!CAR) { console.log('FAIL no combustion car replay on the live board'); process.exit(1); }
const rpRes = await fetch(`${LIVE}/api/replay?track=${TRACK}&car=${CAR}`);
const rpOld = Buffer.from(await rpRes.arrayBuffer()), rpHead = { 'content-type': 'application/octet-stream', 'x-ms': rpRes.headers.get('x-ms'), 'x-name': rpRes.headers.get('x-name') };
console.log(`     replay: ${TRACK} ${CAR} ${rpHead['x-ms']} ms, ${rpOld.length} bytes`);

// the same replay with the gear written into its flags: read off its revs against its speed as the sender would have had it
function withGears(buf) {
  const a = gunzipSync(buf).toString().split(',').map(Number), [, f, , n] = a, s = CARS[CAR];
  let acc = new Array(f).fill(0), prevFlag = 0, gear = 1, out = a.slice(0, 4);
  for (let i = 0; i < n; i++) {
    const row = a.slice(4 + i * f, 4 + (i + 1) * f);
    for (let k = 0; k < f; k++) acc[k] += row[k];
    const vx = Math.hypot(acc[6] / 100, acc[7] / 100), rpm = acc[14], q = rpm / ((vx / s.wheelRadius) * s.finalDrive * (60 / (2 * Math.PI)));
    if (vx > 4) { let best = gear, e = 0.08; for (let g = 1; g <= s.gears.length; g++) { const d = Math.abs(Math.log(q / s.gears[g - 1])); if (d < e) { e = d; best = g; } } gear = best; }
    const flag = (acc[20] & ~(15 << 14)) | (gear << 14);
    row[20] = flag - prevFlag; prevFlag = flag;
    out.push(...row);
  }
  return gzipSync(out.join(','));
}
const rpNew = withGears(rpOld);

const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function run(body, label) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  await ctx.route('**/api/board', (r) => r.fulfill({ json: board }));
  await ctx.route('**/api/top?**', (r) => r.fulfill({ json: {} }));
  await ctx.route('**/api/replay?**', (r) => r.fulfill({ status: 200, headers: rpHead, body }));
  // what the other cars' synthesisers are told (ours carries `shaft`, theirs does not)
  await ctx.addInitScript(() => {
    window.__heard = { n: 0, blips: 0, barks: 0, yanks: new Set(), gears: new Set(), b: 0, k: 0 };
    const post = MessagePort.prototype.postMessage;
    MessagePort.prototype.postMessage = function (m, ...rest) {
      const s = m?.state, h = window.__heard;
      if (s && s.on === 1 && !('shaft' in s)) {
        h.n++;
        if (s.blip > 0.3 && !(h.b > 0.3)) h.blips++;
        if (s.bark > 0.2 && !(h.k > 0.2)) h.barks++;
        h.b = s.blip || 0; h.k = s.bark || 0;
        if (s.yank > 0) h.yanks.add(s.yankId);
        if (s.gear) h.gears.add(s.gear);
      }
      return post.call(this, m, ...rest);
    };
  });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => check(`no page error: ${e.message}`, false));
  await p.goto(`${base}/?off=100&q=low&trees=old&lite=1&hidden=1`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().board?.rp, null, { timeout: 120000 });
  await p.evaluate(() => { const r = __game.renderer; r.render = () => {}; });
  if (label === 'old') {
    const g = await p.evaluate(() => { const c = __game.car, out = new Array(21); c.gear = 3; __game.mp().pose(c, out); const a = (out[20] >> 14) & 15; c.gear = 1; return a; });
    check('our positions carry our gear', g === 3, `gear 3 sent as ${g}`);
  }
  await p.evaluate(() => __game.board().show());
  await p.waitForSelector(`#board [data-rp="${TRACK}|${CAR}"]`, { timeout: 30000 });
  await p.click(`#board [data-rp="${TRACK}|${CAR}"]`);
  await p.waitForFunction(() => __game.mp().replay?.rp.run, null, { timeout: 120000 });
  const dials = new Set();
  const t0 = Date.now();
  while (Date.now() - t0 < 25000) {
    await p.waitForTimeout(500);
    dials.add(await p.evaluate(() => document.querySelector('#gear')?.textContent || ''));
  }
  const h = await p.evaluate(() => { const h = window.__heard; return { n: h.n, blips: h.blips, barks: h.barks, yanks: h.yanks.size, gears: [...h.gears].sort(), state: __game.audio?.ctx?.state }; });
  const t = await p.evaluate(() => __game.mp().replay?.rp.t || 0);
  console.log(`     ${label}: ${t.toFixed(1)} s of the lap played, ${h.n} words to its synthesiser, gears ${h.gears.join(' ')}, dial ${[...dials].join(' ')}`);
  check(`${label}: the replay's car is heard`, h.n > 100, `${h.n}`);
  check(`${label}: its upshifts bark and swing`, h.barks >= 2 && h.yanks >= 2, `${h.barks} barks, ${h.yanks} swings`);
  check(`${label}: its downshifts blip`, h.blips >= 1, `${h.blips} blips`);
  check(`${label}: its synthesiser knows the gear`, h.gears.length >= 2, h.gears.join(' '));
  if (label === 'new') check(`${label}: the dial shows its gear`, [...dials].some((d) => /^D[2-7]$/.test(d)), [...dials].join(' '));
  await ctx.close();
}
await run(rpOld, 'old');
await run(rpNew, 'new');
await browser.close();
console.log(bad ? `FAILED ${bad}` : 'ok');
process.exit(bad ? 1 : 0);
