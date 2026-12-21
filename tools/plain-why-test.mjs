// Which computers get the plain look (src/city.js plainWhy; ChatGPT's dry plan of 21 Dec 2026, #2274: "Test desktop saved
// Low after reload, touch Low, auto bottom rung, locked q=low, rich=0, prior context loss and WebDriver"). No page.
//   node tools/plain-why-test.mjs
// (city.js needs a page to load: the function's own text is taken out of it and made here)
import { readFileSync } from 'node:fs';
const src = readFileSync(new URL('../src/city.js', import.meta.url), 'utf8');
const a = src.indexOf('export function plainWhy('), b = src.indexOf('\n}\n', a) + 2;
const plainWhy = new Function(`return (${src.slice(a + 7, b)})`)();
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
];
let bad = 0;
for (const [what, flags, want] of cases) {
  const got = plainWhy(flags), ok = got === want;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${JSON.stringify(got)}${ok ? '' : ` (wanted ${JSON.stringify(want)})`}`);
}
console.log(bad ? `${bad} failed` : 'all ok');
process.exit(bad ? 1 : 0);
