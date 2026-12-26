#!/usr/bin/env python3
"""Which of a city's streets of stone have trams in them: python3 tools/hel/tramstreets.py (a second a city) -> src/world/tramstreets.json

A street with rails is flat across (the rails lie on its own ground), so none of them gets a crown (src/world/settkinds.js). From the city's own
pave/*.bin (the outlines of its stone, tools/hel/pave.py, tools/riga/pave.py), vectors.json and rails.json: run it again after any of those."""
import glob, json, math, os, struct

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SIZE, G0 = 640, -800


def stone(folder):
    polys = {}
    for f in glob.glob(folder + 'pave/*.bin'):
        b, o, rings = open(f, 'rb').read(), 4, []
        for _ in range(struct.unpack_from('<H', b, 0)[0]):
            m = struct.unpack_from('<H', b, o)[0]
            q = struct.unpack_from(f'<{m * 2}h', b, o + 2)
            rings.append(([v * 0.02 for v in q[::2]], [v * 0.02 for v in q[1::2]]))
            o += 2 + m * 4
        polys[tuple(map(int, os.path.basename(f)[:-4].split('_')))] = rings

    def on(x, z):
        k = (int((x - G0) // SIZE), int((z - G0) // SIZE))
        x, z, c = x - G0 - k[0] * SIZE, z - G0 - k[1] * SIZE, False
        for X, Z in polys.get(k, ()):
            j = len(X) - 1
            for i in range(len(X)):
                if (Z[i] > z) != (Z[j] > z) and x < (X[j] - X[i]) * (z - Z[i]) / (Z[j] - Z[i]) + X[i]:
                    c = not c
                j = i
        return c
    return on


def steps(pts, d):
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        n = max(1, int(math.dist((ax, az), (bx, bz)) / d))
        for i in range(n):
            yield ax + (bx - ax) * (i + .5) / n, az + (bz - az) * (i + .5) / n


out = {}
for city in ('hel', 'riga'):
    folder = f'{ROOT}/public/data/{city}/'
    rails = set()
    for t in json.load(open(folder + 'rails.json'))['t']:
        if (t[0] & 15) < 4:
            continue                                  # (the railway's)
        x = z = 0
        line = []
        for i in range(1, len(t), 2):
            x += t[i]; z += t[i + 1]; line.append((x / 10, z / 10))
        rails |= {(int(a // 4), int(b // 4)) for a, b in steps(line, 2)}
    on, names = stone(folder), {}
    for r in json.load(open(folder + 'vectors.json'))['roads']:
        if r['w'] < 3 or not r.get('name'):
            continue
        for x, z in steps(r['pts'], 8):
            i, j = int(x // 4), int(z // 4)
            if any((i + a, j + b) in rails for a in (-1, 0, 1) for b in (-1, 0, 1)) and on(x, z):
                names[r['name']] = names.get(r['name'], 0) + 1
    # (one that is only crossed by a tram has a step or two)
    out[city] = sorted(n for n, k in names.items() if k > 5)
    print(city, len(out[city]), ', '.join(out[city]))
json.dump(out, open(f'{ROOT}/src/world/tramstreets.json', 'w'), ensure_ascii=False, indent=0)
