// The speedway's ruts and ridges under the wheels (Martin, 29 Dec 2026: "are the tracks actually lower in the track aswell? not with 100% hardness, but edges soft like sand is, but
// just to play a bit with the car?"; `&swruts=0` without): the very field its picture is lit from (tools/riga/speedway/blender/worn.py), evened over a tyre's foot and pressed
// together to some 5 cm from the deepest groove to the top of the heap at the fence. Each wheel stands as high as it is there, so the body rocks and leans, and the side of a rut or a
// ridge pushes a tyre back down into it, never by more than a quarter of its load: SOFT makes that strong enough to be felt through tyres that hold their line by themselves (a twitch of the nose, some 0.2 degrees over 20 m). No grip is any other. The same on every device, or the same lap would be another one.
//   at(x, z)     metres over the ground, 0 off the shale and until its file is in: a bump of the world's
//   even(x, z)   the same over some 40 cm, what is drawn
//   tug(out, ...) every step of the physics (src/cars/physics.js): the push to the car's right on its front and its rear axle, out[0], out[1], as a share of the weight there
export const RUTS = !/[?&]swruts=0/.test(globalThis.location?.search || '');
const ALONG = 2048, OUT = 128, WIDE = 16, UP = 1 / 2000, SOFT = 1.8, STEEP = 0.15, FOOT = 0.1;     // (points along the lap and out over WIDE m, m a step; the steepest side that counts, half of what a tyre looks across)

export function createRuts({ find, L, RX, RZ, WL, WR }) {
  const N = RX.length;
  let H = null, gone = false;
  // a place as points along and out, between the two rows of the course it lies between: no seam where one point's row gives way to the next
  let U = 0, V = 0;
  function put(x, z) {
    const f = find(x, z);
    if (f.i < 0) return false;
    let i = f.i, a = (x - L[i][0]) * RZ[i] - (z - L[i][1]) * RX[i];                                  // (m on from the row, the way the lap goes)
    if (a < 0) { i = i === 0 ? N - 1 : i - 1; a = Math.max(0, (x - L[i][0]) * RZ[i] - (z - L[i][1]) * RX[i]); }
    const j = i + 1 === N ? 0 : i + 1, b = Math.max(0, (L[j][0] - x) * RZ[j] - (L[j][1] - z) * RX[j]), t = a + b > 0 ? a / (a + b) : 0;
    const q = ((x - L[i][0]) * RX[i] + (z - L[i][1]) * RZ[i]) * (1 - t) + ((x - L[j][0]) * RX[j] + (z - L[j][1]) * RZ[j]) * t;
    if (q <= 0 || q > (WL[i] + WR[i]) * (1 - t) + (WL[j] + WR[j]) * t + 0.3) return false;
    U = ((i + t) / N) * ALONG; V = q * (OUT / WIDE) - 0.5;
    return true;
  }
  function read() {
    const u0 = Math.floor(U), fu = U - u0, v = Math.min(OUT - 1.001, Math.max(0, V)), v0 = Math.floor(v), fv = v - v0, a = v0 * ALONG + (u0 & (ALONG - 1)), b = v0 * ALONG + ((u0 + 1) & (ALONG - 1));
    return UP * ((H[a] * (1 - fu) + H[b] * fu) * (1 - fv) + (H[a + ALONG] * (1 - fu) + H[b + ALONG] * fu) * fv) * (V < 0 ? 1 + 2 * V : 1);
  }
  const at = (x, z) => (H !== null && put(x, z) ? read() : 0);
  const side = (x, z, rx, rz) => Math.max(-STEEP, Math.min(STEEP, (at(x - rx * FOOT, z - rz * FOOT) - at(x + rx * FOOT, z + rz * FOOT)) / (2 * FOOT)));
  return {
    at,
    even(x, z) {
      if (H === null || !put(x, z)) return 0;
      const u = U, v = V;
      let s = 0;
      for (let k = -2; k <= 2; k++) for (let l = -2; l <= 2; l++) { U = u + k; V = Math.max(-0.5, v + l * 0.8); s += read(); }
      return s / 25;
    },
    tug(out, x0, z0, x1, z1, x2, z2, x3, z3, rx, rz) {
      out[0] = SOFT * 0.5 * (side(x0, z0, rx, rz) + side(x1, z1, rx, rz));
      out[1] = SOFT * 0.5 * (side(x2, z2, rx, rz) + side(x3, z3, rx, rz));
    },
    get here() { return H !== null; },
    get gone() { return gone; },                   // (its file did not come: flat shale)
    async load() {
      try {
        const r = await fetch(`${import.meta.env.BASE_URL}data/riga/bake/speedway-ruts.bin`);
        if (!r.ok) throw new Error(`${r.status}`);
        let b = await r.arrayBuffer();
        if (new Uint8Array(b, 0, 1)[0] === 0x1f && b.byteLength !== ALONG * OUT) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
        if (b.byteLength !== ALONG * OUT) throw new Error('not whole');
        H = new Uint8Array(b);
      } catch (e) { gone = true; console.warn('speedway-ruts.bin', e?.message || e); }
      return true;
    },
  };
}
