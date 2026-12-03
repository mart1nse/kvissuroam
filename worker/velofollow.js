// A velodrome race as the server follows a racer round it (Martin 3 Dec 2026, Tallinn's races on the Pirita velodrome,
// behind the page's ?vrace=1 while it is tried out). The same duties as worker/follow.js does for a circuit, by the
// velodrome's own rules (src/race/veloracerules.js) instead of gates along a lap:
//   the start   seen standing on the grid behind the line (src/race/veloline.js: the grid stands along the course's
//               middle line), not further from there after the lights than a car gets from a standstill; crossing the
//               line after that begins the first lap
//   the laps    the oval's sectors in turn, the line crossed again, VELO_RACE.laps times; every measure EASE in the
//               car's favour (ten places a second cut the bends), so an honest racer is never charged more than its page
//   penalties   the +2 / +5 seconds the racer owes (r.vj.pen), and the loops the page says it drove for them ('rl',
//               r.lp): a loop counts as served when the car is seen to come back down where it went in. What is owed and
//               not served is added to the race time at the finish (worker/race.js settle)
//   out         what cancels a velodrome lap puts a racer out of the race ('cut'), and a jump no car drives keeps its
//               finish from being taken (r.jp), as on a circuit
import { VELO_RACE, nearest, LEN, ahead } from '../src/race/veloline.js';
import { newRaceJudge, raceStep, hopBack } from '../src/race/veloracerules.js';
import { VELO_TRACK, where } from '../src/race/velorules.js';
import { GRID_LINE, VELO_GRID, depthOf } from '../src/race/grid.js';

export const EASE = 0.4;
const STILL = 0.4;               // m between two positions: a car standing
const LAUNCH_A = 14, LAUNCH_HEAD = 0.5, LAUNCH_ROOM = 2.5;
const V_MAX = 110, STEP_ROOM = 1;
const LEAD_MAX = 1500;
const HOP = 20, HOP_V = 100;
const KEEP_MAX = 4000;           // positions kept (3 minutes at ten a second: 1800)
const BACK_AGE = 20, BACK_R = 8, MAX_HOPS = 20;
const GAP_MS = 1500;
const GAP_V = 45;                // m/s: the most a car found again after a gap may have gone round meanwhile
export const MAX_SKIPS = 5;
const LOOP_ROOM = 5;             // m: a loop's places stay this near where it went in (with its size), and it comes back this near
const LOOP_LATE = 1500;          // ms after a loop should have ended that its car may still be seen coming down
const GRID_BOX = depthOf(VELO_GRID) + 4, BOX_LAT = 7;

export function makeVeloCourse() {
  const LAP = { name: 'Velodrome', track: VELO_TRACK };
  const PASS = { length: VELO_RACE.laps };
  function newFollow(race) {
    return { race, n: 0, px: 0, pz: 0, pt: 0, st: null, lead: 0, S: 0, lt: null, L: 0, re: false, at: null, xs: [], zs: [], ys: [], ss: [], as: [], ls: [], back: [], hops: 0, g0: 0, g1: 0, ls0: null };
  }
  // the judge's state lives on the racer's record (it outlives a restart of the server)
  const judgeOf = (r) => (r.vj ||= newRaceJudge(EASE));

  // a loop the racer told of (r.lp): is the server's clock now inside it, and is this place part of it
  function inLoop(r, x, z, now) {
    const l = r.lp;
    if (!l || l.done) return false;
    if (now < l.at - 300 || now > l.at + l.T + LOOP_LATE) return false;
    return Math.hypot(x - l.x, z - l.z) <= l.R + LOOP_ROOM;
  }

  function follow(r, f, x, z, now, go, free = false, st = null, y = 0, lost = null) {
    const first = f.n === 0, px = f.px, pz = f.pz;
    const d = first ? 0 : Math.hypot(x - px, z - pz), da = first ? 0 : now - f.pt;
    let dt = da, sure = false, ds = da;
    if (!first && st != null && f.st != null) {
      ds = (((st - f.st) % 60000) + 60000) % 60000;
      const lead = Math.max(0, f.lead + ds - da);
      if (ds < 10000 && lead <= LEAD_MAX) { f.lead = lead; dt = ds; sure = true; }
      else if (ds >= 10000) ds = da;
    }
    f.S += ds;
    if (lost != null && f.lt != null) { const dl = (((lost - f.lt) % 60000) + 60000) % 60000; if (dl < 10000) f.L += dl; }
    f.lt = lost;
    const keep = (loop = false) => { if (f.xs.length < KEEP_MAX) { f.xs.push(x); f.zs.push(z); f.ys.push(y); f.ss.push(f.S); f.as.push(now); f.ls.push(f.L); if (loop) f.back.push(f.xs.length - 1); } };
    if (first || da > GAP_MS) { f.g0 = first ? r.gs || 0 : f.pt; f.g1 = now; }
    if (first && r.gt != null) f.re = true;
    f.px = x; f.pz = z; f.pt = now; f.st = st; f.n++;
    if (r.fs != null) return '';
    const far = !first && d > (sure ? STEP_ROOM + (free ? 2 : 1) * V_MAX * dt / 1000 : Math.max(HOP, HOP_V * (da / 1000 + 0.3)));
    const here = nearest(x, z);
    if (r.gt == null) {
      // ---- before the line: on the grid (the line at s = 0, the grid behind it, s just under LEN)
      const back = here.s > LEN / 2 ? here.s - LEN : here.s;           // (m from the line, < 0 behind it)
      const inBox = back <= 1 && back > -GRID_BOX && Math.abs(here.lat) < BOX_LAT;
      let ev = '';
      if (inBox && !first && d < STILL) { f.at = back; if (!r.arm) { r.arm = now; ev = 'arm'; } }
      else if (r.arm && now < go - 300 && d >= STILL) { delete r.arm; f.at = null; ev = 'arm'; }
      if (r.arm && !free && now >= go - 300) {
        const s = Math.max(0, now - Math.max(go, r.arm)) / 1000 + LAUNCH_HEAD;
        if (back - (f.at ?? GRID_LINE) > LAUNCH_ROOM + 0.5 * LAUNCH_A * s * s && back < 30) { delete r.arm; f.at = null; return 'arm'; }
      }
      if (!first && !far && r.arm && now >= go) {
        const j = judgeOf(r);
        const e = raceStep(j, px, pz, x, z, dt / 1000);
        if (e?.start) { r.gt = 0; r.gs = now; ev = 'start'; }
        else if (da > GAP_MS && back >= 0 && back < GAP_V * (da / 1000)) { j.started = true; r.gt = 0; r.gs = now; r.sk = (r.sk || 0) + 1; ev = 'start'; }
      }
      if (r.gt == null) return ev;
      f.xs.length = f.zs.length = f.ys.length = f.ss.length = f.as.length = f.ls.length = f.back.length = 0;
      keep();
      return ev;
    }
    // ---- in the race
    const j = judgeOf(r);
    // a loop for a penalty: not judged (it goes up and comes down where it went in); served once seen back there
    const l = r.lp;
    if (l && !l.done) {
      if (inLoop(r, x, z, now)) {
        keep(true);
        if (now >= l.at + l.T - 200 && Math.hypot(x - l.x, z - l.z) <= LOOP_ROOM && f.lin) { l.done = 1; r.vs = Math.min((r.vs || 0) + l.T, (j.pen || 0) * 1000); }
        f.lin = true;
        return '';
      }
      // (gone from it without coming back down where it went in, or never seen in it: not served)
      if (now > l.at + l.T + LOOP_LATE || (f.lin && now > l.at)) { l.done = 2; f.lin = false; }
    }
    f.lin = false;
    keep();
    if (far) {
      let back = false;
      if (f.hops < MAX_HOPS) for (let k = f.xs.length - 1 - BACK_AGE; k >= 0; k--) if (Math.hypot(f.xs[k] - x, f.zs[k] - z) < BACK_R) { back = true; break; }
      // (R: back along the course, the judge's way round with it, see veloracerules.js hopBack)
      if (back) { f.hops++; f.back.push(f.xs.length - 1); hopBack(j, x, z); j.lastS = here.s; j.at = now; return ''; }
      if (!(f.re && f.n < 100)) { r.jp = (r.jp || 0) + 1; return 'jump'; }
      return '';
    }
    if (first || da > GAP_MS) {
      // found again after a gap: on the way round, no further than a car gets meanwhile, the sectors between taken
      // as driven (at most MAX_SKIPS gaps); a line crossed in the gap with the oval driven is a lap. The first place
      // after a restart of the server (a deploy) is such a gap from the last place written down (j.at): the judge's
      // sectors are as old as that, and judged straight on they put every racer out (3 Dec 2026, a SHORT CUT each)
      if ((r.sk || 0) >= MAX_SKIPS || (first && j.at == null)) return '';
      const gap = first ? now - j.at : da;
      const fromS = j.lastS ?? here.s;
      const gone = ((here.s - fromS) % LEN + LEN) % LEN;
      if (gone > GAP_V * (gap / 1000)) return '';
      r.sk = (r.sk || 0) + 1;
      // (the judge's own sectors, by the angle round the oval; past the line in the gap: those from the line to here
      // driven already, or the next lap would come up short of them and not count)
      const sec = where(x, z).sec;
      if (fromS + gone >= LEN && j.j.secs + Math.round((gone / LEN) * 24) >= 24) { j.laps++; j.j.secs = 1 + sec; }
      else j.j.secs += Math.max(0, ((sec - j.j.sec) + 24) % 24);
      j.j.sec = sec; j.lastS = here.s; j.at = now; r.gs = now;
      if (j.laps >= VELO_RACE.laps) { r.fs = now; return 'finish'; }
      return 'gate';
    }
    const e = raceStep(j, px, pz, x, z, dt / 1000);
    j.lastS = here.s; j.at = now;
    if (!e) { if (ahead(f.ls0 ?? here.s, here.s) > 20) { f.ls0 = here.s; r.gs = now; } return ''; }
    if (e.cancel) { r.vc = e.cancel; return 'out'; }
    if (e.finish) { r.fs = now; return 'finish'; }
    if (e.lap) { r.gs = now; f.ls0 = here.s; return 'gate'; }
    if (e.pen) return 'pen';
    return '';
  }

  // the finish in a gap: not believed (a race of five short laps; the page sends its positions all the way)
  const finishInGap = () => null;
  // the seconds owed and not served by loops (ms), added at the finish
  const unserved = (r) => Math.max(0, (r.vj?.pen || 0) * 1000 - (r.vs || 0));
  return { LAP, PASS, PT: null, newFollow, finishInGap, follow, unserved, velo: true, rules: VELO_RACE, judge: { grip: 2.4 } };
}
export const VELO_COURSE = makeVeloCourse();
