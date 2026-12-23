// Which things of a list lie over a square of the map: the bridges, the raised shapes, the terraces' walls and the ponds a wheel
// is asked about hundreds of times a frame (23 Dec 2026: Tallinn has 277 bridges and lids, and each one's box was looked at for
// every question, by the wheels, the smoke, the sounds). The squares are 128 m and looked up when first asked; again when the
// list has grown, or when somebody says so (`again`: a box in it was changed). In the list's own order, so an answer that goes
// by the first or the sum stays what it was.
//   const over = overSquares(decks);              // things with x0, z0, x1, z1
//   const over = overSquares(ledges, (b, o) => { o[0] = ...; o[1] = ...; o[2] = ...; o[3] = ...; });      // x0, z0, x1, z1
//   const l = over(x, z); for (let k = 0; k < l.length; k++) ...
const D = 128;
const own = (b, o) => { o[0] = b.x0; o[1] = b.z0; o[2] = b.x1; o[3] = b.z1; };
export function overSquares(list, box = own) {
  let n = -1, last = NaN, was = null;
  const cells = new Map(), B = new Float64Array(4);
  const over = (x, z) => {
    const i = Math.floor(x / D), j = Math.floor(z / D), k = (i + 4096) * 8192 + j + 4096;
    if (n === list.length && k === last) return was;
    if (n !== list.length) { n = list.length; cells.clear(); }
    let c = cells.get(k);
    if (c === undefined) {
      const x0 = i * D, z0 = j * D;
      c = [];
      for (let q = 0; q < n; q++) { box(list[q], B); if (!(B[0] > x0 + D || B[2] < x0 || B[1] > z0 + D || B[3] < z0)) c.push(list[q]); }
      cells.set(k, c);
    }
    last = k;
    return (was = c);
  };
  over.again = () => { n = -1; };
  return over;
}
