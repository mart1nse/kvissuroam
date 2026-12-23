"""What makes a race weekend at Ahvenisto, made in Blender (Martin, 22 Dec 2026: "list the 10 things that would make the
whole track experience more life-like ... review some initial ahvenisto input pictures to draw some inspiration ... implement
them"; his photos: the paddock full of pop-up tents, vans and trailers, spectators along a blue pipe railing on the bank, a
food stall, flags along the fence, red and white plastic blocks; boulders and dead stems in the wood).

    /path/to/python-with-bpy tools/fin/blender/life.py [--samples 48] [--only van,person1] [--look out.png]

Kinds of things and people, never a real one: no names, numbers of real cars or sponsors, nothing traced from his photos.
Every unit's frame: u to its right, +v its front, y up from the ground. Their contact shade is baked into the corners'
colours, so the game needs no picture for them (src/world/hml/life.js). One file, life.bin: count, then a unit after the
other: its name, how many corners and how many of the list, a corner each Int16 u, y, v (1/200 m), 0; Int8 normal, 0; Uint8
sRGB colour and what it takes in the game, then the triangles' list, Uint16. What a corner takes: 255 its own, 0 the copy's first colour (a tent's roof, a van's paint, a jacket), 128 its second (trousers).
"""
import hashlib
import json
import math
import os
import random
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                        # noqa: E402
import bmesh                                      # noqa: E402
import build as B                                 # noqa: E402
from build import Kit, lathe, OUT                 # noqa: E402

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
arg = lambda k, d: args[args.index(k) + 1] if k in args else d
A, B2 = 0xff00ff, 0x00ff00                        # the copy's first and second colour
STEEL, DARK, RUBBER, GLASS, WHITE, WOOD = 0x9aa0a8, 0x3c3f45, 0x1d1e21, 0x27303b, 0xe9e9e6, 0x8a705c
SKIN, SHOE = 0xc99a80, 0x34322f


def loft(k, rings, n, col, kind='wall', caps=True, flat=False):
    """Rings of n points (centre u v y, half widths a along its own x way, b across, the way its a lies as an angle, tilt
    ignored) joined up, smooth: a body, a limb, a hull."""
    verts, faces, outs = [], [], []
    for (u, v, y, a, b, *r) in rings:
        ang = r[0] if r else 0
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            x, w = a * math.cos(q), b * math.sin(q)
            verts.append((u + x * math.cos(ang) - w * math.sin(ang), v + x * math.sin(ang) + w * math.cos(ang), y))
    for j in range(len(rings) - 1):
        m0 = [(rings[j][c] + rings[j + 1][c]) / 2 for c in range(3)]
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            dy = rings[j][3] - rings[j + 1][3]
            faces.append(f); outs.append((m[0] - m0[0], m[1] - m0[1], dy * 0.5))
    if caps:
        for j, s in ((0, -1), (len(rings) - 1, 1)):
            faces.append(tuple(j * n + i for i in range(n))); outs.append((0, 0, s * (1 if rings[-1][2] >= rings[0][2] else -1)))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def tube(k, path, r, n, col, kind='wall'):
    """A pipe or a limb along points (u, v, y), r one radius or one a point."""
    rs = r if isinstance(r, (list, tuple)) else [r] * len(path)
    verts, faces, outs = [], [], []
    for j, p in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        t = [b[i] - a[i] for i in range(3)]; l = math.sqrt(sum(x * x for x in t)) or 1; t = [x / l for x in t]
        up = (0, 0, 1) if abs(t[2]) < 0.8 else (0, 1, 0)
        s = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]; l = math.sqrt(sum(x * x for x in s)); s = [x / l for x in s]
        w = [s[1] * t[2] - s[2] * t[1], s[2] * t[0] - s[0] * t[2], s[0] * t[1] - s[1] * t[0]]
        for i in range(n):
            q = 2 * math.pi * (i + 0.5) / n
            verts.append(tuple(p[c] + rs[j] * (math.cos(q) * s[c] + math.sin(q) * w[c]) for c in range(3)))
    for j in range(len(path) - 1):
        m0 = [(path[j][c] + path[j + 1][c]) / 2 for c in range(3)]
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            m = [sum(verts[x][c] for x in f) / 4 for c in range(3)]
            faces.append(f); outs.append(tuple(m[c] - m0[c] for c in range(3)))
    for j, s in ((0, -1), (len(path) - 1, 1)):
        a, b = (path[0], path[1]) if j == 0 else (path[-2], path[-1])
        faces.append(tuple(j * n + i for i in range(n))); outs.append(tuple(s * (b[c] - a[c]) for c in range(3)))
    k.parts[kind].append(('smooth', (verts, faces, outs), col))


def side(k, prof, w, col, tuck=None, kind='wall'):
    """A vehicle's body: its side's outline (v, y) drawn across `w`, the top's edges drawn in by `tuck` (a figure a point)."""
    n = len(prof); tuck = tuck or [0] * n
    L = [(-w / 2 + tuck[i], v, y) for i, (v, y) in enumerate(prof)]; R = [(w / 2 - tuck[i], v, y) for i, (v, y) in enumerate(prof)]
    quads = []
    for i in range(n):
        j = (i + 1) % n; quads.append([L[i], L[j], R[j], R[i]])
    k.poly(kind, quads + [L, R[::-1]], col)


def wheel(k, u, v, r=0.33, w=0.2, rim=0xa9adb2):
    s = 1 if u > 0 else -1
    n = 12
    ring = lambda q, uu: [(uu, v + q * math.cos(2 * math.pi * i / n), r + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
    a, b, c, d = ring(r, u), ring(r, u - s * w), ring(r * 0.62, u + s * 0.005), ring(r * 0.62, u + s * 0.006)
    verts = a + b; faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    outs = [(0, math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    k.parts['wall'].append(('smooth', (verts, faces, outs), RUBBER))
    k.poly('wall', [a], RUBBER, (s, 0, 0))
    k.poly('slats', [d], rim, (s, 0, 0))
    k.poly('slats', [[(uu + s * 0.004, vv, yy) for uu, vv, yy in ring(r * 0.2, u + s * 0.006)]], DARK, (s, 0, 0))


# ------------------------------------------------------------------ the paddock
def tent(k, w, d, h=2.15, peak=3.15, walls=()):
    """A pop-up tent: legs with feet, the scissor frame, a sagging roof to a peak with its hanging edge."""
    for su in (-1, 1):
        for sv in (-1, 1):
            u, v = su * (w / 2 - 0.05), sv * (d / 2 - 0.05)
            k.box('wall', u - 0.022, u + 0.022, v - 0.022, v + 0.022, 0, h, STEEL)
            k.box('wall', u - 0.06, u + 0.06, v - 0.06, v + 0.06, 0, 0.012, DARK)
            k.box('wall', u - 0.11, u + 0.11, v - 0.11, v + 0.11, 0.012, 0.1, 0x6a6c70)     # (its weight)
    for su, sv, eu, ev in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)):
        a = (su * (w / 2 - 0.05), sv * (d / 2 - 0.05)); b = (eu * (w / 2 - 0.05), ev * (d / 2 - 0.05)); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        tube(k, [(*a, h - 0.45), (*m, h - 0.05)], 0.012, 4, STEEL, 'slats'); tube(k, [(*m, h - 0.05), (*b, h - 0.45)], 0.012, 4, STEEL, 'slats')
    # the roof: four sides in rows from the edge to the peak, each hanging a little between
    n, rows = 6, 4; P = lambda f, t: None
    corners = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    ridge = max(0, w - d) / 2
    for c in range(4):
        (ua, va), (ub, vb) = corners[c], corners[(c + 1) % 4]
        ta = (-ridge if ua < 0 else ridge, 0); tb = (-ridge if ub < 0 else ridge, 0)
        verts, faces, outs = [], [], []
        for j in range(rows + 1):
            t = j / rows; y = h + 0.06 + (peak - h - 0.06) * (t ** 1.25)
            for i in range(n + 1):
                f = i / n; sag = 0.05 * math.sin(math.pi * f) * (1 - t) - 0.05 * math.sin(math.pi * t)
                e = (ua + (ub - ua) * f, va + (vb - va) * f); p = (ta[0] + (tb[0] - ta[0]) * f, 0)
                verts.append((e[0] + (p[0] - e[0]) * t, e[1] + (p[1] - e[1]) * t, y - sag))
        m = ((ua + ub) / 2, (va + vb) / 2); o = (m[0], m[1], 2.5)
        for j in range(rows):
            for i in range(n):
                q = j * (n + 1) + i; faces.append((q, q + 1, q + n + 2, q + n + 1)); outs.append(o)
        k.parts['wall'].append(('smooth', (verts, faces, outs), A))
        under = [(x * 0.994, z * 0.994, y - 0.018) for x, z, y in verts]                 # (seen from under it too: a sheet of its own, or the shade's rays catch between the two)
        k.parts['wall'].append(('smooth', (under, faces, [(-a, -b, -c2) for a, b, c2 in outs]), A))
        low = [(x, z, y - 0.24) for x, z, y in verts[:n + 1]]
        val = [[verts[i], verts[i + 1], low[i + 1], low[i]] for i in range(n)]
        inn = lambda polys: [[(x * 0.99, z * 0.99, y) for x, z, y in q] for q in polys]
        k.poly('wall', val, A, (m[0], m[1], 0)); k.poly('wall', inn(val), A, (-m[0], -m[1], 0))
        if c in walls:
            L = [[(ua + (ub - ua) * i / n, va + (vb - va) * i / n + 0.0, h - 0.1), (ua + (ub - ua) * (i + 1) / n, va + (vb - va) * (i + 1) / n, h - 0.1),
                  (ua + (ub - ua) * (i + 1) / n, va + (vb - va) * (i + 1) / n + 0.03 * (i % 2), 0.04), (ua + (ub - ua) * i / n, va + (vb - va) * i / n + 0.03 * ((i + 1) % 2), 0.04)] for i in range(n)]
            k.poly('wall', L, 0xd9d8d4, (m[0], m[1], 0)); k.poly('wall', inn(L), 0xd9d8d4, (-m[0], -m[1], 0))


def tent3(k): tent(k, 3, 3)
def tent6(k): tent(k, 6, 3, peak=3.2, walls=(0, 1))
def tent8(k): tent(k, 8, 5, h=2.4, peak=3.9, walls=(0,))


def lights(k, w, vf, vb, yf, yb, half=0.12):
    for s in (-1, 1):
        k.box('slats', s * (w / 2 - 0.3), s * (w / 2 - 0.05), vf - 0.02, vf + 0.015, yf - 0.09, yf + 0.09, 0xf4eedb)
        k.box('slats', s * (w / 2 - half), s * (w / 2 - 0.03), vb - 0.015, vb + 0.02, yb - 0.17, yb + 0.17, 0xa8362f)
    k.box('slats', -0.26, 0.26, vb - 0.02, vb, 0.55, 0.66, WHITE); k.box('slats', -0.26, 0.26, vf, vf + 0.02, 0.42, 0.53, WHITE)


def pane(k, pts, out): k.poly('slats', [pts], GLASS, out)


def van(k):
    """A high panel van, 5.5 m."""
    w = 1.98
    prof = [(2.62, 0.42), (2.72, 0.62), (2.66, 0.98), (2.02, 1.22), (1.28, 2.02), (1.0, 2.36), (0.7, 2.46), (-2.6, 2.5), (-2.72, 2.4), (-2.78, 0.62), (-2.74, 0.4)]
    side(k, prof, w, A, [0.1, 0.05, 0.05, 0.06, 0.14, 0.2, 0.22, 0.2, 0.18, 0.02, 0.02])
    for s in (-1, 1):
        x = lambda y: s * (w / 2 + 0.008 - max(0, (y - 1.1)) * 0.115)
        pane(k, [(x(1.24), 1.72, 1.24), (x(1.98), 1.16, 1.98), (x(1.98), 0.55, 1.98), (x(1.24), 0.55, 1.24)], (s, 0, 0))
        for v in (0.48, -0.75): k.box('slats', x(1.0) - 0.004, x(1.0) + 0.004, v - 0.012, v + 0.012, 0.5, 2.2, 0x5a5d63)
        k.box('slats', s * (w / 2 - 0.02), s * (w / 2 + 0.012), -2.72, 2.6, 0.5, 0.66, DARK)
        k.box('wall', s * (w / 2 + 0.02), s * (w / 2 + 0.2), 1.5, 1.62, 1.3, 1.62, DARK)
        for v in (1.72, -1.72): wheel(k, s * (w / 2 + 0.01), v, 0.34, 0.24)
    pane(k, [(-0.8, 2.03, 1.24), (0.8, 2.03, 1.24), (0.7, 1.3, 2.02), (-0.7, 1.3, 2.02)], (0, 1, 1))
    k.box('slats', -0.62, 0.62, 2.68, 2.74, 0.66, 0.92, DARK); k.box('wall', -0.95, 0.95, 2.62, 2.8, 0.36, 0.6, DARK); k.box('wall', -0.97, 0.97, -2.86, -2.74, 0.4, 0.58, DARK)
    k.box('slats', -0.008, 0.008, -2.8, -2.77, 0.62, 2.35, 0x5a5d63)
    lights(k, w, 2.7, -2.79, 0.84, 1.15)


def camper(k):
    """A motorhome, 6.4 m, its bed over the cab."""
    w = 2.2
    prof = [(3.1, 0.45), (3.2, 0.66), (3.12, 1.02), (2.5, 1.26), (2.02, 1.8), (2.5, 1.98), (2.6, 2.3), (2.3, 2.82), (1.9, 2.95), (-3.1, 2.95), (-3.2, 2.8), (-3.2, 0.5)]
    side(k, prof, w, 0xe6e4df, [0.18, 0.12, 0.12, 0.12, 0.06, 0.02, 0.02, 0.05, 0.1, 0.06, 0.04, 0.02])
    for s in (-1, 1):
        x = s * (w / 2 + 0.008)
        k.box('slats', x - 0.004, x + 0.004, -3.05, 1.7, 1.02, 1.2, A); k.box('slats', x - 0.004, x + 0.004, -3.05, 1.2, 0.86, 0.94, A)
        pane(k, [(x, 2.2, 1.24), (x, 1.9, 1.76), (x, 1.3, 1.76), (x, 1.3, 1.24)], (s, 0, 0))
        for v0, v1 in ((-0.2, 0.7), (-2.6, -1.5)): pane(k, [(x, v0, 1.45), (x, v1, 1.45), (x, v1, 2.05), (x, v0, 2.05)], (s, 0, 0))
        k.box('slats', s * (w / 2 - 0.02), s * (w / 2 + 0.012), -3.1, 3.0, 0.46, 0.6, 0x77797d)
        for v in (2.1, -1.95): wheel(k, s * (w / 2 + 0.0), v, 0.34, 0.24)
    pane(k, [(-0.88, 2.51, 1.28), (0.88, 2.51, 1.28), (0.84, 2.06, 1.78), (-0.84, 2.06, 1.78)], (0, 1, 1))
    k.box('slats', -0.6, 0.6, 3.15, 3.21, 0.7, 0.96, DARK); k.box('wall', -1.0, 1.0, 3.08, 3.26, 0.38, 0.62, 0x9b9da0)
    k.box('slats', w / 2, w / 2 + 0.012, -1.25, -0.6, 0.62, 2.5, 0xd2d0ca)                  # its door
    tube(k, [(w / 2 + 0.05, -2.9, 2.75), (w / 2 + 0.05, 1.7, 2.75)], 0.07, 6, 0xd8d6d0)      # the awning rolled in
    lights(k, w, 3.18, -3.21, 0.86, 1.1)


def boxtrailer(k):
    """A closed car trailer, 5.4 m, two axles, on its drawbar's wheel."""
    w = 2.2
    side(k, [(2.7, 0.55), (2.72, 1.9), (2.4, 2.45), (-2.7, 2.5), (-2.72, 0.55)], w, A, [0, 0.0, 0.06, 0.05, 0])
    for s in (-1, 1):
        for v in (-0.05, -0.85): wheel(k, s * (w / 2 + 0.02), v, 0.29, 0.2)
        k.box('wall', s * (w / 2 - 0.1), s * (w / 2 + 0.14), -1.3, 0.4, 0.62, 0.68, DARK)
        k.box('slats', s * (w / 2 - 0.01), s * (w / 2 + 0.012), -2.7, 2.7, 0.55, 0.64, STEEL)
    k.box('slats', w / 2, w / 2 + 0.012, 1.4, 2.1, 0.75, 2.2, 0xd6d5d1); k.box('slats', -0.012, 0.012, -2.74, -2.71, 0.7, 2.4, DARK)
    for s in (-1, 1): tube(k, [(s * 0.55, 2.7, 0.6), (0, 4.0, 0.6)], 0.04, 4, STEEL)
    tube(k, [(0.1, 3.7, 0.1), (0.1, 3.7, 0.95)], 0.03, 5, STEEL); k.box('wall', 0.06, 0.14, 3.6, 3.8, 0, 0.2, RUBBER)
    lights(k, w, 2.69, -2.74, 0.9, 0.95)


def flattrailer(k):
    """An open car trailer with its ramps down."""
    for s in (-1, 1):
        k.box('wall', s * 0.62, s * 1.02, -2.2, 2.2, 0.5, 0.56, 0x8d9195); k.box('wall', s * 1.0, s * 1.06, -2.2, 2.2, 0.42, 0.66, STEEL)
        for v in (-0.1, -0.85): wheel(k, s * 1.3, v, 0.29, 0.2)
        k.box('wall', s * 1.06, s * 1.34, -1.3, 0.35, 0.62, 0.66, STEEL)
        k.poly('wall', [[(s * 0.62, -2.2, 0.55), (s * 1.02, -2.2, 0.55), (s * 1.02, -3.9, 0.04), (s * 0.62, -3.9, 0.04)]], 0x8d9195, (0, 0, 1))
        tube(k, [(s * 0.6, 2.2, 0.5), (0, 3.5, 0.5)], 0.045, 4, STEEL)
    for v in (-2.1, -0.7, 0.7, 2.1): k.box('wall', -1.0, 1.0, v - 0.05, v + 0.05, 0.42, 0.5, STEEL)
    k.box('wall', -0.2, 0.2, 2.5, 2.8, 0.55, 0.85, DARK)


def saloon(k, racer=True):
    """A small two-door saloon of the sixties made ready to race: a kind of car, no make: a boxy body, round lamps, a white
    roundel on the door and bonnet, a roll cage's shadow behind the glass."""
    w = 1.58
    low = [(2.02, 0.3), (2.08, 0.5), (2.06, 0.74), (1.94, 0.82), (0.86, 0.9), (0.62, 0.92), (-0.98, 0.94), (-1.2, 0.92), (-1.98, 0.86), (-2.08, 0.78), (-2.1, 0.46), (-2.04, 0.3)]
    side(k, low, w, A, [0.06, 0.02, 0.03, 0.06, 0.06, 0.06, 0.05, 0.05, 0.05, 0.03, 0.02, 0.04])
    top = [(0.74, 0.9), (0.26, 1.3), (0.1, 1.345), (-0.78, 1.33), (-0.92, 1.28), (-1.26, 0.92)]
    side(k, top, w - 0.12, 0xe8e6e0, [0.0, 0.14, 0.18, 0.18, 0.15, 0.0])
    pane(k, [(-0.68, 0.72, 0.94), (0.68, 0.72, 0.94), (0.56, 0.3, 1.27), (-0.56, 0.3, 1.27)], (0, 1, 1))
    pane(k, [(-0.66, -1.25, 0.96), (0.66, -1.25, 0.96), (0.56, -0.96, 1.25), (-0.56, -0.96, 1.25)], (0, -1, 1))
    for s in (-1, 1):
        x = lambda y: s * (w / 2 - 0.055 - (y - 0.9) * 0.33)
        pane(k, [(x(0.96), 0.56, 0.96), (x(1.26), 0.2, 1.26), (x(1.26), -0.32, 1.26), (x(0.96), -0.36, 0.96)], (s, 0, 0))
        pane(k, [(x(0.96), -0.42, 0.96), (x(1.26), -0.38, 1.26), (x(1.25), -0.82, 1.25), (x(0.96), -1.04, 0.96)], (s, 0, 0))
        n = 12; c = [(s * (w / 2 + 0.004), -0.02 + 0.2 * math.cos(6.2832 * i / n), 0.62 + 0.2 * math.sin(6.2832 * i / n)) for i in range(n)]
        k.poly('slats', [c], WHITE, (s, 0, 0))
        k.box('slats', s * (w / 2 + 0.004), s * (w / 2 + 0.007), -0.06, 0.0, 0.52, 0.72, DARK)
        for v in (1.24, -1.24):
            n = 10; arch = [(s * (w / 2 + 0.003), v + 0.33 * math.cos(math.pi * i / n), 0.3 + 0.33 * math.sin(math.pi * i / n)) for i in range(n + 1)]
            k.poly('slats', [arch], 0x141518, (s, 0, 0)); wheel(k, s * (w / 2 + 0.015), v, 0.285, 0.17, 0xc2c5c8)
        n = 10; lamp = [(s * 0.58 + 0.09 * math.cos(6.2832 * i / n), 2.085, 0.62 + 0.09 * math.sin(6.2832 * i / n)) for i in range(n)]
        k.poly('slats', [lamp], 0xf1ecd8, (0, 1, 0)); k.box('slats', s * 0.56, s * 0.72, -2.12, -2.09, 0.6, 0.74, 0xa8362f)
    k.box('slats', -0.44, 0.44, 2.07, 2.09, 0.52, 0.7, 0x26282c); k.box('wall', -0.76, 0.76, 2.05, 2.15, 0.36, 0.44, 0xb9bdc1); k.box('wall', -0.76, 0.76, -2.17, -2.07, 0.4, 0.48, 0xb9bdc1)
    n = 12; k.poly('slats', [[(0.22 * math.cos(6.2832 * i / n), 1.36 + 0.22 * math.sin(6.2832 * i / n), 0.872) for i in range(n)]], WHITE, (0, 0, 1))


def kitpile(k):
    """What lies round a racing car: tyres standing stacked, a jack, a tool chest, fuel cans, a folding table."""
    for u, v, n in ((-0.9, 0.0, 4), (-0.25, 0.1, 3)):
        prof = []
        for t in range(n): y = t * 0.2; prof += [(0.25, y), (0.29, y + 0.04), (0.295, y + 0.1), (0.29, y + 0.16)]
        lathe(k, 'wall', u, v, prof + [(0.25, n * 0.2)], 10, RUBBER); lathe(k, 'wall', u, v, [(0.25, n * 0.2), (0.17, n * 0.2 - 0.02), (0.16, n * 0.2 - 0.12), (0.001, n * 0.2 - 0.13)], 10, 0xa9adb2)
    k.box('wall', 0.35, 1.0, -0.25, 0.2, 0.12, 0.92, 0xb0423c); k.box('wall', 0.33, 1.02, -0.27, 0.22, 0.92, 0.96, DARK)
    for y in (0.3, 0.5, 0.7): k.box('slats', 0.4, 0.95, 0.2, 0.215, y, y + 0.02, 0xd0d2d4)
    for u, c in ((1.3, 0xb0423c), (1.55, 0x3d5f8e)): k.box('wall', u - 0.1, u + 0.1, -0.16, 0.16, 0, 0.36, c); k.box('wall', u - 0.03, u + 0.03, -0.1, 0.08, 0.36, 0.42, DARK)


def table(k):
    k.box('wall', -0.9, 0.9, -0.37, 0.37, 0.71, 0.745, 0xcfcac0)
    for s in (-1, 1): tube(k, [(s * 0.7, -0.32, 0), (s * 0.7, 0.32, 0.71)], 0.014, 4, STEEL); tube(k, [(s * 0.7, 0.32, 0), (s * 0.7, -0.32, 0.71)], 0.014, 4, STEEL)
    k.box('wall', -0.75, -0.3, -0.2, 0.16, 0.745, 1.02, 0x4a6f9c); k.box('wall', -0.77, -0.28, -0.22, 0.18, 1.02, 1.07, WHITE)
    lathe(k, 'wall', 0.2, 0.05, [(0.055, 0.745), (0.06, 0.95), (0.03, 0.99), (0.03, 1.03)], 8, 0x7a7e84)
    for u in (0.45, 0.6): lathe(k, 'wall', u, -0.1, [(0.03, 0.745), (0.038, 0.84)], 6, WHITE)


def chair(k):
    """A folding camping chair."""
    for s in (-1, 1):
        tube(k, [(s * 0.28, 0.25, 0), (s * 0.28, -0.22, 0.45)], 0.013, 4, DARK); tube(k, [(s * 0.28, -0.25, 0), (s * 0.28, 0.22, 0.45)], 0.013, 4, DARK)
        tube(k, [(s * 0.28, -0.22, 0.42), (s * 0.27, -0.33, 0.95)], 0.013, 4, DARK); k.box('wall', s * 0.25, s * 0.33, -0.22, 0.24, 0.62, 0.65, DARK)
        tube(k, [(s * 0.29, 0.22, 0.42), (s * 0.29, 0.22, 0.62)], 0.012, 4, DARK)
    q = [[(-0.27, 0.24, 0.45), (0.27, 0.24, 0.45), (0.26, -0.2, 0.41), (-0.26, -0.2, 0.41)], [(-0.26, -0.2, 0.41), (0.26, -0.2, 0.41), (0.27, -0.33, 0.95), (-0.27, -0.33, 0.95)]]
    k.poly('wall', q, A, (0, 1, 1)); k.poly('wall', [[(x, z - 0.012, y - 0.012) for x, z, y in f] for f in q], A, (0, -1, -1))


def stall(k):
    """A food stall: a trailer's box with its long hatch up, a lit counter inside, a menu board, a gas bottle."""
    w, d = 4.2, 2.1
    k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 0.45, 1.12, 0x26282c); k.box('wall', -w / 2, w / 2, -d / 2, d / 2, 2.45, 2.62, 0x26282c)
    k.box('wall', -w / 2, w / 2, -d / 2, -d / 2 + 0.05, 1.12, 2.45, 0x26282c)
    for s in (-1, 1): k.box('wall', s * (w / 2 - 0.45), s * w / 2, -d / 2, d / 2, 1.12, 2.45, 0x26282c)
    k.box('wall', -w / 2 + 0.45, w / 2 - 0.45, d / 2, d / 2 + 0.34, 1.1, 1.14, 0xbfa78a)
    k.poly('wall', [[(-1.62, d / 2, 2.45), (1.62, d / 2, 2.45), (1.62, d / 2 + 1.15, 2.72), (-1.62, d / 2 + 1.15, 2.72)]], 0xe6e2d8, (0, 0, 1))
    k.poly('wall', [[(-1.62, d / 2, 2.44), (1.62, d / 2, 2.44), (1.62, d / 2 + 1.15, 2.71), (-1.62, d / 2 + 1.15, 2.71)]], 0xe6e2d8, (0, 0, -1))
    for s in (-1, 1): tube(k, [(s * 1.55, d / 2, 1.75), (s * 1.55, d / 2 + 0.95, 2.66)], 0.014, 4, STEEL)
    k.box('slats', -1.6, 1.6, -d / 2 + 0.05, -d / 2 + 0.07, 1.5, 2.35, 0xffe3ae)                       # the lit back
    k.box('slats', -1.5, 1.5, 0.2, 0.7, 2.38, 2.42, 0xfff1cf)
    for u in (-1.1, -0.2, 0.7): k.box('wall', u, u + 0.6, -d / 2 + 0.1, -d / 2 + 0.6, 1.12, 1.5, STEEL)
    k.box('slats', 0.9, 1.6, d / 2 + 0.005, d / 2 + 0.02, 0.55, 1.02, 0xf2eee2)
    for y in (0.64, 0.74, 0.84, 0.94): k.box('slats', 0.97, 1.5, d / 2 + 0.02, d / 2 + 0.023, y, y + 0.035, 0x55504a)
    for s in (-1, 1): wheel(k, s * (w / 2 - 0.02), 0.0, 0.29, 0.2)
    lathe(k, 'wall', -w / 2 - 0.3, -0.6, [(0.15, 0), (0.155, 0.1), (0.155, 0.46), (0.1, 0.56), (0.04, 0.58), (0.04, 0.66)], 9, 0x8b9298)
    k.box('wall', 2.5, 3.1, d / 2 + 0.3, d / 2 + 0.34, 0.0, 1.05, 0x2b2d31); k.box('slats', 2.56, 3.04, d / 2 + 0.34, d / 2 + 0.345, 0.15, 0.98, 0x3d4046)


def toilet(k):
    k.box('wall', -0.55, 0.55, -0.55, 0.55, 0.05, 2.12, 0x4d78a8); k.box('wall', -0.58, 0.58, -0.58, 0.58, 0, 0.12, 0x6b6e73)
    side(k, [(0.58, 2.12), (0.3, 2.32), (-0.3, 2.32), (-0.58, 2.12)], 1.16, 0xe3e5e6, [0, 0.25, 0.25, 0])
    k.box('slats', -0.42, 0.42, 0.55, 0.57, 0.14, 2.02, 0xc9d3dc); k.box('slats', 0.28, 0.36, 0.57, 0.59, 1.0, 1.12, DARK)


def mast(k):
    """The paddock's loudspeaker post: a wooden pole, two horns, a cable box."""
    lathe(k, 'wall', 0, 0, [(0.13, -0.3), (0.12, 0), (0.085, 7.0), (0.001, 7.04)], 8, 0x8a6b5c)
    for s in (-1, 1):
        ring = lambda q, r: [(s * q, r * math.cos(2 * math.pi * i / 10), 6.4 + r * math.sin(2 * math.pi * i / 10)) for i in range(10)]
        a, b = ring(0.14, 0.05), ring(0.62, 0.25)
        qs = [[a[i], a[(i + 1) % 10], b[(i + 1) % 10], b[i]] for i in range(10)]
        for q in qs:
            m = [sum(p[c] for p in q) / 4 for c in range(3)]; k.poly('wall', [q], 0xb9bcc0, (0, m[1], m[2] - 6.4)); k.poly('wall', [q], 0x8d9094, (0, -m[1], 6.4 - m[2]))
    k.box('wall', -0.11, 0.11, 0.1, 0.24, 1.3, 1.7, 0x9a9ea3)


def pole(k):
    """A flag pole, 9 m, white, with its ball and cleat."""
    lathe(k, 'wall', 0, 0, [(0.16, -0.1), (0.16, 0.06), (0.06, 0.08), (0.055, 3.0), (0.035, 9.0), (0.001, 9.0)], 8, WHITE)
    lathe(k, 'wall', 0, 0, [(0.02, 9.0), (0.075, 9.07), (0.075, 9.12), (0.001, 9.2)], 8, 0xc9a254); k.box('wall', -0.02, 0.02, 0.05, 0.12, 1.1, 1.3, STEEL)


def feather(k):
    """A feather flag's rod: straight up and bending over at the top (the sail is the game's, it moves), its weighted foot."""
    tube(k, [(0, 0, 0.08), (0, 0, 2.6), (0.02, 0, 3.5), (0.12, 0, 4.2), (0.36, 0, 4.72), (0.7, 0, 4.92)], [0.02, 0.016, 0.013, 0.011, 0.009, 0.007], 5, DARK)
    k.box('wall', -0.3, 0.3, -0.05, 0.05, 0, 0.05, DARK); k.box('wall', -0.05, 0.05, -0.3, 0.3, 0, 0.05, DARK); lathe(k, 'wall', 0, 0, [(0.17, 0.05), (0.19, 0.09), (0.17, 0.14), (0.04, 0.14)], 9, 0x55585d)


def piperail(k):
    """2 m of the blue pipe railing along the bank: a post, the hand rail, the middle rail (from u 0 to 2)."""
    tube(k, [(0, 0, -0.3), (0, 0, 1.06)], 0.026, 6, A); k.box('wall', -0.06, 0.06, -0.06, 0.06, 0, 0.015, A)
    tube(k, [(0, 0, 1.08), (2, 0, 1.08)], 0.026, 6, A); tube(k, [(0, 0, 0.56), (2, 0, 0.56)], 0.02, 5, A)


def plastic(k):
    """A red or white plastic barrier block, 1.2 m, hollow, with its fork slots."""
    side(k, [(0.24, 0), (0.24, 0.22), (0.13, 0.4), (0.09, 0.78), (-0.09, 0.78), (-0.13, 0.4), (-0.24, 0.22), (-0.24, 0)], 1.18, A, [0.0, 0.0, 0.03, 0.05, 0.05, 0.03, 0, 0])
    for s in (-1, 1): k.box('slats', s * 0.2, s * 0.42, -0.245, 0.245, 0.03, 0.13, 0x3a3032)


# ------------------------------------------------------------------ the wood
def rock(k, seed, r, flat, fine=3):
    """A boulder the ice left: a ball pushed in and out by noise and cut by a few planes, moss where it faces up."""
    from mathutils import Vector, noise
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=fine, radius=1)
    cuts = [(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))).normalized(), rnd.uniform(0.62, 0.85)) for _ in range(7)]
    off = Vector((seed * 3.1, seed * 1.7, 0))
    for v in bm.verts:
        p = v.co.copy()
        for n, d in cuts:
            e = p.dot(n) - d
            if e > 0: p -= n * e * 0.85
        p *= 1 + 0.16 * noise.noise(p * 1.7 + off) + 0.05 * noise.noise(p * 5 + off)
        v.co = Vector((p.x * r, p.y * r * 0.8, p.z * r * flat + r * flat * 0.45))
    bm.normal_update()
    verts = [(v.co.x, -v.co.y, v.co.z) for v in bm.verts]
    lists = {}
    for f in bm.faces:
        c = f.calc_center_median()
        if max(v.co.z for v in f.verts) < -0.05: continue
        m = f.normal.z + 0.5 * noise.noise(c * (2.4 / r) + off)
        t = noise.noise(c * (6 / r) + off)
        col = (0x5d6a3a if t > 0 else 0x68733f) if m > 0.6 else 0x7a7a52 if m > 0.5 else (0x8a8785 if t > 0.05 else 0x817e7b if t > -0.3 else 0x928d87)
        lists.setdefault(col, []).append((tuple(v.index for v in f.verts), (f.normal.x, -f.normal.y, f.normal.z)))
    for col, fs in lists.items(): k.parts['wall'].append(('smooth', (verts, [f for f, _ in fs], [o for _, o in fs]), col))
    bm.free()


def rock1(k): rock(k, 3, 1.15, 0.72, 4)
def rock2(k): rock(k, 8, 0.6, 0.8)
def rock3(k): rock(k, 14, 1.9, 0.62, 4)


def snag(k):
    """A dead pine left standing: grey, bark gone in strips, broken off at 9 m, dry stubs."""
    rnd = random.Random(5); path = [(0.02 * i * math.sin(i), 0.03 * i, -0.3 + i * 1.18) for i in range(9)]
    tube(k, path, [0.17, 0.155, 0.145, 0.135, 0.12, 0.105, 0.09, 0.07, 0.03], 7, 0x9d9692)
    for i in range(16):
        y = rnd.uniform(1.4, 8.8); q = rnd.uniform(0, 6.28); l = rnd.uniform(0.25, 1.1) * (1 - 0.05 * y); f = y / 1.18; b = path[min(8, int(f))]
        tube(k, [(b[0], b[1], y), (b[0] + math.cos(q) * l * 0.6, b[1] + math.sin(q) * l * 0.6, y - 0.06 * l), (b[0] + math.cos(q) * l, b[1] + math.sin(q) * l, y - 0.3 * l)], [0.022, 0.014, 0.005], 4, 0x8c8480)


# ------------------------------------------------------------------ people
def lerp(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def person(k, h=1.75, hat=0, hair=0x4a3a2e, lean=0.0, hands=None, elbows=None, seat=False, legs=None, long=False, prop=None, coat=False, turn=0.0):
    """Somebody standing or sitting, facing +v. hands: where the two hands are (u, v, y for a height of 1.75), elbows the
    same. The jacket takes the copy's first colour, the trousers its second."""
    s = h / 1.75; S = lambda p: tuple(x * s for x in p)
    hip = 0.5 if seat else 0.93
    tilt = lambda u, v, y: (u, v + (y - hip) * math.sin(lean), hip + (y - hip) * math.cos(lean))
    # legs
    for i, sd in enumerate((-1, 1)):
        a = (sd * 0.085, 0.0, hip)
        if seat: kn, an = (sd * 0.13, 0.42, 0.5), (sd * 0.13, 0.46 + 0.06 * sd, 0.09)
        else:
            f = (legs or ((-0.13, 0.02), (0.13, -0.02)))[i]; an = (f[0], f[1], 0.09); kn = lerp(a, an, 0.5); kn = (kn[0], kn[1] + 0.03, kn[2])
        tube(k, [S(p) for p in (a, lerp(a, kn, 0.5), kn, lerp(kn, an, 0.4), an)], [0.092 * s, 0.085 * s, 0.062 * s, 0.062 * s, 0.05 * s], 7, B2)
        fx = an[0] + 0.02 * sd
        loft(k, [(fx * s, (an[1] + 0.05) * s, 0.0, 0.048 * s, 0.135 * s), (fx * s, (an[1] + 0.05) * s, 0.05 * s, 0.05 * s, 0.135 * s), (fx * s, (an[1] + 0.0) * s, 0.12 * s, 0.045 * s, 0.07 * s)], 6, SHOE)
    # the body: hips, waist, chest, shoulders
    T = lambda u, v, y, a, b: (*S(tilt(u, v, y)), a * s, b * s, turn * max(0, (y - hip) / 0.55))
    base = hip - (0.02 if seat else 0.16 if coat else 0.07)
    loft(k, [T(0, 0, base, 0.17, 0.125), T(0, 0, hip + 0.04, 0.168, 0.122), T(0, 0.0, hip + 0.2, 0.155, 0.112), T(0, 0.01, hip + 0.38, 0.182, 0.125), T(0, 0, hip + 0.5, 0.178, 0.105), T(0, -0.01, hip + 0.565, 0.075, 0.07)], 9, A)
    # head and neck
    n0, n1 = tilt(0, -0.005, hip + 0.55), tilt(0, 0.015, hip + 0.66)
    tube(k, [S(n0), S(n1)], 0.052 * s, 6, SKIN)
    hy = hip + 0.745; c = tilt(0, 0.03, hy)
    ring = lambda y, a, b, v=0: (c[0] * s, (c[1] + v) * s, (c[2] + y) * s, a * s, b * s, turn * 1.6)
    loft(k, [ring(-0.115, 0.035, 0.045, 0.02), ring(-0.08, 0.062, 0.078, 0.01), ring(-0.02, 0.075, 0.095), ring(0.04, 0.077, 0.098), ring(0.09, 0.062, 0.08), ring(0.118, 0.025, 0.032)], 8, SKIN)
    if hat == 1:     # a cap
        loft(k, [ring(0.03, 0.084, 0.106), ring(0.085, 0.078, 0.098), ring(0.125, 0.045, 0.058), ring(0.135, 0.012, 0.015)], 8, B2); loft(k, [ring(0.03, 0.07, 0.07, 0.115), ring(0.045, 0.066, 0.06, 0.11)], 6, B2)
    elif hat == 2:   # a knitted hat
        loft(k, [ring(0.0, 0.088, 0.11), ring(0.035, 0.09, 0.112), ring(0.1, 0.08, 0.1), ring(0.15, 0.045, 0.055), ring(0.165, 0.01, 0.012)], 8, A)
    else:
        loft(k, [ring(-0.06 if long else 0.0, 0.082, 0.07, -0.045), ring(0.05, 0.087, 0.1, -0.015), ring(0.1, 0.072, 0.09, -0.005), ring(0.13, 0.03, 0.04)], 8, hair)
        if long: loft(k, [ring(-0.22, 0.07, 0.03, -0.09), ring(-0.05, 0.08, 0.05, -0.065)], 7, hair)
    # arms
    hands = hands or ((-0.25, 0.05, 0.83), (0.25, 0.05, 0.83)); elbows = elbows or ((-0.27, -0.04, 1.08), (0.27, -0.04, 1.08))
    ct, st = math.cos(turn), math.sin(turn)
    for i, sd in enumerate((-1, 1)):
        sh = tilt(sd * 0.185 * ct, sd * 0.185 * st, hip + 0.475)
        e, w = elbows[i], hands[i]
        tube(k, [S(sh), S(lerp(sh, e, 0.55)), S(e), S(lerp(e, w, 0.8))], [0.062 * s, 0.055 * s, 0.046 * s, 0.038 * s], 6, A)
        d = lerp(e, w, 1.12); tube(k, [S(lerp(e, w, 0.8)), S(w), S(d)], [0.03 * s, 0.042 * s, 0.022 * s], 5, SKIN)
    if prop == 'phone': m = lerp(hands[0], hands[1], 0.5); k.box('wall', (m[0] - 0.075) * s, (m[0] + 0.075) * s, (m[1] + 0.02) * s, (m[1] + 0.03) * s, (m[2] - 0.0) * s, (m[2] + 0.08) * s, 0x1b1d22)
    if prop == 'lens': m = lerp(hands[0], hands[1], 0.5); k.box('wall', (m[0] - 0.07) * s, (m[0] + 0.07) * s, (m[1] - 0.05) * s, (m[1] + 0.02) * s, (m[2] - 0.02) * s, (m[2] + 0.09) * s, 0x1b1d22); tube(k, [(m[0] * s, m[1] * s, (m[2] + 0.035) * s), (m[0] * s, (m[1] + 0.3) * s, (m[2] + 0.03) * s)], [0.042, 0.055], 8, 0xd8d5cd)
    if prop == 'cup': k.box('wall', (hands[1][0] - 0.03) * s, (hands[1][0] + 0.03) * s, (hands[1][1] + 0.03) * s, (hands[1][1] + 0.09) * s, (hands[1][2] - 0.03) * s, (hands[1][2] + 0.08) * s, WHITE)


def person1(k): person(k, 1.78, 1, hands=((0.1, 0.17, 1.2), (-0.1, 0.19, 1.15)), elbows=((-0.24, 0.08, 1.13), (0.24, 0.08, 1.12)))                      # arms folded
def person2(k): person(k, 1.82, 0, hands=((-0.2, 0.1, 0.93), (0.2, 0.1, 0.93)), elbows=((-0.31, -0.06, 1.1), (0.31, -0.06, 1.1)), coat=True, legs=((-0.1, 0.05), (0.14, -0.06)))    # hands in the pockets
def person3(k): person(k, 1.74, 1, hair=0x2e2a28, lean=0.42, hands=((-0.17, 0.52, 1.13), (0.2, 0.52, 1.13)), elbows=((-0.25, 0.34, 1.1), (0.27, 0.34, 1.1)), legs=((-0.12, -0.12), (0.12, 0.05)))   # leaning on the railing
def person4(k): person(k, 1.67, 0, hair=0xa07a4c, long=True, hands=((-0.05, 0.36, 1.45), (0.06, 0.36, 1.45)), elbows=((-0.2, 0.2, 1.2), (0.21, 0.2, 1.2)), prop='phone')         # filming
def person5(k): person(k, 1.76, 2, hands=((-0.42, 0.1, 1.98), (0.25, 0.08, 0.84)), elbows=((-0.33, 0.05, 1.6), (0.27, -0.03, 1.08)), legs=((-0.15, 0), (0.12, 0.05)), turn=0.15)                      # an arm up
def person6(k): person(k, 1.72, 0, hair=0x6b4a33, long=True, coat=True, hands=((-0.24, 0.06, 0.85), (0.17, 0.27, 1.17)), elbows=((-0.27, -0.03, 1.08), (0.27, 0.05, 1.08)), prop='cup', turn=-0.3)       # a cup in the hand
def person7(k): person(k, 1.8, 1, hands=((-0.06, 0.24, 1.55), (0.07, 0.3, 1.53)), elbows=((-0.26, 0.14, 1.27), (0.26, 0.16, 1.25)), prop='lens', legs=((-0.17, 0.08), (0.14, -0.08)))                       # with a long lens
def person8(k): person(k, 1.74, 0, hair=0x8f8a84, seat=True, hands=((-0.12, 0.33, 0.62), (0.14, 0.34, 0.62)), elbows=((-0.25, 0.06, 0.72), (0.26, 0.06, 0.72)))                                            # sitting
def person9(k): person(k, 1.22, 2, hands=((-0.24, 0.12, 0.95), (0.3, 0.12, 1.75)), elbows=((-0.27, 0.02, 1.1), (0.3, 0.03, 1.45)))                                                                         # a child, waving


def far(k, seat=False):
    """The same people from far off: a body, legs, a head, 60 triangles."""
    h = 0.5 if seat else 0.93
    if seat: loft(k, [(0, 0.05, 0.38, 0.16, 0.12), (0, 0.42, 0.42, 0.15, 0.1), (0, 0.46, 0.0, 0.14, 0.09)], 4, B2)
    else: loft(k, [(0, 0, 0, 0.17, 0.1), (0, 0, h, 0.16, 0.12)], 5, B2)
    loft(k, [(0, 0, h - 0.05, 0.19, 0.13), (0, 0, h + 0.45, 0.25, 0.13), (0, 0, h + 0.57, 0.08, 0.07)], 5, A)
    loft(k, [(0, 0.02, h + 0.58, 0.06, 0.07), (0, 0.02, h + 0.72, 0.09, 0.105), (0, 0.02, h + 0.87, 0.04, 0.05)], 5, 0x9a7564)
def far1(k): far(k)
def far2(k): far(k, True)


def swan(k):
    """A whooper swan on the water: a long hull, folded wings, the neck straight up, a yellow bill."""
    loft(k, [(0, 0.0, -0.06, 0.1, 0.34), (0, 0.0, 0.05, 0.2, 0.52), (0, -0.04, 0.17, 0.215, 0.54), (0, -0.08, 0.28, 0.15, 0.44), (0, -0.14, 0.34, 0.05, 0.22)], 9, 0xf0ede6)
    loft(k, [(0, -0.5, 0.2, 0.1, 0.12), (0, -0.66, 0.3, 0.05, 0.1), (0, -0.74, 0.33, 0.015, 0.02)], 6, 0xe6e2da)
    tube(k, [(0, 0.36, 0.14), (0, 0.5, 0.3), (0, 0.52, 0.52), (0, 0.5, 0.74), (0, 0.53, 0.86)], [0.09, 0.055, 0.042, 0.038, 0.04], 7, 0xf0ede6)
    tube(k, [(0, 0.5, 0.88), (0, 0.6, 0.87), (0, 0.66, 0.85)], [0.045, 0.045, 0.025], 6, 0xf0ede6); tube(k, [(0, 0.655, 0.852), (0, 0.72, 0.838)], [0.024, 0.02], 5, 0xd9a93a); tube(k, [(0, 0.72, 0.838), (0, 0.78, 0.826)], [0.02, 0.01], 5, 0x26241f)


UNITS = [tent3, tent6, tent8, van, camper, boxtrailer, flattrailer, saloon, kitpile, table, chair, stall, toilet, mast, pole, feather, piperail, plastic,
         rock1, rock2, rock3, snag, person1, person2, person3, person4, person5, person6, person7, person8, person9, far1, far2, swan]
STEP = 14.0


def main():
    only = arg('--only', '').split(',') if '--only' in args else None
    units = [u for u in UNITS if not only or u.__name__ in only]
    samples = int(arg('--samples', '32'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.seed = 42
    sc.world = bpy.data.worlds.new('w'); sc.world.light_settings.distance = 1.4
    made = []
    for i, fn in enumerate(units):
        k = Kit(); fn(k); obs = []
        for kind in ('wall', 'metal', 'slats'):
            if not k.parts[kind]: continue
            ob = B.make_object(f'{fn.__name__}-{kind}', k.parts[kind], -1.0 if fn is swan else 0.0); ob.location = (i * STEP, 0, 0); obs.append((kind, ob))
        made.append((fn.__name__, obs))
    bpy.ops.mesh.primitive_plane_add(size=STEP * len(units) + 40, location=(STEP * len(units) / 2, 0, -0.002))
    ground = bpy.context.active_object
    # the shade into the corners' own colours
    solid = [ob for _, l in made for kind, ob in l if kind != 'slats']
    for ob in solid:
        ob.data.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER'); ob.data.color_attributes.active_color = ob.data.color_attributes['ao']
        ob.data.materials.append(bpy.data.materials.get('m') or bpy.data.materials.new('m'))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in solid: ob.select_set(True)
    bpy.context.view_layer.objects.active = solid[0]
    sc.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='AO')
    out = bytearray(struct.pack('<I', len(made))); tris = {}
    for name, l in made:
        verts, index = {}, []            # (corners at one place with one normal and one own colour are one corner, its shade their mean)
        for kind, ob in l:
            me = ob.data; me.calc_loop_triangles(); col = me.color_attributes['col'].data; ao = me.color_attributes['ao'].data if kind != 'slats' else None
            for t in me.loop_triangles:
                for li in t.loops:
                    n, p, c = me.corner_normals[li].vector, me.vertices[me.loops[li].vertex_index].co, col[li].color
                    first = c[0] > 0.99 and c[1] < 0.01 and c[2] > 0.99; second = c[1] > 0.99 and c[0] < 0.01 and c[2] < 0.01
                    # (the shade softened: a corner stands for all the face round it)
                    f = 1.0 if ao is None else 0.42 + 0.58 * min(1, ao[li].color[0]) ** 0.8
                    rgb = (255.0,) * 3 if first or second else tuple(round((v * 12.92 if v < 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) * 255) for v in c[:3])
                    key = (round(p.x * 200), round(p.z * 200), round(-p.y * 200), round(n.x * 20), round(n.z * 20), round(-n.y * 20), rgb, 0 if first else 128 if second else 255)
                    at = verts.get(key)
                    if at is None: at = verts[key] = [len(verts), (round(n.x * 127), round(n.z * 127), round(-n.y * 127)), 0.0, 0]
                    at[2] += f; at[3] += 1; index.append(at[0])
        tris[name] = [len(index) // 3, len(verts)]
        nm = name.encode(); out += struct.pack('<B', len(nm)) + nm + struct.pack('<II', len(verts), len(index))
        for (u, y, v, _, _, _, rgb, slot), (_, n, f, m) in verts.items():
            out += struct.pack('<hhhh bbbb BBBB', u, y, v, 0, *n, 0, *(min(255, max(0, round(q * f / m))) for q in rgb), slot)
        out += struct.pack(f'<{len(index)}H', *index)
    print(tris, len(out))
    if '--look' in args:
        look(sc, made, ground, arg('--look', ''))
    if only: return
    open(os.path.join(OUT, 'life.bin'), 'wb').write(out)
    man = json.load(open(os.path.join(OUT, 'manifest.json')))
    man['life'] = {'units': tris, 'bin': len(out), 'hash': hashlib.sha1(bytes(out)).hexdigest()[:12]}
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)


def look(sc, made, ground, path):
    """All of them on one picture, to look at."""
    paint = [0x4f74b0, 0xb8443f, 0xd9d6cf, 0x3f7f86, 0xc98a3a]
    m = bpy.data.materials.new('look'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'show'; nt.links.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.8
    cols, gap = 8, 0
    for i, (name, l) in enumerate(made):
        small = max(max(abs(v.co.x), abs(v.co.y), v.co.z * 0.7) for _, ob in l for v in ob.data.vertices) < 2.2
        for kind, ob in l:
            me = ob.data; sh = me.color_attributes.new('show', 'FLOAT_COLOR', 'CORNER'); col = me.color_attributes['col'].data; ao = me.color_attributes['ao'].data if kind != 'slats' else None
            pc = [((paint[i % 5] >> s) & 255) / 255 for s in (16, 8, 0)]; pd = [0.2, 0.22, 0.28]
            for j, c in enumerate(col):
                c = c.color; q = pc if (c[0] > 0.99 and c[1] < 0.01 and c[2] > 0.99) else pd if (c[1] > 0.99 and c[0] < 0.01) else [1.055 * max(v, 0.0031308) ** (1 / 2.4) - 0.055 for v in c[:3]]
                f = 1 if ao is None else 0.42 + 0.58 * min(1, ao[j].color[0]) ** 0.8
                sh.data[j].color = (*[(v * f) ** 2.2 for v in q], 1)
            me.materials.clear(); me.materials.append(m)
            s = 3.0 if small else 1.0
            ob.scale = (s, s, s); ob.location = ((i % cols) * 9, -(i // cols) * 9, 0); ob.rotation_euler = (0, 0, math.radians(205))
    rows = (len(made) - 1) // cols + 1
    ground.location = (31, -15, -0.01)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(-40))); bpy.context.object.data.energy = 3.2
    sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.8, 0.95, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    bpy.ops.object.camera_add(location=(31.5, -(rows - 1) * 9 / 2 - 60, 42)); cam = bpy.context.object; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 76
    from mathutils import Vector
    cam.rotation_euler = (Vector((31.5, -(rows - 1) * 9 / 2, 1.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.resolution_x = 2000; sc.render.resolution_y = int(2000 * (rows * 9 * 0.72 + 6) / 76); sc.cycles.samples = 12; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()
