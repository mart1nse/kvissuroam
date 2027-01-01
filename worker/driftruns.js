// The board of a city's drift runs (Hämeenlinna's room, Ahvenisto's, src/race/ahvdriftrun.js; Riga's, Biķernieki's, src/race/bikdriftrun.js; Martin, 25 Dec 2026: "the best scoring
// system you can do"): each name's best run in each car, by its points, with its replay, and the judges' score out of 100 beside it.
//
// A run is no timed lap: the laps' marks, clock and places (worker/index.js lapMark) stay a lap's own, and a run beside one touches
// none of it. Its page says when the car went by the run's gate ('s', told as the slide begins, with how long ago that was) and when it
// came to the finish ('f'), and from the first the lobby keeps the places and headings the car sends, in memory alone. The run's drive
// comes after ('POST /api/run'), and the score is counted here from that drive, never sent: it must be a whole run by the shared
// rules, driven in the time the server saw pass, where it saw the car and turned as it saw it turned (worker/driftcheck.js), with no
// more pull, grip or brakes than the car has (src/race/plausible.js). And it is the run of whoever drove it, once (26 Dec 2026, Martin: "Only
// the three cheats"): in the car the server knew them in from the slide to the finish, under the name they had there, whatever the page says.
// (One honest drive stood on the board under two names and in seven cars.) A server started again in the middle of a run has no marks of
// it, and that run is not kept.
import { CARS } from '../src/cars/specs.js';
import { judgeDrive } from '../src/race/plausible.js';
import { dimsOf } from '../src/race/raplalimits.js';
import { holdOf } from '../src/race/driftscore.js';
import { BLOWS, MAX_S } from '../src/race/driftrun.js';
import { RUN_TOP, RUN_LEAST } from '../src/race/driftruns.js';
import { driftSeen, seenOk, SEEN_MS } from './driftcheck.js';

const TYRES = ['road', 'gravel', 'road+gravel', 'gravel+road'];
const LATE = 12000;                       // ms a run may be on before its slide begins and the page tells of it
const PLACES = 4 * Math.ceil((MAX_S + 12) * 1000 / SEEN_MS);      // of one run: MAX_S and more at SEEN_MS apart, four figures each
const KEEP = 4;                           // runs finished and not yet sent, a player
const UNDER = 1500, OVER = 3500;          // the server's clock against the run's own, as a lap's

// a trace as replay.js packs it, as whole numbers again (null: not one)
export function runData(raw) {
  const a = raw.split(',').map(Number), [v, f, , n] = a;
  if (v !== 1 || f !== 21 || !Number.isInteger(n) || n < 20 || n > MAX_S * 10 + 60 || a.length !== 4 + n * f || !a.every(Number.isInteger)) return null;
  const data = new Int32Array(n * f);
  for (let i = 0; i < n; i++) for (let k = 0; k < f; k++) data[i * f + k] = a[4 + i * f + k] + (i ? data[(i - 1) * f + k] : 0);
  return { data, n, f };
}
// a drive judged (the car's own wheels, and how long its combo holds): { pts, judges, ms } or null where it is no whole run
export function judged(d, car, R) {
  const spec = CARS[car], J = R.runOf(d.data, d.n, d.f, dimsOf(spec), holdOf(spec));
  return J.finished ? { pts: J.points, judges: J.judges, ms: (d.n - 1) * 100 } : null;
}

export class DriftRuns {
  // L: the lobby (its tables, tickets, limits and broadcast); tools: its helpers { json, gunzip, cleanName, cleanCar, badName }; rules: the course's RULES
  constructor(L, tools, rules) {
    this.L = L; this.t = tools; this.R = rules;
    this.on = new Map();                    // sid: { t0, id, car, last, ys } the run on now
    this.done = new Map();                  // sid: [{ ms, took, ys, at, car, name, used }] the last finished
    this.list = null; this.counting = null;
    L.sql.exec('CREATE TABLE IF NOT EXISTS driftruns (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, car TEXT NOT NULL, pts INTEGER NOT NULL, judges INTEGER NOT NULL, ms INTEGER NOT NULL, at TEXT NOT NULL, sid TEXT, ip TEXT, inp TEXT, ty TEXT, hold INTEGER, data BLOB NOT NULL)');
    L.sql.exec('CREATE INDEX IF NOT EXISTS driftruns_pts ON driftruns (pts)');
  }
  // e 's': the slide has begun, ms after the car went by the gate; 'f': the finish, ms after the gate by the run's clock; 'x': given up
  // (who: the driver as the server knows them, { car, name })
  mark(sid, e, ms, now = Date.now(), id = null, who = null) {
    if (!sid) return;
    ms = Math.round(Number(ms));
    if (e === 's') { if (ms >= 0) this.on.set(sid, { t0: now - Math.min(ms, LATE), id, car: who?.car, last: 0, ys: [] }); if (this.on.size > 400) this.sweep(now); return; }
    const r = this.on.get(sid);
    this.on.delete(sid);
    if (e !== 'f' || !r || !(ms > 0 && ms <= (MAX_S + 5) * 1000) || r.car !== who?.car) return;
    const l = this.done.get(sid) || [];
    l.push({ ms, took: now - r.t0, ys: r.ys, at: now, car: r.car, name: who?.name });
    if (l.length > KEEP) l.shift();
    this.done.set(sid, l);
    if (this.done.size > 400) this.sweep(now);
  }
  sweep(now) {
    for (const [k, r] of this.on) if (now - r.t0 > 2 * MAX_S * 1000) this.on.delete(k);
    for (const [k, l] of this.done) if (now - l[l.length - 1].at > 600000) this.done.delete(k);
  }
  // where a car on a run is and how it is turned, as its positions come in
  place(sid, x, z, yaw, now = Date.now(), id = null) {
    const r = this.on.get(sid);
    if (!r || (r.id && id && r.id !== id) || now - r.last < SEEN_MS || r.ys.length >= PLACES || !Number.isFinite(x) || !Number.isFinite(z) || !Number.isFinite(yaw)) return;
    r.last = now;
    r.ys.push(Math.round((now - r.t0) / 100), Math.round(x * 10), Math.round(z * 10), Math.round(yaw * 1000));
  }
  void(sid) { this.on.delete(sid); }
  top() {
    return (this.list ??= this.L.sql.exec("SELECT id, name, car, pts, judges, ms, at, inp, COALESCE(ty, 'road') AS ty FROM driftruns WHERE hold IS NULL ORDER BY pts DESC, id LIMIT ?", RUN_TOP).toArray()
      .map((r) => ({ id: r.id, name: r.name, car: r.car, pts: r.pts, judges: r.judges, ms: r.ms, at: r.at, ty: r.ty, ...(r.inp ? { inp: r.inp } : {}) })));
  }
  // the rules changed (RUN_V): every kept run is counted again from its drive, once, before the board is read or added to. One that is no whole run by
  // the new ones leaves the board, its drive kept (hold 2, as a lap taken off its board)
  rules() {
    return (this.counting ??= (async () => {
      const { L } = this, { RUN_V } = this.R;
      if (L.meta('driftrun-rules') === String(RUN_V)) return;
      for (const r of L.sql.exec('SELECT id, car, pts, judges, data FROM driftruns WHERE hold IS NULL').toArray()) {
        let j = null;
        try { const d = runData(await this.t.gunzip(new Uint8Array(r.data), 800000)); j = d && judged(d, r.car, this.R); } catch (err) { console.error('drift run recount', r.id, err); continue; }
        if (!j || j.pts < RUN_LEAST) L.sql.exec('UPDATE driftruns SET hold = 2 WHERE id = ?', r.id);
        else if (j.pts !== r.pts || j.judges !== r.judges) L.sql.exec('UPDATE driftruns SET pts = ?, judges = ? WHERE id = ?', j.pts, j.judges, r.id);
      }
      L.setMeta('driftrun-rules', String(RUN_V));
      this.list = null;
    })().catch((err) => { console.error('drift run recount', err); this.counting = null; }));
  }
  // POST /api/run { k, name, car, inp?, ty?, z }: z the run's drive, packed as a lap's, from the gate to the finish
  async take(req, ip) {
    const { L } = this, { json, gunzip, cleanName, cleanCar, badName } = this.t;
    if (L.over(`dr|${ip}`, 12, 60000)) return json({ error: 'too many requests' }, 429);
    await this.rules();
    const text = await req.text();
    if (text.length > 200000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    let name = cleanName(b?.name);
    const car = cleanCar(b?.car, L.city), tk = await L.readTicket(b?.k);
    if (!name || !car || !tk || typeof b?.z !== 'string' || b.z.length > 150000 || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    let bytes, d = null;
    const refuse = (why, told = why.split(':')[0]) => {
      L.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), 'driftrun', car, d ? (d.n - 1) * 100 : 0, name, why, bytes?.length || 0);
      L.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
      return json({ error: `run refused: ${told}` }, 400);
    };
    try { bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0)); d = runData(await gunzip(bytes, 800000)); } catch { return json({ error: 'invalid' }, 400); }
    if (!d) return refuse('shape');
    const run = judged(d, car, this.R);
    if (!run) return refuse('rules: not a whole run');
    const { data, n, f } = d, xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n), yaws = new Float64Array(n), roll = new Float64Array(n);
    for (let i = 0; i < n; i++) { xs[i] = data[i * f] / 100; zs[i] = data[i * f + 1] / 100; ys[i] = data[i * f + 2] / 100; yaws[i] = data[i * f + 3] / 1000; roll[i] = data[i * f + 5] / 1000; }
    // (the marks: a finished run of that length by the server's clock, and the car seen on this drive, turned as it is)
    const seen = (this.done.get(tk.sid) || []).filter((r) => Math.abs(r.ms - run.ms) <= 150);
    if (!seen.length) return refuse('clock: no marks');
    const own = seen.filter((r) => r.car === car);
    if (!own.length) return refuse('driver: driven in another car');
    const fit = own.filter((r) => r.took >= run.ms - UNDER && r.took <= run.ms + OVER);
    if (!fit.length) return refuse(`clock: took ${own[0].took} ms by the server's clock, ${run.ms} by its own`);
    let c = null, mark = null;
    for (const r of fit) { c = driftSeen(r.ys, xs, zs, yaws, r.took); if (seenOk(c)) { mark = r; if (!r.used) break; } }
    if (!mark) return refuse(`seen: ${c.miss} of the ${c.n} places the car was seen at are not the drive's`);
    let lim = null;
    try { lim = await L.carLimit(car); } catch (err) { console.error('car limits', car, err); }
    // (a Rocket's THRUST is allowed on a run, and earns nothing while it blows: ahvdriftrun.js. Its drive says so sample by sample, and one
    // that does not is judged by the motors and the tyres alone)
    let blew = false;
    for (let i = 0; i < n && !blew; i++) blew = (data[i * f + 20] & BLOWS) > 0;
    const j = judgeDrive(xs, zs, ys, lim, { roll, noGas: !blew });
    if (j.why) return refuse(`car: ${j.why} (s over: pull ${j.pull}, grip ${j.grip}, stop ${j.stop}, top ${j.top})`);
    // (one drive is one run: the same one sent again, by a page whose answer was lost, is no second, nor is another drive for it)
    if (mark.used) return json({ ok: true, kept: false, pts: run.pts, judges: run.judges });
    mark.used = true;
    name = cleanName(mark.name) || name;
    if (run.pts < RUN_LEAST) return json({ ok: true, kept: false, pts: run.pts, judges: run.judges });
    // (a name under a racist slur: answered as kept, and not kept)
    if (badName(name)) return json({ ok: true });
    const had = L.sql.exec('SELECT MAX(pts) AS p FROM driftruns WHERE name = ? COLLATE NOCASE AND car = ? AND hold IS NULL', name, car).one().p;
    if ((had != null && had >= run.pts) || L.over(`DR|${ip}`, 40, 3600000)) return json({ ok: true, kept: false, pts: run.pts, judges: run.judges });
    const inp = typeof b.inp === 'string' && /^[a-z]{1,12}$/.test(b.inp) ? b.inp : null, ty = TYRES.includes(b.ty) ? b.ty : null;
    L.sql.exec('INSERT INTO driftruns (name, car, pts, judges, ms, at, sid, ip, inp, ty, data) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', name, car, run.pts, run.judges, run.ms, new Date().toISOString(), tk.sid, ip, inp, ty, bytes);
    // (one line a name in each car, and the table keeps its best 500)
    L.sql.exec('DELETE FROM driftruns WHERE name = ? COLLATE NOCASE AND car = ? AND pts < ? AND hold IS NULL', name, car, run.pts);
    L.sql.exec('DELETE FROM driftruns WHERE hold IS NULL AND id NOT IN (SELECT id FROM driftruns WHERE hold IS NULL ORDER BY pts DESC, id LIMIT 500)');
    const before = JSON.stringify(this.list || null);
    this.list = null;
    const top = this.top();
    if (JSON.stringify(top) !== before) L.broadcast({ t: 'dr', top });
    return json({ ok: true, kept: true, pts: run.pts, judges: run.judges, place: top.findIndex((r) => r.car === car && r.name.toLowerCase() === name.toLowerCase()) + 1 || null });
  }
  // GET /api/run?id=: a kept run's replay, its samples gzipped as they came, whose it is and what it scored in headers
  replay(id) {
    const r = id > 0 && this.L.sql.exec('SELECT name, car, pts, judges, ms, data FROM driftruns WHERE id = ? AND hold IS NULL', id).toArray()[0];
    if (!r) return this.t.json({ error: 'no replay' }, 404);
    return new Response(r.data, { headers: { 'content-type': 'application/octet-stream', 'cache-control': 'no-store', 'x-ms': String(r.ms), 'x-pts': String(r.pts), 'x-judges': String(r.judges), 'x-car': r.car, 'x-name': encodeURIComponent(r.name) } });
  }
}
