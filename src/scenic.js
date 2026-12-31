// Where a camera stands best round the car just now: the drone's 0 (src/drone.js; Martin, 31 Dec 2026: "clicking 0 puts you in drone mode that is locked and car is
// freely drivable in that scene. the 0 drone shot will always be some very picturuesque stunning shot. moreoften thsat not try to find a long shot with high zooml far
// away, that gives some nice foregroudn and background").
//
// It knows no place by name. The land round the car is laid out as squares of 3 m (ground, house, crown, bridge, water, each worked out when a line of sight first
// comes by), lines go out from the car every way and at a few slopes, and where one runs free a camera could stand. The most promising are then looked through
// as a photographer would, a coarse picture of 24 by 13 points each: the car free to see and the road round it, leaves or a wall near by at the picture's sides,
// something at several distances behind, some sky, water, a landmark, the low sun ahead. The best few are drawn lots for, so another press is another picture.
// All of it is plain arithmetic in steps (a generator). It cannot know everything that stands there (a Christmas tree, a column, a café's roof), so the best few are
// then really drawn, 192 by 108 dots each, while the screen is dark (createProbe): how much of the car shows, how much stands before it, how much there is to see.
import * as THREE from 'three';

const CELL = 3, N = 232, HALF = N * CELL / 2;      // the squares: 696 m across, the car in the middle
const OPEN = 0, HOUSE = 1, TREE = 2, DECK = 3, WATER = 4;
const WAYS = 72, SLOPES = [0.02, 0.055, 0.1, 0.17, 0.27, 0.42];
const FAR = [18, 28, 42, 60, 80, 105, 130, 155, 185];
const LOOKS = 26, PW = 24, PH = 13, ASPECT = 16 / 9;
const LONG = 0.8;                                  // how often it is a long lens from far off
const bell = (x, at, wide) => Math.exp(-(((x - at) / wide) ** 2));
const ramp = (x, a, b) => Math.max(0, Math.min(1, (x - a) / (b - a)));

// o: { world, t0: the tangent of half the drone's own view up and down, sun(): a vector towards the sun, sees(): how far the haze lets one see (m), marks(): the city's sights, [{ x, z }] }
export function createScout(o) {
  const { world, t0 } = o;
  let top = null, low = null, ground = null, kind = null, x0 = 0, z0 = 0;
  const shut = [];                                 // places that turned out to be behind something
  const last = [];                                 // the shots of late, not taken again at once

  function lay(c) {
    const i = c % N, j = (c - i) / N, x = x0 + (i + 0.5) * CELL, z = z0 + (j + 0.5) * CELL, g = world.heightAt(x, z), k0 = kind[c];
    let k = OPEN, t = g, l = g;
    if (k0 === TREE) { k = TREE; t = top[c]; l = low[c]; }
    ground[c] = g;
    if (!world.ready(x, z)) { kind[c] = OPEN; top[c] = low[c] = g; return; }
    if (world.sdfAt(x, z) < 0.3) {
      const r = world.roofAt(x, z);
      if (r > g + 1.5) { k = HOUSE; t = Math.max(r, k === TREE ? t : r); l = g; } else if (k === OPEN) { t = g + 2.2; k = HOUSE; }
    }
    if (k === OPEN) {
      const d = world.topAt(x, z);
      if (d > g + 2) { k = DECK; t = d + 1; l = d - 1.4; } else if (world.surfaceAt(x, z) === 4) { k = WATER; const w = world.waterLevelAt ? world.waterLevelAt(x, z) : g; if (w > g) ground[c] = t = l = w; }
    }
    kind[c] = k; top[c] = t; low[c] = l;
  }
  const at = (x, z) => {
    const i = Math.floor((x - x0) / CELL), j = Math.floor((z - z0) / CELL);
    if (i < 0 || j < 0 || i >= N || j >= N) return -1;
    const c = j * N + i;
    if (ground[c] !== ground[c]) lay(c);
    return c;
  };
  // What a line meets first at height y over a square: 0 nothing
  const meets = (c, y) => y < ground[c] ? 5 : kind[c] !== OPEN && kind[c] !== WATER && y < top[c] && y > low[c] - (kind[c] === HOUSE ? 99 : 0) ? kind[c] : 0;

  // Whether b is free to see from a (its last few metres are its own)
  function sees(ax, ay, az, bx, by, bz) {
    const dx = bx - ax, dy = by - ay, dz = bz - az, d = Math.sqrt(dx * dx + dz * dz), n = Math.ceil(d / 2);
    for (let i = 1; i < n; i++) {
      const f = i / n;
      if (d * (1 - f) < 3) break;
      const c = at(ax + dx * f, az + dz * f);
      if (c < 0 || meets(c, ay + dy * f)) return false;
    }
    return true;
  }

  // The road the car may take from here: some points round it
  function roads(car) {
    const list = [];
    for (let r = 12; r <= 36; r += 12) for (let k = 0; k < 12; k++) {
      const a = car.yaw + k * Math.PI / 6, x = car.x + Math.sin(a) * r, z = car.z - Math.cos(a) * r, s = world.surfaceAt(x, z);
      if (world.ready(x, z) && s > 0 && s < 4 && world.sdfAt(x, z) > 1) list.push([x, world.heightAt(x, z) + 0.8, z, k === 0 ? 2 : 1]);
    }
    return list;
  }

  // The camera's look so that the car stands at sx, sy of its picture (-1 to 1)
  function aim(s, car) {
    const dx = car.x - s.x, dz = car.z - s.z, d = Math.sqrt(dx * dx + dz * dz), th = t0 / s.lens;
    s.yaw = Math.atan2(dx, -dz) - Math.atan(s.sx * th * ASPECT);
    s.tilt = Math.atan2(car.y + 0.7 - s.y, d) - Math.atan(s.sy * th);
    s.dist = d; s.heading = car.yaw;
    return s;
  }

  // One look through a camera that could stand there
  function judge(s, car, road, reach, sun, marks, long) {
    let w = 0, seen = 0;
    for (const [x, y, z, m] of road) { w += m; if (sees(s.x, s.y, s.z, x, y, z)) seen += m; }
    const free = w ? seen / w : 0.5;
    // how wide the picture is where the car stands (m): a long lens has the car large enough and room for it to drive
    const wide = long ? 17 + Math.random() * 14 + s.d * 0.05 : 15 + s.d * 0.65;
    s.lens = Math.max(0.8, Math.min(16, t0 * s.d * ASPECT * 2 / wide));
    // (the car on the third it drives away from, low in the picture)
    const right = Math.sin(car.yaw) * Math.cos(s.a) + Math.cos(car.yaw) * Math.sin(s.a);
    s.sx = Math.abs(right) < 0.2 ? (Math.random() < 0.5 ? -0.12 : 0.12) : right > 0 ? -0.25 : 0.25;    // (clear of the dials in the corners)
    s.sy = -0.24;
    aim(s, car);
    // a landmark that stands behind: the lens a little wider and the look towards it, if that brings it in
    let mark = 0;
    for (const m of marks) {
      const dx = m.x - s.x, dz = m.z - s.z, d = Math.sqrt(dx * dx + dz * dz);
      if (d < s.d * 0.8 || d > reach * 1.1) continue;
      let off = Math.atan2(dx, -dz) - Math.atan2(car.x - s.x, -(car.z - s.z));
      off = Math.abs(Math.atan2(Math.sin(off), Math.cos(off)));
      const half = Math.atan(t0 / s.lens * ASPECT);
      if (off < half * 1.7) { mark = 1; if (off > half) s.lens /= 1.25; aim(s, car); break; }
    }
    // the picture, point by point
    const th = t0 / s.lens, cy = Math.cos(s.yaw), sy = Math.sin(s.yaw), ct = Math.cos(s.tilt), st = Math.sin(s.tilt);
    let sky = 0, near = 0, wall = 0, blot = 0, water = 0, behind = 0, plain = 0, green = 0, house = 0, bare = 0, n = 0, sum = 0, sq = 0;
    for (let j = 0; j < PH; j++) for (let i = 0; i < PW; i++) {
      const u = (i + 0.5) / PW * 2 - 1, v = 1 - (j + 0.5) / PH * 2, a = u * th * ASPECT, b = v * th;
      const fw = ct - st * b, dy = st + ct * b, dx = sy * fw + cy * a, dz = -cy * fw + sy * a, h = Math.sqrt(dx * dx + dz * dz);
      const ux = dx / h, uz = dz / h, uy = dy / h;
      let t = 1.5, k = 0;
      while (t < reach) {
        const c = at(s.x + ux * t, s.z + uz * t);
        if (c < 0) break;
        k = meets(c, s.y + uy * t);
        if (k) { if (k === 5 && kind[c] === WATER) k = 6; break; }
        t += Math.max(1.6, t * 0.016);
      }
      if (!k) { sky++; continue; }
      const inMid = Math.abs(u - s.sx) < 0.42 && Math.abs(v - s.sy) < 0.3;
      if (k !== 5 && k !== 6 && t < s.d * 0.72) { if (inMid) blot++; else if (k === HOUSE) wall++; else near++; continue; }
      if (k === 6) water++;
      if (k === 5 && t > s.d * 1.15) bare++;      // (empty ground behind the car: a look down on a car park)
      if (k === 5 || k === 6) continue;
      if (t > s.d) { behind++; if (k === HOUSE) house++; else green++; if (t < s.d + 12) plain++; const q = Math.log(t / s.d); n++; sum += q; sq += q * q; }
    }
    const all = PW * PH, deep = n > 6 ? Math.sqrt(Math.max(0, sq / n - (sum / n) ** 2)) : 0;
    sky /= all; near /= all; wall /= all; blot /= all; water /= all; behind /= all; plain /= all; bare /= all;
    const mixed = green + house ? 1 - Math.abs(green - house) / (green + house) : 0;
    // towards the sun, a little beside it: rims of light and long shadows coming at one
    let off = Math.atan2(sun.x, -sun.z) - s.yaw; off = Math.abs(Math.atan2(Math.sin(off), Math.cos(off)));
    const light = bell(off, 0.5, 0.75);
    s.score = 3.2 * free + 2.2 * bell(near + wall * 0.5, 0.17, 0.12) - 5 * ramp(near + wall, 0.36, 0.6) - 9 * blot - 1.5 * ramp(wall, 0.12, 0.35)
      + 1.4 * bell(sky, 0.24, 0.2) - 1.2 * ramp(sky, 0.5, 0.8) + 1.6 * ramp(deep, 0.05, 0.45) + 0.8 * ramp(behind, 0.05, 0.35) - 1.8 * ramp(plain, 0.25, 0.6)
      + 1.5 * ramp(water, 0.02, 0.15) + 0.5 * mixed + 1.5 * mark + 1.5 * light + (long ? 2.4 * ramp(s.d, 30, 90) - 2 * ramp(s.d, reach * 0.42, reach * 0.62) : 0.8 * bell(s.d, 30, 16)) - 2.5 * ramp(s.e, 0.14, 0.42) - 3 * ramp(bare, 0.12, 0.4);
    s.why = { free, near, wall, blot, sky, water, behind, plain, bare, deep, light, mark };
    return s;
  }

  // yield* find(car) in steps; the shot { x, y, z, yaw, tilt, lens, sx, sy, dist }, always one
  function* find(car) {
    top ||= new Float32Array(N * N); low ||= new Float32Array(N * N); ground ||= new Float32Array(N * N); kind ||= new Uint8Array(N * N);
    x0 = car.x - HALF; z0 = car.z - HALF; ground.fill(NaN); kind.fill(OPEN);
    const reach = Math.min(HALF - 10, Math.max(120, o.sees())), out = Math.min(FAR[FAR.length - 1], reach * 0.62), sun = o.sun(), marks = o.marks();
    yield* world.roofSteps(car.x, car.z, out);
    yield;
    // the crowns, each on the squares its middle part covers
    let some = 0;
    const crowns = [];
    world.treesIn(x0, z0, x0 + N * CELL, z0 + N * CELL, (s, i) => { crowns.push(s.trees, i * 6); });
    for (let q = 0; q < crowns.length; q += 2) {
      const T = crowns[q], i = crowns[q + 1], h = T[i + 3], r = Math.max(1, T[i + 4] * 0.45), t = T[i + 1] + h * 0.95, l = T[i + 1] + Math.max(h * 0.2, Math.min(2.2, h * 0.5));
      const a0 = Math.max(0, Math.floor((T[i] - r - x0) / CELL)), a1 = Math.min(N - 1, Math.floor((T[i] + r - x0) / CELL)), b0 = Math.max(0, Math.floor((T[i + 2] - r - z0) / CELL)), b1 = Math.min(N - 1, Math.floor((T[i + 2] + r - z0) / CELL));
      for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++) {
        const c = b * N + a;
        if (kind[c] !== TREE) { kind[c] = TREE; top[c] = t; low[c] = l; } else { if (t > top[c]) top[c] = t; if (l < low[c]) low[c] = l; }
      }
      if (++some % 2000 === 0) yield;
    }
    yield;
    const road = roads(car), eye = car.y + 0.9, long = Math.random() < LONG, turn = Math.random() * 7, list = [];
    for (let w = 0; w < WAYS; w++) {
      const a = turn + w * 2 * Math.PI / WAYS, ax = Math.sin(a), az = -Math.cos(a);
      let toSun = Math.atan2(sun.x, -sun.z) - a - Math.PI; toSun = Math.abs(Math.atan2(Math.sin(toSun), Math.cos(toSun)));
      for (const e of SLOPES) {
        let k = 0;
        for (let d = 4; d <= out && k < FAR.length; d += 2) {
          const x = car.x + ax * d, z = car.z + az * d, y = eye + e * d, c = at(x, z);
          if (c < 0 || (d > 5 && meets(c, y))) break;
          if (d < FAR[k]) continue;
          k++;
          const over = y - ground[c];
          // (it hangs clear of what is round it, at a height a drone would: over a hedge, under the haze's thin air)
          if (over < 2.3 || over > 45 || !world.ready(x, z) || world.sdfAt(x, z) < 1.5 || (kind[c] !== OPEN && kind[c] !== WATER)) continue;
          // (leaves or a wall a little ahead at either side: a foreground)
          let frame = 0;
          for (let q = -1; q <= 1; q += 2) for (let m = 6; m <= 14; m += 4) { const f = at(x - ax * m + az * q * m * 0.22, z - az * m - ax * q * m * 0.22); if (f >= 0 && meets(f, y)) { frame += 0.7; break; } }
          list.push({ x, y, z, a: a + Math.PI, d, e, first: (long ? 2 * ramp(d, 30, 120) : 1.5 * bell(d, 32, 20)) + bell(toSun, 0.5, 0.8) - 2 * ramp(e, 0.08, 0.35) + frame + Math.random() * 1.2 });
        }
      }
      if (w % 12 === 11) yield;
    }
    list.sort((p, q) => q.first - p.first);
    // (not all of them from one street's end)
    const pick = [];
    for (const s of list) {
      if (pick.length >= LOOKS) break;
      let close = 0;
      for (const p of pick) if ((p.x - s.x) ** 2 + (p.z - s.z) ** 2 < 24 * 24) close++;
      for (const l of last) if ((l.x - s.x) ** 2 + (l.z - s.z) ** 2 < 15 * 15) close = 9;
      for (let i = 0; i < shut.length; i += 2) if ((shut[i] - s.x) ** 2 + (shut[i + 1] - s.z) ** 2 < 8 * 8) close = 9;
      if (close < 2) pick.push(s);
    }
    for (const s of pick) { judge(s, car, road, reach, sun, marks, long && s.d > 38); yield; }
    pick.sort((p, q) => q.score - p.score);
    // drawn: seven of them, and on down the list while the car shows in none
    const shown = [];
    let good = 0;
    for (const s of pick) {
      if (shown.length >= (good ? 7 : 16)) break;
      const g = o.probe(s, 0.62 * s.dist);
      s.seen = g; shown.push(s);
      if (g.car > 0.55) good++;
      s.score = 0.6 * s.score + 7 * ramp(g.car, 0.15, 0.85) - 9 * ramp(g.near, 0.3, 0.6) - 4 * ramp(g.over, 0.12, 0.5) + 4 * ramp(g.spread, 0.05, 0.2) + 2.5 * bell(g.near, 0.15, 0.1) + 1.5 * ramp(g.colour, 0.08, 0.3) + ramp(g.apart, 0.05, 0.25) - 3 * ramp(0.2 - g.light, 0, 0.1);
      // (another picture than those of late: neither from there nor that way)
      for (const l of last) if ((l.x - s.x) ** 2 + (l.z - s.z) ** 2 < 30 * 30 || Math.cos(l.yaw - s.yaw) > 0.85) s.score -= 2;
      yield 'frame';
    }
    shown.sort((p, q) => q.score - p.score);
    let s = shown[0]?.seen.car > 0.2 ? shown[0] : shown[0]?.seen.spread < 0.001 ? pick[0] : null;     // (a page that draws nothing, a test's: by the squares alone)
    // (any of the best, if they are about as good)
    if (s) { const like = shown.filter((p) => p.score > s.score - 0.7).slice(0, 3); s = like[Math.floor(Math.random() * like.length)]; }
    // nowhere at all: over the car, as the drone itself begins
    else { s = { x: car.x - Math.sin(car.yaw) * 12, y: car.y + 14, z: car.z + Math.cos(car.yaw) * 12, lens: 1, sx: 0, sy: -0.2 }; aim(s, car); }
    last.push(s); if (last.length > 4) last.shift();
    return s;
  }
  // Looked at once more when all that stands near it is there (a place's walls may have been built only now): whether the car is hidden after all. Not taken again then.
  function hidden(s) {
    if (!s.seen) return false;
    const g = o.probe(s, 0.62 * s.dist), no = g.spread > 0.001 && (g.car < 0.3 || g.near > 0.75);
    if (no) { shut.push(s.x, s.z); if (shut.length > 60) shut.splice(0, 2); last.pop(); }
    return no;
  }
  return { find, aim, hidden };
}

// A shot really drawn, small. draw(cam): the scene as that camera sees it, into the picture that is set; car(): what is ours in it.
export function createProbe(renderer, t0, draw, car) {
  const W = 192, H = 108, bytes = new Uint8Array(W * H * 4), a = new Uint8Array(W * H * 4), b = new Uint8Array(W * H * 4);
  // (marked as the frame's own picture is, src/look.js: three.js draws into it with the programs that are there)
  const target = new THREE.WebGLRenderTarget(W, H, { depthBuffer: true, generateMipmaps: false });
  target.isXRRenderTarget = true;
  target.texture.colorSpace = renderer.outputColorSpace;
  target.texture.internalFormat = 'RGBA8';
  const cam = new THREE.PerspectiveCamera(55, ASPECT, 0.3, 2000);
  const take = (into) => {
    const was = renderer.getRenderTarget();
    try { renderer.setRenderTarget(target); renderer.clear(); draw(cam); renderer.readRenderTargetPixels(target, 0, 0, W, H, into); } finally { renderer.setRenderTarget(was); }
  };
  const other = (p, q, i) => Math.abs(p[i] - q[i]) + Math.abs(p[i + 1] - q[i + 1]) + Math.abs(p[i + 2] - q[i + 2]) > 12;
  return function probe(s, far) {
    cam.position.set(s.x, s.y, s.z); cam.rotation.set(s.tilt, -s.yaw, 0, 'YXZ');
    cam.fov = 2 * Math.atan(t0 / s.lens) * 180 / Math.PI; cam.near = 0.3; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    take(bytes);
    // without the car, and without all that is nearer than `far`: what differs is the car, and what stands before it
    const me = car(), on = me?.visible;
    if (me) me.visible = false;
    try { take(a); } finally { if (me) me.visible = on; }
    cam.near = far; cam.updateProjectionMatrix();
    take(b);
    let mine = 0, near = 0, over = 0, mid = 0, sum = 0, sq = 0, colour = 0, cl = 0, al = 0;
    const mx = (s.sx + 1) / 2 * W, my = (s.sy + 1) / 2 * H;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4, l = (bytes[i] * 0.3 + bytes[i + 1] * 0.59 + bytes[i + 2] * 0.11) / 255;
      sum += l; sq += l * l; colour += (Math.max(bytes[i], bytes[i + 1], bytes[i + 2]) - Math.min(bytes[i], bytes[i + 1], bytes[i + 2])) / 255;
      if (other(bytes, a, i)) { mine++; cl += l; al += (a[i] * 0.3 + a[i + 1] * 0.59 + a[i + 2] * 0.11) / 255; }
      const before = other(bytes, b, i);
      if (before && y > H * 0.3) near++;
      if (Math.abs(x - mx) < W * 0.2 && Math.abs(y - my) < H * 0.18) { mid++; if (before) over++; }
    }
    // (how large the car would be with nothing before it: its box as that camera sees it)
    const n = W * H, wide = 2 * s.dist * t0 / s.lens * ASPECT, side = Math.abs(Math.sin(s.yaw - s.heading)), size = (side * 4.4 + (1 - side) * 1.9) * 1.35 * 0.7 / (wide * wide / ASPECT) * n;
    return { car: Math.min(1, mine / size), near: near / (n * 0.7), over: over / mid, light: sum / n, spread: Math.sqrt(Math.max(0, sq / n - (sum / n) ** 2)), colour: colour / n, apart: mine ? Math.abs(cl - al) / mine : 0 };
  };
}
