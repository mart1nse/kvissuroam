// Numbers on their way to the graphics card without throwaway objects (27 Dec 2026). three.js has one function for every matrix it sends and one for every vector, whatever
// kind of thing holds the figures, and the browser reads what comes in many kinds a number at a time, each a small object of its own; each figure handed to the card's call
// is one more. On a drive through Helsinki's centre that was a quarter of all the short-lived memory (65 of 282 KB a frame; every city the same way), and clearing such memory
// away is the longest stop left in a drive. So a program's matrices, vectors and colours go by functions of their own here, which read one kind each, keep what was
// last sent in plain figures and hand the card a list. One frame in 120 looks at the programs it draws with, nothing in between. A new list is full of 0, which is what a
// uniform of a new program is. `?plainuniforms=0` without.
const F3 = new Float32Array(3), F4 = new Float32Array(4), F9 = new Float32Array(9), F16 = new Float32Array(16);
const vec3 = (u, gl, v) => { const c = u.cache; if (c[0] === v.x && c[1] === v.y && c[2] === v.z) return; F3[0] = c[0] = v.x; F3[1] = c[1] = v.y; F3[2] = c[2] = v.z; gl.uniform3fv(u.addr, F3); };
const col3 = (u, gl, v) => { const c = u.cache; if (c[0] === v.r && c[1] === v.g && c[2] === v.b) return; F3[0] = c[0] = v.r; F3[1] = c[1] = v.g; F3[2] = c[2] = v.b; gl.uniform3fv(u.addr, F3); };
const vec4 = (u, gl, v) => { const c = u.cache; if (c[0] === v.x && c[1] === v.y && c[2] === v.z && c[3] === v.w) return; F4[0] = c[0] = v.x; F4[1] = c[1] = v.y; F4[2] = c[2] = v.z; F4[3] = c[3] = v.w; gl.uniform4fv(u.addr, F4); };
function send3(gl, v) { if (v.isVector3 === true) vec3(this, gl, v); else if (v.isColor === true) col3(this, gl, v); else this.was(gl, v); }
function send4(gl, v) { if (v.isVector4 === true) vec4(this, gl, v); else this.was(gl, v); }
function sendM3(gl, v) {
  if (v.isMatrix3 !== true) { this.was(gl, v); return; }
  const c = this.cache, e = v.elements;
  let i = 0;
  while (i < 9 && c[i] === e[i]) i++;
  if (i === 9) return;
  for (i = 0; i < 9; i++) F9[i] = c[i] = e[i];
  gl.uniformMatrix3fv(this.addr, false, F9);
}
function sendM4(gl, v) {
  if (v.isMatrix4 !== true) { this.was(gl, v); return; }
  const c = this.cache, e = v.elements;
  let i = 0;
  while (i < 16 && c[i] === e[i]) i++;
  if (i === 16) return;
  for (i = 0; i < 16; i++) F16[i] = c[i] = e[i];
  gl.uniformMatrix4fv(this.addr, false, F16);
}
// And the lists (the sun's shadow matrix is one, a list of one matrix; the haze's figures, the sky light's nine colours): three.js sends those with every drawing and never asks
// whether they are what the program has. On a drive through Tartu's centre 117 such matrices a frame, 114 of them the ones sent before. Now the last one is kept here too.
// (a function for each kind of thing in a list, as above: one that read them all made 22 KB of small objects a frame by itself)
const LISTS = { 0x1406: [1, 'uniform1fv'], 0x8b50: [2, 'uniform2fv'], 0x8b51: [3, 'uniform3fv'], 0x8b52: [4, 'uniform4fv'], 0x8b5c: [16, 'uniformMatrix4fv'] };
const same3 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 3) { const q = v[i]; if (k[a] !== q.x || k[a + 1] !== q.y || k[a + 2] !== q.z) return false; } return true; };
const keep3 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 3) { const q = v[i]; k[a] = q.x; k[a + 1] = q.y; k[a + 2] = q.z; } };
const same4 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 4) { const q = v[i]; if (k[a] !== q.x || k[a + 1] !== q.y || k[a + 2] !== q.z || k[a + 3] !== q.w) return false; } return true; };
const keep4 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 4) { const q = v[i]; k[a] = q.x; k[a + 1] = q.y; k[a + 2] = q.z; k[a + 3] = q.w; } };
const same16 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 16) { const e = v[i].elements; for (let j = 0; j < 16; j++) if (k[a + j] !== e[j]) return false; } return true; };
const keep16 = (k, v, n) => { for (let i = 0, a = 0; a < n; i++, a += 16) { const e = v[i].elements; for (let j = 0; j < 16; j++) k[a + j] = e[j]; } };
const sameT = (k, v, n) => { for (let i = 0; i < n; i++) if (k[i] !== v[i]) return false; return true; };
const keepT = (k, v, n) => { for (let i = 0; i < n; i++) k[i] = v[i]; };
const sameN = (k, v, n) => { for (let i = 0; i < n; i++) if (k[i] !== v[i]) return false; return true; };
const keepN = (k, v, n) => { for (let i = 0; i < n; i++) k[i] = v[i]; };
function sendList(gl, v) {
  const k = this.kept, n = k.length, a = v[0];
  let same = sameN, keep = keepN;
  if (v instanceof Float32Array) { same = sameT; keep = keepT; } else if (typeof a !== 'number') {
    if (!a) { this.was(gl, v); return; }
    if (a.isVector3 === true) { same = same3; keep = keep3; } else if (a.isVector4 === true) { same = same4; keep = keep4; } else if (a.isMatrix4 === true) { same = same16; keep = keep16; } else { this.was(gl, v); return; }
  }
  if ((same === sameN || same === sameT ? v.length : v.length * this.each) !== n) { this.was(gl, v); k.fill(NaN); return; }
  if (same(k, v, n)) return;
  keep(k, v, n);
  const to = this.to;
  for (let i = 0; i < n; i++) to[i] = k[i];
  if (this.each === 16) gl.uniformMatrix4fv(this.addr, false, to); else gl[this.call](this.addr, to);
}
const WAYS = { 0x8b51: [3, send3], 0x8b52: [4, send4], 0x8b5b: [9, sendM3], 0x8b5c: [16, sendM4] };       // (vec3, vec4, mat3, mat4)
const ON = typeof location === 'undefined' || !/[?&]plainuniforms=0/.test(location.search);

function mend(u) {
  if (u.seq) { for (const q of u.seq) mend(q); return; }         // (a struct's)
  if (u.size !== undefined && !u.was && LISTS[u.type]) {
    const [each, call] = LISTS[u.type], n = u.size * each;
    u.each = each; u.call = call; u.kept = new Float64Array(n).fill(NaN); u.to = new Float32Array(n);
    u.was = u.setValue; u.setValue = sendList;
    return;
  }
  const way = u.size === undefined && !u.was ? WAYS[u.type] : undefined;
  if (!way) return;
  const to = new Float64Array(way[0]);
  for (let i = 0; i < u.cache.length; i++) { if (typeof u.cache[i] !== 'number') return; to[i] = u.cache[i]; }
  u.cache = to; u.was = u.setValue; u.setValue = way[1];
}

export function createPlainUniforms(renderer) {
  let frame = 0, was = null, inside = false;
  const first = renderer.renderBufferDirect;
  const done = new WeakSet();
  const look = function (camera, scene, geometry, material, object, group) {
    // (a test tool that puts a drawing hook of its own round this one, in the one frame of 120 it is there, goes on calling it for the rest of the page: three.js's own then,
    // and never round and round. 29 Dec 2026: the nightly check's jump to Lauluväljak drew nothing at all, "reading 'call'" of null in every frame)
    if (inside || !was) return first.call(renderer, camera, scene, geometry, material, object, group);
    inside = true;
    try { was.call(renderer, camera, scene, geometry, material, object, group); } finally { inside = false; }
    const list = renderer.properties.get(material).currentProgram?.getUniforms().seq;      // (all of the program's: the object's own matrices too)
    if (!list || done.has(list)) return;
    done.add(list);
    for (const u of list) mend(u);
  };
  return {
    // once a frame, before or after its drawings
    frame() {
      if (!ON) return;
      if (was) { if (renderer.renderBufferDirect === look) renderer.renderBufferDirect = was; was = null; }
      if (++frame % 120 === 0) { was = renderer.renderBufferDirect; renderer.renderBufferDirect = look; }
    },
  };
}
