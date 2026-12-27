#!/usr/bin/env python3
"""A bank or a wall's foot out of a street's outer lane, at the few places told here (Martin, 27 Dec 2026: "do extensive testing on all latvia").

    python3 tools/bake/lane_banks.py city=<folder of public/data> [look]
    (seconds; after street_bumps.py; look writes nothing)

Where two streets run side by side at two heights the 2 m grid draws the bank between them as a row of teeth, and some reach half way over the lower street's lane (or cut
notches into the upper one's): too much for street_bumps.py, which tells such a place and leaves it. Here each node on the street's own carriageway takes the height of the street's
middle beside it, so the bank stands between the two and is a little steeper. `node tools/street-drive-test.mjs city=...` finds such places, `at=x,z,20` drives one again.
"""
import json
import sys

import numpy as np
import shapely

import bridge_ends as B

PLACES = {                                                  # x, z, metres round it, the street; 'even' where the bank lies over its middle too: straight on from one end of the place to the other
    'riga': [(3955, 3553, 40, 'Dienvidu tilts'), (5242, 2512, 26, 'Krustpils iela'), (5329, 2245, 40, 'Lubānas iela', 'even'), (4448, 2996, 26, 'Slāvu iela')],
}
OUT, LEAN = 1.1, 0.03                                       # m past the carriageway's edge that a wheel by it still feels (the grid is 2 m); how much the lane may go on leaning to its side


def main():
    R = [r for r in json.load(open(f'{B.DIR[0]}/vectors.json'))['roads'] if len(r['pts']) > 1 and r.get('type') not in ('Rada', 'Kergliiklustee')]
    L = [shapely.LineString([p[:2] for p in r['pts']]) for r in R]
    tree, total = shapely.STRtree(L), 0
    for x, z, far, name, *even in PLACES.get(B.CITY, []):
        n = int(far / 2)
        c = np.stack(np.meshgrid(np.arange(-n, n + 1), np.arange(-n, n + 1)), -1).reshape(-1, 2) * 2.0 + [round((x - B.G0) / 2) * 2 + B.G0, round((z - B.G0) / 2) * 2 + B.G0]
        c = c[np.hypot(c[:, 0] - x, c[:, 1] - z) < far]
        near = [i for i in tree.query(shapely.Point(x, z).buffer(far + 12)) if not R[i].get('e')]                # (a street up on a bridge is not the ground's)
        P = shapely.points(c)
        d = np.array([shapely.distance(L[i], P) for i in near])
        edge = d - np.array([R[i]['w'] / 2 for i in near])[:, None]
        k = edge.argmin(0)                                  # whose carriageway a node lies on, or lies nearest to
        was = B.heights(*c.T)
        want = was.copy()
        for j, i in enumerate(near):
            g = (k == j) & (edge[j] < OUT)
            if R[i].get('name') != name or not g.any():
                continue
            s = shapely.line_locate_point(L[i], P[g])
            on = lambda s: B.heights(*shapely.get_coordinates(shapely.line_interpolate_point(L[i], np.clip(s, 0, L[i].length))).T)
            y = np.interp(s, [s.min(), s.max()], on(np.array([s.min(), s.max()]))) if even else np.mean([on(s + o) for o in (-1.5, 0, 1.5)], axis=0)
            want[g] = y + np.clip(was[g] - y, -LEAN * d[j][g], LEAN * d[j][g])
        go = np.abs(want - was) > 0.02
        total += go.sum()
        print(f'{name} ({x},{z}): {go.sum()} nodes, {np.abs(want - was).max():.2f} m at most')
        for (a, b), h in zip(c[go], want[go]):
            for q in (B.square((int((a - B.G0 - e) // B.S), int((b - B.G0 - f) // B.S))) for e in (0, 1) for f in (0, 1)):       # (a node on an edge is in both squares)
                i, j = round((b - q.z0) / 2), round((a - q.x0) / 2)
                if q.file and 0 <= i < B.N and 0 <= j < B.N:
                    if not q.moved:
                        q.moved, q.H = True, q.H.copy()
                    q.H[i, j] = round(float(h), 2)
    if 'look' in sys.argv:
        return
    for q in B.SQ.values():
        if q.file and q.moved:
            q.write()
            print('written', q.k)


if __name__ == '__main__':
    main()
