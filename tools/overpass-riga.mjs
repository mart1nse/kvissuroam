// Riga's ways over and under (node tools/overpass-test.mjs city=riga [--drive] [x z radius]; two to three minutes for the whole city).
// What differs from the other cities' check: a street the map calls level with the ground runs up onto a highway's dam (a deck with `wall`,
// tools/riga/ends.py) and stays on it, so a walk begins on whichever of the ground and the decks over its first point brings it through with the least trouble;
// and a driver goes along every stretch of street that is on a deck or under one, all of them and not a road's first, 60 m of run-up on the streets that go on
// from its ends, both ways, as slowly as its bends ask (a yard's right angle is no fault of a bridge).
// A service way that ends inside a house (a garage's door) is said by itself, at the end.
const UP = 0.4;

export async function ways({ world, roads, ALL, near, resample, DRIVABLE, drive }) {
  const decks = world.decks, out = [0, 0, 0, 0];
  const mid = (p) => (p[2] + p[p.length - 1]) / 2;
  // every height a car could be at over a point: the ground, and the decks there from the lowest up
  const levels = (x, z) => {
    const l = [world.heightAt(x, z)];
    for (let y = l[0] - 1; l.length < 6;) {
      let next = Infinity;
      for (let top = 60; ;) {                                 // (the highest deck under `top`, down to the one just over y)
        const h = world.floorAt(x, z, top - 1.1);
        if (h <= y + 1.0 || h <= l[0] + 0.05) break;
        next = h; top = h - 0.01;
      }
      if (next === Infinity) break;
      l.push(next); y = next;
    }
    return l;
  };
  // along a line from a height: where a car would be, and what is wrong there
  function walk(line, y0, w, side) {
    const Y = new Float64Array(line.length), bad = [];
    let y = y0;
    for (let i = 0; i < line.length; i++) {
      const [x, z] = line[i];
      const sd = world.sdfAt(x, z), shut = sd < 0.6 && !(y === y && world.wallTop(x, z, y + UP) <= y + 0.3);      // (a house under a bridge stops nobody up on it)
      if (!world.ready(x, z) || shut && sd < -3.5) { Y[i] = NaN; y = NaN; continue; }
      if (y !== y) y = world.heightAt(x, z);
      if (side && (shut || !(sd >= 0.9) && world.wallTop(x, z, y + UP) > y + 0.3)) { Y[i] = NaN; y = NaN; continue; }
      const g = world.groundAt(x, z, y + UP);
      if (Math.abs(g - y) > 0.3) bad.push([g < y ? 'drop' : 'step up', i, Math.abs(g - y)]);
      Y[i] = y = g;
      if (!w) continue;
      if (i >= 32 && Y[i - 32] === Y[i - 32]) {
        const dev = Y[i - 16] - (Y[i - 32] + g) / 2;
        if (Math.abs(dev) > 0.6) bad.push([dev < 0 ? 'ditch' : 'hump', i - 16, Math.abs(dev)]);
      }
      if (side) continue;
      if (shut && world.surfaceAt(x, z) !== 4) bad.push(['obstacle', i, 0.6 - sd]);
      if (world.ledgePush(x, z, y + UP, 0.9, out)) bad.push(['obstacle', i, out[2]]);      // (a dam's wall)
      if (world.railPush(x, z, y + UP, 0.9, out)) bad.push(['railing', i, out[2]]);
    }
    return { Y, bad };
  }
  // (the way through with the least trouble: a drop or a step counts by its height, and a street the map has on a bridge is not driven under that bridge)
  const trouble = (q, line, lv) => {
    let n = 0;
    for (const [kind, i, v] of q.bad) n += kind === 'drop' || kind === 'step up' ? 4 + 8 * v : kind === 'railing' || kind === 'obstacle' ? 1 : 0.15;
    if (lv > 0) for (let i = 0; i < line.length; i += 4) if (q.Y[i] === q.Y[i] && world.floorAt(line[i][0], line[i][1], 60) > q.Y[i] + 1.3) n += 2;
    return n;
  };
  function best(line, w, side, lv = 0) {
    let b = null, least = Infinity;
    const k = line.findIndex(([x, z]) => world.ready(x, z));
    if (k < 0) return null;
    for (const y0 of levels(line[k][0], line[k][1])) {
      const q = walk(line, y0, w, side), n = trouble(q, line, lv);
      if (n < least) { b = q; least = n; }
      if (!n) break;
    }
    return b;
  }

  // (only how smoothly the roads run onto the bridges and off them: tools/riga/onoff.mjs)
  if (process.argv.includes('--onoff')) { const { smooth } = await import('./riga/onoff.mjs'); return smooth({ world, roads, near, resample, DRIVABLE, best }); }

  // ---- part 1: every road near a deck, its middle, 1.2 m to both sides and (level with the ground) both edges
  const issues = [], rows = [];
  const note = (kind, x, z, v, road) => {
    const l = issues.find((i) => i.kind === kind && Math.hypot(i.x - x, i.z - z) < 9);
    if (l) { l.v = Math.max(l.v, v); l.x = x; l.z = z; return; }
    issues.push({ kind, x, z, x0: x, z0: z, v, road });
  };
  const todo = [];
  for (const r of roads) {
    const line = resample(r.pts, 0.5), w = DRIVABLE(r), lv = r.e || 0, hw = Math.min(1.2, Math.max(0, r.w / 2 - 1.2)), edge = Math.max(0, r.w / 2 - 0.9);
    const say = `${r.type} ${r.name}`.trim() + ` level ${lv}`;
    const m = best(line, w, 0, lv);
    if (!m) continue;
    if (process.env.SAY) console.log(say, line.filter((_, i) => i % 20 === 0).map(([x, z], i) => `${x.toFixed(0)},${z.toFixed(0)}:${m.Y[i * 20].toFixed(1)}/${world.floorAt(x, z, 60).toFixed(1)}`).join(' '));   // (each road's way: where, how high it goes there, the highest deck)
    for (const [kind, i, v] of m.bad) if (near(line[i][0], line[i][1])) note(kind, line[i][0], line[i][1], v, say);
    if (w) for (const off of new Set(lv ? [hw, -hw] : [hw, -hw, edge, -edge])) {
      if (!off) continue;
      const l = line.map(([x, z, tx, tz]) => [x - tz * off, z + tx * off]);
      const q = best(l, w, off, lv);
      if (q) for (const [kind, i, v] of q.bad) if (near(l[i][0], l[i][1])) note(kind, l[i][0], l[i][1], v, `${say} side`);
    }
    // where it is on a deck or under one
    if (!w || r.pts.length < 2) continue;
    let from = -1, last = -1, what = '';
    for (let i = 0; i <= line.length; i++) {
      let on = '';
      if (i < line.length && m.Y[i] === m.Y[i]) {
        const [x, z] = line[i], d = world.deckUnder(x, z, m.Y[i] + 0.1);
        if (d && m.Y[i] > world.heightAt(x, z) + 0.05) on = 'over';
        else { const h = world.floorAt(x, z, 60); if (h > m.Y[i] + 1.3) on = 'under'; }
      }
      if (on && from < 0) { from = i; what = ''; }
      if (on) { last = i; if (!what.includes(on)) what += (what ? ' and ' : '') + on; }
      if (from >= 0 && (i === line.length || i - last > 80)) { todo.push({ r, line, Y: m.Y, a: from, b: last, what }); from = -1; }
    }
  }
  for (const i of issues.sort((a, b) => a.x0 - b.x0)) console.log(`${i.kind.padEnd(8)} ${i.v.toFixed(2).padStart(5)} m  at (${i.x0.toFixed(0)}, ${i.z0.toFixed(0)})  ${i.road}`);
  console.log(`${roads.length} roads near ${decks.length} decks checked, ${issues.length} places to look at`);
  if (!drive) return;

  // ---- part 2: a real car along each of those stretches
  const { CARS } = await import('../src/cars/specs.js');
  const { createCar, stepCar } = await import('../src/cars/physics.js');
  const spec = Object.values(CARS)[0], dt = 1 / 120, MAX = 50 / 3.6;
  const key = (p) => `${Math.round(p[0] * 5)}_${Math.round(p[1] * 5)}`, ends = new Map();
  for (const r of ALL) if (DRIVABLE(r) && r.pts.length > 1) for (const e of [0, r.pts.length - 1]) { const k = key(r.pts[e]); if (!ends.has(k)) ends.set(k, []); ends.get(k).push([r, e]); }
  // 60 m on from a road's end along the straightest street there
  function onward(r, e) {
    const got = [];
    let left = 60;
    for (let n = 0; n < 6 && left > 1; n++) {
      const P = r.pts, tip = P[e], prev = P[e ? e - 1 : 1], l = Math.hypot(tip[0] - prev[0], tip[1] - prev[1]) || 1, u = [(tip[0] - prev[0]) / l, (tip[1] - prev[1]) / l];
      let b = null;
      for (const [q, f] of ends.get(key(tip)) || []) {
        if (q === r) continue;
        const s = q.pts[f ? f - 1 : 1], m = Math.hypot(s[0] - tip[0], s[1] - tip[1]) || 1, c = (u[0] * (s[0] - tip[0]) + u[1] * (s[1] - tip[1])) / m;
        if (c > 0.6 && (!b || c > b[0])) b = [c, q, f];
      }
      if (!b) break;
      const q = b[1], pts = b[2] ? q.pts.slice().reverse() : q.pts;
      for (let i = 1; i < pts.length && left > 0; i++) {
        const a = pts[i - 1], c = pts[i], m = Math.hypot(c[0] - a[0], c[1] - a[1]), f = Math.min(1, left / (m || 1));
        got.push([a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f]); left -= m;
      }
      r = q; e = b[2] ? 0 : q.pts.length - 1;
    }
    return got;
  }
  const ring = world.meta.boundary;
  const inMap = (x, z) => {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const a = ring[i], b = ring[j];
      if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) inside = !inside;
    }
    return inside;
  };
  // how fast each metre may be driven: its bend, the brakes before the next and the way out of the last
  function pace(line) {
    const n = line.length, v = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = line[Math.max(0, i - 4)], b = line[Math.min(n - 1, i + 4)], turn = Math.abs(Math.atan2(a[2] * b[3] - a[3] * b[2], a[2] * b[2] + a[3] * b[3]));
      v[i] = Math.max(3, Math.min(MAX, Math.sqrt(3.2 * 8 / Math.max(turn, 1e-4))));
    }
    for (let i = n - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] * v[i + 1] + 2 * 3.5));
    for (let i = 1; i < n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] * v[i - 1] + 2 * 1.2));      // (and how quickly it comes out of one: that is not held up)
    return v;
  }
  // what stands round a car that got no further: a bridge's pier or railing, a wall or a house, a step up
  function met(x, z, y, yaw) {
    const u = [Math.sin(yaw), -Math.cos(yaw)], got = new Set();
    for (const along of [-2.4, -1.2, 0, 1.2, 2.4, 3.2]) {
      const px = x + u[0] * along, pz = z + u[1] * along;
      if (world.pierAt(px, pz, y + UP, 1.1, out)) got.add('a pier');
      else if (world.railPush(px, pz, y + UP, 1.1, out)) got.add('a railing');
      if (world.sdfAt(px, pz) < 1.0 && world.wallTop(px, pz, y + UP) > y + 0.3) got.add('something solid');
      if (world.ledgePush(px, pz, y + UP, 1.1, out)) got.add("a dam's wall");
      if (along > 0 && world.groundAt(px, pz, y + UP) - y > 0.5) got.add('a step up');
      if (world.floorAt(px, pz, 60) - y > 0.4 && world.floorAt(px, pz, 60) - y < 2.2) got.add('a deck too low over it');
    }
    if (process.env.TRACE) for (let b = -8; b <= 8; b += 2) console.log(`    z ${(z + b).toFixed(0)}: ${[-8, -6, -4, -2, 0, 2, 4, 6, 8].map((e) => (world.sdfAt(x + e, z + b) < 1 ? `#${(world.wallTop(x + e, z + b, y + UP) - y).toFixed(1)}` : '.').padStart(6)).join('')}`);   // (the walls round it from above, how high over the car's road)
    return got.size ? ` by ${[...got].join(', ')}` : '';
  }
  function go(line, Y, wide = 3) {
    const V = pace(line), n = line.length;
    const car = createCar(spec, { x: line[0][0], z: line[0][1], yaw: Math.atan2(line[0][2], -line[0][3]), y: Y[0] });
    car.vx = V[0];
    let k = 0, t = 0, slow = 0, air = 0, off = 0, where = null, airAt = null, offAt = null, fell = null, low = 1;
    while (k < n - 6 && t < 90 && slow < 4) {
      let bd = Infinity;
      for (let i = k; i < Math.min(n, k + 14); i++) { const d = Math.hypot(line[i][0] - car.x, line[i][1] - car.z); if (d < bd) { bd = d; k = i; } }
      const v = Math.hypot(car.vx, car.vy), aim = line[Math.min(n - 1, k + Math.round(4 + v * 0.35))], want = Math.atan2(aim[0] - car.x, -(aim[1] - car.z));
      let e = want - car.yaw; while (e > Math.PI) e -= 2 * Math.PI; while (e < -Math.PI) e += 2 * Math.PI;
      const turn = e * 2.5 - car.yawRate * 0.3, calm = Math.abs(e) < 0.2 && Math.abs(car.vy) < 0.8;      // (with a calm foot and hand out of a slow bend, or it fishtails off the road by itself)
      stepCar(car, { up: v < V[k] - 0.2 ? (calm ? 0.6 : 0.2) : 0, down: v > V[k] + 1 ? 0.5 : 0, right: Math.max(0, Math.min(1, turn)), left: Math.max(0, Math.min(1, -turn)) }, world, dt);
      t += dt;
      if (process.env.TRACE && Math.round(t / dt) % 60 === 0) console.log(`  ${t.toFixed(1)} s (${car.x.toFixed(1)}, ${car.z.toFixed(1)}) ${car.y.toFixed(1)} m, ${(v * 3.6).toFixed(0)} of ${(V[k] * 3.6).toFixed(0)} km/h, ${bd.toFixed(1)} m off, the street ${Y[k].toFixed(1)}${car.airborne ? ', in the air' : ''}`);   // (each half second)
      if (t < 0.6) continue;
      if (v < V[k] * 0.5) { slow += dt; if (!where || v / V[k] < low) { low = v / V[k]; where = [car.x, car.z, car.y, car.yaw]; } }
      if (car.airborne) { airAt ||= [car.x, car.z]; air += dt; }
      if (bd > off) { off = bd; offAt = [car.x, car.z]; }
      if (!fell && Y[k] === Y[k] && !car.airborne && Math.abs(car.y - Y[k]) > 1.2 && bd < 2.5) fell = [car.x, car.z, car.y - Y[k]];
    }
    const at = (p) => `(${p[0].toFixed(0)}, ${p[1].toFixed(0)})`, why = [];
    if (k < n - 6) why.push(`STOPS at ${at([car.x, car.z])}${met(car.x, car.z, car.y, car.yaw)}`);
    else if (slow > 0.7) why.push(`held up at ${at(where)}${met(where[0], where[1], where[2], where[3])}`);
    if (air > 0.3) why.push(`${air.toFixed(1)} s in the air from ${at(airAt)}`);
    if (off > wide) why.push(`${off.toFixed(1)} m off its line at ${at(offAt)}`);
    if (fell) why.push(`${Math.abs(fell[2]).toFixed(1)} m ${fell[2] < 0 ? 'under' : 'over'} the street at ${at(fell)}`);
    return why;
  }
  let runs = 0, left = 0;
  const bad = { street: [], way: [] };
  for (const { r, line, a, b, what } of todo) {
    const c = line[Math.round((a + b) / 2)];
    if (!near(c[0], c[1])) continue;
    const from = Math.max(0, a - 120), to = Math.min(line.length - 1, b + 120);
    let pts = [];
    for (let i = from; i < to; i++) pts.push([line[i][0], line[i][1]]);
    pts.push([line[to][0], line[to][1]]);
    if (to === line.length - 1) pts = pts.concat(onward(r, r.pts.length - 1));
    if (from === 0) pts = onward(r, 0).reverse().concat(pts);
    const thin = pts.filter((p, i) => !i || Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 0.05);
    for (const back of [false, true]) {
      const l = resample(back ? thin.slice().reverse() : thin, 1);
      if (l.length < 25) continue;
      for (const p of l) if (!world.ready(p[0], p[1])) await world.loadAround(p[0], p[1], 40);
      if (l.some((p, i) => i % 4 === 0 && (!inMap(p[0], p[1]) || !world.ready(p[0], p[1])))) { left++; continue; }
      const w = best(l, 1, 0, r.e || 0), why = go(l, w.Y, Math.max(3, r.w / 2));      // (off its line: off the street)

      runs++;
      if (!why.length) continue;
      const door = r.type === 'Muu tee' && w.bad.some((q) => q[0] === 'obstacle');
      bad[door ? 'way' : 'street'].push(`FAIL ${what}${back ? ', back' : ''}: ${`${r.type} ${r.name}`.trim()} (${c[0].toFixed(0)}, ${c[1].toFixed(0)})  ${why.join('; ')}`);
    }
  }
  for (const q of bad.street) console.log(q);
  if (bad.way.length) console.log('service ways with something solid across them:');
  for (const q of bad.way) console.log(`  ${q}`);
  console.log(`${runs} drives: ${bad.street.length} of them fail, and ${bad.way.length} on service ways with something solid across them; ${left} left out at the map's edge`);
}
