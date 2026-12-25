// What a front of a Riga tenement wears, storey by storey: the rule its Blender parts are set by (tenements.js) and Tartu's kit keeps away from
// (houseparts.js). Its order comes from tools/riga/tenements.py with the house's colours, the rest from the house's own number, as the paint does
// (houses.js, RIGA_FRONT): what stands out of a wall stands on its painted self.
export const PIECE = 48;                         // a wall that stands out of the front: an oriel, a turret, a gable
export const ORDER = { eclectic: 0, plain: 1, nouveau: 2, national: 3, brick: 4, thirties: 5, church: 6 };
export const HEAD = { none: 0, hood: 1, pediment: 2, arch: 3, key: 4, mask: 5 };
const frac = (v) => v - Math.floor(v);
const D = { order: 0, faced: false, panels: false, hatch: false, s7: 0, s3: 0, s5: 0, s2: 0, frame: 0, crown: 0, pilasters: false, each: 1, shift: 0, bands: false, swag: 0, balconies: 0, arches: false };

// the house of the table's row at byte o
export function dress(rows, o) {
  const seed = rows[o + 19] / 255, b = rows[o + 27];
  D.order = b & 7; D.faced = (b & 8) !== 0; D.panels = (b & 16) !== 0; D.hatch = (b & 32) !== 0;
  D.s7 = frac(seed * 7.31 + 0.13); D.s3 = frac(seed * 3.77 + 0.41); D.s5 = frac(seed * 5.19 + 0.7); D.s2 = frac(seed * 11.3 + 0.29);
  const art = D.order === ORDER.nouveau || D.order === ORDER.brick, bare = D.order === ORDER.thirties;
  D.frame = bare ? 0 : art && D.s2 < 0.7 || D.order === ORDER.national ? 2 : 1;               // (1 the moulded frame, 2 Art Nouveau's)
  D.crown = bare ? 0 : D.order === ORDER.national ? 0 : D.order === ORDER.eclectic && D.s2 > 0.25 || art && D.s2 > 0.6 || D.s2 > 0.75 ? 2 : 1;      // (1 a moulding, 2 on brackets)
  D.pilasters = D.s5 > 0.45 && !bare && D.order !== ORDER.national;
  D.bands = art; D.each = D.s7 > 0.5 ? 1 : 2; D.shift = D.s3 > 0.5 ? 1 : 0;
  D.swag = bare || D.panels || D.order === ORDER.national ? 0 : D.s2 < 0.3 ? 0 : D.s3 < 0.55 ? 2 : 1;       // (the storey under whose windows garlands hang)
  D.balconies = bare ? (D.s5 > 0.5 ? 1 : 0) : D.s2 > 0.5 ? (D.s7 > 0.6 ? 2 : 1) : 0;        // (how many storeys have some)
  D.arches = D.order === ORDER.national || D.order === ORDER.eclectic && D.s3 > 0.5 || D.order === ORDER.nouveau && D.s5 < 0.4;
  return D;
}
// what stands over the windows of storey j of nf
export function headOf(d, j, nf) {
  if (d.order === ORDER.thirties || j === 0) return HEAD.none;
  if (d.order === ORDER.national) return j === nf - 1 ? HEAD.arch : HEAD.none;
  if (d.order === ORDER.nouveau || d.order === ORDER.brick) {
    if (j === 1) return d.s3 > 0.62 ? HEAD.mask : d.s3 > 0.25 ? HEAD.arch : HEAD.key;
    if (j === nf - 1) return d.s7 > 0.5 ? HEAD.key : HEAD.none;
    return j === 2 && d.s5 > 0.5 ? (d.s3 > 0.62 ? HEAD.key : HEAD.mask) : j % 2 && d.s7 < 0.4 ? HEAD.key : HEAD.none;
  }
  if (j === 1) return d.s5 > 0.72 ? HEAD.arch : d.s5 > 0.4 ? HEAD.pediment : HEAD.hood;
  if (j === 2 && nf > 3) return d.order === ORDER.eclectic ? (d.s7 > 0.45 ? HEAD.hood : HEAD.key) : HEAD.none;
  return d.order === ORDER.eclectic && j < nf - 1 && d.s3 > 0.6 ? HEAD.key : HEAD.none;
}
// the walls that stand before the wall w: four figures each, from and to along it, their foot and top (m over the ground floor)
export function coversOf(W, w, out) {
  out.length = 0;
  for (let i = 0; i < W.length; i++) {
    const v = W[i];
    if ((v.style & PIECE) !== PIECE) continue;
    const dx = v.ax - w.ax, dz = v.az - w.az, a = dx * w.ux + dz * w.uz, b = a + v.L * (v.ux * w.ux + v.uz * w.uz), d = dz * w.ux - dx * w.uz, e = d + v.L * (v.uz * w.ux - v.ux * w.uz);
    if (Math.max(d, e) < -0.4 || Math.min(d, e) > 2.6 || Math.max(a, b) < -0.2 || Math.min(a, b) > w.L + 0.2) continue;
    out.push(Math.min(a, b), Math.max(a, b), v.foot, v.top);
  }
  return out;
}
export function covered(C, u, half, y0, y1) {
  for (let i = 0; i < C.length; i += 4) if (u + half > C[i] && u - half < C[i + 1] && y1 > C[i + 2] && y0 < C[i + 3]) return true;
  return false;
}

// The open gateways of the Old Town and its iron signs (oldtown.js puts them here as it loads): [x, z, its way out, half its width, height, the ground's]
// and [unit, x, z, ...] each. What a house's kit would set on the ground floor where a gateway stands (a window's frame, a door's hood, an awning) is
// left out, and so are the kit's own hanging boards where iron signs hang (30 m): of the figures `out` holds from `from` on, eleven a part, `board` its number
export const GATES = [], IRON = [];
export function ungated(h, out, from = 0, board = -1, gone = 255) {
  for (let g = 0; g < GATES.length; g++) {
    const G = GATES[g], dx = G[0] - h.x, dz = G[1] - h.z, r = h.r + 2;
    if (dx * dx + dz * dz > r * r) continue;
    const nx = Math.sin(G[2]), nz = Math.cos(G[2]);
    for (let i = from; i < out.length; i += 11) {
      const x = out[i + 1] - G[0], z = out[i + 3] - G[1];
      if (Math.abs(x * nx + z * nz) < 1 && Math.abs(x * nz - z * nx) < G[3] + 0.75 && out[i + 2] < G[5] + G[4] + 0.1) out[i] = gone;
    }
  }
  if (board < 0) return;
  for (let i = from; i < out.length; i += 11) {
    if (out[i] !== board) continue;
    for (let g = 0; g < IRON.length; g++) { const dx = IRON[g][1] - out[i + 1], dz = IRON[g][2] - out[i + 3]; if (dx * dx + dz * dz < 900) { out[i] = gone; break; } }
  }
}
