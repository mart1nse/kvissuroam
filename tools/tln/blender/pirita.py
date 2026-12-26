"""What stands beside the Pirita-Kose lap, shape by shape (Martin, 27 Dec 2026: "add blendered look to all houses and objects around the
pirita kose kloostrimetsa track now aswell. also everythign hand drawn"): the straw sacks round its trees, the stakes of its tape, a stack of
five tyres as it is seen from near, the padded lamp posts that lean, the bollards of the Pirita bridge. Only what is drawn: where each stands,
what a car meets of it and how it gives are the game's own, as they were (src/world/tln/lapshapes.js hands these out).

    /path/to/python-with-bpy tools/tln/blender/pirita.py        (writes public/data/tln/bake/pirita.bin; some seconds)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                    # noqa: F401 (before mathutils: it brings it)
from mathutils import Vector, noise
from parts import Kit, dim, soft, write
from things import rounded

TAU = 2 * math.pi


def skin(k, part, rows, cols):
    """A skin over rows of points going round ((u, v, y) each, every row as long), its corners' normals from the skin itself."""
    P = [[Vector(p) for p in r] for r in rows]; m = len(P[0]); n = len(P)
    N = [[None] * m for _ in P]
    for i in range(n):
        for j in range(m):
            du = P[i][(j + 1) % m] - P[i][j - 1]; dy = P[min(i + 1, n - 1)][j] - P[max(i - 1, 0)][j]
            N[i][j] = du.cross(dy).normalized()
    for i in range(n - 1):
        for j in range(m):
            q = [(i, j), (i, (j + 1) % m), (i + 1, (j + 1) % m), (i + 1, j)]
            k._smooth(part, [tuple(P[a][b]) for a, b in q], [tuple(N[a][b]) for a, b in q], [cols[a][b] for a, b in q])


def grey(x, warm=1.0): return (x, x * (0.5 + 0.5 * warm), x * warm)


def sacks():
    """Two long sacks of straw one on the other round a trunk, each tied round its middle: slack cloth that sags on what is under it, creases
    running out from the string, a seam up one side. Made 0.8 m wide and 1.9 m high, kept as a unit (radius 1, height 1): the game sets the
    size. Nothing of it comes nearer the stem than 0.93 (treebags.js, INSIDE)."""
    k = Kit(); M, R, T = 14, 0.4, 1.9
    prof = [(0.0, 0.955), (0.055, 0.995), (0.15, 1.02), (0.25, 0.972), (0.345, 1.012), (0.445, 1.0), (0.5, 0.94), (0.558, 1.0), (0.655, 1.022), (0.75, 0.97), (0.845, 1.006), (0.94, 0.985), (0.99, 0.84), (1.0, 0.5)]
    rows, cols = [], []
    for y, r in prof:
        row, col = [], []
        tie = min(abs(y - 0.25), abs(y - 0.75)); seam = abs(y - 0.5); sack = 0 if y < 0.5 else 1
        for j in range(M):
            a = TAU * j / M; d = Vector((math.cos(a), math.sin(a), 0))
            slack = noise.noise(Vector((d.x * 1.3 + sack * 4, d.y * 1.3, y * 5)))          # (how the straw lies in it)
            crease = math.sin(a * 7 + sack * 1.7) * max(0, 1 - abs(tie - 0.1) / 0.09) * (1 if tie > 0.02 else 0)
            q = r + slack * 0.032 * (1 if tie > 0.02 else 0.3) + crease * 0.016
            if 0 < y < 0.96: q = max(q, 0.935)
            up = y * T + (slack * 0.02 if 0.02 < y < 0.97 and tie > 0.02 else 0)
            row.append((d.x * q * R, d.y * q * R, up))
            v = 1.0 + 0.1 * noise.noise(Vector((d.x * 3, d.y * 3, y * 9 + 7))) - 0.09 * max(0, -crease) - (0.07 if j == 3 + sack * 6 else 0)
            c = grey(min(1, v), 0.985)
            if tie < 0.005: c = (0.5, 0.42, 0.3)                                         # the string
            elif seam < 0.005: c = grey(0.62, 0.9)
            elif y > 0.995: c = (0.62, 0.52, 0.34)                                      # (straw at the open top)
            elif y < 0.02: c = grey(0.6, 0.82)                                          # (wet and earthy at the foot)
            elif y < 0.08: c = grey(0.84, 0.93)
            col.append(c)
        rows.append(row); cols.append(col)
    skin(k, 'paint', rows, cols); k.shade(0.5, 48, 0.75, ground=0.0)
    for f in k.f:                                                                        # (as a unit: a normal goes the other way round)
        f.p = [(p[0] / R, p[1] / T, p[2] / R) for p in f.p]
        f.smooth = [tuple(Vector((q[0] * R, q[1] * T, q[2] * R)).normalized()) for q in f.smooth]
    return k


def stake():
    """A stake of split wood, 1.1 m: five uneven sides, its top cut askew and paler, earth at its foot."""
    k = Kit(seed=11); M = 5; rows, cols = [], []
    for y, r in ((-0.06, 0.024), (0.05, 0.026), (0.55, 0.0245), (1.075, 0.023), (1.092, 0.017)):
        rows.append([(math.cos(TAU * j / M + y * 0.2) * r * (1 + 0.16 * math.sin(j * 2.3)), math.sin(TAU * j / M + y * 0.2) * r * (1 + 0.16 * math.cos(j * 1.7)), y + (0.02 * math.cos(TAU * j / M) if y > 1 else 0)) for j in range(M)])
        base = 0x3f342a if y < 0.02 else 0x54453a if y < 0.1 else 0x7a6450 if y < 1 else 0xb09a7c
        cols.append([soft(dim(base, 0.9 + 0.09 * ((j * 3) % 5) / 2)) for j in range(M)])
    skin(k, 'paint', rows, cols)
    top = rows[-1]; k.face('paint', [top[0], top[1], top[2]], 0xc4ae8c, (0, 0, 1)); k.face('paint', [top[0], top[2], top[3], top[4]], 0xc4ae8c, (0, 0, 1))
    return k


LIT = 14                                      # (a white stack's colours: src/world/tln/tyrewear.js)


def tyres(M=14, N=5, R=0.31, HOLE=0.17, T=0.2):
    """Five car tyres one on the other: round walls that bulge, two grooves round the tread, a rim's edge; the top one open to its inside.
    Its colours are a white stack's (the game's paint, scrapes and dirt lie over them)."""
    k = Kit(); lum = lambda c: tuple(min(1.0, c * LIT * w) for w in (1, 1, 1.06))
    one = [(0.01, 0.245, 0.024), (0.035, 0.295, 0.04), (0.06, 0.309, 0.052), (0.08, R, 0.058), (0.09, R - 0.011, 0.019), (0.1, R, 0.058), (0.11, R - 0.011, 0.019), (0.12, R, 0.058), (0.14, 0.309, 0.052), (0.165, 0.295, 0.04), (0.19, 0.245, 0.024)]
    for t in range(N):
        turn = t * 0.37; prof = list(one)
        if t == N - 1: prof += [(0.195, 0.215, 0.042), (0.185, 0.18, 0.03), (0.16, HOLE, 0.016), (0.07, HOLE + 0.02, 0.006)]
        shade = 1 + 0.16 * (t % 2)
        rows = [[(math.cos(TAU * j / M + turn) * r, math.sin(TAU * j / M + turn) * r, t * T + y) for j in range(M)] for y, r, _ in prof]
        skin(k, 'paint', rows, [[lum(c * shade)] * M for _, _, c in prof])
    return k.shade(0.25, 40, 0.55, ground=0.0)


def post():
    """A concrete lamp post, 8 m, with a race's pad strapped round its foot: the pole eight-sided and tapering with its hatch, foam in white
    cloth with a seam and a lapped edge, two dark straps with buckles, a bent arm and a flat lamp. Its foot at 0, its arm along +u."""
    k = Kit(seed=5); CON, PAD, STRAP = 0x9c9a94, 0xe8e6de, 0x2a2b30
    k.lathe('concrete', 0, 0, [(0.17, -0.1), (0.17, 0.03), (0.13, 0.05), (0.128, 1.6), (0.108, 4.6), (0.086, 7.85), (0.05, 7.9)], CON, 8)
    k.box('paint', -0.05, 0.05, 0.095, 0.125, 1.95, 2.35, 0x6f7376); k.box('paint', -0.012, 0.012, 0.125, 0.13, 2.1, 2.16, 0x35373a)
    M = 16; rows, cols = [], []
    for y, r in ((0.1, 0.135), (0.1, 0.29), (0.13, 0.318), (0.36, 0.325), (0.45, 0.302), (0.54, 0.324), (0.85, 0.32), (1.16, 0.318), (1.25, 0.296), (1.34, 0.314), (1.56, 0.306), (1.6, 0.28), (1.605, 0.132)):
        rows.append([(math.cos(TAU * j / M) * r * (1 + 0.02 * noise.noise(Vector((math.cos(TAU * j / M) * 2, math.sin(TAU * j / M) * 2, y * 4)))), math.sin(TAU * j / M) * r, y) for j in range(M)])
        cols.append([soft(dim(PAD, (0.82 if j == 4 else 1) * (0.72 if y < 0.12 else 0.9 if y < 0.3 else 1))) for j in range(M)])
    skin(k, 'paint', rows, cols)
    for y in (0.45, 1.25):
        k.lathe('paint', 0, 0, [(0.297, y - 0.027), (0.315, y - 0.022), (0.316, y + 0.022), (0.297, y + 0.027)], STRAP, M, cap=False)
        k.box('paint', -0.035, 0.035, 0.305, 0.332, y - 0.035, y + 0.035, 0x8d9196)
    k.tube('paint', [(0.0, 0, 7.6), (0.06, 0, 7.84), (0.3, 0, 7.92), (0.9, 0, 7.94), (1.6, 0, 7.9)], 0.032, 0x8f9296, 6)
    head = rounded('head', 0.52, 0.22, 0.09, 0.03); k.mesh('paint', head, 0x83878b, (1.77, 0, 7.88)); k.box('paint', 1.58, 1.94, -0.075, 0.075, 7.825, 7.834, 0xe9e2cc)
    return k.shade(0.7, 40, 0.8, ground=0.0)


def bollard(H=0.95):
    """A black bollard of rubber on its foot plate, a white band that throws light back, a domed cap; as high as the game's own."""
    k = Kit(); BLACK, BAND = 0x1d1f22, 0xe8e8e6
    k.lathe('paint', 0, 0, [(0.125, 0.0), (0.125, 0.018), (0.1, 0.03), (0.092, 0.06), (0.09, H - 0.285), (0.084, H - 0.28)], BLACK, 12, cap=False)
    k.lathe('paint', 0, 0, [(0.084, H - 0.28), (0.0855, H - 0.27), (0.0855, H - 0.19), (0.084, H - 0.18)], BAND, 12, cap=False)
    k.lathe('paint', 0, 0, [(0.084, H - 0.18), (0.09, H - 0.175), (0.09, H - 0.05), (0.078, H - 0.018), (0.045, H - 0.002), (0.0, H)], BLACK, 12)
    for a in range(4): k.lathe('paint', 0.108 * math.cos(a * TAU / 4 + 0.78), 0.108 * math.sin(a * TAU / 4 + 0.78), [(0.01, 0.018), (0.01, 0.028), (0.0, 0.03)], 0x7c8084, 5)
    return k.shade(0.4, 32, 0.7, ground=0.0)


if __name__ == '__main__':
    write('pirita', {'sacks': sacks(), 'stake': stake(), 'tyres': tyres(), 'post': post(), 'bollard': bollard()})
