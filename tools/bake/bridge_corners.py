#!/usr/bin/env python3
"""The last lips at the bridges' ends, one place at a time, judged by the test itself (Martin, 24 Dec 2026: "also roads going smoothly onto bridge and back").

    python3 tools/bake/bridge_corners.py city=hel [lim=0.05] [box=x0,z0,x1,z1]        (after bridge_ends.py; some 6 s a place, the last step of all)

`tools/bridge-ends-test.mjs` drives every lane over every bridge end and says where a wheel still finds a step. At each such place four ways are tried on the
ground there and the one the test likes best is kept, none if none is better:
  - again: the ends drawn anew by bridge_ends.py, now that the ground round them has settled;
  - up: the corners of ground right at a bridge's edge that fell away with the slope or the wall under it (the ground's heights are 2 m apart) come up to the
    plane the street lies in there; both: those that stand over it come down too; wide: the same, the plane read from 9 m round it, not 6.
A street that goes by lower down keeps its ground, and nothing within KEEP (laps, tunnels) is touched. A second run finds little.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import shapely

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
city = next(a[5:] for a in sys.argv if a.startswith('city='))
LIM = float(next((a[4:] for a in sys.argv if a.startswith('lim=')), 0.05))
BOX = [float(v) for a in sys.argv if a.startswith('box=') for v in a[4:].split(',')]
sys.argv = ['bridge_ends.py', f'city={city}', 'look']
import bridge_ends as B  # noqa: E402

OUT = tempfile.mkdtemp() + '/found.json'


def test(*box):
    r = subprocess.run(['node', 'tools/bridge-ends-test.mjs', f'city={city}', f'json={OUT}'] + (['box=%f,%f,%f,%f' % box] if box else []), capture_output=True, text=True, cwd=ROOT).stdout
    return json.load(open(OUT)), int(re.search(r'trench across (\d+)', r)[1])


def score(box):
    """What a player would feel there: steps first, then kinks and tilts, a bank or a trench across a street worst of all."""
    found, banks = test(*box)
    return sum(max(0, f['step'] - 0.05) * 10 + max(0, f['kink'] - 5) / 10 + max(0, f['tilt'] - 4) / 20 for f in found) + banks * 3, max([f['step'] for f in found], default=0), banks, found


class Some(list):
    """The streets, of which crossings() looks only at some."""
    pick, NO = None, shapely.LineString()

    def __iter__(s):
        return list.__iter__(s) if s.pick is None else iter([list.__getitem__(s, i) if i in s.pick else s.NO for i in range(len(s))])


def again(C, box):
    C.L.pick = {int(i) for i in C.rt.query(box, 'intersects')}
    X = [v for v in C.crossings() if box.contains(v[4])]
    C.L.pick = None
    while X:
        g = [X.pop(0)]
        for a in g:
            for b in X[:]:
                if a[4].distance(b[4]) < 16:
                    g.append(b)
                    X.remove(b)
        C.ease(g)


def corners(C, box, found, way):
    ids = [int(i) for i in C.rt.query(box, 'intersects')]
    decks = [C.D[int(k)] for k in C.dt.query(box, 'intersects')]
    R = 9 if way == 'wide' else 6
    for f in found:
        fx, fz = f['at']
        mine = [i for i in ids if C.R[i]['name'] == f['name'] and C.L[i].distance(shapely.Point(fx, fz)) < C.w[i] / 2 + 1.5]
        if f['step'] < 0.05 or not mine:
            continue
        run = shapely.union_all([C.L[i].buffer(C.w[i] / 2 + 0.3, cap_style='flat') for i in mine])
        X, Z = np.meshgrid(np.arange(fx - R, fx + R + 0.1, 0.5), np.arange(fz - R, fz + R + 0.1, 0.5))
        m = shapely.contains_xy(run, X, Z) & (np.hypot(X - fx, Z - fz) < R)
        X, Z = X[m], Z[m]
        if len(X) < 20:
            continue
        # what the wheels stand on there, and the plane most of it lies in
        T, on = np.array([B.height(x, z) for x, z in zip(X, Z)]), np.zeros(len(X), bool)
        for d in decks:
            q = np.flatnonzero(shapely.contains_xy(d.shape, X, Z))
            if len(q):
                y = d.top(X[q], Z[q])
                n = ~on[q] | (y > T[q])
                T[q[n]] = y[n]
                on[q] = True
        A, c = np.c_[X - fx, Z - fz, np.ones(len(X))], np.array([0, 0, np.quantile(T, 0.7)])
        for _ in range(25):
            w = 1 / (1 + ((T - A @ c) / 0.06) ** 2)
            c = np.linalg.lstsq(A * w[:, None], T * w, rcond=None)[0]
        e = np.abs(T - A @ c)
        bad = ~on & (e > 0.04)
        if (e < 0.08).mean() < 0.5 or not bad.any():
            continue
        P = B.Patch(fx - R - 3, fz - R - 3, fx + R + 3, fz + R + 3)
        Y = c[0] * (P.X - fx) + c[1] * (P.Z - fz) + c[2] - 0.01
        need = np.zeros(P.h.shape, bool)
        for x, z in zip(X[bad], Z[bad]):
            need |= (np.abs(P.X - x) < 2) & (np.abs(P.Z - z) < 2)
        for i in ids:
            n = shapely.distance(C.L[i], shapely.points(P.X, P.Z)) < C.w[i] / 2 + 0.4
            if i not in mine and n.any() and np.nanmedian((Y - P.h)[n]) > 1.2:
                need &= ~n
        need &= np.isfinite(P.h) & ((P.h < Y) if way == 'up' else (P.h < Y + 1))
        P.h[need] = Y[need]
        P.put()


def main():
    C = B.City(True)
    C.L = Some(C.L)
    G = []
    for v in sorted((v for v in test(*BOX)[0] if v['step'] > LIM or v['kink'] > 25), key=lambda v: -v['step']):
        g = next((g for g in G if math.hypot(g[0]['x'] - v['x'], g[0]['z'] - v['z']) < 22), None)
        g.append(v) if g else G.append([v])
    print(f'{city}: {sum(map(len, G))} lanes at {len(G)} places')
    won = 0
    for g in G:
        x, z = sum(v['x'] for v in g) / len(g), sum(v['z'] for v in g) / len(g)
        r = max(max(abs(v['x'] - x), abs(v['z'] - z)) for v in g) + 14
        if C.keep.intersects(shapely.box(x - r, z - r, x + r, z + r)):
            continue
        box = (x - r - 6, z - r - 6, x + r + 6, z + r + 6)
        first = best = score(box)
        ks = [q.k for q, _, _ in B.Patch(x - r - 45, z - r - 45, x + r + 45, z + r + 45).each() if q.file]
        was = {k: B.SQ[k].H.copy() for k in ks}
        keep, how = was, None
        for way in ('again', 'up', 'both', 'wide'):
            for k in ks:
                B.SQ[k].H = was[k].copy()
            if way == 'again':
                again(C, shapely.box(x - r - 10, z - r - 10, x + r + 10, z + r + 10))
            else:
                corners(C, shapely.box(*box), first[3], way)
            if all((B.SQ[k].H == was[k]).all() for k in ks):
                continue
            for k in ks:
                B.SQ[k].write()
            s = score(box)
            if s[0] < best[0] - 0.3 and s[2] <= first[2]:
                best, how, keep = s, way, {k: B.SQ[k].H.copy() for k in ks}
        for k in ks:
            B.SQ[k].H = keep[k]
            B.SQ[k].write()
        won += how is not None
        print(f"{g[0]['name']} {x:.0f},{z:.0f}: step {first[1]:.2f} -> {best[1]:.2f} m, score {first[0]:.1f} -> {best[0]:.1f}", how or 'as it was', flush=True)
    print('better at', won)


if __name__ == '__main__':
    main()
