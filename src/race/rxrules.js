// The Audru rallycross lap's rules (Pärnu, ?audru=1; Martin 7 Dec 2026: "red is then the timing / finish line"). The
// course is src/race/audrurx.json (tools/race/audru-rx.py: his painted borders): a middle line 1 m a point in driving
// order, and the left and right borders beside each point. The finish line is across point FINISH_I (RX.finish: Martin
// 7 Dec 2026 23:41, "new finish / timing line", on the gravel just after the hook's hairpin); sectors count from it.
// A lap runs from the line round to the line; its way round is counted in SECTORS, each reached in turn on the course
// or a little off it. Off the course (the car's middle past a border by more than OUT_ROOM) for OFF_LONG seconds, or
// FAR_OUT metres away, or a sector skipped, and the lap is cancelled.
// Corner cuts cost seconds (Martin 8 Dec 2026 17:57, "ok lets go for it without any markers on track", on the plan of
// 17:43 with its maps): the Audru circuit's numbers (src/race/audrucuts.js) on the inside of every bend of the course:
// the car's middle up to CUT_FREE m past the inside border is free, to CUT_FREE + CUT_STEP m +CUT_LIGHT s, further
// +CUT_DEEP s; once a lap for each bend, the bigger counts. Outside a bend and on the straights no seconds. Some bends'
// areas moved out by his notes on the maps (17:56, MOVED). Nothing of it is drawn on the ground.
import AUDRU from './audrurx.json';
import { redStep, RED_PEN } from './audruredline.js';
import { rxWheels } from './rxwheels.js';

export const RX_TRACK = 'rx';
// The rules for one course (a file of the shape of audrurx.json) and what is its own (O): the Audru rallycross's are this
// module's own exports, as they were; the Rapla SUPERMOTO lap's (Martin 14 Dec 2026) are src/race/smrules.js. The page
// has its city's, the server each room's (worker/rxcheck.js).
//   lapMin: the least lap believed, ms; moved, bendEnds, bendStarts, noBend: Martin's notes on Audru's penalty maps;
//   red: { step, pen } a line that costs seconds (audruredline.js); finOutL: the finish gantry's left tower, m past the
//   border; spawn: the spawn's point (or the file's); spawnAhead: the spawn faces the course this many points on; spawnLeft: m to the left of its middle;
//   fromCorridor: the spawn is on the start corridor's line;
//   wheels: { free, step, relax, edge, two } the limits by the car's four wheels on both sides, hidden gates and the wrong way by metres
//   (rxwheels.js; relax: lines drawn further out, whose ground is the course's; edge: a border two wheels over cost at; two: two wheels are enough everywhere), instead of the middle's metres past a bend's inside and the sectors' wrong way. Tapa's.
export function rxRules(RX, O = {}) {
  const P = RX.pts, N = P.length;
  const LEN = N;                      // m (1 m a point)
  const SECTORS = Math.round(N / 25);
  const OUT_ROOM = 1.0;               // m past a border still on the course
  // (and past the outside of a bend or beside a straight, where a course has more room there: O.outRoom; Rapla's SUPERMOTO,
  // Martin 17 Dec 2026, "outside a bit more leevay")
  const OUT_ROOM_OUT = O.outRoom ?? OUT_ROOM;
  const OFF_LONG = 5;                 // s off the course before the lap is cancelled (3 until Martin 9 Dec 2026 17:26: "a bit harsh? perhaps 5")
  // (and off the outside of a bend or beside a straight, where going wide gains nothing: OFF_OUT s in all before it is
  // cancelled. Martin 9 Dec 2026 21:20: "more leevay when going off the track in some outside of the corner situation ...
  // when still resuming from a correct enough position. perhaps at least 10s". The inside of a bend keeps OFF_LONG: its
  // seconds count from the first moment past the border there. A car still comes back where the course's sectors allow,
  // and FAR_OUT m out is cancelled at once. The short cut audit (penalty-plan/rxaudit.py) found nothing new that pays.)
  const OFF_OUT = 12;
  // (the wrong way: back two sectors, 25 to 50 m, cancels the lap, as before; Martin 9 Dec 2026 17:31 kept that after a try at
  // 5 m: "too harsh if i spin the car and want to turn back")
  const FAR_OUT = 20;                 // m past a border: away from the course, the lap is cancelled
  const LAP_MIN_MS = O.lapMin || 30000;           // the least lap believed (~1060 m; about 45 s is quick)
  // the checkpoints (RX.checkpoints, Martin 7 Dec 2026 23:46: his two yellow lines; before them one at half the lap with the
  // line at point 0, key '50': those laps' splits no longer compare)
  const CPS = RX.checkpoints || [Math.round(N / 2)];
  const SPLIT_KEY = `f${RX.finish || 0}c${CPS.join('c')}`;
  const wrap = (i) => ((i % N) + N) % N;
  const FINISH_I = RX.finish || 0;
  const sectorOf = (i) => Math.floor((wrap(i - FINISH_I) / N) * SECTORS) % SECTORS;
  // each point's way to the left (NX, NZ) and its borders' distances (WL to the left, WR to the right)
  const NX = new Float32Array(N), NZ = new Float32Array(N), WL = new Float32Array(N), WR = new Float32Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[wrap(i - 1)], b = P[wrap(i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l;
    WL[i] = Math.hypot(RX.L[i][0] - P[i][0], RX.L[i][1] - P[i][1]);
    WR[i] = Math.hypot(RX.R[i][0] - P[i][0], RX.R[i][1] - P[i][1]);
  }
  // ---- the bends: at each point the side of its bend's inside (1 left, -1 right, 0 none) and which bend it is. A point's
  // bend: the chord between the points BEND_W either side passes BEND_BOW m or more from it (its inside the chord's side),
  // padded BEND_PAD points either way into the straights (tools: /mnt/project-files/audru-rallycross/penalty-plan/rxzones.py)
  // (O.cutFree: the car's middle that far past a bend's inside border before the light cut; Rapla's SUPERMOTO, Martin 19 Dec
  // 2026, "review potential cutting scenarios and remove them": 1.1, all four wheels about 0.2 m over the line as KART's)
  const STRICT = O.strict || null;
  const CUT_FREE = O.cutFree ?? 1.5, CUT_STEP = 1, CUT_LIGHT = 2, CUT_DEEP = 5;
  // inside the tractor tyre in the hook's hairpin, the lap's last bend (Martin 9 Dec 2026 17:28: "if i cut the last corner
  // inside the blue/white tractor tire, change penalty from 3s to 5s"): the car's middle past the tyre's middle line, beside
  // it (TRACTOR_SPAN points either way of its nearest point), is a cut of its own: CUT_TRACTOR s in all for the bend, the
  // light cut's 2 and 5 more (where the deep cut there had cost 3 more)
  const CUT_TRACTOR = CUT_LIGHT + 5;
  const TRACTOR_SPAN = 9;
  const BEND_W = 20, BEND_BOW = 1, BEND_PAD = 6;
  // (his notes on the maps, 8 Dec 2026 17:56: [first point, last point, m further out])
  // (and 10 Dec 2026 on the penalty map: "move this one out by 2m", the right-hander at 545-557 from 1 to 3)
  const MOVED = O.moved || [];
  // Bends shorter than the course's line says, or none (Martin 10 Dec 2026, his pins on the penalty map: "shorten the end of
  // this area to this point", "shorten the start ...", "remove this penalty area"): the point a bend ends at (BEND_ENDS) or
  // starts at (BEND_STARTS), and a point of each bend that is no bend at all (NO_BEND); past an end or before a start, on to
  // where the bend and its padding reached, the inside is no bend's (no seconds; off there counts as off the outside)
  // (the right-hander at 177-232 had both ends pinned, 189 and 205: together they left a straight drive over its inside
  // saving 19 m with no seconds (tools/race/rx-cut-audit.mjs), so only its end is shortened)
  const BEND_ENDS = O.bendEnds || [], BEND_STARTS = O.bendStarts || [], NO_BEND = O.noBend || [];
  const BEND = new Int8Array(N), BEND_K = new Int16Array(N).fill(-1), SHIFT = new Float32Array(N);
  {
    const T = (i) => { const a = P[wrap(i + 1)], b = P[wrap(i - 1)], l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; return [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; };
    const raw = new Int8Array(N);
    for (let i = 0; i < N; i++) {
      const a = P[wrap(i + BEND_W)], b = P[wrap(i - BEND_W)], ab = [a[0] - b[0], a[1] - b[1]], l = Math.hypot(ab[0], ab[1]) || 1;
      const cr = (ab[0] * (P[i][1] - b[1]) - ab[1] * (P[i][0] - b[0])) / l;
      const [tx, tz] = T(i), mx = (a[0] + b[0]) / 2 - P[i][0], mz = (a[1] + b[1]) / 2 - P[i][1];
      raw[i] = Math.abs(cr) >= BEND_BOW ? Math.sign(mx * tz - mz * tx) : 0;
    }
    BEND.set(raw);
    // (or the course's bends named one by one, [first point, last point, inside side 1 left / -1 right]: the line's own
    // bends, the long sweeps and straights between them no bend's; Rapla's SUPERMOTO, Martin 17 Dec 2026, "track limits
    // on all inside korners")
    if (O.bends) { BEND.fill(0); raw.fill(0); for (const [a, b, sd] of O.bends) for (let i = a; i <= b; i++) BEND[wrap(i)] = raw[wrap(i)] = sd; }
    for (let k = 1; k <= (O.bends ? 0 : BEND_PAD); k++) {
      const was = BEND.slice();
      for (let i = 0; i < N; i++) if (!was[i]) BEND[i] = raw[wrap(i - k)] || raw[wrap(i + k)];
    }
    let k = -1;
    for (let i = 0; i < N; i++) if (BEND[i]) BEND_K[i] = i && BEND[i - 1] === BEND[i] ? k : ++k;
    if (BEND[0] && BEND[N - 1] === BEND[0]) for (let i = 0; BEND_K[i] === 0; i++) BEND_K[i] = BEND_K[N - 1];   // (one bend over point 0)
    for (const [a, b, m] of MOVED) for (let i = a; i <= b; i++) SHIFT[i] = m;
    const drop = (i) => { BEND[i] = 0; BEND_K[i] = -1; };
    for (const e of BEND_ENDS) { const k = BEND_K[e]; if (k >= 0) for (let i = wrap(e + 1); BEND_K[i] === k; i = wrap(i + 1)) drop(i); }
    for (const e of BEND_STARTS) { const k = BEND_K[e]; if (k >= 0) for (let i = wrap(e - 1); BEND_K[i] === k; i = wrap(i - 1)) drop(i); }
    for (const e of NO_BEND) { const k = BEND_K[e]; if (k >= 0) for (let i = 0; i < N; i++) if (BEND_K[i] === k) drop(i); }
  }
  const BENDS = Math.max(...BEND_K) + 1;
  const CUT_OF = [0, CUT_LIGHT, CUT_DEEP, CUT_TRACTOR];      // (a bend's seconds in all by its deepest cut)
  // (the tractor tyre's nearest point and how far past the border its middle stands, on its bend's inside)
  const TRACTOR = (() => {
    if (!RX.tractor) return null;
    const [x, z] = RX.tractor;
    let best = Infinity, bi = 0;
    for (let i = 0; i < N; i++) { const d = (x - P[i][0]) ** 2 + (z - P[i][1]) ** 2; if (d < best) { best = d; bi = i; } }
    const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi], side = off >= 0 ? 1 : -1;
    return BEND[bi] === side ? { i: bi, out: off >= 0 ? off - WL[bi] : -off - WR[bi] } : null;
  })();
  // ---- behind a tyre wall (Martin 9 Dec 2026 15:51: "if i cut a rallycross corner fully (exit before the tyre barriers and
  // come back after), then the lap shoul dbe dropped right away"): beside each point a wall stands along (its stacks' middles
  // WALL_OUT m past the border on side WALL_SIDE, 0 where none), from its first stack's point to its last. The car's middle
  // more than BEHIND m past the stacks' line there, on their side, is behind the wall: the lap is cancelled at once. (A car
  // thrown into a wall shoves its stacks back up to a metre; its middle has stayed short of their line at 150 km/h, the wall
  // test. The rule is the page's and the server's alike, worker/rxcheck.js, its EASE in the car's favour.)
  const BEHIND = 2;
  const WALL_OUT = new Float32Array(N), WALL_SIDE = new Int8Array(N);
  for (const wl of RX.walls || []) {
    const at = wl.pts.map(([x, z]) => {
      let best = Infinity, bi = 0;
      for (let i = 0; i < N; i++) { const d = (x - P[i][0]) ** 2 + (z - P[i][1]) ** 2; if (d < best) { best = d; bi = i; } }
      const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
      return { i: bi, side: off >= 0 ? 1 : -1, out: off >= 0 ? off - WL[bi] : -off - WR[bi] };
    });
    // (only a wall along the border, within 4 m of it: none of the course's walls stands further off)
    for (let k = 0; k + 1 < at.length; k++) {
      const a = at[k], b = at[k + 1];
      if (a.side !== b.side || a.out > 4 || b.out > 4 || Math.abs(a.i - b.i) > 20) continue;
      const [lo, hi] = a.i <= b.i ? [a.i, b.i] : [b.i, a.i];
      for (let i = lo; i <= hi; i++) {
        const t = hi > lo ? (i - lo) / (hi - lo) : 0, o = a.i <= b.i ? a.out + (b.out - a.out) * t : b.out + (a.out - b.out) * t;
        if (!WALL_SIDE[i] || o > WALL_OUT[i]) { WALL_SIDE[i] = a.side; WALL_OUT[i] = Math.max(0, o); }
      }
    }
  }
  // behind the wall beside the place where() found (with the ease already taken off w.out)
  const behindWall = (w) => WALL_SIDE[w.i] !== 0 && (w.off >= 0 ? 1 : -1) === WALL_SIDE[w.i] && w.out > WALL_OUT[w.i] + BEHIND && w.out <= FAR_OUT;
  // the cut at a place: 0 none, 1 light, 2 deep, 3 inside the tractor tyre
  function cutAt(w) {
    const sd = BEND[w.i];
    if (!sd || (w.off >= 0 ? 1 : -1) !== sd || w.out > FAR_OUT) return 0;
    const o = w.out - SHIFT[w.i];
    if (TRACTOR && Math.abs(w.i - TRACTOR.i) <= TRACTOR_SPAN && w.out > TRACTOR.out) return 3;
    return o > CUT_FREE + CUT_STEP ? 2 : o > CUT_FREE ? 1 : 0;
  }

  // the course's box (with room): nothing to look at outside it
  let bx0 = Infinity, bz0 = Infinity, bx1 = -Infinity, bz1 = -Infinity;
  for (const q of [...RX.L, ...RX.R]) { bx0 = Math.min(bx0, q[0]); bx1 = Math.max(bx1, q[0]); bz0 = Math.min(bz0, q[1]); bz1 = Math.max(bz1, q[1]); }
  const BOX = [bx0 - 60, bz0 - 60, bx1 + 60, bz1 + 60];
  const inBox = (x, z, m = 0) => x > BOX[0] - m && x < BOX[2] + m && z > BOX[1] - m && z < BOX[3] + m;

  // Where a place is on the course: the nearest middle point (near `hint` when given, its last), how far to the left
  // of it (off, m), how far past the nearer border (out, m; <= 0 inside) and the sector
  function where(x, z, hint = -1) {
    let best = Infinity, bi = 0;
    const look = (i) => { const dx = x - P[i][0], dz = z - P[i][1], d = dx * dx + dz * dz; if (d < best) { best = d; bi = i; } };
    if (hint >= 0) for (let k = -40; k <= 40; k++) look(wrap(hint + k));
    if (hint < 0 || best > 30 * 30) for (let i = 0; i < N; i++) look(i);
    const off = (x - P[bi][0]) * NX[bi] + (z - P[bi][1]) * NZ[bi];
    const out = off >= 0 ? off - WL[bi] : -off - WR[bi];
    return { i: bi, off, out, d: Math.sqrt(best), sec: sectorOf(bi) };
  }
  // on the course or just beside it (the panel shows, the others pass through)
  function onCourse(x, z, hint = -1) {
    if (!inBox(x, z)) return false;
    return where(x, z, hint).out < 6;
  }
  // on the start corridor (from the paddock to where it opens onto the circuit; its left side ends sooner, at that mouth):
  // the panel shows there too, and the circuit's cones stay off it
  const CP = RX.corridor ? [...RX.corridor.L, ...RX.corridor.R.slice().reverse()] : [];
  function inCorridor(x, z) {
    let inside = false;
    for (let i = 0, j = CP.length - 1; i < CP.length; j = i++) {
      const [xi, zi] = CP[i], [xj, zj] = CP[j];
      if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
    }
    return inside;
  }
  // (ease: metres every measure is taken in the car's favour, the server's check of a replay: worker/rxcheck.js)
  function newLap(ease = 0) { return { i: -1, sec: 0, secs: 1, pen: 0, exc: 0, off: 0, cut: {}, offIn: 0, ease }; }
  // one step of a lap: the car now at (x, z), dt s after the step before; null or { cancel: why }
  // (yaw, dims: the car's heading and its wheels' places, raplalimits.js dimsOf, for a course judged by the wheels)
  function judgeStep(st, x, z, dt, yaw, dims) {
    if (WHEELS) return judgeWheels(st, x, z, dt, yaw, dims);
    // (Martin's red line beside the circuit, either way, once a lap: audruredline.js, the server ease m past it)
    const red = O.red && O.red.step(st.red ||= {}, x, z, st.ease || 0) ? O.red.pen : 0;
    if (red) st.pen += red;
    const w = where(x, z, st.i);
    if (st.ease) w.out -= st.ease;
    w.out -= archRoom(w);
    st.i = w.i;
    if (w.out > FAR_OUT) return { cancel: 'OFF THE TRACK' };
    // (O.strict [from, to, room]: a stretch where leaving the course is never a mistake, Rapla's SUPERMOTO bridge from about a
    // metre up: a car's middle past its border there drives beside it on the ground, round the deck, Martin 19 Dec 2026)
    if (STRICT && w.i >= STRICT[0] && w.i <= STRICT[1] && w.out > STRICT[2]) return { cancel: O.strictWhy || 'OFF THE TRACK' };
    if (behindWall(w)) return { cancel: 'CORNER CUT' };
    const inside = BEND[w.i] !== 0 && (w.off >= 0 ? 1 : -1) === BEND[w.i];
    if (w.out > (inside ? OUT_ROOM : OUT_ROOM_OUT)) {
      st.exc = 1; st.off += dt;
      if (inside) st.offIn = (st.offIn || 0) + dt;
      if (st.offIn > OFF_LONG || st.off > OFF_OUT) return { cancel: 'TOO LONG OFF THE TRACK' };
    } else { st.exc = 0; st.off = 0; st.offIn = 0; }
    if (w.out < 6) {
      const k = (w.sec - st.sec + SECTORS) % SECTORS;
      if (k === 1) { st.sec = w.sec; st.secs++; }
      else if (k >= 2 && k <= SECTORS / 2) return { cancel: 'SHORT CUT' };
      else if (k > SECTORS / 2 && SECTORS - k >= 2) return { cancel: 'WRONG WAY' };
    }
    // a corner cut: its seconds, once a bend (light then deep: the rest of the deep's)
    const c = cutAt(w);
    if (c) {
      const b = BEND_K[w.i], had = (st.cut ||= {})[b] || 0;
      if (c > had) {
        const pen = CUT_OF[c] - CUT_OF[had];
        st.cut[b] = c; st.pen += pen;
        return { pen: pen + red, zone: c, cut: true };
      }
    }
    return red ? { pen: red, zone: 0, cut: true } : null;
  }
  // the same for a course judged by the wheels: too far out, too long out, a sector or two gates left out and the metres driven
  // back cancel it; the seconds are the limits' own
  const WHEELS = O.wheels ? rxWheels({ RX, P, N, NX, NZ, inCorridor }, O.wheels) : null;
  function judgeWheels(st, x, z, dt, yaw, dims) {
    const from = st.i < 0 ? FINISH_I : st.i, w = where(x, z, st.i), arch = archRoom(w), ease = st.ease || 0;
    const far = w.out;
    w.out = WHEELS.wide(w, x, z) - ease - arch;
    // (deep in ground drawn further out another stretch of the lap can be the nearer one: the car is still where it left the course, until it is back on one)
    if (far > 6 && w.out <= 0) { const k = (w.sec - st.sec + SECTORS) % SECTORS; if (k >= 2 && k < SECTORS - 1) { w.i = from; w.sec = st.sec; } }
    st.i = w.i;
    if (w.out > FAR_OUT) return { cancel: 'OFF THE TRACK' };
    const why = WHEELS.along(st, from, w);
    if (why) return { cancel: why };
    // (its middle between the borders, as nearly always: a wheel is too)
    const over = w.out > -ease - arch ? WHEELS.least(x, z, Number.isFinite(yaw) ? yaw : WHEELS.wayAt(w.i), dims || WHEELS.DIMS, w.i, w.off) - WHEELS.free - arch - ease : -1;
    if (over > 0) {
      const inside = BEND[w.i] !== 0 && (w.off >= 0 ? 1 : -1) === BEND[w.i];
      st.exc = 1; st.off += dt;
      if (inside) st.offIn = (st.offIn || 0) + dt;
      if (st.offIn > OFF_LONG || st.off > OFF_OUT) return { cancel: 'TOO LONG OFF THE TRACK' };
    } else { st.exc = 0; st.off = 0; st.offIn = 0; }
    if (w.out < 6) {
      const k = (w.sec - st.sec + SECTORS) % SECTORS;
      if (k === 1) { st.sec = w.sec; st.secs++; }
      else if (k >= 2 && k <= SECTORS / 2) return { cancel: 'SHORT CUT' };
    }
    let owed = over;
    // (two wheels over a border that asks for no more: the light seconds, whatever the other two do; a car's middle is still inside it then)
    if (WHEELS.edge && over <= 0 && w.off * WHEELS.edge[0] > 0 && w.out > -3
      && WHEELS.pair(x, z, Number.isFinite(yaw) ? yaw : WHEELS.wayAt(w.i), dims || WHEELS.DIMS, w.i, w.off) - WHEELS.edge[1] - arch - ease > 0) owed = WHEELS.step;
    // (or both seconds by two wheels, on either side; the time off the course above stays all four's)
    if (WHEELS.two && w.out > -3) owed = WHEELS.pair(x, z, Number.isFinite(yaw) ? yaw : WHEELS.wayAt(w.i), dims || WHEELS.DIMS, w.i, w.off) - WHEELS.free - arch - ease;
    const pen = owed > 0 ? WHEELS.owes(st, w.i, owed) : 0;
    if (!pen) return null;
    st.pen += pen;
    return { pen, zone: 1, cut: true, limits: true };
  }
  // a line across the course at point i, from the left border to the right (a little past each)
  function across(i, room = 1) {
    return [P[i][0] + NX[i] * (WL[i] + room), P[i][1] + NZ[i] * (WL[i] + room), P[i][0] - NX[i] * (WR[i] + room), P[i][1] - NZ[i] * (WR[i] + room)];
  }
  // a move from a to b over the segment c-d with c-d's left (its normal) towards a: the share of a-b where it crossed, or -1
  function cross(ax, az, bx, bz, [cx, cz, dx, dz], tx, tz) {
    const ex = bx - ax, ez = bz - az, fx = dx - cx, fz = dz - cz, den = ex * fz - ez * fx;
    if (Math.abs(den) < 1e-9) return -1;
    const t = ((cx - ax) * fz - (cz - az) * fx) / den, u = ((cx - ax) * ez - (cz - az) * ex) / den;
    if (t < 0 || t > 1 || u < 0 || u > 1) return -1;
    return ex * tx + ez * tz > 0 ? t : -1;          // (forwards only)
  }
  // The finish gantry's left tower stands FIN_OUT_L m past the left border (on the hairpin island's grass; Martin 9 Dec 2026:
  // "the left hand post of the arch. move it out like 20cm ... if you make the arch, then the time is logged, so no penalty
  // until going over the other side"): the line reaches across to it, and over the few metres round the line the room
  // out to it is the course's (no time off the course counted, no cut there; src/world/prn/rallycross.js builds the tower).
  // (and the right one FIN_OUT_R m past the right border, the same way: Rapla's SUPERMOTO, Martin 17 Dec 2026, "move the
  // right post more outward. everything that passes through is not penalized")
  const FIN_OUT_L = O.finOutL ?? 0, FIN_OUT_R = O.finOutR ?? 0;
  const ARCH_FROM = FINISH_I - 4, ARCH_TO = FINISH_I + 4;
  const archRoom = (w) => (w.i >= ARCH_FROM && w.i <= ARCH_TO ? (w.off >= 0 ? FIN_OUT_L : FIN_OUT_R) : 0);
  const FIN = (() => { const i = FINISH_I, l = WL[i] + (FIN_OUT_L || 0), r = WR[i] + (FIN_OUT_R || 1); return [P[i][0] + NX[i] * l, P[i][1] + NZ[i] * l, P[i][0] - NX[i] * r, P[i][1] - NZ[i] * r]; })();
  const TX0 = -NZ[FINISH_I], TZ0 = NX[FINISH_I];     // (the way the course goes at the line: the left turned back)
  // (a checkpoint's line goes on past the borders as far as a lap may go out: at a metre past them one lap in four of Ahvenisto's,
  // the quick ones wide over the free ground there, passed beside it and had no split at all; Martin, 29 Dec 2026: "i think no splits
  // in rallycross?". The other stretches of the course it then reaches over are told apart by the car's own place on the lap)
  const CPL = CPS.map((i) => ({ seg: across(i, FAR_OUT), tx: -NZ[i], tz: NX[i] }));
  const FINISH = FIN;
  function crossed(ax, az, bx, bz) { return cross(ax, az, bx, bz, FIN, TX0, TZ0); }
  // checkpoint k: crossed (the share of the move, or -1), and how many sectors of the lap must be done before it counts
  // (two short of its own: a car that starts a lap near it does not count it)
  // (at: the lap's last place, a point of the course)
  function crossedCp(k, ax, az, bx, bz, at = CPS[k]) { const c = CPL[k]; if (Math.abs(wrap(at - CPS[k] + N / 2) - N / 2) > 30) return -1; return cross(ax, az, bx, bz, c.seg, c.tx, c.tz); }
  const cpSecs = (k) => Math.floor((wrap(CPS[k] - FINISH_I) / N) * SECTORS) - 2;
  const lapDone = (st) => st.secs >= SECTORS - 1;
  // The RALLYCROSS spawn (Martin 8 Dec 2026 19:05, his screenshot: "lets change the rallycross spawn point here, in this
  // case it makes sense that the gravel tires are on by default"): on the course's middle at the hook hairpin's exit, where
  // the gravel begins, facing straight down the gravel to the finish line 36 m on (a flying lap from there); main.js goRx
  // puts the gravel tyres on.
  const SPAWN_I = O.spawn ?? RX.spawn ?? 0;
  function spawnPose() {
    // (O.fromCorridor: from the start straight, as the heats go; Tapa's autocross, src/race/taparules.js)
    if (O.fromCorridor) return corridorPose();
    // (O.spawnAhead: facing along the course, a spawn the line is not straight ahead of; y: one up on a bridge's deck)
    const b = O.spawnAhead ? P[wrap(SPAWN_I + O.spawnAhead)] : P[FINISH_I], left = O.spawnLeft || 0, a = [P[SPAWN_I][0] + NX[SPAWN_I] * left, P[SPAWN_I][1] + NZ[SPAWN_I] * left];
    const pose = { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };      // (yaw as main.js has it: atan2(forward x, -forward z))
    if (RX.spawnY !== undefined) pose.y = RX.spawnY;
    return pose;
  }
  // near it (m): the rallycross's own halo shows there before a lap starts, as in the start corridor
  const SPAWN = O.fromCorridor ? RX.corridor.pts[RX.corridor.spawn] : P[SPAWN_I];
  const nearSpawn = (x, z) => Math.hypot(x - SPAWN[0], z - SPAWN[1]) < 45;
  // the start corridor's line (the spawn until 8 Dec 2026, kept for races from its grid): on its painted line, facing along
  // it (the corridor runs east to the circuit)
  function corridorPose() {
    if (!RX.corridor) return spawnPose();
    const C = RX.corridor.pts, i = RX.corridor.spawn, a = C[i], b = C[Math.min(i + 3, C.length - 1)];
    return { x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) };      // (yaw as main.js has it: atan2(forward x, -forward z))
  }
  return { RX, P, N, LEN, SECTORS, OUT_ROOM, OFF_LONG, OFF_OUT, FAR_OUT, LAP_MIN_MS, CPS, SPLIT_KEY, FINISH_I, NX, NZ, WL, WR, CUT_FREE, CUT_STEP, CUT_LIGHT, CUT_DEEP, CUT_TRACTOR, BEND, BEND_K, SHIFT, BENDS, BEHIND, WALL_OUT, WALL_SIDE, behindWall, cutAt, BOX, inBox, where, onCourse, inCorridor, newLap, judgeStep, FIN_OUT_L, FIN_OUT_R, FINISH, crossed, crossedCp, cpSecs, lapDone, SPAWN_I, spawnPose, nearSpawn, corridorPose, WHEELS };
}

// the Audru rallycross (Pärnu)
export const AUDRU_RX = rxRules(AUDRU, {
  moved: [[103, 117, 1.5], [0, 31, 1], [575, 599, 1], [545, 557, 3]],
  bendEnds: [15, 205, 297, 385, 494, 775], bendStarts: [265], noBend: [529, 565],
  red: { step: redStep, pen: RED_PEN }, finOutL: 2.8, spawn: 87,
});
export const {
  P, N, LEN, SECTORS, OUT_ROOM, OFF_LONG, OFF_OUT, FAR_OUT, LAP_MIN_MS, CPS, SPLIT_KEY, FINISH_I, NX, NZ, WL, WR, CUT_FREE, CUT_STEP, CUT_LIGHT, CUT_DEEP, CUT_TRACTOR, BEND, BEND_K, SHIFT, BENDS, BEHIND, WALL_OUT, WALL_SIDE, behindWall, cutAt, BOX, inBox, where, onCourse, inCorridor, newLap, judgeStep, FIN_OUT_L, FINISH, crossed, crossedCp, cpSecs, lapDone, SPAWN_I, spawnPose, nearSpawn, corridorPose,
} = AUDRU_RX;
