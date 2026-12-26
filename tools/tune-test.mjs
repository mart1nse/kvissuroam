// The sliders of ?tune=1 (src/tune.js): their six groups, the search box and the keys typed into it, on a page of its own with made-up values.
//   node tools/tune-test.mjs [shots=<dir>]        (a few seconds, no server)
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { GROUPS, search } from '../src/tune.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const shots = process.argv.find((a) => a.startsWith('shots='))?.slice(6);

let fails = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${cond ? '' : `  (got ${JSON.stringify(got)})`}`); if (!cond) fails++; };

// 1. the list: every value once, every slider whole
const rows = GROUPS.flatMap(([, parts]) => parts.flatMap(([, r]) => r)), names = rows.map(([k]) => k);
ok('six groups', GROUPS.length === 6, GROUPS.length);
ok('no value twice', new Set(names).size === names.length, names.filter((k, i) => names.indexOf(k) !== i));
ok('every slider has a label, an end past its start and a step', rows.every(([, l, lo, hi, st]) => l && hi > lo && st > 0), rows.filter(([, l, lo, hi, st]) => !(l && hi > lo && st > 0)));

// 2. what is typed and what it finds
const finds = (q, some, not = []) => { const f = search(q); ok(`"${q}" finds ${some.join(', ')}${not.length ? `, not ${not.join(', ')}` : ''}`, some.every((k) => f.has(k)) && !not.some((k) => f.has(k)), [...f]); };
finds('rain', ['rain'], ['grain', 'bgrain']);
finds('car', ['mirror', 'rroad', 'cdapple', 'carao', 'cshadow', 'clights'], ['roofmist']);
finds('fog dark', ['fdark'], ['mdark', 'fsat']);
finds('haze1', ['haze1'], ['haze2']);
finds('Puddles', ['puddle', 'pudamt'], ['tcon']);
finds('lit windows', ['litwin', 'rooms'], ['glass']);
ok('nothing by a name that is not there', !search('zebra').size, [...search('zebra')]);
ok('a group by its own name where no slider has it', search('trees grass ground').size === GROUPS[5][1].reduce((n, [, r]) => n + r.length, 0), search('trees grass ground').size);

// 3. the panel itself, as a computer and as a phone
const src = readFileSync(new URL('../src/tune.js', import.meta.url), 'utf8');
const html = `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>*{box-sizing:border-box;touch-action:none}html,body{margin:0;height:100%;font-family:"Trebuchet MS",sans-serif;user-select:none;-webkit-user-select:none;background:linear-gradient(#7a5fa8,#e8a0b8)}button{font-family:inherit}</style><body><script type="module">
import { createTune, GROUPS } from '/tune.js';
const phone = new URLSearchParams(location.search).has('phone'), v = { sky: 1 };
for (const [, parts] of GROUPS) for (const [, rows] of parts) for (const [k, , lo, hi] of rows) if (k !== 'steam') v[k] = lo + (hi - lo) / 3;
window.keys = []; window.v = v;
addEventListener('keydown', (e) => keys.push(e.code)); addEventListener('keyup', (e) => keys.push('up ' + e.code));
window.ui = createTune({ get: (k) => v[k], put: (k, x) => { v[k] = x; }, phone, skies: { names: ['EVENING', 'PEARL', 'COPPER'], list: [0, 1, 2], label: 'SKY', keep() {} } });
</script>`;
const server = createServer((q, r) => { const js = q.url.startsWith('/tune.js'); r.setHeader('content-type', js ? 'text/javascript' : 'text/html'); r.end(js ? src : html); });
await new Promise((go) => server.listen(0, '127.0.0.1', go));
const at = `http://127.0.0.1:${server.address().port}/`;
const b = await chromium.launch();
const see = (p) => p.evaluate(() => {
  const shown = (el) => el.getClientRects().length > 0, all = (q) => [...document.querySelectorAll(q)], box = document.querySelector('#tune').getBoundingClientRect(), list = document.querySelector('[data-g]').parentElement.parentElement;
  const cut = list.getBoundingClientRect(), inside = (el) => { const r = el.getBoundingClientRect(); return r.top >= cut.top - 1 && r.bottom <= cut.bottom + 1; };
  return { heads: all('[data-g]').filter(shown).map((e) => e.dataset.g), rows: all('[data-k]').filter(shown).map((e) => e.dataset.k), inView: all('[data-g]').filter((e) => shown(e) && inside(e)).map((e) => e.dataset.g),
    text: document.querySelector('#tune').innerText, focus: document.activeElement?.matches('[data-q]') || false, keys: window.keys.splice(0), top: box.top, bottom: innerHeight - box.bottom, seekTop: document.querySelector('[data-q]').getBoundingClientRect().top - cut.top };
});
for (const [name, size, phone] of [['computer', { width: 1280, height: 720 }, false], ['phone', { width: 844, height: 390 }, true], ['low phone', { width: 800, height: 304 }, true]]) {
  const p = await (await b.newContext({ viewport: size, hasTouch: phone, isMobile: phone })).newPage();
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  const press = (q) => (phone ? p.tap(q) : p.click(q));
  const shot = (n) => (shots ? p.screenshot({ path: `${shots}/${name.replace(' ', '-')}-${n}.png` }) : null);
  await p.goto(at + (phone ? '?phone' : ''));
  await p.waitForSelector('#tune', { state: 'attached' });
  if (phone) { ok(`${name}: folded at first`, !(await see(p)).heads.length); await press('[data-a="fold"]'); }
  let s = await see(p);
  ok(`${name}: six names and no slider at first, all six in view, the search box over them`, s.heads.length === 6 && s.inView.length === 6 && !s.rows.length && s.seekTop < 0, s);
  await shot('shut');
  await press('[data-g="FOG, MIST AND STEAM"]');
  s = await see(p);
  ok(`${name}: a group opens by its name, at the list's top`, s.rows.includes('haze0') && s.rows.includes('gmist') && !s.rows.includes('glow') && !s.rows.includes('steam') && s.inView[0] === 'FOG, MIST AND STEAM', s);
  await shot('open');
  const far = await p.evaluate(() => { const l = document.querySelector('[data-g]').parentElement.parentElement; l.scrollTop += 300; const g = document.querySelector('[data-g="FOG, MIST AND STEAM"]').getBoundingClientRect(); return g.top - l.getBoundingClientRect().top; });
  ok(`${name}: its name stays at the top further down`, Math.abs(far) < 1, far);
  await p.reload();
  if (phone) await press('[data-a="fold"]');
  s = await see(p);
  ok(`${name}: open the next time too`, s.rows.includes('haze0') && !s.rows.includes('glow'), s.rows);
  await p.evaluate(() => { const l = document.querySelector('[data-g]').parentElement.parentElement; l.scrollTop = 0; });
  await press('[data-g="FOG, MIST AND STEAM"]');
  s = await see(p);
  ok(`${name}: and shut again`, !s.rows.length && s.inView.length === 6, s);

  // the arrow held as the box is pressed is let go; what is typed stays off the car
  await p.keyboard.down('ArrowUp');
  await press('[data-q]');
  await p.keyboard.up('ArrowUp');
  await p.keyboard.type('mirror race');
  s = await see(p);
  ok(`${name}: typed: only what is found, under its group's name`, s.focus && s.rows.join() === 'line' && s.heads.join() === 'CAR, ROAD AND WATER', s);
  ok(`${name}: the car gets none of the typed keys, and the arrow let go`, s.keys.filter((k) => !k.startsWith('up ')).join() === 'ArrowUp' && s.keys.includes('up ArrowUp'), s.keys);
  if (phone) ok(`${name}: the panel at the screen's top while one types`, s.top === 8, s.top);
  await p.keyboard.press('Control+a'); await p.keyboard.type('mirror');
  await shot('search');
  await p.keyboard.press('Enter');
  await p.keyboard.press('ArrowUp');
  await p.waitForTimeout(400);
  s = await see(p);
  ok(`${name}: Enter gives the keys back, what was found stays`, !s.focus && s.keys.includes('ArrowUp') && s.rows.includes('mirror') && s.rows.includes('film'), s);
  if (phone) ok(`${name}: and the panel is back at the bottom`, s.bottom === 8, s.bottom);
  // a slider found is dragged as ever, and takes the keys off the box
  await press('[data-q]');
  await p.waitForTimeout(50);
  await p.evaluate(() => { const r = document.querySelector('[data-k="film"]'), l = document.querySelector('[data-g]').parentElement.parentElement; l.scrollTop = r.offsetTop - l.offsetTop - 40; });
  const t = await p.locator('[data-k="film"] [data-t]').boundingBox();
  await p.mouse.move(t.x + 2, t.y + 5); await p.mouse.down(); await p.mouse.move(t.x + t.width * 0.75, t.y + 5);
  const held = await p.evaluate(() => ({ film: v.film, focus: document.activeElement.matches('[data-q]'), dim: document.querySelector('[data-k="mirror"]').style.opacity, own: document.querySelector('[data-k="film"]').style.opacity }));
  await p.mouse.up();
  ok(`${name}: a slider dragged: its value, the rest faint meanwhile, the keys the car's`, Math.abs(held.film - 0.75) < 0.03 && !held.focus && held.dim === '0.1' && held.own === '', held);
  ok(`${name}: and the line to copy has it`, /film:0\.75/.test(await p.evaluate(() => ui.text())) && /^sky:1,/.test(await p.evaluate(() => ui.text())));
  // the group's name in a search opens the whole group
  await p.waitForTimeout(400);
  await press('[data-g="CAR, ROAD AND WATER"]');
  s = await see(p);
  ok(`${name}: a group's name pressed in a search opens it whole`, s.heads.length === 6 && s.rows.includes('gloss') && s.rows.includes('rain'), s);
  await press('[data-q]'); await p.keyboard.type('steam');
  s = await see(p);
  ok(`${name}: a value of other cities is told`, !s.rows.length && /NOT ON THIS CITY'S PAGE: STEAM/.test(s.text), s.text);
  await p.keyboard.press('Control+a'); await p.keyboard.type('zebra');
  ok(`${name}: and nothing by a name nobody has`, /NOTHING BY THAT NAME/.test((await see(p)).text));
  await p.keyboard.press('Escape');
  s = await see(p);
  ok(`${name}: Escape empties the box`, !s.focus && s.heads.length === 6 && !s.keys.includes('Escape'), s);
  ok(`${name}: no errors`, !errs.length, errs);
  await p.close();
}
await b.close();
server.close();
console.log(fails ? `\n${fails} FAILED` : '\nall as it should be');
process.exit(fails ? 1 : 0);
