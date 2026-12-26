// Writes public/stats-map.json: a light outline of the map for the heat map on /stats
// (public/stats.html): the map's edge, the streets and the river, simplified to a few metres, and the
// Toomemägi lap and the Majoraadi stage. Run again when the map grows: node tools/stats-map.mjs
// Tallinn's (Martin 1 Dec 2026, "make stats also reflect tallinn"): CITY=tallinn node tools/stats-map.mjs writes
// public/stats-map-tln.json with the Pirita-Kose lap; its map is much bigger, so its small streets are left out and the
// rest simplified more. Pärnu's (at its launch, 9 Dec 2026): CITY=parnu writes public/stats-map-prn.json with the Audru
// circuit as the lap and the Audru rallycross as the orange line. Rapla's (at its launch, 19 Dec 2026): CITY=rapla writes
// public/stats-map-rpl.json with the KART track as the lap and the SUPERMOTO loop as the orange line.
import fs from 'node:fs';

const TLN = process.env.CITY === 'tallinn', PRN = process.env.CITY === 'parnu', RPL = process.env.CITY === 'rapla';
// (Finland's two, at their launch, 26 Dec 2026: stats-map-hml.json with the Ahvenisto circuit and its rallycross, stats-map-hel.json with Helsinki Thunder)
const HML = process.env.CITY === 'hameenlinna', HEL = process.env.CITY === 'helsinki', BIG = TLN || HEL;
const read = (p) => JSON.parse(fs.readFileSync(new URL(`../${p}`, import.meta.url)));
const DIR = TLN ? 'public/data/tln/' : PRN ? 'public/data/prn/' : RPL ? 'public/data/rpl/' : HML ? 'public/data/hml/' : HEL ? 'public/data/hel/' : 'public/data/';
const meta = read(`${DIR}meta.json`);
const vec = read(`${DIR}vectors.json`);
const track = read(TLN ? 'src/race/pirita.json' : PRN ? 'src/race/audru.json' : RPL ? 'src/race/rapla.json' : HML ? 'src/race/ahvenisto.json' : HEL ? 'src/race/thunder.json' : 'src/race/track.json');
const ring = ({ pts }) => ({ pts: [...pts, pts[0]], start: 0, finish: pts.length });
const raadi = BIG ? null : HML ? ring(read('src/race/ahvrx.json')) : PRN ? ring(read('src/race/audrurx.json')) : RPL ? ring(read('src/race/raplasm.json')) : read('src/race/raadi.json');

// Douglas-Peucker (a closed ring is done in two halves, or it would fold to its first point)
function simplify(pts, tol) {
  if (pts.length < 3) return pts;
  const n = pts.length - 1;
  if (n > 3 && Math.hypot(pts[0][0] - pts[n][0], pts[0][1] - pts[n][1]) < 1e-6) {
    const h = n >> 1;
    return simplify(pts.slice(0, h + 1), tol).concat(simplify(pts.slice(h), tol).slice(1));
  }
  const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
  const stack = [[0, pts.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    const [ax, az] = pts[a], [bx, bz] = pts[b];
    const dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz) || 1;
    let worst = -1, wi = -1;
    for (let i = a + 1; i < b; i++) {
      const d = Math.abs((pts[i][0] - ax) * dz - (pts[i][1] - az) * dx) / L;
      if (d > worst) { worst = d; wi = i; }
    }
    if (worst > tol) { keep[wi] = 1; stack.push([a, wi], [wi, b]); }
  }
  return pts.filter((_, i) => keep[i]);
}
const r = (pts) => pts.map(([x, z]) => [Math.round(x), Math.round(z)]);
const area = (p) => Math.abs(p.reduce((s, [x, z], i) => { const [x2, z2] = p[(i + 1) % p.length]; return s + x * z2 - x2 * z; }, 0)) / 2;

const PATH = new Set(BIG ? ['Rada', 'Kergliiklustee', 'Muu tee'] : ['Rada', 'Kergliiklustee']);
const TOL = BIG ? 8 : 4;
const MAJOR = new Set(['Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste']);
const roads = vec.roads.filter((x) => !PATH.has(x.type)).map((x) => ({ m: MAJOR.has(x.type) ? 1 : 0, p: r(simplify(x.pts, TOL)) })).filter((x) => x.p.length > 1);
const water = vec.water.flatMap((w) => w.polys.map((p) => p.outer)).filter((p) => area(p) > (BIG ? 20000 : 3000)).map((p) => r(simplify(p, BIG ? 10 : 5)));
const out = {
  boundary: r(simplify(meta.boundary, 5)),
  start: [meta.start.x, meta.start.z],
  roads: roads.map((x) => (x.m ? [1, ...x.p.flat()] : [0, ...x.p.flat()])),
  water: water.map((p) => p.flat()),
  track: r(simplify(track.pts, 3)).flat(),
  // the Majoraadi stage from its start to its finish (open, not a ring)
  ...(raadi ? { stage: r(simplify(raadi.pts.slice(raadi.start, raadi.finish + 1), 2)).flat() } : {}),
};
const FILE = TLN ? 'stats-map-tln.json' : PRN ? 'stats-map-prn.json' : RPL ? 'stats-map-rpl.json' : HML ? 'stats-map-hml.json' : HEL ? 'stats-map-hel.json' : 'stats-map.json';
fs.writeFileSync(new URL(`../public/${FILE}`, import.meta.url), JSON.stringify(out));
console.log(FILE, (JSON.stringify(out).length / 1024).toFixed(0), 'KB,', roads.length, 'roads,', water.length, 'water');
