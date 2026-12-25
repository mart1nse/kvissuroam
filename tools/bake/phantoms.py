#!/usr/bin/env python3
"""Spans that are no bridge (Martin, 25 Dec 2026, of the lips at Tallinn's bridge ends: "yep i think so").

    python3 tools/bake/phantoms.py city=<folder of public/data> [look]                    (the very first in tools/bake/bridges.sh; a second run finds nothing)

The first bake of a city made a span of every stretch of street the map calls a bridge. Where the laser flight gave the true bridge later the old span mostly
went, but some stayed: one of 456 m floated up to 4 m over Narva maantee with the river's two real bridges under it, and let a car fall 2.4 m at its end; two
lay a metre and a half under the real ones, two inside a highway's bank. Each is named here by its middle and its height there, looked at in the photo and the relief.
And one for a street that goes UNDER a highway (`BELOW`): the map calls 1. Väo ühendustee a bridge where it crosses under Narva maantee, so it had a ramp of its own up over
the highway, 169 m long, into the railings of the highway's bridges. That much of the street says no more that it lies on a bridge.

And one bridge that the list has as two that lie over one another (`ONE`: 2. Kroodi ühendustee beside Vana-Narva ühendustee over Muuga sadama tee): the scan had seen
only one of them, the other lay level at its first end's height for 60 m, 1.3 m under it at last. It is laid as high as the seen one is, and evenly on to its own ends.
"""
import json
import math
import sys

import numpy as np
import shapely
from scipy import ndimage

import bridge_ends as B

GONE = {'tln': [(3816, 2046, 34.7), (-13854, 14921, 31.1), (-13829, 14921, 31.0), (-90, 9366, 46.0), (-106, 9368, 45.9)]}
BELOW = {'tln': [(3451, 2194, 39.9)]}
ONE = {'tln': [((7793, 661), (7790, 669))]}                # (a point on each: the one laid wrong, the one that was seen)


def one(v, wrong, seen):
    """A span as high as the one it lies over: its own two ends, the seen one's height wherever that reaches, evenly between."""
    D = [(d, B.Deck(d)) for d in v['decks'] if d['k'] == 1]
    a, b = (min((q for q in D if q[1].shape.distance(shapely.Point(p)) < 2), key=lambda q: q[1].line.distance(shapely.Point(p)))[1] for p in (wrong, seen))
    P, at = a.P, a.at
    n = np.c_[-a.t[:, 1], a.t[:, 0]] * a.W[:, None]
    line = np.interp(at, at[[0, -1]], P[[0, -1], 2:].mean(1))
    Y = np.empty((len(P), 2))
    for i, o in enumerate((1, -1)):
        q = P[:, :2] + n * o
        far = shapely.distance(b.shape, shapely.points(q))
        u = shapely.line_locate_point(b.line, shapely.points(q))
        on = (far < 3) & (u > 0.5) & (u < b.line.length - 0.5)
        y = np.array([float(b.top(*c)) for c in q])
        on[[0, -1]], y[0], y[-1] = True, line[0], line[-1]
        Y[:, i] = np.interp(at, at[on], y[on])
    for _ in range(3):
        Y[1:-1] = ndimage.uniform_filter1d(Y, 5, axis=0, mode='nearest')[1:-1]
    most = float(np.abs(Y.mean(1) - P[:, 2:].mean(1)).max())
    if most < 0.05:
        return 0
    k = len(a.d['pts'][0]) - 2
    a.d['pts'] = [[*p[:2], *(round(float(l + (r - l) * f), 2) for f in np.linspace(0, 1, k))] for p, (l, r) in zip(a.d['pts'], Y)]
    print(f'   {a.d.get("n")} at ({wrong[0]},{wrong[1]}): as high as the bridge it is one with, by up to {most:.2f} m')
    return 1


def main():
    f = f'{B.DIR[0]}/vectors.json'
    v, out, low = json.load(open(f)), [], []
    for d in v['decks']:
        p = d['pts'][len(d['pts']) // 2]
        if d['k'] == 1 and any(math.dist(p[:2], g[:2]) < 3 and abs(sum(p[2:]) / len(p[2:]) - g[2]) < 0.4 for g in GONE.get(B.CITY, []) + BELOW.get(B.CITY, [])):
            print(f'   {d.get("n") or "a span"} at ({p[0]:.0f},{p[1]:.0f}), {p[2]:.1f} m up')
            out.append(id(d))
            if any(math.dist(p[:2], g[:2]) < 3 for g in BELOW.get(B.CITY, ())):
                own = B.Deck(d).shape.buffer(6)
                low += [r for r in v['roads'] if r.get('e') == 1 and len(r['pts']) > 1 and own.contains(shapely.LineString([q[:2] for q in r['pts']]))]
    even = sum(one(v, *q) for q in ONE.get(B.CITY, ()))
    print(f'{B.CITY or "tartu"}: {len(out)} spans that are no bridge taken away, {even} laid as high as the one it is one with')
    for r in low:
        del r['e']
        print('   goes under:', r.get('name') or r['type'], [round(c) for c in r['pts'][0][:2]], [round(c) for c in r['pts'][-1][:2]])
    if (out or even) and 'look' not in sys.argv:
        v['decks'] = [d for d in v['decks'] if id(d) not in out]
        json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))


main()
