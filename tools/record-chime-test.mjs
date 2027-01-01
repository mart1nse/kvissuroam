// Your own lap record's chime beside the one for somebody else's (src/audio-chimes.js): how loud, how long, that it begins at once, and who asks for which.
//   node tools/record-chime-test.mjs [out=<dir>]     (no dev server, a few seconds; out: also writes both as .wav)
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv.find((a) => a.startsWith('out='))?.slice(4);
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const src = fs.readFileSync(new URL('../src/audio-chimes.js', import.meta.url), 'utf8');
const browser = await chromium.launch(), page = await browser.newPage();
const play = (kind) => page.evaluate(async ([code, kind]) => {
  const m = await import(URL.createObjectURL(new Blob([code], { type: 'text/javascript' })));
  const ctx = new OfflineAudioContext(1, 44100 * 6, 44100), master = ctx.createGain();
  master.gain.value = 0.5; master.connect(ctx.destination);      // (as audio.js's master)
  if (kind === 'lapRecord') m.recordChime(ctx, master, 0.05); else m.noteChime(ctx, master, 0.05, kind);
  return [...(await ctx.startRendering()).getChannelData(0)];
}, [src, kind]);
const peak = (a) => a.reduce((m, v) => Math.max(m, Math.abs(v)), 0);
const lasts = (a) => { let i = a.length - 1; while (i > 0 && Math.abs(a[i]) < 0.002) i--; return i / 44100; };
const wav = (a, file) => {
  const b = Buffer.alloc(44 + a.length * 2);
  b.write('RIFF', 0); b.writeUInt32LE(36 + a.length * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22);
  b.writeUInt32LE(44100, 24); b.writeUInt32LE(88200, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(a.length * 2, 40);
  a.forEach((v, i) => b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v)) * 32767), 44 + i * 2));
  fs.writeFileSync(file, b);
};
const theirs = await play('record'), rec = await play('lapRecord');
await browser.close();
const say = (a) => `peak ${peak(a).toFixed(3)}, ${lasts(a).toFixed(2)} s`;
check("somebody else's record is short", lasts(theirs) < 0.9 && peak(theirs) > 0.05, say(theirs));
const first = rec.findIndex((v) => Math.abs(v) > 0.01) / 44100 - 0.05;
check('your own rings longer', lasts(rec) > 3 && lasts(rec) < 5, say(rec));
check('and is heard at once', first < 0.03, `${(first * 1000).toFixed(0)} ms`);
check('and is about as loud, not a shout', peak(rec) > 0.8 * peak(theirs) && peak(rec) < 1.8 * peak(theirs));
const read = (f) => fs.readFileSync(new URL(`../src/${f}`, import.meta.url), 'utf8');
check('the banners ask for the right one', read('race/racemode.js').includes("kind === 'rec' ? 'lapRecord' : kind === 'pb' ? '' : 'join'"));
check("no lap's record asks for the short one", !/info\??\.record\) audio\.chime\?\.\('record'\)/.test(read('main.js') + read('race/speedlap.js')));
if (out) { fs.mkdirSync(out, { recursive: true }); wav(theirs, `${out}/others-record.wav`); wav(rec, `${out}/lap-record.wav`); }
process.exit(bad ? 1 : 0);
