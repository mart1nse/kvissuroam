"""The ground under Tallinn's trams where the city's own is not what they run on: written into the map squares' heights, at once.

    python3 -I tools/tln/railground.py [look]        (after a new bake of the squares, before rails.py; run again it changes nothing. look: only says what)

The ground's points are 2 m apart, so a trench between two walls came out as wide as one track, the bank beside a bridge had a hole in it, and by the airport
the laser flew over a building site: the pit was dug, and the dam the trams run over it was not yet cut. Each WAY is a line of (x, z, height) along the
middle of what runs there: within HALF m of it the ground is at its height, farther off no higher and no lower than the slopes beside it let it be.
"""
import os
import sys

import numpy as np

LOOK = 'look' in sys.argv
sys.argv = ['bridge_ends.py', 'city=tln', 'look']
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bake'))
import bridge_ends as B  # noqa: E402

# (name, half its width, how steep the ground may rise beside it and fall, the line)
WAYS = [
    # the trench out of the tunnel under Suur-Soojamae and the railway, wall to wall (its deep half's own heights, tools/tln/README.md)
    ('trench', 3.3, 3.5, 9, [(-2612.9, 4578, 39.2), (-2612.9, 4588, 39.7), (-2612.9, 4600, 40.4), (-2612.9, 4612, 41.1), (-2612.9, 4624, 41.8), (-2612.9, 4636, 42.45),
                             (-2612.9, 4648, 42.95), (-2612.9, 4660, 43.35), (-2612.9, 4678, 43.75)]),
    # and down to its other mouth: 1 in 20 from the street's height into the pit
    ('to the tunnel', 4.2, 1.2, 1.0, [(-2697.0, 4310, 44.6), (-2684.0, 4341, 43.0), (-2681.5, 4366, 41.7), (-2676.5, 4381, 40.9), (-2665.5, 4391, 40.1), (-2643.8, 4405.5, 38.8),
                                      (-2626.5, 4417.5, 37.7), (-2618.5, 4427, 37.3), (-2615.8, 4437, 37.1), (-2615.0, 4445, 37.1)]),
    # the bank before the bridge on Kopli tanav, on its north side
    ('Kopli', 2.8, 9, 3.0, [(-9764.0, 595.8, 16.45), (-9775.4, 586.9, 16.8), (-9787.0, 577.9, 17.25)]),
    # the two tracks to Tondi's end, up behind their wall where the street goes down under the railway
    ('Tondi', 3.7, 9, 9, [(-6278.4, 5756.5, 21.35), (-6281.2, 5764, 21.35), (-6285.6, 5774.5, 21.35), (-6289.6, 5784, 21.35), (-6294.2, 5795, 21.35), (-6300.0, 5809.5, 21.4)]),
]


def main():
    for name, half, rise, fall, line in WAYS:
        L = np.array(line, float)
        x0, z0 = np.floor((L[:, :2].min(0) - 16) / 2) * 2
        x1, z1 = L[:, :2].max(0) + 16
        X, Z = np.meshgrid(np.arange(x0, x1, 2), np.arange(z0, z1, 2))
        p, best, y = np.c_[X.ravel(), Z.ravel()], np.full(X.size, 1e9), np.zeros(X.size)
        for a, b in zip(L, L[1:]):
            d = b[:2] - a[:2]
            f = ((p - a[:2]) @ d) / (d @ d)
            g = np.clip(f, 0, 1)
            r = np.hypot(*(p - a[:2] - g[:, None] * d).T)
            r[(f < 0) & (a is L[0]) | (f > 1) & (b is L[-1])] = 1e9
            m = r < best
            best[m], y[m] = r[m], (a[2] + g * (b[2] - a[2]))[m]
        if name == 'trench':                             # (its walls stand upright)
            best[(best > half) & (best < 1e8)] = 1e9
        ok = best < half + 12
        e = np.maximum(best - half, 0)
        n = B.N - 1
        most, count = 0.0, 0
        for sx, sz in sorted({(int(np.floor((x - B.G0 + o) / B.S)), int(np.floor((z - B.G0 + q) / B.S))) for x, z in p[ok] for o in (0, -0.1) for q in (0, -0.1)}):
            s = B.square((sx, sz))
            if not s.file:
                continue
            j, i = np.round((p[:, 0] - s.x0) / 2).astype(int), np.round((p[:, 1] - s.z0) / 2).astype(int)
            g = ok & (i >= 0) & (i <= n) & (j >= 0) & (j <= n)
            if not s.moved:
                s.moved, s.H = True, s.H.copy()
            had = s.H[i[g], j[g]]
            new = np.round(np.clip(had, (y - e * fall)[g], (y + e * rise)[g]), 2)
            s.H[i[g], j[g]] = new
            count += int((np.abs(new - had) > 0.004).sum())
            most = max(most, float(np.abs(new - had).max(initial=0)))
        print(f'{name}: {count} points moved, {most:.1f} m at most')
    k = [s for s in B.SQ.values() if s.file and s.moved and (np.abs(s.H - s.was) > 0.004).any()]
    if not LOOK:
        for s in k:
            s.write()
    print(len(k), 'squares', 'would be' if LOOK else '', 'written:', *('%d_%d' % s.k for s in k))


if __name__ == '__main__':
    main()
