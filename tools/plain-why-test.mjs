// Which computers get the plain look (src/city.js plainWhy; ChatGPT's dry plan of 21 Dec 2026, #2274: "Test desktop saved
// Low after reload, touch Low, auto bottom rung, locked q=low, rich=0, prior context loss and WebDriver"). No page.
//   node tools/plain-why-test.mjs
// (city.js needs a page to load: the function's own text is taken out of it and made here)
import { readFileSync } from 'node:fs';
const src = readFileSync(new URL('../src/city.js', import.meta.url), 'utf8');
const a = src.indexOf('export function plainWhy('), b = src.indexOf('\n}\n', a) + 2;
const plainWhy = new Function(`return (${src.slice(a + 7, b)})`)();
const h = src.indexOf('export function heldBefore('), heldBefore = new Function(`return (${src.slice(h + 7, src.indexOf('\n', h))})`)();
const l = src.indexOf('export function leanFor('), leanFor = new Function(`return (${src.slice(l + 7, src.indexOf('\n', l))})`)();
const cases = [
  ['a fast desktop', {}, ''],
  ['desktop, GRAPHICS LOW saved, reloaded', { gfx: 'low' }, 'graphics set low'],
  ['desktop, AUTO (bottom rung is not saved as low)', { gfx: 'auto' }, ''],
  ['desktop, extra low found last time', { xlow: '1' }, 'slow last time'],
  ['desktop, graphics lost on screen before', { mark: 'graphics lost' }, 'graphics lost'],
  ['desktop, two cores', { cores: 2 }, 'two processor cores'],
  ['desktop, 4 GB', { memory: 4 }, '4 GB of memory'],
  ['phone with LOW saved', { touch: true, gfx: 'low' }, ''],
  ['?rich=0 or ?rich=1 named (the address decides)', { rich: true, gfx: 'low' }, ''],
  ['a test browser with LOW saved', { webdriver: true, gfx: 'low' }, ''],
  ['a test browser with LOW saved and ?realplain=1', { webdriver: true, realPlain: true, gfx: 'low' }, 'graphics set low'],
  // (24 Dec 2026, office laptops: the graphics chip's kind, src/chips.js)
  ['a laptop of 2013, first visit (Intel HD 4400)', { cores: 4, memory: 8, chip: 'old' }, 'old graphics chip'],
  ['the same on AUTO', { cores: 4, memory: 8, chip: 'old', gfx: 'auto' }, 'old graphics chip'],
  ['the same, MEDIUM picked by hand', { cores: 4, memory: 8, chip: 'old', gfx: 'medium' }, ''],
  ['the same, HIGH picked by hand', { cores: 4, memory: 8, chip: 'old', gfx: 'high' }, ''],
  ['the same, that has carried the richer look', { cores: 4, memory: 8, chip: 'old', held: true }, ''],
  ['the same with ?rich=1', { cores: 4, memory: 8, chip: 'old', rich: true }, ''],
  ['a laptop of 2018 (UHD 620)', { cores: 8, memory: 8, chip: 'office' }, ''],
  ['a laptop of 2021 (Iris Xe)', { cores: 8, memory: 8, chip: 'newer' }, ''],
  // (30 Dec 2026, Martin: "force high does not put the game into the rich look": HIGH picked by hand is given on every computer, but for a card that was lost)
  ['HIGH, slow last time', { gfx: 'high', xlow: '1' }, ''], ['HIGH, two cores', { gfx: 'high', cores: 2 }, ''], ['HIGH, 4 GB', { gfx: 'high', memory: 4 }, ''],
  ['HIGH, card lost', { gfx: 'high', mark: 'graphics lost' }, 'graphics lost'], ['MEDIUM, slow last time', { gfx: 'medium', xlow: '1' }, 'slow last time'],
];
let bad = 0;
for (const [what, flags, want] of cases) {
  const got = plainWhy(flags), ok = got === want;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${JSON.stringify(got)}${ok ? '' : ` (wanted ${JSON.stringify(want)})`}`);
}
const saves = [
  ['nothing saved', null, false], ['level 6 of the richer look', '{"ladder":"x","level":6}', true], ['level 2 of it', '{"ladder":"x","level":2}', false],
  ['level 8 of the lighter page', '{"ladder":"x","level":8,"plain":1}', false], ['not readable', '{', false],
  ['level 6 of a phone\'s ladder (a touch laptop before 24 Dec 2026)', '{"ladder":"1.5/1024/70/520","level":6}', false], ['level 6 of a computer\'s', '{"ladder":"1.25/2048/150/1000/soft","level":6}', true],
];
for (const [what, saved, want] of saves) {
  const got = heldBefore(saved), ok = got === want;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} held before, ${what}: ${got}`);
}
// (28 Dec 2026: which of them have the look's light form in place of the wholly plain page)
for (const [why, want] of [['', false], ['old graphics chip', true], ['graphics set low', true], ['slow last time', true], ['two processor cores', true], ['graphics lost', false], ['3D graphics refused', false], ['4 GB of memory', false]]) {
  const got = leanFor(why), ok = got === want;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} the light form for "${why}": ${got}`);
}
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
