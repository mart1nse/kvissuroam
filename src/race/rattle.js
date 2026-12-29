// Where the tyres rattle: the ribbed kerbs of the race tracks (Martin, 5 Dec 2026: "when driving over track kerbs,
// make the rattling sounds as it does in circuit racing kerbs"). Each track's own code says where its kerbs lie, as
// flat four-cornered pieces on the ground, with the kind of kerb; the sound (src/audio-kerb.js) asks for each wheel
// of our own car, every frame, what it is on. Nothing is drawn and nothing in the physics changes: the kerbs stay
// as they were (Audru's flat and paved, #1451).
//   addRattle([[x, z] x 4 in order round it], kind)    rattleAt(x, z) -> kind or 0
// A city is a page of its own, so what one track adds stays for that page.

export const RIB = 1;           // a racing kerb: ribs across it every RIB_PITCH metres, the classic "brrrr"
export const COBBLE = 2;        // a raised kerb of stone sets: a rougher, finer judder (none placed yet: Tartu has no circuit kerbs, Martin 5 Dec)
export const RIB_SOFT = 3;      // the same at half the volume (Martin, 29 Dec 2026: "perhaps bikernieki kerbs, reduce volume by 50%")
// metres from one bump to the next for each kind (the tyre meets one at speed / pitch a second)
// (RIB 0.5 m until Martin, 6 Dec 2026: "perhaps a bit higher pitched or more frequent bumps")
export const PITCH = { [RIB]: 0.32, [RIB_SOFT]: 0.32, [COBBLE]: 0.13 };

// flat convex four-cornered pieces on the ground, found by the 8 m cell they touch (also the Audru kerbs' hard ground,
// src/world/prn/audru.js)
export function quadLookup(CELL = 8) {
  const cells = new Map();         // cell key -> list of pieces in it
  const key = (ix, iz) => (ix + 65536) * 131072 + (iz + 65536);
  return {
    cells,
    add(q, kind) {
      const p = { x: q.map((c) => c[0]), z: q.map((c) => c[1]), kind };
      const ix0 = Math.floor(Math.min(...p.x) / CELL), ix1 = Math.floor(Math.max(...p.x) / CELL);
      const iz0 = Math.floor(Math.min(...p.z) / CELL), iz1 = Math.floor(Math.max(...p.z) / CELL);
      for (let ix = ix0; ix <= ix1; ix++) for (let iz = iz0; iz <= iz1; iz++) {
        const k = key(ix, iz);
        let l = cells.get(k);
        if (!l) cells.set(k, (l = []));
        l.push(p);
      }
    },
    // the kind of the piece under (x, z), 0 for none (inside when on one side of all four edges)
    at(x, z) {
      if (!cells.size) return 0;
      const l = cells.get(key(Math.floor(x / CELL), Math.floor(z / CELL)));
      if (!l) return 0;
      for (let i = 0; i < l.length; i++) {
        const p = l[i], X = p.x, Z = p.z;
        let pos = 0, neg = 0;
        for (let e = 0; e < 4; e++) {
          const f = (e + 1) & 3, c = (X[f] - X[e]) * (z - Z[e]) - (Z[f] - Z[e]) * (x - X[e]);
          if (c > 0) pos++; else if (c < 0) neg++;
        }
        if (!pos || !neg) return p.kind;
      }
      return 0;
    },
  };
}
const rattle = quadLookup();
const cells = rattle.cells;

export function addRattle(q, kind) { rattle.add(q, kind); }

// a strip along a line of points: each point's corners from `d0` to `d1` metres along its (unit) way across [nx, nz]
export function addRattleStrip(pts, normals, d0, d1, kind) {
  for (let j = 0; j + 1 < pts.length; j++) {
    const a = pts[j], b = pts[j + 1], na = normals[j], nb = normals[j + 1];
    addRattle([[a[0] + na[0] * d0, a[1] + na[1] * d0], [a[0] + na[0] * d1, a[1] + na[1] * d1], [b[0] + nb[0] * d1, b[1] + nb[1] * d1], [b[0] + nb[0] * d0, b[1] + nb[1] * d0]], kind);
  }
}

// what kind of kerb is under (x, z), 0 for none
export function rattleAt(x, z) { return rattle.at(x, z); }

export const rattleInfo = () => { let n = 0; const seen = new Set(); for (const l of cells.values()) for (const p of l) if (!seen.has(p)) { seen.add(p); n++; } return { pieces: n, cells: cells.size }; };
