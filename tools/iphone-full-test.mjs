// An iPhone's way to full screen (src/iphonefull.js): the pill, the card, a swipe that sends the browser's bars away and one that does not.
//   node tools/iphone-full-test.mjs [outdir]     (needs the dev server: npx vite --port 5198; under a minute)
// Whether a real iPhone's browser slides its bars away for the swipe this cannot say (/stats does: barsAway, barsKept). It holds the page's part:
// the card lets a finger scroll the page and nothing else does, what is on the screen stays where it is, and the page is put back.
import { launch, iphonePage } from './iphone-page.mjs';
const out = process.argv[2];
let failed = 0;
const ok = (good, what, more = '') => { if (!good) failed++; console.log(`${good ? 'ok  ' : 'FAIL'} ${what}${good || !more ? '' : ` (${more})`}`); };
const b = await launch();
const { p, touch, tap, wait, size, drive, draw } = await iphonePage(b, { w: 874, h: 338, big: 402, ins: [0, 62, 20, 62] });
const st = () => p.evaluate(() => {
  const seen = (q) => { const e = document.querySelector(q); return !!e && !e.classList.contains('hidden'); };
  return { card: seen('#fullcard'), kept: document.querySelector('#fullcard')?.classList.contains('kept'), pill: seen('#fullpill'), btn: seen('#fullbtn'), tall: document.documentElement.classList.contains('tall'), y: scrollY, top: document.querySelector('#view').getBoundingClientRect().top };
});
const swipe = async (dy) => { await touch.down(1, 437, 230); for (let i = 1; i <= 10; i++) { await wait(16); await touch.move(1, 437, 230 + dy * i / 10); } await touch.up(1); await wait(250); };
await p.waitForSelector('#fullpill', { timeout: 20000 });
let s = await st();
ok(s.pill && s.btn && !s.card && !s.tall, 'the bars up: a FULL SCREEN pill in the garage and FULL in the top bar', JSON.stringify(s));
await swipe(-150); s = await st();
ok(s.y === 0, 'a swipe in the garage scrolls nothing', JSON.stringify(s));
await tap('#fullpill'); s = await st();
ok(s.card && s.tall, 'the pill opens the card', JSON.stringify(s));
if (out) { await draw(); await p.screenshot({ path: `${out}/iphone-full-card.png` }); }
await swipe(-150); s = await st();
ok(s.y > 60 && s.top === 0, 'a swipe up on it scrolls the page, the picture stays', JSON.stringify(s));
await wait(1500); s = await st();
ok(s.card && s.kept && s.y === 0, 'bars that stay: the card says so and the page is at its top again', JSON.stringify(s));
await swipe(-150); await size(874, 402); s = await st();
ok(!s.card && !s.pill && !s.btn && s.tall && s.y > 60 && s.top === 0, 'bars gone: the card, the pill and FULL go, the page stays tall', JSON.stringify(s));
await swipe(140); await wait(2300); const y = (await st()).y;
ok(y === s.y, 'no finger scrolls it after that', `${s.y} to ${y}`);
await drive();
s = await st();
ok(s.tall && s.y === y && s.top === 0, 'nor does driving off', JSON.stringify(s));
await size(874, 338); s = await st();
ok(s.btn && !s.tall && s.y === 0, 'the bars back: FULL is there again, the page as it was', JSON.stringify(s));
await tap('#fullbtn'); s = await st();
ok(s.card, 'FULL opens the card on the road', JSON.stringify(s));
await tap('#fullcard .x'); s = await st();
ok(!s.card && !s.tall, 'its cross closes it', JSON.stringify(s));
await b.close();
console.log(failed ? `${failed} FAILED` : 'all passed');
process.exit(failed ? 1 : 0);
