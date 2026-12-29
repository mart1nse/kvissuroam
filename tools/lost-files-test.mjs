// A line that drops for some seconds in the middle of a start and nothing is missing afterwards (src/surefetch.js; Martin, 29 Dec 2026: "parts of the
// city it seems were never built, also car sound was from build 1"). The map's own first files come, then every request for the ground, the houses,
// the pictures and the sound is refused for `down` seconds; a while after that the squares, the ground's photos, the houses and the engine have to stand
// there as on a page that lost nothing. With q=...&surefetch=0 it shows what a player saw (the sound's own asking again stays).
//   node tools/lost-files-test.mjs [q=city=helsinki] [down=10] [port=5198]      (dev server; a minute; nothing is drawn)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)]));
const q = arg.q || 'city=helsinki', down = +(arg.down || 10);
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
async function start(cut) {
  const c = await b.newContext({ viewport: { width: 960, height: 540 } });
  await c.addInitScript(() => { for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) WebGL2RenderingContext.prototype[k] = () => {}; });
  // (the browser's own way to the sound's worklets cannot be refused by the test, so the asking is)
  if (cut) await c.addInitScript((ms) => {
    const add = AudioWorklet.prototype.addModule; let from = 0;
    AudioWorklet.prototype.addModule = function (u) { from ||= performance.now(); return performance.now() - from < ms ? Promise.reject(new DOMException('Unable to load a worklet\'s module.', 'AbortError')) : add.call(this, u); };
  }, down * 1000);
  let refused = 0; let from = 0; const what = {};
  if (cut) await c.route(/^[a-z]+:\/\/[^/]+\/(data\/(?!.*(meta|vectors|coarse|props|signs))|models\/)/, (r) => {
    from ||= Date.now();
    if (Date.now() - from > down * 1000) return r.continue();
    const k = new URL(r.request().url()).pathname.replace(/[^/]*$/, ''); what[k] = (what[k] || 0) + 1; refused++;
    return r.abort('connectionreset');
  });
  const p = await c.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${arg.port || 5198}/?drive&nointro&noonline&${q}`);
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 180000 });
  await p.mouse.click(480, 270); await p.keyboard.press('ArrowUp');
  await p.waitForTimeout(Math.max(40, (cut ? down : 0) + 15) * 1000);
  const r = await p.evaluate(() => {
    const g = __game, { x, z } = g.car, names = {}, squares = {};
    g.scene.traverse((o) => { if (o.isMesh && /houses/.test(o.name)) names[o.name] = (names[o.name] || 0) + 1; });
    for (const s of g.world.sectors.values()) if (s.d < 250) squares[s.state] = (squares[s.state] || 0) + 1;
    const t = g.terrain(), tiles = {};
    for (const ch of t.tiles()) if (ch.d < ch.half + 60) tiles[ch.state] = (tiles[ch.state] || 0) + 1;
    return { x: Math.round(x), z: Math.round(z), squares, tiles, names, synth: g.audio?.synthOn?.() };
  });
  await c.close();
  return { ...r, refused, what: Object.entries(what).map(([k, n]) => `${k} ${n}`).join(', '), errs };
}
const [as, lost] = await Promise.all([start(false), start(true)]);
await b.close();
console.log('as ever ', JSON.stringify(as)); console.log('line cut', JSON.stringify(lost));
let bad = 0;
const check = (ok, s) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${s}`); if (!ok) bad++; };
const all = (o, k) => Object.keys(o).length === 1 && o[k] > 0, sum = (o) => Object.values(o).reduce((a, n) => a + n, 0);
check(as.synth && all(as.squares, 'ready') && all(as.tiles, 'hi') && sum(as.names) > 0, 'a page that lost nothing has its squares, ground, houses and engine');
check(lost.refused > 5, `${lost.refused} requests refused`);
check(all(lost.squares, 'ready'), 'every map square near the car'); check(all(lost.tiles, 'hi'), 'every ground photo near the car');
check(sum(lost.names) >= sum(as.names), `its houses: ${sum(lost.names)} pieces of ${sum(as.names)}`); check(lost.synth, 'the real engine sound');
check(!lost.errs.length, `no page error ${lost.errs.join(' | ')}`);
process.exit(bad ? 1 : 0);
