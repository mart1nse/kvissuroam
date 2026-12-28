// Full-screen city map. Drag to pan, pinch or scroll to zoom, tap or click a
// spot to drop the car there. North is up.
// Named spots (Tallinn, src/world/tln/spots.js): a marker each; pointing at one shows its picture in a small card,
// and a click on the marker or on the card puts the car there (onSpot); the card stays while the mouse is on it
// (Martin 29 Nov: "have this popup stay up when hovering w mouse over it and also clickable"). A touch has no
// pointing, so the first tap shows the card with a DRIVE HERE button and a second tap (on the card or the marker)
// goes; a tap anywhere else only shuts the card.
// Light to drag (Martin 1 Dec 2026: "If i open the map, then it is fairly laggy when moving it around (at least in
// mobile)"): the land, the water and the streets are painted in square tiles, a few a frame, those coming into view
// next ahead of need, and a drag or a pinch only moves and stretches the tiles already painted; a zoom paints a new
// set a moment after it ends, the old one shown under it meanwhile. Only the names and markers are drawn each time.
// The game's own 3D picture is not drawn behind the map meanwhile (main.js). node tools/map-pan-test.mjs drags it
// about on a slowed phone (line=1: far, so new tiles keep coming).

const PATH = new Set(['Rada', 'Kergliiklustee']);

import { ATTACHED, DATA, TOWN_DATA } from './city.js';
import { roadBoxes } from './world/roadnear.js';
import { loadUnder } from './mapunder.js';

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
  const boxes = roadBoxes(roads);
  // each pond's and sea piece's box, measured when the map is first painted: those out of the painted view or under a pixel across are left
  // out (Tallinn has 3000 ponds, 36 000 points, that took most of a repaint)
  let ponds = null, edge = null;      // ponds: { list, B }, B four numbers a pond; edge: the map's border as one path
  const measured = (list) => {
    const B = new Float32Array(4 * list.length);
    list.forEach((p, i) => B.set(boxOf(p), 4 * i));
    return { list, B };
  };
  const boxOf = (p) => {
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of p.outer) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    return [x0, x1, z0, z1];
  };
  // the roads of the map squares that bring their own (src/world/data.js sv files) are not in vectors.json: a
  // lighter copy of them for this map (bent less finely), fetched the first time the map opens and let go when it shuts
  const svFile = world.meta.sector.svmap;
  let far = null, farLoading = false;
  const farRoads = () => {
    if (!svFile || far || farLoading) return;
    farLoading = true;
    fetch((ATTACHED ? TOWN_DATA : DATA) + svFile).then((r) => r.json()).then((d) => { far = d.roads || []; farLoading = false; if (lv) { drop(old); old = lv; lv = level(lv.k); } redraw(); }).catch(() => { farLoading = false; });
  };
  // the houses, woods and parks under the streets (src/mapunder.js), asked for the first time the map opens and kept
  let under = null, underAsked = /[?&]mapunder=0/.test(location.search);
  const askUnder = () => {
    if (underAsked) return;
    underAsked = true;
    loadUnder(`${DATA}under.bin`).then((f) => { under = f; if (lv) { drop(old); old = lv; lv = level(lv.k); } redraw(); }).catch((err) => { console.warn(err); underAsked = false; });
  };
  // which of the map's roads pass within 80 m of a square of 128 m, looked up when first asked: what grows, perches and drives beside a street asks for the nearest one by the hundred
  // while somebody drives, and each time all of a city's roads were gone over (some 0.3 s on a Toomemägi lap)
  const SQ = 128, NEAR = 80, passing = new Map();
  let known = 0;
  const roadsBy = (x, z) => {
    const i = Math.floor(x / SQ), j = Math.floor(z / SQ), k = (i + 4096) * 8192 + j + 4096;
    if (known !== roads.length) { known = roads.length; passing.clear(); }
    let l = passing.get(k);
    if (!l) passing.set(k, (l = boxes.near((i + 0.5) * SQ, (j + 0.5) * SQ, SQ / 2 + NEAR, [])));
    return l;
  };
  // (f(road, box): one list of four numbers for them all, good until the next)
  const box = new Float32Array(4), boxAt = (B, k) => { box[0] = B[k]; box[1] = B[k + 1]; box[2] = B[k + 2]; box[3] = B[k + 3]; return box; };
  const each = (list, f) => { const B = roadBoxes(list).list; for (let i = 0; i < list.length; i++) f(list[i], boxAt(B, 4 * i)); };
  const eachRoad = (f) => { each(roads, f); if (far) each(far, f); };
  // (for a tile: only those whose box comes into it, told by the numbers before the street itself is touched)
  const roadsIn = (x0, x1, z0, z1, f) => {
    for (const list of far ? [roads, far] : [roads]) {
      const B = roadBoxes(list).list;
      for (let i = 0, k = 0; i < list.length; i++, k += 4) if (B[k] <= x1 && B[k + 1] >= x0 && B[k + 2] <= z1 && B[k + 3] >= z0) f(list[i], B[k] >= x0 && B[k + 1] <= x1 && B[k + 2] >= z0 && B[k + 3] <= z1);
    }
  };

  // view: world point (cx, cz) at the centre of the canvas, k pixels per metre
  let cx = 0, cz = 0, k = 0.1, kMin = 0.05, W = 1, H = 1, dpr = 1;
  let open = false, car = null, dirty = false;
  // the painted tiles: T CSS pixels square, tile (i, j) of a level (k: its pixels a metre) covers x from i * T / k to
  // (i + 1) * T / k, z the same; lv: the level shown, old: the one before (a zoom), shown under it until lv covers the
  // screen; cap: tiles kept (those farthest from the view go), pool: their canvases for reuse. busyTill: a drag or a
  // zoom going on; settle: the frame after it ends.
  const T = 192;
  let lv = null, old = null, cap = 40, busyTill = 0, settle = 0;
  const pool = [];
  const tally = { tiles: 0, ms: 0, blit: 0, frames: 0, all: 0 };      // (tiles painted and the time it took: tools/map-pan-test.mjs)
  const level = (lk) => ({ k: lk, tiles: new Map() });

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
    // (the screen's tiles and a half-tile ring round it, with room to spare: about 40 on a phone held sideways)
    cap = (Math.ceil(W / T) + 2) * (Math.ceil(H / T) + 2) + 12;
    drop(lv); drop(old); lv = old = null;
  }
  function drop(L) { if (L) { for (const c of L.tiles.values()) pool.push(c); L.tiles.clear(); } }
  function clamp() {
    k = Math.max(kMin, Math.min(4, k));
    cx = Math.max(bounds.x0, Math.min(bounds.x1, cx));
    cz = Math.max(bounds.z0, Math.min(bounds.z1, cz));
  }
  const toWorld = (px, py) => [cx + (px - W / 2) / k, cz + (py - H / 2) / k];
  const redraw = () => { if (!dirty) { dirty = true; requestAnimationFrame(draw); } };

  // one tile of level L painted
  function paintTile(L, i, j) {
    const c = pool.pop() || document.createElement('canvas'), tp = Math.round(T * dpr);
    if (c.width !== tp || c.height !== tp) { c.width = tp; c.height = tp; }
    const t0 = performance.now();
    paint(c.getContext('2d'), tp / T, T, T, (i + 0.5) * T / L.k, (j + 0.5) * T / L.k, L.k);
    L.tiles.set(`${i},${j}`, c);
    tally.tiles++; tally.ms += performance.now() - t0;
  }
  // the tiles of level L over the screen, and those of the ring round it (ahead: half a tile more each way)
  function span(L, ahead) {
    const f = L.k / k, m = ahead ? T / 2 : 0;
    return [Math.floor(((cx * k - W / 2) * f - m) / T), Math.floor(((cx * k + W / 2) * f + m) / T),
      Math.floor(((cz * k - H / 2) * f - m) / T), Math.floor(((cz * k + H / 2) * f + m) / T)];
  }
  const covered = (L) => {
    const [i0, i1, j0, j1] = span(L, false);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) if (!L.tiles.has(`${i},${j}`)) return false;
    return true;
  };
  // paint what is missing, nearest the middle first: the screen's own (at least one a frame), then the ring round it,
  // until the frame's few milliseconds are up; true when something is left for the next frame
  function fill(t0) {
    const want = [];
    for (const ahead of [false, true]) {
      const [i0, i1, j0, j1] = span(lv, ahead), mi = (i0 + i1) / 2, mj = (j0 + j1) / 2, one = [];
      for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) if (!lv.tiles.has(`${i},${j}`)) one.push([i, j, (i - mi) ** 2 + (j - mj) ** 2]);
      one.sort((a, b) => a[2] - b[2]);
      for (const t of one) if (!want.some((w) => w[0] === t[0] && w[1] === t[1])) want.push([...t, ahead]);
    }
    // (the map just opened, nothing to show under them: the screen's own all at once, as one picture)
    const all = !old && !lv.tiles.size;
    let n = 0;
    for (const [i, j, , ahead] of want) {
      if (n && performance.now() - t0 > (ahead ? 4 : 8) && (ahead || !all)) return true;
      paintTile(lv, i, j); n++;
    }
    // (too many kept: those farthest from the view go back to the pool)
    if (lv.tiles.size > cap) {
      const fx = (cx * lv.k) / T, fz = (cz * lv.k) / T;
      const far = [...lv.tiles.keys()].map((key) => { const [i, j] = key.split(',').map(Number); return [key, (i + 0.5 - fx) ** 2 + (j + 0.5 - fz) ** 2]; })
        .sort((a, b) => b[1] - a[1]).slice(0, lv.tiles.size - cap);
      for (const [key] of far) { pool.push(lv.tiles.get(key)); lv.tiles.delete(key); }
    }
    return false;
  }
  // a level's tiles on the screen, stretched to the present zoom (just moved, to whole pixels, when it is the same)
  function blit(L) {
    const f = k / L.k;
    const ox = f === 1 ? Math.round((cx * k - W / 2) * dpr) / dpr : cx * k - W / 2, oz = f === 1 ? Math.round((cz * k - H / 2) * dpr) / dpr : cz * k - H / 2;
    ctx.imageSmoothingEnabled = f !== 1;
    for (const [key, c] of L.tiles) {
      const [i, j] = key.split(',').map(Number);
      const x = i * T * f - ox, y = j * T * f - oz, w = T * f;
      if (x > W || y > H || x + w < 0 || y + w < 0) continue;
      if (f === 1) ctx.drawImage(c, x, y, T, T);
      else { const x0 = Math.floor(x), y0 = Math.floor(y); ctx.drawImage(c, x0, y0, Math.ceil(x + w) - x0, Math.ceil(y + w) - y0); }   // (no hairline between them)
    }
  }

  function paint(ctx, dpr, W, H, cx, cz, k) {
    const toWorld = (px, py) => [cx + (px - W / 2) / k, cz + (py - H / 2) / k];
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#160735';
    ctx.fillRect(0, 0, W, H);
    ctx.save();
    ctx.translate(W / 2, H / 2); ctx.scale(k, k); ctx.translate(-cx, -cz);
    const [vx0, vz0] = toWorld(0, 0), [vx1, vz1] = toWorld(W, H);

    // drivable area
    if (!edge) {
      edge = new Path2D();
      world.meta.boundary.forEach(([x, z], i) => (i ? edge.lineTo(x, z) : edge.moveTo(x, z)));
      edge.closePath();
    }
    ctx.fillStyle = '#2a0f5c'; ctx.fill(edge);
    under?.(ctx, vx0, vx1, vz0, vz1, k);
    ctx.strokeStyle = '#2ff3ff'; ctx.lineWidth = 2.5 / k; ctx.stroke(edge);

    // water over it: the sea (the `river` water, in Tallinn the whole sea of the map's rectangle, tools/bake/sea.py)
    // as one solid shape, so the coast reads as the edge of the map's land and the map's edge out at sea is under it
    // (Martin 29 Nov: "the borders of detail is not needed to the sea"), its islands left open, and only so far out
    // from the map (its `halo`: rings that fade, so it does not end at the rectangle's straight sides); lakes and
    // streams see-through as before
    const ring = (r) => r.forEach(([x, z], i) => (i ? ctx.lineTo(x, z) : ctx.moveTo(x, z)));
    const each = ({ list, B }, f) => {
      for (let i = 0, b = 0; i < list.length; i++, b += 4) if (B[b] <= vx1 && B[b + 1] >= vx0 && B[b + 2] <= vz1 && B[b + 3] >= vz0 && Math.max(B[b + 1] - B[b], B[b + 3] - B[b + 2]) * k > 0.7) f(list[i]);
    };
    if (!ponds) {
      ponds = measured(world.vectors.water.filter((w) => !w.river).flatMap((w) => w.polys));
      ponds.seas = world.vectors.water.filter((w) => w.river).map((w) => ({ halo: w.halo, ...measured(w.polys) }));
    }
    // (lakes and streams in one shape: a lake cut into pieces, Ülemiste, showed its seams as a grid)
    ctx.beginPath();
    each(ponds, (p) => ring(p.outer));
    ctx.fillStyle = 'rgba(47,160,255,.85)';
    ctx.fill();
    for (const w of ponds.seas) {
      const sea = () => { ctx.beginPath(); each(w, (p) => { ring(p.outer); for (const h of p.holes || []) ring(h); }); };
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
      const lw = pass ? Math.max(6, 1.4 / k) : Math.max(2, 1 / k);
      // (a street's pieces that reach into the tile, the half of its width round them: the rest of a long one left out)
      const e = lw / 2 + 2 / k, x0 = vx0 - e, x1 = vx1 + e, z0 = vz0 - e, z1 = vz1 + e;
      const fine = 0.6 / k;                  // (a bend of under a pixel is not drawn)
      roadsIn(x0, x1, z0, z1, (r, inside) => {
        if (PATH.has(r.type) !== (pass === 0)) return;
        if (pass === 1 && k < 0.12 && r.type === 'Tänav' && r.w < 6) return;   // thin out when zoomed far out
        const P = r.pts, last = P.length - 1;
        let on = false, ax = P[0][0], az = P[0][1];
        for (let j = 1; j <= last; j++) {
          const bx = P[j][0], bz = P[j][1];
          if (j < last && Math.abs(bx - ax) < fine && Math.abs(bz - az) < fine) continue;
          if (!inside && ((ax > x1 && bx > x1) || (ax < x0 && bx < x0) || (az > z1 && bz > z1) || (az < z0 && bz < z0))) { on = false; ax = bx; az = bz; continue; }
          if (!on) ctx.moveTo(ax, az);
          ctx.lineTo(bx, bz); on = true; ax = bx; az = bz;
        }
      });
      ctx.strokeStyle = pass ? 'rgba(255,225,245,.9)' : 'rgba(255,95,162,.5)';
      ctx.lineWidth = lw;
      ctx.stroke();
    }
    drawUnder?.(ctx, k);
    ctx.restore();

  }

  // street names when zoomed in (each frame: a name painted into a tile would be cut at its edge; their widths kept)
  const widths = new Map();
  function names() {
    const [vx0, vz0] = toWorld(0, 0), [vx1, vz1] = toWorld(W, H);
    if (k > 0.55) {
      ctx.font = '600 11px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillStyle = '#ffd45e'; ctx.strokeStyle = '#160735'; ctx.lineWidth = 3; ctx.lineJoin = 'round';   // (no spikes on the letters)
      const used = new Set(), taken = [];
      eachRoad((r, b) => {
        const name = r.label ?? r.name;                  // the street's own name (tools/bake/street_labels.py)
        if (!name || PATH.has(r.type) || used.has(name) || r.name.includes('juurdepääsutee')) return;
        if (b[0] > vx1 || b[1] < vx0 || b[2] > vz1 || b[3] < vz0) return;
        const m = r.pts[r.pts.length >> 1];
        const px = (m[0] - cx) * k + W / 2, py = (m[1] - cz) * k + H / 2;
        if (px < 30 || px > W - 30 || py < 50 || py > H - 12) return;
        let hw = widths.get(name);
        if (hw === undefined) { hw = ctx.measureText(name).width / 2 + 6; widths.set(name, hw); }
        if (taken.some((t) => Math.abs(t[0] - px) < t[2] + hw && Math.abs(t[1] - py) < 16)) return;
        taken.push([px, py, hw]);
        used.add(name);
        ctx.strokeText(name, px, py); ctx.fillText(name, px, py);
      });
    }
  }

  function draw() {
    dirty = false;
    if (!open) return;
    const t0 = performance.now(), busy = t0 < busyTill;
    // (a zoom ended, or went far past the tiles' own: a new level, the present one kept under it until it covers)
    if (!lv) lv = level(k);
    else if (lv.k !== k && (!busy || k / lv.k < 0.5 || k / lv.k > 2.5)) {
      if (!old || covered(lv)) { drop(old); old = lv; } else drop(lv);
      lv = level(k);
    }
    const more = fill(t0);
    if (old && covered(lv)) { drop(old); old = null; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#160735';
    ctx.fillRect(0, 0, W, H);
    const b0 = performance.now();
    if (old) blit(old);
    blit(lv);
    tally.blit += performance.now() - b0; tally.frames++;
    ctx.imageSmoothingEnabled = true;
    if (k > 0.55) names();
    tally.all += performance.now() - t0;
    if (more) redraw();
    else if (lv.k !== k) { clearTimeout(settle); settle = setTimeout(redraw, Math.max(20, busyTill - performance.now() + 20)); }

    // home and car markers
    const mark = (x, z, fn) => { ctx.save(); ctx.translate((x - cx) * k + W / 2, (z - cz) * k + H / 2); fn(); ctx.restore(); };
    const s = world.meta.start;
    mark(s.x, s.z, () => {
      ctx.fillStyle = '#ff2bd6'; ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(0, -9); ctx.lineTo(9, 0); ctx.lineTo(6, 0); ctx.lineTo(6, 8); ctx.lineTo(-6, 8); ctx.lineTo(-6, 0); ctx.lineTo(-9, 0); ctx.closePath();
      ctx.fill(); ctx.stroke();
    });
    drawSpots(mark);
    drawOver?.(ctx, mark, k);
    if (car) mark(car.x, car.z, () => {
      ctx.rotate(car.yaw);
      ctx.fillStyle = '#ffd45e'; ctx.strokeStyle = '#160735'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, -14); ctx.lineTo(9, 10); ctx.lineTo(0, 5); ctx.lineTo(-9, 10); ctx.closePath();
      ctx.stroke(); ctx.fill();
    });
  }

  // a spot's ring and star with its glow, painted once (a glow drawn each time is slow on a phone)
  const STAR = 32, stars = [];
  function starOf(big) {
    const sd = Math.ceil(dpr);
    if (stars[+big]?.sd === sd) return stars[+big];
    const c = document.createElement('canvas'), x = c.getContext('2d');
    c.width = c.height = STAR * 2 * sd; c.sd = sd;
    x.scale(sd, sd); x.translate(STAR, STAR);
    const r = big ? 13 : 10;
    x.shadowColor = '#ff2bd6'; x.shadowBlur = (big ? 14 : 8) * sd;
    x.beginPath(); x.arc(0, 0, r, 0, Math.PI * 2);
    x.fillStyle = big ? '#ff2bd6' : '#160735'; x.fill();
    x.shadowBlur = 0;
    x.lineWidth = 2.5; x.strokeStyle = '#ffd45e'; x.stroke();
    x.beginPath();                                    // a five-pointed star
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + (i * Math.PI) / 5, q = (i % 2 ? 0.42 : 1) * r * 0.62;
      if (i) x.lineTo(Math.cos(a) * q, Math.sin(a) * q); else x.moveTo(Math.cos(a) * q, Math.sin(a) * q);
    }
    x.closePath(); x.fillStyle = big ? '#fff' : '#ffd45e'; x.fill();
    return (stars[+big] = c);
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
      const im = starOf(big);
      ctx.drawImage(im, px - STAR, py - STAR, STAR * 2, STAR * 2);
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
  const moving = () => { busyTill = performance.now() + 150; };
  const zoomAt = (px, py, f) => {
    moving();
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
      if (moved > 6) { moving(); cx -= (q[0] - p[0]) / k; cz -= (q[1] - p[1]) / k; clamp(); redraw(); if (hot) { hot = null; showCard(picked, true); } }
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
    if (maxD > NEAR) eachRoad(one);
    else { const B = boxes.list; for (const q of roadsBy(x, z)) one(roads[q], boxAt(B, 4 * q)); if (far) each(far, one); }
    // (and the full roads of the loaded map squares that bring their own: src/world/data.js sv files)
    for (const sq of world.vecSectors?.() || []) if (x > sq.x0 - best && x < sq.x1 + best && z > sq.z0 - best && z < sq.z1 + best) for (const r of sq.vec.roads) one(r, null);
    return hit;
  }

  return {
    nearestRoad, tally,
    get isOpen() { return open; },
    redraw() { if (open) redraw(); },
    // the map opens on the car, at about 2.4 km across the short side (Martin, 19 Dec 2026: "when i open the map, center
    // it to where i am"; it was centred between the car and every other player, so with players across town it opened
    // somewhere else, zoomed far out). Other players are on it as before, a drag away.
    show(c) {
      car = c; open = true;
      farRoads(); askUnder();
      root.classList.remove('hidden');
      resize();
      cx = c.x; cz = c.z; k = Math.max(kMin, Math.min(W, H) / 2400);
      clamp(); pts.clear(); redraw();
    },
    focus(x, z) { cx = x; cz = z; k = Math.max(k, 0.6); clamp(); redraw(); },
    hide() { open = false; pts.clear(); hot = null; onCard = false; clearTimeout(lose); showCard(null); root.classList.add('hidden'); far = null; drop(lv); drop(old); lv = old = null; for (const c of pool) c.width = c.height = 0; pool.length = 0; clearTimeout(settle); },
  };
}
