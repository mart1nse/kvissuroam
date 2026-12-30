// GRAPHICS HIGH that did badly gives way to AUTO at the next visit (src/highword.js; Martin, 30 Dec 2026). No page, no server.
//   node tools/high-word-test.mjs
import { createJudge, givesWay, GFX, BAD, ALIVE } from '../src/highword.js';
let bad = 0;
const is = (what, got, want) => { const ok = got === want; if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${JSON.stringify(got)}${ok ? '' : ` (wanted ${JSON.stringify(want)})`}`); };
const store = (o) => ({ getItem: (k) => o[k] ?? null }), now = 1e12;
const mark = (s) => JSON.stringify({ t: now - s * 1000 });
is('HIGH, nothing noted', givesWay(store({ [GFX]: 'high' }), store({}), now), '');
is('HIGH, slow', givesWay(store({ [GFX]: 'high', [BAD]: 'slow' }), store({}), now), 'slow');
is('HIGH, card lost', givesWay(store({ [GFX]: 'high', [BAD]: 'lost' }), store({}), now), 'lost');
is('AUTO, an old note', givesWay(store({ [GFX]: 'auto', [BAD]: 'slow' }), store({}), now), '');
is('HIGH, this tab died 5 s ago', givesWay(store({ [GFX]: 'high' }), store({ [ALIVE]: mark(5) }), now), 'closed');
is('HIGH, an hour ago', givesWay(store({ [GFX]: 'high' }), store({ [ALIVE]: mark(3600) }), now), '');
is('HIGH, no tab store', givesWay(store({ [GFX]: 'high' }), null, now), '');
// stretches of [seconds, pictures a second], cap
const drive = (list, cap = 0) => { const j = createJudge(); for (const [s, fps] of list) for (let i = 0; i < s * fps; i++) j.frame(1000 / fps, cap); return j; };
is('60 a second', drive([[300, 60]]).bad, false);
is('50 a second (his)', drive([[300, 50]]).bad, false);
is('held to 40 by AUTO', drive([[300, 40]]).bad, false);
is('25 a second', drive([[60, 25]]).bad, true);
is('held to 30 by AUTO', drive([[60, 30]]).bad, true);
is('12 s of 20, then well', drive([[12, 20], [20, 60]]).bad, false);
is('30 s of 25 in five minutes', drive([[270, 60], [30, 25]]).bad, false);
is('30 asked for by the player', drive([[300, 30]], 30).bad, false);
is('30 asked for, 18 given', drive([[60, 18]], 30).bad, true);
const j = drive([[60, 20]]);
for (let i = 0; i < 60 * 200; i++) j.frame(1000 / 60);
is('slow first, then well for long', j.bad, false);
j.reset(); is('picked again', j.bad, false);
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
