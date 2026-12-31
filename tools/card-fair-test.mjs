// What is shown of a card's timer that reads too long (src/cardtrust.js, `fair`): node tools/card-fair-test.mjs
// Made-up cards whose true time is known; the figure shown is held against it. No page.
import { createCardTrust, keptRead } from '../src/cardtrust.js';

let bad = 0;
const ok = (what, cond, got) => { console.log(`${cond ? 'ok  ' : 'FAIL'} ${what}${got !== undefined ? `: ${got}` : ''}`); if (!cond) bad++; };
const R = 1000 / 60;
let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
// secs of driving: the card takes `real` ms, its timer says `k` times that, frames come at `gap`
const drive = (t, secs, real, k, gap = R) => { for (let i = 0; i < secs * 1000 / gap; i++) { t.card(real * k * (0.95 + rnd() * 0.1)); t.frame(gap, true); } };
const store = () => { const m = {}; return { m, getItem: (k) => m[k] ?? null, setItem: (k, v) => { m[k] = v; } }; };

// a true timer, light, full and too slow for the screen (its frames come later then): shown as it is, whatever happens
const a = createCardTrust();
drive(a, 30, 9, 1); drive(a, 30, 16.6, 1); drive(a, 30, 24, 1, 24.5);
ok('a true timer is never touched', a.ratio === 1 && !a.wrong && a.fair(12.3) === 12.3, a.ratio);

// one that says 1.54 times too much (Martin's Mac at Biķernieki: 25.7 where there were 16.7), a light place, then a heavy one
const s = store(), who = 'a Mac Chrome/150';
const b = createCardTrust(keptRead(who, s));
drive(b, 20, 10, 1.54);
ok('nothing is said against it where it says nothing impossible', b.ratio === 1 && !b.wrong);
drive(b, 20, 16, 1.54);
ok('a heavy place finds it out', b.wrong && b.ratio > 1.4 && b.ratio < 1.56, b.ratio.toFixed(3));
ok('13.8 ms, which it calls 21.2, is shown within 6 % over the truth and 2 % under it', b.fair(21.2) < 13.8 * 1.06 && b.fair(21.2) > 13.8 * 0.98, b.fair(21.2).toFixed(1));
const was = b.ratio;
drive(b, 60, 8, 1.54);
ok('a light place after it changes nothing', b.ratio === was);
// one bad span alone (a stall in the timer) teaches nothing
drive(b, 2, 16, 1.95); drive(b, 10, 8, 1.54);
ok('one odd span teaches nothing', b.ratio < 1.6, b.ratio.toFixed(3));

// the next visit begins with it, nothing left out of account yet; another card, another browser or a month on does not
const now = Date.now(), n = createCardTrust(keptRead(who, s, now));
ok('the next visit knows it from the start, and judges for itself', Math.abs(n.ratio - b.ratio) < 0.001 && !n.wrong, n.ratio);
ok('another card or browser does not', keptRead('a Mac Chrome/151', s, now).ratio === 1);
ok('nor a month later', keptRead(who, s, now + 31 * 864e5).ratio === 1);
s.m['kvissuroam.cardread'] = '{nonsense';
ok('nonsense in the browser is nothing', keptRead(who, s).ratio === 1);
ok('no store at all', keptRead(who, { getItem() { throw 1; }, setItem() { throw 1; } }).ratio === 1);

console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
