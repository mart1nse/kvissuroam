// The right-hand glowing edge of Biķernieki's rallycross at its first bend (Martin, 2 Jan 2027: "the right hand side halo is cut there, make it a nice curve"). The border itself
// goes straight across the start straight to the corner by the tyre wall, which is a line nobody sees: the limits lie past the barriers (../../race/bikrxrelax.js). So the light alone
// leaves the straight's own edge in one wide arc and comes to that corner along it. No rule asks this file.
const FROM = 30, TO = 84, OUT = 30, IN = 20;      // the border's points it goes between (1 m apart), and how far it keeps to their own ways (m)

export function roundEdge(R) {
  const way = (a, b) => { const x = b[0] - a[0], z = b[1] - a[1], l = Math.sqrt(x * x + z * z); return [x / l, z / l]; };
  const a = R[FROM], b = R[TO], u = way(R[FROM - 6], a), v = way(b, R[TO + 6]), c = [a[0] + u[0] * OUT, a[1] + u[1] * OUT], d = [b[0] - v[0] * IN, b[1] - v[1] * IN];
  const on = (t, k) => (1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * c[k] + 3 * (1 - t) * t * t * d[k] + t ** 3 * b[k];
  // (as many points as the border had, evenly along the arc)
  const fine = Array.from({ length: 401 }, (_, i) => [on(i / 400, 0), on(i / 400, 1)]), far = [0];
  for (let i = 1; i <= 400; i++) far.push(far[i - 1] + Math.sqrt((fine[i][0] - fine[i - 1][0]) ** 2 + (fine[i][1] - fine[i - 1][1]) ** 2));
  const out = R.slice();
  for (let i = FROM + 1, k = 0; i < TO; i++) { const s = (far[400] * (i - FROM)) / (TO - FROM); while (far[k] < s) k++; out[i] = fine[k]; }
  return out;
}
