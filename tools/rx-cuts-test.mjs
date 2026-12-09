// The Audru rallycross's corner cut penalties (src/race/rxrules.js; Martin 8 Dec 2026 17:57, "ok lets go for it without any
// markers on track"): free up to 1.5 m past a bend's inside border, +2 s to 2.5 m, +5 s further, once a bend a lap, his moved
// bends further out; nothing outside a bend. Drives judgeStep along paths in the page (vite dev server on PORT, 5198).
//   node tools/rx-cuts-test.mjs
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
let fails = 0;
const check = (ok, what, d = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); if (!ok) fails++; };
const b = await chromium.launch();
const p = await b.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/src/race/rxrules.js`).catch(() => {});
const r = await p.evaluate(async () => {
  const R = await import('/src/race/rxrules.js');
  const { P, N, NX, NZ, WL, WR, BEND, BEND_K, judgeStep, newLap } = R;
  const wrap = (i) => ((i % N) + N) % N;
  // a lap's drive from point i0 to i1 along the middle, with a sideways move at the points listed: off(i) m to the left
  const drive = (i0, i1, off) => {
    const st = newLap(), ev = [];
    st.i = i0; st.sec = Math.floor(((wrap(i0 - R.FINISH_I)) / N) * R.SECTORS) % R.SECTORS;
    for (let k = i0; k <= i1; k++) {
      const i = wrap(k), o = off(i);
      const e = judgeStep(st, P[i][0] + NX[i] * o, P[i][1] + NZ[i] * o, 0.05);
      if (e) ev.push(e);
    }
    return { pen: st.pen, ev: ev.map((e) => e.cancel || `+${e.pen}`) };
  };
  // the inside's offset at a point: past its inside border by m
  const past = (i, m) => (BEND[i] > 0 ? WL[i] + m : -(WR[i] + m));
  const outside = (i, m) => (BEND[i] > 0 ? -(WR[i] + m) : WL[i] + m);
  const at = (i) => ({ i, side: BEND[i], k: BEND_K[i] });
  const out = {};
  out.bends = Math.max(...BEND_K) + 1;
  out.middle = drive(0, N - 1, () => 0);
  // the hook's left-hander (no move): points 60-70
  out.free = drive(40, 90, (i) => (i >= 60 && i <= 70 ? past(i, 1.3) : 0));
  out.light = drive(40, 90, (i) => (i >= 60 && i <= 70 ? past(i, 2.0) : 0));
  out.deep = drive(40, 90, (i) => (i >= 60 && i <= 70 ? past(i, 3.5) : 0));
  out.twice = drive(40, 95, (i) => (i >= 55 && i <= 60 ? past(i, 2.0) : i >= 70 && i <= 75 ? past(i, 2.2) : 0));
  out.lightDeep = drive(40, 95, (i) => (i >= 55 && i <= 60 ? past(i, 2.0) : i >= 70 && i <= 75 ? past(i, 3.5) : 0));
  out.wide = drive(40, 90, (i) => (i >= 60 && i <= 64 ? outside(i, 3.0) : 0));
  // his moved bends: 103-117 out 1.5 m (2.5 m past is free there, 3.5 m light), 575-599 out 1 m
  out.moved1 = drive(95, 125, (i) => (i >= 108 && i <= 112 ? past(i, 2.8) : 0));
  out.moved2 = drive(95, 125, (i) => (i >= 108 && i <= 112 ? past(i, 3.6) : 0));
  out.moved3 = drive(565, 605, (i) => (i >= 580 && i <= 584 ? past(i, 2.3) : 0));
  out.moved4 = drive(565, 605, (i) => (i >= 580 && i <= 584 ? past(i, 3.1) : 0));
  // under the finish gantry, between the left border and its left tower (Martin 9 Dec 2026: "if you make the arch, then the
  // time is logged, so no penalty until going over the other side"): the line counts there, nothing off the course
  const F = R.FINISH_I, left = (i, m) => P[i].map((v, c) => v + [NX[i], NZ[i]][c] * (WL[i] + m));
  const through = (m) => R.crossed(...left(F - 1, m), ...left(F + 1, m));
  out.archLine = [through(0.5), through(2.0), through(2.6), through(3.1)];
  const archDrive = (m) => { const st = newLap(), ev = []; st.i = F - 6; st.sec = Math.floor(((wrap(F - 6 - F)) / N) * R.SECTORS) % R.SECTORS; let off = 0;
    for (let k = F - 6; k <= F + 6; k++) { const i = wrap(k), [x, z] = left(i, Math.abs(k - F) <= 3 ? m : 0); const e = judgeStep(st, x, z, 0.05); if (e) ev.push(e); off = Math.max(off, st.off); }
    return { pen: st.pen, off: +off.toFixed(2), ev: ev.map((e) => e.cancel || `+${e.pen}`) }; };
  out.archIn = archDrive(2.4);
  out.archOut = archDrive(4.6);   // (round the far side of the tower, 0.6 m wide)
  out.pts = [at(65), at(110), at(582), at(552)];
  out.bendArr = Array.from(BEND);
  return out;
});
// (the plan's bends, when its script's output is at hand: python3 /mnt/project-files/audru-rallycross/penalty-plan/rxzones.py)
let py = null;
try { py = JSON.parse((await import('fs')).readFileSync('/tmp/rxbend.json', 'utf8')).bend; } catch { /* not at hand */ }
if (py) { const diff = r.bendArr.filter((v, i) => v !== py[i]).length; check(diff === 0, 'the bends are the plan\'s maps\' bends', `${diff} points differ`); }
check(r.bends >= 14 && r.bends <= 18, 'bends found', `${r.bends}`);
check(r.middle.pen === 0 && !r.middle.ev.length, 'a lap down the middle: no seconds', JSON.stringify(r.middle));
check(r.free.pen === 0, 'the hook, 1.3 m past the inside: free', JSON.stringify(r.free));
check(r.light.pen === 2, 'the hook, 2 m past: +2 s', JSON.stringify(r.light));
check(r.deep.pen === 5, 'the hook, 3.5 m past: +5 s', JSON.stringify(r.deep));
check(r.twice.pen === 2, 'the same bend cut twice: once', JSON.stringify(r.twice));
check(r.lightDeep.pen === 5, 'light then deep in one bend: 5 s in all', JSON.stringify(r.lightDeep));
check(r.wide.pen === 0, 'wide on the outside: no seconds', JSON.stringify(r.wide));
check(r.moved1.pen === 0 && r.moved2.pen === 2, 'the bend after the hairpin moved out 1.5 m', JSON.stringify([r.moved1, r.moved2]));
check(r.moved3.pen === 0 && r.moved4.pen === 2, 'the link\'s join moved out 1 m', JSON.stringify([r.moved3, r.moved4]));
check(r.archLine[0] >= 0 && r.archLine[1] >= 0 && r.archLine[2] >= 0 && r.archLine[3] < 0, 'the finish line reaches the left tower, not past it', JSON.stringify(r.archLine));
check(r.archIn.pen === 0 && r.archIn.off === 0 && !r.archIn.ev.length, 'through the gantry 2.4 m past the left border: nothing off the course', JSON.stringify(r.archIn));
check(r.archOut.off > 0, 'round the far side of the left tower: off the course', JSON.stringify(r.archOut));
console.log(JSON.stringify(r.pts));
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
