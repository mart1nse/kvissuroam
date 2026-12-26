"""Lamps on the walls of the buildings beside Finland's tracks (26 Dec 2026, Martin: "warm windows and lanterns", "add also to the racetracks which might
apply"): a workshop's enamel shade on a bent arm, and a round lamp behind a cage. Written to public/data/hel/bake/walllamps.bin, which Hämeenlinna's
circuit asks for as '../hel/bake/walllamps' (src/world/walllamps.js puts them up and says where their light falls).

    <venv python> tools/hel/blender/walllamps.py        # a few seconds

Both hang on a wall at v 0, +v out of it, y 0 where the light is.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tln', 'blender'))
import parts                                                      # noqa: E402
from parts import Kit, dim, write                                 # noqa: E402

parts.OUT = os.path.join(HERE, '..', '..', '..', 'public', 'data', 'hel', 'bake')

IRON, SHADE, INSIDE, BULB = 0x3c4046, 0x4f6a62, 0xf4ead2, 0xffe2a8


def goose():
    k = Kit()
    k.lathe('metal', 0, 0.02, [(0.075, 0.38), (0.075, 0.5)], IRON, 10)                                     # the plate on the wall, a drum
    path = [(0, 0.04, 0.44)] + [(0, 0.1 + 0.2 * (1 - math.cos(a)), 0.44 + 0.2 * math.sin(a)) for a in (0.5, 1.0, 1.57, 2.1, 2.7, 3.1)] + [(0, 0.5, 0.22)]
    k.tube('metal', path, 0.017, IRON, 6)
    k.lathe('paint', 0, 0.5, [(0.24, 0.0), (0.235, 0.02), (0.17, 0.1), (0.085, 0.16), (0.055, 0.2), (0.05, 0.27), (0.02, 0.29)], SHADE, 14)
    k.lathe('paint', 0, 0.5, [(0.24, 0.0), (0.2, 0.045), (0.16, 0.085)], INSIDE, 14, cap=False)             # its pale inside
    # (the bulb: a drop under the shade's rim, lit)
    n, ring = 8, []
    for y, r in ((0.05, 0.035), (0.0, 0.062), (-0.045, 0.05), (-0.07, 0.0)): ring.append([(r * math.cos(i * math.tau / n), 0.5 + r * math.sin(i * math.tau / n), y) for i in range(n)])
    for a, b in zip(ring, ring[1:]):
        for i in range(n):
            j, m = (i + 1) % n, (i + 0.5) * math.tau / n
            k.face('lamp', [a[i], a[j], b[j], b[i]] if b[0][1:] != b[1][1:] else [a[i], a[j], b[i]], BULB, (math.cos(m), math.sin(m), -0.4), lit=True)
    return k.shade(0.5, 24, 0.7)


def cage():
    k = Kit(); n = 12
    k.lathe('metal', 0, 0, [(0.0, 0.0), (0.0, 0.01)], IRON, 4)
    def at(r, i, v): a = i * math.tau / n; return (r * math.cos(a), v, r * math.sin(a))
    for r0, v0, r1, v1, part, col in ((0.15, 0.0, 0.15, 0.05, 'metal', IRON), (0.15, 0.05, 0.12, 0.07, 'metal', IRON), (0.118, 0.06, 0.1, 0.1, 'lamp', BULB), (0.1, 0.1, 0.06, 0.125, 'lamp', BULB), (0.06, 0.125, 0.0, 0.132, 'lamp', BULB)):
        for i in range(n):
            m = (i + 0.5) * math.tau / n
            pts = [at(r0, i, v0), at(r0, i + 1, v0), at(r1, i + 1, v1), at(r1, i, v1)] if r1 else [at(r0, i, v0), at(r0, i + 1, v0), at(0, 0, v1)]
            k.face(part, pts, col, (math.cos(m), 0.05 if v1 == 0.05 else 0.8, math.sin(m)), lit=part == 'lamp')
    for a in (0, math.pi / 2):                                                                              # the cage's two hoops
        k.tube('metal', [(0.14 * math.cos(t) * math.cos(a), 0.06 + 0.1 * math.sin(t), 0.14 * math.cos(t) * math.sin(a)) for t in [i * math.pi / 8 for i in range(9)]], 0.007, dim(IRON, 0.8), 4)
    return k.shade(0.4, 24, 0.6)


if __name__ == '__main__':
    write('walllamps', dict(goose=goose(), cage=cage()))
