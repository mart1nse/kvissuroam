// What lies under the streets on the big map (src/bigmap.js): the houses as faint lilac blocks, the woods and parks as calm teal ones
// (Martin, 28 Dec 2026: "a very simplified underlay in the map when you open the large one. just to show a bit more detial", then, of three
// drafts, "houses + woods looks great", with "a touch less" of the greens, and "make sure map functions über msoothly and quick").
// `?mapunder=0` without. One file a city (<city>/under.bin, tools/bake/map_under.py: 0.05 to 1 MB, its head says how it is laid out), asked for
// when the map is first opened and kept as plain numbers; the map is there without it until it is in. Painted into the map's tiles
// alone, so a drag costs nothing more. A house under a pixel or so is left out: each square has its largest first, so far out a square is done
// after a few of them.
const HOUSE = '#6843a8', WOOD = '#263f70', LEAST = 1.4, FAR = 2;      // (LEAST: the smallest house drawn, CSS pixels across; FAR: with much of the city in view)

export async function loadUnder(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  let buf = await r.arrayBuffer();
  const b = new Uint8Array(buf, 0, 2);
  if (b[0] === 0x1f && b[1] === 0x8b) buf = await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [magic, squares, nh, nw] = new Int32Array(buf, 0, 4);
  if (magic !== 0x3155564b) throw new Error(`${url}: not an underlay`);      // 'KVU1'
  const head = new Int32Array(buf, 16, squares * 4), H = new Int16Array(buf, 16 + squares * 16, nh), W = new Int16Array(buf, 16 + squares * 16 + nh * 2, nw);
  const SIZE = 640, OVER = 40;                  // a map square; a house stands in one's list and may reach so far into the next

  function woods(ctx, x0, x1, z0, z1) {
    ctx.beginPath();
    for (let o = 0; o < nw;) {
      const seen = W[o + 1] < x1 && W[o + 2] > x0 && W[o + 3] < z1 && W[o + 4] > z0;
      let rings = W[o];
      for (o += 5; rings > 0; rings--) {
        const n = W[o++], end = o + n * 2;
        if (seen) { ctx.moveTo(W[o], W[o + 1]); for (o += 2; o < end; o += 2) ctx.lineTo(W[o], W[o + 1]); }
        o = end;
      }
    }
    ctx.fillStyle = WOOD; ctx.fill('evenodd');
  }
  function houses(ctx, x0, x1, z0, z1, k) {
    const least = ((k < 0.13 ? FAR : LEAST) / k) * 2, fine = 0.8 / k;      // (sizes are in half metres; fine: a corner nearer than this to the last is left out)
    ctx.beginPath();
    for (let s = 0; s < squares * 4; s += 4) {
      const X = head[s], Z = head[s + 1];
      if (X - OVER > x1 || X + SIZE + OVER < x0 || Z - OVER > z1 || Z + SIZE + OVER < z0) continue;
      for (let o = head[s + 2], end = head[s + 3]; o < end;) {
        const n = H[o], size = H[o + 1];
        if (size < least) break;
        let x = X + H[o + 2] * 0.5, z = Z + H[o + 3] * 0.5;
        const next = o + 2 + n * 2, far = 20 + size * 2;      // (a long house reaches further from its first corner than its size)
        if (x + far < x0 || x - far > x1 || z + far < z0 || z - far > z1) { o = next; continue; }
        ctx.moveTo(x, z);
        let px = x, pz = z;
        for (o += 4; o < next; o += 2) {
          x += H[o] * 0.5; z += H[o + 1] * 0.5;
          if (Math.abs(x - px) + Math.abs(z - pz) > fine) { ctx.lineTo(x, z); px = x; pz = z; }
        }
      }
    }
    ctx.fillStyle = HOUSE; ctx.fill();
  }
  // the part of the map from (x0, z0) to (x1, z1), the canvas laid in metres, k CSS pixels to one
  return (ctx, x0, x1, z0, z1, k) => { woods(ctx, x0, x1, z0, z1); houses(ctx, x0, x1, z0, z1, k); };
}
