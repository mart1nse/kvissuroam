#!/usr/bin/env python3
"""A bridge is as wide as the street on it.

    python3 tools/bake/span_width.py city=<folder of public/data> [look]                  (after span_streets.py in tools/bake/bridges.sh; a second run finds nothing)

Where the laser flight had only half of a bridge (a new one half built, a lorry's shade), its ribbon is narrower than its street, and a car in the outer lane drove beside it and fell down
to what is below: 10 m on Vana-Narva maantee. Where a ribbon narrows and a street's outer lane has no bridge under it for 6 m and more, its edge there is drawn out to the street's own edge, at the height the
bridge's fall across gives. No bridge by a timed lap (KEEP in bridge_ends.py).
"""
import json
import sys

import numpy as np
import shapely

import bridge_ends as B

LANE, EDGE = 1.0, 0.3                                     # m: how much of a street's edge may hang out before its lane does; how far past the street's edge the bridge then reaches


def main():
    c, n = B.City(True), 0
    roofs = shapely.union_all([d.shape for d in c.D]).buffer(0.3)
    on = [(l, w) for r, l, w in zip(c.R, c.L, c.w) if r.get('e') == 1]
    t = shapely.STRtree([l for l, _ in on])
    for d in c.D:
        if d.d['k'] != 1 or c.keep.intersects(d.shape):
            continue
        near = [on[i] for i in t.query(d.shape, 'dwithin', 6)]
        out = [shapely.LineString([p[:2] for p in l.coords]).buffer(w / 2 - LANE, cap_style='flat').difference(roofs) for l, w in near]
        along = d.line.buffer(20, cap_style='flat')                       # (beside it, not past its end; and half a metre of it at the least)
        out = [g.intersection(along).buffer(-0.25).buffer(0.25) for g in out]
        out = [q for g in out for q in getattr(g, 'geoms', [g]) if q.area > 2 and max(np.ptp(q.bounds[::2]), np.ptp(q.bounds[1::2])) > 6 and q.distance(d.shape) < 0.5]
        out = [q for q in out if min((w for w, p in zip(d.W, d.P) if q.distance(shapely.Point(p[:2])) < d.W.max() + 1), default=99) < 0.8 * d.W.max()]       # (as wide as it ever is: the street's line is off, not the bridge)
        out = [q for q in out if float(d.top(*q.representative_point().coords[0])) - B.height(*q.representative_point().coords[0]) > 1]
        if not out:
            continue
        P, H = d.P[:, :2], np.asarray([p[2:] for p in d.d['pts']], float)
        m, side = H.shape[1], np.c_[-d.t[:, 1], d.t[:, 0]]                 # (heights go from its left, +, to its right)
        fall = (H[:, 0] - H[:, -1]) / (2 * d.W)
        mid = H.mean(1)
        k = max(2, int(8 / max(np.median(np.hypot(*np.diff(P, axis=0).T)), 0.1)))
        fall = np.array([np.median(fall[max(0, i - k):i + k + 1]) for i in range(len(P))])
        lo, hi = -d.W.copy(), d.W.copy()
        for l, w in near:
            if not any(l.distance(q) < w / 2 for q in out):
                continue
            for i in range(len(P)):
                x = shapely.LineString([P[i] - side[i] * 25, P[i] + side[i] * 25]).intersection(l)
                if not x.is_empty:
                    a = float((np.asarray(shapely.get_coordinates(x)[0]) - P[i]) @ side[i])
                    if -d.W[i] - 9 < a < d.W[i] + 9:
                        lo[i], hi[i] = min(lo[i], a - w / 2 - EDGE), max(hi[i], a + w / 2 + EDGE)
        grew = (d.W * 2 + 0.05 < hi - lo)
        if not grew.any():
            continue
        r = max(2, int(5 / max(np.median(np.hypot(*np.diff(P, axis=0).T)), 0.1)))
        for f, g in ((np.min, lo), (np.max, hi)):                          # (its new edges without teeth)
            y = np.array([f(g[max(0, i - r):i + r + 1]) for i in range(len(g))])
            g[:] = np.array([y[max(0, i - r):i + r + 1].mean() for i in range(len(y))])
        whole = 2 * d.W > 0.85 * (hi - lo)                                 # (its fall across where it is whole: half a ribbon's own, drawn out to twice its width, stood 2 m aslant on Vana-Narva maantee)
        if whole.sum() > 1:
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
            fall = np.interp(s, s[whole], fall[whole])
        for i in range(len(P)):
            a = (lo[i] + hi[i]) / 2
            at = P[i] + side[i] * a
            hw = (hi[i] - lo[i]) / 2
            ys = [mid[i] + fall[i] * (a + hw * (1 - 2 * j / (m - 1))) for j in range(m)]
            d.d['pts'][i] = [round(float(v), 2) for v in (*at, *ys)]
            d.W[i] = hw
        d.d['ws'] = [round(float(v), 2) for v in d.W]
        d.d['hw'] = round(float(d.W.max()), 2)
        n += 1
        p = max(out, key=lambda q: q.area).representative_point()
        print(f'   {d.d.get("n") or "a bridge"} at ({p.x:.0f},{p.y:.0f}): wider at {grew.sum()} of its {len(P)} stations, {2 * d.W.max():.1f} m at most; {sum(q.area for q in out):.0f} m2 of lane had no bridge')
    print(f'{B.CITY or "tartu"}: {n} bridges made as wide as their streets')
    if n and 'look' not in sys.argv:
        v = json.load(open(f'{B.DIR[0]}/vectors.json'))
        own = [d for d in v['decks'] if d['k'] == 1 and not d.get('mend') == 'no']
        for a, b in zip(own, [q for q in c.D if q.d['k'] == 1]):
            a.update(b.d)
        json.dump(v, open(f'{B.DIR[0]}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))


main()
