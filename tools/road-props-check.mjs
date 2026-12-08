// Street furniture on the carriageway: counts the surveyed props whose footprint overlaps the painted
// road of a street or main road, and what src/world/roadprops.js does with them (moved to the
// pavement or left out). Hand-made places (overPaint) are not known here, so a few props this
// lists are skipped in the game. Run: node tools/road-props-check.mjs [parnu] [--list]
// (Pärnu also clears cycle and foot paths, as src/main.js asks for it there.)
import { readFileSync } from 'node:fs';
import { fixRoadProps, AUDRU_AREA } from '../src/world/roadprops.js';

const parnu = process.argv.includes('parnu');
const dir = parnu ? '../public/data/prn/' : '../public/data/';
const data = JSON.parse(readFileSync(new URL(`${dir}props.json`, import.meta.url)));
const vectors = JSON.parse(readFileSync(new URL(`${dir}vectors.json`, import.meta.url)));
const opts = parnu ? { paths: true, keep: AUDRU_AREA } : {};
const NAMES = ['lamp', 'pole', 'signal', 'bench', 'bin', 'rack', 'box', 'zebra', 'bollard', 'lantern'];
const name = (k) => (k >= 10 ? 'sign' : NAMES[k]);

const t0 = performance.now();
const { moved, removed, cleared } = fixRoadProps(data, vectors, new Set(), opts);
const ms = performance.now() - t0;
const tally = (list) => {
  const t = {};
  for (const m of list) t[name(m.kind)] = (t[name(m.kind)] || 0) + 1;
  return Object.entries(t).sort((a, b) => b[1] - a[1]).map(([k, n]) => `${n} ${k}`).join(', ');
};
for (const [label, test] of [['roads', (m) => !m.path], ['paths', (m) => m.path]]) {
  if (label === 'paths' && !parnu) continue;
  console.log(`${label}: moved to the side ${moved.filter(test).length} (${tally(moved.filter(test))})`);
  console.log(`${label}: left out ${removed.filter(test).length} (${tally(removed.filter(test))})`);
}
console.log(`(${ms.toFixed(0)} ms)`);
if (process.argv.includes('--list')) {
  for (const m of moved) console.log('moved', m.id, name(m.kind), m.road, m.from.join(','), '->', m.to.join(','));
  for (const m of removed) console.log('removed', m.id, name(m.kind), m.road, m.at.join(','));
}
// a second pass must find nothing left on the road
const again = fixRoadProps(data, vectors, cleared, opts);
if (again.moved.length || again.removed.length) { console.log(`FAIL: ${again.moved.length + again.removed.length} props still on the road after moving`); process.exit(1); }
console.log('ok: nothing moved is still on the road');
