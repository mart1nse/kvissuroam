// The account of frames the graphics card had no time for (src/cardframes.js): node tools/card-frames-test.mjs
// Feeds it the card's times of a made-up drive (a 60 Hz screen, the car's mirror a small step a frame with one kind of step heavy,
// a first minute slower than the rest) and holds what it says.
import { createCardFrames, SENT, FIRST, SHADOW, WATER } from '../src/cardframes.js';

let bad = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${got !== undefined ? `: ${got}` : ''}`); if (!cond) bad++; };
const R = 1000 / 60;

const c = createCardFrames();
ok('no line before anything is measured', c.line === '');
c.note(20, 1, R, false);
ok('a frame while not driving is not counted', c.last.frames === 0);
c.note(0, 1, R, true); c.note(NaN, 1, R, true); c.note(5000, 1, R, true);
ok('a reading of nothing, no number or a stall is not counted', c.last.frames === 0);

// a first minute at 14.4 ms with the mirror's blurred levels 2 ms heavier (over the limit), then two minutes at 11.5; six frames a beat:
// a look, a look written, a look, a look written, blurred levels, nothing
let f = 0;
const KIND = [1, 2, 1, 2, 3, 0];
const drive = (frames, base, heavy) => { for (let i = 0; i < frames; i++, f++) { const s = f % 6; c.note(base + (s === 4 ? heavy : 0) + (s === 5 ? -1 : 0), KIND[s], R, true); } };
drive(3600, 14.4, 2);
const m1 = c.minutes;
ok('the first minute: 3600 frames, 600 at the limit', m1.length === 1 && m1[0][0] === 3600 && m1[0][1] === 600, JSON.stringify(m1));
const a = c.last;
ok('the last 600 frames: 100 at the limit', a.frames === 600 && a.late === 100, `${a.late} of ${a.frames}`);
ok('the heavy step of the round is told', a.steps.length === 4 && Math.abs(a.steps[3] - 16.4) < 0.01 && Math.abs(a.steps[1] - 14.4) < 0.01 && Math.abs(a.steps[0] - 13.4) < 0.01, a.steps.join(' '));
ok('most', a.most === 16.4, a.most);
drive(7200, 11.5, 2);
const m3 = c.minutes;
ok('three minutes, the later two with none at the limit', m3.length === 3 && m3[1][1] === 0 && m3[2][1] === 0 && Math.abs(m3[2][2] - 11.67) < 0.01, JSON.stringify(m3));
ok('the line names the round and the minutes', /card at its limit in 0 of the last 600 frames/.test(c.line) && /with the car's mirror none 10\.5, a look 11\.5, a look written 11\.5, blurred levels 13\.5 ms/.test(c.line) && /14\.6\/600, 11\.7\/0, 11\.7\/0/.test(c.line), c.line);

// what a frame at the limit did
const d = createCardFrames();
for (let i = 0; i < 100; i++) d.note(i === 10 ? 18 : i === 20 ? 17 : i === 30 ? 16.9 : 12, i === 10 ? SENT : i === 20 ? FIRST | 2 : 0, R, true);
const b = d.last;
ok('three at the limit: one sending, one a first drawing', b.late === 3 && b.sent === 1 && b.first === 1, JSON.stringify(b));
ok('the line says so, and no round where there is none', /in 3 of the last 100 frames \(1 sending, 1 a first drawing\)/.test(d.line) && !/mirror/.test(d.line), d.line);
// the sun's shadow drawn whole every 30th frame and the water's mirror every 10th: named, with their means
const e = createCardFrames();
for (let i = 0; i < 120; i++) e.note(i % 30 === 0 ? 17 : i % 10 === 5 ? 14 : 11, (i % 30 === 0 ? SHADOW : 0) | (i % 10 === 5 ? WATER : 0), R, true);
ok('shadow redraws at the limit named, both means in the line', e.last.shadow === 4 && /4 the shadow drawn whole/.test(e.line) && /the shadow drawn whole 17\.0 ms, the water's mirror 14\.0 ms/.test(e.line), e.line);
// a long drive keeps the first minutes and the last
for (let i = 0; i < 3600 * 40; i++) d.note(12, 0, R, true);
ok('forty minutes: thirty kept, the line shows the first four and the last two', d.minutes.length === 30 && (d.line.match(/…/g) || []).length === 1, d.line.slice(-80));

console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
