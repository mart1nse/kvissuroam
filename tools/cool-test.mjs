// A phone eased before it is warm (src/cool.js, with src/pace.js and src/dynres.js beside it): a phone that heats up with what
// it is asked to do and slows down when it is warm, no page.  node tools/cool-test.mjs
import { createCool } from '../src/cool.js';
import { createPace } from '../src/pace.js';
import { createDynres } from '../src/dynres.js';

let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

// one visit of `mins` of driving. pix, js: ms the card and the page's code take a frame while cool and at full sharpness;
// heats: how much of its power stays in it. Warm (1) it runs at `slow` of its speed
function visit(cool, { hz = 60, base = 1, mins = 15, pix = 8, js = 4, heats = 1, slow = 0.6, tau = 420 } = {}) {
  const p = createPace({ saved: 'auto', store: false }), d = createDynres(), R = 1000 / hz, out = { late: 0, n: 0, lateMin: [], easeAt: 0, fps: 0, sharp: 0 };
  let heat = 0, last = 0, busy = 0, prev = 0;
  for (let t = R; t < mins * 60000; t += R) {
    p.tick(R); prev = t;
    heat -= heat * (R / 1000) / tau;
    if (t < busy - 0.01) continue;
    const every = p.every(base); if (t - last < R * (every - 0.5)) continue;
    const gap = t - last; last = t;
    const s = d.scale, speed = 1 - (1 - slow) * Math.max(0, Math.min(1, (heat - 0.7) / 0.3));
    const a = js / speed * (0.9 + 0.25 * rnd()), b = pix * s * s / speed * (0.9 + 0.25 * rnd());
    busy = t + Math.max(a, b) + 0.25 * Math.min(a, b);
    // (what it does in a second, of all it could: a load of 0.75 kept up warms it to 1)
    heat += heats * (pix * s * s + 0.6 * js) / 1000 / tau * 1.9;
    const steady = t > 15000, longest = R * every;
    d.frame(gap, a, null, longest, steady); p.frame(gap, a, null, steady, base);
    if (cool?.frame(gap, longest, steady, false, d.scale < cool.sharp - 0.07 || p.extra > 0)) { p.ease(cool.ease > 1); d.limit(cool.sharp, 'warm'); if (!out.easeAt) out.easeAt = t / 60000; }
    const m = Math.floor(t / 60000); out.lateMin[m] ||= 0; out.n++; if (gap > longest * 1.45) { out.late++; out.lateMin[m]++; }
    out.fps = 1000 / longest; out.sharp = s;
  }
  out.share = Math.round(1000 * out.late / out.n) / 10; out.heat = heat;
  return out;
}
const say = (v) => `${v.share} % late, eased at ${v.easeAt ? v.easeAt.toFixed(1) + ' min' : 'never'}, ends at ${Math.round(v.fps)} a second, ${Math.round(v.sharp * 100)} % sharp, heat ${v.heat.toFixed(2)}`;
for (const [name, o] of [['a 60 Hz phone that tires', { pix: 10, js: 5, slow: 0.62 }], ['a 120 Hz phone that tires', { hz: 120, base: 2, pix: 10, js: 5, slow: 0.62 }]]) {
  const plain = visit(null, o); console.log(`     ${name}, as before: ${say(plain)}`);
  let kept = 0; const V = [];
  for (let i = 0; i < 4; i++) { const c = createCool({ saved: kept, store: false }); V.push(visit(c, o)); kept = c.known; console.log(`     visit ${i + 1}: ${say(V[i])}, kept ${Math.round(kept)} s`); }
  ok(V[2].easeAt > 0 && (V[0].easeAt === 0 || V[2].easeAt < V[0].easeAt), `${name}: eased sooner once two visits have said so`);
  ok(V.every((v) => v.share <= plain.share), `${name}: no more late frames than before in any visit`);
}
{
  const c = createCool({ saved: 0, store: false }), v = visit(c, { pix: 6, js: 4, heats: 0.6 });
  ok(c.ease === 0 && c.known === 0, `a phone that stays cool is never eased (${say(v)})`);
}
{
  const c = createCool({ saved: 0, store: false }), v = visit(c, { pix: 19, js: 6, heats: 0.3 });
  ok(c.known === 0, `a phone too slow from the start has not tired: the levels and the steady rate answer that (${say(v)})`);
}
{
  const c = createCool({ saved: -400, store: false }), v = visit(c, { pix: 6, js: 4, heats: 0.6 });
  ok(c.ease === 0 && c.known === 0, `one visit's word (a heavy street) is not taken for heat, and the next good one forgets it (${say(v)})`);
}
{
  let kept = 400; for (let i = 0; i < 12 && kept; i++) { const c = createCool({ saved: kept, store: false }); visit(c, { pix: 6, js: 4, heats: 0.5, mins: 40 }); kept = c.known; }
  ok(kept === 0, 'a phone that no longer tires (a cooler day, a lighter game) is let go in time');
}
console.log(fails ? `${fails} FAILED` : 'all ok'); process.exit(fails ? 1 : 0);
