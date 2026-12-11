// The town's two regulars, kept on the clock so that every player sees them at the same point and their totals
// can be worked out from the time alone (Martin 11 Dec 2026: "number of lifts for lifter and kilometers run for
// runner", on /stats and on a neon plank on top of the squat rack). public/stats.html keeps a copy of these
// figures: change both together.
//
// The lifter on Jänese tänav (janese.js, squatter.js): one squat every 4.6 s, down 1.7 s, a beat at the bottom,
// up 1.2 s, a breath at the top. Live since the merge of #93, 17 Nov 2026 23:41:44 Tartu time. A lift counts when
// he is back up, 3.1 s into its 4.6.
// The jogger in Äksi (aksi.js): 2.3 m/s round his loop on Angerja tänav, never a stop. Live since the merge of #95,
// 17 Nov 2026 23:59:55 Tartu time.
export const LIFT_T0 = Date.UTC(2026, 10, 17, 21, 41, 44);
export const REP_S = 4.6, REP_UP_S = 3.1;
export const RUN_T0 = Date.UTC(2026, 10, 17, 21, 59, 55);
export const RUN_SPEED = 2.3;

// seconds into the lifter's day (his squat's phase is this modulo REP_S)
export const liftClock = (now = Date.now()) => (now - LIFT_T0) / 1000;
export const liftsAt = (now = Date.now()) => {
  const t = liftClock(now);
  return t < REP_UP_S ? 0 : Math.floor((t - REP_UP_S) / REP_S) + 1;
};
export const runMetresAt = (now = Date.now()) => Math.max(0, (now - RUN_T0) / 1000 * RUN_SPEED);
