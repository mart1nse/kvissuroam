// The trees' files on a line that does not bring them (loadTrees and treesBy in src/trees/index.js): the page opens all the same, with the painted
// trees, whether a file is refused or never answered (then after `treesby` ms, 20 s where the address does not say).
//   node tools/trees/late-test.mjs [q=city=tartu]      (dev server on 5198 or PORT; a minute; nothing is drawn, the programs asked for say which trees stand)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const q = (process.argv.slice(2).find((a) => a.startsWith('q=')) || 'q=city=tartu').slice(2), PORT = process.env.PORT || 5198;
const b = await chromium.launch();
async function start(extra, last) {
  const c = await b.newContext({ viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (Linux; Android 15; Phone) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
  await c.addInitScript(() => {
    const P = WebGL2RenderingContext.prototype, { shaderSource } = P;
    window.__far = 0;
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) P[k] = () => {};
    P.shaderSource = function (s, t) { if (/uniform[^;]*\buOne\b/.test(t)) window.__far++; return shaderSource.call(this, s, t); };      // (the new trees' far form: src/trees/views.js)
  });
  let asked = 0;
  if (last) await c.route(/\/data\/trees\/spruce[^/]*\.bin/, (r) => { asked++; return last(r); });
  const p = await c.newPage(), errs = [], said = [];
  p.on('pageerror', (e) => errs.push(e.message));
  p.on('console', (m) => { if (/^trees:/.test(m.text())) said.push(m.text()); });
  await p.goto(`http://localhost:${PORT}/?${q}&warmgate=1${extra}`);
  await p.waitForFunction(() => window.__settled, null, { timeout: 90000 });
  const r = await p.evaluate(() => ({ far: __far, up: !!window.__gameUp, ms: window.__settled }));
  await c.close();
  return { ...r, errs, said, asked };
}
let bad = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad++; };
const as = await start('', null), gone = await start('', (r) => r.fulfill({ status: 404, body: '' })), never = await start('&treesby=3000', () => {});
await b.close();
check(as.up && as.far > 0 && !as.said.length && !as.errs.length, `all files in: the new trees, settled after ${as.ms} ms ${as.said.concat(as.errs).join(' | ')}`);
check(gone.up && gone.asked > 0 && !gone.far && gone.said.length === 1 && !gone.errs.length, `a file refused: the painted trees, after ${gone.ms} ms (${gone.said.concat(gone.errs).join(' | ')})`);
check(never.up && never.asked > 0 && !never.far && never.said.length === 1 && !never.errs.length, `a file never answered: the painted trees, after ${never.ms} ms (${never.said.concat(never.errs).join(' | ')})`);
process.exit(bad ? 1 : 0);
