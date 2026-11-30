// Full-screen city map. Drag to pan, pinch or scroll to zoom, tap or click a
// spot to drop the car there. North is up.
// Named spots (Tallinn, src/world/tln/spots.js): a marker each; pointing at one shows its picture in a small card,
// and a click on the marker or on the card puts the car there (onSpot); the card stays while the mouse is on it
// (Martin 29 Nov: "have this popup stay up when hovering w mouse over it and also clickable"). A touch has no
// pointing, so the first tap shows the card with a DRIVE HERE button and a second tap (on the card or the marker)
// goes; a tap anywhere else only shuts the card.

const PATH = new Set(['Rada', 'Kergliiklustee']);

import { DATA } from './city.js';

export function createBigMap(world, { onPick, onClose, drawUnder, drawOver, spots = [], onSpot }) {
  const root = document.querySelector('#bigmap');
  const cv = root.querySelector('canvas');
  const ctx = cv.getContext('2d');
  const roads = world.vectors.roads;
  const bounds = { x0: Infinity, x1: -Infinity, z0: Infinity, z1: -Infinity };
  for (const [x, z] of world.meta.boundary) {
    bounds.x0 = Math.min(bounds.x0, x); bounds.x1 = Math.max(bounds.x1, x);
    bounds.z0 = Math.min(bounds.z0, z); bounds.z1 = Math.max(bounds.z1, z);
  }
  const boxOf = (r) => {
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of r.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    return [x0, x1, z0, z1];
  };
  const boxes = roads.map(boxOf);
  // the roads of the map squares that bring their own (src/world/data.js sv files) are not in vectors.json: a
  // lighter copy of them for this map (bent less finely), fetched the first time the map opens and let go when it shuts
  const svFile = world.meta.sector.svmap;
  let far = null, farBoxes = null, farLoading = false;
  const farRoads = () => {
    if (!svFile || far || farLoading) return;
    farLoading = true;
    fetch(DATA + svFile).then((r) => r.json()).then((d) => { far = d.roads || []; farBoxes = far.map(boxOf); farLoading = false; redraw(); }).catch(() => { farLoading = false; });
  };
  const eachRoad = (f) => { roads.forEach((r, i) => f(r, boxes[i])); if (far) far.forEach((r, i) => f(r, farBoxes[i])); };

  // view: world point (cx, cz) at the centre of the canvas, k pixels per metre
  let cx = 0, cz = 0, k = 0.1, kMin = 0.05, W = 1, H = 1, dpr = 1;
  let open = false, car = null, dirty = false;

  // ---- the spots' card: its picture is fetched the first time it is shown (about 15 KB each)
  let card = null, hot = null, picked = null;      // hot: the spot under the mouse; picked: shown by a tap (touch)
  if (spots.length) {
    card = document.createElement('div');
    card.className = 'mapspot hidden';
    card.innerHTML = '<img alt="" width="192" height="108"><b></b><small></small><button class="neon" type="button">DRIVE HERE</button><i class="desktop-only">CLICK TO DRIVE HERE</i>';
    root.append(card);
    // the whole card drives there (its button too); with a mouse it stays while the pointer is on it
    card.addEventListener('click', (e) => { e.stopPropagation(); const s = picked || hot; hot = null; showCard(null); if (s) onSpot?.(s); });
    card.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { onCard = true; clearTimeout(lose); } });
    card.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { onCard = false; loseSoon(); } });
    card.addEventListener('wheel', (e) => e.preventDefault(), { passive: false });
  }
  // the mouse off its marker: the card goes a moment later, so it can be reached across the gap between them
  let onCard = false, lose = 0;
  function loseSoon() {
    clearTimeout(lose);
    lose = setTimeout(() => { if (hot && !onCard) { hot = null; showCard(null); redraw(); } }, 300);
  }
  const img = card?.querySelector('img');
  function showCard(s, touch = false) {
    if (!card) return;
    picked = touch ? s : null;
    card.classList.toggle('hidden', !s);
    card.classList.toggle('tap', !!(s && touch));
    cv.style.cursor = s && !touch ? 'pointer' : '';
    if (!s) return;
    if (card.dataset.id !== s.id) {
      card.dataset.id = s.id;
      img.classList.remove('in');
      img.onload = () => img.classList.add('in');
      img.src = s.img;
      card.querySelector('b').textContent = s.name;
      card.querySelector('small').textContent = s.sub || '';
    }
    placeCard(s);
  }
  // next to its marker: above it where there is room, else below, else (a phone held sideways) beside it
  function placeCard(s) {
    const px = (s.x - cx) * k + W / 2, py = (s.z - cz) * k + H / 2;
    const w = card.offsetWidth, h = card.offsetHeight;
    let x = Math.max(8, Math.min(W - w - 8, px - w / 2)), y;
    if (py - 22 - h >= 8) y = py - 22 - h;
    else if (py + 22 + h <= H - 8) y = py + 22;
    else {
      x = px + 22 + w <= W - 8 ? px + 22 : Math.max(8, px - 22 - w);
      y = Math.max(8, Math.min(H - h - 8, py - h / 2));
    }
    card.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`;
  }
  // the spot whose marker is under a point of the screen (a finger gets a bigger ring)
  const spotAt = (px, py, r) => {
    let best = null, bd = r * r;
    for (const s of spots) {
      const d = ((s.x - cx) * k + W / 2 - px) ** 2 + ((s.z - cz) * k + H / 2 - py) ** 2;
      if (d < bd) { bd = d; best = s; }
    }
    return best;
  };
  // the open card's reach: the card and its star with the gap between them (Martin 29 Nov: a click on the way from
  // the TV tower's star up to its card fell in that gap and dropped the car on a street 600 m off): a mouse there keeps
  // the card, a click there goes to the spot
  const inReach = (px, py) => {
    if (!hot || card.classList.contains('hidden')) return false;
    const r = card.getBoundingClientRect(), c = cv.getBoundingClientRect();
    const sx = (hot.x - cx) * k + W / 2, sy = (hot.z - cz) * k + H / 2;
    return px >= Math.min(r.left - c.left, sx - 26) && px <= Math.max(r.right - c.left, sx + 26)
      && py >= Math.min(r.top - c.top, sy - 26) && py <= Math.max(r.bottom - c.top, sy + 26);
  };

  function resize() {
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = root.clientWidth; H = root.clientHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    kMin = Math.min(W / (bounds.x1 - bounds.x0), H / (bounds.z1 - bounds.z0)) * 0.9;
  }
  function clamp() {
    k = Math.max(kMin, Math.min(4, k));
    cx = Math.max(bounds.x0, Math.min(bounds.x1, cx));
    cz = Math.max(bounds.z0, Math.min(bounds.z1, cz));
  }
  const toWorld = (px, py) => [cx + (px - W / 2) / k, cz + (py - H / 2) / k];
  const redraw = () => { if (!dirty) { dirty = true; requestAnimationFrame(draw); } };

  function draw() {
    dirty = false;
    if (!open) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#160735';
    ctx.fillRect(0, 0, W, H);
    ctx.save();
    ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-cx, -cz);
    const [vx0, vz0] = toWorld(0, 0), [vx1, vz1] = toWorld(W, H);

    // drivable area
    ctx.beginPath();
    world.meta.boundary.forEach(([x, z], i) => (i ? ctx.lineTo(x, z) : ctx.moveTo(x, z)));
    ctx.closePath();
    ctx.fillStyle = '#2a0f5c'; ctx.fill();
    ctx.strokeStyle = '#2ff3ff'; ctx.lineWidth = 2.5 / k; ctx.stroke();

    // water over it: the sea (the `river` water, in Tallinn the whole sea of the map's rectangle, tools/bake/sea.py)
    // as one solid shape, so the coast reads as the edge of the map's land and the map's edge out at sea is under it
    // (Martin 29 Nov: "the borders of detail is not needed to the sea"), its islands left open, and only so far out
    // from the map (its `halo`: rings that fade, so it does not end at the rectangle's straight sides); lakes and
    // streams see-through as before
    const ring = (r) => r.forEach(([x, z], i) => (i ? ctx.lineTo(x, z) : ctx.moveTo(x, z)));
    // (lakes and streams in one shape: a lake cut into pieces, Ülemiste, showed its seams as a grid)
    ctx.beginPath();
    for (const w of world.vectors.water) if (!w.river) for (const p of w.polys) { ring(p.outer); ctx.closePath(); }
    ctx.fillStyle = 'rgba(47,160,255,.85)';
    ctx.fill();
    for (const w of world.vectors.water) {
      if (!w.river) continue;
      const sea = () => {
        ctx.beginPath();
        for (const p of w.polys) { ring(p.outer); ctx.closePath(); for (const h of p.holes || []) { ring(h); ctx.closePath(); } }
      };
      ctx.fillStyle = '#2d8ae6';
      if (!w.halo) { sea(); ctx.fill('evenodd'); continue; }
      // (outermost first; each ring adds its own share over what the rings outside it left)
      let had = 0;
      for (const { a, ring: h } of w.halo) {
        ctx.save();
        ctx.beginPath(); ring(h); ctx.closePath(); ctx.clip();
        sea();
        ctx.globalAlpha = (a - had) / (1 - had);
        ctx.fill('evenodd');
        ctx.restore();
        had = a;
      }
    }

    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (const pass of [0, 1]) {            // paths under streets
      if (pass === 0 && k < 0.35) continue;
      ctx.beginPath();
      eachRoad((r, b) => {
        if (PATH.has(r.type) !== (pass === 0)) return;
        if (b[0] > vx1 || b[1] < vx0 || b[2] > vz1 || b[3] < vz0) return;
        if (pass === 1 && k < 0.12 && r.type === 'Tänav' && r.w < 6) return;   // thin out when zoomed far out
        r.pts.forEach(([x, z], j) => (j ? ctx.lineTo(x, z) : ctx.moveTo(x, z)));
      });
      ctx.strokeStyle = pass ? 'rgba(255,225,245,.9)' : 'rgba(255,95,162,.5)';
      ctx.lineWidth = pass ? Math.max(6, 1.4 / k) : Math.max(2, 1 / k);
      ctx.stroke();
    }
    drawUnder?.(ctx, k);
    ctx.restore();

    // street names when zoomed in
    if (k > 0.55) {
      ctx.font = '600 11px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffd45e'; ctx.strokeStyle = '#160735'; ctx.lineWidth = 3;
      const used = new Set(), taken = [];
      eachRoad((r, b) => {
        const name = r.label ?? r.name;                  // the street's own name (tools/bake/street_labels.py)
        if (!name || PATH.has(r.type) || used.has(name) || r.name.includes('juurdepääsutee')) return;
        if (b[0] > vx1 || b[1] < vx0 || b[2] > vz1 || b[3] < vz0) return;
        const m = r.pts[r.pts.length >> 1];
        const px = (m[0] - cx) * k + W / 2, py = (m[1] - cz) * k + H / 2;
        if (px < 30 || px > W - 30 || py < 50 || py > H - 12) return;
        const hw = ctx.measureText(name).width / 2 + 6;
        if (taken.some((t) => Math.abs(t[0] - px) < t[2] + hw && Math.abs(t[1] - py) < 16)) return;
        taken.push([px, py, hw]);
        used.add(name);
        ctx.strokeText(name, px, py); ctx.fillText(name, px, py);
      });
    }

    // home and car markers
    const mark = (x, z, fn) => { ctx.save(); ctx.translate((x - cx) * k + W / 2, (z - cz) * k + H / 2); fn(); ctx.restore(); };
    const s = world.meta.start;
    mark(s.x, s.z, () => {
      ctx.fillStyle = '#ff2bd6'; ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(9, 0); ctx.lineTo(6, 0); ctx.lineTo(6, 8); ctx.lineTo(-6, 8); ctx.lineTo(-6, 0); ctx.lineTo(-9, 0); ctx.closePath();
      ctx.fill(); ctx.stroke();
    });
    drawSpots(mark);
    drawOver?.(ctx, mark);
    if (car) mark(car.x, car.z, () => {
      ctx.rotate(car.yaw);
      ctx.fillStyle = '#ffd45e'; ctx.strokeStyle = '#160735'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, -14); ctx.lineTo(9, 10); ctx.lineTo(0, 5); ctx.lineTo(-9, 10); ctx.closePath();
      ctx.stroke(); ctx.fill();
    });
  }

  // a ring with a star per spot, its name beside it where there is room (the one pointed at or tapped always)
  function drawSpots(mark) {
    if (!spots.length) return;
    const on = hot || picked, taken = [];
    for (const s of spots) taken.push([(s.x - cx) * k + W / 2, (s.z - cz) * k + H / 2, 22]);     // (no name over another's ring)
    ctx.font = '800 12px system-ui, sans-serif'; ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    const order = on ? [...spots.filter((s) => s !== on), on] : spots;    // (the one pointed at on top)
    for (const s of order) {
      const px = (s.x - cx) * k + W / 2, py = (s.z - cz) * k + H / 2;
      if (px < -40 || px > W + 40 || py < -40 || py > H + 40) continue;
      const big = s === on;
      mark(s.x, s.z, () => {
        const r = big ? 13 : 10;
        ctx.shadowColor = '#ff2bd6'; ctx.shadowBlur = big ? 14 : 8;
        ctx.beginPath(); ctx.arc(0, 0, r, 0, Math.PI * 2);
        ctx.fillStyle = big ? '#ff2bd6' : '#160735'; ctx.fill();
        ctx.shadowBlur = 0;
        ctx.lineWidth = 2.5; ctx.strokeStyle = '#ffd45e'; ctx.stroke();
        ctx.beginPath();                                    // a five-pointed star
        for (let i = 0; i < 10; i++) {
          const a = -Math.PI / 2 + (i * Math.PI) / 5, q = (i % 2 ? 0.42 : 1) * r * 0.62;
          if (i) ctx.lineTo(Math.cos(a) * q, Math.sin(a) * q); else ctx.moveTo(Math.cos(a) * q, Math.sin(a) * q);
        }
        ctx.closePath(); ctx.fillStyle = big ? '#fff' : '#ffd45e'; ctx.fill();
      });
      const w = ctx.measureText(s.name).width + 4, lx = px + 15 + w / 2;
      if (!big && taken.some((t) => (t[0] !== px || t[1] !== py) && Math.abs(t[0] - lx) < (t[2] + w) / 2 && Math.abs(t[1] - py) < 18)) continue;
      taken.push([lx, py, w]);
      ctx.lineWidth = 3.5; ctx.strokeStyle = '#160735'; ctx.strokeText(s.name, px + 16, py);
      ctx.fillStyle = big ? '#fff' : '#ffd45e'; ctx.fillText(s.name, px + 16, py);
    }
    if (on && card && !card.classList.contains('hidden')) placeCard(on);
  }

  // ---- pointer handling: one finger pans, two fingers zoom, a short still press picks
  const pts = new Map();
  let moved = 0, downAt = 0, pinch = 0, multi = false, tapCard = null;
  const zoomAt = (px, py, f) => {
    const [wx, wz] = toWorld(px, py);
    k = Math.max(kMin, Math.min(4, k * f));
    cx = wx - (px - W / 2) / k; cz = wz - (py - H / 2) / k;
    clamp(); redraw();
  };
  const local = (e) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    cv.setPointerCapture?.(e.pointerId);
    pts.set(e.pointerId, local(e));
    if (pts.size === 1) { moved = 0; downAt = performance.now(); multi = false; tapCard = picked; }
    else { multi = true; pinch = 0; }
  });
  cv.addEventListener('pointermove', (e) => {
    const p = pts.get(e.pointerId);
    if (!p) {
      if (e.pointerType !== 'mouse' || !spots.length || pts.size) return;
      const [x, y] = local(e), s = spotAt(x, y, 24);
      if (s) { clearTimeout(lose); if (s !== hot) { hot = s; showCard(s); redraw(); } } else if (hot) { if (inReach(x, y)) clearTimeout(lose); else loseSoon(); }
      return;
    }
    const q = local(e);
    if (pts.size === 1) {
      moved += Math.hypot(q[0] - p[0], q[1] - p[1]);
      if (moved > 6) { cx -= (q[0] - p[0]) / k; cz -= (q[1] - p[1]) / k; clamp(); redraw(); if (hot) { hot = null; showCard(picked, true); } }
      pts.set(e.pointerId, q);
    } else {
      pts.set(e.pointerId, q);
      const [a, b] = [...pts.values()];
      const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (pinch > 0 && d > 0) zoomAt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d / pinch);
      pinch = d;
    }
  });
  const up = (e) => {
    const p = pts.get(e.pointerId);
    if (!p) return;
    pts.delete(e.pointerId);
    pinch = 0;
    if (e.type === 'pointerup' && !multi && pts.size === 0 && moved <= 6 && performance.now() - downAt < 700) {
      const mouse = e.pointerType === 'mouse';
      const s = spots.length ? spotAt(p[0], p[1], mouse ? 24 : 26) || (mouse && inReach(p[0], p[1]) ? hot : null) : null;
      if (s && (mouse || s === tapCard)) { showCard(null); hot = null; onSpot?.(s); return; }
      if (s) { showCard(s, true); redraw(); return; }                     // (a finger: the card first)
      if (tapCard) { showCard(null); redraw(); return; }                  // (a tap beside an open card shuts it)
      const [x, z] = toWorld(p[0], p[1]);
      onPick(x, z);
    }
  };
  cv.addEventListener('pointerup', up);
  cv.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && hot) loseSoon(); });
  cv.addEventListener('pointercancel', up);
  cv.addEventListener('wheel', (e) => { e.preventDefault(); const [x, y] = local(e); zoomAt(x, y, Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
  root.querySelector('[data-map="close"]').addEventListener('click', () => onClose());
  root.querySelector('[data-map="in"]').addEventListener('click', () => zoomAt(W / 2, H / 2, 1.6));
  root.querySelector('[data-map="out"]').addEventListener('click', () => zoomAt(W / 2, H / 2, 1 / 1.6));
  addEventListener('resize', () => { if (open) { resize(); clamp(); redraw(); } });

  // Nearest drivable street to a world point: { x, z, yaw, d, w, name, e } or null (e: 1 on a bridge, -1 in a tunnel).
  function nearestRoad(x, z, maxD = 80) {
    let best = maxD, hit = null;
    const one = (r, b) => {
      if (PATH.has(r.type)) return;
      if (b && (x < b[0] - best || x > b[1] + best || z < b[2] - best || z > b[3] + best)) return;
      for (let j = 0; j < r.pts.length - 1; j++) {
        const [x0, z0] = r.pts[j], [x1, z1] = r.pts[j + 1];
        const dx = x1 - x0, dz = z1 - z0;
        const t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1)));
        const d = Math.hypot(x - x0 - dx * t, z - z0 - dz * t);
        if (d < best) { best = d; hit = { x: x0 + dx * t, z: z0 + dz * t, yaw: Math.atan2(dx, -dz), d, w: r.w, name: r.label ?? r.name, e: r.e || 0 }; }
      }
    };
    eachRoad(one);
    // (and the full roads of the loaded map squares that bring their own: src/world/data.js sv files)
    for (const sq of world.vecSectors?.() || []) if (x > sq.x0 - best && x < sq.x1 + best && z > sq.z0 - best && z < sq.z1 + best) for (const r of sq.vec.roads) one(r, null);
    return hit;
  }

  return {
    nearestRoad,
    get isOpen() { return open; },
    redraw() { if (open) redraw(); },
    // others: points that should be in view too (other players), the view widens to fit them
    show(c, others = []) {
      car = c; open = true;
      farRoads();
      root.classList.remove('hidden');
      resize();
      cx = c.x; cz = c.z; k = Math.max(kMin, Math.min(W, H) / 2400);   // about 2.4 km across the short side
      if (others.length) {
        let x0 = c.x, x1 = c.x, z0 = c.z, z1 = c.z;
        for (const p of others) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
        cx = (x0 + x1) / 2; cz = (z0 + z1) / 2;
        k = Math.min(k, (W - 120) / Math.max(1, x1 - x0), (H - 160) / Math.max(1, z1 - z0));
      }
      clamp(); pts.clear(); redraw();
    },
    focus(x, z) { cx = x; cz = z; k = Math.max(k, 0.6); clamp(); redraw(); },
    hide() { open = false; pts.clear(); hot = null; onCard = false; clearTimeout(lose); showCard(null); root.classList.add('hidden'); far = farBoxes = null; },
  };
}
