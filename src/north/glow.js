// The light the northern lights throw on the town: roofs, walls, streets, trees and cars paler under a bright curtain and dimmer as it fades,
// each side in the colour of the part of the sky it faces. One light of three.js's kind that has no place and no shadow (a LightProbe:
// nine colours a page, a few sums a pixel in every lit program, no picture and no drawing), in the scene from the page's start, or every
// lit surface would want another program the day it came. Its nine colours are worked out on the page from the curtains' own figures
// (curtains.js), a slice of the sky a frame, and followed smoothly.
//
// Martin's note on Finland's greens (24 Dec 2026: "reduce just a touch the greenness in the world (but leave it in the sky etc)") holds: what
// lies flat takes the violet and blue of the curtains' upper half, the walls and flanks the teal of their feet, and neither the full green.
import * as THREE from 'three';
import { curtainsAt } from './curtains.js';

const ROUND = 32, HIGH = [0.10, 0.22, 0.36, 0.52, 0.70];      // (ways looked at: round the sky, and up it, each one's y)
// (what a curtain's light is on the ground: its foot's, its upper half's; far stronger in colour than the sky shows it, because all that lies here is
// drawn through a curve that turns whatever is light towards white)
const FOOT = [0.06, 0.70, 0.80], TOP = [0.36, 0.26, 1.0], STRONG = 7;

export function createGlow(scene) {
  const probe = new THREE.LightProbe(undefined, 1), sh = probe.sh.coefficients;
  probe.name = 'northern lights';
  scene.add(probe);
  const sum = new Float64Array(27), want = new Float64Array(27), c = [0, 0, 0], round = new Float32Array(ROUND).fill(0);
  let i = 0, strong = 0, base = 1, mean = 0, lum = 0, usual = 0;
  const each = STRONG * 4 * Math.PI / (ROUND * HIGH.length * 2);
  // One way round the sky. What stands bright there counts for more than its share (its light against the usual round the sky, squared), or
  // curtains on all sides would light every wall alike and nothing would be seen of them
  function slice(k, t) {
    const a = k / ROUND, x0 = Math.cos(a * 2 * Math.PI), z0 = Math.sin(a * 2 * Math.PI);
    let own = 0;
    const more = usual > 0 ? Math.min(2.5, round[k] / usual) : 1;
    for (const y of HIGH) {
      curtainsAt(a, y, t, c);
      const r = Math.sqrt(1 - y * y), x = x0 * r, z = z0 * r, high = Math.min(1, Math.max(0, (y - 0.16) / 0.34)), l = c[0] * 0.3 + c[1] * 0.55 + c[2] * 0.15, w = l * more * each;
      own += l;
      const R = (FOOT[0] + (TOP[0] - FOOT[0]) * high) * w, G = (FOOT[1] + (TOP[1] - FOOT[1]) * high) * w, B = (FOOT[2] + (TOP[2] - FOOT[2]) * high) * w;
      // (three.js's nine: the same all round, three ways, five in between)
      const s0 = 0.282095, s1 = 0.488603 * y, s2 = 0.488603 * z, s3 = 0.488603 * x, s4 = 1.092548 * x * y, s5 = 1.092548 * y * z, s6 = 0.315392 * (3 * z * z - 1), s7 = 1.092548 * x * z, s8 = 0.546274 * (x * x - y * y);
      put(0, s0, R, G, B); put(1, s1, R, G, B); put(2, s2, R, G, B); put(3, s3, R, G, B); put(4, s4, R, G, B); put(5, s5, R, G, B); put(6, s6, R, G, B); put(7, s7, R, G, B); put(8, s8, R, G, B);
    }
    round[k] = own; lum += own;
  }
  function put(n, s, R, G, B) { sum[n * 3] += s * R; sum[n * 3 + 1] += s * G; sum[n * 3 + 2] += s * B; }
  return {
    probe,
    // how bright the curtains stand over the town now against their usual (about 0.6 to 1.4)
    get breath() { return base; },
    // once a frame. t: the sky's clock; much: the look's NORTHERN LIGHT ON THE TOWN times the sky's own northern lights (0: none); dt: s
    frame(t, much, dt) {
      const soon = !strong && much > 0;
      do {
        slice(i, t);
        if (++i === ROUND) {
          i = 0; want.set(sum); sum.fill(0);
          mean = mean ? mean + (lum - mean) * 0.1 : lum; base = mean > 0 ? lum / mean : 1;
          const first = !usual; usual = lum / ROUND; lum = 0;
          if (soon && !first) break;
        }
      } while (soon);
      strong = much;
      const k = soon ? 1 : 1 - Math.exp(-dt * 2.2);
      for (let n = 0; n < 9; n++) { const v = sh[n]; v.x += (want[n * 3] * much - v.x) * k; v.y += (want[n * 3 + 1] * much - v.y) * k; v.z += (want[n * 3 + 2] * much - v.z) * k; }
    },
  };
}
