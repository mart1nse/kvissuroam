// A phone's start asks for its graphics programs a few at a time (calmStart in src/warm.js, `calmFrame` in src/main.js; 25 Dec 2026, Martin's
// Android phone opening Riga: "The browser has turned 3D graphics off for this page"): behind the loading bar no frame asks for more than MOST,
// no big one is made inside a drawing, and the page ends with the kinds of program the old way (?calmstart=0) makes. Nothing is drawn, only asked for.
// And none of them hands more than HANDED values from its corners to its pixels (tools/varyings.mjs): a phone's card may have room for 15, not one more, and
// a program that has more is simply not made there. (26 Dec 2026: 12 in Estonia's cities, 14 in Finland's and Riga, their houses; the far trees had 17.)
// Nor is one made for a shape without normals, which three.js shades flat by a program of its own: the far ground's tiles, empty until they are first
// seen, had every start in every city build the ground's program twice, and a map square's trees let go while they waited for their turn (a jump in a
// phone's first seconds) asked for one that does not even compile (26 Dec 2026).
//   node tools/calm-start-test.mjs [q=riga=1&city=riga]      (dev server on 5198 or PORT; half a minute)
import { createRequire } from 'node:module';
import { handed } from './varyings.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const q = (process.argv.slice(2).find((a) => a.startsWith('q=')) || 'q=riga=1&city=riga').slice(2), PORT = process.env.PORT || 5198;
const MOST = 8, HANDED = 14, BIG = 40000;                        // (two of the start's own, an object of several materials, and in the same frame the two shadow programs, the hidden-things check's and a
                                                    // small one: 6 seen in Pärnu; a big one: characters of source, the game's surfaces)
const b = await chromium.launch();
async function start(extra) {
  const c = await b.newContext({ viewport: { width: 904, height: 407 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: 'Mozilla/5.0 (Linux; Android 15; Phone) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Mobile Safari/537.36' });
  await c.addInitScript(() => {
    const links = window.__links = [], P = WebGL2RenderingContext.prototype, text = new WeakMap(), whole = new WeakMap(), both = new WeakMap();
    let frame = 0;
    const tick = () => { frame++; requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
    for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) P[k] = () => {};
    const { shaderSource, attachShader, linkProgram } = P;
    P.shaderSource = function (s, t) { text.set(s, t); return shaderSource.call(this, s, t); };
    P.attachShader = function (p, s) { whole.set(p, (whole.get(p) || '') + text.get(s)); both.set(p, [...(both.get(p) || []), text.get(s)]); return attachShader.call(this, p, s); };
    P.linkProgram = function (p) {
      const t = whole.get(p), st = new Error().stack;
      // (known by its text without the material's name in it: three.js makes one program for all that need the same, named after whichever asked first)
      const plain = t.replace(/#define SHADER_NAME .*/g, '');
      let h = 0; for (let i = 0; i < plain.length; i++) h = (h * 31 + plain.charCodeAt(i)) | 0;
      links.push({ frame, h, size: t.length, drawn: /renderBufferDirect/.test(st), bar: parseInt(document.getElementById('loadbar')?.style.width) || 0, name: (/#define SHADER_NAME (\S+)/.exec(t) || [])[1] || '', texts: /calmstart=0/.test(location.search) ? null : both.get(p) });
      return linkProgram.call(this, p);
    };
    localStorage.setItem('kvissuroam.gfx', 'high');
  });
  const p = await c.newPage(), errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(`http://localhost:${PORT}/?${q}&warmgate=1${extra}`);
  await p.waitForFunction(() => window.__settled, null, { timeout: 90000 });
  await p.evaluate(() => __game.startDriving());
  await p.waitForFunction(() => __game.mode === 'drive', null, { timeout: 45000 });
  await p.waitForTimeout(3000);
  const r = await p.evaluate(() => ({ links: __links, ms: window.__settled }));
  // (two things on such a list, each of a kind of its own, the second let go once the first has its program: how many are made)
  if (!extra) r.made = await p.evaluate(async () => {
    let like = null;
    __game.scene.traverse((o) => { if (!like && o.isMesh && !o.isInstancedMesh && o.geometry.attributes.normal?.array?.length && o.geometry.attributes.position?.array?.length && o.material.isMeshLambertMaterial) like = o; });
    const two = [1, 2].map((n) => { const m = new like.material.constructor(); m.defines = { LET_GO: n }; return new like.constructor(like.geometry.clone(), m); });
    const calm = __game.warmer.calm(() => two, { each: 1 });
    for (let i = 0; i < 600 && !calm.step(); i++) {
      if (calm.made === 1) for (const k in two[1].geometry.attributes) two[1].geometry.deleteAttribute(k);
      await new Promise(requestAnimationFrame);
    }
    return calm.made;
  });
  await c.close();
  return { ...r, errs };
}
const [now, was] = await Promise.all([start(''), start('&calmstart=0')]);
await b.close();
let bad = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad++; };
const row = (r) => { const n = new Map(); for (const l of r.links) if (l.bar >= 88) n.set(l.frame, [...(n.get(l.frame) || []), l]); return [...n.values()].sort((x, y) => y.length - x.length)[0]; };
const big = now.links.filter((l) => l.drawn && l.bar >= 88 && l.size > BIG);
const kinds = (r) => new Set(r.links.filter((l) => l.size > BIG).map((l) => l.h)), a = kinds(now), o = kinds(was), missing = [...o].filter((h) => !a.has(h));
console.log(`${q}: ${now.links.length} programs (${was.links.length} the old way), settled after ${now.ms} ms (${was.ms})`);
check(!now.errs.length, `no error on the page ${now.errs.join(' | ')}`);
const most = row(now);
check(most.length <= MOST, `at most ${most.length} programs asked for in one frame behind the bar (${MOST} allowed; ${row(was).length} the old way): ${most.map((l) => `${l.name || '?'} ${Math.round(l.size / 1000)}k${l.drawn ? ' drawn' : ''}`).join(', ')}`);
check(!big.length, `no big program made inside a drawing ${big.map((l) => l.name).join(', ')}`);
check(missing.length <= 2, `the same kinds as the old way: ${a.size} and ${o.size}, ${missing.length} not made ahead`);
const flat = now.links.filter((l) => l.name !== 'kind' && l.texts.some((t) => /#define FLAT_SHADED/.test(t)));      // ('kind': a probe that is meant to be, src/warmkinds.js)
check(!flat.length, `none for a shape without normals ${flat.map((l) => `${l.name || '?'} ${Math.round(l.size / 1000)} KB`).join(', ')}`);
check(now.made === 1, `a thing let go while it waits for its turn gets no program (${now.made} made for the two, 1 to be)`);
const told = now.links.map((l) => { const [v, f] = /gl_Position/.test(l.texts[0]) ? l.texts : [l.texts[1], l.texts[0]]; return { name: l.name || '?', names: handed(v, f) }; }).sort((x, y) => y.names.length - x.names.length);
check(told[0].names.length <= HANDED, `at most ${told[0].names.length} values handed from a program's corners to its pixels (${HANDED} allowed): ${told[0].name}, ${told[0].names.join(' ')}`);
process.exit(bad ? 1 : 0);
