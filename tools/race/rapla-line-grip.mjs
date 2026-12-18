// The KART track's ideal line for its grip (Martin, 18 Dec 2026: "rapla tarmac. make the ideal line part as a 4-5m wide
// strip which is with 100% grip and then make it fade away 1m = 1% until 90% and never go below it"; src/race/linegrip.js).
// The line is the middle of the worn band the game draws (public/data/rpl/kart-line.json, made by
// `python3 tools/race/lap-line-bake.py rapla bake` from the laps driven there): at each metre of the lap, the wear-weighted
// middle of the band round its darkest point, smoothed along the lap, as world points. Run it again after a new bake of
// the worn line:
//   node tools/race/rapla-line-grip.mjs        -> src/race/raplaline.json
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../');
const LAP = JSON.parse(fs.readFileSync(path.join(ROOT, 'src/race/rapla.json'), 'utf8'));
const W = JSON.parse(fs.readFileSync(path.join(ROOT, 'public/data/rpl/kart-line.json'), 'utf8'));
const OUT = path.join(ROOT, 'src/race/raplaline.json');
const TURN_M = 8;          // as lap-line-bake.py and src/race/lapline.js: the band's frame smoothed over this either side
const KEEP = 0.45;         // the band round its darkest point down to this share of it is the line
const SMOOTH = 4;          // m either side the line's offset is averaged over

const P = LAP.pts, N = P.length;
const SS = new Float64Array(N + 1);
for (let i = 0; i < N; i++) { const a = P[i], b = P[(i + 1) % N]; SS[i + 1] = SS[i] + Math.hypot(b[0] - a[0], b[1] - a[1]); }
const LEN = SS[N];
function centre(s) {
  s = ((s % LEN) + LEN) % LEN;
  let lo = 0, hi = N - 1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (SS[m] <= s) lo = m; else hi = m - 1; }
  const a = P[lo], b = P[(lo + 1) % N], t = (s - SS[lo]) / ((SS[lo + 1] - SS[lo]) || 1);
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
}
function frame(s) {
  const a = centre(s - TURN_M), b = centre(s + TURN_M), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
}

const { rows, cols, os, od, e } = W;
const band = Buffer.from(W.band, 'base64');
const off = new Float64Array(rows), ok = new Uint8Array(rows);
for (let r = 0; r < rows; r++) {
  let top = 0, at = -1;
  for (let c = 0; c < cols; c++) if (band[r * cols + c] > top) { top = band[r * cols + c]; at = c; }
  if (top < 20) continue;
  let lo = at, hi = at;
  while (lo > 0 && band[r * cols + lo - 1] >= top * KEEP) lo--;
  while (hi < cols - 1 && band[r * cols + hi + 1] >= top * KEEP) hi++;
  let sw = 0, sd = 0;
  for (let c = lo; c <= hi; c++) { const w = band[r * cols + c]; sw += w; sd += w * (-e + c * od); }
  off[r] = sd / sw; ok[r] = 1;
}
const pts = [];
for (let r = 0; r < rows; r++) {
  let sw = 0, sd = 0;
  for (let k = -SMOOTH; k <= SMOOTH; k++) { const q = (r + k + rows) % rows; if (ok[q]) { const w = SMOOTH + 1 - Math.abs(k); sw += w; sd += w * off[q]; } }
  const d = sw ? sd / sw : 0, s = r * os, [cx, cz] = centre(s), [tx, tz] = frame(s);
  pts.push([Math.round((cx - tz * d) * 100) / 100, Math.round((cz + tx * d) * 100) / 100]);
}
const missing = rows - ok.reduce((a, b) => a + b, 0);
fs.writeFileSync(OUT, JSON.stringify({ from: `kart-line.json, ${W.runs} drives until ${W.until}`, pts }) + '\n');
const offs = Array.from(off).filter((_, r) => ok[r]);
console.log(`${pts.length} points, ${missing} rows without wear, offset from the lap's middle ${Math.min(...offs).toFixed(2)} to ${Math.max(...offs).toFixed(2)} m -> ${path.relative(ROOT, OUT)}`);
