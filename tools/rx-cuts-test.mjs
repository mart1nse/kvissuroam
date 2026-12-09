// The Audru rallycross's corner cut penalties (src/race/rxrules.js; Martin 8 Dec 2026 17:57, "ok lets go for it without any
// markers on track"): free up to 1.5 m past a bend's inside border, +2 s to 2.5 m, +5 s further, once a bend a lap, his moved
// bends further out; nothing outside a bend. Behind a tyre wall (9 Dec 2026): the lap cancelled. Drives judgeStep along paths in the page (vite dev server on PORT, 5198).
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
  const { P, N, NX, NZ, WL, WR, BEND, BEND_K, judgeStep, newLap, where } = R;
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
  out.deep = drive(40, 90, (i) => (i >= 60 && i <= 70 ? past(i, 3.3) : 0));
  out.deepAway = drive(30, 90, (i) => (i >= 44 && i <= 50 ? past(i, 3.5) : 0));
  out.twice = drive(40, 95, (i) => (i >= 55 && i <= 60 ? past(i, 2.0) : i >= 70 && i <= 75 ? past(i, 2.2) : 0));
  out.lightDeep = drive(30, 95, (i) => (i >= 40 && i <= 44 ? past(i, 2.0) : i >= 48 && i <= 52 ? past(i, 3.5) : 0));
  // inside the tractor tyre (Martin 9 Dec 2026 17:28: "if i cut the last corner inside the blue/white tractor tire, change
  // penalty from 3s to 5s"): +2 then +5, or +7 at once
  out.tractor = drive(40, 95, (i) => (i >= 55 && i <= 60 ? past(i, 2.0) : i >= 66 && i <= 72 ? past(i, 4.5) : 0));
  out.tractorOnce = drive(40, 95, (i) => (i >= 64 && i <= 72 ? past(i, 5) : 0));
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
  // behind a tyre wall (Martin 9 Dec 2026: "if i cut a rallycross corner fully (exit before the tyre barriers and come back
  // after), then the lap shoul dbe dropped right away"): every wall's run of points, the car out before its first stack and
  // back after its last, m past the stacks' line on their side
  const { WALL_SIDE, WALL_OUT, BEHIND } = R;
  const runs = [];
  for (let i = 0; i < N; i++) if (WALL_SIDE[i]) { const r = runs[runs.length - 1]; if (r && r.e === i - 1) r.e = i; else runs.push({ s: i, e: i }); }
  const wallOff = (i, m) => (WALL_SIDE[i] > 0 ? WL[i] + WALL_OUT[i] + m : -(WR[i] + WALL_OUT[i] + m));
  const round = (r, m) => { const side = WALL_SIDE[r.s], ref = (i) => (WALL_SIDE[i] ? i : r.s);
    return drive(r.s - 12, r.e + 12, (i) => { const k = ((i - r.s + N) % N); if (k > r.e - r.s + 4 && k < N - 4) return 0; const j = ref(i); const o = WALL_SIDE[j] ? wallOff(j, m) : 0; return Math.sign(o) === side ? o : 0; }); };
  out.behind = runs.map((r) => ({ s: r.s, e: r.e, far: round(r, BEHIND + 1.5), hug: round(r, BEHIND - 0.8) }));
  // Martin's red line beside the circuit (audruredline.js): over it from the course and back, +2 s once
  const { RED_LINE } = await import('/src/race/audruredline.js');
  const redDrive = (ease) => { const st = newLap(ease), ev = []; const a = RED_LINE[5], b = RED_LINE[6], mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
    st.i = where(mx, mz).i; st.sec = where(mx, mz).sec;
    for (const o of [-3, -1, 1, 3, 1, -1, -3, -1, 1, 3]) { const e = judgeStep(st, mx + nx * o, mz + nz * o, 0.05); if (e) ev.push(e.cancel || `+${e.pen}`); }
    return { pen: st.pen, ev }; };
  out.red = redDrive(0); out.redS = redDrive(0.4);
  // time off the course (Martin 9 Dec 2026 21:20: more leeway off the outside of a bend): s seconds standing m metres
  // past a border at point i (side: 1 the bend's inside, -1 its outside), then back on the line
  const offFor = (i, side, m, secs) => { const st = newLap(), ev = []; st.i = i; st.sec = Math.floor(((wrap(i - R.FINISH_I)) / N) * R.SECTORS) % R.SECTORS;
    const o = side * BEND[i] > 0 ? WL[i] + m : -(WR[i] + m), sgn = BEND[i] > 0 ? 1 : -1, oo = side > 0 ? (sgn > 0 ? WL[i] + m : -(WR[i] + m)) : (sgn > 0 ? -(WR[i] + m) : WL[i] + m);
    for (let t = 0; t < secs; t += 0.1) { const e = judgeStep(st, P[i][0] + NX[i] * oo, P[i][1] + NZ[i] * oo, 0.1); if (e) { ev.push(e.cancel || `+${e.pen}`); if (e.cancel) break; } }
    return { ev, off: +st.off.toFixed(1), offIn: +(st.offIn || 0).toFixed(1) }; };
  out.out9 = offFor(70, -1, 3, 9); out.out13 = offFor(70, -1, 3, 13); out.in4 = offFor(70, 1, 1.3, 4); out.in6 = offFor(70, 1, 1.3, 6);
  out.straight9 = (() => { let i = 0; for (let k = 0; k < N; k++) if (!BEND[k] && !R.WALL_SIDE[k] && k > 130) { i = k; break; } return { i, ...offFor(i, -1, 3, 9) }; })();
  out.pts = [at(65), at(110), at(582), at(552)];
  out.bendArr = Array.from(BEND);
  return out;
});
// (the plan's bends, when its script's output is at hand: python3 /mnt/project-files/audru-rallycross/penalty-plan/rxzones.py)
let py = null;
try { py = JSON.parse((await import('fs')).readFileSync('/tmp/rxbend.json', 'utf8')).bend; } catch { /* not at hand */ }
if (py) { const diff = r.bendArr.filter((v, i) => v !== py[i]).length; check(diff === 0, 'the bends are the plan\'s maps\' bends', `${diff} points differ`); }
check(r.bends >= 14 && r.bends <= 18, 'bends found', `${r.bends}`);
check(r.red.pen === 2 && r.red.ev.join() === '+2', 'over the red line and back, twice: +2 s once', JSON.stringify(r.red));
check(r.redS.pen === 2, 'the server counts it too', JSON.stringify(r.redS));
check(!r.out9.ev.length, '9 s off the outside of the hook: the lap goes on', JSON.stringify(r.out9));
check(r.out13.ev.includes('TOO LONG OFF THE TRACK'), '13 s off the outside: cancelled (12 s)', JSON.stringify(r.out13));
check(!r.in4.ev.length, '4 s off the inside (in its free metre): the lap goes on', JSON.stringify(r.in4));
check(r.in6.ev.includes('TOO LONG OFF THE TRACK'), '6 s off the inside: cancelled (5 s)', JSON.stringify(r.in6));
check(!r.straight9.ev.length, '9 s off beside a straight: the lap goes on', JSON.stringify(r.straight9));
check(r.middle.pen === 0 && !r.middle.ev.length, 'a lap down the middle: no seconds', JSON.stringify(r.middle));
check(r.free.pen === 0, 'the hook, 1.3 m past the inside: free', JSON.stringify(r.free));
check(r.light.pen === 2, 'the hook, 2 m past: +2 s', JSON.stringify(r.light));
check(r.deep.pen === 5, 'the hook, 3.3 m past (short of the tractor tyre\'s middle): +5 s', JSON.stringify(r.deep));
check(r.deepAway.pen === 5, 'the hook before the tractor tyre, 3.5 m past: +5 s', JSON.stringify(r.deepAway));
check(r.tractor.pen === 7 && r.tractor.ev.join() === '+2,+5', 'inside the tractor tyre after a light cut: +2 then +5', JSON.stringify(r.tractor));
check(r.tractorOnce.pen === 7, 'inside the tractor tyre at once: +7', JSON.stringify(r.tractorOnce));
check(r.twice.pen === 2, 'the same bend cut twice: once', JSON.stringify(r.twice));
check(r.lightDeep.pen === 5, 'light then deep in one bend: 5 s in all', JSON.stringify(r.lightDeep));
check(r.wide.pen === 0, 'wide on the outside: no seconds', JSON.stringify(r.wide));
check(r.moved1.pen === 0 && r.moved2.pen === 2, 'the bend after the hairpin moved out 1.5 m', JSON.stringify([r.moved1, r.moved2]));
check(r.moved3.pen === 0 && r.moved4.pen === 2, 'the link\'s join moved out 1 m', JSON.stringify([r.moved3, r.moved4]));
check(r.archLine[0] >= 0 && r.archLine[1] >= 0 && r.archLine[2] >= 0 && r.archLine[3] < 0, 'the finish line reaches the left tower, not past it', JSON.stringify(r.archLine));
check(r.archIn.pen === 0 && r.archIn.off === 0 && !r.archIn.ev.length, 'through the gantry 2.4 m past the left border: nothing off the course', JSON.stringify(r.archIn));
check(r.archOut.off > 0, 'round the far side of the left tower: off the course', JSON.stringify(r.archOut));
check(r.behind.length >= 8, 'the tyre walls beside the course', r.behind.map((b) => `${b.s}-${b.e}`).join(' '));
for (const w of r.behind) {
  check(w.far.ev.includes('CORNER CUT'), `round behind the wall beside ${w.s}-${w.e}: lap cancelled`, JSON.stringify(w.far));
  check(!w.hug.ev.some((e) => /CUT|OFF|WRONG/.test(e) && !e.startsWith('+')), `along the wall beside ${w.s}-${w.e}, short of behind it: not cancelled`, JSON.stringify(w.hug));
}
console.log(JSON.stringify(r.pts));
await b.close();
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
