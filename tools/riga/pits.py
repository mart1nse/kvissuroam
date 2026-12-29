#!/usr/bin/env python3
"""No pit in Riga's paving where the height scan looked down a stair: python3 tools/riga/pits.py [look] (half a minute; after a new bake of the squares or `pave.py`, last, as tools/bake/street_bumps.py is).

The stairs down to the station's and the squares' underpasses are open in the scan, and the city has no underpass there: the paving went down into a hollow up to 1.7 m deep, whose dark
sides came and went before a car (29 Dec 2026, Martin: "some flickering in riga"). A hollow of at most MOST nodes that lies in the paving is levelled with what is round it. A street's
cutting, a bridge's ends, the laps, the quays, the landmarks and the halls keep their ground, as in street_bumps.py."""
import glob
import os
import struct
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.argv = [sys.argv[0], 'city=riga', *sys.argv[1:]]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../bake'))
import bridge_ends as B                                              # noqa: E402
import street_bumps as SB                                            # noqa: E402

DEEP, EDGES, MOST, PAVED, STEEP = 0.3, (0.06, 0.12, 0.2), 130, 0.55, 0.28      # m a pit is deep; m where it begins (the next where that runs on into its surroundings); nodes; how much of it is paved; m its side falls from one node to the next (a dip a car rolls through is a street's own)
R = 5                                                                # nodes: half of the widest hollow that is one
RIM = 10                                                             # nodes past a square that are looked at with it


def walks(k):
    """A square's pavements (src/world/tln/pavetile.js, readTile)."""
    b = open(f'{B.DIR[0]}/pave/{k[0]}_{k[1]}.bin', 'rb').read()
    n, o, out = struct.unpack_from('<H', b)[0], 4, []
    for _ in range(n):
        o += 2 + struct.unpack_from('<H', b, o)[0] * 4
    n = struct.unpack_from('<H', b, o)[0]
    o += 2
    for _ in range(n):
        tx, tz, nw = struct.unpack_from('<BBH', b, o)
        p, o = o + 14 + 1682, o + 14 + struct.unpack_from('<I', b, o + 10)[0]
        at = (B.G0 + k[0] * B.S + tx * 160, B.G0 + k[1] * B.S + tz * 160)
        for _ in range(nw):
            nr, rings = struct.unpack_from('<H', b, p + 2)[0], []
            p += 4
            for _ in range(nr):
                m = struct.unpack_from('<H', b, p)[0]
                rings.append(np.frombuffer(b, '<i2', m * 2, p + 2).reshape(-1, 2) / 100 + at)
                p += 2 + m * 5 + (m & 1)
            if len(rings[0]) > 2:
                out.append(shapely.Polygon(rings[0], [r for r in rings[1:] if len(r) > 2]).buffer(0))
    return shapely.union_all(out)


def level(H, m):
    """The nodes of a pit as a sheet drawn over it from its rim."""
    out, w = H.copy(), ndimage.binary_dilation(m)
    out[m] = H[w & ~m].mean()
    for _ in range(600):
        s = (np.roll(out, 1, 0) + np.roll(out, -1, 0) + np.roll(out, 1, 1) + np.roll(out, -1, 1)) / 4
        out[m] = s[m]
    return out


def main():
    c = B.City(lids=True)
    held, over, quay, near = SB.fixed(c)
    held = shapely.union_all([held, over, near, *SB.dug()])
    shapely.prepare(held)
    made = SB.made()
    y, x = np.mgrid[-R:R + 1, -R:R + 1]
    disk, moved, told = x * x + y * y <= R * R + 1, {}, []
    for f in sorted(glob.glob(f'{B.DIR[0]}/pave/*_*.bin')):
        k = tuple(int(v) for v in os.path.basename(f)[:-4].split('_'))
        i, j = np.meshgrid(np.arange(-RIM, B.N + RIM), np.arange(-RIM, B.N + RIM))
        i, j = i + k[0] * (B.N - 1), j + k[1] * (B.N - 1)
        X, Z = B.G0 + i * 2.0, B.G0 + j * 2.0
        H = B.heights(X.ravel(), Z.ravel()).reshape(X.shape)
        ok = np.isfinite(H) & (H != 0)
        if not ok.any():
            continue
        H = np.where(ok, H, np.median(H[ok]))
        d = ndimage.grey_closing(H, footprint=disk) - H
        P, done = None, np.zeros(H.shape, bool)
        for edge in EDGES:
            lab, n = ndimage.label((d > edge) & ~done)
            most = ndimage.maximum(d, lab, np.arange(1, n + 1)) if n else []
            for q in np.flatnonzero(np.asarray(most) > DEEP) + 1:
                m = lab == q
                a, b = np.nonzero(m)
                if len(a) > MOST or not ok[m].all() or min(a.min(), b.min()) < 2 or max(a.max(), b.max()) > len(m) - 3:
                    continue
                if not (RIM <= a.mean() < B.N - 1 + RIM and RIM <= b.mean() < B.N - 1 + RIM):       # (the next square's)
                    continue
                fall = max(np.abs(np.diff(H, axis=e))[(m[1:] | m[:-1]) if e == 0 else (m[:, 1:] | m[:, :-1])].max() for e in (0, 1))
                if fall < STEEP:
                    continue
                if P is None:
                    P = walks(k)
                    shapely.prepare(P)
                xy = np.c_[X[m], Z[m]]
                if shapely.contains_xy(P, xy).mean() < PAVED:
                    continue
                done |= m
                spot = f'({xy[:, 0].mean():.0f},{xy[:, 1].mean():.0f}: {most[q - 1]:.2f} m)'
                if shapely.contains_xy(held, xy).any() or np.isin(j[m] * 1000000 + i[m], made).any() or quay and (quay.query(xy)[0] < 6).any():
                    told.append(spot)
                    continue
                for u, v, h, w in zip(i[m], j[m], level(H, m)[m], H[m]):
                    if h - w > 0.01:
                        moved[int(u), int(v)] = h - w
                print('  filled', spot, len(a), 'nodes')
    print(f'{len(moved)} nodes raised; {len(told)} left, on ground that something stands on:', ' '.join(told))
    if 'look' in sys.argv or not moved:
        return
    n, M = B.N - 1, np.array([(u, v, h) for (u, v), h in moved.items()])
    for k in sorted({(int(u) // n - a, int(v) // n - b) for u, v, _ in M for a in (0, 1) for b in (0, 1)}):
        q = B.square(k)
        if not q.file:
            continue
        a, b = M[:, 1].astype(int) - k[1] * n, M[:, 0].astype(int) - k[0] * n
        g = (a >= 0) & (a <= n) & (b >= 0) & (b <= n)
        if g.any():
            q.moved, q.H = True, q.H.copy()
            q.H[a[g], b[g]] = np.round(q.H[a[g], b[g]] + M[g, 2], 2)
            q.write()
            print('  written', k)
    SB.along(np.c_[M[:, :2] * 2 + B.G0, M[:, 2]])


if __name__ == '__main__':
    main()
