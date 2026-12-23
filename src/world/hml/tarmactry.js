// How the real Ahvenisto's tarmac looks, to try (Martin, 23 Dec 2026, of finds 33 and 34 in his recordings: "perhaps you could
// give a few photos how would it look?"): only with ?tarmac=1, off until he says so. Tones laid over the ground photo's own, as
// the drift layout's (roadtex.js `toneOver`: how light, how warm, and the blue of tarmac laid by hand): no picture or piece more.
//  33: the lap's old tarmac a light grey, reddish on the bridge and just after it;
//  34: a newer dark stretch on the back straight, mended patches with straight joints in the stadium and on the climb, and
//      earth and dust carried onto the outside of the bends where cars run wide.
import SHAPE from './ahvenisto-shape.json';

export const TARMAC_TRY = /[?&]tarmac=1/.test(location.search);
const { L, R } = SHAPE, N = L.length;
const tone = (light, warm) => `rgb(${Math.round(light)},${Math.round(127 + warm)},70)`;
// [from m, to m, from, to across the road (0 the left edge, 1 the right), light, warm]
const LAP = [[0, 1036, 214, 3], [1036, 1112, 206, 46], [1112, 1690, 218, 4], [1690, 1762, 142, -4], [1762, 2806, 212, 3]];
const PATCHES = [[92, 101, 0.5, 1, 158, -3], [128, 141, 0, 0.45, 168, 0], [214, 220, 0.3, 1, 150, -4], [396, 409, 0, 0.5, 166, 2], [452, 463, 0.45, 1, 150, -3], [506, 515, 0, 0.55, 172, 0], [842, 866, 0.5, 1, 170, 6],
  [1322, 1334, 0, 0.5, 156, -3], [1604, 1622, 0.48, 1, 168, 0], [2052, 2061, 0, 1, 152, -3], [2412, 2434, 0, 0.5, 170, 2], [2668, 2679, 0.4, 1, 160, -2]];
const DUST = [[1204, 1262, 0.76, 1.05, 236, 60], [1218, 1248, 0.6, 0.8, 228, 36], [1500, 1524, 0.78, 1.05, 236, 60], [2694, 2768, -0.05, 0.2, 234, 52], [286, 322, -0.05, 0.18, 230, 50], [2100, 2130, 0.82, 1.05, 232, 52]];

export function tryTarmac(world) {
  if (!world.vectors) return;
  const out = (world.vectors.toneOver ||= []);
  const at = (m, f) => { const s = ((m / 2) % N + N) % N, i = Math.floor(s), j = (i + 1) % N, t = s - i, x = (E) => E[i][0] + (E[j][0] - E[i][0]) * t, z = (E) => E[i][1] + (E[j][1] - E[i][1]) * t; return [x(L) + (x(R) - x(L)) * f, z(L) + (z(R) - z(L)) * f]; };
  const lay = (m0, m1, f0, f1, light, warm, step) => {
    const a = [], b = [], n = Math.max(1, Math.round((m1 - m0) / step));
    for (let k = 0; k <= n; k++) { const m = m0 + (m1 - m0) * k / n; a.push(at(m, f0)); b.push(at(m, f1)); }
    out.push({ outer: [...a, ...b.reverse()], tone: tone(light, warm) });
  };
  for (const [m0, m1, light, warm] of LAP) for (let m = m0; m < m1; m += 60) lay(m, Math.min(m1, m + 60.5), -0.06, 1.06, light, warm, 4);
  for (const [m0, m1, f0, f1, light, warm] of PATCHES) lay(m0, m1, f0, f1, light, warm, 6);
  for (const [m0, m1, f0, f1, light, warm] of DUST) lay(m0, m1, f0, f1, light, warm, 4);
}
