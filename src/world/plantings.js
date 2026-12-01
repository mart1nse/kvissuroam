// Hand-laid shrubbery as the map's own leafy lumps (1 Dec 2026, Martin: "make always added shrubbery look like real
// plants, bushes, grass, trees"). A hedge, a bed of shrubs or a clump on an island is never a green box or ball:
// it is lumps on the map's half-metre cells, the same six leaf cards (12 triangles) the laser-scanned hedges are
// made of, drawn by the map square's own instanced mesh (createLowObjects in src/world/scenery.js, thinned on phones).
// So they cost nothing when the place builds itself (no work in a frame, no shader, no picture) and arrive with the
// map square. A place pushes its plants into PLANTED when its module loads (Tallinn's only when TALLINN, Tartu's
// only when not); main.js hands the list to world.addBushes before the map squares load.
//
// Single garden bushes, thujas and tall clipped hedges close to the road keep the bigger leafy bush of the
// realistic trees (`leafyPlants` in streetkit.js, `hedge`/`bushes` in handbuilt.js's areaKit).
//
// `top` is the height of the plant's top above the ground (the ground under a kerbed island counts: a bed raised
// 0.17 m with a 0.6 m hedge on it has its top at 0.77).

export const PLANTED = [];      // flat: x, z, height, ...

// (a lump drawn for height h stands from 0.1 m under the ground to h + 0.15 above it)
const H = (top) => Math.max(0.3, top - 0.15);
// the same every visit: a number from 0 to 1 for a place
const hash = (x, z, k = 0) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return s - Math.floor(s); };

// a clipped hedge along a polyline [[x, z], ...], `width` thick: rows of lumps 0.7 m apart along it
export function hedge(pts, top, width = 1, out = PLANTED) {
  const rows = Math.max(1, Math.round(width / 0.85)), h = H(top);
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], l = Math.hypot(bx - ax, bz - az);
    if (l < 0.01) continue;
    const ux = (bx - ax) / l, uz = (bz - az) / l, n = Math.max(1, Math.round(l / 0.7));
    for (let k = i ? 1 : 0; k <= n; k++) {
      for (let r = 0; r < rows; r++) {
        const a = rows > 1 ? (r / (rows - 1) - 0.5) * (width - 0.8) : 0, x = ax + ux * l * k / n - uz * a, z = az + uz * l * k / n + ux * a;
        out.push(x, z, h * (0.95 + hash(x, z) * 0.08));
      }
    }
  }
  return out;
}

// a bed of shrubs filling a ring [[x, z], ...]: lumps on a ~1.1 m grid (some left out, so it is not a hedge), lower
// toward the edge
export function bed(ring, top, fill = 0.85, out = PLANTED) {
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (const [x, z] of ring) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const h = H(top), inside = (px, pz) => {
    let o = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [xi, zi] = ring[i], [xj, zj] = ring[j];
      if ((zi > pz) !== (zj > pz) && px < ((xj - xi) * (pz - zi)) / (zj - zi) + xi) o = !o;
    }
    return o;
  };
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, rx = Math.max(0.5, (x1 - x0) / 2), rz = Math.max(0.5, (z1 - z0) / 2);
  for (let x = x0 + 0.45; x < x1; x += 1.1) {
    for (let z = z0 + 0.45; z < z1; z += 1.1) {
      const px = x + (hash(x, z, 1) - 0.5) * 0.5, pz = z + (hash(x, z, 2) - 0.5) * 0.5;
      if (hash(x, z, 3) > fill || !inside(px, pz)) continue;
      const e = Math.min(1, Math.hypot((px - cx) / rx, (pz - cz) / rz));
      out.push(px, pz, h * (1 - e * 0.25) * (0.85 + hash(x, z, 4) * 0.3));
    }
  }
  return out;
}

// a round bed of shrubs, r across from its middle
export function round(x, z, r, top, fill = 0.85, out = PLANTED) {
  const ring = [];
  for (let k = 0; k < 16; k++) ring.push([x + Math.cos(k * Math.PI / 8) * r, z + Math.sin(k * Math.PI / 8) * r]);
  return bed(ring, top, fill, out);
}

// a shrub: a few lumps round a point, `w` across
export function shrub(x, z, w, top, out = PLANTED) {
  const h = H(top), n = w < 1.3 ? 1 : w < 2.2 ? 3 : 5;
  out.push(x, z, h);
  for (let k = 1; k < n; k++) {
    const a = k * 2.4 + hash(x, z) * 6, d = w * 0.28;
    out.push(x + Math.cos(a) * d, z + Math.sin(a) * d, h * (0.75 + hash(x, z, k) * 0.2));
  }
  return out;
}
