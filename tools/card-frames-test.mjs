// The account of frames the graphics card had no time for (src/cardframes.js): node tools/card-frames-test.mjs
// Feeds it the card's times of a made-up drive (a 60 Hz screen, a look round of six frames with one heavy step,
// a first minute slower than the rest) and holds what it says.
import { createCardFrames, SENT, FIRST } from '../src/cardframes.js';

let bad = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${got !== undefined ? `: ${got}` : ''}`); if (!cond) bad++; };
const R = 1000 / 60;

const c = createCardFrames();
ok('no line before anything is measured', c.line === '');
c.note(20, 1, R, false);
ok('a frame while not driving is not counted', c.last.frames === 0);
c.note(0, 1, R, true); c.note(NaN, 1, R, true); c.note(5000, 1, R, true);
ok('a reading of nothing, no number or a stall is not counted', c.last.frames === 0);

// a first minute at 14.4 ms with the round's fourth step 2 ms heavier (over the limit), then two minutes at 11.5
let f = 0;
const drive = (frames, base, heavy) => { for (let i = 0; i < frames; i++, f++) { const s = f % 6; c.note(base + (s === 3 ? heavy : 0) + (s === 5 ? -1 : 0), s + 1, R, true); } };
drive(3600, 14.4, 2);
const m1 = c.minutes;
ok('the first minute: 3600 frames, 600 at the limit', m1.length === 1 && m1[0][0] === 3600 && m1[0][1] === 600, JSON.stringify(m1));
const a = c.last;
ok('the last 600 frames: 100 at the limit', a.frames === 600 && a.late === 100, `${a.late} of ${a.frames}`);
ok('the heavy step of the round is told', Math.abs(a.steps[4] - 16.4) < 0.01 && Math.abs(a.steps[1] - 14.4) < 0.01 && Math.abs(a.steps[6] - 13.4) < 0.01, a.steps.join(' '));
ok('most', a.most === 16.4, a.most);
drive(7200, 11.5, 2);
const m3 = c.minutes;
ok('three minutes, the later two with none at the limit', m3.length === 3 && m3[1][1] === 0 && m3[2][1] === 0 && Math.abs(m3[2][2] - 11.67) < 0.01, JSON.stringify(m3));
ok('the line names the round and the minutes', /card at its limit in 0 of the last 600 frames/.test(c.line) && /mirror's six frames 11\.5 11\.5 11\.5 13\.5 11\.5 10\.5 ms/.test(c.line) && /14\.6\/600, 11\.7\/0, 11\.7\/0/.test(c.line), c.line);

// what a frame at the limit did
const d = createCardFrames();
for (let i = 0; i < 100; i++) d.note(i === 10 ? 18 : i === 20 ? 17 : i === 30 ? 16.9 : 12, i === 10 ? SENT : i === 20 ? FIRST | 2 : 0, R, true);
const b = d.last;
ok('three at the limit: one sending, one a first drawing', b.late === 3 && b.sent === 1 && b.first === 1, JSON.stringify(b));
ok('the line says so, and no round where there is none', /in 3 of the last 100 frames \(1 sending, 1 a first drawing\)/.test(d.line) && !/mirror/.test(d.line), d.line);
// a long drive keeps the first minutes and the last
for (let i = 0; i < 3600 * 40; i++) d.note(12, 0, R, true);
ok('forty minutes: thirty kept, the line shows the first four and the last two', d.minutes.length === 30 && (d.line.match(/…/g) || []).length === 1, d.line.slice(-80));

// the fences: at which frame's beginning after it a frame was found finished (not counted while nobody drives)
const e = createCardFrames();
ok('no fence line before anything is asked', e.finishedLine === '');
e.done(3, 1, false);
for (let i = 0; i < 600; i++) { const s = 1 + (i % 6); e.done(s === 3 && i % 12 < 6 ? 2 : 1, s, true); }
const fin = e.finished;
ok('600 frames, 50 of them a frame later', fin.frames === 600 && fin.by[0] === 550 && fin.by[1] === 50 && fin.by[2] === 0, fin.by.join(' '));
ok('later than usual: half of the third step, none of the others', fin.late[3] === 50 && fin.late[1] === 0 && fin.late[6] === 0, fin.late.join(' '));
ok('the line says so', /finished 550 by the next frame, 50 a frame later, 0 later still/.test(e.finishedLine), e.finishedLine);
// a card that is always asked a frame behind: the usual is 2, and only what is later than that counts
const g = createCardFrames();
for (let i = 0; i < 300; i++) g.done(i % 10 ? 2 : 3, 0, true);
ok('a card always a frame behind: later than usual is 10 %', g.finished.usual === 2 && g.finished.late[0] === 10, JSON.stringify(g.finished));

console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
