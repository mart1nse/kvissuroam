import { setText } from './settext.js';
import { speedKmh, stickAt } from './cars/physics.js';
import { roadBoxes } from './world/roadnear.js';

const $ = (s) => document.querySelector(s);

// The tyre icons (Martin 2026-11-23): the tread seen from the front. Road: a wide tyre with straight
// grooves. Gravel: a narrower one with chunky staggered blocks.
export function tyreIcon(kind) {
  if (kind === 'gravel') {
    let b = '';
    for (let r = 0; r < 5; r++) for (let c = 0; c < 2; c++) b += `<rect x="${(r % 2 ? 8.6 : 7.6) + c * 4.2}" y="${3.3 + r * 3.6}" width="2.8" height="2.4" rx=".5"/>`;
    return `<svg viewBox="0 0 24 24" aria-hidden="true"><rect class="t" x="6.2" y="1.6" width="11.6" height="20.8" rx="3.2"/><g class="b">${b}</g></svg>`;
  }
  return `<svg viewBox="0 0 24 24" aria-hidden="true"><rect class="t" x="4.6" y="1.6" width="14.8" height="20.8" rx="3"/><path class="g" d="M9.6 3.2v17.6M14.4 3.2v17.6"/></svg>`;
}

export function createHud(world) {
  const elSpeed = $('#speed'), elGear = $('#gear'), elStreet = $('#street');
  const elName = $('#carname'), elToast = $('#toast'), elTyre = $('#tyre'), elNote = $('#flipnote');
  const map = $('#minimap');
  const ctx = map.getContext('2d');
  let tyreNag = null;
  let spec = null, noteTimer = 0, toastTimer = 0, streetTimer = 0, lastStreet = '';
  let overlay = null;
  const face = $('#dial .face'), needle = $('#needle'), tach = $('#tach');
  let dialMax = 8000, dialRed = 7000, needleShown = -999, needleV = 0, needleDrawn = -999, needleHot = false;
  let dialMin = 0, dialKw = false, needleChg = false, kwText = null, kwShown = null;

  // The round rev counter: 270 degrees from bottom left round to bottom right, numbers in thousands,
  // red from the rev limiter on.
  // An electric car has one gear, so its revs would only be its speed again: its dial is a power meter
  // (Martin 2026-11-25), the kW the battery is giving, with a green stretch below 0 for what slowing puts
  // back (as far as engine.regenKw) and the figure itself under the speed.
  const SWEEP = 270, A0 = -135;
  const ang = (v) => A0 + SWEEP * Math.min(1, Math.max(0, (v - dialMin) / (dialMax - dialMin)));
  function buildDial(e) {
    dialKw = e.type === 'ev';
    let step, red;
    if (dialKw) {
      const lo = e.regenKw || 0;
      step = [10, 20, 50, 100, 200, 500].find((s) => Math.ceil(e.maxPowerKw / s) + Math.ceil(lo / s) <= 8) || 1000;
      dialMin = -Math.ceil(lo / step) * step;
      dialMax = Math.ceil(e.maxPowerKw / step) * step;
      red = dialRed = Infinity;
    } else {
      red = e.redline;
      step = red > 10000 ? 2000 : 1000;
      dialRed = red; dialMin = 0;
      dialMax = Math.ceil((red + 1) / step) * step;
      if (dialMax - red < step * 0.6) dialMax += step;     // always a clear stretch of red past the limiter
    }
    const pt = (a, r) => { const t = (a * Math.PI) / 180; return [(Math.sin(t) * r).toFixed(2), (-Math.cos(t) * r).toFixed(2)]; };
    const arc = (a0, a1, r) => { const [x0, y0] = pt(a0, r), [x1, y1] = pt(a1, r); return `M${x0} ${y0}A${r} ${r} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`; };
    let svg = `<path class="ring" d="${arc(A0, A0 + SWEEP, 92)}"/>`;
    if (!dialKw) svg += `<path class="red" d="${arc(ang(red), A0 + SWEEP, 87.5)}"/>`;
    else if (dialMin < 0) svg += `<path class="chg" d="${arc(A0, ang(0), 87.5)}"/>`;
    const minor = step / 4, n = Math.round((dialMax - dialMin) / minor);
    for (let i = 0; i <= n; i++) {
      const v = dialMin + i * minor, major = i % 4 === 0, mid = !major && i % 2 === 0;
      const [x0, y0] = pt(ang(v), 92), [x1, y1] = pt(ang(v), major ? 78 : mid ? 84 : 87);
      svg += `<line class="tick" x1="${x0}" y1="${y0}" x2="${x1}" y2="${y1}" stroke-width="${major ? 3.2 : mid ? 2 : 1.3}"/>`;
      if (major) {
        const [tx, ty] = pt(ang(v), dialKw ? 64 : 66);
        svg += `<text x="${tx}" y="${ty}"${v >= red ? ' class="hot"' : v < 0 ? ' class="chg"' : dialKw ? ' class="kws"' : ''}>${dialKw ? Math.abs(v) : v / 1000}</text>`;
      }
    }
    svg += dialKw ? `<text class="kw" x="0" y="46">0 kW</text>` : `<text class="x1000" x="0" y="45">×1000 RPM</text>`;
    face.innerHTML = svg;
    kwText = dialKw ? face.querySelector('.kw') : null; kwShown = null;
    // (an electric car's tach says kW and no "km/h" under the speed: Martin 26 Nov 2026, first for the Rocket,
    // then "remove kmh for other electrics too"; the kW stands where the km/h was. src/style.css #tach.kw)
    tach?.classList.toggle('kw', dialKw);
    needleShown = -999;
  }            // extra drawing in world coordinates (race track, other players)

  // the streets about the car, for the street label and the small map: looked for again once it has gone 60 m (src/world/roadnear.js; a grid
  // of every piece of every street of the city was 4 MB of a Tallinn page, 28 Dec 2026). The map's circle ends 213 m from the car (1.25 of its
  // 170 m); half of the widest street more, an airfield's runway of 81 m
  // (the map below is drawn with plain loops: 225 text keys and a small function call per road point, sixteen times a second, were 100 MB
  // of garbage a lap, 22 Nov 2026)
  const roads = world.vectors.roads, boxes = roadBoxes(roads), SHOWN = 255, GONE = 60, about = [];
  let aboutX = Infinity, aboutZ = 0;
  const lookAbout = (x, z) => {
    if (Math.abs(x - aboutX) <= GONE && Math.abs(z - aboutZ) <= GONE) return;
    aboutX = x; aboutZ = z;
    boxes.near(x, z, SHOWN + GONE, about);
  };

  const seenOwn = new Set();
  const waterPolys = [];
  for (const w of world.vectors.water) {
    for (const p of w.polys) {
      let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
      for (const [x, z] of p.outer) { minX = Math.min(minX, x); maxX = Math.max(maxX, x); minZ = Math.min(minZ, z); maxZ = Math.max(maxZ, z); }
      waterPolys.push({ outer: p.outer, sea: !!w.river, holes: w.river ? p.holes || [] : [], minX, maxX, minZ, maxZ });
    }
  }

  function streetAt(x, z) {
    let best = 14, name = '';
    lookAbout(x, z);
    const B = boxes.list;
    for (let k = 0; k < about.length; k++) {
      const b = 4 * about[k], road = roads[about[k]], far = best + road.w / 2;
      if (B[b] > x + far || B[b + 1] < x - far || B[b + 2] > z + far || B[b + 3] < z - far) continue;
      if (!(road.label ?? road.name)) continue;            // (a yard road the street map does not name: label '')
      const p = road.pts;
      for (let i = 0; i + 1 < p.length; i++) {
        const x0 = p[i][0], z0 = p[i][1], dx = p[i + 1][0] - x0, dz = p[i + 1][1] - z0;
        const t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1)));
        const d = Math.hypot(x - x0 - dx * t, z - z0 - dz * t) - road.w / 2;
        if (d < best) { best = d; name = road.label ?? road.name; }
      }
    }
    // the roads of map squares that brought their own (src/world/data.js sv files), in the square the car is on
    for (const sq of world.vecSectors?.() || []) {
      if (x < sq.x0 - 15 || x > sq.x1 + 15 || z < sq.z0 - 15 || z > sq.z1 + 15) continue;
      for (const road of sq.vec.roads) {
        if (!(road.label ?? road.name)) continue;
        const p = road.pts;
        for (let i = 0; i + 1 < p.length; i++) {
          const x0 = p[i][0], z0 = p[i][1], dx = p[i + 1][0] - x0, dz = p[i + 1][1] - z0;
          if (Math.min(x0, x0 + dx) > x + best + road.w || Math.max(x0, x0 + dx) < x - best - road.w || Math.min(z0, z0 + dz) > z + best + road.w || Math.max(z0, z0 + dz) < z - best - road.w) continue;
          const t = Math.max(0, Math.min(1, ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1)));
          const d = Math.hypot(x - x0 - dx * t, z - z0 - dz * t) - road.w / 2;
          if (d < best) { best = d; name = road.label ?? road.name; }
        }
      }
    }
    return name;
  }

  const trace = (pts) => { ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); };
  function drawMap(car) {
    const n = map.width, R = n / 2, scale = R / 170;    // 170 m radius, heading up
    const x0 = car.x - SHOWN, x1 = car.x + SHOWN, z0 = car.z - SHOWN, z1 = car.z + SHOWN;
    ctx.clearRect(0, 0, n, n);
    ctx.save();
    ctx.beginPath(); ctx.arc(R, R, R, 0, 7); ctx.clip();
    ctx.fillStyle = 'rgba(24,8,56,.78)';
    ctx.fillRect(0, 0, n, n);
    ctx.translate(R, R * 1.25);
    ctx.rotate(-car.yaw);
    ctx.scale(scale, scale);
    ctx.translate(-car.x, -car.z);
    ctx.fillStyle = 'rgba(47,160,255,.85)';
    // (one shape for all the pieces near the car: the sea comes in squares, tools/bake/sea.py, and pieces filled one by
    // one would show their seams; its islands are holes)
    for (const sea of [true, false]) {
      ctx.beginPath();
      for (const p of waterPolys) {
        if (p.sea !== sea || p.minX > x1 || p.maxX < x0 || p.minZ > z1 || p.maxZ < z0) continue;
        trace(p.outer);
        ctx.closePath();
        for (const h of p.holes) { trace(h); ctx.closePath(); }
      }
      ctx.fill(sea ? 'evenodd' : 'nonzero');
    }
    ctx.lineCap = 'round';
    lookAbout(car.x, car.z);
    const B = boxes.list;
    const draw = (r) => {
      const path = r.type === 'Rada' || r.type === 'Kergliiklustee';
      ctx.strokeStyle = path ? 'rgba(255,95,162,.45)' : 'rgba(255,225,245,.92)';
      ctx.lineWidth = Math.max(r.w, path ? 2 : 5);
      ctx.beginPath();
      trace(r.pts);
      ctx.stroke();
    };
    for (let k = 0; k < about.length; k++) { const b = 4 * about[k]; if (B[b] <= x1 && B[b + 1] >= x0 && B[b + 2] <= z1 && B[b + 3] >= z0) draw(roads[about[k]]); }
    // map squares with their own roads (src/world/data.js sv files): a road crossing two squares is in
    // both, drawn once (by its id)
    const own = world.vecSectors?.();
    if (own && own.size) {
      seenOwn.clear();
      for (const sq of own) {
        if (sq.x0 > x1 || sq.x1 < x0 || sq.z0 > z1 || sq.z1 < z0) continue;
        for (const r of sq.vec.roads) if (!seenOwn.has(r.id)) { seenOwn.add(r.id); draw(r); }
      }
    }
    // map edge
    ctx.strokeStyle = '#2ff3ff'; ctx.lineWidth = 4;
    ctx.beginPath();
    trace(world.meta.boundary);
    ctx.stroke();
    overlay?.(ctx, scale, car);
    ctx.restore();
    // car marker
    ctx.fillStyle = car.mark || '#ffd45e';      // (spectating: the watched player's colour)
    ctx.beginPath();
    ctx.moveTo(R, R * 1.25 - 13); ctx.lineTo(R + 8, R * 1.25 + 9); ctx.lineTo(R, R * 1.25 + 4); ctx.lineTo(R - 8, R * 1.25 + 9);
    ctx.closePath(); ctx.fill();
    // north: the map turns with the car, so an N with a thin white needle rides round the rim
    const na = -car.yaw, nx = Math.sin(na), ny = -Math.cos(na);
    ctx.save();
    ctx.translate(R + nx * (R - 40), R + ny * (R - 40));
    ctx.fillStyle = '#fff'; ctx.strokeStyle = '#160735'; ctx.lineWidth = 7; ctx.lineJoin = 'round';
    ctx.font = '900 40px system-ui, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.strokeText('N', 0, 2); ctx.fillText('N', 0, 2);
    ctx.rotate(na);
    ctx.fillStyle = '#fff'; ctx.lineWidth = 3;      // a very narrow white needle, unlike the players' arrows
    ctx.beginPath(); ctx.moveTo(0, -40); ctx.lineTo(3.5, -21); ctx.lineTo(-3.5, -21); ctx.closePath();
    ctx.stroke(); ctx.fill();
    ctx.restore();
  }

  return {
    setOverlay(fn) { overlay = fn; },
    setTyres(kind) {
      if (!elTyre) return;
      elTyre.innerHTML = tyreIcon(kind);
      elTyre.className = (kind === 'gravel' ? 'gravel' : 'road') + (tyreNag ? ' nag' : '');
      elTyre.setAttribute('aria-label', kind === 'gravel' ? 'Gravel tyres: change to road tyres' : 'Road tyres: change to gravel tyres');
    },
    // the tyre icon pulses while the tyres on are not the ground's (a rallycross lap, Martin 10 Dec 2026), its ring in
    // the colour of the tyres wanted: null stops it. Only a class: the pulse is CSS transform and opacity alone.
    nagTyres(want) {
      tyreNag = want || null;
      if (!elTyre) return;
      elTyre.classList.toggle('nag', !!tyreNag);
      if (tyreNag) elTyre.dataset.want = tyreNag; else delete elTyre.dataset.want;
    },
    setCar(s) { spec = s; elName.textContent = s.name.toUpperCase(); buildDial(s.engine); },
    // (small: a quick note in smaller letters, such as FLIP pressed where it does nothing, Martin 27 Nov)
    // (jump: in cyan, not the warnings' yellow, Martin 30 Nov: the ERM roof's jump distance)
    toast(text, ms = 3200, { small = false, jump = false } = {}) {
      // (clear below the Raadi stage's time panel at the top middle: it grows a line for its messages, and the
      // penalty note sat over it; Martin 23 Nov: "leaving off the track a touch lower")
      // (a small note goes below the timed lap's panel too, clear of its checkpoint line)
      // (the velodrome's lap panel the same, Martin 3 Dec 2026: "all the notification texts about penalties etc are behind
      // the lap time part. move them down a bit")
      const panel = !document.body.classList.contains('touch') && document.querySelector(small ? ':is(#stage, #lap, #velo):not(.hidden)' : ':is(#stage, #velo):not(.hidden)');
      // (and room for that line when it is not there yet: a penalty puts it up in the same moment)
      const below = panel?.offsetParent ? panel.getBoundingClientRect().bottom + (panel.id === 'lap' ? 8 : 12 + (panel.querySelector('.msg')?.textContent ? 0 : 28)) : 0;
      // (and below the stage's split pill while it shows there, 30 Nov)
      const pill = panel && (panel.id === 'stage' || panel.id === 'velo') && document.querySelector(`#${panel.id}split:not(.hidden)`);
      let under = pill ? Math.max(below, pill.getBoundingClientRect().bottom + 8) : below;
      // (and below BACK TO STAGE START while it shows under the panel, on phones too: at a finish the stage time sat
      // over it, Martin 30 Nov)
      // (and below the timed lap's split pill while it shows: at a lap's end the lap's toast and TRACK LIMITS sat on it,
      // Martin 19 Dec 2026: "over lapping texts at lap end")
      const lsplit = !document.body.classList.contains('touch') && document.querySelector('#lap:not(.hidden)') && document.querySelector('#lapsplit:not(.hidden)');
      if (lsplit) under = Math.max(under, lsplit.getBoundingClientRect().bottom + 8);
      // (and on a computer every message goes below a lap's clock panel and the rows of track and city buttons: somebody's
      // record lay behind both, half of it unreadable; Martin 30 Dec 2026: "on desktop perhaps move this a bit lower")
      if (!small && !jump && !document.body.classList.contains('touch')) {
        let low = 0;
        for (const p of document.querySelectorAll(':is(#lap, #rxlap):not(.hidden)')) if (p.offsetParent) low = Math.max(low, p.getBoundingClientRect().bottom);
        const row = low && document.querySelector('#trackpills');
        if (row?.offsetParent) low = Math.max(low, row.getBoundingClientRect().bottom);
        if (low) under = Math.max(under, low + 12);
        // (and below another city's news while it shows there, src/recnote.js)
        const news = low && document.querySelector('#recnote.on');
        if (news) under = Math.max(under, news.getBoundingClientRect().bottom + 8);
      }
      const again = document.querySelector('#stageagain:not(.hidden)');
      if (again) under = Math.max(under, again.getBoundingClientRect().bottom + 6);
      const touch = document.body.classList.contains('touch');
      elToast.style.top = under > innerHeight * (touch ? 0.34 : 0.16) ? `${Math.round(under)}px` : '';
      elToast.textContent = text;
      elToast.classList.toggle('small', small);
      elToast.classList.toggle('jump', jump);
      elToast.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => elToast.classList.remove('show'), ms);
    },
    // a message taken down early, if it is still the one showing (its first words)
    // A quick note just above the rev counter, in a dark pill as the other short messages (FLIP pressed where it does
    // nothing: Martin 27 Nov, "move the no flip during timed lap ... above the tach, also take the design language of
    // some other message")
    note(text, ms = 1600) {
      if (!elNote) return;
      elNote.textContent = text;
      elNote.classList.add('show');
      clearTimeout(noteTimer);
      noteTimer = setTimeout(() => elNote.classList.remove('show'), ms);
    },
    untoast(start) { if (elToast.textContent.startsWith(start)) { clearTimeout(toastTimer); elToast.classList.remove('show'); } },
    // The needle moves every frame (the numbers only a few times a second), eased like a real needle
    // with a little mass, so the limiter bounce and the shifts sweep instead of jumping.
    needle(car, dt) {
      const want = ang(dialKw ? car.kw || 0 : car.rpm || 0);
      if (needleShown < -900) { needleShown = want; needleV = 0; }
      // (a critically damped spring, about 50 ms to settle)
      const w = 38, n = Math.ceil(Math.min(dt, 0.1) * 240), h = Math.min(dt, 0.1) / n;
      for (let i = 0; i < n; i++) {
        needleV += (-w * w * (needleShown - want) - 2 * w * needleV) * h;
        needleShown += needleV * h;
      }
      if (Math.abs(needleShown - needleDrawn) > 0.05) {
        needleDrawn = needleShown;
        needle.style.transform = `rotate(${needleShown.toFixed(2)}deg)`;
      }
      const hot = !dialKw && (car.rpm || 0) >= dialRed - 50;
      if (hot !== needleHot) { needleHot = hot; needle.classList.toggle('hot', hot); }
      // (an electric car's needle turns green while the battery is taking power back)
      const chg = dialKw && (car.kw || 0) < (needleChg ? -0.5 : -1.5);
      if (chg !== needleChg) { needleChg = chg; needle.classList.toggle('chg', chg); }
    },
    update(car) {
      setText(elSpeed, Math.round(speedKmh(car)));
      const ev = spec.engine.type === 'ev';
      // (M: a gear picked by hand with A / Z, held until the shift point)
      // (the drag strip's gearbox, src/race/drag.js, and the options' MANUAL gearbox, car.hand: the lever's place, N among them)
      setText(elGear, car.stick || car.hand ? String(stickAt(car)) : car.reversing ? 'R' : ev ? 'D' : `${car.manual ? 'M' : 'D'}${car.gear}`);
      if (kwText) {
        const kw = Math.round(car.kw || 0);
        if (kw !== kwShown) { kwShown = kw; kwText.textContent = `${kw < 0 ? '\u2212' + -kw : kw} kW`; }
      }
      if (--streetTimer <= 0) {
        streetTimer = 5;
        const name = streetAt(car.x, car.z);
        if (name !== lastStreet) { lastStreet = name; elStreet.textContent = name; }
        drawMap(car);
      }
    },
  };
}
