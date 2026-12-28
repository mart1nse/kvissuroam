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

let r = judge({ now });
check(r.died === null && r.rec.n === 0, 'a page after one that closed in the ordinary way starts as ever');
r = judge({ own: dead(22), now });
check(r.died === 22 && r.rec.n === 1, 'died 22 s after it opened: a step lighter');
const two = judge({ own: dead(40), kept: r.rec, now });
check(two.rec.n === 2, 'died again: two steps');
check(judge({ own: dead(12), kept: two.rec, now }).rec.n === 2, 'two steps are the most');
check(judge({ own: dead(400), kept: r.rec, now }).rec.n === 1, 'one that died after minutes of driving is the graphics level\'s matter');
check(judge({ own: { t: now }, now }).died === null, 'a mark of an older game with no seconds in it is none');
check(judge({ shared: dead(20, 9000), now }).died === null, 'the browser\'s mark still being written (another tab) is none');
check(judge({ shared: dead(20, 60000), now }).rec.n === 1, 'the browser\'s mark left alone for a minute counts on an older iPhone');
check(judge({ shared: dead(20, 60000), older: false, now }).died === null, 'and not on a newer one (a page closed from the app switcher)');
check(judge({ gone: { s: 30 }, now }).rec.n === 1, 'the graphics card taken away 30 s in counts');
check(judge({ gone: { s: 30, away: true }, now }).died === null, 'taken away in the background does not');
check(judge({ gone: { s: 300 }, now }).died === null, 'nor after minutes');
check(judge({ gone: { s: 8 }, kept: { n: 1, need: 5 }, now }).rec.n === 2, 'any other phone by its lost graphics alone: the second time two steps');
const up = lifted(two.rec);
check(up.n === 1 && up.back, 'held for its minutes: a step up again');
const again = judge({ own: dead(30), kept: up, now }).rec;
check(again.n === 2 && again.need === 10, 'too early: the wait doubles');
let k = { n: 1, need: 5, back: true };
for (let i = 0; i < 6; i++) k = lifted(judge({ own: dead(30), kept: k, now }).rec);
check(k.need === 40, 'to 40 minutes at most');
check(judge({ kept: { n: 9, need: 'x' }, now }).rec.n === 2, 'a spoilt record is read as far as it goes');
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
check(thrownOut({ own: dead(400), now }) === now - 5000, 'an iPhone\'s page thrown out in this tab counts, however long it had been open');
check(thrownOut({ own: dead(400, 3 * H), now }) === 0 && thrownOut({ now }) === 0, 'not from a mark of hours ago (the whole browser was closed), nor without one');
check(thrownOut({ shared: dead(20, 60000), now }) === now - 60000 && thrownOut({ shared: dead(400, 60000), now }) === 0 && thrownOut({ shared: dead(20, 60000), older: false, now }) === 0 && thrownOut({ shared: dead(20, 9000), now }) === 0,
  'found in a new tab: its first 75 s alone, on an older iPhone, once nobody writes it');
let lost = [];
for (const t of [now - 9000, now - 9000, now - 8900, now - 4000, now]) lost = oneMore(lost, t);
check(lost.length === 3 && oneMore(lost, 0) === lost, 'the same death told twice counts once');
check(stepOf(oneMore(oneMore(day(5), now - 60000), now - 5000), now) === 1, 'the third page thrown out in a day opens the next one with less of the look');
// another page of the game takes this one's place on an iPhone or iPad alone (goPage in src/iphone.js)
const phone = async (ua) => {
  let went = '';
  Object.defineProperty(globalThis, 'navigator', { value: { userAgent: ua, maxTouchPoints: 5 }, configurable: true });
  globalThis.location = { search: '', set href(u) { went = `kept ${u}`; }, replace(u) { went = `replaced ${u}`; } };
  (await import(`../src/iphone.js?${encodeURIComponent(ua)}`)).goPage('/?city=parnu');
  return went;
};
check(await phone('Mozilla/5.0 (iPhone; CPU iPhone OS 27_0 like Mac OS X) AppleWebKit/605.1.15 CriOS/150.0 Mobile Safari/604.1') === 'replaced /?city=parnu',
  'an iPhone\'s change of city takes the place of the page before, which Safari\'s engine would keep whole');
check(await phone('Mozilla/5.0 (Linux; Android 16) AppleWebKit/537.36 Chrome/150.0 Mobile Safari/537.36') === 'kept /?city=parnu', 'any other browser keeps its way back');
// the statistics
const { addBundle } = await import('../worker/stats.js');
const t = {};
addBundle(t, { v: 1, city: 'tartu', dth: {
  '844x390|chrome|v18|e0|page|0-5|o5-14|k0|parked passat': 1, '844x390|chrome|v18|e1|card|garage|o0|k0|-': 2, '844x390|chrome|v18|e2l1|page|90+|o0|k0|-': 1, '844x390|chrome|v18|e2l1n2|page|90+|o0|k0|-': 1, '844x390|chrome|v18|e2l3|page|90+|o0|k0|-': 1,
  '844x390|chrome|v18|e0|page|<b>|o0|k0|x': 1, '844x390|opera|v18|e0|page|0-5|o0|k0|x': 1, '844x390|chrome|v18|e7|page|0-5|o0|k0|x': 1 } });
check(Object.keys(t.dth || {}).length === 4, 'the four real lines of a page that died are counted, four made-up ones are not');
const full = {};
for (let i = 0; i < 9; i++) addBundle(full, { v: 1, city: 'tartu', dth: Object.fromEntries(Array.from({ length: 100 }, (_, k) => [`844x390|chrome|v18|e0|page|0-5|o0|k0|job ${i} ${k}`, 1])) });
check(Object.keys(full.dth).length === 300, 'and no more than 300 different ones a day');
console.log(bad ? `${bad} wrong` : 'all as it should be');
process.exit(bad ? 1 : 0);
