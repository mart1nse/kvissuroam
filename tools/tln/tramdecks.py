"""The road's ramps and bridges beside Tallinn's trams on Pärnu maantee (26 Dec 2026). The laser gave each carriageway its own deck with a parapet on both sides; the trams
run between the two at the same height, so the inner parapet stood on their rails. It goes where a tram's line is beside it, and a ramp that reaches in under the
trams' strip ends at the strip. Writes public/data/tln/vectors.json (`tr`: done, so a second run changes nothing). After tramlines.py ways; again after a new bake of the bridges.

    python3 -I tools/tln/tramdecks.py
"""
import json
import os

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data', 'tln')
STRIP = 1.4                                     # m from a track's middle to its strip's edge, and a little
BESIDE = 4.5                                    # (a parapet nearer a track's middle than this stands between the road and it, or between the two tracks)
AT = (-5990, -5800, 4650, 5200)                 # the viaduct over the railway, with its four ramps


def ways():
    out = []
    for line in json.load(open(os.path.join(DATA, 'tramlines.json'))):
        p = np.array(line['p'], float).reshape(-1, 2).cumsum(0).cumsum(0) / 100
        k = np.arange(0, len(p) - 1, 0.1)
        out.append(np.c_[np.interp(k, np.arange(len(p)), p[:, 0]), np.interp(k, np.arange(len(p)), p[:, 1])])
    return np.vstack(out)


def main():
    f = os.path.join(DATA, 'vectors.json')
    v = json.load(open(f))
    W = ways()
    T = cKDTree(W)
    for i, d in enumerate(v['decks']):
        P = np.array([q[:2] for q in d['pts']], float)
        x, z = P[len(P) // 2]
        if d.get('tr') or d['k'] != 1 or 'rs' not in d or 'ws' not in d or not (AT[0] < x < AT[1] and AT[2] < z < AT[3]):
            continue
        ws = np.array(d['ws'], float)
        t = np.gradient(P, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.c_[-t[:, 1], t[:, 0]]            # (towards its left, the railing bit 1; its right is bit 2)
        far, j = T.query(P)
        off = ((W[j] - P) * n).sum(1)
        along = np.abs(((W[j] - P) * t).sum(1))
        gap = np.abs(off) - ws                  # a track's middle, out from the deck's edge
        if not ((far < ws + BESIDE) & (along < 1.5)).sum() > 8:
            continue
        side = 1 if np.median(off[far < ws + BESIDE]) > 0 else 2
        by = (np.abs(gap) < BESIDE) & (along < 1.5)
        rs = [r & ~side if b else r for r, b in zip(d['rs'], by)]
        rails = sum(a != b for a, b in zip(rs, d['rs']))
        d['rs'] = rs
        pull = np.where(by & (gap > -1.0), np.clip(STRIP - gap, 0, 2), 0) if d.get('wall') else np.zeros(len(P))
        if pull.max() > 0.05:
            pull = np.maximum(gaussian_filter1d(pull, 2, mode='nearest'), np.where(gap > -1.0, pull, 0))
            s = 1 if side == 1 else -1
            for k, e in enumerate(pull):
                if e < 0.02:
                    continue
                q, w = d['pts'][k], ws[k]
                inner, mid, outer = (2, 3, 4) if side == 1 else (4, 3, 2)
                y = {inner: q[mid] + (q[inner] - q[mid]) * (w - e) / w, mid: q[mid] + (q[outer] - q[mid]) * (e / 2) / w, outer: q[outer]}
                d['pts'][k] = [round(q[0] - s * n[k, 0] * e / 2, 2), round(q[1] - s * n[k, 1] * e / 2, 2)] + [round(y[c], 2) for c in (2, 3, 4)]
                d['ws'][k] = round(w - e / 2, 2)
            d['hw'] = max(d['ws'])
        d['tr'] = 1
        print(f"deck {i} at {x:.0f}, {z:.0f}: {rails} of {len(P)} points without their inner parapet; its edge moved by {pull.max():.2f} m at most")
    json.dump(v, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)


if __name__ == '__main__':
    main()
