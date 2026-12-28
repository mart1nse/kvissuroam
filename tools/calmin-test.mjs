// The first half minute on the road (src/calmin.js): node tools/calmin-test.mjs (no page, at once)
import { createCalmIn } from '../src/calmin.js';
let bad = 0;
const is = (what, a, b) => { const ok = JSON.stringify(a) === JSON.stringify(b); if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'BAD '} ${what}${ok ? '' : `: ${JSON.stringify(a)}, not ${JSON.stringify(b)}`}`); };
const c = createCalmIn(), at = (driving, s, placed = -1e9) => { const r = c.step(driving, 1e6 + s * 1000, 1e6, placed); return [c.water, c.mirror, r]; };
is('in the garage both run whole', at(false, 0), [false, false, false]);
is('the road opens: both held, the rate told once', at(true, 1), [true, true, true]);
is('and not again', at(true, 10), [true, true, false]);
is('the water first, after 20 s', at(true, 21), [false, true, false]);
is('then the car, after 30', at(true, 31), [false, false, true]);
is('a jump across the map holds them half as long', [at(true, 100, 1e6 + 99000), at(true, 105, 1e6 + 99000), at(true, 115, 1e6 + 99000)], [[true, true, true], [false, true, false], [false, false, true]]);
is('the garage lets both go', [at(true, 5), at(false, 6)], [[true, true, true], [false, false, true]]);
const o = createCalmIn({ on: false }); o.step(true, 1, 0, 0); is('?calmin=0 holds nothing', [o.water, o.mirror], [false, false]);
process.exit(bad ? 1 : 0);
