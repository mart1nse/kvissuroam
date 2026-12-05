#!/usr/bin/env python3
"""Wall lines of the map's own blocks in a box in Pärnu, with their outward normals:
python3 tools/prn/walls.py X0 X1 Z0 Z1 [MINLEN=6]
Prints for each base (as addHouseColours takes it) its box and each wall line: x1 z1 x2 z2, y from..to, normal, length.
(tools/prn/blocks.py goes through world.buildings, which leaves some blocks out: Rannahotell.)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'realism'))
os.environ.setdefault('CITY', 'parnu')
import numpy as np
import world  # noqa

x0, x1, z0, z1 = map(float, sys.argv[1:5])
minlen = float(sys.argv[5]) if len(sys.argv) > 5 else 6
G0, S = world.G0, world.S
for sx in range(int((x0 - G0) // S), int((x1 - G0) // S) + 1):
    for sz in range(int((z0 - G0) // S), int((z1 - G0) // S) + 1):
        try: H, pq, nq, cq, kind, base = world.read_sector(sx, sz)
        except FileNotFoundError: continue
        P = np.stack([pq[:, 0] * 0.05 + G0 + sx * S, pq[:, 1] * 0.01, pq[:, 2] * 0.05 + G0 + sz * S], 1).reshape(-1, 3, 3)
        k = kind.reshape(-1, 3)[:, 0]; b = base.reshape(-1, 3)[:, 0]; n = nq.reshape(-1, 3, 3)[:, 0] / 127.0
        mx, mz = P[:, :, 0].mean(1), P[:, :, 2].mean(1)
        near = (mx > x0) & (mx < x1) & (mz > z0) & (mz < z1)
        for bb in sorted(set(b[near].tolist())):
            m = near & (b == bb)
            print(f'{sx}_{sz} (x0 {G0 + sx * S}, z0 {G0 + sz * S}) base {bb}  x %.1f..%.1f z %.1f..%.1f y %.1f..%.1f  tris {m.sum()}' % (P[m][:, :, 0].min(), P[m][:, :, 0].max(), P[m][:, :, 2].min(), P[m][:, :, 2].max(), P[m][:, :, 1].min(), P[m][:, :, 1].max()))
            seen = {}
            for i in np.flatnonzero(m & (k != 1) & (abs(n[:, 1]) < 0.35)):
                t = P[i]; xs = t[:, [0, 2]]
                dd = np.linalg.norm(xs[:, None] - xs[None], axis=2); a, c = np.unravel_index(dd.argmax(), dd.shape)
                key = tuple(sorted([tuple(np.round(xs[a], 1)), tuple(np.round(xs[c], 1))]))
                o = seen.get(key)
                seen[key] = (min(t[:, 1].min(), o[0]) if o else t[:, 1].min(), max(t[:, 1].max(), o[1]) if o else t[:, 1].max(), n[i, 0], n[i, 2])
            for (pa, pb), (ya, yb, nx, nz) in sorted(seen.items(), key=lambda kv: -np.hypot(kv[0][0][0] - kv[0][1][0], kv[0][0][1] - kv[0][1][1])):
                L = np.hypot(pa[0] - pb[0], pa[1] - pb[1])
                if L >= minlen: print('   %.1f %.1f  %.1f %.1f  y %.1f..%.1f  n %.2f %.2f  len %.1f' % (*pa, *pb, ya, yb, nx, nz, L))
