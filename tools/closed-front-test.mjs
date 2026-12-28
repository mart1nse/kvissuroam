// When an old front opens (src/world/closedfront.js): cars driven past, up to and away from a door by the rule alone. No page, a moment.
//   node tools/closed-front-test.mjs
import fs from 'node:fs';
const src = fs.readFileSync(new URL('../src/world/closedfront.js', import.meta.url), 'utf8');
const { RULE, wantsOpen } = await import(`data:text/javascript,${encodeURIComponent(`${src.match(/export const RULE = .*/)[0]}\n${src.match(/export function wantsOpen[\s\S]*?\n}/)[0]}`)}`);
const FADE = +src.match(/FADE = ([\d.]+)/)[1];
let bad = 0;
const ok = (what, good, more = '') => { if (!good) bad++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${more ? ` (${more})` : ''}`); };
// straight at the door at so many km/h: the seconds between the door standing whole open and the car reaching it
for (const kmh of [20, 50, 100, 160]) {
  const v = kmh / 3.6; let k = 0, was = false, left = null;
  for (let d = 200; d > 0; d -= v / 60) { was = wantsOpen({ out: d, along: d, v, was }); k = Math.min(1, Math.max(0, k + (was ? 1 : -1) / 60 / FADE)); if (k === 1 && left === null) left = d / v; }
  ok(`${kmh} km/h: open in time`, left > 0.8, `${left?.toFixed(1)} s before the door`);
}
let turns = 0, was = false;
for (let i = 0; i < 2000; i++) { const d = RULE.NEAR + 4 * Math.sin(i / 20), now = wantsOpen({ out: d, along: d, v: 0, was }); if (now !== was) turns++; was = now; }
ok('to and fro at its edge: it stays open', turns === 1, `${turns} turns`);
ok('from the other side of the house: shut', !wantsOpen({ out: 20, along: -20, v: 5, was: false }));
ok('far away: shut', !wantsOpen({ out: 95, along: 95, v: 60, was: false }));
ok('another car right at the door: open', wantsOpen({ out: 150, along: 150, v: 0, was: false, guest: 6 }));
ok('on a lap: shut, another car there too', !wantsOpen({ out: 10, along: 10, v: 20, was: false, guest: 6, busy: true }));
ok('in the house, whatever else: open', wantsOpen({ out: 10, along: -10, v: 0, was: false, inside: true, busy: true }));
process.exit(bad ? 1 : 0);
