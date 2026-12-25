// What Ahvenisto's drift runs' board takes (src/race/ahvdriftrun.js, worker/driftruns.js): a file of its own so that the pages of
// the other cities, which only show the board, do not carry the scorer with the drift layout's plan.
export const RUN_TOP = 20;                                // lines on the board
export const RUN_LEAST = 1000;                            // points a run needs to be on it
export const fmtRun = (tenths) => (tenths / 10).toFixed(1);
