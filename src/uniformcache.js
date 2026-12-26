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
const WAYS = { 0x8b51: [3, send3], 0x8b52: [4, send4], 0x8b5b: [9, sendM3], 0x8b5c: [16, sendM4] };       // (vec3, vec4, mat3, mat4)
const ON = typeof location === 'undefined' || !/[?&]plainuniforms=0/.test(location.search);

function mend(u) {
  if (u.seq) { for (const q of u.seq) mend(q); return; }         // (a struct's)
  const way = u.size === undefined && !u.was ? WAYS[u.type] : undefined;
  if (!way) return;
  const to = new Float64Array(way[0]);
  for (let i = 0; i < u.cache.length; i++) { if (typeof u.cache[i] !== 'number') return; to[i] = u.cache[i]; }
  u.cache = to; u.was = u.setValue; u.setValue = way[1];
}

export function createPlainUniforms(renderer) {
  let frame = 0, was = null;
  const done = new WeakSet();
  const look = function (camera, scene, geometry, material, object, group) {
    was.call(renderer, camera, scene, geometry, material, object, group);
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
