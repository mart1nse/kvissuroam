// The running score of back-to-back drag races between two drivers (src/race/dragrules.js dragSeries, Martin 4 Dec 2026).
// node tools/drag-series-test.mjs
import { dragSeries } from '../src/race/dragrules.js';

let fails = 0;
const eq = (what, a, b) => { const ok = JSON.stringify(a) === JSON.stringify(b); if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${JSON.stringify(a)}${ok ? '' : ` (wanted ${JSON.stringify(b)})`}`); };
let t = Date.parse('2026-12-04T10:00:00Z');
const hist = [];
// a race: left, right, who won (0 left, 1 right, -1 nobody); kept as the room keeps it
function race(a, b, w, gap = 60000) {
  t += gap;
  const e = { at: new Date(t).toISOString(), k: 'd', l: [{ name: a, win: w === 0 ? 1 : 0 }, { name: b, win: w === 1 ? 1 : 0 }] };
  const sc = dragSeries(hist, e);
  if (sc) e.sc = sc;
  hist.unshift(e);
  return sc;
}
const prac = (a) => { t += 30000; hist.unshift({ at: new Date(t).toISOString(), k: 'p', l: [{ name: a, win: 1 }, null] }); };
eq('first race', race('Ann', 'Bob', 0), [1, 0]);
eq('rematch, lanes swapped, Ann wins', race('Bob', 'Ann', 1), [0, 2]);
eq('Bob wins', race('Ann', 'Bob', 1), [2, 1]);
prac('Ann');
eq('a practice between keeps it', race('Bob', 'ann', 1), [1, 3]);
eq('no winner keeps the score', race('Ann', 'Bob', -1), [3, 1]);
eq('Ann races Cid: new series', race('Ann', 'Cid', 1), [0, 1]);
eq('back to Bob: starts again', race('Bob', 'Ann', 0), [1, 0]);
eq('Bob races Dan meanwhile in another pair', race('Bob', 'Dan', 0), [1, 0]);
eq('Ann vs Bob after Bob raced Dan: again from 0', race('Ann', 'Bob', 0), [1, 0]);
eq('an hour later: a new series', race('Ann', 'Bob', 0, 3600000), [1, 0]);
eq('same name both lanes: none', dragSeries(hist, { at: new Date(t).toISOString(), k: 'd', l: [{ name: 'X' }, { name: 'x' }] }), null);
eq('practice: none', dragSeries(hist, { at: new Date(t).toISOString(), k: 'p', l: [{ name: 'X' }, null] }), null);
console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
