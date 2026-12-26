import { PL, S, arrow, psPic, spotsOf } from './data.js';
import { $, $$, CALM, canvasLoop, clamp, ease, groundAt, mapHands, mix, ring, view } from './kit.js';

// The city map: the city's own streets and water in neon, its places standing over them on posts
const TOWNMAP = {}, TOWNS = {};
// a city's streets and water (public/data/garage/<city>.json, some 100 KB), fetched when its free roam first opens
export const fetchTown = async (c) => { TOWNS[c] ||= await (await fetch(`${import.meta.env.BASE_URL}data/garage/${c}.json`)).json(); };
// which side of the town's own map a far place lies on
const way = (M, p) => { const q = M.at(p), m = M.near.map(M.at), x = q[0] - m.reduce((a, b) => a + b[0], 0) / m.length, y = q[1] - m.reduce((a, b) => a + b[1], 0) / m.length; return Math.abs(x) > Math.abs(y) * .7 ? (x < 0 ? 'l' : 'r') : (y < 0 ? 'u' : 'd'); };
export function townOf(c) {
  if (TOWNMAP[c]) return TOWNMAP[c]; const A = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_', M = Object.fromEntries([...A].map((q, i) => [q, i])), R = TOWNS[c], near = spotsOf(c).map((id) => PL[id]).filter((p) => p.x > R.b[0] && p.x < R.b[2] && p.z > R.b[1] && p.z < R.b[3]);
  const x0 = Math.min(...near.map((p) => p.x)), x1 = Math.max(...near.map((p) => p.x)), y0 = Math.min(...near.map((p) => p.z)), y1 = Math.max(...near.map((p) => p.z)), k = 300 / Math.max(x1 - x0, (y1 - y0) * 1.7, 1100), ox = (x0 + x1) / 2, oy = (y0 + y1) / 2;
  const read = (s) => (s ? s.split(' ') : []).map((l) => { const v = []; let n = 0, b = 0; for (const q of l) { const i = M[q]; n |= (i & 31) << b; if (i & 32) b += 5; else { v.push(n & 1 ? -((n + 1) >> 1) : n >> 1); n = b = 0; } } let x = 0, y = 0; const o = []; for (let i = 0; i < v.length; i += 2) { x += v[i]; y += v[i + 1]; o.push([(x * 5 - ox) * k, (y * 5 - oy) * k]); } return o; });
  const box = (l) => { let a = 1e9, b = 1e9, c2 = -1e9, d = -1e9; for (const [x, y] of l) { a = Math.min(a, x); b = Math.min(b, y); c2 = Math.max(c2, x); d = Math.max(d, y); } l.box = [a, b, c2, d]; return l; };
  // the shores without the straight cuts between the map's squares
  const water = read(R.w), shore = []; for (const l of water) { let o = []; l.concat([l[0]]).forEach((p, i, a) => { const q = a[i - 1]; if (q && (Math.abs(p[0] - q[0]) < 1e-6 || Math.abs(p[1] - q[1]) < 1e-6) && Math.hypot(p[0] - q[0], p[1] - q[1]) > 24 * k) { if (o.length > 1) shore.push(o); o = []; } o.push(p); }); if (o.length > 1) shore.push(o); }
  return (TOWNMAP[c] = { k, shore, near, at: (p) => [(p.x - ox) * k, (p.z - oy) * k], road: read(R.r).map(box), street: read(R.s).map(box), water, b: [(R.b[0] - ox) * k, (R.b[1] - oy) * k, (R.b[2] - ox) * k, (R.b[3] - oy) * k] });
}
export function townMap(host, o) {
  host.innerHTML = '<canvas class="mp"></canvas><canvas class="mp up"></canvas><div class="mpl"></div>'; const [cv, up] = $$('canvas', host), L = $('.mpl', host);
  let c = '', M = null, cam = null, home = null, loose = false, fly = null, eye = null, old = '', from = null, run = 1, pins = [], fresh = 0;
  const sizes = new ResizeObserver((l) => { for (const x of l) { const q = pins.find((n) => n.e === x.target); if (q) { q.w = x.contentRect.width; q.h = x.contentRect.height; } } });
  const pitch = (d) => mix(.74, 1.05, clamp((d - 170) / 420, 0, 1));
  const put = (x, y, d) => { d = clamp(d, 95, 760); cam = { x: clamp(x, M.b[0] * .72, M.b[2] * .72), y: clamp(y, M.b[1] * .72, M.b[3] * .72), d, pitch: pitch(d), yaw: 0 }; };
  const hands = mapHands(host, { min: 95, max: 760, on: () => !!M, eye: () => ({ ...eye, ...cam }), put, grab() { fly = null; loose = true; o.moved?.(true); o.took?.(); } });
  const viewOf = (q, w, h) => { const sw = o.left(), rw = o.right(), full = h - o.top() - o.foot(); return { ...q, yaw: 0, f: full * 1.12, cx: sw + (w - sw - rw) / 2, cy: o.top() + full * .54 }; };
  // where the pictures stand: over their place if there is room, else beside or under it, never on one another, nor on what is round the map
  const room = (w, h) => [o.left() + 6, w - o.right() - 6, o.top() + 4, h - o.foot() - 6];
  const lay = (V, e, w, h) => {
    const [x0, x1, y0, y1] = room(w, h), s = h < 480 ? 12 : 26, done = [], l = pins.map((q) => ({ q, g: V.p(q.at[0], q.at[1], 0), W: q.w, H: q.h })), dots = l.filter((x) => !x.q.far && x.g[2] > V.near);
    l.sort((a, b) => b.q.far - a.q.far || (b.q.id === S.spot) - (a.q.id === S.spot) || b.g[1] - a.g[1]);
    for (const x of l) if (x.q.far) { const { q, W, H } = x, dx = q.at[0] - e.x, dy = q.at[1] - e.y, n = Math.hypot(dx, dy); x.x = clamp(e.cx + (Math.abs(dy) > Math.abs(dx) * 2 ? (dx < 0 ? -.2 : .2) : dx / n) * w, x0 + W / 2, x1 - W / 2); x.y = clamp(e.cy + dy / n * h, y0 + H, y1); done.push(x); }
    // each takes the best of some eighty spots round its place; twice more once the others stand too
    for (let turn = 0; turn < 3; turn++) for (const x of l) {
      const { q, g, W, H } = x; if (q.far) continue; const a = W / 2, bw = W * .42, bh = H * .42; let best = 1e9;
      for (let i = -4; i <= 4; i++) for (let j = -4; j <= 5; j++) {
        const under = j > 2, ox = i * bw, oy = j < 0 ? -s + (j + 1) * bh : under ? H + s * .7 + (j - 3) * bh : (j + .4) * bh, X = g[0] + ox, Y = g[1] + oy; if (j >= 0 && !under && Math.abs(ox) < a + 8) continue; // on its own place
        let c = Math.hypot(ox, oy + s) * .45 - (q.i === i * 20 + j ? 12 : 0) + 14 * (Math.max(0, x0 - X + a) + Math.max(0, X + a - x1) + Math.max(0, y0 - Y + H) + Math.max(0, Y - y1));
        for (const d of done) { if (d === x) continue; const u = Math.min(X + a, d.x + d.W / 2) - Math.max(X - a, d.x - d.W / 2) + 6, v = Math.min(Y, d.y) - Math.max(Y - H, d.y - d.H) + 6; if (u > 0 && v > 0) c += 60 + 12 * Math.min(u, v); }
        for (const d of dots) if (d !== x && Math.abs(d.g[0] - X) < a + 6 && d.g[1] > Y - H - 6 && d.g[1] < Y + 6) c += 40;
        if (c < best) { best = c; x.x = X; x.y = Y; x.i = i * 20 + j; }
      }
      if (!turn) done.push(x);
    }
    return l;
  };
  // the nearest view in which all of the city's places have room for their pictures
  const frameOf = () => {
    const w = host.clientWidth, h = host.clientHeight, small = h < 480, [a, b, c0, e0] = room(w, h), W = Math.max(...pins.map((q) => q.w0)), H = Math.max(...pins.map((q) => q.h0)), L0 = a + W * .8, R0 = b - W * .8, T0 = c0 + H * 1.25, B0 = e0 - (small ? 14 : 30), at = M.near.map((p) => M.at(p)), mid = (i) => (Math.min(...at.map((p) => p[i])) + Math.max(...at.map((p) => p[i]))) / 2;
    let q = { x: mid(0), y: mid(1), d: 900 }, good = null;
    for (let n = 0; n < 60 && q.d > 130; n++) {
      q.pitch = pitch(q.d); let miss = 0;
      for (let i = 0; i < 6; i++) {
        const e = viewOf(q, w, h), V = view(e), l = at.map((p) => V.p(p[0], p[1], 0)), x0 = Math.min(...l.map((p) => p[0])), x1 = Math.max(...l.map((p) => p[0])), y0 = Math.min(...l.map((p) => p[1])), y1 = Math.max(...l.map((p) => p[1]));
        miss = Math.max(0, L0 - x0, x1 - R0) + Math.max(0, T0 - y0, y1 - B0); const dx = (x0 + x1 - L0 - R0) / 2, dy = (y0 + y1 - T0 - B0) / 2; if (Math.abs(dx) + Math.abs(dy) < 3) break;
        const p = groundAt(e, e.cx, e.cy), g = groundAt(e, e.cx + dx, e.cy + dy); q = { ...q, x: q.x + g[0] - p[0], y: q.y + g[1] - p[1] };
      }
      if (good && miss > 2) break; good = { ...q, miss }; q.d *= .95;
    }
    return { ...good, yaw: 0 };
  };
  const wrapAt = (b) => { fly = { a: { ...cam }, b, t: 0 }; if (CALM.matches) { cam = b; fly = null; } };
  const go = (id) => {
    const p = PL[id]; if (p.city !== c) {
      const was = c; c = p.city; M = townOf(c); from = null; loose = false; hands.stop(); run = 1; fresh = 0; host.classList.remove('new'); void host.offsetWidth; host.classList.add('new');
      L.innerHTML = spotsOf(c).map((q, i) => { const P = PL[q]; return `<button class="pin ${M.near.includes(P) ? '' : 'far'}" data-spot="${q}" style="--c:${P.c};--i:${i}">${psPic(q)}<span>${M.near.includes(P) ? '' : arrow(way(M, P))}<b>${P.name}</b></span></button>`; }).join('');
      sizes.disconnect(); pins = spotsOf(c).map((q) => ({ id: q, p: PL[q], far: !M.near.includes(PL[q]), at: M.at(PL[q]), up: 0, e: $(`[data-spot="${q}"]`, L) })); for (const q of pins) { q.w = q.w0 = q.e.offsetWidth; q.h = q.h0 = q.e.offsetHeight; sizes.observe(q.e); }
      home = frameOf(); cam = { ...home, d: home.d * (was ? 1.35 : 1.18), yaw: 0 }; cam.pitch = pitch(cam.d); o.moved?.(false); wrapAt(home);
    } else if (old && old !== id) { from = old; run = 0; const q = pins.find((x) => x.id === id); if (!q.far && loose) { const b = { x: q.at[0], y: q.at[1] - cam.d * .04, d: cam.d, pitch: cam.pitch, yaw: 0 }; wrapAt(b); } }
    old = id; for (const q of pins) q.e.classList.toggle('on', q.id === id);
  };
  let sig = '';
  const rough = (ctx, V, l) => { let on = false; for (const [x, y] of l) { const p = V.v(x, y, 0); if (p[2] > V.near) { const q = V.s(p); on ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); on = true; } else on = false; } };
  const ground = (V, w, h, small) => {
    const px = up.width / w; if (cv.width !== up.width || cv.height !== up.height) { cv.width = up.width; cv.height = up.height; } const ctx = cv.getContext('2d'); ctx.setTransform(px, 0, 0, px, 0, 0); ctx.clearRect(0, 0, w, h); ctx.lineJoin = ctx.lineCap = 'round';
    const zoom = 300 / cam.d; ctx.fillStyle = '#123a72'; ctx.beginPath(); for (const l of M.water) ring(ctx, V, l, 0); ctx.globalAlpha = .75; ctx.fill('evenodd'); ctx.globalAlpha = .8; ctx.strokeStyle = '#3fb7ff'; ctx.lineWidth = small ? 1 : 1.5; ctx.beginPath(); for (const l of M.shore) rough(ctx, V, l); ctx.stroke();
    ctx.globalAlpha = clamp(zoom * .42, .16, .6); ctx.strokeStyle = '#a78bff'; ctx.lineWidth = clamp(zoom, .6, 2.2); ctx.beginPath(); for (const l of M.street) rough(ctx, V, l); ctx.stroke();
    ctx.beginPath(); for (const l of M.road) rough(ctx, V, l); ctx.globalAlpha = .16; ctx.strokeStyle = '#ff6fd8'; ctx.lineWidth = (small ? 5 : 8) * clamp(zoom, .6, 2); ctx.stroke(); ctx.globalAlpha = .85; ctx.strokeStyle = '#ff9be4'; ctx.lineWidth = (small ? 1 : 1.5) * clamp(zoom, .8, 2.4); ctx.stroke(); ctx.globalAlpha = 1;
    // the map's own ends are not seen: it fades out before them
    const X = [V.p(M.b[0], M.b[1], 0), V.p(M.b[2], M.b[1], 0)], y0 = Math.max(X[0][1], X[1][1]); if (X[0][2] > V.near) { const g = ctx.createLinearGradient(0, y0, 0, y0 + h * .16); g.addColorStop(0, '#000'); g.addColorStop(1, '#0000'); ctx.globalCompositeOperation = 'destination-out'; ctx.fillStyle = g; ctx.fillRect(0, 0, w, y0 + h * .16); ctx.globalCompositeOperation = 'source-over'; }
  };
  const stop = canvasLoop(up, (ctx, w, h, dt, t) => {
    if (!M) return; const small = h < 480; if (!fly) hands.frame(dt); else { fly.t = Math.min(1, fly.t + dt / 1.05); const e = ease(fly.t); for (const k of ['x', 'y', 'd', 'pitch']) cam[k] = mix(fly.a[k], fly.b[k], e); if (fly.t >= 1) fly = null; }
    const sw = o.left(), rw = o.right(), V = view(eye = viewOf(cam, w, h)), k = [c, w, h, up.width, cam.x, cam.y, cam.d, sw].join(); if (k !== sig) { sig = k; ground(V, w, h, small); }
    fresh = Math.min(1, fresh + dt / .9); run = Math.min(1, run + dt / .75); ctx.lineCap = 'round';
    const sel = S.spot, list = lay(V, eye, w, h);
    for (const l of list) {
      const { q, g } = l; if (q.far) { q.e.style.transform = `translate(${l.x}px,${l.y}px) translate(-50%,-100%)`; q.e.style.opacity = fresh; continue; }
      q.i = l.i; const kx = l.x - g[0], ky = l.y - g[1], f = q.ox === undefined ? 1 : 1 - Math.exp(-dt * 9); q.ox = mix(q.ox || 0, kx, f); q.oy = mix(q.oy || 0, ky, f); l.x = g[0] + q.ox; l.y = g[1] + q.oy;
      const seen = g[2] > V.near && g[0] > sw - 30 && g[0] < w - rw + 30 && g[1] < h - o.foot() + 40 && g[1] > o.top() - 20; q.e.style.opacity = seen ? clamp(fresh * 2.4 - spotsOf(c).indexOf(q.id) * .28, 0, 1) : 0; q.e.style.pointerEvents = seen ? '' : 'none'; q.e.style.transform = `translate(${l.x}px,${l.y}px) translate(-50%,-100%)`; if (!seen) continue;
      const on = q.id === sel, r = (small ? 5 : 8) * (on ? 1.5 : 1), A = q.e.style.opacity; ctx.globalAlpha = A * (on ? 1 : .7); ctx.strokeStyle = on ? '#fff' : q.p.c; ctx.lineWidth = on ? 2.4 : 1.6; ctx.beginPath(); ctx.moveTo(g[0], g[1]); ctx.lineTo(clamp(g[0], l.x - l.W / 2 + 14, l.x + l.W / 2 - 14), clamp(g[1], l.y - l.H + 8, l.y - 4)); ctx.stroke();
      ctx.fillStyle = q.p.c; ctx.globalAlpha = A * (on ? .3 + (CALM.matches ? 0 : .12 * Math.sin(t * 3)) : .2); ctx.beginPath(); ctx.ellipse(g[0], g[1], r * 2.6, r * 1.6, 0, 0, 7); ctx.fill(); ctx.globalAlpha = A; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(g[0], g[1], r * .6, r * .42, 0, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
    }
    // the light that runs over to the place just picked
    if (from && run < 1) { const a = list.find((l) => l.q.id === from), b = list.find((l) => l.q.id === sel); if (a && b) { const A = a.q.far ? [a.x, a.y] : a.g, B = b.q.far ? [b.x, b.y] : b.g, C = [(A[0] + B[0]) / 2, Math.min(A[1], B[1]) - Math.hypot(A[0] - B[0], A[1] - B[1]) * .22], P = (u) => [(1 - u) ** 2 * A[0] + 2 * u * (1 - u) * C[0] + u * u * B[0], (1 - u) ** 2 * A[1] + 2 * u * (1 - u) * C[1] + u * u * B[1]], e = ease(run); ctx.strokeStyle = '#fff'; for (let i = 0; i < 18; i++) { const u = e - i * .022; if (u < 0) break; const p = P(u), q = P(Math.max(0, u - .022)); ctx.globalAlpha = 1 - i / 18; ctx.lineWidth = 5 - i * .22; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke(); } ctx.globalAlpha = 1; } }
  });
  return { go, zoom: (k) => hands.by(k), push: hands.push, ground(x, y) { const r = host.getBoundingClientRect(); return groundAt({ ...eye, ...cam }, (x - r.left), (y - r.top)); }, home() { loose = false; hands.stop(); o.moved?.(false); wrapAt(frameOf()); }, get loose() { return loose; }, get cam() { return { ...cam }; }, get set() { return home; }, get at() { return c; }, mark() {}, off() { stop(); sizes.disconnect(); } };
}
