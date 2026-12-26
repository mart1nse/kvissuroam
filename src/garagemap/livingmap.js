import * as WG from '../race/wheregeo.js';
import { ALL, CITY, COUNTRY, KIND, KIND_OF, LANDS, ROUTE, S, T, ico, inCity, kindName, km, onNow, placeName } from './data.js';
import { $, $$, CALM, canvasLoop, clamp, ease, groundAt, mapHands, mix, ribbon, ring, view } from './kit.js';
const GEO = { NEAR: WG.NEAR + WG.LV_NEAR, EE: WG.EE, FI: WG.FI, LV: WG.LV };

// The living map as a part of the new garage: whole map, a country, a city, and anything between by hand (mapHands). It draws under the garage's own header, cars and DRIVE.
// o.left(): how much of the left side is taken, o.top/o.foot(): the header's and the footer's height, o.mini(): drawn as the small window
export function livingMap(host, o) {
  host.innerHTML = '<canvas class="mp"></canvas><div class="mpl"></div>';
  const cv = $('.mp', host), L = $('.mpl', host), LAND = {};
  for (const k in GEO) LAND[k] = GEO[k].split('M').filter(Boolean).map((s) => s.replace('Z', '').split('L').map((p) => p.trim().split(/[ ,]+/).map(Number)).filter((p) => p.length === 2 && isFinite(p[0] + p[1]))).filter((r) => r.length > 2);
  const WEST = new Set(['parnu', 'rapla']); // their names stand on the left of their dots, or Rapla's lies under Tallinn's
  let seed = 7; const rand = () => (seed = seed * 16807 % 2147483647) / 2147483647, LAMPS = Object.fromEntries(ROUTE.map((c) => [c, Array.from({ length: { tallinn: 130, riga: 170, helsinki: 170, tartu: 90 }[c] || 45 }, () => { const a = rand() * 6.283, r = 17 * rand() * rand() + 1; return [CITY[c].at[0] + Math.cos(a) * r * 1.5, CITY[c].at[1] + Math.sin(a) * r]; })]));
  const CAM = { all: { x: 520, y: 655, d: 1430, pitch: 1.16 }, ee: { x: 540, y: 640, d: 640, pitch: 1.0 }, fi: { x: 440, y: 232, d: 560, pitch: 1.0 }, lv: { x: 430, y: 1040, d: 600, pitch: 1.0 } };
  const camOf = (w) => ({ yaw: 0, ...(CAM[w] || { x: CITY[w].at[0], y: CITY[w].at[1] + 4, d: 172, pitch: .72 }) });
  let at = o.at || 'all', fly = null, cam = camOf(at), loose = false, sway = 1, eye = null; const rise = Object.fromEntries(ROUTE.map((c) => [c, 0]));
  // from how far, how steep: the figures of the three set views, and what lies between them
  const pitchOf = (d) => (d < 560 ? mix(.72, 1, clamp((d - 172) / 388, 0, 1)) : mix(1, 1.16, clamp((d - 640) / 790, 0, 1)));
  const put = (x, y, d) => { d = clamp(d, 110, 1560); const k = clamp((d - 500) / 900, 0, 1); cam.d = d; cam.pitch = pitchOf(d); cam.x = clamp(x, mix(150, 430, k), mix(800, 610, k)); cam.y = clamp(y, mix(60, 520, k), mix(1190, 790, k)); };
  const hands = mapHands(host, { min: 110, max: 1560, on: () => !o.mini(), eye: () => ({ ...eye, x: cam.x, y: cam.y, d: cam.d, pitch: cam.pitch }), put, grab() { fly = null; if (!loose) { loose = true; o.moved?.(at, true); } o.took?.(); } });
  // moved by hand: the city under the eye raises its tracks once it is near enough
  const settle = () => { let b = '', bd = 1e9; for (const c of ROUTE) { const q = Math.hypot(CITY[c].at[0] - cam.x, CITY[c].at[1] - cam.y); if (q < bd) { bd = q; b = c; } } const to = cam.d < 310 && bd < (at === b ? 95 : 80) ? b : cam.d < 1050 ? CITY[b].cc : 'all'; if (to !== at) { at = to; host.dataset.at = to; o.moved?.(to, true); } };
  const town = () => (CITY[at] ? at : null), landOf = () => (at === 'all' ? null : COUNTRY[at] ? at : CITY[at].cc);
  L.innerHTML = ROUTE.map((c) => `<div class="mq ${WEST.has(c) ? 'left' : ''}" data-q="${c}" style="--c:${CITY[c].c}"><button class="mqc" data-town="${c}"><b>${CITY[c].name}</b><small class="live" data-on="${c}"></small></button><span class="mqt">${inCity(c).map((id) => `<button data-track="${id}">${ico(KIND[KIND_OF[id]][1])}${T[id].short}</button>`).join('')}</span></div>`).join('')
    + ALL.map((id) => `<button class="mpt" data-track="${id}" style="--c:${T[id].c}"><b>${placeName(T[id])}</b><small>${kindName(id)} · ${km(T[id])}</small></button>`).join('');
  const cl = Object.fromEntries($$('.mq', L).map((e) => [e.dataset.q, e])), tl = Object.fromEntries($$('.mpt', L).map((e) => [e.dataset.track, e]));
  const go = (to, quick, soft) => {
    if (to === at && !quick && (soft || !loose)) return; const was = at; at = to; loose = false; hands.stop(); const b = camOf(to), hop = Math.hypot(cam.x - b.x, cam.y - b.y);
    fly = { a: { ...cam }, b, t: 0, s: quick || CALM.matches ? .01 : clamp(.9 + hop / 420, 1.1, 2), up: CITY[was] && CITY[to] ? hop * .9 : hop * .25 }; host.dataset.at = to; o.moved?.(to, false);
  };
  host.dataset.at = at;
  const dots = {};
  L.addEventListener('click', (e) => { const c = e.target.closest('[data-town]'); if (c) o.town(c.dataset.town); });
  cv.addEventListener('click', (e) => { if (o.mini() || e.detail > 1) return; const r = cv.getBoundingClientRect(), x = (e.clientX - r.left), y = (e.clientY - r.top); if (town()) return; let b = null, bd = 60; for (const c in dots) { const d = Math.hypot(dots[c][0] - x, dots[c][1] - y); if (d < bd) { bd = d; b = c; } } if (b) o.town(b); });
  const spots = (c) => { const n = inCity(c); return n.map((id, i) => [id, CITY[c].at[0] + (i - (n.length - 1) / 2) * (n.length > 2 ? 58 : 66), CITY[c].at[1] + (n.length > 2 && i === 1 ? -26 : 0)]); };
  const fill = (ctx, V, k, top, line, z, w) => { ctx.beginPath(); for (const r of LAND[k]) ring(ctx, V, r, z); ctx.fillStyle = top; ctx.fill('evenodd'); if (line) { ctx.strokeStyle = line; ctx.lineWidth = w; ctx.stroke(); } };
  const stop = canvasLoop(cv, (ctx, w, h, dt, t) => {
    if (!fly) { hands.frame(dt); if (loose) settle(); } sway = clamp(sway + (loose ? -dt * 3 : dt * .5), 0, 1);
    if (fly) { fly.t = Math.min(1, fly.t + dt / fly.s); const e = ease(fly.t); for (const k of ['x', 'y', 'd', 'pitch', 'yaw']) cam[k] = mix(fly.a[k], fly.b[k], e); cam.d += Math.sin(Math.PI * e) * fly.up; if (fly.t >= 1) fly = null; }
    const city = town(), land = landOf(), mini = o.mini(), full = mini ? h * 1.15 : h - o.top() - o.foot(); for (const c of ROUTE) rise[c] = clamp(rise[c] + (c === city && (!fly || fly.t > .62) ? dt / .9 : -dt / .35), 0, 1);
    const small = h < 480, sw = mini ? 0 : o.left(), rw = mini ? 0 : o.right(), deep = clamp((420 - cam.d) / 230, 0, 1), closeUp = clamp((1250 - cam.d) / 420, 0, 1);
    const V = view(eye = { ...cam, yaw: cam.yaw + (CALM.matches ? 0 : Math.sin(t * .22) * .05 * deep * sway), f: full * 1.12, cx: sw + (w - sw - rw) / 2, cy: mini ? h / 2 : o.top() + full * mix(.5, .52, deep) });
    ctx.lineWidth = 1; ctx.strokeStyle = '#4c49c4';
    const st = 60, ex = clamp(cam.d * 1.5, 300, 2000), gx = Math.round(cam.x / st) * st, gy = Math.round(cam.y / st) * st;
    for (let i = -Math.ceil(ex / st); i <= Math.ceil(ex / st); i++) { ctx.globalAlpha = .2; ctx.beginPath(); ring(ctx, V, [[gx + i * st, gy - ex], [gx + i * st, gy + ex]], 0, false); ring(ctx, V, [[gx - ex, gy + i * st], [gx + ex, gy + i * st]], 0, false); ctx.stroke(); }
    ctx.lineJoin = 'round'; ctx.globalAlpha = .45; fill(ctx, V, 'NEAR', '#1a0f45', null, 0, 1); ctx.globalAlpha = 1;
    for (const [k, cc, a, b] of [['LV', 'lv', '#3c1547', '#6a2470'], ['EE', 'ee', '#1b2a68', '#2a48a2'], ['FI', 'fi', '#123c50', '#186674']]) {
      // (a country with no city open yet is only the coast beyond, as the ones round it)
      if (!LANDS.includes(cc)) { ctx.globalAlpha = .6; fill(ctx, V, k, '#1a0f45', null, 0, 1); ctx.globalAlpha = 1; continue; }
      const c = COUNTRY[cc].c, z = 5; ctx.globalAlpha = .55; fill(ctx, V, k, '#0d0430', c, 0, 1);
      ctx.globalAlpha = land === cc ? .26 : .14; ctx.beginPath(); for (const r of LAND[k]) ring(ctx, V, r, z); ctx.strokeStyle = c; ctx.lineWidth = small ? 7 : 12; ctx.stroke();
      ctx.globalAlpha = 1; fill(ctx, V, k, land && land !== cc ? a : b, c, z, small ? 1.3 : 2);
    }
    if (deep > .1) {
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 1; ctx.globalAlpha = .06 * deep; ctx.beginPath(); const s = 12, X = Math.round(cam.x / s) * s, Y = Math.round(cam.y / s) * s;
      for (let i = -20; i <= 20; i++) { ring(ctx, V, [[X + i * s, Y - 220], [X + i * s, Y + 90]], 5, false); ring(ctx, V, [[X - 240, Y + i * s], [X + 240, Y + i * s]], 5, false); } ctx.stroke();
    }
    for (const c of ROUTE) { ctx.fillStyle = CITY[c].c; ctx.globalAlpha = .75; const z = small ? .8 : 1.2; for (const [x, y] of LAMPS[c]) { const p = V.p(x, y, 5.2); if (p[2] > V.near && p[0] > 0 && p[0] < w) { const r = z * clamp(300 / p[2], .5, 1.8); ctx.fillRect(p[0], p[1], r, r); } } } ctx.globalAlpha = 1;
    for (const [y0, y1] of [[-8, 95], [1290, 1130]]) { const p = V.p(cam.x, y0, 5), q = V.p(cam.x, y1, 5); if (p[2] < V.near || q[2] < V.near || Math.abs(p[1] - q[1]) < 2) continue; const c = p[1] - (q[1] - p[1]) * .8, g = ctx.createLinearGradient(0, c, 0, q[1]); g.addColorStop(0, '#1b0c4400'); g.addColorStop(.44, '#1b0c44'); g.addColorStop(1, '#1b0c4400'); ctx.fillStyle = g; ctx.fillRect(0, Math.min(c, q[1]), w, Math.abs(q[1] - c)); }
    ctx.globalAlpha = .8 * (1 - deep * .7); ctx.strokeStyle = '#fff'; ctx.lineWidth = small ? 1.2 : 1.8; ctx.setLineDash([2, 7]); ctx.lineDashOffset = CALM.matches ? 0 : -t * 14; ctx.lineCap = 'round'; ctx.beginPath(); ring(ctx, V, ROUTE.map((c) => CITY[c].at), 6, false); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;
    for (const c of ROUTE) {
      const [x, y] = CITY[c].at, p = dots[c] = V.p(x, y, 6), n = onNow(c), e = cl[c]; if (p[2] < V.near) { e.style.opacity = 0; e.style.pointerEvents = 'none'; continue; }
      const mine = T[S.track].city === c, r = (mini ? (mine ? 7 : 3.4) : (small ? 5 : 8) + n * (small ? .35 : .6)), k = 1 - rise[c], g = ctx.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 4.2), col = CITY[c].c;
      g.addColorStop(0, col); g.addColorStop(.25, col + '66'); g.addColorStop(1, col + '00'); ctx.globalAlpha = k * (.75 + (CALM.matches ? 0 : .25 * Math.sin(t * 2 + x))); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(p[0], p[1], r * 4.2, 0, 7); ctx.fill();
      ctx.globalAlpha = k; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(p[0], p[1], mini ? (mine ? 3.6 : 2) : small ? 3 : 4.5, 0, 7); ctx.fill(); ctx.globalAlpha = 1;
      // far off only the name, over a country its tracks too
      const other = land && CITY[c].cc !== land, show = mini ? 0 : (1 - deep * 1.8) * (other ? .55 : 1), room = p[0] > sw + 10 && p[0] < w - rw - 10 && p[1] > o.top() - 4 && p[1] < h - o.foot() + 4; e.classList.toggle('open', closeUp > .75 && !other); e.classList.toggle('mine', mine); e.style.opacity = room ? Math.max(0, show) : 0; e.style.pointerEvents = show > .3 && room ? '' : 'none'; e.style.transform = `translate(${p[0]}px,${p[1]}px) translate(${WEST.has(c) ? 'calc(-100% - 1.1em)' : '1.1em'},-1.05em)`;
    }
    for (const id in tl) if (!rise[T[id].city]) { tl[id].style.opacity = 0; tl[id].style.pointerEvents = 'none'; }
    for (const c of ROUTE) if (rise[c]) for (const [id, x, y] of spots(c)) {
      const g = ease(rise[c]), on = id === S.track, r = on ? 25 : 19; ribbon(ctx, V, id, { x, y, r, z: 6, grow: g, c: T[id].c, lit: on ? 1 : .55, at: CALM.matches ? .1 : t / T[id].s, px: small ? .55 : 1 });
      const p = V.p(x, y + 27, 6), e = tl[id]; e.style.opacity = mini ? 0 : g; e.style.pointerEvents = mini || c !== city ? 'none' : ''; e.classList.toggle('on', on); e.style.transform = `translate(${p[0]}px,${p[1]}px) translate(-50%,0)`;
    }
  });
  const mark = () => $$('.mqt button', L).forEach((b) => b.classList.toggle('on', b.dataset.track === S.track)); mark();
  return { go, mark, zoom: (k) => hands.by(k), push: hands.push, ground(x, y) { const r = host.getBoundingClientRect(); return groundAt({ ...eye, ...cam, yaw: eye.yaw }, (x - r.left), (y - r.top)); }, get loose() { return loose; }, get cam() { return { ...cam }; }, get at() { return at; }, out() { go(CITY[at] ? CITY[at].cc : 'all'); }, off: stop };
}
