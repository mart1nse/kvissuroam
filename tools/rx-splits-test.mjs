// Every small course's checkpoints (src/race/*rules.js built on rxrules.js) are met once a lap, in turn, wherever the car goes past them:
// on the middle, by either border, 2 and 6 m past it. Until 29 Dec 2026 their lines ended a metre past the borders and one lap in four of
// Ahvenisto's rallycross went by beside them. No page, a second: node tools/rx-splits-test.mjs
import { register } from 'node:module';
import { readdirSync, readFileSync } from 'node:fs';
register('data:text/javascript,' + encodeURIComponent("export async function load(u, c, n) { if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true }; return n(u, c); }"));
const dir = new URL('../src/race/', import.meta.url);
let bad = 0, seen = 0;
for (const f of readdirSync(dir).filter((q) => /rules\.js$/.test(q) && readFileSync(new URL(q, dir), 'utf8').includes('rxRules('))) {
  for (const [name, R] of Object.entries(await import(new URL(f, dir)))) {
    if (!R?.crossedCp) continue;
    seen++;
    const want = R.CPS.map((c) => (c - R.FINISH_I + R.N) % R.N), wrong = [];
    for (const [nm, off] of [['middle', () => 0], ...[-1, 2, 6].flatMap((m) => [[`left border ${m} m`, (i) => R.WL[i] + m], [`right border ${m} m`, (i) => -R.WR[i] - m]])]) {
      const hits = [];
      let px = 0, pz = 0;
      for (let k = 0; k < R.N; k++) {
        const i = (R.FINISH_I + k) % R.N, x = R.P[i][0] + R.NX[i] * off(i), z = R.P[i][1] + R.NZ[i] * off(i), n = hits.length;
        if (k && n < want.length && (k / R.N) * R.SECTORS >= R.cpSecs(n) && R.crossedCp(n, px, pz, x, z, i) >= 0) hits.push(k);
        px = x; pz = z;
      }
      if (hits.length !== want.length || hits.some((h, q) => Math.abs(h - want[q]) > 2)) wrong.push(`${nm}: ${hits.join(', ') || 'none'}`);
    }
    if (wrong.length || !want.length) bad++;
    console.log(`${wrong.length || !want.length ? 'FAIL' : 'ok  '} ${f} ${name}: ${want.length} checkpoint${want.length > 1 ? 's' : ''}, ${want.join(' and ')} m from the line${wrong.length ? `; ${wrong.join('; ')}` : ''}`);
  }
}
if (seen < 7) { bad++; console.log(`FAIL only ${seen} courses found`); }
process.exit(bad ? 1 : 0);
