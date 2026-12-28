// What the city map garage is drawn and moved with (src/garagemap/index.js): a small camera over a flat map on a plain 2D
// canvas, the hand that drags and zooms it, a track as a ribbon in the air, and a row that is scrolled by finger, mouse or wheel.
import { HOOK, T } from './data.js';
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const CALM = matchMedia('(prefers-reduced-motion: reduce)');
export const ease = (t) => (t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2), mix = (a, b, t) => a + (b - a) * t, clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// ---- drawing in three dimensions on a plain canvas (the map and the hologram): x east, y south, z up
export function view(o) {
  const cp = Math.cos(o.pitch), sp = Math.sin(o.pitch), cy = Math.cos(o.yaw || 0), sy = Math.sin(o.yaw || 0);
  const v = (x, y, z) => { const a = x - o.x, b = y - o.y, X = a * cy - b * sy, Y = a * sy + b * cy; return [X, -Y * sp + z * cp, o.d - Y * cp - z * sp]; };
  const s = (q) => [o.cx + o.f * q[0] / q[2], o.cy - o.f * q[1] / q[2], q[2]];
  return { v, s, p: (x, y, z = 0) => s(v(x, y, z)), near: o.d * .12 };
}
// the way back: which spot of the ground (at height z) lies under a place on the screen; over the horizon it stays just under it
export function groundAt(o, sx, sy, z = 5) {
  const cp = Math.cos(o.pitch), sp = Math.sin(o.pitch), cy = Math.cos(o.yaw || 0), sy1 = Math.sin(o.yaw || 0), u = (sx - o.cx) / o.f, w = (o.cy - sy) / o.f;
  const Y = (w * (o.d - z * sp) - z * cp) / Math.min(w * cp - sp, -.14), X = u * Math.max(o.d * .2, o.d - Y * cp - z * sp);
  return [o.x + X * cy + Y * sy1, o.y - X * sy1 + Y * cy];
}
// a map under the hand: drag moves it, wheel, two fingers, a double click and the buttons zoom, what lies under the hand stays under it.
// m.on(): may it be moved now, m.eye(): the camera with the picture's middle and focus, m.put(x, y, d): move it (it keeps itself on the map), m.grab(): somebody took hold
export function mapHands(el, m) {
  const pts = new Map(); let start = null, moved = false, ate = 0, vx = 0, vy = 0, last = 0, want = null;
  const at = (e) => { const r = el.getBoundingClientRect(); return [(e.clientX - r.left), (e.clientY - r.top)]; };
  const shift = (a, b) => { const o = m.eye(), p = groundAt(o, ...a), q = groundAt(o, ...b); m.put(o.x + p[0] - q[0], o.y + p[1] - q[1], o.d); };
  const zoom = (d, s) => { const o = m.eye(), p = groundAt(o, ...s); m.put(o.x, o.y, d); const n = m.eye(), q = groundAt(n, ...s); m.put(n.x + p[0] - q[0], n.y + p[1] - q[1], n.d); };
  const by = (k, s) => { if (!m.on()) return; const o = m.eye(); m.grab(); vx = vy = 0; want = { d: clamp((want ? want.d : o.d) * k, m.min, m.max), s: s || [o.cx, o.cy] }; };
  const done = () => { el.classList.remove('held'); };
  el.addEventListener('pointerdown', (e) => {
    if (!m.on() || e.button > 0) return; if (!pts.size) { start = at(e); moved = false; last = e.timeStamp; } vx = vy = 0; pts.set(e.pointerId, at(e));
    if (pts.size === 2) { moved = true; want = null; m.grab(); for (const id of pts.keys()) try { el.setPointerCapture(id); } catch { /* gone already */ } }
  });
  el.addEventListener('pointermove', (e) => {
    const a = pts.get(e.pointerId); if (!a) return; const b = at(e);
    if (pts.size === 1) {
      if (!moved) { if (Math.hypot(b[0] - start[0], b[1] - start[1]) < 6) return; moved = true; want = null; m.grab(); el.classList.add('held'); try { el.setPointerCapture(e.pointerId); } catch { /* gone already */ } }
      const dt = Math.max(1, e.timeStamp - last) / 1000; last = e.timeStamp; vx = mix(vx, (b[0] - a[0]) / dt, .35); vy = mix(vy, (b[1] - a[1]) / dt, .35); shift(a, b); pts.set(e.pointerId, b);
    } else if (pts.size === 2) {
      const c = [...pts].find(([id]) => id !== e.pointerId)[1], d0 = Math.hypot(a[0] - c[0], a[1] - c[1]), d1 = Math.hypot(b[0] - c[0], b[1] - c[1]), m0 = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2], m1 = [(b[0] + c[0]) / 2, (b[1] + c[1]) / 2];
      pts.set(e.pointerId, b); shift(m0, m1); if (d0 > 8 && d1 > 8) zoom(clamp(m.eye().d * d0 / d1, m.min, m.max), m1);
    }
  });
  const up = (e) => { if (!pts.delete(e.pointerId)) return; if (pts.size) { vx = vy = 0; last = e.timeStamp; return; } if (moved) { ate = performance.now(); if (e.timeStamp - last > 90 || CALM.matches) vx = vy = 0; } done(); };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  el.addEventListener('click', (e) => { if (performance.now() - ate < 250) { e.stopPropagation(); e.preventDefault(); } }, true);
  el.addEventListener('dblclick', (e) => { if (e.target.closest('button')) return; by(.5, at(e)); });
  el.addEventListener('wheel', (e) => { if (!m.on()) return; e.preventDefault(); const n = e.deltaY * (e.deltaMode === 1 ? 24 : e.deltaMode === 2 ? 300 : 1) * (e.ctrlKey ? 6 : 1); by(Math.exp(clamp(n, -240, 240) * .0021), at(e)); }, { passive: false });
  return {
    by, push(x, y) { if (!m.on()) return; m.grab(); want = null; vx = clamp(vx + x * 420, -900, 900); vy = clamp(vy + y * 420, -900, 900); },
    stop() { vx = vy = 0; want = null; }, get held() { return pts.size > 0 && moved; },
    frame(dt) {
      if (want) { const o = m.eye(), k = CALM.matches ? 1 : 1 - Math.exp(-dt * 11); zoom(o.d * (want.d / o.d) ** k, want.s); if (Math.abs(want.d / m.eye().d - 1) < .004) want = null; }
      else if (!pts.size && Math.hypot(vx, vy) > 6) { const o = m.eye(), c = [o.cx, o.cy]; shift(c, [c[0] + vx * dt, c[1] + vy * dt]); const f = Math.exp(-dt * 4.2); vx *= f; vy *= f; }
    } };
}
// a ring of corners, what lies behind the camera cut off
export function ring(ctx, V, pts, z, close = true) {
  const n = pts.length, N = V.near; let on = false;
  for (let i = 0; i < n + (close ? 1 : 0); i++) {
    const a = V.v(pts[i % n][0], pts[i % n][1], z), b = V.v(pts[(i + n - 1) % n][0], pts[(i + n - 1) % n][1], z), ia = a[2] > N, ib = b[2] > N;
    if (i && ia !== ib) { const f = (N - b[2]) / (a[2] - b[2]), c = V.s([b[0] + (a[0] - b[0]) * f, b[1] + (a[1] - b[1]) * f, N]); on ? ctx.lineTo(c[0], c[1]) : ctx.moveTo(c[0], c[1]); on = true; }
    if (ia) { const c = V.s(a); on ? ctx.lineTo(c[0], c[1]) : ctx.moveTo(c[0], c[1]); on = true; }
  }
}
// a track standing in the air with its real hills (drawn 5 to 10 times too high), a light going round it
export function ribbon(ctx, V, id, { x = 0, y = 0, r = 1, z = 0, grow = 1, c, lit = 1, at = 0, px = 1 }) {
  const t = T[id]; t.half ||= Math.max(...t.pts.map((p) => Math.max(Math.abs(p[0]), Math.abs(p[1]))));
  const k = r / t.half, H = (h) => z + r * grow * (.13 + .42 * h / 33), n = t.pts.length, m = t.loop ? n : n - 1, a = [], b = [];
  for (let i = 0; i < n; i++) { const p = t.pts[i], X = x + p[0] * k * grow, Y = y + p[1] * k * grow; a.push(V.p(X, Y, z)); b.push(V.p(X, Y, H(p[2]))); }
  if (a[0][2] < V.near) return null;
  ctx.fillStyle = c; ctx.lineJoin = ctx.lineCap = 'round';
  ctx.globalAlpha = .13 * lit; ctx.beginPath();
  for (let i = 0; i < m; i++) { const j = (i + 1) % n; ctx.moveTo(a[i][0], a[i][1]); ctx.lineTo(b[i][0], b[i][1]); ctx.lineTo(b[j][0], b[j][1]); ctx.lineTo(a[j][0], a[j][1]); }
  ctx.fill('nonzero');
  const line = (q, w, col, al) => { ctx.globalAlpha = al * lit; ctx.strokeStyle = col; ctx.lineWidth = w * px; ctx.beginPath(); q.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); if (t.loop) ctx.closePath(); ctx.stroke(); };
  line(a, 1, c, .35); line(b, 13, c, .12); line(b, 6, c, .3); line(b, 3, c, 1); line(b, 1, '#fff', .9);
  if (lit > .6) {                                          // the light and its tail
    ctx.strokeStyle = '#fff'; const h = ((at % 1) + 1) % 1 * m;
    for (let q = 0; q < 14; q++) { const i = h - q * n / 200; if (!t.loop && i < 0) break; const e = b[((Math.floor(i) % n) + n) % n], f = b[((Math.floor(i) - Math.ceil(n / 200) + n * 2) % n)]; if (!t.loop && Math.floor(i) < 2) break; ctx.globalAlpha = (1 - q / 14) * lit; ctx.lineWidth = (6 - q * .3) * px; ctx.beginPath(); ctx.moveTo(e[0], e[1]); ctx.lineTo(f[0], f[1]); ctx.stroke(); }
  }
  ctx.globalAlpha = 1;
  return b;
}
// (nothing of the garage is drawn while somebody drives: doze(true) as it goes, doze(false) as it comes back)
const LOOPS = new Set();
let asleep = false;
export function doze(on) { asleep = on; if (!on) for (const w of LOOPS) w(); }
// a canvas that fills its box and is drawn while it is on the screen
export function canvasLoop(cv, draw) {
  const ctx = cv.getContext('2d'); let id = 0, last = 0, off = false, w = 0, h = 0, px = 1;
  const fit = () => { w = cv.clientWidth; h = cv.clientHeight; px = Math.min(HOOK.calm ? 1.5 : 2, devicePixelRatio || 1); cv.width = Math.round(w * px); cv.height = Math.round(h * px); };
  const ro = new ResizeObserver(fit); ro.observe(cv);
  const go = (t) => {
    id = 0;
    if (off || asleep) return;
    const dt = Math.min(.05, (t - last) / 1000 || 0);
    last = t;
    if (w && h) { ctx.setTransform(px, 0, 0, px, 0, 0); ctx.clearRect(0, 0, w, h); draw(ctx, w, h, dt, t / 1000); }
    id = requestAnimationFrame(go);
  };
  const wake = () => { if (!id) id = requestAnimationFrame(go); };
  LOOPS.add(wake);
  wake();
  return () => { off = true; LOOPS.delete(wake); cancelAnimationFrame(id); ro.disconnect(); };
}
// a sideways or up and down swipe on an element
export function swipe(el, fn) {
  let s = null;
  el.addEventListener('pointerdown', (e) => { s = [e.clientX, e.clientY]; });
  el.addEventListener('pointerup', (e) => { if (!s) return; const x = e.clientX - s[0], y = e.clientY - s[1]; s = null; if (Math.max(Math.abs(x), Math.abs(y)) > 36) fn(Math.abs(x) > Math.abs(y) ? (x < 0 ? 'r' : 'l') : (y < 0 ? 'd' : 'u'), e); });
  el.addEventListener('pointercancel', () => { s = null; });
}
// ==== A row under the hand: a finger or a mouse takes hold of it and throws it, a wheel turns it. A drag is never a click ====
// (the finger too since 27 Dec 2026, Martin: "I start swiping and it starts moving the cars a bit later": a browser that scrolls by itself lets the finger go
// some 15 px first, and asks the page before that, which is busy drawing. `busy`: held or still rolling, src/main.js draws less behind it meanwhile)
export function handRow(el) {
  let x0 = 0, s0 = 0, held = false, moved = false, ate = 0, v = 0, lx = 0, lt = 0, raf = 0, id = -1, slow = 4.6;
  const ends = () => { const m = el.scrollWidth - el.clientWidth; el.classList.toggle('a', el.scrollLeft < 3); el.classList.toggle('z', el.scrollLeft > m - 3); };
  const halt = () => { cancelAnimationFrame(raf); raf = 0; };
  const glide = () => { halt(); let t0 = performance.now(), x = el.scrollLeft; const go = (t) => { const dt = clamp((t - t0) / 1000, 0, .05); t0 = t; x += v * dt; v *= Math.exp(-dt * slow); el.scrollLeft = x; if (Math.abs(v) > 12 && Math.abs(el.scrollLeft - x) < 2) raf = requestAnimationFrame(go); else raf = 0; }; raf = requestAnimationFrame(go); };
  // go to a place softly
  const to = (x, quick) => {
    halt(); x = clamp(x, 0, el.scrollWidth - el.clientWidth); const a = el.scrollLeft, t0 = performance.now(), n = clamp(Math.abs(x - a) * .7, 180, 520); if (quick || CALM.matches || Math.abs(x - a) < 2) { el.scrollLeft = x; ends(); return; }
    const go = (t) => { const k = clamp((t - t0) / n, 0, 1); el.scrollLeft = a + (x - a) * (1 - (1 - k) ** 3); raf = k < 1 ? requestAnimationFrame(go) : 0; }; raf = requestAnimationFrame(go);
  };
  el.addEventListener('scroll', ends, { passive: true });
  el.addEventListener('pointerdown', (e) => { if (held && moved) return; halt(); if (e.button) return; id = e.pointerId; slow = e.pointerType === 'mouse' ? 4.6 : 2.6; held = true; moved = false; x0 = lx = e.clientX; s0 = el.scrollLeft; lt = e.timeStamp; v = 0; });
  el.addEventListener('pointermove', (e) => {
    if (!held || e.pointerId !== id) return; if (!(e.buttons & 1)) { held = false; el.classList.remove('held'); return; }
    if (!moved) { if (Math.abs(e.clientX - x0) < (slow < 4 ? 7 : 5)) return; moved = true; el.classList.add('held'); try { el.setPointerCapture(e.pointerId); } catch { /* gone already */ } }
    const dt = Math.max(1, e.timeStamp - lt) / 1000; v = mix(v, (lx - e.clientX) / dt, .4); lx = e.clientX; lt = e.timeStamp; el.scrollLeft = s0 - (e.clientX - x0);
  });
  const up = (e) => { if (!held || e.pointerId !== id) return; held = false; el.classList.remove('held'); if (!moved) return; ate = performance.now(); if (e.timeStamp - lt < 90 && !CALM.matches) glide(); };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  el.addEventListener('click', (e) => { if (performance.now() - ate < 250) { e.stopPropagation(); e.preventDefault(); } }, true);
  el.addEventListener('wheel', (e) => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { halt(); return; } if (e.ctrlKey) return; e.preventDefault(); slow = 4.6; const n = e.deltaY * (e.deltaMode === 1 ? 24 : e.deltaMode === 2 ? 300 : 1); v = clamp((raf ? v : 0) + n * 4.6, -3600, 3600); if (CALM.matches) { el.scrollLeft += n; return; } glide(); }, { passive: false });
  const ro = new ResizeObserver(ends); ro.observe(el);
  // whole in the row, with something of its neighbour still showing
  const see = (t, quick) => { if (!t.offsetWidth) { ends(); return; } const a = t.offsetLeft, b = a + t.offsetWidth, w = el.clientWidth, m = t.offsetWidth * .45, x = el.scrollLeft; if (a - m < x) to(a - m, quick); else if (b + m > x + w) to(b + m - w, quick); else ends(); };
  return { see, get busy() { return (held && moved) || raf !== 0; }, off() { halt(); ro.disconnect(); } };
}
