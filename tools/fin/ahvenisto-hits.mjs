// The places cars hit Ahvenisto's barriers (src/world/hml/impacts.js), as JSON for tools/fin/ahvenisto-line.py:
// [{ s, from, hard, x, z }]   node tools/fin/ahvenisto-hits.mjs
import fs from 'node:fs';
import { turnAhead, impactPlaces } from '../../src/world/hml/impacts.js';
const read = (f) => JSON.parse(fs.readFileSync(new URL(`../../src/${f}`, import.meta.url)));
const P = read('race/ahvenisto.json').pts, runs = read('world/hml/ahvenisto-rails.json').runs;
console.log(JSON.stringify(impactPlaces(P, turnAhead(P), runs).map((h) => {
  let left = h.at, k = 0;
  const q = h.run.pts, len = (i) => Math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]);
  while (k + 2 < q.length && left > len(k)) left -= len(k++);
  const t = Math.min(1, left / (len(k) || 1));
  return { s: h.s, from: h.from, hard: +h.hard.toFixed(2), x: +(q[k][0] + (q[k + 1][0] - q[k][0]) * t).toFixed(2), z: +(q[k][1] + (q[k + 1][1] - q[k][1]) * t).toFixed(2) };
})));
