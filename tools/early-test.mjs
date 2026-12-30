// The rules of src/early.js: which iPhone page starts lighter than the last one, and when it is lifted again; and what such a page says of its
// last second goes through the statistics' own counting (worker/stats.js `dth`), a made-up line does not.   node tools/early-test.mjs
// And src/lighter.js: how many lost graphics take how much of the look, and which of an iPhone's pages count as thrown out.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s, c, n) {
  if (s === 'cloudflare:workers') return { url: 'data:text/javascript,export class DurableObject {}', shortCircuit: true };
  return n(s, c);
}
export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
globalThis.location = { search: '' };
globalThis.HTMLCanvasElement = class { getContext() { return null; } };
globalThis.document = { addEventListener() {}, visibilityState: 'visible' };
const { judge, lifted } = await import('../src/early.js');
const { stepOf, lighterSearch, thrownOut, oneMore } = await import('../src/lighter.js');

let bad = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad++; };
const now = 1e12, dead = (s, ago = 5000) => ({ s, t: now - ago });

let r = judge({});
check(r.died === null && r.rec.n === 0, 'a page after one that closed in the ordinary way starts as ever');
r = judge({ own: dead(22) });
check(r.died === 22 && r.rec.n === 1, 'died 22 s after it opened: a step lighter');
const two = judge({ own: dead(40), kept: r.rec });
check(two.rec.n === 2, 'died again: two steps');
check(judge({ own: dead(12), kept: two.rec }).rec.n === 2, 'two steps are the most');
check(judge({ own: dead(400), kept: r.rec }).rec.n === 1, 'one that died after minutes of driving is the graphics level\'s matter');
check(judge({ own: { t: now } }).died === null, 'a mark of an older game with no seconds in it is none');
check(judge({ gone: { s: 30 } }).rec.n === 1, 'the graphics card taken away 30 s in counts');
check(judge({ gone: { s: 30, away: true } }).died === null, 'taken away in the background does not');
check(judge({ gone: { s: 300 } }).died === null, 'nor after minutes');
check(judge({ gone: { s: 8 }, kept: { n: 1, need: 5 } }).rec.n === 2, 'any other phone by its lost graphics alone: the second time two steps');
const up = lifted(two.rec);
check(up.n === 1 && up.back, 'held for its minutes: a step up again');
const again = judge({ own: dead(30), kept: up }).rec;
check(again.n === 2 && again.need === 10, 'too early: the wait doubles');
let k = { n: 1, need: 5, back: true };
for (let i = 0; i < 6; i++) k = lifted(judge({ own: dead(30), kept: k }).rec);
check(k.need === 40, 'to 40 minutes at most');
check(judge({ kept: { n: 9, need: 'x' } }).rec.n === 2, 'a spoilt record is read as far as it goes');
// less of the look after the graphics went several times as a page opened (src/lighter.js)
const H = 36e5, day = (...h) => h.map((x) => now - x * H);
check(stepOf(day(1, 2), now) === 0, 'graphics lost twice in a day: the whole look still');
check(stepOf(day(1, 2, 3), now) === 1 && stepOf(day(1, 2, 3, 4, 5), now) === 2, 'three times: without the newest parts; four and more: the plain page');
check(stepOf(day(1, 2, 25, 26, 30), now) === 0, 'what is over a day ago does not count');
check(stepOf(day(1, 2, 3), now, 1) === 1 && stepOf(day(1, 2, 3, 4, 5, 6), now, 1) === 1, 'an iPhone never goes to the plain page, however often its page went');
check(lighterSearch('?riga=1', 1) === '?riga=1&newlook=0&taa=0&lighter=newlook.taa', 'the switches go into the address, with a note of what was put there');
check(lighterSearch('?riga=1&newlook=0&taa=0&lighter=newlook.taa', 0) === '?riga=1', 'and out of it again');
check(lighterSearch('?riga=1&taa=1', 1) === '?riga=1&taa=1&newlook=0&lighter=newlook', 'what a person wrote there stays');
check(lighterSearch('?set=glow:1,blur:1', 0) === '?set=glow:1,blur:1' && lighterSearch('', 0) === '', 'any other page keeps its address to the letter');
// an iPhone's page that was thrown out counts too (26 Dec 2026), told by the crash guard's mark
check(thrownOut(dead(400), now) === now - 5000, 'an iPhone\'s page thrown out in this tab counts, however long it had been open');
check(thrownOut(dead(400, 3 * H), now) === 0 && thrownOut(null, now) === 0, 'not from a mark of hours ago (the whole browser was closed), nor without one');
let lost = [];
for (const t of [now - 9000, now - 9000, now - 8900, now - 4000, now]) lost = oneMore(lost, t);
check(lost.length === 3 && oneMore(lost, 0) === lost, 'the same death told twice counts once');
check(stepOf(oneMore(oneMore(day(5), now - 60000), now - 5000), now) === 1, 'the third page thrown out in a day opens the next one with less of the look');
// another page of the game takes this one's place on an iPhone or iPad alone, each time at the other of the game's two addresses (goPage in src/iphone.js; on a real page: tools/second-page-test.mjs)
const phone = async (ua, page, act = (m) => m.goPage('/?city=parnu')) => {
  let went = '', left = 0;
  const at = 'https://play.example/?city=tartu#a';
  Object.defineProperty(globalThis, 'navigator', { value: { userAgent: ua, maxTouchPoints: 5 }, configurable: true });
  globalThis.window = { __page: page };
  globalThis.window.parent = globalThis.window;
  globalThis.location = { search: '?city=tartu', origin: 'https://play.example', get href() { return at; }, set href(u) { went = `kept ${u}`; }, replace(u) { went = `replaced ${u}`; }, reload() { went = 'reloaded'; } };
  const m = await import(`../src/iphone.js?${encodeURIComponent(ua)}${JSON.stringify(page)}`);
  m.onLeave(() => { left++; });
  act(m);
  delete globalThis.window;
  return `${went} ${left}`;
};
const IP = 'Mozilla/5.0 (iPhone; CPU iPhone OS 27_0 like Mac OS X) AppleWebKit/605.1.15 CriOS/150.0 Mobile Safari/604.1', AN = 'Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 Chrome/150.0 Mobile Safari/537.36';
check(await phone(IP, { second: false }) === 'replaced https://play.example/play?city=parnu 1',
  'an iPhone\'s change of city takes the place of the page before, which Safari\'s engine would keep whole, at the second address, its marks taken away first');
check(await phone(IP, { second: true }) === 'replaced https://play.example/?city=parnu 1', 'and from there at the first');
check(await phone(IP, { second: true, n: 1 }, (m) => m.loadAgain()) === 'replaced https://play.example/?city=tartu 1', 'a page loaded again the same way, with nothing after a # (it would stay where it is)');
check(await phone(AN, { second: false }) === 'kept /?city=parnu 0' && await phone(AN, { second: false, n: 1 }, (m) => m.loadAgain()) === 'reloaded 0', 'any other browser keeps its way back, and its reload');
// the statistics
const { addBundle } = await import('../worker/stats.js');
const t = {};
addBundle(t, { v: 1, city: 'tartu', dth: {
  '844x390|chrome|v18|e0|page|0-5|o5-14|k0|parked passat': 1, '844x390|chrome|v18|e1|card|garage|o0|k0|-': 2, '844x390|chrome|v18|e2l1|page|90+|o0|k0|-': 1, '844x390|chrome|v18|e2l1n2c|page|90+|o0|k0|-': 1, '844x390|chrome|v18|e2l3|page|90+|o0|k0|-': 1,
  '874x402|safari|v27|e0|tab|garage60|o0|k0|-': 1, '844x390|chrome|v27|e0|page|back|o1-4|k0|-': 1, '844x390|chrome|v27|e0|page|garage5|o0|k0|-': 1,
  '844x390|chrome|v18|e0|page|<b>|o0|k0|x': 1, '844x390|opera|v18|e0|page|0-5|o0|k0|x': 1, '844x390|chrome|v18|e7|page|0-5|o0|k0|x': 1 } });
check(Object.keys(t.dth || {}).length === 6, 'the six real lines of a page that died are counted, five made-up ones are not');
addBundle(t, { v: 1, city: 'tartu', death: { 'phone|iOS|m?|L4|c3|card|t<1|h?|x150-300|s844x390|chrome': 1, 'phone|iOS|m?|L4|c3|lost|t<1|h?|x150-300|s844x390|chrome': 1 } });
check(Object.keys(t.death || {}).length === 1, 'and so are graphics taken away, by a name of their own');
const full = {};
for (let i = 0; i < 9; i++) addBundle(full, { v: 1, city: 'tartu', dth: Object.fromEntries(Array.from({ length: 100 }, (_, k) => [`844x390|chrome|v18|e0|page|0-5|o0|k0|job ${i} ${k}`, 1])) });
check(Object.keys(full.dth).length === 300, 'and no more than 300 different ones a day');
// (a city still behind its key: its line lies apart, without the city's name, and nothing else of it is told)
const hidden = {};
addBundle(hidden, { v: 1, dtx: { '844x390|chrome|v18|e0n2c|page|20-40|o0|k0|t3 l5 b': 1, '844x390|chrome|v18|e0|page|20-40|o0|k0|<b>': 1 } });
check(JSON.stringify(hidden.dtx) === '{"844x390|chrome|v18|e0n2c|page|20-40|o0|k0|t3 l5 b":1}' && !hidden.dth, 'a hidden city\'s line lies apart from the others');
console.log(bad ? `${bad} wrong` : 'all as it should be');
process.exit(bad ? 1 : 0);
