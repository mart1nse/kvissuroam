"""The Vanamõisa ringrada's ground in the map's squares (README.md here).

Where a road of 1959 still is, its heights and its tilt are the Land Board's 1 m ground model's (a laser flight); the lost parts are laid over
the ground that is there now: field, meadow and yard still have the road's own swell and dip, and the first bend of the Jüriöö S its bank.
What came later (road 45's ditches, the ruin's bank, the islands at the junction) is bridged over from both sides.
 - across the course the ground is one plane, from 2 m past one edge to 2 m past the other; height and tilt evened along the way;
 - past that the map's own ground, no steeper to it than one in three;
 - the course is tarmac to the wheels (its exact edge is the game's: src/world/tartu/vanamoisa.js), and no tree stands on it.
Writes the squares anew from their own state, so it can be run again: a second run moves next to nothing. After a new bake of the east's squares,
run it, then tidy.py, paint.py.

  python3 tools/tartu/vanamoisa/ground.py [check]
"""
import sys

import numpy as np
import rasterio
from scipy import ndimage, sparse
from scipy.sparse.linalg import splu, spsolve
from scipy.spatial import cKDTree

from common import DTM, HN, OFF, Q, S, SN, Square, lap, squares

CHECK = 'check' in sys.argv[1:]
R, X0, X1, Z0, Z1 = 0.5, 7280, 9100, 2980, 4460
FLAT, SLOPE, CLEAR = 2.0, 0.34, 1.6
# what is not the old road's ground, in metres of the lap: road 45's two ditches, the field's end, the ruin's bank, 45's ditch again, two edges at the junction
NOT = [(2686, 2790), (2806, 2838), (3168, 3208), (3218, 3270), (3882, 3944), (4046, 4070), (4092, 4128)]
# the tilt said by hand (metres of the lap: per cent, the right side higher): the S's first left was banked 7 %, flat again before the right that follows
BANK = [(3700, 2.5), (3750, 6.0), (3772, 7.0), (3812, 7.0), (3840, 3.5), (3858, 0.5), (3880, -1.0), (3910, -1.5), (3945, -0.5)]


def even(d, w, m):
    """a line evened by m metres where its weight is 1, drawn across where it is next to none"""
    n = len(d)
    i = np.arange(n)
    D = sparse.csr_matrix((np.r_[np.ones(n), -2 * np.ones(n), np.ones(n)], (np.r_[i, i, i], np.r_[(i - 1) % n, i, (i + 1) % n])), (n, n))
    return spsolve((sparse.diags(w) + m ** 4 * (D.T @ D)).tocsc(), w * d)


def section(P, W, N):
    """height and tilt at each metre"""
    f = rasterio.open(DTM)
    a, b = f.read(1), f.bounds
    at = lambda q: ndimage.map_coordinates(a, [b.top - (6477150 - q[..., 1]) - 0.5, q[..., 0] + 657800 - b.left - 0.5], order=1, mode='nearest') - 34.0
    n = len(P)
    c = np.zeros((n, 2))
    for i in range(n):
        s = np.linspace(-W[i] + 0.4, W[i] - 0.4, 13)
        c[i] = np.polyfit(s, at(P[i] + N[i] * s[:, None]), 1)
    w = np.ones(n)
    for lo, hi in NOT:
        w[lo:hi] = 1e-4
    h = even(c[:, 1], w, 9.0)
    t = even(np.clip(c[:, 0], -0.06, 0.06), np.maximum(w, 1e-3), 14.0)
    s, v = np.array(BANK, float).T
    i = np.arange(n)
    k = np.clip(np.minimum((i - s[0] + 30) / 30, (s[-1] + 30 - i) / 30), 0, 1)
    t += (np.interp(i, s, v) / 100 - t) * k * k * (3 - 2 * k)
    return h, ndimage.gaussian_filter1d(t, 5, mode='wrap'), c


def fit(g):
    """the 2 m nodes whose reading between them lies nearest to the cells of g"""
    k = int(2 / R)

    def base(m):
        t = (np.arange(m) + 0.5) / k
        i = np.minimum(np.floor(t).astype(int), m // k - 1)
        f = t - i
        return sparse.csr_matrix((np.r_[1 - f, f], (np.r_[np.arange(m), np.arange(m)], np.r_[i, i + 1])), (m, m // k + 1))
    bx, bz = base(g.shape[1]), base(g.shape[0])
    solve = lambda b: splu((b.T @ b + 1e-6 * sparse.eye(b.shape[1])).tocsc()).solve
    return solve(bx)(solve(bz)(bz.T @ g @ bx).T).T


def main():
    P, W, N = lap()
    n = len(P)
    h, t, raw = section(P, W, N)
    sq = {k: Square(k) for k in squares(P)}
    nodes = np.full(((Z1 - Z0) // 2 + 1, (X1 - X0) // 2 + 1), np.nan)
    for q in sq.values():
        r0, c0 = (q.z0 - Z0) // 2, (q.x0 - X0) // 2
        a, b, c, d = max(0, -r0), min(HN, nodes.shape[0] - r0), max(0, -c0), min(HN, nodes.shape[1] - c0)
        if a < b and c < d:
            nodes[r0 + a:r0 + b, c0 + c:c0 + d] = q.h[a:b, c:d]
    # (squares the course does not reach are not looked at)
    void = np.isnan(nodes)
    nodes[void] = nodes[~void].mean()
    gx, gz = np.meshgrid(X0 + (np.arange((X1 - X0) * 2) + 0.5) * R, Z0 + (np.arange((Z1 - Z0) * 2) + 0.5) * R)
    g = ndimage.map_coordinates(nodes, [(gz - Z0) / 2, (gx - X0) / 2], order=1)
    xz = np.stack([gx.ravel(), gz.ravel()], 1)
    dist, k = cKDTree(P).query(xz, distance_upper_bound=26)
    ok = np.flatnonzero(np.isfinite(dist))
    k, p = k[ok], xz[ok]
    T = np.stack([N[:, 1], -N[:, 0]], 1)
    f = k + np.clip(((p - P[k]) * T[k]).sum(1), -1, 1)
    a = np.floor(f).astype(int)
    r = f - a
    get = lambda v: v[a % n] * (1 - r) + v[(a + 1) % n] * r
    q = ((p - np.stack([get(P[:, 0]), get(P[:, 1])], 1)) * np.stack([get(N[:, 0]), get(N[:, 1])], 1)).sum(1)
    half = get(W)
    far = np.maximum(np.maximum(dist[ok], np.abs(q)) - half - FLAT, 0)
    edge = get(h) + get(t) * np.clip(q, -half - FLAT, half + FLAT)
    out = g.ravel().copy()
    # (a soft foot and a soft brow: the way the bank takes goes over from none to its slope in a metre and a half)
    room = SLOPE * np.where(far < 1.5, far * far / 3, far - 0.75)
    out[ok] = np.clip(out[ok], edge - room, edge + room)
    new = out.reshape(g.shape)
    off = np.full(new.size, 99.0)
    off[ok] = far
    off = off.reshape(new.shape)
    soft = ndimage.gaussian_filter(new, 2.5)
    new += (soft - new) * np.clip((off - 0.2) / 1.5, 0, 1) * (off < 22)
    M = fit(new)
    nx, nz = np.meshgrid(X0 + np.arange(M.shape[1]) * 2, Z0 + np.arange(M.shape[0]) * 2)
    dn, kn = cKDTree(P).query(np.stack([nx.ravel(), nz.ravel()], 1), distance_upper_bound=26)
    near = np.isfinite(dn)
    w = np.zeros(len(dn))
    w[near] = np.clip((24 - dn[near]) / 5, 0, 1)
    M = nodes + (M - nodes) * w.reshape(M.shape)
    most = 0
    for s in sq.values():
        X, Z = np.meshgrid(s.x0 + np.arange(HN) * 2, s.z0 + np.arange(HN) * 2)
        inb = (X >= X0) & (X <= X1) & (Z >= Z0) & (Z <= Z1)
        was = s.h.copy()
        s.h[inb] = M[(Z[inb] - Z0) // 2, (X[inb] - X0) // 2]
        keep = np.abs(s.h - was) < 0.008
        s.h[keep] = was[keep]
        s.hq = np.clip(np.round((s.h - OFF) / Q), 0, 65535).astype('u2')
        now = s.hq * Q + OFF
        ch = np.abs(now - was)
        # what the wheels feel
        cx, cz = np.meshgrid(s.x0 + np.arange(SN) + 0.5, s.z0 + np.arange(SN) + 0.5)
        d, i = cKDTree(P).query(np.stack([cx.ravel(), cz.ravel()], 1), distance_upper_bound=8)
        on = np.zeros(len(d), bool)
        fine = np.isfinite(d)
        on[fine] = d[fine] < W[i[fine]] + 0.3
        s.su[on.reshape(SN, SN)] = 1
        read = lambda A: ndimage.map_coordinates(A, [(s.tr[:, 2] - s.z0) / 2, (s.tr[:, 0] - s.x0) / 2], order=1, mode='nearest')
        gone = 0
        if len(s.tr):
            move = read(now) - read(was)
            s.tr[:, 1] += np.where(np.abs(move) > 0.02, move, 0)
            d, i = cKDTree(P).query(s.tr[:, [0, 2]])
            b = d < W[i] + CLEAR
            gone = int(b.sum())
            s.tr = s.tr[~b]
        print(f'{s.name}: {int((ch > 0.05).sum())} nodes by over 5 cm, {int((ch > 0.5).sum())} by over half a metre, most {ch.max():.2f} m; {gone} trees off the course')
        if not CHECK:
            s.write()
    at = lambda p: ndimage.map_coordinates(M, [(p[:, 1] - Z0) / 2, (p[:, 0] - X0) / 2], order=1)
    mid = at(P)
    bank = (at(P + N * W[:, None]) - at(P - N * W[:, None])) / (2 * W) * 100
    grade = (np.roll(mid, -4) - np.roll(mid, 4)) / 8 * 100
    print(f'the middle {np.abs(mid - h).max():.3f} m at most from the line drawn; lowest {mid.min():.1f} at {mid.argmin()}, highest {mid.max():.1f} at {mid.argmax()}; steepest up {grade.max():.1f} % at {grade.argmax()}, down {grade.min():.1f} % at {grade.argmin()}')
    for i in range(0, n, 60):
        print(f'  {i:5d} m  {mid[i]:6.2f}  (model {raw[i, 1]:6.2f})  right side higher by {bank[i]:+.1f} %  (model {raw[i, 0] * 100:+.1f})')
    for name, lo, hi in (('Vanamõisa kurv', 1500, 1590), ('Põvvatu kurv', 3180, 3270), ('the S, left', 3770, 3815), ('the S, right', 3870, 3930), ('Linna kurv', 4035, 4060)):
        print(f'  {name}: {bank[lo:hi].mean():+.1f} % ({bank[lo:hi].min():+.1f} to {bank[lo:hi].max():+.1f})')
    np.save('/tmp/w/h.npy', np.stack([mid, bank], 1))


if __name__ == '__main__':
    main()
