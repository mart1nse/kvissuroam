#!/usr/bin/env python3
"""No earth over a railway or metro track beside a bridge (Martin, 24 Dec 2026: "the usual underpass and overpass audit").

    python3 tools/bake/track_beds.py city=<folder of public/data> [look]        (the last of tools/bake/bridges.sh; a second run finds next to nothing)

The ground laid anew before a bridge's end has a bank to its sides, and by a railway cutting that bank ran out over the nearest track: 0.4 to 7 m of earth on
the rails, which go by the ground. A track climbs no steeper than some 3 in 100, so whatever stands up out of its own line and is shorter than BUMP is no part of it:
within BED m of the track's middle the ground is cut down to that line again (the bank ends in a wall there, as beside a real one), but never where a
street crosses on the level. Only within NEAR m of a bridge: elsewhere the ground is as the scan has it.
"""
import json
import os
import sys

import numpy as np
import shapely

import bridge_ends as B

BUMP, BED, NEAR, OVER, MOUTH = 44, 2.9, 30, 0.3, 3.0
HEAVY = (1, 2, 3)                                          # (rails.json's kinds: railways and the metro on the ground, not the trams in their streets)


def opened(y, n):
    """The line under what stands out of a profile (a point a metre) and is shorter than n m."""
    k = n // 2
    s = np.lib.stride_tricks.sliding_window_view(np.pad(y, k, mode='edge'), 2 * k + 1).min(1)
    return np.lib.stride_tricks.sliding_window_view(np.pad(s, k, mode='edge'), 2 * k + 1).max(1)


def main():
    f = f'{B.DIR[0]}/rails.json'
    if not os.path.exists(f):
        return print(f'{B.CITY}: no tracks')
    c, r, said = B.City(), json.load(open(f)), []
    level = [(l, w) for l, w in c.under if w >= 3]          # (streets on the ground, those under a bridge too)
    lt = shapely.STRtree([l for l, _ in level])
    for i, t in enumerate(r['t']):
        if t[0] not in HEAVY:
            continue
        l = shapely.LineString(np.cumsum(np.asarray(t[1:], float).reshape(-1, 2), axis=0) / 10)
        off = [(b[1] / 10, b[2] / 10) for b in r['b'] if b[0] == i]
        s = np.arange(0, l.length, 1.0)
        p = shapely.get_coordinates(shapely.line_interpolate_point(l, s))
        n = np.gradient(p, axis=0) if len(p) > 1 else np.zeros_like(p)
        n /= np.maximum(np.hypot(*n.T), 1e-9)[:, None]
        y = np.array([np.nanmax([B.height(a + o * -v, b + o * u) for o in (-1.4, 0, 1.4)] + [-99]) for (a, b), (u, v) in zip(p, n)])
        on = np.isfinite(y) & (y > -90)
        for a, b in off:                                   # (on a bridge of its own there is no ground to go by)
            on &= (s < a - 1) | (s > b + 1)
        for run in np.split(np.arange(len(s)), np.flatnonzero(np.diff(on.astype(int))) + 1):
            if not on[run[0]] or len(run) < 12:
                continue
            q = opened(y[run], BUMP)
            by = np.array([c.dt.query(shapely.Point(*p[k]), 'dwithin', NEAR).size > 0 for k in run])
            up = (y[run] - q > OVER) & by
            if not up.any():
                continue
            for g in np.split(np.arange(len(run)), np.flatnonzero(np.diff(up.astype(int))) + 1):
                if not up[g[0]]:
                    continue
                mouth = g[0] < 3 or g[-1] > len(run) - 4
                if mouth:       # (it ends in a bank: a tunnel's mouth. Its foot is taken off the rails, the bank stays)
                    low = y[run][g] - q[g] < MOUTH
                    g = g[np.logical_and.accumulate(low)] if g[0] >= 3 else g[np.logical_and.accumulate(low[::-1])[::-1]]
                    if len(g) < 2:
                        continue
                a, b = max(g[0] - 3, 0), min(g[-1] + 3, len(run) - 1)
                m = shapely.LineString(p[run[a:b + 1]])
                P = B.Patch(*(np.array(m.bounds) + (-5, -5, 5, 5)))
                at = shapely.points(P.X, P.Z)
                cut = (shapely.distance(m, at) < BED) & np.isfinite(P.h) & ~shapely.contains_xy(c.keep, P.X, P.Z)
                for k in lt.query(m, 'dwithin', 8):
                    cut &= ~shapely.contains_xy(level[k][0].buffer(level[k][1] / 2 + 0.6, cap_style='flat'), P.X, P.Z)
                to = np.interp(shapely.line_locate_point(m, at), np.arange(b - a + 1), q[a:b + 1])
                P.h = np.where(cut & (P.h > to) & (P.h - to < (MOUTH if mouth else 99)), to, P.h)
                d = P.put()
                if d > 0.05:
                    said.append((round(d, 2), i, t[0], p[run[g[len(g) // 2]]].round().astype(int).tolist(), len(g)))
    print(f'{B.CITY}: earth over a track at {len(said)} places')
    for v in sorted(said, reverse=True)[:60 if 'look' in sys.argv else 8]:
        print('   %.2f m on track %d (kind %d) at %s, %d m' % v)
    if 'look' in sys.argv:
        return
    k = [q for q in B.SQ.values() if q.file and q.moved]
    for q in k:
        q.write()
    print(len(k), 'squares written')


if __name__ == '__main__':
    main()
