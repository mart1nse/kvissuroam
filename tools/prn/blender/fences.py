"""The fences of Pärnu's gardens and yards, made once in Blender with their contact shade baked (Martin, 22 Dec 2026: "house
fronts, real color, texture, 3d depth ... use blender in all steps if possible"): a panel of 2.5 m of each kind and the posts
between them. Where they stand, how high and of which kind is tools/prn/yards.py; src/world/prn/yards.js sets copies of these
along the lines, stretched to the real height. The kit and the bake are Hämeenlinna's (tools/fin/blender).

    /path/to/python-with-bpy tools/prn/blender/fences.py          (pip install bpy==5.3.1, Python 3.13)

A panel's frame: u along the fence from its middle, v out of it towards the street, y up from the ground. PAINT takes the
copy's own colour. A netting or a row of thin bars is one sheet to each side whose colour's first figure says what is drawn
on it (WEAVE in src/world/partkit.js: 1 welded wires, 2 a chain link, 3 bars): wires of 5 mm as shapes would only blink.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'fin', 'blender'))
import bpy                                                                                            # noqa: E402,F401 (brings the others)
from houseparts import PAINT, bake_units                                                              # noqa: E402

OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'prn', 'bake')
W = 1.25
WEAVES = {0x01e3fd: 1, 0x02e3fd: 2, 0x03e3fd: 3}
WELD, LINK, BARS = WEAVES
CONCRETE, STONE, ZINC = 0xa9a49d, 0xb9b0a4, 0xa9adb0


def leaf(k, u0, u1, v0, v1, ring, col):
    """An upright board whose outline (u, y) is `ring` between u0 and u1: its two faces and what shows of its edges."""
    for v, s in ((v1, 1), (v0, -1)):
        k.poly('wall', [[(u, v, y) for u, y in ring]], col, (0, s, 0))
    n = len(ring)
    for i in range(n):
        (a, y), (b, z) = ring[i], ring[(i + 1) % n]
        if y < 0.1 and z < 0.1:
            continue                                                                  # (its foot)
        k.poly('wall', [[(a, v0, y), (b, v0, z), (b, v1, z), (a, v1, y)]], col, ((a + b) / 2 - (u0 + u1) / 2, 0, (y + z) / 2 - 0.5 if y != z or y > 0.6 else 0))


def picket(k):
    """1.2 m: seventeen pointed pickets on two rails."""
    for y in (0.24, 0.84):
        k.box('wall', -W, W, -0.045, -0.01, y, y + 0.075, PAINT)
    p = 2 * W / 17
    for i in range(17):
        u = -W + (i + 0.5) * p
        a, b = u - 0.042, u + 0.042
        leaf(k, a, b, -0.01, 0.012, [(a, 0.06), (b, 0.06), (b, 1.13), (u, 1.2), (a, 1.13)], PAINT)


def boards(k):
    """1.7 m: boards side by side with every other one laid over its neighbours, a cap board on them."""
    p = 2 * W / 18
    for i in range(18):
        u = -W + (i + 0.5) * p
        w, v = (p * 0.5 + 0.012, 0.012) if i % 2 else (p * 0.5, -0.01)
        for s in (1, -1):
            f = v + 0.011 if s > 0 else -v - 0.011
            k.poly('wall', [[(u - w, f, 0.05), (u + w, f, 0.05), (u + w, f, 1.66), (u - w, f, 1.66)]], PAINT, (0, s, 0))
            if i % 2 == (s > 0):
                for e in (-1, 1):
                    k.poly('slats', [[(u + e * w, f, 0.05), (u + e * w, f - s * 0.022, 0.05), (u + e * w, f - s * 0.022, 1.66), (u + e * w, f, 1.66)]], PAINT, (e, 0, 0))
    k.box('wall', -W, W, -0.05, 0.05, 1.655, 1.7, PAINT)
    for y in (0.35, 1.25):
        k.box('wall', -W, W, -0.06, -0.022, y, y + 0.09, PAINT)


def slats(k):
    """1.6 m: twelve level boards with a gap between."""
    p = 1.55 / 12
    for i in range(12):
        k.box('wall', -W, W, -0.012, 0.012, 0.05 + i * p, 0.05 + i * p + p - 0.022, PAINT)
    for u in (-0.42, 0.42):
        k.box('wall', u - 0.03, u + 0.03, -0.04, -0.012, 0.05, 1.58, PAINT)


def sheet_of(k, y0, y1, mark):
    for s in (1, -1):
        k.poly('slats', [[(-W, s * 0.004, y0), (W, s * 0.004, y0), (W, s * 0.004, y1), (-W, s * 0.004, y1)]], mark, (0, s, 0))


def mesh(k):
    """1.5 m of welded netting, its two folds."""
    sheet_of(k, 0.04, 1.5, WELD)
    for y in (0.12, 1.4):
        k.box('slats', -W, W, -0.004, 0.02, y, y + 0.012, PAINT)


def link(k):
    """1.5 m of chain link under a wire."""
    sheet_of(k, 0.03, 1.48, LINK)
    k.box('slats', -W, W, -0.006, 0.006, 1.475, 1.49, PAINT)


def iron(k):
    """1.3 m of iron bars with spear heads over a low plinth."""
    k.box('wall', -W, W, -0.11, 0.11, -0.2, 0.2, CONCRETE)
    k.box('wall', -W, W, -0.13, 0.13, 0.2, 0.25, STONE)
    for y in (0.33, 1.1):
        k.box('wall', -W, W, -0.018, 0.018, y, y + 0.035, PAINT)
    sheet_of(k, 0.25, 1.2, BARS)
    for i in range(20):
        u = -W + (i + 0.5) * 0.125
        for s in (1, -1):
            k.poly('slats', [[(u - 0.022, s * 0.004, 1.2), (u, s * 0.004, 1.17), (u + 0.022, s * 0.004, 1.2), (u, s * 0.004, 1.3)]], PAINT, (0, s, 0))


def sheet(k):
    """1.9 m of profiled steel sheet."""
    n, p = 12, 2 * W / 12
    for s in (1, -1):
        for i in range(n):
            u = -W + i * p
            o = [(u, -0.012), (u + p * 0.42, -0.012), (u + p * 0.52, 0.016), (u + p * 0.9, 0.016), (u + p, -0.012)]
            for (a, v), (b, w) in zip(o, o[1:]):
                k.poly('wall', [[(a, v + s * 0.001, 0.04), (b, w + s * 0.001, 0.04), (b, w + s * 0.001, 1.88), (a, v + s * 0.001, 1.88)]], PAINT, ((v - w) * s, s * (b - a), 0))
    k.box('wall', -W, W, -0.025, 0.03, 1.87, 1.9, PAINT)


def rail(k):
    """0.75 m: a road's guard rail, its folded beam on two posts."""
    o = [(0.0, 0.44), (0.02, 0.45), (0.075, 0.49), (0.075, 0.53), (0.02, 0.575), (0.02, 0.615), (0.075, 0.66), (0.075, 0.70), (0.02, 0.74), (0.0, 0.75)]
    for s in (1, -1):
        for (v, y), (w, z) in zip(o, o[1:]):
            k.poly('wall', [[(-W, v + s * 0.003, y), (W, v + s * 0.003, y), (W, w + s * 0.003, z), (-W, w + s * 0.003, z)]], ZINC, (0, s * (z - y), s * (v - w)))
    for u in (-0.62, 0.62):
        k.box('wall', u - 0.05, u + 0.05, -0.12, -0.03, -0.2, 0.7, 0x8f9396)
        k.box('wall', u - 0.035, u + 0.035, -0.03, 0.02, 0.5, 0.69, 0x8f9396)


def post(k):
    """A square wooden post a metre high (stretched), its head cut to a low point."""
    k.box('wall', -0.05, 0.05, -0.1, 0.0, -0.2, 0.97, PAINT)
    for s in (1, -1):
        k.poly('wall', [[(s * 0.05, -0.1, 0.97), (s * 0.05, 0, 0.97), (0, -0.05, 1.0)]], PAINT, (s, 0, 1.6))
        k.poly('wall', [[(-0.05, -0.05 + s * 0.05, 0.97), (0.05, -0.05 + s * 0.05, 0.97), (0, -0.05, 1.0)]], PAINT, (0, s, 1.6))


def steel(k):
    """A steel post a metre high (stretched), with its cap."""
    k.box('wall', -0.03, 0.03, -0.055, -0.005, -0.2, 0.99, PAINT)
    k.box('slats', -0.034, 0.034, -0.059, -0.001, 0.99, 1.0, 0x2c2d30)


def pillar(k):
    """A plastered pillar a metre high (stretched) under a stone cap: a gate's, an iron fence's ends."""
    k.box('wall', -0.18, 0.18, -0.18, 0.18, -0.2, 0.94, 0xcfc7ba)
    k.box('wall', -0.22, 0.22, -0.22, 0.22, 0.94, 0.975, STONE)
    for s in (1, -1):
        k.poly('wall', [[(s * 0.22, -0.22, 0.975), (s * 0.22, 0.22, 0.975), (0, 0, 1.02)]], STONE, (s, 0, 4))
        k.poly('wall', [[(-0.22, s * 0.22, 0.975), (0.22, s * 0.22, 0.975), (0, 0, 1.02)]], STONE, (0, s, 4))


def palings(k):
    """1.45 m: twenty upright boards side by side, each with a round head, on two rails behind them."""
    for y in (0.3, 1.02):
        k.box('wall', -W, W, -0.052, -0.012, y, y + 0.08, PAINT)
    p = 2 * W / 20
    for i in range(20):
        u, up = -W + (i + 0.5) * p, (0.0, 0.012, -0.008, 0.004, -0.014)[i * 3 % 5]
        a, b = u - p / 2 + 0.007, u + p / 2 - 0.007
        leaf(k, a, b, -0.012, 0.011, [(a, 0.05), (b, 0.05), (b, 1.385 + up), (b - 0.017, 1.425 + up), (u, 1.443 + up), (a + 0.017, 1.425 + up), (a, 1.385 + up)], PAINT)


UNITS = [(f.__name__, f, 0.0, False) for f in (picket, boards, slats, mesh, link, iron, sheet, post, steel, pillar, rail, palings)]

if __name__ == '__main__':
    bake_units(UNITS, 'fences', OUT, size=512)
    at = os.path.join(OUT, 'fences.bin')
    b, o = bytearray(open(at, 'rb').read()), 4
    for _ in UNITS:
        n = struct.unpack_from('<I', b, o)[0]; o += 4
        for i in range(n):
            q = o + i * 20 + 12
            w = WEAVES.get(b[q] << 16 | b[q + 1] << 8 | b[q + 2])
            if w:
                b[q:q + 4] = bytes((w, 0, 0, 0))
        o += n * 20
    open(at, 'wb').write(b)
