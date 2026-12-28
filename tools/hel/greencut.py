"""Cuts the hedges, fences, shrubs and beds that green.py has written along a landmark's `clear` (src/world/hel/plan.json), for a landmark whose clearing came after them
(green.py itself leaves them out when it is run again).    python3 -I tools/hel/greencut.py allas"""
import gzip
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); S, G0, HEAD = 640, -800, 8 + 160 * 160


def inside(P, x, z):
    on = False
    for (ax, az), (bx, bz) in zip(P, P[1:] + P[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax: on = not on
    return on


def cut(line, clear):
    """The pieces of a line of points that lie outside every clearing."""
    out, now = [], [line[0]] if not clear(*line[0]) else []
    for a, b in zip(line, line[1:]):
        n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / 0.25)); last = a
        for i in range(1, n + 1):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            if clear(*p):
                if now and now[-1] != last: now.append(last)
                if len(now) > 1: out.append(now)
                now = []
            elif not now: now = [p]
            last = p
        if now and now[-1] != b and not clear(*b): now.append(b)
    if len(now) > 1: out.append(now)
    return out


def main(name):
    polys = [[(q[i], q[i + 1]) for i in range(0, len(q), 2)] for q in json.load(open(os.path.join(ROOT, 'src', 'world', 'hel', 'plan.json')))[name]['clear']]
    clear = lambda x, z: any(inside(P, x, z) for P in polys)
    for sx, sz in sorted({(int((x - G0) // S), int((z - G0) // S)) for P in polys for x, z in P}):
        f = os.path.join(ROOT, 'public', 'data', 'hel', 'green', f'{sx}_{sz}.bin')
        if not os.path.exists(f): continue
        b = gzip.decompress(open(f, 'rb').read()); nl, nb, nf, kind = struct.unpack_from('<4H', b); o = HEAD; X, Z = G0 + S * sx, G0 + S * sz; L, B, D = [], [], []
        assert kind == 0
        at = lambda n: [(X + u / 100, Z + v / 100) for u, v in struct.iter_unpack('<2H', b[o:o + 4 * n])]; pack = lambda P: b''.join(struct.pack('<2H', round((x - X) * 100), round((z - Z) * 100)) for x, z in P)
        for _ in range(nl):
            k, v, n, h = b[o:o + 4]; o += 4; P = at(n); o += 4 * n
            for q in (cut(P, clear) if any(clear(*p) for p in P) or cut(P, clear) != [P] else [P]): L.append(struct.pack('<4B', k, v, len(q), h) + pack(q))
        for _ in range(nb):
            x, z = struct.unpack_from('<2H', b, o)
            if not clear(X + x / 100, Z + z / 100): B.append(b[o:o + 6])
            o += 6
        for _ in range(nf):
            n = b[o]; o += 2; P = at(n)
            if not any(clear(*p) for p in P): D.append(b[o - 2:o + 4 * n])
            o += 4 * n
        assert o == len(b)
        t = struct.pack('<4H', len(L), len(B), len(D), 0) + b[8:HEAD] + b''.join(L + B + D)
        if t != b: open(f, 'wb').write(gzip.compress(t, 9, mtime=0)); print(f'{sx}_{sz}: {nl} lines to {len(L)}, {nb} bushes to {len(B)}, {nf} beds to {len(D)}')


main(sys.argv[1])
