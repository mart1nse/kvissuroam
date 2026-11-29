#!/usr/bin/env python3
"""The Land Board's WMS stamps its name ('Maa- ja Ruumiamet', in Tallinn also 'Tallinna Strateegiakeskus') at fixed
pixel spots of every picture it returns (29 Nov 2026). Martin wants no text on the ground, so:
- the ground photo tiles have the stamps patched out (tools/bake/unstamp.py);
- lines.py read the light grey letters in its 64 m squares as bits of white paint: a run of bars lying wholly inside
  a stamp's box is dropped (a real line crossing a box goes on beyond it and stays).

Usage: python3 tools/tln/stamps.py      -> cleans public/data/tln/lines.json in place
"""
import json, os
from collections import defaultdict

TILE = 64.0          # m, lines.py's square (0.1 m a pixel, 640 x 640)
# the stamps' boxes in such a square, metres from its north-west corner (x east, z south), with a margin
BOXES = [(4.8, 15.7, 9.6, 10.6), (44.8, 55.4, 9.6, 10.6), (44.8, 55.4, 49.6, 50.6), (4.8, 15.7, 62.2, 63.5)]
PAD = 0.4


def in_stamp(x, z):
    mx, mz = x % TILE, z % TILE
    return any(x0 - PAD < mx < x1 + PAD and z0 - PAD < mz < z1 + PAD for x0, x1, z0, z1 in BOXES)


def drop_stamps(flat):
    """flat bars [x1, z1, x2, z2, w, ...] -> the same without runs that lie wholly in a stamp's box"""
    P = [flat[k:k + 5] for k in range(0, len(flat), 5)]
    par = list(range(len(P)))

    def root(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    ends = defaultdict(list)
    for k, p in enumerate(P):
        ends[(round(p[0], 1), round(p[1], 1))].append(k)
        ends[(round(p[2], 1), round(p[3], 1))].append(k)
    for ks in ends.values():
        for k in ks[1:]: par[root(k)] = root(ks[0])
    runs = defaultdict(list)
    for k in range(len(P)): runs[root(k)].append(k)
    keep = []
    for ks in runs.values():
        if not all(in_stamp(P[k][0], P[k][1]) and in_stamp(P[k][2], P[k][3]) for k in ks): keep += ks
    return [v for k in sorted(keep) for v in P[k]]


if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data', 'tln', 'lines.json')
    L = json.load(open(path))
    n0 = sum(len(v) for v in L['sectors'].values()) // 5
    L['sectors'] = {k: drop_stamps(v) for k, v in L['sectors'].items()}
    L['sectors'] = {k: v for k, v in L['sectors'].items() if v}
    json.dump(L, open(path, 'w'), separators=(',', ':'))
    print('bars', n0, '->', sum(len(v) for v in L['sectors'].values()) // 5)
