// Ahvenisto's drift runs on the page (Martin, 25 Dec 2026: "so that both drift and track are dirvable at the same time. add clipping
// zones and ... the best scoring system you can do"): when a run begins and ends, what the screen shows of it, its lights on the road.
// What it is worth is src/race/ahvdriftrun.js's; the board and its replays are worker/driftruns.js's and src/net/multiplayer.js's.
//
// The timed lap and the drift layout share the main straight and the way down to the loop, so nothing has to be chosen: every car that comes
// past the gate is written down, ten times a second, and becomes a run once it is sideways by the cone. Its box then stands beside the
// running lap's clock (Martin, that evening: "drift score can essentially always start even on a timed regular circuit lap and if you dont turn
// onto the drift part that leaves the main road, you just leave the drift scoring part and overlays. vice versa also when you turn
// onto the drift corner, then your lap time stops"; 26 Dec: "if i open the drift start scoring line, then drift score is shown in addition to
// the timer") and stays there, sliding or not, until the road parts: round the loop the lap ends without a word (src/race/ahvdrift.js)
// and the box has the place to itself; on along the circuit, or onto the rallycross's gravel, the run is over, the box goes without a
// word and nothing of it is kept (src/race/ahvturns.js). What the slide costs the lap are its own track limits' seconds. On a lap of the rallycross
// and in an online race there is no run. From the DRIFT button (or H after it), and round after round, the box stands there from the start.
// That button puts the car on the grid before the line (he, 26 Dec: "add new spawn places for drift (before the gantry)"), so the laps' clocks
// begin beside its box as for anybody; but it was the run that was asked for (`asked`), so its edges glow instead of the circuit's until the road parts.
//
// Its walls give a little (`world.softWalls`, src/cars/softwall.js; Martin, the same day: "so there is less of a sudden impact when
// clipping the rear in the outside barrier ... so you can just get away with a few brushes there") by the course while no timed lap
// runs: a lap's walls and rails are as hard as they were, the circuit's and the rallycross's alike. On the run that was asked for they give
// beside the lap's clock too, but only sideways, and the first that does ends that lap without a word: no lap is ever driven against a soft wall.
// And on a lap that has plainly become a run (30 Dec 2026; he, of the flick down from the first bend: "when I go into the wall slightly with the rear when
// drifting it wants to bog down into the wall": the lap's clock was on beside his slide, and that wall takes the speed of whoever leans on it, 85 km/h to 47 in a
// second): DRIFTED s sideways since the first bend, and AT_ANGLE degrees now. The wall that gives ends that lap too, without a word. They stay soft for
// FLICK s after the slide, as the tail comes round from one side to the other.
//
// The box is the drift pill of KART and Vantaa's kart track (src/race/drifthud.js: the points, the combo and its line, the angle, the
// points at stake at the bottom, the light under the car, the marks that fly up, the soft sounds) with the nine zones under it, each
// filling as it was filled, and the judges' score beside them in small. The nine zones' own ground is lit (src/race/ahvzonelights.js), and the course's
// edges glow (Martin, 26 Dec 2026: "perhaps show the halo edges for drift track too"; src/world/hml/drifthalo.js): round the loop as long as no lap
// has gone another way, a lap still on its way to the fork among them, and all round, in the circuit's place, once a run has the track to itself or a car
// with no lap on has turned into the loop. The rallycross's are out for as long as somebody drifts (`drifting`; he, that evening, of one that ran across the
// loop: "when drift is ongoin, perhaps do not show the rallycross edge halos? show drift course ones instead").
import { setText } from '../settext.js';
import { dimsOf } from './raplalimits.js';
import { holdOf } from './driftscore.js';
import { createDriftHud, driftBest, driftTyres, fmtDrift, DRIFT_ROW, DRIFT_BEST } from './drifthud.js';
import { otherTurn } from './ahvturns.js';
import { inLane } from './ahvdrift.js';
import { createZoneLights } from './ahvzonelights.js';
import { driftJudge, onCourse, wayAt, fmtRun, ZONES, GATE, FINISH, HOME, PERFECT, RUN_COMBO, RUN_V, BLOWS } from './ahvdriftrun.js';
import DRIFT from '../world/hml/ahvenisto-drift.json';

const KEY = 'kvissuroam.driftRuns.hameenlinna', KEPT = 60;
const STAY = 14, STAY_OVER = 5;           // s the box stays after a finish, after a run that ended early
const SHOW = 0.6;                         // s into the slide before the box shows to somebody who did not ask for a run
const HELD = 0.5;                         // s sideways before it shows beside a timed lap's clock: a twitch on the way through opens nothing
const DRIFTED = 1, AT_ANGLE = 20, FLICK = 0.8;     // (see the head)
const BY_CONE = 'THE SLIDE BEGINS BY THE CONE';
const SIGN = [290, 580];                  // m along it: from the first bend's end to just before the roads part, the sign over them shows
const FORK = 625;                         // m along the course: a lap past it has gone on along the circuit
const INTO = 12;                          // m along the loop past the fork: turned into it
const FAR = 45, FAR_S = 1.5;              // m from the course for so long: no longer on it
const X0 = Math.min(...DRIFT.mid.map((p) => p[0])) - FAR, X1 = Math.max(...DRIFT.mid.map((p) => p[0])) + FAR;
const Z0 = Math.min(...DRIFT.mid.map((p) => p[1])) - FAR, Z1 = Math.max(...DRIFT.mid.map((p) => p[1])) + FAR;

// where the DRIFT button puts the car: in the middle of the grid, 20 m before the line and its gantry, where he stood in his picture (in the event's
// start boxes just past the line until then): straight back along the course's middle, which begins 2 m before the line
const BACK = 22, [FROM, TO] = [DRIFT.mid[1], DRIFT.mid[16]], WAY = Math.hypot(TO[0] - FROM[0], TO[1] - FROM[1]);
export const DRIFT_SPAWN = { x: FROM[0] - (TO[0] - FROM[0]) / WAY * BACK, z: FROM[1] - (TO[1] - FROM[1]) / WAY * BACK, yaw: Math.atan2(TO[0] - FROM[0], -(TO[1] - FROM[1])) };

// (his runs by the rules of now: points of others do not compare)
const load = () => { try { const l = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(l) ? l.filter((r) => r.v === RUN_V) : []; } catch { return []; } };

// race: the timed lap (src/race/race.js); rec: a recorder of the runs' own (replay.js); racing(): in an online race;
// onMark(e, ms): 's' a slide has begun, ms after the gate, 'f' the finish, 'x' given up; onRun(run, trace, best): a run came to its finish;
// silent(): the car is on the rallycross's way, where there is no run; lapsOff(asked): the laps' clocks stop, THRUST having been used,
// without a word where the run was asked for
export function createDriftRuns({ scene, world, race, rec, screenAt, sound, chime = null, racing, onMark, onRun, onEvent = null, silent = () => false, look = () => null, lapsOff = () => {}, halo = null, sign = null }) {
  const J = driftJudge(), panel = document.querySelector('#lap'), runs = load();
  const box = document.createElement('div');
  box.className = 'lrun';
  box.innerHTML = `${DRIFT_ROW}<div class="zs">${ZONES.map((z) => `<i class="${z.out ? 'o' : 'n'}"><u></u><b>${z.n}</b></i>`).join('')}</div><div class="jd"><span class="lbl">JUDGES</span><b>0.0</b><span class="of">/100</span></div><div class="pt"></div><div class="rn"></div>${DRIFT_BEST}`;
  panel.appendChild(box);
  const cells = [...box.querySelectorAll('.zs i')], fills = cells.map((c) => c.firstChild), elJ = box.querySelector('.jd b'), elP = box.querySelector('.pt'), elN = box.querySelector('.rn');
  let looked = null;            // (whose drift run is watched)
  const best = driftBest(box.querySelector('.ldr')), lights = createZoneLights(scene, world);
  let shown = false, armed = false, asked = false, prev = null, prevT = 0, clock = 0, carT = null, until = 0, farT = 0, slidT = 0, told = false, dims = null, hold = 2, carWas = null, nextWas = -2, judged = -1, judgedAt = 0, note = null, top = null, me = '';
  let lostN = 0, bankedN = 0, loss = '';          // (since the last frame: points lost, made safe, and what went wrong)
  let ended = 0, stood = 0, beside = false, alone = false, held = 0, sideT = -9, into = 0;       // (ended: the last run's points while they stand; stood: 1 finished, 2 over; held: s of this run sideways; into: m along the loop with no lap on)
  const tyT = { road: 0, gravel: 0 }, inpT = {};
  const at = { s: 0, off: 0, i: 0, d: 0 }, turned = otherTurn();
  // (the pill's own view of the run: what goes on stands still once the run has ended)
  const score = {
    step() {}, reset() {},
    get points() { return J.points; }, get live() { return J.on && J.live; }, get combo() { return J.on || stood ? J.combo : 1; }, get angle() { return J.on ? J.angle : 0; },
    get lost() { return J.on && J.dropped; }, get spun() { return J.on ? J.spun : 0; }, get chain() { return J.on ? J.chain : 0; }, get grace() { return J.on ? J.grace : 1; }, get bestCombo() { return J.bestCombo; },
  };
  const hud = createDriftHud({ scene, panel, rec: { get on() { return shown; }, tap() {} }, screenAt, sound, score, comboMax: RUN_COMBO, word: 'AT STAKE', gone: 'LOST' });
  const events = [];
  rec.tap((buf, i) => {
    if (!J.waiting && !J.on) return;
    J.step(buf[i] / 100, buf[i + 1] / 100, buf[i + 3] / 1000, dims, hold, (buf[i + 20] & BLOWS) > 0);
    if (J.spun > lostN) lostN = J.spun;
    if (J.banked) bankedN = J.banked;
    if (J.loss) loss = J.loss;
    if (J.zone >= 0) events.push(J.zone, J.gaveOf === 'zone' ? J.gave : 0); else if (J.gaveOf === 'switch') events.push(-1, J.gave);
  });
  const say = (t, cls = '') => { const k = t + cls; if (k === note) return; note = k; elN.textContent = t; elN.className = `rn ${cls}`; };
  const cellPut = (k, v) => { if (v < 0) cells[k].classList.remove('hit'); cells[k].classList.toggle('done', v >= 0); cells[k].classList.toggle('full', v >= PERFECT); fills[k].style.transform = `scaleY(${v > 0 ? v.toFixed(2) : 0})`; };
  let filled = -1;
  function touch(k) {
    const far = k < 0 ? 0 : J.along(k);
    if (!(far > 0)) return;
    if (!lights.hit(k)) { cells[k].classList.add('hit'); filled = -1; }
    lights.fill(k, far);
    const v = J.filling(k); if (v !== filled) { filled = v; fills[k].style.transform = `scaleY(${v.toFixed(2)})`; }
  }
  const fresh = () => { for (let k = 0; k < ZONES.length; k++) cellPut(k, -1); lights.fresh(); elP.textContent = ''; judged = -1; ended = 0; stood = 0; };
  fresh();
  const giveUp = () => { if (told) onMark('x', 0); told = false; held = 0; sideT = -9; rec.cancel(); J.reset(); events.length = 0; };
  // off onto another road, or into a race: whatever was on is gone, its box with it
  const away = () => { giveUp(); armed = asked = false; until = 0; stood = 0; into = 0; turned.reset(); };

  function finish(car, carId, carShort) {
    const m = J.marks(), pts = J.points, jud = J.judges, trace = rec.cancel(0), was = runs.reduce((a, r) => Math.max(a, r.pts), 0);
    told = asked = false; ended = pts; stood = 1; until = clock + STAY;
    if (trace) onMark('f', trace.ms);
    armed = true;                                  // (he is drifting: the next time round is a run at once, until he drives away)
    const run = { v: RUN_V, pts, judges: jud, ms: trace?.ms || Math.round(J.time * 1000), car: carId, carShort, at: new Date().toISOString(), ty: driftTyres(tyT, car.tyres), zones: [...J.zones].map((v) => Math.round(v * 100)), inp: Object.entries(inpT).sort((p, q) => q[1] - p[1])[0]?.[0] || 'kb' };
    runs.push(run); if (runs.length > KEPT) { runs.sort((a, b) => b.pts - a.pts); runs.length = KEPT - 10; }
    try { localStorage.setItem(KEY, JSON.stringify(runs)); } catch { /* private mode */ }
    setText(elJ, fmtRun(jud));
    elP.textContent = `LINE ${m.line.toFixed(0)} · ANGLE ${m.angle.toFixed(0)} · STYLE ${m.style.toFixed(0)}${m.off ? ` · −${m.off}` : ''}`;
    const record = pts > was;
    say(record ? (was ? `YOUR BEST RUN · +${fmtDrift(pts - was)}` : 'YOUR FIRST RUN') : 'RUN DONE', record ? 'good' : '');
    if (record) chime?.('record');
    best(runs.map((r) => ({ drift: r.pts })), top, me);
    onEvent?.('finish', carId);
    onRun(run, trace, record);
  }

  return {
    runs,
    get armed() { return armed; }, get shown() { return shown; }, get on() { return J.on; },
    get alone() { return alone; },                 // (no lap beside it, or one nobody asked for: the circuit's own glowing edges give way to the course's)
    get drifting() { return shown || J.on || alone; },      // (the rallycross's edges are out meanwhile: src/race/ahvtracks.js)
    // a car with thrusters (Martin, 27 Dec 2026: "open up tesla for ahvenisto drifting"): on a run somebody is out for THRUST works, whatever
    // clock runs beside it, and earns nothing while it blows (ahvdriftrun.js); there is no FLIP
    get thrust() { return armed && farT < 1; },
    get noFlip() { return J.on || (armed && rec.on); },
    judge: J,
    // the DRIFT button and H after it: the car stands on the grid before the line, the box shows at once
    begin() { giveUp(); fresh(); armed = asked = true; prev = null; until = 0; farT = 0; say(BY_CONE); },
    // put anywhere else: whatever was on is off
    off() { away(); prev = null; },
    // a lap has begun over the line, which all of it starts from: a run that has come round to it ends there, by the next tenth of a second of its
    // drive (its finish is that line); one left lying half way is no longer on
    line() { if ((!J.on && !rec.on) || (J.on && J.s > FINISH - HOME)) return; giveUp(); if (armed) { fresh(); say(BY_CONE); } },
    board(list, name = '') { top = list; me = name; best(runs.map((r) => ({ drift: r.pts })), top, me); },
    // every frame of driving, after the lap's own
    update(car, carId, carShort, inp = 'kb') {
      const x = car.x, z = car.z, t0 = carT;
      clock += carT == null ? 0 : Math.max(0, Math.min(0.25, car.time - carT)); carT = car.time;
      if (carId !== carWas) { if (carWas !== null) giveUp(); carWas = carId; dims = dimsOf(car.spec); hold = holdOf(car.spec); hud.car(car.spec); prev = null; }
      const other = racing() || silent(), near = x > X0 && x < X1 && z > Z0 && z < Z1 && !other;
      if (other && (armed || until || J.on || rec.on)) away();
      if (world.softWalls && race.running && car.gaveAt > t0) race.cancel('', false, 'off', true);
      // (THRUST is no part of a timed lap: the clocks beside the run are over with its first breath)
      if (armed && car.thrustN > 0) lapsOff(asked);
      world.softWalls = near && farT < 1 && (!race.running || (J.on && clock - sideT < FLICK));
      if (!near) { if (J.on || rec.on) giveUp(); farT = 9; }
      else {
        const s0 = at.s, was = prev;
        onCourse(x, z, at);
        farT = Math.abs(at.off) > FAR ? farT + (clock - prevT) : 0;
        if (was && Math.hypot(x - was.x, z - was.z) > 12) { if (J.on || rec.on) giveUp(); }
        else if (was && (armed || until || J.on || into > INTO) && turned.step(x, z, x - was.x, z - was.z, at.d)) away();
        // the gate: forwards over it on the road, along the course, not standing and not in the air (come back to it, a run begins anew)
        else if (was && s0 < GATE && at.s >= GATE && at.s - s0 < 12 && Math.abs(at.off) < 6 && Math.cos(car.yaw - wayAt(at.i)) > 0.85 && car.vx > 4) {
          giveUp(); tyT.road = tyT.gravel = 0; for (const k in inpT) inpT[k] = 0;
          if (armed || until) { fresh(); until = 0; if (armed) say(''); }
          rec.begin(prevT + (clock - prevT) * (GATE - s0) / (at.s - s0));
        }
        // (into the loop: forwards along it, its metres one after another; there till the line, another road or far from it)
        if (race.running) into = 0;
        else if (was && into <= INTO) { const m = at.s - s0; if (at.s > FORK && m > -1 && m < 12 && inLane(x, z)) into = Math.max(0, into + m); else into = 0; }
        prev = was || {}; prev.x = x; prev.z = z;
      }
      const ran = rec.on, dt = Math.max(0, clock - prevT);
      rec.frame(clock, car);
      if (ran) {
        const ty = car.tyres === 'gravel' ? 'gravel' : 'road', q = Math.min(0.1, dt);
        tyT[ty] += q; inpT[inp] = (inpT[inp] || 0) + q;
        if (J.on && !told) { told = true; slidT = clock; for (let k = 0; k < ZONES.length; k++) cellPut(k, -1); lights.fresh(); elP.textContent = ''; say(''); stood = 0; onMark('s', Math.round(J.time * 1000)); onEvent?.('start', carId); }
        // a zone behind the car, a quick change of side: marked in the box and flown up to it
        for (let j = 0; j < events.length; j += 2) {
          const k = events[j], g = events[j + 1];
          if (k < 0) { if (shown) hud.fly(`SWITCH +${fmtDrift(g)}`, car); continue; }
          const v = J.zones[k];
          cellPut(k, v); lights.done(k, v);
          if (shown) { hud.fly(v >= PERFECT ? `PERFECT +${fmtDrift(g)}` : g ? `ZONE ${ZONES[k].n} · ${Math.round(v * 100)}% +${fmtDrift(g)}` : `ZONE ${ZONES[k].n} MISSED`, car); if (v > 0.3) sound?.('step', v >= PERFECT ? 5 : 2); }
        }
        events.length = 0;
        if (loss && shown) say(lostN ? `${loss} · −${fmtDrift(lostN)}` : loss, 'bad');
        else if (car.thrustN > 0 && shown && (J.on || J.waiting)) say('THRUST · NO POINTS', 'bad');
        else if (bankedN >= 200 && shown && J.on) say(`BANKED ${fmtDrift(bankedN)}`, 'good');
        lostN = bankedN = 0; loss = '';
        if (J.finished) finish(car, carId, carShort);
        else if (J.over) {
          const why = J.why, seen = shown && told;
          if (told) onMark('x', 0);
          rec.cancel();
          if (told) onEvent?.('over', carId);
          // (on a lap of the circuit or the rallycross that has only gone on its own way: nothing to be told)
          if (why && seen && !race.running && !silent()) { ended = J.points; stood = 2; until = clock + STAY_OVER; say(`RUN OVER · ${why}`, 'bad'); }
          // (gone from the course for good, or through without a slide: the box is ready for the next one)
          else if (armed) { J.reset(); fresh(); say(BY_CONE); }
          told = false;
        }
      }
      prevT = clock;
      if (farT > FAR_S) { armed = asked = false; into = 0; }
      if (until && clock > until) { until = 0; if (!armed) stood = 0; else if (!J.on) { J.reset(); fresh(); say(BY_CONE); } }
      // ---- the box
      if (J.on && J.live) { held += Math.min(0.1, dt); if (asked || (held > DRIFTED && Math.abs(J.angle) >= AT_ANGLE)) sideT = clock; }
      const want = armed || !!until || (J.on && (held > HELD || (!race.running && clock - slidT > SHOW)));
      if (want && race.running !== beside) { beside = race.running; panel.classList.toggle('lapping', beside); }
      if (want !== shown) { shown = want; panel.classList.toggle('run', want); if (want) best(runs.map((r) => ({ drift: r.pts })), top, me); }
      const next = shown && (J.on || (armed && !stood)) ? J.next : -1;
      if (next !== nextWas) { if (nextWas >= 0) cells[nextWas].classList.remove('next'); if (next >= 0) cells[next].classList.add('next'); nextWas = next; }
      // the zone he is in fills on the road and in the box as the wheel goes through it, and answers the first touch at once
      if (J.on) touch(J.next);
      // the edges: with no lap on, or on one that has yet to come to the fork, the loop's; with the track to himself all of them
      const here = farT < 1 && !other, early = race.running && at.s < FORK && Math.abs(at.off) < 14;
      alone = here && (race.running ? asked : shown || into > INTO);
      // (another car watched: round a drift run's replay all of it, its nine zones lit with it, on a lap's none; look() in main.js, seenTrack)
      const L = look(), run = L?.lap === 'driftrun';
      if (L) { if (run && looked !== L.who) lights.fresh(); looked = L.who; } else looked = null;
      halo?.mode(L ? (run ? 'all' : L.lap || L.edgesOff ? 'off' : 'own') : alone ? 'all' : here && (!race.running || early) ? 'own' : 'off');
      // (the sign over the fork: to whoever comes down to it with the choice still his)
      sign?.show(here && (!alone || race.running) && at.s > SIGN[0] && at.s < SIGN[1] && Math.abs(at.off) < 14);
      lights.show(L ? run : shown && !stood, L ? !L.lap && !L.edgesOff : here && !race.running, L ? -1 : next, clock);
      if (shown && J.on && clock - judgedAt > 0.4) { judgedAt = clock; const j = J.judges; if (j !== judged) { judged = j; setText(elJ, fmtRun(j)); } }
      else if (shown && !J.on && !stood && judged !== 0) { judged = 0; setText(elJ, '0.0'); }
      hud.frame(car, clock, shown);
    },
  };
}
