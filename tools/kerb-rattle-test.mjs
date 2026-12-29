// Kerb rattle check (Martin, 5 Dec 2026: "when driving over track kerbs, make the rattling sounds as it does in circuit
// racing kerbs"; src/race/rattle.js, src/audio-kerb.js). In each city it asks where the rattle is at the middle of
// the kerbs and in the middle of the track, then drives a car along a kerb with two wheels on it and one beside it
// with none, and reads what the sound did. (The FK kart kerbs' data turn sharply at a few points, where a point on
// the line falls between two pieces: 90 % there.)
// Run: npx vite --port 5198 &  node tools/kerb-rattle-test.mjs [port=5198]
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { KERBS as FK } from '../src/world/tln/fkdata.js';

const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
const port = (process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const LAP = JSON.parse(readFileSync(new URL('../src/race/audru.json', import.meta.url)));
const DRESS = JSON.parse(readFileSync(new URL('../src/world/prn/audru-dress.json', import.meta.url)));

// Audru: a lap point's way across, as src/world/prn/audru.js has it
const P = LAP.pts, HW = LAP.hw, N = P.length;
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };
const audruOn = [], audruOff = [];
// (from the kerb's second lap point: its first lies on the rattle's very start, where rounding decides in or out)
for (const k of DRESS.kerbs) for (let j = 1; j < k.n; j += 2) {
  const i = (k.a + j) % N, [nx, nz] = nrm(i), d = k.s * (HW[i] + k.w / 2);
  audruOn.push([P[i][0] + nx * d, P[i][1] + nz * d]);
  audruOff.push([P[i][0], P[i][1]]);
}
const longest = DRESS.kerbs.reduce((a, b) => (b.n > a.n ? b : a));
// a drive along it: the car's middle so that its wheels on that side run down the kerb's middle (and 3 m further in: none)
const audruDrive = (inside) => { const out = []; for (let j = 1; j < longest.n - 1; j++) { const i = (longest.a + j) % N, [nx, nz] = nrm(i), d = longest.s * (HW[i] + longest.w / 2 - 0.75 - inside); out.push([P[i][0] + nx * d, P[i][1] + nz * d]); } return out; };
const fkOn = FK.flatMap((run) => run.map((q) => [q[0] + q[2] * 0.25, q[1] + q[3] * 0.25]));

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
let fail = 0;
const ok = (c, msg) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${msg}`); if (!c) fail++; };
async function city(q, fn) {
  const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message));
  await p.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); });
  await p.goto(`http://localhost:${port}/${q}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
  await p.evaluate(() => __game.startDriving?.());
  await p.waitForTimeout(1500);
  await fn(p);
  ok(!errs.length, `${q || 'Tartu'}: no page errors${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
  await ctx.close();
}
const share = (p, pts, want) => p.evaluate(([pts, want]) => pts.filter(([x, z]) => __game.rattleAt(x, z) === want).length / pts.length, [pts, want]);
// drive the line at 22 m/s for as long as it lasts, the car put on it each frame; what the rattle said, frame by frame
const drive = (p, line) => p.evaluate(async (line) => {
  __game.audio.start();
  const c = __game.car, seen = [];
  for (let j = 0; j + 1 < line.length; j++) {
    const a = line[j], b = line[j + 1];
    c.x = a[0]; c.z = a[1]; c.yaw = Math.atan2(b[0] - a[0], -(b[1] - a[1])); c.vx = 22; c.vy = 0; c.yawRate = 0;
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    const k = __game.audio.kerb;
    seen.push(k ? { w: k.wheels, l: k.level, hz: Math.round(k.hz), real: k.real } : null);
  }
  return seen;
}, line);

await city('?audru=1&city=parnu', async (p) => {
  console.log('Audru:', JSON.stringify(await p.evaluate(() => __game.rattleInfo())), `${DRESS.kerbs.length} kerbs`);
  ok((await share(p, audruOn, 1)) > 0.97, `Audru: kerb middles rattle (${((await share(p, audruOn, 1)) * 100).toFixed(1)} %)`);
  ok((await share(p, audruOff, 0)) === 1, 'Audru: the track\'s middle is quiet');
  const on = await drive(p, audruDrive(0)), heard = on.filter((s) => s && s.w >= 2 && s.l > 0.1);
  ok(heard.length > on.length * 0.8, `Audru: along the longest kerb the rattle plays (${heard.length}/${on.length} frames, ${heard[3]?.hz} Hz at 22 m/s)`);
  ok(heard.some((s) => s.real), 'Audru: the worklet\'s varied rattle plays (public/tyre-worklet.js kerb-rattle)');
  const off = await drive(p, audruDrive(3));
  ok(off.every((s) => !s || s.l === 0), 'Audru: 3 m inside the kerb it is quiet');
});
await city('?city=tallinn', async (p) => {
  console.log('Tallinn:', JSON.stringify(await p.evaluate(() => __game.rattleInfo())));
  ok((await share(p, fkOn, 1)) > 0.9, `FK kart: painted kerbs rattle (${((await share(p, fkOn, 1)) * 100).toFixed(1)} %)`);
});
await city('?riga=1&city=riga', async (p) => {
  const [n, on, off] = await p.evaluate(async () => {
    const { KERBS } = await import('/src/world/riga/bikkerbs.js');
    let n = 0, on = 0, off = 0;
    // (0.15 m in from a kerb's track side, as a white tail runs out to a point; and 3 m in on the road)
    for (const K of KERBS) for (let j = 1; j < K.n; j += 3) { const at = (d) => __game.rattleAt(K.X[j] + K.OX[j] * d, K.Z[j] + K.OZ[j] * d); n++; if (at(K.begins + 0.15) === 3) on++; if (at(-3)) off++; }
    return [n, on, off];
  });
  ok(on > n * 0.97 && off < n * 0.02, `Biķernieki: both tracks' kerbs rattle, at half volume (${on}/${n}), the road beside them does not (${off})`);
});
await city('', async (p) => {
  ok((await p.evaluate(() => __game.rattleInfo().pieces)) === 0, 'Tartu: no circuit kerbs, nothing rattles');
});
await b.close();
console.log(fail ? `${fail} FAILED` : 'all ok');
process.exit(fail ? 1 : 0);
