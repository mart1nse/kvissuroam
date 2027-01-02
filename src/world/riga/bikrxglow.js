// The right-hand glowing edge of Biķernieki's rallycross at its first bend (Martin, 2 Jan 2027: "the right hand side halo is cut there, make it a nice curve"). The border itself
// goes straight across the start straight to the corner by the tyre wall, which is a line nobody sees: the limits lie past the barriers (../../race/bikrxrelax.js). So the light alone
// leaves the straight's own edge in one wide arc, lies down along the old tarmac's white line and comes into the kerb round the apex along it (he, the same day, of that line and its
// blocks: "fully straight, make the blue halo also follow it more or less with nice transitions"). No rule asks this file.
const LINE = [[7892.5, -1551.9], [7864.8, -1543.9]];      // that line: PAINT in tools/riga/bikernieki/corner.py, which paints it
const FROM = 30, TO = 109, OUT = 30, IN = 13, BESIDE = 0.35, LAY = 3;      // the border's points the light goes between, how far the arc keeps to its two ends' ways (m), how far before the line the light lies, and where on it the arc ends (m)

export function roundEdge(R) {
  const way = (a, b) => { const x = b[0] - a[0], z = b[1] - a[1], l = Math.sqrt(x * x + z * z); return [x / l, z / l]; };
  const a = R[FROM], u = way(R[FROM - 6], a), v = way(LINE[0], LINE[1]);
  const b = [LINE[0][0] + v[0] * LAY + v[1] * BESIDE, LINE[0][1] + v[1] * LAY - v[0] * BESIDE], c = [a[0] + u[0] * OUT, a[1] + u[1] * OUT], d = [b[0] - v[0] * IN, b[1] - v[1] * IN];
  const on = (t, k) => (1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * c[k] + 3 * (1 - t) * t * t * d[k] + t ** 3 * b[k];
  // (the arc, then the line's own way to the border's point by the kerb; as many points as the border had, evenly along it)
  const fine = Array.from({ length: 401 }, (_, i) => [on(i / 400, 0), on(i / 400, 1)]), far = [0];
  fine.push(R[TO]);
  for (let i = 1; i < fine.length; i++) far.push(far[i - 1] + Math.sqrt((fine[i][0] - fine[i - 1][0]) ** 2 + (fine[i][1] - fine[i - 1][1]) ** 2));
  const out = R.slice();
  for (let i = FROM + 1, k = 1; i < TO; i++) {
    const s = (far[far.length - 1] * (i - FROM)) / (TO - FROM);
    while (far[k] < s) k++;
    const t = (s - far[k - 1]) / (far[k] - far[k - 1]);
    out[i] = [fine[k - 1][0] + (fine[k][0] - fine[k - 1][0]) * t, fine[k - 1][1] + (fine[k][1] - fine[k - 1][1]) * t];
  }
  // (both ends of the straight piece eased, so that it has no corner)
  for (let n = 0; n < 8; n++) { const was = out.slice(); for (let i = 78; i < TO + 8; i++) out[i] = [0, 1].map((k) => was[i][k] + ((was[i - 1][k] - 2 * was[i][k] + was[i + 1][k]) / 4) * Math.min(1, (TO + 8 - i) / 8)); }
  return out;
}
