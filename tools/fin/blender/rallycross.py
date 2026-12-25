"""What stands beside Ahvenisto's rallycross, made in Blender (Martin, 25 Dec 2026, of three recordings of rallycross there in the 1990s: "I
think the 1995 has some nice glimpses into the track edges and tyres and tapes and posts"): old lorry tyres painted yellow, cream and red
along the gravel's borders, two and three high at its mouths, tall orange posts in a yellow foot at the bends' insides, heaps of dark earth
pushed off the course, a low white tape on stakes over the grass, the white concrete edge of the island after the start, boards that
show the way onto the gravel.

    /path/to/python-with-bpy tools/fin/blender/rallycross.py [--samples 48] [--only heap,whip] [--look out.png]

Made as life.py's things are (its head says how a unit lies and what its corners take) into public/data/hml/bake/rallycross.bin;
src/world/hml/rxside.js sets them down. Kinds of things, nothing traced off the recordings; no people, no names.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from life import shard, tube, main                 # noqa: E402
from build import lathe                           # noqa: E402

YELLOW, ORANGE, HOLE = 0xdcc04a, 0xe0702f, 0x141519


# ------------------------------------------------------------------ tyres, their paint the copy's own colour (white here)
def painted(k, u, v, y, turn=0.0, r=0.5, w=0.28, n=14):
    """A lorry tyre lying: the paint on its side and its tread, worn off the shoulder and the bead."""
    lathe(k, 'wall', u, v, [(r * 0.86, y), (r * 0.97, y + w * 0.14)], n, 0x8d8a86, turn)
    lathe(k, 'wall', u, v, [(r * 0.97, y + w * 0.14), (r, y + w * 0.34), (r, y + w * 0.66), (r * 0.97, y + w * 0.86)], n, 0xf4f2ee, turn)
    lathe(k, 'wall', u, v, [(r * 0.97, y + w * 0.86), (r * 0.88, y + w)], n, 0xb8b5b0, turn)
    lathe(k, 'wall', u, v, [(r * 0.88, y + w), (r * 0.62, y + w * 0.95)], n, 0xffffff, turn)
    lathe(k, 'wall', u, v, [(r * 0.62, y + w * 0.95), (r * 0.56, y + w * 0.84), (r * 0.54, y + w * 0.4), (r * 0.6, y + w * 0.1), (0.001, y + w * 0.08)], n, HOLE, turn)


def tyre(k): painted(k, 0, 0, 0)


def tyrefar(k):
    """The same from afar."""
    lathe(k, 'wall', 0, 0, [(0.46, 0), (0.5, 0.1), (0.5, 0.2), (0.44, 0.28)], 9, 0xe8e6e2)
    lathe(k, 'wall', 0, 0, [(0.44, 0.28), (0.3, 0.265)], 9, 0xffffff); lathe(k, 'wall', 0, 0, [(0.3, 0.265), (0.28, 0.1), (0.001, 0.08)], 9, HOLE)


# ------------------------------------------------------------------ what marks the way
def whip(k):
    """A tall orange post in a yellow foot, a white band under its head: where a bend is cut no further."""
    lathe(k, 'wall', 0, 0, [(0.3, 0), (0.3, 0.05), (0.27, 0.07), (0.12, 0.44), (0.09, 0.47)], 12, YELLOW)
    lathe(k, 'wall', 0, 0, [(0.045, 0.46), (0.043, 1.5)], 8, ORANGE); lathe(k, 'wall', 0, 0, [(0.0435, 1.5), (0.043, 1.66)], 8, 0xf0efeb)
    lathe(k, 'wall', 0, 0, [(0.043, 1.66), (0.041, 1.96), (0.02, 1.99), (0.001, 1.995)], 8, ORANGE)


def tapebay(k):
    """3 m of white tape on thin stakes, from u 0 to 3: it hangs, and turns over once on its way."""
    tube(k, [(0, 0, -0.1), (0.01, 0.01, 0.62)], [0.016, 0.013], 5, 0x9b8a72)
    rows, W = 16, 0.05
    line = []
    for i in range(rows + 1):
        f = i / rows; u, y = 3 * f, 0.52 - 0.13 * 4 * f * (1 - f); q = math.pi * max(0.0, min(1.0, (f - 0.3) * 2.6)); c, s = math.cos(q) * W / 2, math.sin(q) * W / 2
        line.append(((u, s, y + c), (u, -s, y - c)))
    for i in range(rows):
        a, b = line[i], line[i + 1]; n = (0, a[0][2] - a[1][2], -(a[0][1] - a[1][1])); l = math.hypot(n[1], n[2]) or 1; n = (0, n[1] / l, n[2] / l)
        for sg in (1, -1): k.poly('slats', [[a[0], a[1], b[1], b[0]] if sg > 0 else [b[0], b[1], a[1], a[0]]], 0xf1efe9 if i % 5 else 0xdad6cd, (0, n[1] * sg, n[2] * sg))


def whiteedge(k):
    """2 m of the island's edge, from u 0 to 2: a low block painted white, its corners knocked off and the paint worn from the top."""
    rnd = random.Random(3)
    for i in range(8):
        a, b = i * 0.25, (i + 1) * 0.25; h = 0.09 + rnd.uniform(-0.008, 0.006); t = rnd.choice((0xeceae4, 0xe4e1d9, 0xf0eee8, 0xd2cdc2))
        for v0, v1, y0, y1, n in ((0.09, 0.075, 0, h, (0, 1, 0.1)), (0.075, -0.075, h, h, (0, 0, 1)), (-0.075, -0.09, h, 0, (0, -1, 0.1))):
            k.poly('wall', [[(a, v0, y0), (b, v0, y0), (b, v1, y1), (a, v1, y1)]], t if n[2] < 1 or i % 3 else 0xb9b2a6, n)
    for u, w in ((0, -1), (2, 1)): k.poly('wall', [[(u, -0.09, 0), (u, 0.09, 0), (u, 0.075, 0.09), (u, -0.075, 0.09)]], 0xd2cdc2, (w, 0, 0))


def wayboard(k):
    """The board at a turn onto the gravel: RX and three chevrons to the copy's left, on two posts."""
    for u in (-0.95, 0.95): k.box('wall', u - 0.035, u + 0.035, -0.06, 0.0, 0, 1.97, 0x8c7a62)
    k.box('wall', -1.25, 1.25, 0.0, 0.03, 1.21, 1.91, 0x2a2b33); k.box('wall', -1.28, 1.28, -0.004, 0.034, 1.91, 1.935, 0xd8d5cd); k.box('wall', -1.28, 1.28, -0.004, 0.034, 1.185, 1.21, 0xd8d5cd)
    f = 0.036; up = (0, 1, 0); UP = 0.35             # (over the weeds of the verge)
    def bar(p, q, w, col):                         # a stroke from p to q on the board's face
        dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
        k.poly('slats', [[(p[0] - nx, f, UP + p[1] - ny), (q[0] - nx, f, UP + q[1] - ny), (q[0] + nx, f, UP + q[1] + ny), (p[0] + nx, f, UP + p[1] + ny)]], col, up)
    for i in range(3):
        u = -0.5 - i * 0.27; col = (0xe88a4c, 0xe0702f, 0xe88a4c)[i]
        k.poly('slats', [[(u, f, UP + 1.44), (u + 0.13, f, UP + 1.44), (u - 0.07, f, UP + 1.21), (u - 0.2, f, UP + 1.21)]], col, up); k.poly('slats', [[(u - 0.2, f, UP + 1.21), (u - 0.07, f, UP + 1.21), (u + 0.13, f, UP + 0.98), (u, f, UP + 0.98)]], col, up)
    W = 0xeceae4
    bar((0.16, 0.98), (0.16, 1.44), 0.1, W); bar((0.12, 1.4), (0.42, 1.4), 0.09, W); bar((0.41, 1.44), (0.41, 1.18), 0.1, W); bar((0.12, 1.21), (0.45, 1.21), 0.09, W); bar((0.26, 1.2), (0.45, 0.98), 0.1, W)
    bar((0.66, 1.44), (1.04, 0.98), 0.11, W); bar((1.04, 1.44), (0.66, 0.98), 0.11, W)


# ------------------------------------------------------------------ earth pushed off the course
def mound(k, seed, ru, rv, h, stones):
    """A heap of dark earth as a loader leaves it: steep, clods down its sides, a skirt run out thin into the grass."""
    from mathutils import Vector, noise
    rnd = random.Random(seed); off = Vector((seed * 3.3, seed * 1.9, 0)); na, nr = 26, 9
    def at(i, j):
        q, f = 2 * math.pi * i / na, j / nr; x, z = math.cos(q), math.sin(q)
        r = f * (1 + 0.16 * noise.noise(Vector((x * 1.3, z * 1.3, 0)) + off))
        y = h * (1 - f ** 1.25) * (1 + 0.1 * noise.noise(Vector((x * 2, z * 2, f * 3)) + off)) + (0.16 * h + 0.03) * noise.noise(Vector((x * f * ru * 2.6, z * f * rv * 2.6, 3)) + off) * min(1, 4 * (1 - f))
        return (ru * r * x, rv * r * z, max(y, 0.0) - (0.06 if j == nr else 0))
    verts, faces, outs = [at(0, 0)] + [at(i, j) for j in range(1, nr + 1) for i in range(na)], [], []
    for j in range(nr):
        for i in range(na):
            c, d = 1 + j * na + i, 1 + j * na + (i + 1) % na
            faces.append((0, c, d) if j == 0 else (c - na, c, d, d - na)); m = [sum(verts[g][e] for g in faces[-1]) / len(faces[-1]) for e in range(3)]
            outs.append((m[0] / ru ** 2, m[1] / rv ** 2, 0.6 / h))
    k.parts['wall'].append(('smooth', (verts, faces, outs), 0x66503f))
    for _ in range(stones):
        q, f = rnd.uniform(0, 6.28), rnd.uniform(0.55, 1.12); shard(k, rnd, math.cos(q) * ru * f, math.sin(q) * rv * f, rnd.uniform(0.04, 0.13), (0x6f5a49, 0x7d6857, 0x8a7a69))


def heap(k): mound(k, 5, 1.55, 1.35, 1.05, 16)
def heaplow(k): mound(k, 12, 2.3, 1.2, 0.5, 14)


UNITS = [tyre, tyrefar, whip, tapebay, whiteedge, wayboard, heap, heaplow]

if __name__ == '__main__': main(UNITS, 'rallycross')
