#!/usr/bin/env python3
"""Helsinki's road tunnels, open from end to end (Martin, 24 Dec 2026: "Do in the new cities the usual underpass and overpass audit").

    python3 tools/hel/tunnels.py [look]          (some seconds; once, after sh tools/bake/bridges.sh and quays.py; before a second run `git checkout` of sec/, pave/ and vectors.json as those left them)

The game's ground is one height a place, so a tunnel was a hill with a street that ended at its foot, at a cliff. Each is a tube of its own now: the hill, its
streets and houses stay as they are, and src/world/hel/tunnels.js draws the tube inside, lets a car drive in it and stands a wall in the ground's step at a mouth.
TUBES are the lines (Digiroad's, level -11), the half width between the walls [m along the line, m] and the lanes. This works out from the ground there:
  - where a mouth stands (the first place where the ground is a roof's thickness over the way), and its floor: the line that bends least, with the
    street's own height and slope at both ends and the hill always over the roof;
  - the ground at each mouth (public/data/hel/sec): before the front as that floor runs, with the banks beside it set back; behind it at the roof's height at
    least, going over into the hill, so the lawn or street on top is the map's own ground up to the front;
  - the drawn streets: they go up to the mouths, and what the map drew of a tunnel's street on the hill over it is taken out (vectors.json);
  - src/world/hel/tunnels.json, what the game builds them from: per tube its stations every 4 m [x, z, floor, left wall, right wall, open sides].
"""
import gzip
import json
import math
import os
import struct
import sys

import numpy as np
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
LOOK = 'look' in sys.argv
sys.argv = [sys.argv[0], 'city=hel'] + (['look'] if LOOK else [])
sys.path.insert(0, os.path.join(HERE, '..', 'bake'))
import bridge_ends as B                                    # noqa: E402
import shapely                                             # noqa: E402

sys.path.insert(0, HERE)
import pavecut                                             # noqa: E402

DATA, OUT = f'{ROOT}/public/data/hel', f'{ROOT}/src/world/hel/tunnels.json'
STEP = 4                                                   # m between stations
WALL = 0.6                                                 # m: a mouth's own wall beside the opening
APRON = 14                                                 # m before a mouth whose ground is laid anew
EASE = 14                                                  # m over which a floor goes from its street's slope to its own

# name, kind ('rock' blasted, 'box' cast), clear height, half widths [m along, m], lanes [m from, m to, how many, 2 = both ways], the line; `of`: a ramp of another tube; `rails`: the trams' two tracks, m to the right of the line at its start and at its end;
# `front`: a mouth given (as mouth() would find it); `house`: it opens in this wall of a house [x0, z0, x1, z1 as seen from the street]: the wall's foot is the front wall's;
# `street`: the street's height and slope before a mouth where the ground there does not say it; `road`: how it goes on in an open cutting; PAIRS: mouths side by side, in one plane
TUBES = [
    dict(id='mestW', name='Mestarintunneli', kind='rock', h=5.2, w=[[0, 7.6]], lanes=[[0, 9999, 4, 1]],
         p=[[-6944.8, 3948.6], [-6938.5, 3936.1], [-6921.6, 3906.1], [-6895.5, 3865.9], [-6843.2, 3795.4], [-6792.4, 3729.3], [-6713.3, 3637.5], [-6687.1, 3610.0], [-6678.0, 3601.2], [-6648.1, 3574.7], [-6607.3, 3541.6]]),
    dict(id='mestE', name='Mestarintunneli', kind='rock', h=5.2, w=[[0, 7.6]], lanes=[[0, 9999, 4, 1]],
         p=[[-6927.1, 3965.5], [-6915.2, 3945.0], [-6891.3, 3906.1], [-6838.0, 3828.7], [-6711.3, 3669.6], [-6681.9, 3635.0], [-6669.0, 3621.3], [-6647.2, 3600.7], [-6622, 3578.6], [-6603.6, 3562.0], [-6597.7, 3556.8]]),
    dict(id='tapS', name='Hagalundintie', kind='box', h=5, w=[[0, 6], [195, 6], [250, 4.4]], lanes=[[0, 222, 3, 1], [222, 9999, 2, 1]],
         p=[[-6584.6, 9310.3], [-6507.0, 9039.1], [-6500.0, 9009.1], [-6495.3, 8980.1], [-6493.9, 8964.6], [-6493.3, 8950.5], [-6493.6, 8930.0], [-6494.9, 8911.8], [-6500.0, 8879.4], [-6504.4, 8860]]),
    dict(id='tapN', name='Hagalundintie', kind='box', h=5, street={0: (4.5, 0)}, apron={0: 34}, w=[[0, 6], [340, 6], [395, 4.4]], lanes=[[0, 368, 3, 1], [368, 9999, 2, 1]],
         p=[[-6570.3, 9314.5], [-6495.6, 9053.3], [-6485.7, 9013.5], [-6481.9, 8991.9], [-6480.1, 8977.1], [-6479.2, 8966.9], [-6478.5, 8946.9], [-6480.0, 8911.5], [-6481.8, 8897.1], [-6485.3, 8878.4], [-6488.6, 8862]]),
    dict(id='tapSr', of='tapS', name='', kind='box', h=5, w=[[0, 3]], lanes=[[0, 9999, 1, 1]],
         p=[[-6525.2, 9102.5], [-6521.1, 9061.2], [-6517.0, 9033.6], [-6508.1, 8984.4], [-6506.2, 8967.2], [-6504.6, 8950]]),
    dict(id='tapNr', of='tapN', name='', kind='box', h=5, w=[[0, 3]], lanes=[[0, 9999, 1, 1]],
         p=[[-6478.7, 8950.0], [-6475.6, 8940.0], [-6470.7, 8929.0], [-6467.0, 8918.0], [-6463.4, 8906.0], [-6458.1, 8890.6], [-6450.8, 8874.8], [-6445.8, 8866.2], [-6440.2, 8858.0]]),
    dict(id='hakW', name='Hakamäentie', kind='box', h=4.8, w=[[0, 4.2]], lanes=[[0, 9999, 2, 1]],
         p=[[-2139.2, 5576.2], [-2209.0, 5577.4], [-2304.1, 5577.0], [-2348.9, 5575.6], [-2457.0, 5570.0]]),
    dict(id='hakE', name='Hakamäentie', kind='box', h=4.8, w=[[0, 4.2]], lanes=[[0, 9999, 2, 1]],
         p=[[-2141.9, 5566.3], [-2209.0, 5567.8], [-2302.8, 5567.4], [-2348.5, 5566.0], [-2412.7, 5563.0], [-2455.2, 5560.2]]),
    dict(id='teoW', name='Teollisuuskatu', kind='box', h=4.8, w=[[0, 2.6]], lanes=[[0, 9999, 1, 1]],
         p=[[-283.6, 6952.6], [-303.2, 6948.9], [-314.0, 6947.4], [-330.0, 6946.9], [-363.0, 6947.8], [-371.7, 6947.3], [-389.5, 6945.0], [-402.1, 6942.3], [-417.5, 6937.9], [-429.1, 6933.6], [-447.3, 6925.4], [-467.2, 6915.0], [-475.7, 6909.9], [-485.6, 6903.1]], road=[[-485.6, 6903.1], [-495.8, 6894.6], [-514.4, 6877], [-537.7, 6854.8], [-552, 6838.5], [-560.0, 6828.3], [-565.5, 6822.6], [-571.3, 6818.6]]),
    dict(id='teoE', name='Teollisuuskatu', kind='box', h=4.8, w=[[0, 2.6]], lanes=[[0, 9999, 1, 1]],
         p=[[-284.6, 6959.2], [-300.4, 6956.6], [-315.4, 6955.4], [-327.4, 6955.5], [-355.3, 6957.2], [-371.3, 6956.4], [-384.2, 6954.8], [-396.7, 6952.6], [-417.1, 6947.3], [-441.4, 6938.2], [-463.0, 6927.5], [-473.4, 6921.4], [-487, 6912]], road=[[-487, 6912], [-493.8, 6907.0], [-502.9, 6899.3], [-513.3, 6889.2], [-549.7, 6850.3], [-570.4, 6830.4]]),
    dict(id='elie', name='Eliel Saarisen tie', kind='box', h=4.1, cover=0.35, w=[[0, 4.3]], lanes=[[0, 9999, 2, 2]], rails=[[-1.51, 1.69], [-1.12, 2.16]],
         p=[[-2878.2, 4530.4], [-2799.4, 4426.4], [-2774.9, 4394.9], [-2653.0, 4243.2]]),
    dict(id='mall', name='Mallaskatu', kind='box', h=4.3, cover=0.35, w=[[0, 4.2]], lanes=[[0, 9999, 2, 1]],
         p=[[-800.8, 10890.0], [-765.8, 10868.4], [-743.8, 10851.5], [-726.4, 10833.8], [-704.7, 10807.8], [-680.5, 10776.8], [-665.4, 10758.9], [-652.7, 10745.7], [-646.4, 10739.9], [-640.8, 10733.2]]),
    dict(id='pasi', name='Maistraatinpuisto', kind='box', h=3.9, cover=0.35, w=[[0, 3.9]], lanes=[[0, 9999, 2, 2]], front={1: (-0.95, 19.8, 20.04, -0.108)}, house={1: [-985.05, 6657.1, -991.1, 6627.1]},
         p=[[-1111.8, 6678.9], [-1063.1, 6667.0], [-986.7, 6652.7]]),
    dict(id='palo', name='Paloheinäntunneli', kind='rock', h=4.8, w=[[0, 4.6]], lanes=[[0, 9999, 2, 2]],
         p=[[-1226.8, 356.7], [-1231.6, 330.9], [-1236.5, 309.5], [-1240.2, 299.1], [-1246.4, 286.6], [-1249.7, 281.3], [-1254.6, 275.0], [-1262.6, 267.2], [-1278.0, 256.2], [-1294.3, 246.6], [-1305.1, 241.3], [-1363.5, 217.5], [-1535.2, 142.4], [-1768.6, 37.4], [-2091.0, -112.7], [-2107.7, -119.3], [-2120.3, -123.6], [-2137.6, -128.5], [-2161.1, -133.5], [-2174.9, -135.8], [-2203.7, -139.1], [-2240.2, -141.0]]),
]
COVER = 0.45                                               # m of earth and roof over the clear height, at least

PAIRS = [('mestW', 'mestE', 0), ('mestW', 'mestE', 1), ('hakW', 'hakE', 0), ('hakW', 'hakE', 1), ('teoW', 'teoE', 0), ('teoW', 'teoE', 1), ('tapS', 'tapN', 0), ('tapS', 'tapN', 1)]
DEEP = 5.8                                                 # m: a mouth's own roof, till the ground's next heights are the hill's again
BANK, CLIMB = 1.2, 1.7                                     # m of level ground beside a way that is dug in, and how steep its banks climb then
STAND = 2.9                                                # m before and behind a front: the ground's own heights there are what its step is made of (tunnels.js: STEP)
WING = 5.0                                                 # m: its front wall past the opening on each side
SIDE, FAR = 0.7, 130                                      # m: a street's own wall beside a cutting, from the way's edge to its middle; how far out from a front it may go
PAVED = 1
BUTT = 14                                                  # m of a street's end at a front that are a piece of their own


HEAD = 0.55                                                # m of front wall over an opening (tunnels.js has the same)


def smooth(f):
    f = np.clip(f, 0, 1)
    return f * f * (3 - 2 * f)


class Tube:
    """The line every metre, from 30 m before its first point to 30 m past its last, straight on there; s: m from the first."""

    def __init__(t, d):
        t.d, t.id, t.h, t.cover = d, d['id'], d['h'], d.get('cover', COVER)
        P = np.array(d['p'], float)
        l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t.L = float(l[-1])
        a, b = (P[0] - P[1]) / l[1], (P[-1] - P[-2]) / (l[-1] - l[-2])
        P, l = np.r_[[P[0] + a * 40], P, [P[-1] + b * 40]], np.r_[-40, l, t.L + 40]
        u = np.arange(-40, t.L + 40.01, 1)
        Q = np.c_[np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])]
        Q = np.c_[gaussian_filter1d(Q[:, 0], 5, mode='nearest'), gaussian_filter1d(Q[:, 1], 5, mode='nearest')]
        k = (u >= -30) & (u <= t.L + 30)
        t.s, t.P = u[k], Q[k]
        T = np.gradient(t.P, axis=0)
        t.T = T / np.hypot(*T.T)[:, None]
        t.N = np.c_[-t.T[:, 1], t.T[:, 0]]                 # to the right of the way
        w = np.array(d['w'], float)
        t.w = np.interp(t.s, w[:, 0], w[:, 1])
        t.y = None

    def at(t, s, lat=0.0):
        i = np.interp(s, t.s, np.arange(len(t.s)))
        a = np.minimum(np.floor(i).astype(int), len(t.s) - 2)
        f = i - a
        P = t.P[a] + (t.P[a + 1] - t.P[a]) * np.expand_dims(f, -1)
        return P + t.N[a] * np.expand_dims(np.asarray(lat, float), -1)

    def near(t, X, Z):
        """Metres along and to the right of points, and nothing (nan) for one far off."""
        X, Z = np.asarray(X, float), np.asarray(Z, float)
        d = (X[..., None] - t.P[:, 0]) ** 2 + (Z[..., None] - t.P[:, 1]) ** 2
        k = d.argmin(-1)
        ex, ez = X - t.P[k, 0], Z - t.P[k, 1]
        return t.s[k] + ex * t.T[k, 0] + ez * t.T[k, 1], ex * t.N[k, 0] + ez * t.N[k, 1]


def ground(P):
    return np.array([B.height(x, z) for x, z in np.reshape(P, (-1, 2))]).reshape(np.shape(P)[:-1])


def across(t, s, by=0.8):
    """The ground's lowest, highest and usual height across the way at stations (the bake laid some streets up on a dam towards the hill: not that)."""
    w = np.interp(s, t.s, t.w) + by
    h = np.stack([ground(t.at(s, w * k)) for k in np.linspace(-1, 1, 9)], -1)
    return h.min(-1), h.max(-1), np.percentile(h, 30, axis=-1)


def mouth(t, end):
    """Where a tube's mouth stands at one end: (front, where the hill is over the roof), m from that end inwards, and the street's height before it."""
    way = 1 if end == 0 else -1
    base = 0 if end == 0 else t.L
    u = np.arange(-20, 46, 0.5)
    lo, _, mid = across(t, base + way * u)
    k = (u > -18) & (u < -5)
    slope = float(np.clip(np.median(np.diff(mid[k][::6]) / 3), -0.13, 0.05))
    street = float(np.median(mid[k] - slope * (u[k] + 10)))
    if end in t.d.get('street', {}):
        street, slope = t.d['street'][end]
    y = street + slope * np.clip(u + 10, -10, 20)
    for i in range(len(u)):                                # (from its front on the way may go down at 4.5 per cent to get under the hill)
        go = np.minimum(slope, -0.045) * (u[i:i + 24] - u[i] + 3)
        if u[i] > -9 and (lo[i:i + 24] > y[i] + go + t.h + t.cover).all():
            top = u[i]
            break
    else:
        raise SystemExit(f'{t.id}: no mouth at end {end}: street {street:.1f} {slope * 100:.1f} %, ' + ' '.join(f'{a:.0f}:{b:.1f}/{q:.1f}' for a, b, q in zip(u[::4], lo[::4], mid[::4])))
    i = np.flatnonzero((lo < y + 1.6) & (u < top))[-1]
    return float(max(u[i] - 0.5, top - 5)), float(top), street, slope


def floor(t, ends, tied):
    """The way's height at the stations: bends least, the ends the streets', never nearer to the hill's surface than the roof is thick."""
    s = t.st
    n = len(s)
    lo, _, _ = across(t, s, 0.8)
    top = lo - t.h - t.cover
    fix = {}
    for k, y in tied.items():
        fix[k] = y
    for e, m in ends.items():
        g, h, street, slope = m
        for k in range(n):
            u = s[k] if e == 0 else t.L - s[k]
            if u <= h + 0.3:
                top[k] = 1e4                            # (the mouth's own roof)
            if u <= g + 3.9:
                fix[k] = street + slope * (min(u, g) + 10)
    rows, rhs = [], []
    for k in range(1, n - 1):
        r = np.zeros(n)
        a, b = s[k] - s[k - 1], s[k + 1] - s[k]
        r[k - 1], r[k], r[k + 1] = 1 / a, -1 / a - 1 / b, 1 / b
        rows.append(r)
        rhs.append(0)
    for e, m in ends.items():                              # (at a mouth it leaves with the street's own slope)
        r, k = np.zeros(n), (0 if e == 0 else n - 1)
        q = 1 if e == 0 else n - 2
        r[q], r[k] = 1 / abs(s[q] - s[k]), -1 / abs(s[q] - s[k])
        rows.append(r)
        rhs.append(m[3])
    a, b = min(fix), max(fix)                              # (and after some EASE metres it is a straight line: no long sag)
    for k in range(n - 1):
        r = np.zeros(n)
        r[k + 1], r[k] = 1 / (s[k + 1] - s[k]), -1 / (s[k + 1] - s[k])
        rows.append(r * STEP / EASE)
        rhs.append((fix[b] - fix[a]) / (s[b] - s[a]) * STEP / EASE if b > a else 0)
    A = np.array(rows)
    free = np.array([k for k in range(n) if k not in fix])
    y = np.zeros(n)
    for k, v in fix.items():
        y[k] = v
    M, b = A[:, free], np.array(rhs) - A @ y
    held = np.zeros(len(free), bool)
    for _ in range(60):                                    # (what stands too high is pressed under the roof, and let go where the line would lie lower by itself)
        W = np.where(held, 1e3, 0)
        x = np.linalg.solve(M.T @ M + np.diag(W + 1e-12), M.T @ b + W * (top[free] - 0.02))
        now = (x > top[free]) | (held & (x > top[free] - 0.02))
        if (now == held).all():
            break
        held = now
    y[free] = x
    return y, lo


def outward(t, e, R, tree):
    """The line of a way from its front on out, a point a metre: the tube's own as far as that goes, then the middle of the street it is there."""
    g = t.ends[e][0]
    s = np.arange(g, -1.01, -1.0) if e == 0 else t.L - np.arange(g, -1.01, -1.0)
    P = t.at(s).tolist() if len(s) > 1 else t.at(np.array([g, g - 1]) if e == 0 else t.L - np.array([g, g - 1])).tolist()
    w = [float(np.interp(s[0] if len(s) else 0, t.s, t.w))] * len(P)
    d = np.subtract(P[-1], P[-2])
    while len(P) <= FAR:
        d = d / np.hypot(*d)
        q, best = np.add(P[-1], d), None
        for n in tree.query(shapely.Point(q).buffer(2.5), 'intersects'):
            l = R[n][0]
            m = shapely.line_locate_point(l, shapely.Point(q))
            f = shapely.get_coordinates([shapely.line_interpolate_point(l, max(m - 1, 0)), shapely.line_interpolate_point(l, m), shapely.line_interpolate_point(l, m + 1)])
            v = f[2] - f[0]
            if np.hypot(*(f[1] - q)) < 2.5 and abs(v @ d) > 0.97 * np.hypot(*v) > 0.5 and (best is None or np.hypot(*(f[1] - q)) < best[0]):
                best = np.hypot(*(f[1] - q)), f[1], R[n][2], v * np.sign(v @ d)
        if best is None:
            break
        p = q + np.clip(best[1] - q, -0.12, 0.12)          # (over onto its middle a little a metre)
        P.append(p.tolist())
        w.append(max(w[0], best[2] / 2))
        d = d + 0.3 * (best[3] / np.hypot(*best[3]) - d)
    P = np.array(P)
    P = np.c_[gaussian_filter1d(P[:, 0], 4, mode='nearest'), gaussian_filter1d(P[:, 1], 4, mode='nearest')]
    P[0] = t.at(np.array([g if e == 0 else t.L - g]))[0]
    N = np.gradient(P, axis=0)
    N = np.c_[-N[:, 1], N[:, 0]] / np.hypot(*N.T)[:, None] * (-1 if e == 0 else 1)          # (to the right of the way in, as Tube.N)
    return P, N, gaussian_filter1d(w, 4, mode='nearest')


def sides(T, c, W):
    """A street close beside the open cutting before a mouth and higher than it (a slip road, a street over the tunnel that goes on along it) is held by a wall,
    from the front on out for as long as it lies there: {(tube, end): [left, right]}, each None or what is there every metre from the front on out: the wall's middle,
    the way across it to the street, the street's height, and how far off it is level with that.
    Its bank would have taken the street's edge down with it."""
    R = [(l, l.buffer(w / 2, cap_style='flat'), w) for l, w, r in zip(c.L, c.w, c.R) if not r.get('e')]
    tree = shapely.STRtree([q[1] for q in R])
    out = {}
    for t in T.values():
        for e, (g, top, street, slope) in t.ends.items():
            got = [None, None]
            for j, k in ((0, -1), (1, 1)):
                if W[t.id, e][j] < WING:
                    continue
                P, N, w = outward(t, e, R, tree)
                u, at = g - np.arange(len(P)), lambda d: P + N * (k * (w + d))[:, None]
                low = ground(at(-1.2))
                y, far = np.full(len(u), np.nan), np.full(len(u), 2.4)
                for by in (6.4, 5.6, 4.8, 4.0, 3.2, 2.4, 1.6, 0.9):          # (it begins with the street close by; farther out a strip may lie between them)
                    for i, p in enumerate(shapely.points(at(SIDE + by))):
                        if by > 3.2 and i < 12:
                            continue
                        for n in tree.query(p, 'intersects'):
                            h = float(ground(shapely.get_coordinates(shapely.line_interpolate_point(R[n][0], shapely.line_locate_point(R[n][0], p)))[0]))
                            if h - (max(low[i], street + slope * (u[i] + 10)) if i < 20 else low[i]) > 0.8:
                                y[i], far[i] = h, max(by, 2.4)
                on = np.isfinite(y)
                if on[:4].sum() < 2:
                    continue
                i = 0
                while i + 1 < len(u) and on[i + 1:i + 4].any():
                    i += 1
                if i < 4:
                    continue
                y = np.interp(np.arange(i + 1), np.flatnonzero(on), y[on])
                got[j] = P[:i + 1] + N[:i + 1] * (k * (w[:i + 1] + SIDE))[:, None], N[:i + 1] * k, gaussian_filter1d(y, 3, mode='nearest'), far[:i + 1] + 0.8
                print(f'  {t.id} {e}: a street beside it on the {"right" if j else "left"}, {np.max(y - low[:i + 1]):.1f} m up, a wall of {i} m')
            out[t.id, e] = got
            W[t.id, e] = [SIDE if q else v for q, v in zip(got, W[t.id, e])]
    return out


def lay(T, W, SD):
    """The ground at the mouths: before each its floor goes on out, the banks beside it standing back from the opening; from its front on the hill comes up to it over the
    roof, so that the step between two rows of heights is where the front wall stands (src/world/hel/tunnels.js makes a clean edge of it)."""
    most = 0
    for t in T.values():
        for e, (g, top, street, slope) in t.ends.items():
            ap = t.d.get('apron', {}).get(e, APRON)
            q = t.at(np.array([-ap - 10, top + 4]) if e == 0 else np.array([t.L + ap + 10, t.L - top - 4]))
            P = B.Patch(q[:, 0].min() - 14, q[:, 1].min() - 14, q[:, 0].max() + 14, q[:, 1].max() + 14)
            s, lat = t.near(P.X, P.Z)
            u, w = (s if e == 0 else t.L - s), np.interp(s, t.s, t.w)
            f = smooth((u + ap) / 8)
            line = street + slope * (np.minimum(u, g) + 10)
            by = np.abs(lat)
            new = np.where((by <= w - 0.4) & (u > -ap), P.h + f * (line - P.h), P.h)
            # (a bank beside the way: it climbs from a foot of BANK m on, so its edge is the way's own line and not the squares of the ground)
            cone = np.minimum(P.h, line + np.maximum(0, by - w - BANK) * CLIMB)
            new = np.where(by > w - 0.4, P.h + smooth((u + ap + 8) / 14) * (cone - P.h), new)
            for q, k in zip(SD[t.id, e], (-1, 1)):         # (not on the side of a street's own wall: below)
                if q:
                    new = np.where((lat * k > 0) & (by > w - 0.4), P.h, new)
            P.h = np.where(u < g, new, P.h)
            k = P.put()
            print(f'  {t.id} {e}: ground moved by {k:.1f} m')
            most = max(most, k)
    # (along a street's own wall: the way's floor up to it, and past it the street as it is, up to the wall)
    for q in (q for sd in SD.values() for q in sd if q):
        W1, N1, y, far = q
        P = B.Patch(W1[:, 0].min() - 6, W1[:, 1].min() - 6, W1[:, 0].max() + 6, W1[:, 1].max() + 6)
        d = np.hypot(P.X[..., None] - W1[:, 0], P.Z[..., None] - W1[:, 1])
        i = d.argmin(-1)
        ex, ez = P.X - W1[i, 0], P.Z - W1[i, 1]
        off, along = ex * N1[i, 0] + ez * N1[i, 1], ex * N1[i, 1] - ez * N1[i, 0]
        on = np.abs(along) < 0.75
        foot = ground(W1 - N1 * (SIDE + 1.2))[i]
        P.h = np.where(on & (off <= 0) & (off > -SIDE - 1.2), foot, np.where(on & (off > 0) & (off < far[i]), np.maximum(P.h, y[i] - 0.05), P.h))
        print(f'  a street and its wall: ground moved by {P.put():.1f} m')
    for t in T.values():
        for e, (g, top, street, slope) in t.ends.items():
            q = t.at(np.array([g - 2, top + 4]) if e == 0 else np.array([t.L - g + 2, t.L - top - 4]))
            P = B.Patch(q[:, 0].min() - 16, q[:, 1].min() - 16, q[:, 0].max() + 16, q[:, 1].max() + 16)
            s, lat = t.near(P.X, P.Z)
            u, w = (s if e == 0 else t.L - s), np.interp(s, t.s, t.w)
            wing = np.where(lat < 0, W[t.id, e][0], W[t.id, e][1])
            front = street + slope * (g + 10) + t.h + HEAD
            f = np.clip((u - g) / (top - g), 0, 1)
            f = f * f * (3 - 2 * f)
            # (over the opening from the front wall's top to the hill's own height at its back; past it going over into the hill as it is)
            hill = ground(t.at(np.full(u.shape, top + 0.6) if e == 0 else np.full(u.shape, t.L - top - 0.6), np.clip(lat, -w - wing, w + wing)))
            roof = np.maximum(front + (hill - front) * f, P.h)
            k = np.where(wing < 2, 1.0, 1 - smooth((np.abs(lat) - w - 1.2) / np.maximum(wing - 1.4, 0.1)))
            on = (u >= g) & (u < top + 0.6) & (np.abs(lat) < w + wing)
            for o in T.values():                           # (nor before a neighbour's opening)
                for e2, m2 in o.ends.items():
                    if o is not t:
                        q, l2 = o.near(P.X, P.Z)
                        u2 = q if e2 == 0 else o.L - q
                        on &= ~((u2 < m2[0]) & (u2 > -20) & (np.abs(l2) < np.interp(q, o.s, o.w) + 0.4))
            P.h = np.where(on, P.h + (roof - P.h) * k, P.h)
            print(f'  {t.id} {e}: roof laid, {P.put():.1f} m up')
    return most


def bed(P, w, y0):
    """An open street from a mouth on: the ground's own height there, evened along it, from the mouth's floor to what is at its end."""
    P = np.array(P, float)
    l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    u = np.arange(0, l[-1], 1.0)
    Q = np.c_[np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])]
    Q = np.c_[gaussian_filter1d(Q[:, 0], 5, mode='nearest'), gaussian_filter1d(Q[:, 1], 5, mode='nearest')]
    T = np.gradient(Q, axis=0)
    T /= np.hypot(*T.T)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]
    h = np.min([ground(Q + N * k) for k in (-1.5, 0, 1.5)], 0)
    n = len(u)
    W = np.full(n, 0.002)
    W[:12], W[-6:] = 100, 100
    h[:12] = y0
    D = np.diff(np.eye(n), 2, axis=0)
    y = np.linalg.solve(40 * D.T @ D + np.diag(W), W * h)
    A = B.Patch(Q[:, 0].min() - 8, Q[:, 1].min() - 8, Q[:, 0].max() + 8, Q[:, 1].max() + 8)
    d = (A.X[..., None] - Q[:, 0]) ** 2 + (A.Z[..., None] - Q[:, 1]) ** 2
    k, by = d.argmin(-1), np.sqrt(d.min(-1))
    # (where the ground is higher a bank climbs from a foot beside it, where it is lower one falls away)
    past = np.maximum(0, by - w / 2 - 1)
    new = np.clip(A.h, y[k] - past * 0.7, y[k] + past * CLIMB)
    # (not behind its first point, where the hill goes on over the mouth, nor past its last)
    away = lambda i: (A.X - Q[i, 0]) * T[i, 0] + (A.Z - Q[i, 1]) * T[i, 1]
    A.h = np.where((away(0) < 0) & (k < 4) | (away(-1) > 0) & (k > n - 5) | (by > 14), A.h, new)
    A.put()
    return Q


def limits(t, tubes):
    """Left and right walls at a tube's stations, and which side is open to another (1 left, 2 right)."""
    n = len(t.st)
    w = np.interp(t.st, t.s, t.w)
    l, r, op = -w, w.copy(), np.zeros(n, int)
    M = tubes.get(t.d.get('of'))
    if M:
        C, i = t.at(t.st), np.interp(t.st, t.s, np.arange(len(t.s))).round().astype(int)
        ms, ml = M.near(*C.T)
        k = np.interp(ms, M.s, np.arange(len(M.s))).round().astype(int)
        dot = (t.N[i] * M.N[k]).sum(1)
        mw = M.w[k]
        side = np.sign(ml[len(ml) // 2])
        q = (side * mw - ml) / dot
        if side > 0:
            op[q > l + 0.02] = 1
            l = np.clip(q, l, r)
        else:
            op[q < r - 0.02] = 2
            r = np.clip(q, l, r)
    for o in tubes.values():
        if o.d.get('of') == t.id:
            for b, X in ((1, l), (2, r)):
                Q = t.at(t.st, X)
                s, lat = o.near(*Q.T)
                op[(np.abs(lat) < np.interp(s, o.s, o.w) - 0.02) & (s > o.a) & (s < o.b)] |= b
    return l, r, op


def main():
    c = B.City()
    was = json.load(open(OUT)) if os.path.exists(OUT) else None
    T = {}
    for d in TUBES:
        t = T[d['id']] = Tube(d)
        # (the mouths as the first run found them: the ground before them is laid anew since)
        old = next((q for q in (was or {}).get('tubes', []) if q['id'] == t.id), None)
        ends = {}
        for e in (0, 1):
            if d.get('of') and ((e == 0) == (d['id'] in ('tapSr', 'tapNr'))):
                continue
            ends[e] = tuple(old['m'][str(e)]) if old else d.get('front', {}).get(e) or mouth(t, e)
        t.ends = ends
    for i, j, e in PAIRS:                                  # (in one plane: the one farther out)
        if was:
            continue
        a, b = T[i], T[j]
        s0 = lambda t, u: u if e == 0 else t.L - u
        p, q = a.at(np.array([s0(a, a.ends[e][0])]))[0], b.at(np.array([s0(b, b.ends[e][0])]))[0]
        k = int(np.interp(s0(a, a.ends[e][0]), a.s, np.arange(len(a.s))))
        off = float((q - p) @ a.T[k]) * (1 if e == 0 else -1)
        t, by = (b, off) if off > 0 else (a, -off)
        m = t.ends[e]
        t.ends[e] = (m[0] - by,) + m[1:]
    for t in T.values():
        d, ends = t.d, t.ends
        t.ends = ends = {e: (round(m[0], 2), round(max(m[1], m[0] + DEEP), 2), round(m[2], 3), round(m[3], 4)) for e, m in ends.items()}
        a = ends[0][0] if 0 in ends else 0
        b = t.L - ends[1][0] if 1 in ends else t.L
        t.a, t.b = a, b
        t.st = np.linspace(a, b, int(round((b - a) / STEP)) + 1)
        tied = {}
        M = T.get(d.get('of'))
        if M:                                              # (a ramp lies in its tunnel's own floor for as long as they are one)
            ms, ml = M.near(*t.at(t.st).T)
            mw = np.interp(ms, M.s, M.w)
            for k in range(len(t.st)):
                if abs(ml[k]) < mw[k] + np.interp(t.st[k], t.s, t.w) + 0.3 and M.a < ms[k] < M.b:
                    tied[k] = float(np.interp(ms[k], M.st, M.y))
                else:
                    break
        t.y, lo = floor(t, ends, tied)
        sl = np.diff(t.y) / np.diff(t.st) * 100
        print(f"{t.id:6s} {b - a:5.0f} m, floor {t.y[0]:.1f} .. {t.y.min():.1f} .. {t.y[-1]:.1f}, slope {sl.min():.1f} .. {sl.max():.1f} %, bend {np.abs(np.diff(sl)).max():.1f} %, over the roof {(lo - t.y - t.h)[3:-3].min():.2f} m;",
              ' '.join(f'mouth {e}: {m[0]:.1f}-{m[1]:.1f} street {m[2]:.1f} {m[3] * 100:.1f} %' for e, m in ends.items()), f'tied {len(tied)}' if tied else '')
    return T, c


def feel(t, s0, s1, by=0.0):
    """What the wheels feel there: tarmac over the carriageway (a metre a cell), no tree on it."""
    s = np.arange(s0, s1, 0.5)
    w = np.interp(s, t.s, t.w)
    P = np.concatenate([t.at(s, k * (w - by)) for k in np.linspace(-1, 1, 24)])
    paved(P)
    return P


def paved(P):
    for k in {(math.floor((x - B.G0) / B.S), math.floor((z - B.G0) / B.S)) for x, z in P}:
        q = B.square(k)
        if not q.file:
            continue
        b = bytearray(q.b)
        _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
        o = 32 + hn * hn * 2
        S = np.frombuffer(bytes(b[o:o + sn * sn]), 'u1').reshape(sn, sn).copy()
        c, r = np.floor(P[:, 0] - q.x0).astype(int), np.floor(P[:, 1] - q.z0).astype(int)
        on = (c >= 0) & (c < sn) & (r >= 0) & (r < sn)
        if (S[r[on], c[on]] == PAVED).all():
            continue
        S[r[on], c[on]] = PAVED
        b[o:o + sn * sn] = S.tobytes()
        q.b, q.moved = bytes(b), True


def fell(T):
    """The trees where a mouth or the street before it stands now."""
    gone = 0
    for t in T.values():
        for e, m in t.ends.items():
            ap = t.d.get('apron', {}).get(e, APRON)
            c = t.at(np.array([m[0] if e == 0 else t.L - m[0]]))[0]
            for k in {(math.floor((c[0] + a - B.G0) / B.S), math.floor((c[1] + b - B.G0) / B.S)) for a in (-45, 0, 45) for b in (-45, 0, 45)}:
                q = B.square(k)
                if not q.file:
                    continue
                b = bytearray(q.b)
                _, hn, sn, dn, nv, nt = struct.unpack_from('<4s5I', b)
                o = 32 + hn * hn * 2 + sn * sn + dn * dn + nv * 15
                if not nt:
                    continue
                R = np.frombuffer(bytes(b[o:o + nt * 24]), '<f4').reshape(-1, 6)
                s, lat = t.near(R[:, 0], R[:, 2])
                u = s if e == 0 else t.L - s
                near = np.hypot(R[:, 0] - c[0], R[:, 2] - c[1]) < 60
                cut = near & (u > -ap) & (u < m[1] + 1) & (np.abs(lat) < np.interp(s, t.s, t.w) + np.where(u < m[0], 1.2, WALL + 0.8))
                if cut.any():
                    gone += int(cut.sum())
                    b[o:o + nt * 24] = R[~cut].astype('<f4').tobytes()
                    struct.pack_into('<I', b, 20, int((~cut).sum()))
                    q.b, q.moved = bytes(b), True
    print(gone, 'trees off the mouths')


def streets(T, V, beds):
    """The drawn streets go up to each front, and none is drawn on the hill along a tunnel."""
    R, new = V['roads'], []
    cut = more = 0
    for r in R:
        P = np.array(r['pts'], float)
        if r.get('e') or len(P) < 2 or r['name'] not in ('Hagalundintie', 'Mestarintunneli', 'Hakamäentie', '') or r['type'] not in ('Tugimaantee', 'Ramp või ühenduste'):
            new.append(r)
            continue
        l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        u = np.unique(np.r_[l, np.arange(0, l[-1], 1.0)])
        Q = np.c_[np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])]
        gone = np.zeros(len(u), bool)
        for t in T.values():
            if t.id[:3] not in ('tap', 'mes', 'hak'):
                continue
            s, lat = t.near(*Q.T)
            in0, in1 = t.ends[0][0] + 1 if 0 in t.ends else -1, t.L - (t.ends[1][0] + 1 if 1 in t.ends else -1)
            gone |= (s > in0 + 0.3) & (s < in1 - 0.3) & (np.abs(lat) < 2.7 if t.id[:3] != 'hak' else np.abs(lat) < 2.4)
        # (a street over the hill that only crosses, or a ramp up there beside the way, is no tunnel)
        if gone.sum() < (0.6 * len(gone) if r['name'] == 'Hakamäentie' else 10) or 'Ramp' in r['type'] and r['name']:
            new.append(r)
            continue
        cut += 1
        k = np.flatnonzero(~gone)
        for run in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1) if len(k) else []:
            if len(run) > 8:
                at = [i for i in run if u[i] in l or i in (run[0], run[-1])]
                new.append({**r, 'pts': [[round(float(x), 1), round(float(z), 1)] for x, z in Q[at]]})
        print('  cut:', r['name'], r['type'], f"w {r['w']}, {l[-1]:.0f} m,", len(new) and [np.round(np.ptp(np.array(q['pts']), axis=0)).tolist() for q in new[-2:] if q['name'] == r['name']][-1:])
    R = V['roads'] = new
    for t in T.values():
        for e, m in t.ends.items():
            f = t.T[0] if e == 0 else -t.T[-1]             # (inwards)
            bed_ = beds.get((t.id, e))
            best = None
            for r in R:
                if r.get('e') or len(r['pts']) < 2 or 'Kerg' in r['type'] or 'Rada' in r['type'] or 'Raud' in r['type']:
                    continue
                for a in (0, -1):
                    p, b = np.array(r['pts'][a], float), np.array(r['pts'][1 if a == 0 else -2], float)
                    if bed_ is not None:
                        d, u = float(np.hypot(*(p - bed_[-1]))), 0.0
                        g = bed_[-9] - bed_[-1]
                    else:
                        if np.hypot(*(p - (t.P[30] if e == 0 else t.P[-31]))) > 25:
                            continue
                        q, d = t.near(*p)
                        u, d, g = float(q if e == 0 else t.L - q), abs(float(d)), f
                    if d < 3.2 and -4 < u < 24 and (p - b) @ g / (np.hypot(*(p - b)) * np.hypot(*g) + 1e-9) > 0.8:
                        k = d - r['w'] / 10 - (1 if r['name'] == t.d['name'] else 0) - u / 4
                        if best is None or k < best[0]:
                            best = k, r, a, u
            if not best:
                print('  no street ends at', t.id, e, np.round(t.at(np.array([0.0 if e == 0 else t.L]))[0]).tolist())
                continue
            _, r, a, u = best
            u = np.arange(max(u + 3, m[0] + 1 if bed_ is not None else u + 3), m[0] + 1.1, 3)
            Q = t.at(u if e == 0 else t.L - u)
            if bed_ is not None:
                Q = np.r_[bed_[::-4][1:], Q]
            q = [[round(float(x), 1), round(float(z), 1)] for x, z in Q]
            if len(q):
                r['pts'] = q[::-1] + r['pts'] if a == 0 else r['pts'] + q
                more += 1
            # (it ends straight across at the front: its last BUTT m are a piece of their own, `butt`, that roadtex.js ends so and not in half a disc)
            P = r['pts'] if a == 0 else r['pts'][::-1]
            s, _ = t.near(*np.array(P, float).T)
            u = s if e == 0 else t.L - s
            k = 0
            while k < len(P) - 2 and u[k] > m[0] - 0.4:
                k += 1
            f = t.at(np.array([m[0] + 0.3 if e == 0 else t.L - m[0] - 0.3]))[0]
            P = [[round(float(f[0]), 1), round(float(f[1]), 1)]] + P[k:]
            l, k = 0, 0
            while k < len(P) - 1 and l < BUTT - 0.5:
                d = math.dist(P[k], P[k + 1])
                if l + d > BUTT + 4:
                    P.insert(k + 1, [round(P[k][i] + (P[k + 1][i] - P[k][i]) * (BUTT - l) / d, 1) for i in (0, 1)])
                    continue
                l, k = l + d, k + 1
            order = (lambda q: q) if a == 0 else (lambda q: q[::-1])
            if k < len(P) - 1:
                R.append({**r, 'pts': order(P[:k + 1]), 'butt': 1})
                r['pts'] = order(P[k:])
            else:
                r.update(pts=order(P), butt=1)
            print('  in at', t.id, e, ':', r['name'], r['type'], r['w'], f'{len(q)} points more, {l:.0f} m of it ends straight')
    print(cut, 'streets off the hills,', more, 'on into their mouths')


def wings(T):
    """How far each front wall goes past its opening to the left and right of the way in: half way to a neighbour's, else WING."""
    out = {}
    for t in T.values():
        for e, m in t.ends.items():
            s = m[0] if e == 0 else t.L - m[0]
            w = float(np.interp(s, t.s, t.w))
            by = [WING, WING]
            for o in T.values():
                if o is t or e not in o.ends:
                    continue
                q = o.at(np.array([o.ends[e][0] if e == 0 else o.L - o.ends[e][0]]))
                k, lat = t.near(*q.T)
                if abs(k[0] - s) < 4 and abs(lat[0]) < 24:
                    j = 1 if lat[0] > 0 else 0
                    by[j] = min(by[j], (abs(lat[0]) - w - float(np.interp(o.ends[e][0] if e == 0 else o.L - o.ends[e][0], o.s, o.w))) / 2)
            if e in t.d.get('house', {}):                  # (to the house's own corner)
                lat = t.near(*np.array(t.d['house'][e]).reshape(2, 2).T)[1]
                by = [min(b, float(k) - w) for b, k in zip(by, (-lat.min(), lat.max()))]
            out[t.id, e] = [round(max(b, 0.3), 2) for b in by]
    return out


def write(T, c):
    V = json.load(open(f'{DATA}/vectors.json'))
    beds = {}
    W = wings(T)
    SD = sides(T, c, W)
    print('most ground moved before a mouth', round(lay(T, W, SD), 2), 'm')
    for t in T.values():
        for e, m in t.ends.items():
            ap = t.d.get('apron', {}).get(e, APRON)
            feel(t, *((-ap, m[0] + 0.5) if e == 0 else (t.L - m[0] - 0.5, t.L + ap)))
        if 'road' in t.d:
            beds[t.id, 1] = Q = bed([t.at(np.array([t.L - t.ends[1][0]]))[0].tolist()] + t.d['road'][1:], 5.2, t.y[-1])
            N = np.gradient(Q, axis=0)
            N = np.c_[-N[:, 1], N[:, 0]]
            paved(np.concatenate([Q + N * k for k in np.arange(-2.6, 2.7, 0.4)]))
    fell(T)
    streets(T, V, beds)
    tubes = []
    # (no pavement across the way before a mouth, on the step its front wall stands in, nor on a new cutting's street)
    out = [shapely.LineString(Q).buffer(2.75, cap_style='flat') for Q in beds.values()]
    for t in T.values():
        for e, m in t.ends.items():
            w, u = float(np.interp(m[0] if e == 0 else t.L - m[0], t.s, t.w)), np.arange(-12, m[0] + 0.31, 0.5)
            for u, a, b in ((u, w + 0.15, w + 0.15), (u[u > m[0] - 3], w + W[t.id, e][0], w + W[t.id, e][1])):
                q = u if e == 0 else t.L - u
                out.append(shapely.Polygon(np.r_[t.at(q, -a), t.at(q, b)[::-1]]).buffer(0))
            for q in SD[t.id, e]:
                if q:
                    out.append(shapely.Polygon(np.r_[q[0] - q[1] * (SIDE + 0.5), (q[0] + q[1] * 0.25)[::-1]]).buffer(0))
    if not LOOK:
        print(pavecut.cut(f'{DATA}/pave', out), 'squares of pavement cut')
    for t in T.values():
        l, r, op = limits(t, T)
        P = t.at(t.st)
        tubes.append(dict(id=t.id, name=t.d['name'], kind=t.d['kind'], h=t.h, lanes=[[round(max(a - t.a, 0), 1), round(min(b, t.b) - t.a, 1), n, k] for a, b, n, k in t.d['lanes']],
                          st=[[round(float(v), 2) for v in (x, z, y, a, b)] + [int(o)] for (x, z), y, a, b, o in zip(P, t.y, l, r, op)],
                          m={str(e): list(m) for e, m in t.ends.items()}, wing={str(e): W[t.id, e] for e in t.ends}, **({'house': {str(e): w for e, w in t.d['house'].items()}} if 'house' in t.d else {}), **({'rails': t.d['rails']} if 'rails' in t.d else {})))
    # (the ground STAND m before and behind each front, every half metre from 1 m past its left end to 1 m past its right: as the game asks it, whatever square is loaded)
    for t in tubes:
        t['g'] = {}
        for e, (wl, wr) in t['wing'].items():
            q, o = (t['st'][-1], t['st'][-2]) if e == '1' else (t['st'][0], t['st'][1])
            f = np.array([q[0] - o[0], q[1] - o[1]]) / math.dist(q[:2], o[:2])
            n = np.array([-f[1], f[0]]) * (1 if e == '1' else -1)
            lat = np.arange(q[3] - wl - 1, q[4] + wr + 1.5, 0.5)
            sd = SD[t['id'], int(e)]
            near = np.clip(lat, q[3] - SIDE + STAND if sd[0] else -99, q[4] + SIDE - STAND if sd[1] else 99)          # (not where a street's wall beside it has its own step)
            t['g'][e] = [np.round(ground(np.array(q[:2]) + v[:, None] * n + f * k), 2).tolist() for k, v in ((STAND, near), (-STAND, lat))]
            if any(sd):
                t.setdefault('side', {})[e] = [None, None]
                for j in (0, 1):
                    if sd[j]:
                        n = len(sd[j][0])
                        i = np.linspace(0, n - 1, max(2, round(n / 2)) + 1)
                        q, a = (np.c_[np.interp(i, np.arange(n), v[:, 0]), np.interp(i, np.arange(n), v[:, 1])] for v in sd[j][:2])
                        lo, hi = ground(q - a * STAND), ground(q + a * STAND)
                        k = i > STAND + 1                  # (right before the front the ground's own heights go over into the roof's)
                        lo = np.interp(i, i[k], lo[k])
                        t['side'][e][j] = [[round(float(v), 2) for v in (*p, a, b)] for p, a, b in zip(q, lo, hi)]
    if LOOK:
        return
    for q in B.SQ.values():
        if q.file and q.moved:
            q.write()
    print(sum(q.moved for q in B.SQ.values() if q.file), 'squares written')
    json.dump(V, open(f'{DATA}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    with open(OUT, 'w') as f:
        f.write('{"tubes":[\n' + ',\n'.join(json.dumps(t, ensure_ascii=False, separators=(',', ':')) for t in tubes) + '\n]}\n')
    print(os.path.getsize(OUT) // 1024, 'KB', OUT)


if __name__ == '__main__':
    write(*main())
