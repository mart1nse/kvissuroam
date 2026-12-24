"""Tartu's houses as walls: the Land Board's LOD2 houses of a map square (public/data/sec/*.kvs) taken apart into their
upright walls that stand on the ground, each with the line its top runs along, and all the rest (roofs, dormers, walls
that begin on a roof). Read by tools/tartu/houses.py (what the game draws them by) and tools/tartu/fronts.py (sheets of
their real fronts out of street photographs)."""
import gzip
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame                                      # noqa: E402

DATA = frame.DATA
S, GRID0 = frame.S, frame.GRID0


def file_of(k):
    """A map square's file: the one made again with the town past the city's old edge, where there is one (tools/attach/publish.py)."""
    f = os.path.join('sec', f'{k[0]}_{k[1]}.kvs')
    again = [os.path.join(frame.PUBLIC, t, f) for t, v in frame.TOWNS.items() if v[0] == frame.HOME]
    return next((a for a in again if os.path.exists(a)), os.path.join(DATA, f))


def load(k):
    """A map square: its houses' corners in game metres, its ground."""
    d = gzip.open(file_of(k)).read()
    hn, sn, dn, nv, nt = struct.unpack('<4s7I', d[:32])[1:6]
    H = np.frombuffer(d, '<u2', hn * hn, 32).reshape(hn, hn) * 0.01 - 100.0
    o = 32 + hn * hn * 2 + sn * sn + dn * dn
    x0, z0 = GRID0 + k[0] * S, GRID0 + k[1] * S
    pq = np.frombuffer(d, '<i2', nv * 3, o).reshape(-1, 3)
    nq = np.frombuffer(d, 'i1', nv * 3, o + nv * 6).reshape(-1, 3)
    cq = np.frombuffer(d, 'u1', nv * 3, o + nv * 9).reshape(-1, 3)
    kq = np.frombuffer(d, 'u1', nv, o + nv * 12)
    bq = np.frombuffer(d, '<i2', nv, o + nv * 13)
    P = np.stack([pq[:, 0] * .05 + x0, pq[:, 1] * .01, pq[:, 2] * .05 + z0], 1)
    return dict(key=k, P=P, N=nq / 127.0, C=cq, K=kq, B=bq, H=H, x0=x0, z0=z0, nv=nv)


def houses(s):
    """The runs of corners that share one base: a house each."""
    b = s['B']
    cut = np.flatnonzero(np.diff(b)) + 1
    return [(int(a), int(e)) for a, e in zip(np.r_[0, cut], np.r_[cut, len(b)])]


def ground(s, x, z):
    H = s['H']
    n = H.shape[0]
    i = np.clip(np.round((np.asarray(x) - s['x0']) / 2.0).astype(int), 0, n - 1)
    j = np.clip(np.round((np.asarray(z) - s['z0']) / 2.0).astype(int), 0, n - 1)
    return H[j, i]


def line_of(tris, L):
    """The upper edge of a flat wall, [(s, y)] from its left end to its right, and whether it stands on its foot all along.
    tris: (n, 3, 2) of (s, y)."""
    ss = np.unique(np.round(np.clip(np.r_[0.0, L, tris[:, :, 0].ravel()], 0.0, L), 3))
    keep = [ss[0]]
    for v in ss[1:]:
        if v - keep[-1] > 0.04:
            keep.append(v)
    if len(keep) < 2:
        keep.append(L)
    keep[-1] = L
    ss = np.array(keep)
    seg = []                                               # by stretch between two corners: top at its left and right end, foot
    for a, b in zip(ss[:-1], ss[1:]):
        r = []
        for q in (a + (b - a) * 0.02, b - (b - a) * 0.02):
            hi, lo = -1e9, 1e9
            for t in tris:
                if q < t[:, 0].min() - 1e-6 or q > t[:, 0].max() + 1e-6:
                    continue
                for e in range(3):
                    p, r2 = t[e], t[(e + 1) % 3]
                    if (p[0] - q) * (r2[0] - q) > 0 or abs(p[0] - r2[0]) < 1e-9:
                        continue
                    y = p[1] + (r2[1] - p[1]) * (q - p[0]) / (r2[0] - p[0])
                    hi, lo = max(hi, y), min(lo, y)
            r.append((hi, lo))
        seg.append((a, b, r[0][0], r[1][0], min(r[0][1], r[1][1])))
    return seg


def walls_of(s, a, e):
    """A house's walls that stand on the ground, and which of its triangles they were made of.
    -> [dict(x, z (left end seen from outside), ux, uz, nx, nz, L, foot, pts [(s, y)], behind (m its deepest corner lies
    behind the straight line it is drawn as))], used (bool a triangle)"""
    P = s['P'][a:e].reshape(-1, 3, 3)
    N = s['N'][a:e][::3]
    K = s['K'][a:e][::3]
    foot = s['B'][a] * 0.01 - 2.0
    used = np.zeros(len(P), bool)
    groups = []
    c = P[:, 0].mean(0)                                    # (from the house's middle: a byte's rounding of the way it faces is metres at the map's far end)
    for t in np.flatnonzero((K != 1) & (np.abs(N[:, 1]) < 0.12)):
        n = np.array([N[t, 0], N[t, 2]])
        n /= np.hypot(*n) or 1
        # (the corners themselves say better than three bytes which way a long wall faces)
        d = float((P[t, 0, 0] - c[0]) * n[0] + (P[t, 0, 2] - c[2]) * n[1])
        for g in groups:
            if g['n'] @ n > 0.998 and abs(g['d'] - d) < 0.22:
                g['t'].append(t)
                break
        else:
            groups.append(dict(n=n, d=d, t=[t]))
    out = []
    for g in groups:
        T = P[g['t']]
        # the wall's own direction, from its widest corners
        q = T.reshape(-1, 3)[:, [0, 2]]
        u = np.array([g['n'][1], -g['n'][0]])              # along it, left to right seen from outside (x east, z south)
        s0 = q @ u
        i, j = s0.argmin(), s0.argmax()
        if s0[j] - s0[i] < 0.25:
            continue
        d = q[j] - q[i]
        L = np.hypot(*d)
        u = d / L
        n = np.array([-u[1], u[0]])
        A = q[i]
        sy = np.stack([(T[:, :, 0] - A[0]) * u[0] + (T[:, :, 2] - A[1]) * u[1], T[:, :, 1]], 2)
        seg = line_of(sy, L)
        # stretches of it that stand on the foot, cut where the top jumps
        run = []
        for sg in seg + [None]:
            ok = sg is not None and min(sg[2], sg[3]) > -1e8 and sg[4] < foot + 0.35 and max(sg[2], sg[3]) - foot > 2.3
            if ok and (not run or abs(run[-1][3] - sg[2]) < 0.7):
                run.append(sg)
                continue
            if run:
                a0, b0 = run[0][0], run[-1][1]
                pts = [(run[0][0], run[0][2])]
                for w in run:
                    if abs(w[2] - pts[-1][1]) > 0.02 and w is not run[0]:
                        pts[-1] = (pts[-1][0], (pts[-1][1] + w[2]) / 2)
                    pts.append((w[1], w[3]))
                pts = simplify([(p - a0, y) for p, y in pts])
                if b0 - a0 > 0.25:
                    o = A + u * a0
                    m = (s0 - s0[i] > a0 - 0.02) & (s0 - s0[i] < b0 + 0.02)
                    out.append(dict(x=o[0], z=o[1], ux=u[0], uz=u[1], nx=n[0], nz=n[1], L=b0 - a0, foot=foot, pts=pts, t=g['t'], a=a0, b=b0, behind=float(-((q[m] - A) @ n).min()) if m.any() else 0.0))
            run = [sg] if ok else []
        good = [w for w in out if w['t'] is g['t']]
        for t, q in zip(g['t'], sy):
            m = q[:, 0].mean()
            # (a triangle none of whose middle a kept stretch covers stays as it is)
            if any(w['a'] - 0.05 <= m <= w['b'] + 0.05 for w in good) and (q[:, 0].max() - q[:, 0].min() > 1e-3):
                used[t] = True
    return out, used


_lap = None


def by_lap(ws, r=45.0):
    """Does a wall of it come within r metres of the Toomemägi lap? Those houses are the remaster's (src/world/relief.js)."""
    global _lap
    if _lap is None:
        _lap = frame.lap()
    q = np.concatenate([np.stack([w['x'] + w['ux'] * t, w['z'] + w['uz'] * t], 1) for w in ws for t in [np.linspace(0, w['L'], 2 + int(w['L'] / 8))]])
    return bool((np.hypot(q[:, None, 0] - _lap[None, :, 0], q[:, None, 1] - _lap[None, :, 1]) < r + 3).any())


def simplify(pts, tol=0.05):
    """A line without the corners it runs straight through."""
    r = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = r[-1], pts[i], pts[i + 1]
        y = a[1] + (c[1] - a[1]) * (b[0] - a[0]) / max(c[0] - a[0], 1e-6)
        if abs(y - b[1]) > tol:
            r.append(b)
    r.append(pts[-1])
    return [(round(float(p), 3), round(float(y), 3)) for p, y in r]


def eaves_of(w):
    """The height windows stop at: the top of a level wall, a gable's lower corners."""
    y = [p[1] for p in w['pts']]
    e = min(y[0], y[-1])
    if max(y) - e < 0.5:
        return max(y) if max(y) - min(y) < 0.5 else min(y)
    return min(y) if min(y) > w['foot'] + 2.3 else e
