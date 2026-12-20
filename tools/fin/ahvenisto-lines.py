"""Ahvenisto: the stadium's edges and the lap's way through the apron from the lines Martin drew.

    python3 tools/fin/ahvenisto-lines.py track.json edges2.json      # then ahvenisto-ground.py edges2.json track.json

Martin, 21 Dec 2026, with a picture of the 2026 air photo and both edges drawn on it in yellow ("Track lines here"), and of
the loop round the small grass island that the lap had followed from 560 to 700 m: "Yep it goes straight through, the
darker other loop is for drift". Laid on the photo (his picture is the photo three times enlarged, north up; it fitted to
0.1 m) the game's edges agreed with his within 0.2 to 0.6 m round the wooded lap, were up to 4 m off in the first
hairpin, where they cut across the wide dark tarmac, and went round the drift loop where the lap crosses the apron.

So in both edges are his lines all the way round ("You can use the yellow lines everywhere I think"): tools/fin/
ahvenisto-lines.json, the two edges in EPSG:3067, read off his picture (the stadium by walking between the yellow lines,
the wooded lap across our own trace, taking the yellow line within 4.5 m of the measured edge; within 7 m of the
crossing, where the other road's lines cross, and at the few stations where no yellow was found, the refit edge eased
in). The picture itself is not kept here. The lap's line is the middle between the edges, laid out again every 2 m, so
the stations' numbers change: `wood` in the output says where the wooded lap begins and ends now. The ground is fitted
again after it (ahvenisto-ground.py), then the lap, the rails and the bake as before.
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
WOOD = (385, 1312)          # the wooded lap in the stations of the track this starts from


def main():
    tr = json.load(open(sys.argv[1]))
    assert not tr.get('lines'), 'this track already has the lines: start again from ahvenisto-refit.py'
    p = np.array(tr['p']); n = len(p)
    ln = json.load(open(f'{HERE}/ahvenisto-lines.json'))
    el, er = np.array(ln['L']), np.array(ln['R'])
    # each point of the lines, the old station nearest it along the lap (to carry each station's own readings)
    T = cKDTree(p)
    old = np.array([T.query(q)[1] for q in (el + er) / 2])
    mid = (el + er) / 2
    # start where the lap started
    s = int(np.argmin(np.linalg.norm(mid - p[0], axis=1)))
    el, er, mid, old = (np.roll(v, -s, 0) for v in (el, er, mid, old))
    for _ in range(2):
        mid = np.c_[[ndimage.uniform_filter1d(mid[:, c], 3, mode='wrap') for c in (0, 1)]].T
    seg = np.linalg.norm(np.roll(mid, -1, 0) - mid, axis=1); s_ = np.r_[0, np.cumsum(seg)]
    length = s_[-1]; nn = int(round(length / 2)); step = length / nn
    at = np.arange(nn) * step
    q = np.c_[[np.interp(at, s_, np.r_[mid[:, c], mid[:1, c]]) for c in (0, 1)]].T
    t2 = np.roll(q, -1, 0) - np.roll(q, 1, 0); t2 /= np.linalg.norm(t2, axis=1)[:, None]
    r2 = np.c_[t2[:, 1], -t2[:, 0]]
    near = cKDTree(mid).query(q)[1]
    # (at the crossing the nearest point of the middle line can be the other road's: take it along the lap instead)
    along = np.round(at / length * len(mid)).astype(int) % len(mid)
    far = np.abs(((near - along + len(mid) // 2) % len(mid)) - len(mid) // 2) > 30
    near = np.where(far, along, near)

    def reach(edge, way):
        out = np.full(nn, np.nan); k = len(edge)
        for i in range(nn):
            best = np.inf
            for j in range(near[i] - 20, near[i] + 20):
                A, B = edge[j % k], edge[(j + 1) % k]
                d = B - A; den = way[i, 0] * d[1] - way[i, 1] * d[0]
                if abs(den) < 1e-9:
                    continue
                w = A - q[i]
                u = (w[0] * d[1] - w[1] * d[0]) / den                # along the ray
                v = (w[0] * way[i, 1] - w[1] * way[i, 0]) / den      # along the segment
                if u > 0 and -1e-6 <= v <= 1 + 1e-6:
                    best = min(best, u)
            out[i] = best
        bad = ~np.isfinite(out)
        if bad.any():
            x = np.arange(nn); out[bad] = np.interp(x[bad], x[~bad], out[~bad], period=nn)
        return out
    Ln, Rn = reach(el, -r2), reach(er, r2)
    Ln, Rn = (ndimage.gaussian_filter1d(v, 1.0, mode='wrap') for v in (Ln, Rn))
    o = old[near]
    wood = np.nonzero((o >= WOOD[0]) & (o < WOOD[1]))[0]
    out = {k: v for k, v in tr.items() if k not in ('h', 'cross', 'cross20', 'cross26', 'rmse', 'carried', 'crossing', 'bends')}
    carry = lambda key, fill: [tr[key][j] for j in o]
    out.update(length=round(float(length), 2), step=float(step), p=np.round(q, 3).tolist(), L=np.round(Ln, 3).tolist(), R=np.round(Rn, 3).tolist(),
               srcL=[3] * nn, srcR=[3] * nn, rgbL=carry('rgbL', None), intL=carry('intL', None), rgbR=carry('rgbR', None),
               intR=carry('intR', None), L0=np.round(Ln, 3).tolist(), R0=np.round(Rn, 3).tolist(), lines=True, wood=[int(wood[0]), int(wood[-1]) + 1],
               refit=tr.get('refit') or True)
    json.dump(out, open(sys.argv[2], 'w'))
    w = Ln + Rn
    print('trace %.1f m (was %.1f), %d stations of %.3f m; width %.1f..%.1f, mean %.1f; the wooded lap is stations %d..%d' %
          (length, tr['length'], nn, step, w.min(), w.max(), w.mean(), wood[0], wood[-1] + 1))


if __name__ == '__main__':
    main()
