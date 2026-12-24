#!/usr/bin/env python3
"""Where the generic vehicles of tools/tapa/blender/army.py stand on the big paved yards south of Tapa: public/data/tapa/yards.json.

  python3 tools/tapa/yards.py

(Martin, 23 Dec 2026: "adding some blendered vehicles etc") The places are this rule's own and nobody's else: a row along the edge of each
wide paved area of the map's surface, turned into the yard, what stands there drawn by lot. Nothing is read off an air photo or any other
source, no place is marked as anything. Read by src/world/tapa/yards.js.
"""
import glob, gzip, json, os, random, struct

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

CITY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data'); GRID0, S = -800, 640
BOX = 14100, 4300, 16360, 6260                                                       # (the yards round the old airfield)
STRIPS = [((14140, 6400), (16300, 5120), 62), ((14390, 5830), (16100, 4800), 34), ((14390, 5830), (14600, 6120), 34), ((16050, 4550), (16290, 5130), 40)]          # (kept free to drive on: the runway and the ways to it)
SIZE = dict(truck=(2.5, 7.7), flat=(2.5, 7.7), offroader=(2.0, 4.3), carrier=(2.8, 7.5), tracked=(3.0, 6.4), trailer=(2.0, 4.1), container=(2.45, 6.1), crates=(2.8, 1.0))
KINDS = list(SIZE); SETS = [('truck', 'truck', 'flat'), ('offroader', 'offroader', 'trailer'), ('carrier', 'tracked', 'carrier'), ('container', 'container', 'crates'), ('truck', 'offroader', 'trailer')]


def paved():
    """Where the map has tarmac and no house, a metre a cell."""
    x0, z0, x1, z1 = BOX; G = np.zeros((z1 - z0, x1 - x0), bool); houses = Image.new('L', (x1 - x0, z1 - z0)); d = ImageDraw.Draw(houses)
    for f in glob.glob(f'{CITY}/tln/sec/*.kvs'):
        sx, sz = map(int, os.path.basename(f)[:-4].split('_')); ox, oz = GRID0 + sx * S, GRID0 + sz * S
        if ox >= x1 or ox + S <= x0 or oz >= z1 or oz + S <= z0: continue
        b = gzip.open(f).read(); h, s, m = (321, 640, 1281) if len(b) > 32 + 321 * 321 * 2 + 640 * 640 + 1281 * 1281 else (161, 320, 641); nv = struct.unpack('<8I', b[:32])[4]
        q = np.frombuffer(b, np.uint8, s * s, 32 + h * h * 2).reshape(s, s).repeat(S // s, 0).repeat(S // s, 1); a, c, e, g = max(ox, x0), max(oz, z0), min(ox + S, x1), min(oz + S, z1)
        G[c - z0:g - z0, a - x0:e - x0] = q[c - oz:g - oz, a - ox:e - ox] == 1
        P = np.frombuffer(b, '<i2', nv * 3, 32 + h * h * 2 + s * s + m * m).reshape(-1, 3, 3)
        for t in P: d.polygon([(ox + u * .05 - x0, oz + v * .05 - z0) for u, _, v in t], fill=1, outline=1)
    return G & (np.asarray(houses) == 0)


def main():
    G = paved(); x0, z0 = BOX[:2]; X, Z = np.meshgrid(np.arange(G.shape[1]) + x0 + .5, np.arange(G.shape[0]) + z0 + .5); D, near = distance_transform_edt(np.pad(G, 1), return_indices=True); D, near = D[1:-1, 1:-1], near[:, 1:-1, 1:-1] - 1
    free = np.ones(G.shape, bool)
    for (ax, az), (bx, bz), r in STRIPS: ux, uz = bx - ax, bz - az; t = np.clip(((X - ax) * ux + (Z - az) * uz) / (ux * ux + uz * uz), 0, 1); free &= np.hypot(X - ax - ux * t, Z - az - uz * t) > r
    E = np.where(free, D, 0); lot = random.Random(7); out, rows = [], []
    while len(rows) < 16:
        j, i = np.unravel_index(np.argmax(E), E.shape)
        if E[j, i] < 13: break
        x, z = X[j, i], Z[j, i]; E[np.hypot(X - x, Z - z) < 95] = 0; ej, ei = near[:, j, i]; n = np.array([x - (ei + x0 + .5), z - (ej + z0 + .5)]); far = np.linalg.norm(n); n /= far; u = np.array([-n[1], n[0]]); edge = np.array([ei + x0 + .5, ej + z0 + .5])
        kinds = SETS[len(rows) % len(SETS)]; row, at = [], -10.0 - lot.random() * 4
        for _ in range(lot.randint(4, 7)):
            k = lot.choice(kinds); w, l = SIZE[k]; c = edge + n * (l / 2 + 2.2 + lot.random() * 0.5) + u * (at + w / 2); at += w + 1.5 + lot.random() * 1.2 + (4 if lot.random() < 0.2 else 0)
            foot = [c + u * a * (w / 2 + .4) + n * b * (l / 2 + .4) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            if all(0 <= int(q[1] - z0) < G.shape[0] and 0 <= int(q[0] - x0) < G.shape[1] and G[int(q[1] - z0), int(q[0] - x0)] and free[int(q[1] - z0), int(q[0] - x0)] for q in foot):
                row.append([KINDS.index(k), round(c[0] * 10), round(c[1] * 10), round((np.arctan2(n[0], n[1]) + lot.uniform(-.03, .03)) * 1000), lot.randrange(4)])
        if len(row) > 2: rows.append(row); print(f'{x:.0f}, {z:.0f}: {len(row)} of', '/'.join(sorted(set(kinds))), f'{far:.0f} m to the edge')
    out = dict(kinds=KINDS, size=[SIZE[k] for k in KINDS], at=[v for r in rows for v in r]); json.dump(out, open(f'{CITY}/tapa/yards.json', 'w'), separators=(',', ':')); print(len(rows), 'rows,', len(out['at']), 'things')


if __name__ == '__main__': main()
