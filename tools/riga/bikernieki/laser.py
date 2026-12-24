"""The laser flight over the Biķernieki track as grids (tools/riga/bikernieki/README.md, step 1).

    python3 -I tools/riga/bikernieki/laser.py <folder of the .las sheets> heights.npz

Latvia's Geospatial Information Agency's open data (CC0): sheets 4311-33-33 to -55, flown in 2016. Writes, on a grid of half a metre in the
game's metres: `h` the ground (a plane fitted to the ground points within 1.2 m of each node; where there are none, as under a house, laid
smoothly from those about it), `seen` where there were some, `top` the highest thing over each node, `veg` the highest plant; and on a grid
of two metres `low`, what share of the light that came down to 6 m came back between 1 and 6 m: young trees and bushes under the pines.
"""
import glob
import sys

import laspy
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

X0, Z0, X1, Z1, ST = 6870.0, -2730.0, 8170.0, -790.0, 0.5
nx, nz = int((X1 - X0) / ST) + 1, int((Z1 - Z0) / ST) + 1
S, T = np.zeros((6, nz * nx)), np.zeros((3, nz * nx))
top, veg = np.full(nz * nx, -99.0), np.full(nz * nx, -99.0)
G, nx2, nz2 = [], (nx - 1) // 4, (nz - 1) // 4

for f in sorted(glob.glob(f'{sys.argv[1]}/*.las')):
    las = laspy.read(f)
    x, z, y, c = np.asarray(las.x) - 506000 - X0, 312000 - np.asarray(las.y) - Z0, np.asarray(las.z), np.asarray(las.classification)
    m = (x > -2) & (x < X1 - X0 + 2) & (z > -2) & (z < Z1 - Z0 + 2) & (c != 7) & (c != 14)
    if not m.any():
        continue
    u, v, y, c = x[m] / ST, z[m] / ST, y[m], c[m]
    i, j = np.rint(u).astype(int), np.rint(v).astype(int)
    k = (i >= 0) & (i < nx) & (j >= 0) & (j < nz)
    np.maximum.at(top, (j * nx + i)[k], y[k])
    G.append((x[m][c != 6], z[m][c != 6], y[c != 6]))
    k &= (c >= 3) & (c <= 5)
    np.maximum.at(veg, (j * nx + i)[k], y[k])
    g = c == 2
    u, v, y, i, j = u[g], v[g], y[g], i[g], j[g]
    for a in range(-2, 3):
        for b in range(-2, 3):
            du, dv = (u - i - a) * ST, (v - j - b) * ST
            w = np.maximum(0, 1 - (du * du + dv * dv) / 1.44) ** 2
            k = (i + a >= 0) & (i + a < nx) & (j + b >= 0) & (j + b < nz) & (w > 0)
            n, du, dv, w, h = ((j + b) * nx + i + a)[k], du[k], dv[k], w[k], y[k]
            for q, t in enumerate((w, w * du, w * dv, w * du * du, w * du * dv, w * dv * dv)):
                S[q] += np.bincount(n, t, nz * nx)
            for q, t in enumerate((w * h, w * h * du, w * h * dv)):
                T[q] += np.bincount(n, t, nz * nx)
w, sx, sz, xx, xz, zz = S
xx, zz = xx + 0.05 * w + 1e-9, zz + 0.05 * w + 1e-9
det = w * (xx * zz - xz * xz) - sx * (sx * zz - xz * sz) + sz * (sx * xz - xx * sz)
ok = (w > 0.3) & (np.abs(det) > 1e-9)
h = np.where(ok, (T[0] * (xx * zz - xz * xz) - sx * (T[1] * zz - xz * T[2]) + sz * (T[1] * xz - xx * T[2])) / np.where(ok, det, 1), 0).reshape(nz, nx)
ok = ok.reshape(nz, nx)
near = distance_transform_edt(~ok, return_distances=False, return_indices=True)
h = np.where(ok, h, gaussian_filter(h[tuple(near)], 3))
top, veg = top.reshape(nz, nx), veg.reshape(nz, nx)
x, z, y = (np.concatenate(q) for q in zip(*G))
i, j = np.clip((x / ST).astype(int), 0, nx - 1), np.clip((z / ST).astype(int), 0, nz - 1)
up, cell = y - h[j, i], np.clip((z / 2).astype(int), 0, nz2 - 1) * nx2 + np.clip((x / 2).astype(int), 0, nx2 - 1)
count = lambda a, b: np.bincount(cell[(up > a) & (up <= b)], minlength=nz2 * nx2).reshape(nz2, nx2)
low = count(1.0, 6.0) / np.maximum(count(-9.0, 6.0), 3)
np.savez(sys.argv[2], low=low.astype('f4'), h=h.astype('f4'), seen=ok, top=np.where(top < -50, h, top).astype('f4'), veg=np.where(veg < -50, h, veg).astype('f4'), x0=X0, z0=Z0, step=ST)
print(f'{nx} x {nz} nodes, ground seen at {ok.mean() * 100:.0f} %, {h.min():.2f} to {h.max():.2f} m')
