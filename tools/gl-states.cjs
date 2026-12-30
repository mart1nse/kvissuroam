// What a graphics card's driver still has to make at a thing's FIRST DRAWING, though its shader program is ready: counted
// from the WebGL calls alone, so it can be told on any machine (an init script for a page: see tools/drawn-lap.cjs).
//
// Why (27 Dec 2026): players' computers on Windows stood still for 1 to 3 s with "graphics card: nothing new" (/stats,
// "What each long freeze was"): no program, picture or model was new. Chrome draws through ANGLE, and there:
// - Windows (Direct3D 11): a program is made for shapes whose numbers are floats or normalised. A shape that hands over whole
//   numbers as they are (vertexAttribPointer with BYTE, SHORT ... and normalized false) to an `attribute float/vec` needs the
//   vertex program made ONCE MORE, at that drawing, while everybody waits (ANGLE: `getSignature` and
//   `getVertexExecutableForCachedInputLayout` in ProgramExecutableD3D.cpp; the formats marked VERTEX_CONVERT_GPU in
//   formatutils11.cpp). So does a framebuffer with other colour pictures than the first (`updateCachedOutputLayout`).
// - a Mac (Metal): the driver makes a "pipeline" for each program with each layout of its shape's lists (kind, step),
//   each kind of picture drawn into, each way of blending and each colour mask (`RenderPipelineDesc` in mtl_state_cache.h).
// `__gls.vs` are the vertex programs made again on Windows, `__gls.pipes` the pipelines, each with the frame it was first met.
module.exports = () => {
  const GL = WebGL2RenderingContext.prototype, S = window.__gls = { vs: new Map(), fs: new Map(), pipes: new Map(), n: () => window.__n || 0, on: true };
  const wrap = (name, fn) => { const o = GL[name]; GL[name] = function (...a) { const r = o.apply(this, a); fn(this, a, r); return r; }; };
  let vao = { at: [] }, none = vao, prog = null, fb = null, ids = 0;
  const vaos = new WeakMap(), progs = new WeakMap(), fbs = new WeakMap(), texs = new WeakMap(), rbs = new WeakMap(); let tex2d = null, rb = null, act = 0; const bound = [];
  const at = (i) => (vao.at[i] ||= { on: false, sig: 'f', fmt: 'f', div: 0 });
  wrap('bindVertexArray', (gl, [v]) => { if (!v) vao = none; else { vao = vaos.get(v); if (!vao) vaos.set(v, vao = { at: [] }); } });
  wrap('enableVertexAttribArray', (gl, [i]) => { at(i).on = true; vao.key = null; });
  wrap('disableVertexAttribArray', (gl, [i]) => { at(i).on = false; vao.key = null; });
  wrap('vertexAttribDivisor', (gl, [i, d]) => { at(i).div = d; vao.key = null; });
  // (where in its buffer a list begins is no part of it: ANGLE hands Metal every list at offset 0 of its own binding, and only the step counts, `setupDraw` in
  // VertexArrayMtl.mm. Until 30 Dec 2026 the start was counted, and each piece on a shared list, src/world/shelf.js, read as a new kind)
  const wide = (type, size) => size * ({ 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5131: 2 }[type] || 4);
  wrap('vertexAttribPointer', (gl, [i, size, type, norm, stride, off]) => { const a = at(i); a.sig = type === 5126 || type === 5131 || norm ? 'f' : (type === 5121 || type === 5123 || type === 5125 ? 'u' : 'i'); a.fmt = `${type}x${size}${norm ? 'n' : ''}`; a.lay = stride || wide(type, size); vao.key = null; });
  wrap('vertexAttribIPointer', (gl, [i, size, type, stride, off]) => { const a = at(i); a.sig = 'f'; a.fmt = `${type}x${size}I`; a.lay = stride || wide(type, size); vao.key = null; });
  wrap('useProgram', (gl, [p]) => { prog = p; });
  const info = (gl, p) => { let q = progs.get(p); if (!q) { q = { id: ++ids, at: [] }; const n = gl.getProgramParameter(p, 35721); for (let i = 0; i < n; i++) { const a = gl.getActiveAttrib(p, i), l = gl.getAttribLocation(p, a.name); if (l < 0) continue; const m = a.type === 35676 ? 4 : a.type === 35675 ? 3 : 1; for (let k = 0; k < m; k++) q.at.push([l + k, a.name]); } progs.set(p, q); } return q; };
  // the pictures drawn into
  wrap('activeTexture', (gl, [t]) => { act = t; });
  wrap('bindTexture', (gl, [t, x]) => { bound[act] = x; });
  wrap('bindRenderbuffer', (gl, [, x]) => { rb = x; });
  const fmtT = (gl, a, k) => { const x = bound[act]; if (x) texs.set(x, `${a[k]}`); };
  wrap('texStorage2D', (gl, a) => fmtT(gl, a, 2)); wrap('texStorage3D', (gl, a) => fmtT(gl, a, 2)); wrap('texImage2D', (gl, a) => fmtT(gl, a, 2));
  wrap('renderbufferStorageMultisample', (gl, a) => { if (rb) rbs.set(rb, `${a[2]}s${a[1]}`); }); wrap('renderbufferStorage', (gl, a) => { if (rb) rbs.set(rb, `${a[1]}`); });
  const F = () => { if (!fb) return null; let f = fbs.get(fb); if (!f) fbs.set(fb, f = { c: {}, d: '', bufs: [36064] }); return f; };
  wrap('bindFramebuffer', (gl, [t, f]) => { if (t !== 36008) fb = f; });
  wrap('framebufferTexture2D', (gl, [t, a, , x]) => { if (t === 36008) return; const f = F(); if (!f) return; const k = x ? texs.get(x) || '?' : ''; if (a >= 36064 && a < 36080) f.c[a] = k; else f.d = k; f.key = null; });
  wrap('framebufferTextureLayer', (gl, [t, a, x]) => { const f = F(); if (!f) return; const k = x ? texs.get(x) || '?' : ''; if (a >= 36064 && a < 36080) f.c[a] = k; else f.d = k; f.key = null; });
  wrap('framebufferRenderbuffer', (gl, [t, a, , x]) => { const f = F(); if (!f) return; const k = x ? rbs.get(x) || '?' : ''; if (a >= 36064 && a < 36080) f.c[a] = k; else f.d = k; f.key = null; });
  wrap('drawBuffers', (gl, [l]) => { const f = F(); if (f) { f.bufs = [...l]; f.key = null; } });
  // blending, masks
  const st = { blend: false, func: '1,0,1,0', eq: '32774,32774', mask: '1111', a2c: false };
  const flag = (gl, [c], v) => { if (c === 3042) st.blend = v; else if (c === 32926) st.a2c = v; };
  wrap('enable', (gl, a) => flag(gl, a, true)); wrap('disable', (gl, a) => flag(gl, a, false));
  wrap('blendFunc', (gl, [s, d]) => { st.func = `${s},${d},${s},${d}`; }); wrap('blendFuncSeparate', (gl, a) => { st.func = a.join(); });
  wrap('blendEquation', (gl, [e]) => { st.eq = `${e},${e}`; }); wrap('blendEquationSeparate', (gl, a) => { st.eq = a.join(); });
  wrap('colorMask', (gl, a) => { st.mask = a.map((x) => +x).join(''); });
  const drawn = (gl, mode, count) => {
    if (!S.on || !prog || !count) return;
    const q = info(gl, prog), keyOf = (vao.key ||= { v: new Map(), l: new Map() });
    let v = keyOf.v.get(q.id), l = keyOf.l.get(q.id);
    if (v === undefined) {
      v = ''; l = '';
      for (const [i, name] of q.at) { const a = vao.at[i], on = a && a.on; if (on && a.sig !== 'f') v += `${name}:${a.fmt} `; l += on ? `${i}=${a.fmt}@${a.lay}/${a.div};` : `${i}=-;`; }
      keyOf.v.set(q.id, v); keyOf.l.set(q.id, l);
    }
    const f = F(); if (f && !f.key) f.key = f.bufs.map((b) => (b ? f.c[b] || '-' : '0')).join('+') + '|' + f.d;
    const what = window.__lastObj || '';
    if (v) { const k = `${q.id} ${v}`; if (!S.vs.has(k)) S.vs.set(k, [S.n(), window.__rec || false, what, v]); }
    // (a framebuffer whose colour pictures are not just the first)
    if (f && f.bufs.length > 1) { const k = `${q.id} ${f.bufs.map((b) => +!!b)}`; if (!S.fs.has(k)) S.fs.set(k, [S.n(), window.__rec || false, what, f.bufs.map((b) => +!!b).join('')]); }
    const top = mode >= 4 ? 't' : mode ? 'l' : 'p';
    const pk = `${q.id}#${l}#${f ? f.key : 'screen'}#${st.blend ? st.func + st.eq : 'solid'}#${st.mask}#${top}${st.a2c ? 'a' : ''}`;
    if (!S.pipes.has(pk)) S.pipes.set(pk, [S.n(), window.__rec || false, what, q.id, l, f ? f.key : 'screen', st.blend ? st.func + st.eq : 'solid', st.mask]);
  };
  wrap('drawElements', (gl, [m, c]) => drawn(gl, m, c)); wrap('drawArrays', (gl, [m, , c]) => drawn(gl, m, c));
  wrap('drawElementsInstanced', (gl, [m, c, , , n]) => drawn(gl, m, c * n)); wrap('drawArraysInstanced', (gl, [m, , c, n]) => drawn(gl, m, c * n)); wrap('drawRangeElements', (gl, [m, , , c]) => drawn(gl, m, c));
};
