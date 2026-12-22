// The stretch before each lap's start line where a standing car is no obstacle (src/race/gatezone.js), without a browser:
// a bus across the road, along it at either edge and half on the line counts, one well before it, well past it or on the
// lap's far side does not. Usage: node tools/start-gate-unit.mjs
import fs from 'fs';
import { createRequire } from 'module';
import { createStartGates, beforeLine } from '../src/race/gatezone.js';
const { build } = createRequire(import.meta.url)('esbuild');
const src = (f) => JSON.stringify(new URL(`../src/${f}`, import.meta.url).pathname);
const out = await build({ stdin: { contents: `export { SM_RULES } from ${src('race/smrules.js')}; export { AUDRU_RX } from ${src('race/rxrules.js')};`, resolveDir: '.' }, bundle: true, format: 'esm', write: false, logLevel: 'silent' });
const { SM_RULES, AUDRU_RX } = await import(`data:text/javascript;base64,${Buffer.from(out.outputFiles[0].text).toString('base64')}`);
let fails = 0;
const check = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) fails++; };
const BUS = 6;
const lap = (f) => { const T = JSON.parse(fs.readFileSync(new URL(`../src/race/${f}.json`, import.meta.url))); return { P: T.pts, line: 0, w: T.hw[0], before: 80 }; };
const rx = (R) => ({ P: R.P, line: R.FINISH_I, w: Math.max(R.WL[R.FINISH_I], R.WR[R.FINISH_I]), before: 60 });
const LAPS = { 'Toomemägi': lap('track'), 'Pirita-Kose': lap('pirita'), 'Audru': lap('audru'), 'Rapla KART': lap('rapla'), 'Ahvenisto': lap('ahvenisto'), 'Rapla SUPERMOTO': rx(SM_RULES), 'Audru rallycross': rx(AUDRU_RX) };
for (const [name, { P, line, w, before }] of Object.entries(LAPS)) {
  const N = P.length, gate = createStartGates([beforeLine(P, line, w, before)]);
  // m metres along the lap from its line (minus: before it), side metres to the right
  const at = (m, side = 0) => {
    let i = line, left = Math.abs(m); const dir = m < 0 ? N - 1 : 1;
    while (left > 0) { const j = (i + dir) % N, l = Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]); if (l > left) break; left -= l; i = j; }
    const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    return [P[i][0] - (b[1] - a[1]) / l * side, P[i][1] + (b[0] - a[0]) / l * side];
  };
  let miss = 0;
  for (let m = -before; m <= 6; m += 0.5) for (const side of [-w, -w / 2, 0, w / 2, w]) if (!gate(...at(m, side), 2.1)) miss++;
  let far = 0, far0 = 0;
  for (let m = 25; m < N * 2; m += 5) { const q = at(m); let d = Infinity; for (let b = -before; b <= 8; b += 2) { const p = at(b); d = Math.min(d, Math.hypot(p[0] - q[0], p[1] - q[1])); } if (d > w + BUS + 4) { far0++; if (gate(...q, BUS)) far++; } }
  check(!miss && !far && far0 > 20, `${name}: from ${before} m before the line to 6 m past it a car anywhere on the road counts (${miss} places missed), none of ${far0} places elsewhere on the lap (${far})`);
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
