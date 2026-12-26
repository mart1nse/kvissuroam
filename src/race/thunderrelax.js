// Where the Helsinki Thunder circuit's track limits lie further out than its wall (Martin, 26 Dec 2026, of the overhead picture with the
// limits on it: "i think looks good! added one run off allowance", with one pink line round the mouth of the side street behind the
// opening on the left at 1,574 to 1,587 m). As Ahvenisto's (ahvrelax.js): a line on the ground [x, z] from one point on the track's edge
// round to another on the same edge; the ground between it and the edge counts as the track, and the limit's metres are counted from
// the line there (raplalimits.js). Read off his drawing at 5 px a metre, within 0.2 m of the middle of his stroke; its two ends
// (1.4 and 1.1 m short) run on to the edge. The houses either side of the street stand inside it and are as solid as they were.
export const THUNDER_RELAX = [
  // 1572 to 1588 m, left
  [[1484.81,7840.87],[1485.2,7839.5],[1489.1,7836.6],[1491.9,7833],[1495.9,7826.7],[1498.6,7823.7],[1502.7,7817.7],[1507.8,7811.7],[1513.8,7802.7],[1516.3,7799.7],[1521.2,7794.7],[1522.3,7791.7],[1522.8,7788.7],[1522.6,7785.7],[1521.6,7782.7],[1519.9,7780.7],[1517.5,7778.9],[1510.1,7776.3],[1505.1,7775.2],[1501.1,7775.2],[1498.1,7776.1],[1494.1,7778.4],[1487.1,7781.6],[1482.6,7787.2],[1476.4,7793],[1470.4,7800.3],[1454.8,7816.3],[1452.5,7819.3],[1451,7822.3],[1450.7,7824.3],[1451.6,7827.3],[1461.8,7839.3],[1464.4,7845.3],[1464.5,7846.93]],
];
