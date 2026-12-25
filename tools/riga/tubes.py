"""The streets that go through under the railway or under another street in a tunnel, each a street a car drives through.

Dzirnavu iela and Emilijas Benjaminas iela under the tracks by the Central Station and the highway's own street at (8957, -4372): OpenStreetMap has them at level -1, the
scan sees the bridge over them and not the street, and the ground was drawn over them as a hill of 5 to 7 m. Here the ground is the tracks' own height round
the bridge, a trench at the street's height runs through it from the one end to the other (`dig`, called by lower.py banks), and a deck lies over the trench
(`lids`, called by ends.py). A lid's `tube` is how far from its middle the tunnel's walls stand: src/world/riga/damwall.js draws them, data.js has a car meet them.
Kugu iela under Akmens tilts needs none: its street is in the scan, and the streets over it get their plates from through.py.
"""
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402

# the street's name in OpenStreetMap, a place on it, how far to each side the tunnel goes, metres between the columns in its middle (0: none)
# and how much further its lid goes at its two ends than the scan has it (the ring road's edge runs past the mouth there)
TUBES = [('Dzirnavu iela', (1647, 565), 7.6, 0, 0, 0), ('Emīlijas Benjamiņas iela', (1220, 620), 10.6, 6.5, 0, 0), ('', (8957, -4372), 6.4, 0, 0, 6)]
AWAY, OVER, BANK = 24.0, 5.8, 2.85                         # (how far round it the scan has a hole; how far a lid goes past the walls; the trench past them: the ground's
                                                           # squares are 2.83 m from corner to corner, and with less the bank stood in through the walls in a row of spikes)


def axis(name, at, links):
    """The middle line of a tunnel's streets, a point a metre, 16 m on to both sides; and where on it OpenStreetMap has the tunnel begin and end."""
    L = [np.asarray(r['pts'], float)[:, :2] for r in links if r['lvl'] == -1 and not r['foot'] and r['ty'] != 10 and r['name'] == name and shapely.LineString(np.asarray(r['pts'])[:, :2]).distance(shapely.Point(*at)) < 20]
    L = [p if (p[-1] - p[0]) @ (L[0][-1] - L[0][0]) > 0 else p[::-1] for p in L]
    t = np.linspace(0, 1, 60)
    A = np.mean([[shapely.LineString(p).interpolate(v, normalized=True).coords[0] for v in t] for p in L], axis=0)
    a, b = A[0] - A[2], A[-1] - A[-3]
    A = np.r_[[A[0] + a / np.hypot(*a) * 16], A, [A[-1] + b / np.hypot(*b) * 16]]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))]
    m = np.arange(0, s[-1], 1.0)
    return ndimage.gaussian_filter1d(np.c_[np.interp(m, s, A[:, 0]), np.interp(m, s, A[:, 1])], 4, axis=0, mode='nearest')


def found(links, h):
    """Of each tunnel: its middle line, where the bridge over it begins and ends on it, and at each metre the heights of what lies over it and of its street."""
    import lower
    out, G = [], U.Ground(h)
    for name, at, half, gap, more, on in TUBES:
        A = axis(name, at, links)
        g = shapely.LineString(A)
        R, K, y = lower.scanned(shapely.get_coordinates(g.buffer(AWAY, cap_style='flat').exterior))
        q = np.c_[U.X0 + 2.0 * K, U.Z0 + 2.0 * R]
        P = shapely.points(q)
        s, off = shapely.line_locate_point(g, P), shapely.distance(g, P)
        m = np.arange(len(A))
        mid = off < min(half, 6.0)
        low = float(np.percentile(y[mid], 8))
        up = np.array([np.mean(y[mid & (np.abs(s - v) < 1.6)] > low + 2.6) > 0.5 if (mid & (np.abs(s - v) < 1.6)).any() else False for v in m])
        lab, n = ndimage.label(ndimage.binary_closing(np.r_[np.zeros(6, bool), up, np.zeros(6, bool)], iterations=5)[6:-6])
        k = max(range(1, n + 1), key=lambda i: (lab == i).sum())
        a, b = np.flatnonzero(lab == k)[[0, -1]]
        top = np.array([np.percentile(y[(off < 9) & (np.abs(s - v) < 5) & (y > low + 2.6)], 30) if a <= v <= b and ((off < 9) & (np.abs(s - v) < 5) & (y > low + 2.6)).any() else np.nan for v in m])
        ok = np.isfinite(top)
        top = ndimage.gaussian_filter1d(ndimage.median_filter(np.interp(m, m[ok], top[ok]), 15, mode='nearest'), 3, mode='nearest')
        a, b = a - more, b + on
        side = [np.median(G.at(np.array([A[i] for i in w]))) for w in (range(max(0, a - 11), max(1, a - 4)), range(min(len(A) - 1, b + 5), min(len(A), b + 12)))]
        out.append(dict(name=name, A=A, a=int(a), b=int(b), top=top, floor=np.interp(m, [a - 4, b + 4], side), half=half, gap=gap, R=R, K=K, y=y, s=s, off=off))
    return out


def dig(h, links):
    """{(row, column): height} of the ground's nodes: the tracks' bed whole round each tunnel, and the street through it."""
    put, T = {}, found(links, h)
    for t in T:
        g, n = shapely.LineString(t['A']), 0
        c0, r0 = ((t['A'].min(0) - AWAY - (U.X0, U.Z0)) // 2).astype(int)
        c1, r1 = ((t['A'].max(0) + AWAY - (U.X0, U.Z0)) // 2).astype(int)
        scan = {(int(r), int(c)): v for r, c, v in zip(t['R'], t['K'], t['y'])}
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                p = shapely.Point(U.X0 + 2.0 * c, U.Z0 + 2.0 * r)
                s, off = g.project(p), g.distance(p)
                if off > AWAY or not 0.5 < s < len(t['A']) - 1.5:
                    continue
                i = int(round(s))
                new = None
                if off <= t['half'] + (BANK if t['a'] - 1 <= s <= t['b'] + 1 else 1.2):      # (out in the open no wider than it must be: the ring road runs past a mouth)
                    if t['a'] - 3 <= s <= t['b'] + 3 or h[r, c] > t['floor'][i] + 0.25:
                        new = t['floor'][i]
                elif t['a'] + 1.2 <= s <= t['b'] - 1.2 and h[r, c] < t['top'][i] - 0.15 and scan.get((r, c), 99) > t['floor'][i] + 2.6:
                    new = t['top'][i]
                if new is not None and abs(new - h[r, c]) > 0.02:
                    put[r, c] = float(new)
                    n += 1
        print(f"  {t['name'] or 'the highway'}: {t['b'] - t['a']} m under {t['top'][t['a']]:.1f} .. {t['top'][t['b']]:.1f} m, its street at {t['floor'][t['a']]:.1f} .. {t['floor'][t['b']]:.1f}; {n} nodes")
    pickle.dump([{k: t[k] for k in ('name', 'A', 'a', 'b', 'top', 'half', 'gap')} for t in T], open(C.work('tubes.pkl'), 'wb'))
    return put


def room():
    """Where their trenches are."""
    f = C.work('tubes.pkl')
    return shapely.union_all([shapely.LineString(t['A']).buffer(t['half'] + BANK + 0.4) for t in pickle.load(open(f, 'rb'))] if os.path.exists(f) else [])


def across(P, Y, W, G):
    """A lid's heights from left to right at each of its stations: its own in the middle, the ground's at its edges, so that what drives over it (the ring road) meets no step there."""
    t = np.gradient(P, axis=0)
    n = np.c_[-t[:, 1], t[:, 0]] / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    e = [G.at(P + n * (sg * (W + 0.1))[:, None]) for sg in (1, -1)]
    l, r = [np.where(np.abs(h - Y) < 0.35, h, Y) for h in e]      # (by the mouths the bank falls away beside it)
    return np.stack([l, (l + Y) / 2, Y, (r + Y) / 2, r], 1)


def lids():
    """The decks over them, as ends.py has its own."""
    f, out = C.work('tubes.pkl'), []
    for t in pickle.load(open(f, 'rb')) if os.path.exists(f) else []:
        i = np.unique(np.r_[np.linspace(t['a'], t['b'], max(2, round((t['b'] - t['a']) / 3) + 1)).round().astype(int)])
        P, w = t['A'][i], t['half'] + OVER
        d = dict(P=P, Y=t['top'][i], W=np.full(len(i), w), rs=np.zeros(len(i), int), foot=False, q={'k': 1, 'n': 'tilts', 'b': 'girder', 'land': 1, 'tube': t['half']})
        if t['gap']:
            n = int((t['b'] - t['a'] - 4) // t['gap'])
            d['pr'] = [[round(float(v), 1) for v in t['A'][int(round(m))]] + [1] for m in np.linspace(t['a'] + 3, t['b'] - 3, n + 1)]
        out.append(d)
    return out
