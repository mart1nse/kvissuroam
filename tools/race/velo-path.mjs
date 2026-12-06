// The Pirita velodrome's line for its worn band and tyre marks (tools/race/lap-line-bake.py velo, src/world/tln/veloline.js):
// the middle of the track between its inside edge and the top of the banking (src/race/velorules.js IN, OUT), the way
// the cars go round (anticlockwise: the angle falling, +u along the home straight), a point every ~0.5 m.
//   node tools/race/velo-path.mjs        writes src/race/velopath.json { pts, hw }
import fs from 'node:fs';
import { IN, OUT, se, toXZ } from '../../src/race/velorules.js';

const NT = 720, pts = [], hw = [];
for (let k = 0; k < NT; k++) {
  const t = Math.PI / 2 - (k / NT) * Math.PI * 2, ri = se(t, IN), ro = se(t, OUT), r = (ri + ro) / 2;
  const [x, z] = toXZ(r * Math.cos(t), r * Math.sin(t));
  pts.push([+x.toFixed(3), +z.toFixed(3)]); hw.push(+((ro - ri) / 2).toFixed(2));
}
fs.writeFileSync(new URL('../../src/race/velopath.json', import.meta.url), JSON.stringify({ pts, hw }));
let len = 0;
for (let k = 0; k < NT; k++) { const a = pts[k], b = pts[(k + 1) % NT]; len += Math.hypot(b[0] - a[0], b[1] - a[1]); }
console.log(`${NT} points, ${len.toFixed(1)} m round, half width ${Math.min(...hw)}..${Math.max(...hw)} m`);
