#!/usr/bin/env python3
"""A street that goes under a bridge gets through: the earth the ground model kept there is dug out (Tapa's highway over the road below, 24 Dec 2026).

    python3 tools/bake/under_open.py city=<folder of public/data> [look]                  (after bridge_ends.py; a second run finds nothing)

A bridge of one short span is filled in by a ground model of 5 or 10 m, and by a bake that levels the street on top of it. Where a street
lies low on both sides of a bridge and higher than the line between them right under it, it is dug to that line as wide as it is, with walls
that go up steeply to the bridge's feet; and a bridge that is no longer than its street is wide is drawn out over those walls (2 m a node), or
there is a hole before its end. So: `bridge_gaps.py`, `bridge_ends.py`, this, and if it dug anything `bridge_ends.py` again. Helsinki has a finer one of its own (`lower` in tools/hel/mend.py).
"""
import json
import math
import sys

import numpy as np
import shapely

import bridge_ends as B

LOW, OUT = 2.8, ((7.0, 0.5), (11.0, 1.5), (15.0, 2.0))                            # m: how far under the top it lies on both sides, what counts as earth in the way, how far out it is asked


def longer(c, k, line, need):
    """The bridge's ends moved out until each is `need` m from the middle of the street under it."""
    d, out = c.D[k], 0.0
    for e, i in ((0, 1), (-1, -2)):
        v = d.P[e, :2] - d.P[i, :2]
        l = math.hypot(*v)
        v = v / l
        more = 0.0
        while more < 7 and line.distance(shapely.Point(d.P[e, :2] + v * more)) < need:
            more += 0.1
        if not 0.15 < more < 7 or any(j != k and c.D[j].shape.distance(shapely.Point(d.P[e, :2] + v * more)) < d.W[e] + 1 for j in c.dt.query(shapely.Point(d.P[e, :2]).buffer(d.W[e] + more + 2))):
            continue
        q, r, f = d.d['pts'][e], d.d['pts'][i], more / l
        q[:4] = [round(a + (a - b) * f * (1 if n < 2 else 0.5), 2) for n, (a, b) in enumerate(zip(q[:4], r[:4]))]
        out = max(out, more)
    return out


def main():
    c, n, seen = B.City(True), 0, []                                     # (what lies over a tunnel's trench too)
    roofs = shapely.union_all([d.shape for d in c.D])
    # (the street on top where no bridge carries it, a slit between two of them or the bank at an end: not to be dug away)
    near, inner = shapely.union_all([d.shape for d in B.LIDS]).buffer(14), roofs.buffer(-2.05, join_style='mitre')          # (round a lid no street has a word that it lies on top)
    bank = [(l if r.get('e', 0) == 1 else l.intersection(near), w) for l, w, r in zip(c.L, c.w, c.R)]
    bank = shapely.union_all([l.difference(inner).buffer(w / 2 + 2.2, cap_style='flat') for l, w in bank if not l.is_empty])
    U, W = [l for l, _ in c.under], [w for _, w in c.under]
    ends = shapely.STRtree([shapely.Point(l.coords[f]) for l in U for f in (0, -1)])
    for i, (l, w) in enumerate(c.under):
        if w < 2:
            continue
        for k in c.dt.query(l, 'intersects'):
            d = c.D[k]
            if c.keep.intersects(d.shape) or d.d['k'] == 0 and not c.dug[i]:
                continue
            for q in B.parts(l.intersection(d.shape)):
                a, b = sorted(l.project(shapely.Point(p)) for p in (q.coords[0], q.coords[-1]))
                line = l
                if a < 16 or b > l.length - 16:                           # (a street drawn in pieces that meet under the bridge or by it)
                    line = shapely.LineString(np.r_[B.onward(U, W, ends, i, 0, 16)[0][::-1], np.asarray(l.coords), B.onward(U, W, ends, i, 1, 16)[0]])
                x = max(B.parts(line.intersection(d.shape)), key=lambda v: v.length, default=None)
                mid = shapely.LineString(d.P[:, :2])                          # (or its last metre comes down on the street's far side)
                if x is None or d.d['k'] == 1 and not line.crosses(mid) and not (line.distance(mid) < 2.5 and x.length < 2.4 * d.W.max() + 1):
                    continue
                a, b = sorted(line.project(shapely.Point(p)) for p in (x.coords[0], x.coords[-1]))
                a0, b0 = a, b
                side = [sorted(line.project(shapely.Point(p)) for p in (v.coords[0], v.coords[-1])) for v in B.parts(line.intersection(roofs))]
                for _ in side:                                        # (the bridges side by side over it, a carriageway each, are one)
                    for q0, q1 in side:
                        if q0 < b + 9 and q1 > a - 9:
                            a, b = min(a, q0), max(b, q1)
                e0, e1 = a, b
                for out, hump in OUT:
                    a, b = e0 - out, e1 + out
                    if a < 0 or b > line.length:
                        break
                    if out == OUT[0][0]:                                  # (a quick look first: low on both sides at all?)
                        m = line.interpolate((a0 + b0) / 2)
                        t = float(d.top(m.x, m.y))
                    if t - max(B.height(*line.interpolate(v).coords[0]) for v in (a, b)) < LOW - 0.3:
                        continue
                    s = np.arange(a, b + 0.01, 0.5)
                    p = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
                    h = np.array([B.height(*v) for v in p])
                    t = float(np.nanmean(d.top(p[:, 0], p[:, 1])[(s > a0) & (s < b0)]))
                    y = np.interp(s, [a, b], [h[0], h[-1]])
                    if np.isfinite(h).all() and t - max(h[0], h[-1]) >= LOW and (h - y).max() >= hump:
                        break
                else:
                    continue
                if a < 0 or b > line.length:
                    continue
                m = line.interpolate((a + b) / 2)
                if any(m.distance(v) < 3 for v in seen):
                    continue
                seen.append(m)
                hw = min(w / 2, d.line.length / 2 - 1.0)
                piece = B.cut(line, a, b)
                P = B.Patch(*shapely.box(*piece.bounds).buffer(12).bounds)
                at = shapely.points(P.X, P.Z)
                u, off = shapely.line_locate_point(piece, at), shapely.distance(piece, at)
                top = np.interp(u, s - a, y) + np.maximum(off - hw, 0) * 4 + 0.02
                dig = (off < hw + 3) & (u > 0.01) & (u < piece.length - 0.01) & (P.h > top) & ~shapely.contains_xy(bank, P.X, P.Z)
                P.h[dig] = top[dig]
                most = P.put()
                n += 1
                more = 0.0 if d.d['k'] == 0 else longer(c, k, line, hw + (t - h[0]) / 4 + (1.0 if w > 3 else 2.6))      # (bridge_ends.py leaves a path less room)
                print(f'   {d.d.get("n") or "a bridge"} at ({m.x:.0f},{m.y:.0f}): a street of {w} m lay {(h - y).max():.1f} m too high under it, {t - h[0]:.1f} m under its top beside it; dug {most:.1f} m, the bridge {more:.1f} m longer')
    print(f'{B.CITY}: {n} streets dug free under a bridge')
    if n and 'look' not in sys.argv:
        for q in B.SQ.values():
            if q.file and q.moved:
                q.write()
        v = json.load(open(f'{B.DIR[0]}/vectors.json'))
        own = [d for d in v['decks'] if d['k'] == 1 and not d.get('mend') == 'no']
        for a, b in zip(own, [q for q in c.D if q.d['k'] == 1]):
            a['pts'] = b.d['pts']
        json.dump(v, open(f'{B.DIR[0]}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))


main()
