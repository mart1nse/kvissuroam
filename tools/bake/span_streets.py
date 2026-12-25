#!/usr/bin/env python3
"""A street that runs over a bridge says so all the way over (e: 1).

    python3 tools/bake/span_streets.py city=<folder of public/data> [look]                (first of all in tools/bake/bridges.sh; a second run finds nothing)

The map cuts a street at every crossing, a bridge's middle too, and the piece there often lost its word that it lies on the bridge: its lines and its
tarmac were painted on the street underneath, none on the bridge, and the tools after this one took it for a street that goes under (Laagna tee, the ring roads).
A piece that joins two pieces on a bridge at its two ends and never leaves the bridge is on it too.
"""
import glob
import json
import sys

import numpy as np
import shapely

import bridge_ends as B


def main():
    B.LIDS[:] = []
    files = [f'{B.DIR[0]}/vectors.json'] + sorted(glob.glob(f'{B.DIR[0]}/sv/*.json'))
    text = {f: open(f).read() for f in files}
    V = {f: json.loads(t) for f, t in text.items()}
    R = [(f, r) for f, v in V.items() for r in v.get('roads') or [] if len(r['pts']) > 1]
    L = np.array([shapely.LineString([p[:2] for p in r['pts']]) for _, r in R], object)
    roofs = shapely.union_all([B.Deck(d).shape for d in V[files[0]]['decks'] if d['k'] == 1]).buffer(6.0)          # (a ribbon may be drawn too narrow there: span_width.py)
    keep = shapely.union_all(B.KEEP.get(B.CITY, lambda: [])())
    shapely.prepare(roofs)
    lost = set(np.nonzero(shapely.contains(roofs, L) & ~shapely.intersects(keep, L))[0].tolist())
    lost = {i for i in lost if not R[i][1].get('e') and R[i][1]['type'] != 'Raudtee'}
    tips = shapely.STRtree([shapely.Point(l.coords[f]) for l in L for f in (0, -1)])

    def reaches(i, f):
        """From an end of a piece straight on over the bridge: does it come to a piece that is known to lie on it?"""
        seen = {i}
        while True:
            c = np.asarray(L[i].coords)[::1 if f else -1]
            best = None
            for m in tips.query(shapely.Point(c[-1]), 'dwithin', 0.6):
                j = int(m) // 2
                if j not in seen:
                    q = np.asarray(L[j].coords)[::-1 if m % 2 else 1]
                    a = (q[1] - q[0]) @ (c[-1] - c[-2]) / max(np.hypot(*(q[1] - q[0])) * np.hypot(*(c[-1] - c[-2])), 1e-9)
                    if a > 0.7 and (best is None or (a, R[j][1].get('e') == 1) > best[:2]):
                        best = a, R[j][1].get('e') == 1, j, 1 - int(m) % 2
            if best is None or not best[1] and best[2] not in lost:
                return False
            if best[1]:
                return True
            i, f = best[2:]
            seen.add(i)

    on = [i for i in sorted(lost) if reaches(i, 0) and reaches(i, 1)]
    for i in on:
        f, r = R[i]
        r['e'] = 1
        p = L[i].interpolate(0.5, normalized=True)
        print(f'   {r.get("name") or r["type"]} at ({p.x:.0f},{p.y:.0f}), {L[i].length:.0f} m of it')
    print(f'{B.CITY or "tartu"}: {len(on)} pieces of street now say that they lie on their bridge')
    if 'look' not in sys.argv:
        for f in {R[i][0] for i in on}:
            json.dump(V[f], open(f, 'w'), ensure_ascii='\\u' in text[f], separators=(',', ':'))


main()
