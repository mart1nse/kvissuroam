// The Biķernieki speedway's timed lap on the page (Riga, ?riga=1&city=riga; Martin, 27 Dec 2026: "build also the speedway track"): the rallycross's
// lap (rxlap.js: its clock, limits, panel and split) on the oval's own course and rules (speedwayrules.js), as Riga's room's track 'speed'. What
// main.js does for such a lap at a dozen places is gathered here, so it only asks `speed` there. G: main.js's own things, those that change as functions.
import { createRxLap } from './rxlap.js';
import { createRecorder } from './replay.js';
import { courseWay } from './startlane.js';
import { beforeLine, createStartGates } from './gatezone.js';
import { SPEED_TRACK, SPEED_RX } from './speedwayrules.js';

const { P, N, WL, WR, NX, NZ, CPS, FINISH_I, inBox, where, spawnPose } = SPEED_RX;
const HOME_MS = 5000;             // H goes back to the oval while the car is on it, and this long after
// inside the fence: on its shale or the grass, not on the circuit's straight beside it
const F = P.map(([x, z], i) => [x - NX[i] * (WR[i] + 0.5), z - NZ[i] * (WR[i] + 0.5)]);
function here(x, z) {
  if (!inBox(x, z)) return false;
  let odd = false;
  for (let i = 0, j = N - 1; i < N; j = i++) if ((F[i][1] > z) !== (F[j][1] > z) && x < ((F[j][0] - F[i][0]) * (z - F[i][1])) / (F[j][1] - F[i][1]) + F[i][0]) odd = !odd;
  return odd;
}

export function createSpeedTrack({ race, mp, raceMode, audio, stats, driving, car, timedOn, onStart }) {
  let at = -1e9, shown = false, shape = null;
  const lap = createRxLap({
    rules: SPEED_RX, track: SPEED_TRACK, names: { lg: 'SPEEDWAY', sm: 'SW' }, key: 'kvissuroam.speedLaps.riga', own: here,
    rec: createRecorder(mp.pose),
    // (every lap's drive and the laps given up, for its worn line later: src/race/laplines.js LINE_SPEED)
    onPart: (trace, kind, id) => mp.sendRxLine(trace, id, { part: kind, track: SPEED_TRACK }),
    onSplit: (t, rec, fin) => mp.lapTell(fin ? 'f' : 'c', t * 1000, rec != null ? rec * 1000 : null),
    canStart: () => driving() && !raceMode()?.ghost && !raceMode()?.holding,
    hidden: () => !!race.running,
    onLap(l, info) {
      timedOn(SPEED_TRACK);
      stats.short(SPEED_TRACK, 'finish', l.car);
      mp.lapMark('f', l.ms - (l.pen || 0) * 1000);
      if (info.trace) mp.sendRxLine(info.trace, l.car, { ms: l.ms, pen: l.pen || 0, track: SPEED_TRACK });
      if ((info.send || info.record) && !l.loop) mp.submitLap({ ...l, cp: l.splits ? CPS.join(',') : undefined }, info.trace);
      const m = raceMode();
      if (m && !m.ghost) m.lap(l, { rec: info.record, prev: info.prev, own: info.mine });
      else if (info.record) audio.chime?.('lapRecord');
    },
    onEvent(k) {
      if (k === 'start' && race.running) { race.cancel('CIRCUIT LAP CANCELLED', false, 'reset', true); lap.note('CIRCUIT LAP CANCELLED'); }
      if (k === 'lap') { mp.lapMark('s'); mp.lapTell('s'); timedOn(SPEED_TRACK); onStart(); }
      if (k === 'cancel') mp.lapTell('x');
      if (k === 'lap' || k === 'cancel' || k === 'pen') stats.short(SPEED_TRACK, k === 'lap' ? 'start' : k === 'cancel' ? 'x' : 'pen');
    },
    bestFor: (id) => mp.bestFor(id, SPEED_TRACK),
    refFor: (id) => mp.refFor(id, CPS.join(','), SPEED_TRACK),
  });
  return {
    lap, spawnPose,
    get running() { return lap.running; },
    get on() { return lap.on; },
    here,
    // the way from its spawn (or the straight before it, where the gate's portal comes out) to its line, where a car just put there passes through the others, and the last 60 m before the line, where one that stands is in nobody's way
    way: courseWay(SPEED_RX, 208), gate: createStartGates([beforeLine(P, FINISH_I, Math.max(WL[FINISH_I], WR[FINISH_I]), 60)]),
    // metres to its middle line, 0 on it (the board's nearest track)
    away: (x, z) => (here(x, z) ? 0 : where(x, z).d),
    // H: is the car on it, or was it just now
    get back() { if (race.running) return false; const c = car(); return here(c.x, c.z) || performance.now() - at < HOME_MS; },
    put() { at = performance.now(); },
    teleported(keep) { lap.teleported(); if (!keep) at = -1e9; },
    update(c, id, short, inp) {
      lap.update(c, id, short, inp);
      const on = (lap.on || lap.running) && !race.running;
      if (on) at = performance.now();
      if (on !== shown) { shown = on; document.body.classList.toggle('onspeed', on); }       // (the circuit's panel makes room, src/style.css)
    },
    // the oval on both maps, no road of the map's own: its ring, the way round and the line
    stroke(ctx, wide, core, arrow) {
      if (!shape) {
        const ring = new Path2D(), way = new Path2D(), line = new Path2D(), f = FINISH_I;
        for (let i = 0; i < N; i += 3) { if (i) ring.lineTo(P[i][0], P[i][1]); else ring.moveTo(P[i][0], P[i][1]); }
        ring.closePath();
        for (let i = f + 40; i < f + N - 20; i += 64) {
          const j = i % N, [x, z] = P[j], fx = -NZ[j], fz = NX[j];
          way.moveTo(x + fx * 6, z + fz * 6); way.lineTo(x - fx * 4 + NX[j] * 5, z - fz * 4 + NZ[j] * 5); way.lineTo(x - fx * 2, z - fz * 2); way.lineTo(x - fx * 4 - NX[j] * 5, z - fz * 4 - NZ[j] * 5); way.closePath();
        }
        line.moveTo(P[f][0] + NX[f] * (WL[f] + 2), P[f][1] + NZ[f] * (WL[f] + 2)); line.lineTo(P[f][0] - NX[f] * (WR[f] + 2), P[f][1] - NZ[f] * (WR[f] + 2));
        shape = { ring, way, line };
      }
      ctx.lineJoin = 'round'; ctx.lineCap = 'butt';
      ctx.strokeStyle = 'rgba(255,43,214,.62)'; ctx.lineWidth = wide; ctx.stroke(shape.ring);
      ctx.strokeStyle = 'rgba(255,225,245,.95)'; ctx.lineWidth = core; ctx.stroke(shape.ring);
      if (arrow) { ctx.fillStyle = '#fff'; ctx.strokeStyle = 'rgba(120,10,120,.9)'; ctx.lineWidth = 1.6; ctx.stroke(shape.way); ctx.fill(shape.way); }
      ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(3, core * 0.8); ctx.stroke(shape.line);
    },
  };
}
