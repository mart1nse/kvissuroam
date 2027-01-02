// Ahvenisto's drift runs from the car to the board, and that the timed lap knows nothing of them (Martin, 25 Dec 2026: "go frame by
// frame and ad all the detail of the ddirft track additions. so that both drift and track are dirvable at the same time. add clipping
// zones and test driving thorugh it and the best scoring system you can do", then "make the surface of the walls just a touch softer too,
// so you can just get away with a few brushes there").
//  rules  (no page, some seconds) two whole drives by the simulated driver (tools/fixtures/ahvenisto-run.json) and what is made of them: a run
//         driven straight, one stopped, one that spins, one that crashes, one over the white line, one that cuts the loop: what is at stake is
//         banked or lost, and each goes on to the finish;
//  day    (no page) nothing solid of the drift day where the lap or the layout is driven, nothing standing in another, no car parked there;
//  walls  (no page) a tail's brush on a drift wall leaves the slide alive, a crash is as hard as ever, and a wall that is not soft is as it was;
//  page   on the built game and Hämeenlinna's room: the DRIFT button, a run driven through the nine zones, the box, the server's own count of it, the
//         board and its replay, a worse run that is not sent, what the server refuses, the timed lap beside it, and a run with a spin and a stop in it.
//   npm run build, then node tools/ahvenisto-run-test.mjs [only=rules,day,walls,page] [port=N]   (starts wrangler dev on 8799 itself; some 6 minutes, the first
//   three without the build)
// Run the page's part from a copy nothing edits (git worktree add): wrangler dev builds again when a source file changes.
import { createRequire, registerHooks } from 'node:module';
import { readFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { spawn } from 'node:child_process';
registerHooks({ resolve(s, c, n) { const r = n(s, c); return r.url.endsWith('.json') ? { ...r, importAttributes: { type: 'json' } } : r; } });
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const ONLY = arg.only ? arg.only.split(',') : ['rules', 'day', 'walls', 'page'];
const J = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url)));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let bad = 0, all = 0;
const ok = (name, c, more = '') => { all++; if (!c) bad++; console.log(`${c ? 'ok  ' : 'FAIL'} ${name}${more !== '' ? `  (${more})` : ''}`); return !!c; };

const { runOf, ZONES, GATE, FINISH } = await import('../src/race/ahvdriftrun.js');
const { CARS } = await import('../src/cars/specs.js');
const { dimsOf } = await import('../src/race/raplalimits.js');
const { holdOf } = await import('../src/race/driftscore.js');
const DRIFT = J('../src/world/hml/ahvenisto-drift.json'), LAP = J('../src/race/ahvenisto.json'), FIX = J('./fixtures/ahvenisto-run.json');
// a drive as the rules read it: x, z in cm, heading in thousandths, ten a second
const judge = (d, car = FIX.car) => { const a = []; for (const [x, z, w] of d) a.push(Math.round(x), Math.round(z), 0, Math.round(w)); return runOf(a, d.length, 4, dimsOf(CARS[car]), holdOf(CARS[car])); };
const [GOOD, PLAIN] = FIX.drives;
// (the DRIFT button's place: the line's middle and 20 m back along the straight)
const SPOT = (([a, b]) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [a[0] - (b[0] - a[0]) / l * 20, a[1] - (b[1] - a[1]) / l * 20]; })(LAP.pts);
// (the drive braked to a stand by its sample `at` in two seconds, standing for `hold` s, off again in two; `turn`: turned round by so much on the way to the stand)
const halt = (at, hold, turn = 0) => {
  const o = GOOD.slice(0, at), end = GOOD.length - 1; let f = at - 1;
  const put = (t) => { const i = Math.min(end - 1, Math.floor(f)), k = f - i, p = GOOD[i], n = GOOD[i + 1]; o.push([p[0] + (n[0] - p[0]) * k, p[1] + (n[1] - p[1]) * k, p[2] + (n[2] - p[2]) * k + t]); };
  for (let k = 1; k <= 20; k++) { f += 1 - k / 20; put(turn * k / 20); }
  for (let k = 0; k < hold * 10; k++) put(turn);
  for (let k = 1; f < end; k++) { f = Math.min(end, f + Math.min(1, k / 20)); put(turn); }
  return o;
};

if (ONLY.includes('rules')) {
  console.log('\nTHE RULES');
  const a = judge(GOOD), b = judge(PLAIN), m = a.marks();
  ok('nine zones, five outside and four inside', ZONES.length === 9 && ZONES.filter((z) => z.out).map((z) => z.n).join() === '1,3,5,6,8');
  ok('a good drive is a whole run', a.finished && a.points > 20000 && a.judges > 550 && a.judges < 700, `${a.points} points at x${a.bestCombo.toFixed(1)}, judges ${a.judges / 10}`);
  ok('a plain one is a whole run worth far less by both', b.finished && b.points < a.points * 0.5 && b.judges < a.judges * 0.75, `${b.points}, judges ${b.judges / 10}`);
  ok('the judges\' parts add up to their score', Math.abs(m.line + m.angle + m.style - m.off - a.judges / 10) < 0.11 && m.line <= 60 && m.angle <= 20 && m.style <= 20, JSON.stringify(Object.fromEntries(Object.entries(m).map(([k, v]) => [k, +v.toFixed(1)]))));
  // the same places driven with the nose along the way: no slide, no run
  const straight = GOOD.map((q, i) => { const p = GOOD[Math.max(0, i - 1)], n = GOOD[Math.min(GOOD.length - 1, i + 1)]; return [q[0], q[1], 1000 * Math.atan2(n[0] - p[0], -(n[1] - p[1]))]; });
  const s = judge(straight);
  ok('the same way driven straight is no run', !s.finished && s.points === 0, `${s.points}`);
  // turned the other way in the slide: worth nothing in any zone
  const other = judge(GOOD.map((q, i) => [q[0], q[1], 2 * straight[i][2] - q[2]]));
  ok('nor with the tail out the wrong way', !other.finished || other.points < a.points * 0.05, `${other.points}`);
  const hurt = judge(GOOD.map((q, i) => (i >= 40 && i < 55 ? [q[0], q[1], straight[i][2]] : q)));
  ok('a slide lost and found again goes on, for less', hurt.finished && hurt.points < a.points && hurt.judges < a.judges, `${hurt.points}, judges ${hurt.judges / 10}`);
  // a car with thrusters (27 Dec 2026, "open up tesla for ahvenisto drifting"): while they blow it drives straight as far as the points go, but not for a spin
  {
    const { driftJudge } = await import('../src/race/ahvdriftrun.js'), D = dimsOf(CARS.rocket), H = holdOf(CARS.rocket);
    const run = (d, a = 0, b = 0) => { const j = driftJudge(), loss = []; let under = 0; d.forEach(([x, z, w], i) => { const gas = i >= a && i < b, p = j.points; j.step(x / 100, z / 100, w / 1000, D, H, gas); if (gas) under += Math.max(0, j.points - p); if (j.loss) loss.push(j.loss); }); return { fin: j.finished, on: j.on, pts: j.points, jud: j.judges, under, loss }; };
    const none = run(GOOD), some = run(GOOD, 120, 170), all_ = run(GOOD, 0, 999), tap = run(GOOD, 140, 145);
    ok('metres driven with THRUST are worth nothing, the rest of the run counts', some.fin && some.under === 0 && some.pts < none.pts && some.pts > none.pts * 0.2 && some.jud < none.jud, `${some.pts} and judges ${some.jud / 10} with 5 s of it, ${none.pts} and ${none.jud / 10} without`);
    ok('half a second of it is worth nothing either, and costs less', tap.fin && tap.under === 0 && tap.pts < none.pts && tap.pts > some.pts, `${tap.pts}`);
    ok('a run all under THRUST is on, and worth nothing', all_.fin && all_.pts === 0, `${all_.pts}`);
    const spun = run(halt(150, 1, 6283), 145, 185);
    ok('nor does THRUST hide a spin', spun.loss.includes('SPIN'), spun.loss.join(', '));
  }
  // what is at stake (25 Dec 2026, "more like the most popular drift games"): sample by sample, what was made safe and what was lost
  const { driftJudge, HIT, MAX_S, onCourse, wayAt } = await import('../src/race/ahvdriftrun.js');
  const { DIMS } = await import('../src/race/raplalimits.js');
  const dims = dimsOf(CARS[FIX.car]) || DIMS;
  const watch = (d) => { const j = driftJudge(), o = { banked: [], spun: [], loss: [], most: 0, at: 0, steps: 0 }; for (const [x, z, w] of d) { if (!j.finished) o.steps++; j.step(x / 100, z / 100, w / 1000, dims, holdOf(CARS[FIX.car])); if (j.banked) o.banked.push(j.banked); if (j.spun) o.spun.push(j.spun); if (j.loss) o.loss.push(j.loss); if (j.on) { o.most = Math.max(o.most, j.chain); o.at++; } } return { ...o, end: j.points, judges: j.judges, chain: j.chain, fin: j.finished, on: j.on, over: j.over, why: j.why }; };
  const w0 = watch(GOOD), sum = (l) => l.reduce((p, q) => p + q, 0);
  ok('a clean run loses nothing and all of it is safe at the finish', w0.fin && !w0.spun.length && w0.chain === 0 && Math.abs(sum(w0.banked) - w0.end) <= w0.banked.length, `at stake ${w0.most} at the most, banked ${w0.banked.join(' + ')}`);
  // (straight for longer than a combo lives: what was at stake is banked, and nothing is lost by a hit after it)
  const long = watch(GOOD.map((q, i) => (i >= 150 && i < 176 ? [q[0], q[1], straight[i][2]] : q)));
  ok('going straight for the seconds a combo lives banks it', long.fin && long.banked.length > w0.banked.length && !long.spun.length && long.banked[0] > 200, `banked ${long.banked.join(' + ')}`);
  // (a hit: the car stopped short by a wall for two tenths, its way after it moved back by as much, over `back` tenths)
  const jolt = (at, v, D = GOOD, back = 8) => { const [p, n] = [D[at], D[at + 1]], l = Math.hypot(n[0] - p[0], n[1] - p[1]), ux = -(n[1] - p[1]) / l, uz = (n[0] - p[0]) / l; return D.map((q, i) => { const m = i <= at ? 0 : i <= at + 8 ? (i - at) * v * 10 : (at + 8 + back - Math.min(i, at + 8 + back)) * v * 80 / back; return [q[0] + ux * m, q[1] + uz * m, q[2]]; }); };
  const hard = watch(jolt(150, HIT + 2.6)), soft = watch(jolt(150, 0.8));
  ok('a crash loses what is at stake, and the run goes on', hard.loss.includes('CRASH') && hard.spun[0] > 1000 && hard.end < w0.end && (hard.fin || hard.on), `lost ${hard.spun.join(' + ')}, ${hard.end} at the end`);
  ok('a brush loses nothing', soft.fin && !soft.loss.includes('CRASH') && !soft.spun.length, `${soft.end}`);
  // (2 Jan 2027, "not to delete the points if you brush the wall a bit": the tail against a wall in the slide, the push towards where the nose points; the same push on the nose is a crash)
  { const n = [150, 157, 164, 180, 200, 210].filter((i) => { const t = (GOOD[i][2] / 1000) - Math.atan2(GOOD[i + 1][0] - GOOD[i - 1][0], -(GOOD[i + 1][1] - GOOD[i - 1][1])); return Math.abs(Math.sin(t)) > 0.35; });
    const to = (i) => Math.sign(Math.sin((GOOD[i][2] / 1000) - Math.atan2(GOOD[i + 1][0] - GOOD[i - 1][0], -(GOOD[i + 1][1] - GOOD[i - 1][1]))));
    const tail = n.map((i) => watch(jolt(i, to(i) * (HIT - 1), GOOD, 60))), nose = n.map((i) => watch(jolt(i, -to(i) * (HIT + 0.9), GOOD, 60)));
    // (the bend's own pull goes the same way: what the judge sees is that much more, over HIT)
    const sees = n.map((i) => { const D = jolt(i, to(i) * (HIT - 1), GOOD, 60), v = (k) => [(D[k][0] - D[k - 1][0]) / 10, (D[k][1] - D[k - 1][1]) / 10]; let m = 0; for (let k = i; k < i + 4; k++) { const a = v(k), b = v(k + 2); m = Math.max(m, Math.hypot(b[0] - a[0], b[1] - a[1])); } return m; });
    ok('a tail that brushes a wall in the slide is no crash', n.length > 1 && sees.some((v) => v > HIT + 0.4) && tail.every((w) => w.fin && !w.loss.includes('CRASH')), `${n.length} places, pushed by ${sees.map((v) => v.toFixed(1)).join(', ')} m/s: ${tail.map((w) => w.end).join(', ')}`);
    ok('the same push on the nose is one', nose.every((w) => w.loss.includes('CRASH')), nose.map((w) => w.spun.join('+')).join(', ')); }
  // "run is not canceled when you go off the track or spin or stop": each of them half way, and the rest of the same drive after it
  const stop = watch(halt(150, 4));
  ok('a car that stops half way goes on to the finish, what it had is safe', stop.fin && !stop.spun.length && stop.banked.length > w0.banked.length && stop.end > w0.end * 0.4 && stop.end < w0.end, `${stop.end} of ${w0.end}, banked ${stop.banked.join(' + ')}`);
  const wait = watch(halt(150, MAX_S));
  ok('one that never goes on ends in the end', wait.over && wait.why === 'TOO LONG' && Math.abs(wait.end - sum(wait.banked)) < 3, `${wait.why} after ${wait.at / 10} s`);
  const spin = watch(halt(150, 1, 6283));
  ok('one that spins loses what is at stake, once, and goes on to the finish', spin.fin && spin.loss.filter((v) => v === 'SPIN').length === 1 && spin.spun.length === 1 && spin.spun[0] > 1000 && spin.end < stop.end, `lost ${spin.spun.join(' + ')}, ${spin.end} at the end`);
  // the white line: the whole drive moved to the outside for a second and a half, so far that the corner of the car nearest to the line is `far` m past it
  const at = { s: 0, off: 0, i: 0, d: 0 }, H = { s: 0, off: 0, i: 0, d: 0 };
  const past = ([x, z, w], side) => { const [f, r, h] = dims, fx = Math.sin(w / 1000), fz = -Math.cos(w / 1000); let m = 1e9; for (const a of [f + 0.85, -r - 0.85]) for (const b of [-h - 0.13, h + 0.13]) { onCourse(x / 100 + fx * a - fz * b, z / 100 + fz * a + fx * b, H); m = Math.min(m, side * H.off - DRIFT.edge[H.i][side < 0 ? 0 : 1]); } return m; };
  // (how far each sample has to go to the side for that, evened over a second: the edge is read every 4 m)
  const wide = (from, far) => {
    const way = GOOD.map((q) => { onCourse(q[0] / 100, q[1] / 100, at); const a = wayAt(at.i); return [Math.cos(a), Math.sin(a)]; });
    const need = GOOD.map((q, i) => { let m = 0; if (Math.abs(i - from - 7) < 36) while (m < 12 && past([q[0] + way[i][0] * m * 100, q[1] + way[i][1] * m * 100, q[2]], 1) < far) m += 0.05; return m; });
    return GOOD.map((q, i) => {
      const u = Math.max(0, Math.min(1, (i - from + 20) / 20, (from + 35 - i) / 20)), k = u * u * (3 - 2 * u);
      if (!k) return q;
      const m = need.slice(i - 5, i + 6).reduce((a, b) => a + b, 0) / 11 * k * 100;
      return [q[0] + way[i][0] * m, q[1] + way[i][1] * m, q[2]];
    });
  };
  const FROM = 138, o1 = watch(wide(FROM, 1.3)), o2 = watch(wide(FROM, 0.6)), o3 = watch(wide(FROM, -0.5));
  ok('the whole car over 1 m past the white line loses what is at stake, and the run goes on', o1.fin && o1.loss.includes('OFF THE TRACK') && o1.spun.length === 1 && o1.spun[0] > 200, `lost ${o1.spun.join(' + ')}, ${o1.end} at the end (${o1.loss.join(', ')})`);
  ok('0.6 m past it loses none, only a step of the combo', o2.fin && !o2.spun.length && o2.loss.includes('WHEELS OFF') && o2.end < w0.end, `${o2.end} (${o2.loss.join(', ')})`);
  ok('nor a car with a part of it still on the road', o3.fin && !o3.spun.length, `${o3.end} (${o3.loss.join(', ')})`);
  // (two wheels off is 1 m past the edge, 0.35 until 2 Jan 2027: the car's nearest corner 1.6 m inside it was a step of the combo then)
  const o4 = watch(wide(FROM, -1.6)), o5 = watch(wide(FROM, -0.8));
  ok('two wheels less than 1 m past the edge cost nothing, further out a step of the combo', !o4.loss.includes('WHEELS OFF') && o5.loss.includes('WHEELS OFF') && !o5.spun.length, `${o4.loss.join(', ') || 'nothing'}; ${o5.loss.join(', ')}`);
  // across the grass of the loop to its other side: what is left out is worth nothing, what is at stake is lost, the rest counts
  const from = GOOD[119], to = GOOD[230], over = Math.ceil(Math.hypot(to[0] - from[0], to[1] - from[1]) / 100 / 1.5);
  const cut = watch([...GOOD.slice(0, 120), ...Array.from({ length: over }, (_, k) => [from[0] + (to[0] - from[0]) * (k + 1) / (over + 1), from[1] + (to[1] - from[1]) * (k + 1) / (over + 1), from[2]]), ...GOOD.slice(231)]);
  ok('one that cuts across the loop earns nothing by it', cut.fin && cut.spun.length > 0 && cut.end < w0.end * 0.5, `${cut.end} of ${w0.end}`);
  // the end of it is the start and finish line (26 Dec 2026: "Perhaps make the drift scoring end at the start finish line?"), the judges' marks the event's finish
  const TOP = DRIFT.marks[2], sOf = (q) => { onCourse(q[0] / 100, q[1] / 100, at); return at.s; }, top = GOOD.findIndex((q, i) => i > 200 && sOf(q) > TOP + 6);
  { const l = Math.hypot(LAP.pts[1][0] - LAP.pts[0][0], LAP.pts[1][1] - LAP.pts[0][1]), past = (q) => ((q[0] / 100 - LAP.pts[0][0]) * (LAP.pts[1][0] - LAP.pts[0][0]) + (q[1] / 100 - LAP.pts[0][1]) * (LAP.pts[1][1] - LAP.pts[0][1])) / l;
    const n = GOOD.length; ok('the run ends with the first tenth of a second over the line', w0.steps === n && past(GOOD[n - 1]) >= -0.05 && past(GOOD[n - 2]) < 0, `${past(GOOD[n - 2]).toFixed(1)} m and ${past(GOOD[n - 1]).toFixed(1)} m, ${(FINISH - TOP).toFixed(0)} m after the event's own finish`); }
  const early = watch(GOOD.slice(0, top));
  ok('one that ends at the event\'s finish is not at its end', !early.fin && early.on && early.chain > 0, `${early.chain} still at stake`);
  const slide = (turn) => GOOD.map((q, i) => (i >= top ? [q[0], q[1], straight[i][2] + turn] : q)), tail = watch(slide(600)), swung = watch(slide(-600)), gone_ = watch(slide(0));
  ok('a slide held down the straight to the line is worth more, to either side, and is safe there', [tail, swung].every((w) => w.fin && w.end > gone_.end + 200 && w.chain === 0 && !w.spun.length), `${tail.end} and ${swung.end}, ${gone_.end} without`);
  ok('and nothing to the judges', Math.abs(judge(slide(600)).judges - judge(slide(0)).judges) <= 1, `${judge(slide(600)).judges / 10}`);
  const wreck = jolt(top + 12, HIT + 2.6, slide(600));
  const w1 = watch(wreck);
  ok('a crash on that straight loses what is at stake, and costs the judges nothing', w1.loss.includes('CRASH') && w1.spun.length > 0 && w1.end < gone_.end && Math.abs(judge(wreck).judges - judge(slide(0)).judges) <= 1, `lost ${w1.spun.join(' + ')}, ${w1.end} at the end, judges ${judge(wreck).judges / 10}`);
  // turned round after the first bend, back over the line the wrong way and over it again: that is no way round
  const home = GOOD.slice(0, 45), stretch = (a, b, turn) => { const o = [], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 150), w = 1000 * Math.atan2(b[0] - a[0], -(b[1] - a[1])) + turn; for (let k = 1; k <= n; k++) o.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, w]); return o; };
  const P0 = LAP.pts[0].map((v) => v * 100), dir = [LAP.pts[8][0] - LAP.pts[0][0], LAP.pts[8][1] - LAP.pts[0][1]], dl = Math.hypot(...dir), B = [P0[0] - dir[0] / dl * 3000, P0[1] - dir[1] / dl * 3000];
  const round = watch([...home, ...[...home].reverse(), ...stretch(home[0], B, 0), ...stretch(B, [P0[0] + dir[0] / dl * 1000, P0[1] + dir[1] / dl * 1000], 0)]);
  ok('one that turns back and comes over the line from the wrong side is not at its finish', !round.fin, `${round.end}, ${round.on ? 'on' : 'over'}`);
  // back the way it came and round again: the same metres and zones once
  const back = watch([...GOOD.slice(0, 160), ...Array.from({ length: 30 }, () => GOOD[159]), ...GOOD.slice(100, 160).reverse(), ...GOOD.slice(100)]);
  ok('turning back to drive a part again earns nothing twice', back.fin && back.end <= w0.end, `${back.end} of ${w0.end}`);
  // away over the paddock for good
  const gone = watch([...GOOD.slice(0, 150), ...Array.from({ length: 120 }, (_, k) => [GOOD[149][0] - k * 150, GOOD[149][1] - k * 150, GOOD[149][2]])]);
  ok('one that has left the course for good is on no run any more, without a word', gone.over && gone.why === '', `after ${(gone.at / 10).toFixed(1)} s`);
  // the first bend in a slide and then another road than the layout's (Martin, 26 Dec 2026: "if i continue straight after the first corner and do not turn onto the
  // left drift additional small loop/corner, then drift score falls away"): over by itself, nothing kept, where it was once taken for a whole run
  const RX = J('../src/race/ahvrx.json').pts;
  const along = (way, on, off, v = 2) => {
    const s = [0], o = []; for (let i = 1; i < way.length; i++) s[i] = s[i - 1] + Math.hypot(way[i][0] - way[i - 1][0], way[i][1] - way[i - 1][1]);
    for (let m = 0, i = 0; m < s[s.length - 1] - 3; m += v) { while (s[i + 1] < m) i++; const f = (m - s[i]) / (s[i + 1] - s[i]), a = way[i], b = way[i + 1]; o.push([100 * (a[0] + (b[0] - a[0]) * f), 100 * (a[1] + (b[1] - a[1]) * f), 1000 * (Math.atan2(b[0] - a[0], -(b[1] - a[1])) + (m > on && m < off ? 0.44 : 0))]); }
    return o;
  };
  for (const [off, what] of [[190, 'straight again after it'], [560, 'sliding all the way']]) {
    const w = watch(along(LAP.pts.slice(56, 420), 40, off, 2.5));
    ok(`the first bend in a slide, then on along the circuit, ${what}: over without a word, nothing kept`, w.at > 20 && w.over && !w.fin && w.why === '', `on for ${(w.at / 10).toFixed(1)} s, ${w.fin ? 'finished' : 'not finished'} ${w.why}`);
  }
  const byGravel = watch(along([...LAP.pts.slice(56, 198), ...RX.filter((_, i) => i >= 474 && i < 770 && i % 2 === 0)], 40, 1e9));
  ok('and off onto the rallycross\'s gravel, round the loop by it: the same', byGravel.at > 20 && byGravel.over && !byGravel.fin && byGravel.why === '', `on for ${(byGravel.at / 10).toFixed(1)} s`);
}

if (ONLY.includes('rules')) {
  // the server's side of it without a page: a room in memory, the drive's places told to it as a page does (26 Dec 2026)
  console.log('\nWHOSE RUN IT IS');
  const { DatabaseSync } = await import('node:sqlite');
  const { DriftRuns } = await import('../worker/driftruns.js');
  const { carLimits } = await import('../src/race/plausible.js');
  const { RULES } = await import('../src/race/ahvdriftrun.js');
  const db = new DatabaseSync(':memory:'), meta = new Map();
  db.exec('CREATE TABLE replay_refused (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, track TEXT, car TEXT, ms INTEGER, name TEXT, why TEXT, bytes INTEGER)');
  const sql = { exec(q, ...a) { const s = db.prepare(q); let rows = []; if (/^\s*SELECT/i.test(q)) rows = s.all(...a); else s.run(...a); return { toArray: () => rows, one: () => rows[0] }; } };
  const R = new DriftRuns({ sql, city: 'hameenlinna', over: () => false, meta: (k) => meta.get(k), setMeta: (k, v) => meta.set(k, v), readTicket: async (k) => ({ sid: k }), carLimit: async (c) => carLimits(CARS[c]), broadcast() {} },
    { json: (o, s = 200) => ({ s, ...o }), gunzip: async (b) => gunzipSync(b).toString(), cleanName: (n) => n || '', cleanCar: (c) => (CARS[c] ? c : null), badName: () => false }, RULES);
  const packed = (d) => { const o = [1, 21, (d.length - 1) * 100, d.length]; let p = new Array(21).fill(0); for (const q of d) { const v = new Array(21).fill(0); v[0] = Math.round(q[0]); v[1] = Math.round(q[1]); v[3] = Math.round(q[2]); v[20] = q[3] || 0; o.push(...v.map((x, k) => x - p[k])); p = v; } return gzipSync(Buffer.from(o.join(','))).toString('base64'); };
  let clock = 1e12;
  const drive = (d, me, end = me) => { const t0 = clock; R.mark('sid', 's', 0, t0, 'c', me); d.forEach((q, i) => R.place('sid', q[0] / 100, q[1] / 100, q[2] / 1000, t0 + i * 100, 'c')); R.mark('sid', 'f', (d.length - 1) * 100, t0 + (d.length - 1) * 100, 'c', end); clock += d.length * 100 + 60000; };
  const post = (d, name, car) => R.take({ text: async () => JSON.stringify({ k: 'sid', name, car, ty: 'road', z: packed(d) }) }, 'ip');
  const lines = () => R.top().map((r) => `${r.name} ${r.car} ${r.pts}`).join(', ');
  const ANNA = { name: 'Anna', car: FIX.car }, pts = judge(GOOD).points;
  drive(GOOD, ANNA);
  const other = await post(GOOD, 'Anna', 'focus');
  ok('a run posted in another car than it was driven in is refused', other.s === 400 && /driver/.test(other.error) && !lines(), JSON.stringify(other));
  const first = await post(GOOD, 'Bert', FIX.car);
  ok('it stands under the name the server knew its driver by, not the one it is sent with', first.kept && lines() === `Anna ${FIX.car} ${pts}`, lines());
  const again = await post(GOOD, 'Anna', FIX.car), cody = await post(GOOD, 'Cody', FIX.car);
  ok('sent again it is answered and is no second line', again.s === 200 && !again.kept && cody.s === 200 && !cody.kept && lines() === `Anna ${FIX.car} ${pts}`, lines());
  drive(GOOD, { name: 'Cody', car: FIX.car });
  ok('driven again by somebody else it is theirs', (await post(GOOD, 'Cody', FIX.car)).kept && R.top().length === 2, lines());
  drive(GOOD, { name: 'Dora', car: FIX.car }, { name: 'Dora', car: 'focus' });
  const swapped = await post(GOOD, 'Dora', 'focus');
  ok('nor does it count for a car that comes only at the finish', swapped.s === 400 && R.top().length === 2, JSON.stringify(swapped));
  drive(GOOD, { name: 'Edna', car: FIX.car });
  const redrawn = await post(GOOD.map((q) => [q[0], q[1], q[2] + 120]), 'Edna', FIX.car), aside = await post(GOOD.map((q) => [q[0] + 100, q[1], q[2]]), 'Edna', FIX.car);
  ok('a drive turned 7 degrees further than the car was seen, or a metre beside it, is refused', [redrawn, aside].every((r) => r.s === 400 && /seen/.test(r.error)) && R.top().length === 2, JSON.stringify([redrawn, aside]));
  ok('and the same run as it was driven is kept', (await post(GOOD, 'Edna', FIX.car)).kept && R.top().length === 3, lines());
  // a Rocket's run, THRUST used on a part of it: its drive says where, and is worth what the rules say of it
  { const TESLA = { name: 'Fred', car: 'rocket' }, blown = GOOD.map((q, i) => (i >= 120 && i < 170 ? [...q, 128] : q)), n = R.top().length;
    drive(GOOD, TESLA); const clean = await post(GOOD, 'Fred', 'rocket');
    drive(GOOD, { ...TESLA, name: 'Gina' }); const gas = await post(blown, 'Gina', 'rocket');
    ok('a Rocket\'s run is kept, with THRUST on a part of it too, that part worth nothing', clean.kept && gas.kept && gas.pts < clean.pts && gas.pts > 1000 && R.top().length === n + 2, `${clean.pts} and ${gas.pts} ${clean.error || ''}${gas.error || ''}`);
    db.exec("DELETE FROM driftruns WHERE car = 'rocket'"); R.list = null; }
  // (the rules' number goes up: a kept run that is a whole one by them stays, one that ended at the event's own finish leaves the board, its drive kept)
  { const before = R.top().length;
    db.prepare('INSERT INTO driftruns (name, car, pts, judges, ms, at, data) VALUES (?, ?, ?, ?, ?, ?, ?)').run('Old', FIX.car, 30000, 600, 34000, '', Buffer.from(packed(GOOD.slice(0, 344)), 'base64'));
    meta.set('driftrun-rules', '5'); R.counting = null; R.list = null; await R.rules();
    ok('kept runs counted again by new rules: whole ones stay, one that ended at the old finish leaves the board and is not thrown away', R.top().length === before && !/Old/.test(lines()) && db.prepare("SELECT hold FROM driftruns WHERE name = 'Old'").all()[0]?.hold === 2, lines()); }
  const spun = halt(150, 2, 6283);
  drive(spun, { name: 'Finn', car: 'gt3rs' });
  const stood = await post(spun, 'Finn', 'gt3rs');
  ok('nor is one that spun to a stand and went on taken for another drive', stood.kept, JSON.stringify(stood));
}

const corners = (b, more = 0) => { const c = Math.cos(b.yaw), s = Math.sin(b.yaw), hx = b.hx + more, hz = b.hz + more, o = []; for (let i = -1; i <= 1; i += 0.25) for (const j of [-1, 1]) { o.push([b.x + c * hx * i + s * hz * j, b.z - s * hx * i + c * hz * j]); o.push([b.x + c * hx * j + s * hz * i, b.z - s * hx * j + c * hz * i]); } return o; };
const seg = (p, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], f = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(p[0] - a[0] - dx * f, p[1] - a[1] - dz * f); };
const inside = (b, [x, z]) => { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.yaw), s = Math.sin(b.yaw); return Math.abs(dx * c - dz * s) < b.hx && Math.abs(dx * s + dz * c) < b.hz; };
const lapFrom = (b) => { let m = 1e9; for (const p of corners(b)) for (let i = 0, n = LAP.pts.length; i < n; i++) if (Math.abs(LAP.pts[i][0] - p[0]) < 40 && Math.abs(LAP.pts[i][1] - p[1]) < 40) m = Math.min(m, seg(p, LAP.pts[i], LAP.pts[(i + 1) % n]) - LAP.hw[i]); return m; };
if (ONLY.includes('day')) {
  console.log('\nTHE DRIFT DAY');
  const { daySolids, dayCars } = await import('../src/world/hml/driftday.js');
  const S = daySolids(), C = dayCars().map(([x, z, yaw, id]) => ({ x, z, yaw, hx: 1.0, hz: 2.4, id }));
  // (one leg of the arch at the paddock's gate stands nearer, 2.4 m past the lap's edge)
  const near = [...S, ...C].map((b) => [lapFrom(b), b]).filter(([d]) => d < 3);
  ok('nothing solid within 3 m of the timed lap but a leg of the gate\'s arch', near.length <= 1 && near.every(([d, b]) => d > 2.3 && b.hx < 0.7 && b.hz < 0.7), near.map(([d, b]) => `${d.toFixed(1)} m at ${b.x.toFixed(0)}, ${b.z.toFixed(0)}`).join('; '));
  const E = DRIFT.edge, on = [];
  // (the drift layout's own tarmac: from the slide's start to the finish and the way back; 9 is no edge there, and over 9 m from the middle the open field by the straight)
  for (const b of [...S, ...C]) for (const p of corners(b)) { let k = -1, d = 1e9; for (let i = 0; i + 1 < DRIFT.mid.length; i++) { const e = seg(p, DRIFT.mid[i], DRIFT.mid[i + 1]); if (e < d) { d = e; k = i; } } const w = Math.max(...[0, 1].map((q) => (Array.isArray(E[k]?.[q]) ? Math.hypot(E[k][q][0] - DRIFT.mid[k][0], E[k][q][1] - DRIFT.mid[k][1]) : (E[k]?.[q] ?? 9) === 9 ? 6 : Math.abs(E[k][q])))); if (d < w + (w > 9 ? 0.5 : 1.0)) { on.push(`${b.x.toFixed(0)}, ${b.z.toFixed(0)} ${d.toFixed(1)} of ${w.toFixed(1)}`); break; } }
  ok('nor on the drift layout or within a metre of it', on.length === 0, on.join('; '));
  const hit = [];
  S.forEach((a, i) => { S.forEach((b, j) => { if (j > i && (corners(a).some((p) => inside(b, p)) || corners(b).some((p) => inside(a, p)))) hit.push(`${a.x.toFixed(0)}, ${a.z.toFixed(0)}`); }); for (const c of C) if (corners(c).some((p) => inside(a, p)) || corners(a).some((p) => inside(c, p))) hit.push(`car ${c.id} ${c.x.toFixed(0)}, ${c.z.toFixed(0)}`); });
  C.forEach((a, i) => C.forEach((b, j) => { if (j > i && corners(a).some((p) => inside(b, p))) hit.push(`cars ${a.x.toFixed(0)}, ${a.z.toFixed(0)}`); }));
  ok('and no two of its things or cars in each other', hit.length === 0, hit.join('; ') || `${S.length} things, ${C.length} cars`);
}

if (ONLY.includes('walls')) {
  console.log('\nTHE SOFT WALLS');
  const { createCar, stepCar } = await import('../src/cars/physics.js');
  const R = Math.PI / 180, dt = 1 / 60, wall = { x: 0, z: 0, yaw: 0, hx: 300, hz: 0.14 };
  const world = (soft) => ({ meta: { riverLevel: -10 }, heightAt: () => 0, surfaceAt: () => 1, sdfAt: () => 100, sdfGrad: (x, z, o) => o, wheelGround: true, oppLock: 85 * R, oppRate: 90 * R, solidsNear: (x, z, r, out) => { out.length = 0; if (Math.abs(z) < r + 0.2) out.push(wall); return out; }, softWalls: soft });
  const beta = (c) => -Math.atan2(c.vy, Math.max(c.vx, 0.5)) / R;
  // a right hander's slide, `ang` degrees at `kmh`, its tail coming to a long wall at `into` m/s, a driver on keys at the wheel: how hard the car is
  // turned at once (deg/s in one step), and the slide a second later
  const brush = (id, into, soft, kmh = 85, ang = 30) => {
    const c = createCar(CARS[id], { x: 0, z: 0, yaw: 0 }), w = world(soft); c.tyres = 'gravel';
    const v = kmh / 3.6, dir = Math.PI / 2 - Math.asin(into / v), yaw = dir + ang * R, tx = Math.sin(dir), tz = -Math.cos(dir), fx = Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = Math.sin(yaw);
    c.yaw = yaw; c.vx = v * (tx * fx + tz * fz); c.vy = v * (tx * rx + tz * rz); c.yawRate = 0.35;
    c.z = 0.64 - Math.min(...[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([l, s]) => fz * l * c.halfLen + rz * s * c.halfWid));
    let hit = null, jerk = 0, was = c.yawRate, least = 1e9, v0 = v * 3.6, after = null;
    for (let t = 0; t < 2.5 && after == null; t += dt) {
      const b = beta(c);
      stepCar(c, { up: 1, left: b > ang + 3 || c.yawRate > 0.5 ? 1 : 0, right: b < ang - 6 ? 1 : 0 }, w, dt);
      jerk = Math.max(jerk, Math.abs(c.yawRate - was)); was = c.yawRate; least = Math.min(least, c.z);
      if (hit == null && c.hit > 0.05) { hit = t; v0 = Math.hypot(c.vx, c.vy) * 3.6; }
      if (hit != null && t - hit > 1) after = { slide: Math.round(beta(c)), kmh: Math.round(Math.hypot(c.vx, c.vy) * 3.6) };
    }
    return { jerk: Math.round(jerk / R), ...after, least };
  };
  for (const id of ['m3', 'gt3rs']) for (const into of [3, 4]) {
    const h = brush(id, into, false), s = brush(id, into, true);
    ok(`${id}: the tail brushes the wall at ${into} m/s`, s.jerk <= Math.max(12, h.jerk * 0.5) && Math.abs(s.slide) < 60, `turned ${h.jerk} degrees a second at once by a hard wall, ${s.jerk} by a soft one; a second later sliding ${h.slide} and ${s.slide} degrees at ${h.kmh} and ${s.kmh} km/h`);
  }
  const h = brush('m3', 9, false), s = brush('m3', 9, true);
  ok('a crash into it is a crash', s.jerk > 60 && s.jerk > h.jerk * 0.4, `${h.jerk} and ${s.jerk}`);
  ok('and nothing goes through it', [2, 3, 5, 9].every((v) => brush('m3', v, true).least > 0.5), '');
}

if (ONLY.includes('page')) {
  const PORT = +(arg.port || 8799), base = `http://127.0.0.1:${PORT}`, Q = '?city=hameenlinna';
  let dev = null;
  if (!arg.port) {
    dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/ahvrun-test-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
    process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
  }
  for (let t0 = Date.now(); ; await sleep(500)) {
    try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
    if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
  }
  const { chromium } = createRequire(import.meta.url)('playwright');
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await (await b.newContext({ viewport: { width: 1280, height: 720 } })).newPage(), errs = [], posts = [];
  p.on('pageerror', (e) => errs.push(String(e.stack || e.message).slice(0, 400)));
  p.on('request', (r) => { const u = new URL(r.url()); if (r.method() === 'POST' && u.pathname === '/api/run') posts.push(r.postData() || ''); });
  await p.addInitScript(() => { if (!localStorage.getItem('kvissuroam.name')) localStorage.setItem('kvissuroam.name', 'RunTest'); });
  await p.goto(`${base}/?fin=1&city=hameenlinna&q=low&trees=old&rich=0`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
  // (nothing drawn: a computer without a graphics card draws a frame or two a second)
  await p.evaluate(() => { window.__draw = __game.renderer.render; __game.renderer.render = () => {}; });
  await sleep(2500);
  const box = () => p.evaluate(() => { const e = document.querySelector('.lrun'), r = e.getBoundingClientRect(); return { on: document.querySelector('#lap').classList.contains('run') && r.width > 0, text: e.innerText.replace(/\s+/g, ' ').trim(), done: e.querySelectorAll('.zs i.done').length, right: r.right, lt: document.querySelector('#lap').getBoundingClientRect().right }; });

  console.log('\nTHE DRIFT BUTTON');
  ok('the city has it beside AHVENISTO', await p.evaluate(() => !!document.querySelector('[data-act="track-drift"]')));
  ok('the box is not on the screen of somebody who only drives', !(await box()).on);
  await p.click('[data-act="track-drift"]');
  await p.waitForFunction(() => !document.querySelector('#getready')?.classList.contains('show'), null, { timeout: 90000 }); await sleep(1500);
  const st = await p.evaluate(() => [__game.car.x, __game.car.z]);
  ok('it puts the car on the grid, 20 m before the line', Math.hypot(st[0] - SPOT[0], st[1] - SPOT[1]) < 1, st.map((v) => v.toFixed(1)).join());
  ok('and the box stands there, nothing in it yet', (await box()).on && (await box()).done === 0, (await box()).text);
  ok('the walls are soft', await p.evaluate(() => __game.world.softWalls === true));

  // a drive put under the car frame by frame, a curve through its samples; done once the run has ended (it turns at the drive's own rate too: the
  // physics turns it on for a step before the page sends where it is, and with a rate of its own the server saw it turned up to 7 degrees otherwise)
  const drive = (d) => p.evaluate((rec) => new Promise((done) => {
    const D = __game.driftRuns(), up = D.update, n = rec.length; let t0 = null, was = D.runs.length, most = 0;
    const at = (t) => { const f = t * 10, i = Math.max(0, Math.min(n - 2, Math.floor(f))), k = f - i, a = rec[i], b = rec[i + 1], P = rec[Math.max(0, i - 1)], Q = rec[Math.min(n - 1, i + 2)]; return [0, 1, 2].map((j) => (i === 0 || i >= n - 2 ? a[j] + (b[j] - a[j]) * k : 0.5 * (2 * a[j] + (b[j] - P[j]) * k + (2 * P[j] - 5 * a[j] + 4 * b[j] - Q[j]) * k * k + (3 * a[j] - P[j] - 3 * b[j] + Q[j]) * k * k * k)) / (j < 2 ? 100 : 1000)); };
    D.update = (car, ...a) => {
      if (t0 == null) t0 = car.time + 0.6;
      const t = Math.min((n - 2) / 10, car.time - t0);
      if (t < (n - 2.5) / 10) {
        const q = at(Math.max(0, t)), m = at(Math.max(0, t) + 0.02), dx = (m[0] - q[0]) / 0.02, dz = (m[1] - q[1]) / 0.02, s = Math.sin(q[2]), c = Math.cos(q[2]);
        car.x = q[0] + dx * Math.min(0, t); car.z = q[1] + dz * Math.min(0, t); car.yaw = q[2]; car.vx = dx * s - dz * c; car.vy = dx * c + dz * s; car.yawRate = (m[2] - q[2]) / 0.02; car.y = __game.world.heightAt(car.x, car.z);
      }
      up(car, ...a);
      most = Math.max(most, D.judge.points);
      if (D.runs.length > was || car.time - t0 > n / 10 + 6) { D.update = up; done({ run: D.runs.length > was ? D.runs.at(-1) : null, most, why: D.judge.why }); }
    };
  }), d);
  const board = async () => (await (await fetch(`${base}/api/runs${Q}`)).json()).top || [];
  const refused = async () => (await (await fetch(`${base}/api/replay?refused=1&city=hameenlinna`)).json()).map((r) => `${r.track} ${r.why}`).join(' | ');

  console.log('\nA RUN');
  const want = judge(GOOD), one = await drive(GOOD);
  ok('driven through the zones it is a run, worth what the rules say of that drive', one.run && Math.abs(one.run.pts - want.points) < want.points * 0.04 && Math.abs(one.run.judges - want.judges) <= 20, `${one.run?.pts} and ${want.points}, judges ${one.run?.judges / 10} and ${want.judges / 10} ${one.why || ''}`);
  await sleep(400);
  const fin = await box();
  ok('the box shows the points, the nine zones and the judges\' parts', fin.on && fin.done === 9 && fin.text.replace(/[^\d]/g, '').includes(String(one.run?.pts)) && /JUDGES/.test(fin.text) && /LINE \d+ · ANGLE \d+ · STYLE \d+/.test(fin.text) && /YOUR FIRST RUN/.test(fin.text), fin.text);
  ok('and stays inside its panel', fin.right <= fin.lt + 1, `${fin.right.toFixed(0)} of ${fin.lt.toFixed(0)}`);
  let top = [];
  for (let t0 = Date.now(); Date.now() - t0 < 30000 && !top.length; await sleep(700)) top = await board();
  ok('the server has it on the board', top.length === 1 && top[0].name === 'RunTest' && top[0].car === 'm3', `${JSON.stringify(top)} refused: ${await refused()}`);
  ok('with the figures the page counted, counted by itself', top[0]?.pts === one.run?.pts && top[0]?.judges === one.run?.judges, `${top[0]?.pts} ${top[0]?.judges}`);
  ok('the page sent the drive and no score', posts.length === 1 && Object.keys(JSON.parse(posts[0] || '{}')).sort().join().replace('inp,', '') === 'car,k,name,ty,z', Object.keys(JSON.parse(posts[0] || '{}')).join());
  const rp = top[0] ? await fetch(`${base}/api/run?id=${top[0].id}&city=hameenlinna`) : null;
  ok('its replay is kept', rp?.ok && rp.headers.get('x-pts') === String(top[0].pts) && (await rp.arrayBuffer()).byteLength > 1000);

  console.log('\nA WORSE ONE');
  await p.keyboard.press('KeyH'); await sleep(2500);
  ok('H after it: the same place on the grid again', await p.evaluate(([x, z]) => Math.hypot(__game.car.x - x, __game.car.z - z) < 1, SPOT) && (await box()).on, (await box()).text);
  const two = await drive(PLAIN); await sleep(5000);
  const top2 = await board();
  ok('it is counted, shown and not sent', two.run && two.run.pts < one.run.pts && posts.length === 1 && top2.length === 1 && top2[0].pts === one.run.pts, `${two.run?.pts}, ${posts.length} sent`);

  console.log('\nWHAT THE SERVER REFUSES');
  const sent = JSON.parse(posts[0] || '{}');
  const post = async (body, q = Q) => { const r = await fetch(`${base}/api/run${q}`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }); return `${r.status} ${(await r.text()).slice(0, 140)}`; };
  // (the sent drive taken apart as worker/driftruns.js reads it, changed, and packed again)
  const raw = gunzipSync(Buffer.from(sent.z, 'base64')).toString().split(',').map(Number), F = raw[1], n = raw[3];
  const changed = (f) => { const v = []; for (let i = 0; i < n; i++) for (let k = 0; k < F; k++) v.push(raw[4 + i * F + k] + (i ? v[(i - 1) * F + k] : 0)); f(v); const o = raw.slice(0, 4); for (let i = 0; i < n; i++) for (let k = 0; k < F; k++) o.push(v[i * F + k] - (i ? v[(i - 1) * F + k] : 0)); return gzipSync(Buffer.from(o.join(','))).toString('base64'); };
  const turned = await post({ ...sent, z: changed((v) => { for (let i = 0; i < n; i++) v[i * F + 3] -= 260; }) }), r1 = await refused();
  ok('the drive with every heading turned 15 degrees: the car was not seen so', /^400 .*refused/.test(turned) && /driftrun (seen|rules)/.test(r1), `${turned} ${r1}`);
  const cutZ = await post({ ...sent, z: changed((v) => { for (let i = 0; i < n; i++) { v[i * F] += 3000; } }) });
  ok('the drive somewhere else', /^400/.test(cutZ), cutZ);
  const twice = await post(sent);
  ok('the same one again is not a second line', /^200 .*"kept":false/.test(twice) && (await board()).length === 1, twice);
  ok('a run asked of another city\'s room: none there', /^404/.test(await post(sent, '')));

  console.log('\nTHE BOARD');
  await p.keyboard.press('KeyG'); await p.waitForFunction(() => __game.mode === 'menu', null, { timeout: 15000 });
  await p.evaluate(() => __game.board().show()); await sleep(800);
  await p.click('#board [data-tab="drift"]'); await sleep(800);
  const brd = await p.evaluate(() => { const t = document.querySelector('#board table.drifts'); return { rows: t ? [...t.querySelectorAll('tbody tr')].map((r) => r.innerText.replace(/\s+/g, ' ')) : [], best: [...document.querySelectorAll('#board p.today')].map((x) => x.innerText).join(' | ') }; });
  ok('LAP TIMES lists it on its DRIFT tab, points first and the judges\' score beside', brd.rows.length === 1 && brd.rows[0].includes('RunTest') && brd.rows[0].replace(/\D/g, '').includes(String(one.run.pts)) && brd.rows[0].includes((one.run.judges / 10).toFixed(1)), JSON.stringify(brd));
  await p.click('#board table.drifts [data-rp]');
  const seen = await p.waitForFunction(() => document.body.classList.contains('watching'), null, { timeout: 90000 }).then(() => true, () => false);
  const tag = await p.evaluate(() => __game.mp().replay?.rp?.tag || __game.mp().replay?.tag || '');
  ok('and its points play the replay', seen && tag.includes(`DRIFT ${one.run.pts}`), tag);
  await p.keyboard.press('Escape'); await sleep(1500);
  await p.evaluate(() => { document.querySelector('#board:not(.hidden) [data-board="close"]')?.click(); }); await sleep(800);

  console.log('\nTHE TIMED LAP BESIDE IT');
  if (await p.evaluate(() => __game.mode === 'menu')) { await p.click('#drive'); await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 120000 }); }
  await p.click('[data-act="track-toome"]'); await sleep(3000);
  // along the lap's own line from 60 m before the start over it and on past the gate, the cone and the turn to the loop, at 100 km/h
  const lap = await p.evaluate((P) => new Promise((done) => {
    const g = __game, D = g.driftRuns(), up = D.update, N = P.length, S = []; let s = 0, prev = null, t0 = null, soft = 0, boxed = 0, running = 0, frames = 0;
    for (let k = N - 30; k < N + 260; k++) { const q = P[k % N]; if (prev) s += Math.hypot(q[0] - prev[0], q[1] - prev[1]); S.push([s, q[0], q[1]]); prev = q; }
    D.update = (car, ...a) => {
      if (t0 == null) t0 = car.time;
      const d = (car.time - t0) * 100 / 3.6; let i = 0; while (i < S.length - 2 && S[i + 1][0] < d) i++;
      const A = S[i], B = S[i + 1], f = Math.min(1, (d - A[0]) / (B[0] - A[0])), yaw = Math.atan2(B[1] - A[1], -(B[2] - A[2]));
      car.x = A[1] + (B[1] - A[1]) * f; car.z = A[2] + (B[2] - A[2]) * f; car.yaw = yaw; car.vx = 100 / 3.6; car.vy = 0; car.y = g.world.heightAt(car.x, car.z);
      up(car, ...a);
      if (g.race().running) { running++; if (g.world.softWalls) soft++; if (document.querySelector('#lap').classList.contains('run')) boxed++; }
      frames++;
      if (d >= S.at(-1)[0] - 5) { D.update = up; done({ running, soft, boxed, frames, still: g.race().running, x: car.x, z: car.z }); }
    };
  }), LAP.pts);
  ok('a lap past the gate and the cone goes on, 460 m of it', lap.running > 100 && lap.still, JSON.stringify(lap));
  ok('its walls are as hard as ever and the run\'s box never shows', lap.soft === 0 && lap.boxed === 0);

  // Martin's flick, 30 Dec 2026: a lap's clock on, nobody asked for a run, and the car drifts from the first bend on: its walls give, and the one that does ends the lap
  await p.evaluate(() => { __game.driftRuns().off(); __game.race().reset?.(); }); await p.click('[data-act="track-circuit"], [data-act="track-toome"], [data-act="track"]').catch(() => {}); await sleep(2500);
  const flick = await p.evaluate(({ rec, lap }) => new Promise((done) => {
    const g = __game, D = g.driftRuns(), up = D.update, w = g.world, o = { asked: null, lap: 0, soft: 0, early: 0, touched: 0, after: null, on: false }; let t0 = null, d = 0; const S = [], I = [];
    // (the lap's own points from 40 m before the line to the good drive's first sample, then that drive)
    let k0 = 0, bd = 1e9; lap.forEach((q, i) => { const e = Math.hypot(q[0] - rec[0][0], q[1] - rec[0][1]); if (i < 200 && e < bd) { bd = e; k0 = i; } });
    for (let i = lap.length - 20; i < lap.length + k0; i++) { const q = lap[i % lap.length], u = S.at(-1); I.push(u ? I.at(-1) + Math.hypot(q[0] - u[0], q[1] - u[1]) : 0); S.push(q); }
    I.push(I.at(-1) + Math.hypot(rec[0][0] - S.at(-1)[0], rec[0][1] - S.at(-1)[1])); S.push(rec[0]);
    D.update = (car, ...a) => {
      if (t0 == null) t0 = car.time;
      const t = car.time - t0, T0 = I.at(-1) / 25, on = t < T0; let x, z, yaw, vx, vz;
      if (on) { d = t * 25; let i = 0; while (i < I.length - 2 && I[i + 1] < d) i++; const l = I[i + 1] - I[i] || 1, f = (d - I[i]) / l, A = S[i], B = S[i + 1]; x = A[0] + (B[0] - A[0]) * f; z = A[1] + (B[1] - A[1]) * f; vx = (B[0] - A[0]) / l * 25; vz = (B[1] - A[1]) / l * 25; yaw = Math.atan2(vx, -vz); }
      else { const f = (t - T0) * 10, i = Math.min(rec.length - 2, Math.floor(f)), k = Math.min(1, f - i), A = rec[i], B = rec[i + 1]; x = A[0] + (B[0] - A[0]) * k; z = A[1] + (B[1] - A[1]) * k; yaw = A[2] + (B[2] - A[2]) * k; vx = (B[0] - A[0]) * 10; vz = (B[1] - A[1]) * 10; if (f > 150) { D.update = up; o.on = D.judge.on; o.now = g.race().running; return done(o); } }
      car.x = x; car.z = z; car.yaw = yaw; const s = Math.sin(yaw), c = Math.cos(yaw); car.vx = vx * s - vz * c; car.vy = vx * c + vz * s; car.yawRate = 0; car.y = w.heightAt(x, z);
      const f = (t - T0) * 10;
      if (g.race().running) { o.lap++; if (w.softWalls) { o.soft++; if (on && o.lap > 1) o.early++; if (f > 60 && !o.touched) { car.gaveAt = car.time; o.touched = 1; } } }
      up(car, ...a);
      if (o.touched === 1) { o.after = g.race().running; o.touched = 2; }
    };
  }), { rec: GOOD.map(([x, z, w]) => [x / 100, z / 100, w / 1000]), lap: LAP.pts });
  ok('on a lap nobody asked a run on, the walls give once he plainly drifts, not before', flick.lap > 20 && flick.soft > 0 && flick.early === 0, JSON.stringify(flick));
  ok('and the one that gives ends that lap, not the run', flick.touched === 2 && flick.after === false && flick.on);

  // the nine zones' light lies on the road (30 Dec 2026: laid as the page started, on the coarse far ground, it hung up to metres over it)
  const lit = await p.evaluate(() => {
    const g = __game, m = g.scene.getObjectByName('drift zones'), P = m.geometry.attributes.position, a = m.matrixWorld.elements[13]; let n = 0, low = 9, high = -9, out = 0;
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i); if (!g.world.ready(x, z)) { out++; continue; } const d = P.getY(i) + a - g.world.topAt(x, z, 1); low = Math.min(low, d); high = Math.max(high, d); n++; }
    return { n, out, low, high };
  });
  ok('the zones\' light lies on the road, all nine', lit.n > 100 && lit.out === 0 && lit.low > 0 && lit.high < 0.15, JSON.stringify(lit));

  console.log('\nFROM THE DRIFT BUTTON OVER THE LINE');
  await p.click('[data-act="track-drift"]'); await sleep(2500);
  // (straight up to the good drive's first sample at 90 km/h, then that drive; at 5 s into it a wall gives)
  const over = await p.evaluate(({ rec, from }) => new Promise((done) => {
    const g = __game, D = g.driftRuns(), up = D.update, w = g.world, o = { both: 0, box: 0, own: 0, hard: 0, soft: 0, stiff: 0, frames: 0, touched: 0, after: null, alone: 0 };
    const L = Math.hypot(rec[0][0] - from[0], rec[0][1] - from[1]), T0 = L / 25; let t0 = null;
    D.update = (car, ...a) => {
      if (t0 == null) t0 = car.time;
      const t = car.time - t0, f = Math.max(0, t - T0) * 10, i = Math.min(rec.length - 2, Math.floor(f)), k = Math.min(1, f - i), A = rec[i], B = rec[i + 1];
      const ux = (rec[0][0] - from[0]) / L, uz = (rec[0][1] - from[1]) / L, on = t < T0;
      car.x = on ? from[0] + ux * 25 * t : A[0] + (B[0] - A[0]) * k; car.z = on ? from[1] + uz * 25 * t : A[1] + (B[1] - A[1]) * k; car.yaw = on ? Math.atan2(ux, -uz) : A[2] + (B[2] - A[2]) * k;
      const vx = on ? ux * 25 : (B[0] - A[0]) * 10, vz = on ? uz * 25 : (B[1] - A[1]) * 10, s = Math.sin(car.yaw), c = Math.cos(car.yaw);
      car.vx = vx * s - vz * c; car.vy = vx * c + vz * s; car.yawRate = 0; car.y = w.heightAt(car.x, car.z);
      const lap = g.race().running, live = D.judge.on && D.judge.live;
      if (lap && f > 50 && w.softWalls && !o.touched) { car.gaveAt = car.time; o.touched = 1; }
      up(car, ...a);
      if (o.touched === 1) { o.after = g.race().running; o.touched = 2; }
      if (lap) { o.frames++; if (document.querySelector('#lap').classList.contains('run')) o.box++; if (D.alone) o.alone++; if (D.judge.on && D.judge.live) o.side = car.time; if (!live && w.softWalls && !(car.time - o.side < 0.9)) o.stiff++; if (D.judge.on && D.judge.live && w.softWalls) o.soft++; }
      if (f > 90) { D.update = up; o.on = D.judge.on; o.lap = g.race().running; done(o); }
    };
  }), { rec: GOOD.map(([x, z, w]) => [x / 100, z / 100, w / 1000]), from: SPOT });
  ok('the lap\'s clock begins at the line beside the run\'s box, and the course\'s edges glow', over.frames > 20 && over.box === over.frames && over.alone >= over.frames - 1, JSON.stringify(over));
  ok('the walls are hard but while the car is sideways', over.stiff === 0 && over.soft > 0);
  ok('and the first that gives ends the lap, not the run', over.touched === 2 && over.after === false && over.lap === false && over.on);

  console.log('\nA RUN WITH A SPIN AND A STOP IN IT');
  await p.evaluate(() => __game.setCar('gt3rs', true)); await sleep(1500);
  await p.click('[data-act="track-drift"]');
  await p.waitForFunction(() => !document.querySelector('#getready')?.classList.contains('show'), null, { timeout: 90000 }); await sleep(2500);
  // (what the box says as it goes: each line once)
  await p.evaluate(() => { const e = document.querySelector('.lrun .rn'), l = window.__said = []; new MutationObserver(() => { if (e.textContent && l.at(-1) !== e.textContent) l.push(e.textContent); }).observe(e, { childList: true, characterData: true, subtree: true }); });
  const sentN = posts.length, wrong = halt(150, 2, 6283), told = judge(wrong, 'gt3rs'), three = await drive(wrong), said = await p.evaluate(() => window.__said.join(' | '));
  ok('it goes on to the finish', three.run && Math.abs(three.run.pts - told.points) < told.points * 0.06, `${three.run?.pts} and ${told.points} ${three.why || ''}`);
  ok('and the box says what the spin cost, and no RUN OVER', /SPIN · −\d/.test(said) && !/RUN OVER/.test(said), said);
  let gt = null; for (let t0 = Date.now(); Date.now() - t0 < 30000 && !gt; await sleep(700)) gt = (await board()).find((r) => r.car === 'gt3rs');
  ok('the server takes it as it is', posts.length === sentN + 1 && gt?.pts === three.run?.pts, `${JSON.stringify(gt)} refused: ${await refused()}`);

  console.log('\nA ROCKET ON A RUN');
  await p.evaluate(() => __game.setCar('rocket', true)); await sleep(1500);
  await p.click('[data-act="track-drift"]');
  await p.waitForFunction(() => !document.querySelector('#getready')?.classList.contains('show'), null, { timeout: 90000 }); await sleep(2500);
  // (from the DRIFT button over the line and round to the finish; THRUST for a second in the first bend, where the lap's clock still runs, FLIP pressed
  // once further on, THRUST again for 1.5 s in the loop, where that drive has points to lose)
  const fly = await p.evaluate(({ rec, from }) => new Promise((done) => {
    const g = __game, D = g.driftRuns(), up = D.update, w = g.world, n = rec.length, was = D.runs.length, o = { lap: 0, blew: 0, lapUnder: 0, under: 0, flew: 0, says: '', bar: '', note: '' };
    const L = Math.hypot(rec[0][0] - from[0], rec[0][1] - from[1]), T0 = L / 25, key = (t, code) => window.dispatchEvent(new KeyboardEvent(t, { code, key: code === 'KeyX' ? 'x' : 'Shift', bubbles: true })); let t0 = null, held = 0, flip = 0;
    D.update = (car, ...a) => {
      if (t0 == null) t0 = car.time;
      const t = car.time - t0, f = Math.max(0, t - T0) * 10, i = Math.min(n - 2, Math.floor(f)), k = Math.min(1, f - i), A = rec[i], B = rec[i + 1];
      if (f < n - 2.5) {
        const ux = (rec[0][0] - from[0]) / L, uz = (rec[0][1] - from[1]) / L, on = t < T0;
        car.x = on ? from[0] + ux * 25 * t : A[0] + (B[0] - A[0]) * k; car.z = on ? from[1] + uz * 25 * t : A[1] + (B[1] - A[1]) * k; car.yaw = on ? Math.atan2(ux, -uz) : A[2] + (B[2] - A[2]) * k;
        const vx = on ? ux * 25 : (B[0] - A[0]) * 10, vz = on ? uz * 25 : (B[1] - A[1]) * 10, s = Math.sin(car.yaw), c = Math.cos(car.yaw);
        car.vx = vx * s - vz * c; car.vy = vx * c + vz * s; car.yawRate = on ? 0 : (B[2] - A[2]) * 10; car.y = w.heightAt(car.x, car.z);
      }
      if (!held && f > 60) { held = 1; o.lap = g.race().running ? 1 : 0; key('keydown', 'ShiftLeft'); }
      if (held === 1 && f > 70) { held = 2; key('keyup', 'ShiftLeft'); }
      if (held === 2 && f > 150) { held = 3; key('keydown', 'ShiftLeft'); }
      if (held === 3 && f > 165) { held = 4; o.says = document.querySelector('.lrun .rn').textContent; o.bar = document.querySelector('#thrust')?.innerText || ''; key('keyup', 'ShiftLeft'); }
      if (!flip && f > 100) { flip = 1; key('keydown', 'KeyX'); }
      if (flip === 1 && f > 104) { flip = 2; key('keyup', 'KeyX'); }
      const p0 = D.judge.points;
      up(car, ...a);
      if (car.thrustN > 0) { o.blew++; if (g.race().running) o.lapUnder++; if (held === 3 && f > 153) o.under += D.judge.points - p0; }
      if (car.rocket?.flight) o.flew++;
      if (D.runs.length > was || f > n + 60) { D.update = up; o.run = D.runs.length > was ? D.runs.at(-1) : null; o.why = D.judge.why; done(o); }
    };
  }), { rec: GOOD.map(([x, z, w]) => [x / 100, z / 100, w / 1000]), from: SPOT });
  ok('THRUST blows on it, and the lap whose clock ran beside it is over', fly.lap === 1 && fly.blew > 5 && fly.lapUnder === 0, JSON.stringify(fly));
  ok('no points while it does, and the box says so', fly.under === 0 && /THRUST · NO POINTS/.test(fly.says), `${fly.says} | ${fly.bar}`);
  ok('there is no FLIP on a run', fly.flew === 0);
  const honest = judge(GOOD, 'rocket');
  ok('the run goes on to its finish, for less than without', fly.run && fly.run.pts > 1000 && fly.run.pts < honest.points * 0.95, `${fly.run?.pts} and ${honest.points} ${fly.why || ''}`);
  let rk = null; for (let t0 = Date.now(); Date.now() - t0 < 30000 && !rk; await sleep(700)) rk = (await board()).find((r) => r.car === 'rocket');
  ok('the server has it on the board, counted as the page did', rk && rk.pts === fly.run?.pts, `${JSON.stringify(rk)} refused: ${await refused()}`);
  ok('no page errors', !errs.length, errs.join(' | '));
  await b.close();
}
console.log(`\n${all - bad} of ${all} hold`);
process.exit(bad ? 1 : 0);
