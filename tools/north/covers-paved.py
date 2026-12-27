#!/usr/bin/env python3
"""The iron covers and drains that steam (tools/riga/covers.py wrote them) kept to the paved streets of the towns (Martin, 27 Dec 2026: "reduce the amount of the
steaming manholes outside of the city and parks. mainly let them be on paved parts. noting needed to be removed from city center etc beautiful streets, but gravel,
parks etc you can remove them. all cities").

  python3 tools/north/covers-paved.py [city ...] [check]      last, after covers.py and covers-clear.py (all cities without a name); needs numpy and pillow;
                                                              a minute or two; a second run changes nothing; `check` writes nothing

One goes where
  - the ground is no pavement: grass, gravel, earth or water in the map's own metres (a square's surfaces as the game has them, the base map's `cover` in them);
  - it lies on a path or a yard among lawns: over 5 m from a paved street's edge, with under half of what lies within 12 m paved or built;
  - the town thins out: where houses stand on less than a tenth of the ground within 100 m fewer and fewer stay, by each one's own place, a few on an open road
    (a quay or a square of the town's middle has the houses 150 m off counted too).
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data')
S, G0, M = 640, -800, 260                       # (a square; the map's corner; how far over its edges the neighbours are looked at, m)
PAVED = 1
CITIES = ['.', 'tln', 'prn', 'rpl', 'hel', 'hml', 'riga']
TOWN, OPEN, FEW = 0.10, 0.02, 0.04              # (the share built on from which all stay, under which only FEW of them do)
CORE = 0.20                                     # (so much of it within 150 m: a quay, a square or a wide street of the town's middle, where all stay)
STREETS = {'Tänav', 'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste'}


def unpacked(path):
    b = open(path, 'rb').read()
    return gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b


def square(city, sx, sz):
    """A square's metres: is it paved, does a house stand there."""
    path = os.path.join(DATA, city, 'sec', f'{sx}_{sz}.kvs')
    if not os.path.exists(path): return np.zeros((S, S), bool), np.zeros((S, S), bool)
    b = unpacked(path)
    hn = S // 2 + 1
    nv = struct.unpack('<8I', b[:32])[4]
    top = 32 + hn * hn * 2
    o = top + S * S + (S * 2 + 1) ** 2
    ground = np.frombuffer(b, 'u1', S * S, top).copy()
    more = os.path.join(DATA, city, 'cover', f'{sx}_{sz}.bin')          # (src/world/tln/coverfile.js, mendSurfaces)
    if os.path.exists(more):
        c = unpacked(more)
        at = 0
        for skip, long, kind in struct.iter_unpack('<HBB', c[4:4 + 4 * struct.unpack('<I', c[:4])[0]]):
            at += skip
            ground[at:at + long] = kind
            at += long
    P = np.frombuffer(b, '<i2', nv * 3, o).reshape(-1, 3, 3) * 0.05
    kind = np.frombuffer(b, 'u1', nv, o + nv * 12)[::3]              # (its low three bits: 1 a roof)
    im = Image.new('L', (S, S))
    d = ImageDraw.Draw(im)
    for t in P[kind & 7 == 1]: d.polygon([(p[0], p[2]) for p in t], fill=1)
    return ground.reshape(S, S) == PAVED, np.asarray(im) > 0


def sums(a): return np.pad(np.cumsum(np.cumsum(a, 0, dtype=np.int64), 1), ((1, 0), (1, 0)))


def share(t, x, z, r):
    """How much of the 2 r wide square round each point is so."""
    n = t.shape[0] - 1
    a, b, c, d = (np.clip(np.round(v).astype(int), 0, n) for v in (x - r, x + r, z - r, z + r))
    return (t[d, b] - t[c, b] - t[d, a] + t[c, a]) / np.maximum(1, (b - a) * (d - c))


def chance(x, z):
    """Each place's own number, the same in every run."""
    h = np.sin(x * 12.9898 + z * 78.233) * 43758.5453
    return h - np.floor(h)


def one(city, write):
    folder = os.path.join(DATA, city, 'covers')
    held = {}

    def ask(sx, sz):
        if (sx, sz) not in held: held[sx, sz] = square(city, sx, sz)
        return held[sx, sz]

    streets = {}
    for r in json.load(open(os.path.join(DATA, city, 'vectors.json')))['roads']:
        if r['type'] not in STREETS or r.get('s') in (2, 3, 4): continue          # (2 gravel, 3 and 4 earth)
        p = r['pts']
        x, z = [q[0] for q in p], [q[1] for q in p]
        for i in range(int((min(x) - 20 - G0) // S), int((max(x) + 20 - G0) // S) + 1):
            for j in range(int((min(z) - 20 - G0) // S), int((max(z) + 20 - G0) // S) + 1): streets.setdefault((i, j), []).append(r)
    had, why = 0, np.zeros(3, int)
    names = sorted(tuple(map(int, f[:-4].split('_'))) for f in os.listdir(folder))
    for sx, sz in names:
        for k in [k for k in held if k[0] < sx - 1]: del held[k]
        path = os.path.join(folder, f'{sx}_{sz}.bin')
        b = open(path, 'rb').read()
        v = np.frombuffer(b, '<u2')
        at = v[1:].reshape(-1, 2)
        if not len(at): continue
        x, z = at[:, 0] * 0.01 + M, at[:, 1] * 0.01 + M
        big = [np.zeros((S + 2 * M,) * 2, bool) for _ in range(2)]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                to = tuple(slice(0, M) if k < 0 else slice(M, M + S) if k == 0 else slice(M + S, S + 2 * M) for k in (j, i))
                of = tuple(slice(S - M, S) if k < 0 else slice(0, S) if k == 0 else slice(0, M) for k in (j, i))
                for a, q in zip(big, ask(sx + i, sz + j)): a[to] = q[of]
        paved, built = big
        im = Image.new('L', (S + 2 * M,) * 2)
        d = ImageDraw.Draw(im)
        for r in streets.get((sx, sz), ()):
            w = round(r['w'] + 10)
            q = [(p[0] - G0 - sx * S + M, p[1] - G0 - sz * S + M) for p in r['pts']]
            d.line(q, fill=1, width=w)
            for a, c in q: d.ellipse((a - w / 2, c - w / 2, a + w / 2, c + w / 2), fill=1)
        c, e = x.astype(int), z.astype(int)
        # (a photograph's guess is some half a metre off: a drain at the very edge of a street stays, the game puts it on the paving)
        on = paved[e, c] | (share(sums(paved), x, z, 1.5) >= 0.5)
        beside = (np.asarray(im)[e, c] > 0) | (share(sums(paved | built), x, z, 12) >= 0.5)
        sb = sums(built)
        town = np.clip((share(sb, x, z, 100) - OPEN) / (TOWN - OPEN), 0, 1)
        for i in range(8):
            a = i * np.pi / 4
            town[share(sb, x + 150 * np.cos(a), z + 150 * np.sin(a), 100) >= CORE] = 1
        stays = chance(at[:, 0], at[:, 1]) < FEW + (1 - FEW) * town
        keep = on & beside & stays
        had += len(at)
        why += [(~on).sum(), (on & ~beside).sum(), (on & beside & ~stays).sum()]
        if write and not keep.all():
            n = int(v[0])
            open(path, 'wb').write(np.concatenate([[keep[:n].sum()], at[keep].ravel()]).astype('<u2').tobytes())
    print(f'{city}: {had} covers and drains, {why[0]} on no pavement, {why[1]} among lawns, {why[2]} outside the town taken off, {had - why.sum()} stay', flush=True)


for city in [a for a in sys.argv[1:] if a != 'check'] or CITIES: one(city, 'check' not in sys.argv)
