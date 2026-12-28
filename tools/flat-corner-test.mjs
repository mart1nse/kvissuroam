// Is a `flat` value the same at a triangle's first corner as at its last?
//   node tools/flat-corner-test.mjs [city=tartu,tallinn,...] [touch] [at=x,z;x,z] [q=...] [port=5198]        (dev server; Playwright; a minute a city, all seven without `city=`)
//
// A `flat varying` hands a pixel one corner's value as it is. WebGL takes the triangle's LAST corner; an iPhone's and a Mac's card (Metal) knows the FIRST alone, so the browser there wrote
// every such list of triangles anew before each drawing, in every frame (28 Dec 2026, an iPhone 13's crashes and hitches: the recipe houses and their Blender parts, 12 to 23 drawings a frame
// in Tartu; bugs.webkit.org 246335 and 225842). src/main.js asks for the first corner wherever the browser can give it (WEBGL_provoking_vertex; `?firstcorner=0` the last). This machine
// cannot and goes on taking the last: a value that differs between the two would be wrong on an iPhone and look right here.
//
// So the card is asked for the values themselves: a program that has some is linked to write them down too (transform feedback), each shape it draws is drawn once more as points with nothing
// shown, and the first and last corners of its triangles are held against each other.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const ROUTES = require('./freeze-routes.cjs');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const touch = process.argv.includes('touch'), port = arg('port', '5198');
const ROUTE = { tartu: 'oldtown', tallinn: 'tlncentre', parnu: 'prnold', rapla: 'rpltown', helsinki: 'helcentre', hameenlinna: 'hmltown', riga: 'rigacentre' }, Q = { riga: 'riga=1' };
// May differ: a wall's pools of light, worked out at each corner from its own place (`aPools` in src/world/alongwall.js): a step of 63 now and then, more only where they fade out, 120 m off and further.
const FREE = { 'vLNa.w': 1, 'vSeedA.y': 1 };

const inPage = () => {
  const GL = WebGL2RenderingContext.prototype, { shaderSource, attachShader, linkProgram, useProgram, drawArraysInstanced } = GL;
  const SIZE = { float: 1, vec2: 2, vec3: 3, vec4: 4, int: 1, ivec2: 2, ivec3: 3, ivec4: 4, uint: 1, uvec2: 2, uvec3: 3, uvec4: 4 };
  const text = new WeakMap(), flat = new WeakMap(), ids = new WeakMap(), done = new Set(), S = window.__flat = { on: false, rows: {}, odd: [] };
  let now = null, last = 0;
  const id = (o) => { if (!o) return 0; if (!ids.has(o)) ids.set(o, ++last); return ids.get(o); };
  GL.shaderSource = function (s, t) { text.set(s, t.replace(/\/\/.*|\/\*[\s\S]*?\*\//g, '')); return shaderSource.call(this, s, t); };
  GL.attachShader = function (p, s) {
    if (this.getShaderParameter(s, this.SHADER_TYPE) === this.VERTEX_SHADER) {
      const list = [...text.get(s).matchAll(/\bflat\s+(?:varying|out)\s+(?:(?:high|medium|low)p\s+)?(\w+)\s+([^;]+);/g)].flatMap(([, type, names]) => names.split(',').map((n) => ({ name: n.trim(), size: SIZE[type], whole: /^[iu]/.test(type) })));
      if (list.length) flat.set(p, list);
    }
    return attachShader.call(this, p, s);
  };
  GL.linkProgram = function (p) { const list = flat.get(p); if (list) this.transformFeedbackVaryings(p, list.map((v) => v.name), this.INTERLEAVED_ATTRIBS); return linkProgram.call(this, p); };
  GL.useProgram = function (p) { now = p; return useProgram.call(this, p); };
  // n corners drawn from `from` on: places in the list of triangles bound now (of `type`), or the corners themselves
  const look = (gl, mode, n, type, from) => {
    const list = S.on && n ? flat.get(now) : null;
    if (!list) return;
    const lists = type ? gl.getParameter(gl.ELEMENT_ARRAY_BUFFER_BINDING) : null, name = list.map((v) => v.name).join(' ');
    const key = [id(now), id(gl.getParameter(gl.VERTEX_ARRAY_BINDING)), id(lists), from, n].join();
    if (done.has(key)) return;
    done.add(key);
    if (mode !== gl.TRIANGLES) { S.odd.push(`${name}: drawn as mode ${mode}, not as triangles`); return; }
    const read = gl.getParameter(gl.COPY_READ_BUFFER_BINDING);
    let I = null, low = from, top = from + n - 1;
    if (type) {
      I = new (type === gl.UNSIGNED_INT ? Uint32Array : type === gl.UNSIGNED_SHORT ? Uint16Array : Uint8Array)(n);
      gl.bindBuffer(gl.COPY_READ_BUFFER, lists); gl.getBufferSubData(gl.COPY_READ_BUFFER, from, I);
      low = Infinity; top = 0;
      for (const i of I) { if (i < low) low = i; if (i > top) top = i; }
    }
    while (gl.getError());
    const words = list.reduce((s, v) => s + v.size, 0), corners = top - low + 1, F = new Float32Array(corners * words), W = new Int32Array(F.buffer), out = gl.createBuffer();
    gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, out); gl.bufferData(gl.TRANSFORM_FEEDBACK_BUFFER, F.byteLength, gl.STREAM_READ);
    gl.enable(gl.RASTERIZER_DISCARD); gl.beginTransformFeedback(gl.POINTS); drawArraysInstanced.call(gl, gl.POINTS, low, corners, 1); gl.endTransformFeedback(); gl.disable(gl.RASTERIZER_DISCARD);
    gl.bindBufferBase(gl.TRANSFORM_FEEDBACK_BUFFER, 0, null);
    gl.bindBuffer(gl.COPY_READ_BUFFER, out); gl.getBufferSubData(gl.COPY_READ_BUFFER, 0, F); gl.bindBuffer(gl.COPY_READ_BUFFER, read); gl.deleteBuffer(out);
    const wrong = gl.getError();
    if (wrong) { S.odd.push(`${name}: not read (error ${wrong})`); return; }
    if (!W.some(Boolean)) return;            // (a stand-in with nothing in it, that has a program made ready: src/firstdraw.js)
    const row = S.rows[name] ||= { shapes: 0, triangles: 0, off: {} };
    row.shapes++; row.triangles += Math.floor(n / 3);
    let at = 0;
    for (const v of list) for (let c = 0; c < v.size; c++, at++) {
      const A = v.whole ? W : F, k = v.size > 1 ? `${v.name}.${'xyzw'[c]}` : v.name;
      let off = 0, most = 0;
      for (let t = 0; t + 2 < n; t += 3) {
        const a = A[((I ? I[t] : from + t) - low) * words + at], b = A[((I ? I[t + 2] : from + t + 2) - low) * words + at], d = Math.abs(a - b);
        if (d > (v.whole ? 0 : 1e-5 * Math.max(1, Math.abs(a)))) { off++; if (d > most) most = d; }
      }
      if (off) { const o = row.off[k] ||= [0, 0]; o[0] += off; o[1] = Math.max(o[1], most); }
    }
  };
  const before = (name, f) => { const o = GL[name]; GL[name] = function (...a) { f(this, ...a); return o.apply(this, a); }; };
  before('drawElements', (gl, mode, n, type, from) => look(gl, mode, n, type, from)); before('drawElementsInstanced', (gl, mode, n, type, from) => look(gl, mode, n, type, from));
  before('drawArrays', (gl, mode, from, n) => look(gl, mode, n, 0, from)); before('drawArraysInstanced', (gl, mode, from, n) => look(gl, mode, n, 0, from));
};

const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
for (const city of arg('city', Object.keys(ROUTE).join()).split(',')) {
  const ctx = await b.newContext(touch ? { ...devices['iPhone 13 landscape'] } : { viewport: { width: 960, height: 540 } });
  await ctx.addInitScript(inPage);
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { console.log('PAGE ERROR', e.message); bad++; });
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=${city}&${Q[city] || ''}&gfx=${touch ? 'auto' : 'high'}&${arg('q', '')}`, { timeout: 240000 });
  await p.waitForFunction(() => window.__game?.car && __game.mode === 'drive', null, { timeout: 240000 });
  await p.evaluate(() => { __flat.on = true; });
  const R = ROUTES[ROUTE[city]], spots = arg('at', '') ? arg('at').split(';').map((s) => s.split(',').map(Number)) : [0.05, 0.4, 0.75].map((k) => R[Math.floor(k * R.length)]);
  const look = async (secs) => { await p.waitForTimeout(secs * 1000); for (let i = 0; i < 4; i++) { await p.evaluate(() => { __game.car.yaw += Math.PI / 2; }); await p.waitForTimeout(1200); } };
  await look(7);
  for (const s of spots) {
    await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw: 0 }); }, s);
    await look(9);
    // (and beside a tram or a train of its own, if one is in sight there: it is held where it is meanwhile)
    if (await p.evaluate(() => { const L = __game.railLines?.(), t = L?.info().list[0]; if (!t) return false; L.at = L.info().clock; __game.place({ x: t.x + 9, z: t.z + 9, yaw: 0 }); return true; })) { await look(4); await p.evaluate(() => { __game.railLines().at = null; }); }
  }
  const { rows, odd } = await p.evaluate(() => __flat);
  console.log(`${city}${touch ? ', an iPhone 13' : ''}`);
  for (const o of new Set(odd)) { console.log(`  FAIL ${o}`); bad++; }
  if (!Object.keys(rows).length) { console.log('  FAIL nothing with a flat value was drawn'); bad++; }
  for (const [name, r] of Object.entries(rows)) {
    const wrong = Object.entries(r.off).filter(([k]) => !FREE[k]), free = Object.entries(r.off).filter(([k]) => FREE[k]);
    if (wrong.length) bad++;
    console.log(`  ${wrong.length ? 'FAIL' : 'ok  '} ${name}: ${r.shapes} shapes, ${r.triangles} triangles${wrong.map(([k, [n, d]]) => `; ${k} differs in ${n}, by ${+d.toPrecision(3)} at most`).join('')}${free.map(([k, [n]]) => `; (${k} in ${n}, as it may)`).join('')}`);
  }
  await ctx.close();
}
await b.close();
console.log(bad ? `${bad} wrong: a corner shape's flat value has to be the same at the first and last corner of each triangle (turn the triangle, or hand the same to all three)` : 'all the same by either corner');
process.exit(bad ? 1 : 0);
