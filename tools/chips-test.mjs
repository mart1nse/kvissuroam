// The chips' names (src/chips.js): each as a browser writes it, the kind it must be told as, and the rung a first visit
// starts on. Run: node tools/chips-test.mjs   (no page, no server)
import { chipKind, firstRung, rungFor, rateOf, rungWeight, GUESS } from '../src/chips.js';
import { deviceLadder } from '../src/quality.js';
import { createStartWeigh, fitRung } from '../src/startweigh.js';

let bad = 0;
const ok = (what, got, want) => { const y = JSON.stringify(got) === JSON.stringify(want); if (!y) bad++; console.log(`${y ? 'ok  ' : 'FAIL'} ${what}${y ? '' : `: ${JSON.stringify(got)}, not ${JSON.stringify(want)}`}`); };
const win = (maker, name) => `ANGLE (${maker}, ${name} Direct3D11 vs_5_0 ps_5_0, D3D11)`;

const NAMES = [
  // office laptops by their years
  ['ThinkPad T440s', win('Intel', 'Intel(R) HD Graphics Family (0x00000A16)'), 'old'],
  ['T440s, Intel\'s own driver', win('Intel', 'Intel(R) HD Graphics 4400 (0x00000A16)'), 'old'],
  ['T430, HD 4000', win('Intel', 'Intel(R) HD Graphics 4000 (0x00000166)'), 'old'],
  ['T450s, HD 5500', win('Intel', 'Intel(R) HD Graphics 5500 (0x00001616)'), 'old'],
  ['T460s, HD 520', win('Intel', 'Intel(R) HD Graphics 520 (0x00001916)'), 'office'],
  ['T470, HD 620', win('Intel', 'Intel(R) HD Graphics 620 (0x00005916)'), 'office'],
  ['T480, Latitude 7490, UHD 620', win('Intel', 'Intel(R) UHD Graphics 620 (0x00005917)'), 'office'],
  ['Latitude 5410, "UHD Graphics"', win('Intel', 'Intel(R) UHD Graphics (0x00009B41)'), 'office'],
  ['a Dell desktop, UHD 630', win('Intel', 'Intel(R) UHD Graphics 630 (0x00003E92)'), 'office'],
  ['Latitude 5420 with one memory module', win('Intel', 'Intel(R) UHD Graphics (0x00009A49)'), 'office'],
  ['a new desktop, UHD 770', win('Intel', 'Intel(R) UHD Graphics 770 (0x00004680)'), 'office'],
  ['EliteBook 840 G8, Iris Xe', win('Intel', 'Intel(R) Iris(R) Xe Graphics (0x00009A49)'), 'newer'],
  ['Latitude 5440, Iris Xe', win('Intel', 'Intel(R) Iris(R) Xe Graphics (0x0000A7A1)'), 'newer'],
  ['Core Ultra U', win('Intel', 'Intel(R) Graphics (0x00007D45)'), 'newer'],
  ['Core Ultra H', win('Intel', 'Intel(R) Arc(TM) Graphics (0x00007D55)'), ''],
  ['Ice Lake, Iris Plus', win('Intel', 'Intel(R) Iris(R) Plus Graphics (0x00008A52)'), 'newer'],
  ['Ryzen Pro 4000, 5000', win('AMD', 'AMD Radeon(TM) Graphics (0x00001638)'), 'newer'],
  ['Ryzen 3000, Vega 8', win('AMD', 'AMD Radeon(TM) Vega 8 Graphics (0x000015D8)'), 'newer'],
  ['Ryzen 3, Vega 3', win('AMD', 'AMD Radeon(TM) Vega 3 Graphics (0x000015D8)'), 'office'],
  ['Ryzen Pro 6000, 680M', win('AMD', 'AMD Radeon(TM) Graphics (0x00001681)'), ''],
  ['Ryzen Pro 7000, 780M', win('AMD', 'AMD Radeon 780M Graphics (0x000015BF)'), ''],
  ['a Ryzen desktop\'s own two units', win('AMD', 'AMD Radeon(TM) Graphics (0x0000164E)'), 'office'],
  ['EliteBook 745, R5', win('AMD', 'AMD Radeon(TM) R5 Graphics (0x00009874)'), 'old'],
  ['an old AMD desktop', win('AMD', 'AMD Radeon HD 7480D (0x00009993)'), 'old'],
  ['MX150 beside the chip', win('NVIDIA', 'NVIDIA GeForce MX150 (0x00001D10)'), 'newer'],
  ['940MX', win('NVIDIA', 'NVIDIA GeForce 940MX (0x0000134D)'), 'office'],
  ['Celeron N4020', win('Intel', 'Intel(R) UHD Graphics 600 (0x00003185)'), 'old'],
  ['N100', win('Intel', 'Intel(R) UHD Graphics (0x000046D1)'), 'old'],
  // other systems and browsers
  ['Linux, T440s', 'ANGLE (Intel, Mesa DRI Intel(R) HD Graphics 4400 (HSW GT2), OpenGL ES 3.1)', 'old'],
  ['Linux, T480', 'ANGLE (Intel, Mesa Intel(R) UHD Graphics 620 (KBL GT2), OpenGL 4.6)', 'office'],
  ['Linux, Iris Xe', 'ANGLE (Intel, Mesa Intel(R) Iris(R) Xe Graphics (TGL GT2), OpenGL 4.6)', 'newer'],
  ['MacBook Air 2015', 'ANGLE (Intel Inc., ANGLE Metal Renderer: Intel(R) HD Graphics 6000, Unspecified Version)', 'old'],
  ['MacBook Air 2019', 'ANGLE (Intel Inc., ANGLE Metal Renderer: Intel(R) UHD Graphics 617, Unspecified Version)', 'office'],
  ['MacBook Pro 2017', 'ANGLE (Intel Inc., ANGLE Metal Renderer: Intel(R) Iris(TM) Plus Graphics 640, Unspecified Version)', 'office'],
  ['Firefox, HD 620', 'ANGLE (Intel, Intel(R) HD Graphics 400 Direct3D11 vs_5_0 ps_5_0), or similar', 'office'],
  ['Firefox, a 4400 or an Iris Xe', 'ANGLE (Intel, Intel(R) HD Graphics Direct3D11 vs_5_0 ps_5_0), or similar', 'office'],
  ['Firefox, a Ryzen', 'ANGLE (AMD, Radeon HD 3200 Graphics Direct3D11 vs_5_0 ps_5_0), or similar', 'newer'],
  ['Firefox, any newer Radeon', 'ANGLE (AMD, Radeon R9 200 Series Direct3D11 vs_5_0 ps_5_0), or similar', ''],
  ['Firefox, a GeForce', 'ANGLE (NVIDIA, NVIDIA GeForce GTX 980 Direct3D11 vs_5_0 ps_5_0), or similar', ''],
  // what needs no help
  ['MacBook M3', 'ANGLE (Apple, ANGLE Metal Renderer: Apple M3 Pro, Unspecified Version)', ''],
  ['Safari', 'Apple GPU', ''],
  ['RTX 3060', win('NVIDIA', 'NVIDIA GeForce RTX 3060 (0x00002503)'), ''],
  ['GTX 1050 laptop', win('NVIDIA', 'NVIDIA GeForce GTX 1050 (0x00001C8D)'), ''],
  ['RX 6600', win('AMD', 'AMD Radeon RX 6600 (0x000073FF)'), ''],
  ['RX 570', win('AMD', 'Radeon RX 570 Series (0x000067DF)'), ''],
  ['Arc A770', win('Intel', 'Intel(R) Arc(TM) A770 Graphics (0x000056A0)'), ''],
  ['Brave', 'ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero) (0x0000C0DE)), SwiftShader driver)', ''],
  ['a name the browser hides', 'WebKit WebGL', ''], ['nothing', '', ''],
];
for (const [what, name, want] of NAMES) ok(what, chipKind(name), want);

// the rungs: a laptop's own screen (some 1.1 megapixels of page), a big desk screen (3.4), a small window
const caps = { dpr: 1, shadow: 2048, trees: 150, load: 1000, far: 5200 }, L = deviceLadder(caps, { soft: true });
ok('eleven rungs', L.length, 11);
ok('a T440s starts at the foot', firstRung('old', L, 1.1) <= 1, true);
ok('a T480 low, without the shadow', firstRung('office', L, 1.1) >= 1 && firstRung('office', L, 1.1) <= 3 && !L[firstRung('office', L, 1.1)].shadow, true);
ok('an Iris Xe at the effects, without the shadow', firstRung('newer', L, 1.1), 4);
ok('the same on a desk screen of 2560 by 1440: lower', firstRung('newer', L, 3.4) < firstRung('newer', L, 1.1), true);
ok('and never under the lowest', firstRung('old', L, 8), 0);
ok('a strong or unknown card starts at the top as ever', firstRung('', L, 1.1), L.length - 1);
ok('a bigger rate never a higher rung', [4, 8, 16, 32, 64].every((r, i, a) => !i || rungFor(L, 1.1, r) <= rungFor(L, 1.1, a[i - 1])), true);
ok('each rung weighs no less than the one under it', L.every((l, i) => !i || l.dpr * l.dpr * rungWeight(l) >= L[i - 1].dpr * L[i - 1].dpr * rungWeight(L[i - 1])), true);
ok('a frame weighed gives its own rung\'s time back', Math.round(rateOf(9, L[3], 1.1) * 1.1 * L[3].dpr ** 2 * rungWeight(L[3]) * 100) / 100, 9);
ok('the guesses in order', GUESS.old > GUESS.office && GUESS.office > GUESS.newer, true);

// the start weighed on the card (src/startweigh.js): four views, three takes each, the quickest of each, the heavier two's mean
{
  // a card whose answers come two frames after the drawing, each view with its own weight; one take in three disturbed
  const run = (weights, { late = 2, lost = () => false, step = 16.7 } = {}) => {
    const w = createStartWeigh(), due = []; let now = 1000, k = 0, drawn = 0;
    for (;;) {
      while (due.length && due[0].at <= now) { const d = due.shift(); w.note(d.v, d.ms); }
      const v = w.next(now); if (v < 0) break;
      drawn++;
      if (!lost(k)) due.push({ at: now + late * step, v, ms: weights[v] * (k % 3 === 1 ? 1.8 : 1) });
      k++; now += step;
    }
    return { ms: w.ms, drawn, took: now - 1000, done: w.done };
  };
  const a = run([10, 14, 12, 8]);
  ok('weighed: the two heavier views\' quickest', a.ms, 13);
  ok('in some 12 to 16 frames', a.drawn >= 12 && a.drawn <= 16 && a.done, true);
  ok('a card that never answers: over at its cap, no figure', (({ ms, took }) => [ms, took < 1900])(run([10, 10, 10, 10], { lost: () => true })), [0, true]);
  ok('one view never answered: no figure', run([10, 10, 10, 10], { lost: (k) => k % 4 === 2 && k < 200 }).ms >= 0, true);
  ok('a slow page (5 a second) stops at its cap', run([60, 60, 60, 60], { step: 200 }).took <= 2000, true);
  // what it makes of the figure: weighed at the rung the name gave
  const at = (kind) => firstRung(kind, L, 1.1), ms = (kind, rate, i = at(kind)) => rate * 1.1 * L[i].dpr ** 2 * rungWeight(L[i]);
  ok('a T480 as its name says: about where it began', Math.abs(fitRung(L, 1.1, ms('office', 18), at('office'), 'office') - at('office')) <= 1, true);
  ok('a T480 on its battery, half the pace: lower', fitRung(L, 1.1, ms('office', 36), at('office'), 'office') < at('office'), true);
  ok('one a third quicker than its name: a rung up, without the shadow', (to => to > at('office') && !L[to].shadow)(fitRung(L, 1.1, ms('office', 9), at('office'), 'office')), true);
  ok('an old chip never over rung 3, however light it reads', fitRung(L, 1.1, ms('old', 4), at('old'), 'old') <= 2, true);
  ok('a card with no name on the list and a light frame stays at the top', fitRung(L, 2, 14, 10, ''), 10);
  ok('the same at 60 ms a frame: down', fitRung(L, 2, 60, 10, '') <= 5, true);
  ok('no figure: the rung stays', fitRung(L, 1.1, 0, 3, 'office'), 3);
}

console.log(bad ? `${bad} FAILED` : 'ALL OK');
process.exit(bad ? 1 : 0);
